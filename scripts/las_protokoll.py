"""Läser tingets beslut per motion ur tingsprotokollet och skriver tingsbeslut/<år>.yml.

Användning:  .venv/bin/python scripts/las_protokoll.py 2019 [2021 ...] [--bara-publicera]

Protokollet hämtas från underlag/protokoll/<år>/ (filen vars namn slutar på "<år>.pdf"). Inskannade
protokoll utan text läses med macOS textigenkänning (scripts/ocr.swift); resultatet sparas i
underlag/protokoll/<år>/.ocr/ så att det bara görs en gång. Inläsningsskripten (importera*.py)
använder sedan tingsbeslut/<år>.yml som facit för fältet `beslut`.
"""
import re, subprocess, sys, tempfile
from pathlib import Path

import pymupdf, yaml

from importera import RATTELSER, ROT, nfc

# Beteckningsrad: "ORG 07A", "U 7", "E 9.1", "M 16 2", "MI 1", "MTR 01A-C" och "O 3.1-3.3" (grupper).
BET_RAD = re.compile(r'(?:Motion\s+)?([A-ZÅÄÖ]{1,4}|I ?/ ?R) ?([0-9O]{1,2})([A-Z]?)(?: ?[-–] ?([A-Z]))?'
                     r'(?:(?: ?[:.,] ?| )(\d)(?: ?[-–] ?\d{1,2}[.,](\d))?)?\s*\.?')
# Textigenkänningens förväxlingar: "EK O1A" (O för 0), "011" (0 för O), "UZ" (Z för 7), "MIR" (MTR).
OCR_BOKSTAVER = {'MIR': 'MTR', 'OVR': 'ÖVR'}
# 2007: "RiksHvr yttrande över motion nr IR 1.1: Bifall"
RAD_2007 = re.compile(r'RiksHvr yttrande över motion nr\s*(.+?)\s*:\s*(.*)', re.I)
KATEGORIRAD = re.compile(r'[A-ZÅÄÖ][A-ZÅÄÖ /&-]{4,}|(?i:Medinflytande|Info/rekrytering|Personal|Organisation|Utbildning'
                         r'|Materiel|Ersättningar|Ekonomi|Fredsuppgifter|Övrigt|Lokaler|Propositioner)')  # "MATERIEL", "Organisation"
# Rader som avslutar en motions beslutstext (sidhuvud, nästa paragraf, ajournering m.m.).
SLUT = re.compile(r'§|Tinget (ajourner|återupptog)|Mötet återupp|Ceremoniell|Ordföranden|Nyval|Omval|valberedning|Rikshemvärnsting(et)? \d{4}$', re.I)
SIDHUVUD = re.compile(r'HEMVÄRNET|Rikshemvärnsr[åä]det|RIKSHEMVÄRNSRÅDET|Datum:?|Beteckning:?|Protokoll|Bilaga \d+'
                      r'|\d{4}-\d{2}-\d{2}.*|Sid(a|an)? ?\d+ ?(\(\d+\)|av \d+)|\d{1,2}|[^\w]*', re.I)
BESLUTSORD = re.compile(r'besv|avsl|bi[ft]all|överlämna', re.I)
# 2009: "Beslut: A". "B" används där både för bifall och besvarad och räknas därför inte.
FORKORTNING = re.compile(r'(?<![\w,.])(A|AV)(?![\w,.])')
VARDE = {'besv': 'Besvarad', 'avsl': 'Avslag', 'bifall': 'Bifall', 'bitall': 'Bifall', 'överlämna': 'Överlämnad',
         'a': 'Avslag', 'av': 'Avslag'}
# Delar av en beslutstext: rådets förslag (2007), utskottets förslag/yttrande och tingets beslut.
DELAR = re.compile(r'(Rådet|Utskottets (?:förslag|yttrande)|Beslut)\W*(.*?)(?=(?:Rådet|Utskottets (?:förslag|yttrande)|Ordet fritt|Beslut)|$)')


def beteckningar(m):
    """Match av BET_RAD -> lista med våra beteckningar. "MTR 01A-C" -> MTR01A, MTR01B, MTR01C."""
    bokst, nr = re.sub(r'[/ ]', '', m.group(1)), m.group(2).replace('O', '0').zfill(2)
    bokst = OCR_BOKSTAVER.get(bokst, bokst)
    if m.group(5):  # "E 9.1" -> E09A, "O 3.1-3.3" -> O03A, O03B, O03C
        return [bokst + nr + chr(64 + d) for d in range(int(m.group(5)), int(m.group(6) or m.group(5)) + 1)]
    if m.group(3) and m.group(4):
        return [bokst + nr + chr(c) for c in range(ord(m.group(3)), ord(m.group(4)) + 1)]
    return [bokst + nr + m.group(3)]


def forsta_beslut(text, monster=BESLUTSORD):
    """Första beslutsordet i texten: "avslag med följande tillägg: … bifall …" är ett avslag."""
    m = monster.search(text or '')
    return VARDE[m.group().lower()] if m else None


def tolka_beslut(text):
    """Tingets beslut hänvisar ofta bakåt ("enl ovan", "enligt utskottet"): ta första beslutsordet i
    tingets beslut, annars utskottets, annars rådets – utskrivna ord före förkortningar (2009: "B")."""
    delar = {k.split()[0]: v for k, v in DELAR.findall(text)} or {'Beslut': text}
    led = [delar.get('Beslut'), delar.get('Utskottets'), delar.get('Rådet')]
    return next(filter(None, [*map(forsta_beslut, led), *(forsta_beslut(t, FORKORTNING) for t in led[:2])]), None)


def rader(pdf):
    dok = pymupdf.open(pdf)
    text = '\n'.join(nfc(s.get_text()) for s in dok)
    if len(text.strip()) < 100 * len(dok) / 10:  # inskannat: (nästan) ingen text
        cache = pdf.parent / '.ocr' / (pdf.stem + '.txt')
        if not cache.exists():
            print(f'  textigenkänning av {len(dok)} sidor i {pdf.name} …')
            with tempfile.TemporaryDirectory() as tmp:
                bilder = []
                for i, sida in enumerate(dok):
                    bilder.append(f'{tmp}/{i:03}.png'); sida.get_pixmap(dpi=300).save(bilder[-1])
                ut = subprocess.run(['swift', str(ROT / 'scripts' / 'ocr.swift'), *bilder], capture_output=True, text=True, check=True).stdout
            cache.parent.mkdir(exist_ok=True)
            cache.write_text(nfc(ut), encoding='utf-8')
        text = cache.read_text(encoding='utf-8')
    return [r.strip() for r in text.split('\n') if r.strip()]


TABELL_BET = re.compile(r'[|I\[]?([A-ZÅÄÖ]{2,4})([0-9OZ]{2})([A-Z]?)\b')  # "IMTR05", "EKOZA", "|MED01"
TABELL_BESLUT = re.compile(r'\[?(Bifall|Avslag|Besvarad)\b')


def tolka_tabell(alla, kanda):
    """2021: Bilaga 4 är en tabell Beteckning | Rubrik | Rådets förslag | Tingets beslut | Tillägg, som
    textigenkänningen läser cell för cell. Andra beslutsordet efter beteckningen är tingets."""
    start = next(i for i, r in enumerate(alla) if r == 'RikshvTing')
    slut = next((i for i in range(start, len(alla)) if 'verksamhetsberättelse' in alla[i].lower()), len(alla))
    beslut, aktuell, celler = {}, None, []

    def spara():
        if aktuell:
            t = ' '.join(celler)
            ord_ = TABELL_BESLUT.findall(t)
            tillagg = TABELL_BESLUT.split(t)[-1].strip() if len(ord_) >= 2 else ''
            beslut[aktuell] = {'beslut': ord_[1] if len(ord_) >= 2 else None,
                               'text': f'Rådets förslag: {ord_[0] if ord_ else "?"}. Tingets beslut: {ord_[1] if len(ord_) > 1 else "?"}.'
                                       + (f' Tillägg: {tillagg}' if tillagg else '')}

    for r in alla[start:slut]:
        r = re.sub(r'^(?:Medinfl\w*|Ekonomi|Materiel|Organisation|Personal|Utbildning|Övrigt|Proposition\w*)\s*\|?\s*', '', r)
        m = TABELL_BET.match(r)
        if m and m.group(1).replace('|', '') not in ('I',):
            # O/Z i sifferdelen: O = 0, Z = 2 eller 7 – välj den som finns bland årets motioner
            kandidater = [m.group(1) + m.group(2).replace('O', '0').replace('Z', z) + m.group(3) for z in '27']
            bet = next((k for k in kandidater if k in kanda), kandidater[0])
            spara(); aktuell, celler = OCR_BOKSTAVER.get(bet[:3], bet[:3]) + bet[3:] if bet[:3] in OCR_BOKSTAVER else bet, [r[m.end():]]
        elif not KATEGORIRAD.fullmatch(r) and not re.fullmatch(r'Bilaga.*|Motionsslag|Bet Nr.*|RikshvR|RikshvTing|Tillägg:?|förslag till|beslut', r):
            celler.append(re.sub(r'^(?:Medinflytand\w*|Ekonomi|Materiel|Organisation|Personal|Utbildning|Övrigt)\s*\|?\s*', '', r))
    spara()
    return beslut


def tolka(alla, kanda=()):
    """Returnerar {beteckning: {beslut, text}}. kanda = årets beteckningar i arkivet (för OCR-tvetydigheter)."""
    if 'RikshvTing' in alla:
        return tolka_tabell(alla, kanda)
    beslut, aktuell, text, ar_2007 = {}, [], [], any(RAD_2007.match(r) for r in alla)

    def spara():
        t = ' '.join(text)
        # Inte en namnlista med "P 7" eller ett val där "I 19" är ett regemente
        if aktuell and re.search(r'beslut|yttrande', t, re.I) and not re.search(r'valberedning|Revisor|beslut enligt yrkande', t):
            # Två beslut i samma stycke: en beteckningsrad har fallit bort (oftast i textigenkänningen).
            osaker = len(re.findall(r'\bBeslut\b', t)) > 1
            for b in aktuell:
                beslut[b] = {'beslut': None if osaker else tolka_beslut(t), 'text': t} | (
                    {'osaker': 'två beslut i samma stycke – en beteckning saknas troligen'} if osaker else {})

    for r in alla:
        if ar_2007:
            m = RAD_2007.match(r)
            if m and (b := BET_RAD.fullmatch(m.group(1))):
                spara(); aktuell, text = beteckningar(b), [f'Rådet: {m.group(2)}']
            elif aktuell and not SIDHUVUD.fullmatch(r):
                text.append(r)
            continue
        r = re.sub(r'^0 ?(?=\d)', 'O ', r) if re.fullmatch(r'0 ?\d{1,2}([.,]\d.*)?', r) else r  # "011" -> "O 11"
        r = re.sub(r'^([A-ZÅÄÖ]{1,4}) ?Z$', r'\1 7', r)  # "UZ" -> "U 7"
        if (m := BET_RAD.fullmatch(r)) and not KATEGORIRAD.fullmatch(r):
            spara(); aktuell, text = beteckningar(m), []
        elif KATEGORIRAD.fullmatch(r) or SLUT.search(r):
            spara(); aktuell, text = [], []
        elif aktuell and not SIDHUVUD.fullmatch(r):
            text.append(r)
    spara()
    return beslut


def publicera(pdf, utmapp):
    """Kopierar protokollet till motioner/<år>/tingsprotokoll.pdf, som länkas från årssidan. Sidor med
    namnlistor (röstlängd m.m.) utesluts enligt rattelser.yml: _kallor: <filnamn>: publicera_inte_sidor."""
    if not utmapp.is_dir():
        return
    bort = {s for fran, till in RATTELSER.get('_kallor', {}).get(nfc(pdf.name), {}).get('publicera_inte_sidor', [])
            for s in range(fran, till + 1)}
    dok = pymupdf.open(pdf)
    if bort:
        dok.select([i for i in range(len(dok)) if i + 1 not in bort])
    mal = utmapp / 'tingsprotokoll.pdf'
    # Samma sidor som förra gången: behåll filen (en ny PDF blir en onödig ändring i git)
    if not (mal.exists() and [s.get_text() for s in pymupdf.open(mal)] == [s.get_text() for s in dok]
            and len(pymupdf.open(mal)) == len(dok)):
        dok.save(mal, garbage=4, deflate=True)


def main(ar, bara_publicera=False):
    mapp = ROT / 'underlag' / 'protokoll' / ar
    pdf = next((f for f in mapp.glob('*.pdf') if nfc(f.stem).endswith(ar)), None)
    if not pdf:
        sys.exit(f'Hittar inget protokoll "… {ar}.pdf" i {mapp}')
    publicera(pdf, ROT / 'motioner' / ar)
    if bara_publicera:
        return
    kanda = {d.name.split('-')[0] for d in (ROT / 'motioner' / ar).glob('*/')}
    beslut = tolka(rader(pdf), kanda)
    ut = ROT / 'tingsbeslut' / f'{ar}.yml'
    ut.parent.mkdir(exist_ok=True)
    ut.write_text(f'# Tingets beslut per motion ur {pdf.name}. Skapad av scripts/las_protokoll.py – rätta inte här,\n'
                  f'# utan i rattelser.yml.\n' + yaml.safe_dump(beslut, allow_unicode=True, sort_keys=True, width=1000), encoding='utf-8')
    utan = [b for b, v in beslut.items() if not v['beslut']]
    print(f'{ar}: {len(beslut)} beslut till {ut.relative_to(ROT)}' + (f'; utan beslutsord: {", ".join(utan)}' if utan else ''))


if __name__ == '__main__':
    # --bara-publicera: lägg ut protokollet på webbplatsen men läs inte besluten (2005: inga beslut per
    # motion; 2007: protokollets numrering stämmer inte med motionernas, se NEXT_STEPS)
    for a in (x for x in sys.argv[1:] if not x.startswith('--')):
        main(a, '--bara-publicera' in sys.argv)
