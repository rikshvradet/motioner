"""Läser in ett tingsårs motioner (PDF/Word, mallen från 2021 och framåt) till motioner/<år>/.

Användning:  .venv/bin/python scripts/importera.py underlag/motioner/2023 [--tvinga]

Varje motion blir motioner/<år>/<beteckning>-<rubrik>/ med motion.md (metadata + text)
och originalfilen. En fil vars namn innehåller "sammanställning" läses som tingets
beslutslista och används för fältet `beslut`.
"""
import collections, functools, re, shutil, subprocess, sys, unicodedata, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf, yaml

ROT = Path(__file__).resolve().parent.parent
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
BETECKNING = re.compile(r'([A-ZÅÄÖ]{2,4}) ?(\d{2}[A-Z]?)\b')
BETECKNING_FILNAMN = re.compile(r'([A-ZÅÄÖ]{2,4}) ?(\d{2}[A-Z]?)')  # utan \b: klarar 8.3-namn som "FRE05E_1"

# Mallens rubriker i den ordning de förekommer. Raden måste matcha helt (fullmatch),
# så att en mening i brödtexten som råkar börja likadant inte tolkas som rubrik.
BEHANDLING = [
    (None,               r'YTTRANDE OCH BESLUT'),
    ('hvr_yttrande',     r'Hemvärnsråd(et)?s yttrande'),  # 2017: "HEMVÄRNSRÅDS YTTRANDE"
    ('hvr_beslut',       r'Hemvärnsråd(et)?s beslut\s*(välj ett beslut i listan nedan)?'),
    ('rhvr_yttrande',    r'Rikshemvärnsråd(et)?s yttrande'),
    ('rhvr_forslag',     r'Rikshemvärnsråd(et)?s? (föreslår|beslut):?'),
    ('utskott_yttrande', r'Utskottet vid Rikshemvärnstinget yttrande'),
    ('utskott_forslag',  r'Utskottet föreslår'),
    ('ting_yttrande',    r'Rikshemvärnstingets yttrande'),
    ('ting_beslut',      r'Rikshemvärnstingets beslut'),
    ('bilaga',           r'Bilaga.{0,40}'),  # bilagor efter formuläret (bara efter tingets fält, se dela_upp)
]
FALT = [
    ('motionar',         r'MOTIONÄR\s*(\(.*\))?'),
    ('forband',          r'FÖRBAND/ENHET(/RÅDET)?\s*(\(.*\))?'),
    ('kategori',         r'MOTIONSKATEGORI'),
    ('rubrik',           r'(MOTIONENS )?RUBRIK'),
    ('forslag',          r'FÖRSLAG\s*(\(.*)?|Yrkande\s*:?'),  # 2007 Södertörn: "Yrkande:" / "Motivering:"
    ('motiv',            r'MOTIV\s*(\(.*\))?|Motivering\s*:?'),
] + BEHANDLING
# 2013–2015: fritextmall utan rutor. Rubriken ("Ärendemening") saknas ofta som eget fält.
FALT_FRITEXT = [
    ('motionar',         r'(Insänd|Inlämnad) av\s*'),
    ('rubrik',           r'Ärendemening( på motionen skrivs in i rutan nedan)?\s*!?\s*:?'),
    ('bakgrund',         r'Bakgrund\s*:?'),
    ('forslag',          r'Förslag\s*:?'),
    ('motiv',            r'Motiv\s*:?'),
    # 2005–2009: "MD-grupptingets ...", "Utbildningsgrupprådets ...", "... och förslag till tingsbeslut"
    ('hvr_yttrande',     r'(?!Riks).{0,40}(rådets|tingets) yttrande och beslut\s*:?'),
    ('rhvr_yttrande',    r'Rikshemvärnsrådets yttrande( och förslag till tingsbeslut)?\s*:?'),
    ('rhvr_forslag',     r'(Rikshemvärnsrådet föreslår|Rikshemvärnsrådets förslag till tingsbeslut)\s*:?'),
    ('ting_beslut',      r'Rikshemvärnstingets beslut\s*:?'),
]
# Propositioner (förslag från Rikshemvärnsrådet) har egen mall; rubrikerna är ofta felstavade ("PROPSITIONENS").
FALT_PROPOSITION = [
    ('kategori',         r'PROP\w*KATEGORI'),
    ('rubrik',           r'PROP\w*ENS RUBRIK'),
    ('bakgrund',         r'Bakgrund'),
    ('motiv',            r'MOTIV'),
    ('losning',          r'Lösning'),
    ('forslag',          r'Förslag till beslut, yrkande'),
] + BEHANDLING
RUBRIKRAD = re.compile(r'^(RIKSHEMVÄRNSRÅDET|HEMVÄRNSRÅDET|UTSKOTTET|RIKSHEMVÄRNSTINGET)(?!S\b)\s*')  # men inte "RIKSHEMVÄRNSTINGETS BESLUT"
BRUS = re.compile(r'Klicka eller tryck här för att ange text\.|\(Välj ett objekt\)|Välj ett objekt\.?|välj ett beslut i listan nedan'
                  r'|\(Förslagsställarens/rådets namn\)|\(T ex xxx\. komp/rådet\)|\(Beskriv kortfattat.*?\)|\(Motivera förslaget\)'
                  r'|\(Ange relevant bakgrundsfakta.*?\)|\(Varför finns ett behov.*?\)|\(Beskriv ditt förslag.*?\)')
# Avsnitt i motion.md, i ordning.
RUBRIKER = {'bakgrund': 'Bakgrund', 'forslag': 'Förslag', 'motiv': 'Motiv', 'losning': 'Lösning',
            'hvr_yttrande': 'Hemvärnsrådets yttrande', 'rhvr_yttrande': 'Rikshemvärnsrådets yttrande',
            'utskott_yttrande': 'Utskottets yttrande', 'ting_yttrande': 'Rikshemvärnstingets yttrande', 'bilaga': 'Bilaga'}


def nfc(s):
    return unicodedata.normalize('NFC', s)


# Rader som hör till sidhuvud/sidfot. Sidfoten saknas i vissa PDF:er, så sidhuvudet slutar
# vid första rad som inte ser ut som sidhuvud.
SIDHUVUD = re.compile(r'|Motion Hemvärnets medinflytandesystem|Motion till Rikshemvärnstinget|Rikshemvärnsrådet|RIKSHEMVÄRNSRÅDET|Datum:?|Beteckning:?|\[Skriv här\]'
                      r'|\d{3,4}-\d{2}-\d{2}( [A-ZÅÄÖ]{2,4} ?\d{2}[A-Z]?)?|[A-ZÅÄÖ]{2,4}( ?\d{2}[A-Z]?)?|[A-ZÅÄÖ]{1,4} ?\d{1,2}[A-Z]?( ?[:.,\-] ?\d)?|Sidan\s*\d+\s*\(\d+\)|Sida\s*\d+\s*\(\d+\)')  # 2017: bara "ORG"
SIDFOT = re.compile(r'Motionen skickas i word-format|motion@hemvarnet\.se senast|yttrande och beslut till Rikshemvärnsrådet senast'
                    r'|inskickade i denna mall|Motionen skickas av hemvärnsrådet|^word-format \(ej i PDF\)|^Ifylls av kansliet|^Sidan?\s*\d+\s*\(\d+\)$|^Motion till Rikshemvärnstinget \d{4}$|^HKV beteckning|^Sida\s*PAGE|^Ag motioner Rev|^\[Skriv text\]$'
                    r'|^Motion (I/R|[A-ZÅÄÖ]{1,4}) ?\d{1,2}[\d,.:\- ]*$|^[A-Z]:\\|\.docx?\s*$')  # 2005–2009: sidhuvud "Motion U 1", sökväg i sidfot  # PAGE: Word-fältkod i .doc
SIDHUVUD_START = re.compile(r'HEMVÄRNET|(MOTION|PROPOSITION) \d{4}|Motion till [Rr]ikshemvärnsting \d{4}|(Motion|Proposition) Hemvärne\w* medinflytandesystem.*')
# Före 2015: "O 1", "IR 2", "MI 1" -> O01, IR02, MI01. Grupperade frågor "M 7:2" -> M07B (som senare års A/B/C).
# 2005–2009 även "U 7.1", "O 6-2", "E 1,3" (del 3 i grupp E 1 -> E01C) och "I/R 2".
GAMMAL_BETECKNING = re.compile(r'([A-ZÅÄÖ]{1,4}|I ?/ ?R) ?(\d{1,2})([A-Z]?)(?: ?[:.,\-] ?(\d))?')


def gammal_beteckning(m):
    return re.sub(r'[/ ]', '', m.group(1)) + m.group(2).zfill(2) + (m.group(3) or (chr(64 + int(m.group(4))) if m.group(4) else ''))


def utan_sidhuvud(alla_rader):
    """Tar bort sidhuvud/sidfot. Returnerar (rader, datum, beteckning) ur sidhuvudet."""
    rader, datum, bet, i_huvud = [], None, None, False
    for rad in alla_rader:
        s = rad.strip()
        if SIDHUVUD_START.fullmatch(s):
            i_huvud = True
            continue
        if SIDFOT.search(s):
            continue
        if i_huvud and SIDHUVUD.fullmatch(s):
            datum = datum or (s if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s) else None)
            if not bet and (m := BETECKNING.search(s)):  # även "201-06-01 MTR08B"
                bet = m.group(1) + m.group(2)
            elif not bet and (m := GAMMAL_BETECKNING.fullmatch(s)):
                bet = gammal_beteckning(m)
            continue
        i_huvud = False
        rader.append(rad)
    return rader, datum, bet


def pdf_rader(fil):
    return utan_sidhuvud(rad for sida in pymupdf.open(fil) for rad in nfc(sida.get_text()).split('\n'))


def docx_rader(fil):
    z = zipfile.ZipFile(fil)
    rot = ET.fromstring(z.read('word/document.xml'))
    rader = []
    for p in rot.iter(f'{W}p'):
        text = ''.join(e.text or '' if e.tag == f'{W}t' else '\n' for e in p.iter()
                       if e.tag in (f'{W}t', f'{W}br', f'{W}cr'))
        rader += nfc(text).split('\n') + ['']  # tom rad = nytt stycke
    # Datum och beteckning står i sidhuvudet: "...Beteckning:2025-05-19EK01A"
    huvud = '\n'.join(''.join(t.text or '' for t in ET.fromstring(z.read(n)).iter(f'{W}t'))
                      for n in z.namelist() if re.fullmatch(r'word/header\d+\.xml', n))
    m = re.search(r'Beteckning:\s*(\d{4}-\d{2}-\d{2})?\s*([A-ZÅÄÖ]{2,4}) ?(\d{2}[A-Z]?)(?![A-Za-zÅÄÖåäö])', nfc(huvud))
    return rader, m and m.group(1), m and m.group(2) + m.group(3)


def las_fil(fil):
    """(rader, datum, beteckning, filtyp). Filändelsen ljuger ibland (.DOC som egentligen är docx)."""
    if fil.suffix.lower() == '.pdf':
        return *pdf_rader(fil), 'pdf'
    # Binärt .doc kan innehålla inbäddade zip-delar, så is_zipfile räcker inte.
    if zipfile.is_zipfile(fil) and 'word/document.xml' in zipfile.ZipFile(fil).namelist():
        return *docx_rader(fil), 'docx'
    # shortcut: gammalt binärt .doc läses med macOS textutil; på annat OS behövs t.ex. LibreOffice
    text = subprocess.run(['textutil', '-convert', 'txt', '-stdout', str(fil)], capture_output=True, text=True, check=True).stdout
    return *utan_sidhuvud(nfc(text).split('\n')), 'doc'


def ar_proposition(rader):
    return any(re.fullmatch(r'PROP\w*KATEGORI', r.strip(), re.I) for r in rader)


def dela_upp(rader):
    """Delar textraderna i mallens fält utifrån rubrikerna."""
    falt, aktuellt = {}, None
    kvar = list(FALT_PROPOSITION if ar_proposition(rader) else
                FALT_FRITEXT if any(re.match(r'(Insänd|Inlämnad) av', r.strip(), re.I) for r in rader) else FALT)
    for rad in rader:
        s = rad.strip()
        if RUBRIKRAD.fullmatch(s) or re.match(r'(MOTIONSFORMULÄR|PROPOSITION|MOTION) HEMVÄRNETS|Motionsformulär Rikshemvärnsting', s, re.I):
            continue
        s = RUBRIKRAD.sub('', s)  # Word: "HEMVÄRNSRÅDETHemvärnsrådets yttrande" i samma cell
        for i, (namn, monster) in enumerate(kvar):
            # "Bilaga 1" i motivtexten får inte sluka resten av motionen.
            if namn == 'bilaga' and aktuellt not in ('ting_yttrande', 'ting_beslut'):
                continue
            if re.fullmatch(monster, s, re.I):
                aktuellt, kvar = namn, kvar[i + 1:]
                break
            # "Rikshemvärnsrådets yttrande: Motionären vill ..." – rubrik och text på samma rad
            if namn and (m := re.fullmatch(monster + r':\s*(.+)', s, re.I)):
                aktuellt, kvar = namn, kvar[i + 1:]
                falt.setdefault(namn, []).append(m.group(m.lastindex))
                break
        else:
            if aktuellt:
                falt.setdefault(aktuellt, []).append(rad)
    falt = {k: stycken(v) for k, v in falt.items() if stycken(v)}
    # Står alla svarsalternativ kvar ("Beslut enligt ..." x3) har tinget inte valt något.
    if falt.get('ting_beslut', '').count('Beslut enligt') > 1:
        del falt['ting_beslut']
    return falt


def stycken(rader):
    """Fogar ihop radbrutna rader till stycken; punktlistor behålls som egna rader."""
    ut, stycke = [], []
    for rad in rader:
        s = BRUS.sub('', rad).strip()
        if s.startswith('☐'):  # kryssruteval som inte valts
            continue
        s = re.sub(r'^(☒|X )\s*', '', s)
        if not s:
            if stycke:
                ut.append(' '.join(stycke)); stycke = []
        elif re.match(r'[•*\-–]\s|\d+\.\s', s):
            if stycke:
                ut.append(' '.join(stycke))
            # Numrerade rader ("1. ...", men även förband som "251. hvkomp") behålls som de är.
            stycke = [s if s[0].isdigit() else '- ' + re.sub(r'^[•*\-–]\s*', '', s)]
        else:
            stycke.append(s)
    if stycke:
        ut.append(' '.join(stycke))
    # shortcut: avstavning vid radbrytning ("Riks-\nhemvärn") fogas inte ihop, behövs för äldre PDF:er
    return '\n\n'.join(ut)


def rensa_kategori(text):
    # Mallens instruktionstext står i samma cell som valet; valet kommer efter "listan nedan."
    return text.split('listan nedan.')[-1].strip() if text else ''


def las_sammanstallning(fil):
    beslut = {}
    for sida in pymupdf.open(fil):
        for tabell in sida.find_tables().tables:
            for rad in tabell.extract():
                bet = nfc(rad[0] or '').replace(' ', '')
                if not BETECKNING.fullmatch(bet):
                    continue
                text = nfc(rad[1] or '').replace('\n', ' ').strip()
                post = beslut.setdefault(bet, {})
                if text.startswith('Tillägg'):
                    post['tillagg'] = text.split(':', 1)[1].strip().strip('”"')
                else:
                    post.update(rubrik=text, rhvr=rad[2], utskott=rad[3], ting=rad[4])
    return beslut


def harled_beslut(falt):
    """Tingets utfall ur beslutskedjan: tinget -> utskottet -> rådet. "Beslut enligt utskottet" /
    "I enlighet med Rikshemvärnsrådets förslag" saknar beslutsord och faller vidare till nästa led.
    Kontroll mot 2023 års sammanställning: 114 av 115 rätt. Används bara när sammanställning saknas.
    Har varken utskottet eller tinget fyllt i något är motionen inte tingsbehandlad: rådets förslag är inget beslut."""
    if not (falt.get('ting_beslut') or falt.get('utskott_forslag')):
        return None
    return normalisera_beslut(falt.get('ting_beslut'), falt.get('utskott_forslag'), falt.get('rhvr_forslag'))


def normalisera_beslut(*texter):
    for t in texter:
        t = (t or '').lower()
        # "överlämnas till RIKSHV för fortsatt handläggning" (2005–2009) räknas bara om inget annat beslutsord finns
        for ord_, varde in (('besvarad', 'Besvarad'), ('avsl', 'Avslag'), ('bifall', 'Bifall'), ('överlämna', 'Överlämnad')):
            if ord_ in t:
                return varde
    return None


def slug(text):
    t = nfc(text).lower().translate(str.maketrans('åäöé', 'aaoe'))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60].rstrip('-')


RATTELSER = yaml.safe_load((ROT / 'rattelser.yml').read_text(encoding='utf-8')) or {}  # handrättningar per id


def kategorisera(kat_text, bet):
    """(kategori, historiskt kategorinamn eller None). Kansliets prefix i beteckningen gäller före
    motionärens val i formuläret (de skiljer sig i ~2 %), eftersom tinget behandlade motionen så.
    Valet står sist i fältet, efter mallens instruktionstext."""
    kategorier = yaml.safe_load((ROT / 'kategorier.yml').read_text(encoding='utf-8'))
    t = rensa_kategori(kat_text).lower().rstrip('. ')
    prefix = re.match(r'[A-ZÅÄÖ]+', bet).group()
    ur_prefix = next((k for k, v in kategorier.items() if prefix in v.get('prefix', [])), None)
    for k, v in kategorier.items():
        for namn in v.get('historisk', []):
            if t.endswith(namn.lower()):
                return ur_prefix or k, namn
    ur_formular = next((k for k, v in kategorier.items() for namn in [k] + v.get('alias', []) if t.endswith(namn.lower())), None)
    return ur_prefix or ur_formular, None


def importera(kallmapp, tvinga=False):
    ar = int(kallmapp.name)
    utmapp = ROT / 'motioner' / str(ar)

    filer = sorted(f for f in kallmapp.iterdir() if f.suffix.lower() in ('.pdf', '.docx', '.doc') and not f.name.startswith('~$'))
    samman = [f for f in filer if 'sammanst' in nfc(f.name).lower()]
    beslutslista = las_sammanstallning(samman[0]) if samman else {}
    utmapp.mkdir(parents=True, exist_ok=True)
    for f in samman:
        shutil.copy2(f, utmapp / 'sammanstallning-beslut.pdf')

    motioner, varningar = [], []
    for fil in filer:
        if fil in samman:
            continue
        namn = re.sub(r'^\d{4}\s+', '', nfc(fil.stem))  # filnamn: "2023 MTR12 Rubrik" eller "MTR12 Rubrik"
        rader, datum, bet, typ = las_fil(fil)
        m = BETECKNING_FILNAMN.match(namn)
        bet = bet or (m.group(1) + m.group(2) if m else None)
        falt = dela_upp(rader)
        if not any(falt.get(k) for k in ('forslag', 'motiv', 'bakgrund')):
            varningar.append(f'{fil.name}: hittade inte mallens fält – hoppar över'); continue
        if not bet:
            varningar.append(f'{fil.name}: saknar beteckning – hoppar över'); continue
        rubrik = falt.get('rubrik') or re.sub(r'\s*\(\d\)$', '', namn[m.end():] if m else namn).strip()
        kategori, historisk = kategorisera(falt.get('kategori', ''), bet)
        # Kansliet numrerar ibland om i sammanställningen (MTR22 -> MTR21B); matcha då på rubrik.
        nyckel = bet if bet in beslutslista else next(
            (k for k, v in beslutslista.items() if slug(v.get('rubrik', '')).replace('-', '') == slug(rubrik).replace('-', '')), None)
        rad_ur_lista = beslutslista.pop(nyckel, {})
        motioner.append(dict(fil=fil, typ=typ, prop=ar_proposition(rader), bet=bet, datum=datum, rubrik=rubrik,
                             kategori=kategori, taggar=[historisk] if historisk else [], falt=falt, lista=rad_ur_lista))
        if not kategori:
            varningar.append(f'{bet}: okänd kategori "{falt.get("kategori", "")[-40:]}"')
    skriv_ar(ar, motioner, varningar, beslutslista, tvinga)


# Telefonnummer i motionärsfältet ("Tel: 070-272 45 77", "(tfn 013-15 46 77 alt 16 18 65)") visas inte.
TELEFON = re.compile(r'\s*\(?(?:(?:tel|tfn)\.?:?\s*)?\b0\d{1,3}\s?[-/ ]?\s?\d[\d ]{4,9}\d\b(?:\s*alt\s*\d[\d ]{4,9}\d)?\)?\.?', re.I)


def utan_telefon(text):
    if not text:
        return text
    ut = TELEFON.sub('', text).strip(' ,')
    return ut + ')' * (ut.count('(') - ut.count(')'))  # "(KompC Jan Ågren 08/502 639 02)" -> "(KompC Jan Ågren)"


# Typsnittsrester ur PDF/Word: Calibris "ti"-ligatur blir "Ɵ", Symbol-typsnittets punkt blir U+F0B7.
LIGATURER = str.maketrans({'Ɵ': 'ti', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', '': '•'})
# Avstavning vid radbrytning som blivit "hemvär- net". Inte "bataljon- och kompanistab".
AVSTAVNING = re.compile(r'\b([A-ZÅÄÖa-zåäö][a-zåäö]+)- (?!(?:och|eller|samt|resp|respektive|som|till|men)\b)([a-zåäö]{2,})')


# shortcut: ordförrådet växer med varje inläsning, så en ny inläsning kan rätta fler avstavningar i andra år;
# läs in alla år två gånger om diffen ska vara stabil.
@functools.cache
def ordforrad():
    """Alla ord i arkivets motioner, för att skilja avstavning ("innevå- nare") från tankstreck ("utbildning- digital")."""
    return collections.Counter(w.lower() for f in (ROT / 'motioner').glob('*/*/motion.md')
                               for w in re.findall(r'[A-Za-zÅÄÖåäö]+', f.read_text(encoding='utf-8')))


def _avstavning(m):
    ord_, a, b = ordforrad(), m[1].lower(), m[2]
    if ord_[a + b] or not (ord_[a] > 1 and ord_[b] > 1):
        return m[1] + m[2]
    return m[0]  # båda delarna är egna ord men sammansättningen förekommer inte: troligen ett tankstreck


# Mallens ledtext som blivit kvar i ett ifyllt fält (2025 års propositionsmall under "Lösning").
LEDTEXT = re.compile(r'\(Föreslå en lösning på problemet\.[^)]*\)\s*')


def rensa_text(text):
    return AVSTAVNING.sub(_avstavning, LEDTEXT.sub('', text.translate(LIGATURER))).strip() if isinstance(text, str) else text


MALLTEXT = re.compile(r'^\(?Förslags?ställarens/rådets nam\w*\s*', re.I)  # 2025 års mall: ledtexten följer med
FORBANDSLIKT = re.compile(r'råd\b|komp|bat\b|bataljon|grupp|plut|NSG', re.I)


def dela_motionar(motionar, forband):
    """Motionären är första stycket. Ett andra stycke som ser ut som ett förband blir förband (om det saknas);
    annat (t.ex. en annan motions rubrik, 2009 Hallandsgruppen) kastas. Ger (motionär, förband)."""
    if not motionar:
        return motionar, forband
    text = MALLTEXT.sub('', motionar.strip())
    if text.endswith(')') and text.count(')') > text.count('('):
        text = text[:-1]
    forst, _, rest = (s.strip() for s in text.partition('\n\n'))
    rest = re.sub(r'^(Insänd|Inlämnad) av:?\s*', '', rest.split('\n\n')[0], flags=re.I)
    if not forband and rest and FORBANDSLIKT.search(rest):
        forband = rest
    return forst or None, forband


def skriv_ar(ar, motioner, varningar, beslutslista, tvinga):
    """Skriver motioner/<år>/<beteckning>-<rubrik>/ med motion.md och original. En motion med
    'sidor' = (pdf, från, till) får ett utdrag ur en ihopslagen PDF som original."""
    utmapp = ROT / 'motioner' / str(ar)
    utmapp.mkdir(parents=True, exist_ok=True)
    # Tingsprotokollets beslut (scripts/las_protokoll.py). Gäller före beslutet ur motionens egen text.
    pfil = ROT / 'tingsbeslut' / f'{ar}.yml'
    protokoll = yaml.safe_load(pfil.read_text(encoding='utf-8')) if pfil.exists() else {}
    # Rikshemvärnsrådets redovisning vid nästa ting av hur motionerna genomförts (uppfoljning/<år>.yml).
    ufil = ROT / 'uppfoljning' / f'{ar}.yml'
    uppfoljning = yaml.safe_load(ufil.read_text(encoding='utf-8')) if ufil.exists() else {}
    # Motioner med samma grundbeteckning (MTR17A/B/C) har kansliet samlat i samma fråga.
    grupp = lambda b: re.match(r'[A-ZÅÄÖ]+\d{2}', b).group()
    sett = set()
    for mo in motioner:
        b, f = mo['bet'], mo['falt']
        if b in sett:
            varningar.append(f'{mo["fil"].name}: beteckningen {b} finns redan (dubblett?) – hoppar över'); continue
        sett.add(b)
        rattelse = RATTELSER.get(f'{ar}-{b}', {})
        # rattelser.yml kan rätta textavsnitt under nyckeln falt (t.ex. forslag som stod i en ruta inläsningen missade).
        f = mo['falt'] = {k: rensa_text(v) for k, v in f.items()} | rattelse.get('falt', {})
        mo['rubrik'] = rensa_text(mo['rubrik'])
        # Rubrikrutan kan ha fått med förslaget (2007, 2009): rubriken är första stycket, resten blir ingress.
        mo['rubrik'], _, ingress = (s.strip() for s in mo['rubrik'].partition('\n\n'))
        mo['rubrik'] = rattelse.get('rubrik', mo['rubrik'])
        motionar, forband = dela_motionar(f.get('motionar'), f.get('forband'))
        mapp = utmapp / f'{b}-{slug(mo["rubrik"])}'
        if (mapp / 'motion.md').exists() and not tvinga:
            varningar.append(f'{b}: {mapp.name}/motion.md finns redan – rör den inte (använd --tvinga)'); continue
        # Ändrad rubrik ger nytt mappnamn: ta bort den gamla mappen för samma id (jämför id, inte namnprefix,
        # eftersom E01-… och E01-2-… båda börjar på "E01-").
        for gammal in utmapp.glob(f'{b}-*/motion.md'):
            if gammal.parent != mapp and re.search(rf'^id: {ar}-{re.escape(b)}$', gammal.read_text(encoding='utf-8'), re.M):
                shutil.rmtree(gammal.parent)
        lista, prot, upp = mo['lista'], protokoll.pop(b, {}), uppfoljning.get(b, {})
        ur_motionen = harled_beslut(f)
        if prot.get('beslut') and ur_motionen and prot['beslut'] != ur_motionen and not lista.get('ting'):
            varningar.append(f'{b}: tingsprotokollet säger {prot["beslut"]}, motionen {ur_motionen} – protokollet gäller')
        mo['beslut'] = normalisera_beslut(lista.get('ting')) or prot.get('beslut') or ur_motionen
        if prot.get('beslut'):  # flaggan från importera_samlad gäller inte längre
            mo['granska'] = [g for g in mo.get('granska') or [] if g != 'tingets beslut hittades inte']
        meta = {
            'id': f'{ar}-{b}', 'ar': ar, 'beteckning': b, 'typ': 'proposition' if mo['prop'] else 'motion',
            'rubrik': mo['rubrik'].rstrip('.'),
            'kategori': mo['kategori'], 'taggar': mo.get('taggar', []),
            'motionar': utan_telefon(motionar), 'forband': utan_telefon(forband), 'datum': mo['datum'],
            'beslut': mo['beslut'],
            'beslutskedja': {k: v for k, v in {
                'hemvarnsradet': f.get('hvr_beslut'), 'rikshemvarnsradet': f.get('rhvr_forslag'),
                'utskottet': f.get('utskott_forslag'), 'tinget': f.get('ting_beslut'),
                'tillagg': lista.get('tillagg'), 'tingsprotokollet': prot.get('text')}.items() if v},
            'uppfoljning': {k: v for k, v in upp.items() if k != 'text'} or None,
            'relaterade': sorted(f'{ar}-{o["bet"]}' for o in motioner if o is not mo and grupp(o['bet']) == grupp(b)),
            'original': 'original.' + mo['typ'],
            'granska': mo.get('granska') or None,  # skäl till att motionen bör granskas för hand
        }
        meta = {k: v for k, v in (meta | rattelse).items() if v not in (None, {}) and k != 'falt'}
        kropp = [f'# {b} – {mo["rubrik"]}'] + ([mo['notis']] if mo.get('notis') else []) + ([ingress] if ingress else []) + [x for k, rub in RUBRIKER.items() if f.get(k) for x in (f'## {rub}', f[k])]
        if upp:
            kropp += ['## Uppföljning', (f'Arbetsläge {upp["arbetslage"]} %' if 'arbetslage' in upp else upp['text'])
                      + f' *({upp["redovisad"]})*']
        mapp.mkdir(exist_ok=True)
        (mapp / 'motion.md').write_text('---\n' + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000)
                                        + '---\n\n' + '\n\n'.join(kropp) + '\n', encoding='utf-8')
        if mo.get('sidor'):
            kalla, fran, till = mo['sidor']
            utdrag = pymupdf.open()
            utdrag.insert_pdf(pymupdf.open(kalla), from_page=fran, to_page=till - 1)
            mal = mapp / meta['original']
            # Samma sidor som förra körningen: behåll filen (en ny PDF får ny tidsstämpel och blir en onödig git-ändring)
            if not (mal.exists() and [s.get_text() for s in pymupdf.open(mal)] == [s.get_text() for s in utdrag]):
                utdrag.subset_fonts()  # annars får varje utdrag en egen kopia av hela typsnitten (~5x större)
                utdrag.save(mal, garbage=4, deflate=True)
        else:
            shutil.copy2(mo['fil'], mapp / meta['original'])

    for b in beslutslista:
        varningar.append(f'{b}: finns i sammanställningen men ingen motionsfil hittades')
    if protokoll:
        varningar.append(f'{len(protokoll)} beteckningar i tingsprotokollet saknar motion i arkivet: {", ".join(sorted(protokoll))}')
    print(f'{ar}: {len(sett)} motioner inlästa till {utmapp.relative_to(ROT)}/')
    utan_beslut = [m['bet'] for m in motioner if m.get('beslut') is None and m['bet'] in sett]
    if utan_beslut:
        print(f'  utan beslut ({len(utan_beslut)}): {", ".join(utan_beslut[:15])}{" …" if len(utan_beslut) > 15 else ""}')
    for v in varningar:
        print('  ⚠', v)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--tvinga']
    if len(args) != 1 or not Path(args[0]).is_dir():
        sys.exit(__doc__)
    importera(Path(args[0]).resolve(), tvinga='--tvinga' in sys.argv)
