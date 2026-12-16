"""Läser in ett tingsår där motionerna ligger ihopslagna i PDF:er per kategori (2017–2019).

Användning:  .venv/bin/python scripts/importera_samlad.py underlag/motioner/2019 [--tvinga]

Varje motion börjar överst på en ny sida. Sidorna delas upp per motion och varje motion får
ett eget sidutdrag som original.pdf; de ihopslagna filerna sparas i motioner/<år>/kallor/.
Kryssrutor (2019) läses genom att mäta hur mörk rutans insida är i en renderad bild.
"""
import re, shutil, sys
from pathlib import Path

import pymupdf

from importera import GAMMAL_BETECKNING, RATTELSER, ROT, dela_upp, gammal_beteckning, harled_beslut, kategorisera, nfc, skriv_ar, utan_sidhuvud

# En motion börjar på den sida där fältet MOTIONÄR / Insänd av står (sidhuvudena varierar för mycket).
START = re.compile(r'MOTIONÄR\b|(?i:(?:Insänd|Inlämnad) av)\b')  # 2009: även "Inlämnad av"
# 2005–2009: "Motion 2005: U 1" (grupp 2 = koden). Kolon saknas ibland ("Motion 2007 I/R 3"); raden är då kort.
# Även "Motion till Rikshemvärnstinget 2007 (insänds ...)" och "Motion: IR 5". Årtal eller kolon krävs,
# annars vore sidhuvudet "Motion U 1" en start. Koden står i grupp 2, 3 eller 4.
# "Motion till Rikshemvärnstinget 2009" ensam är sidhuvud (2009), med "(insänds ..." en start (2007).
MOTION_AR = re.compile(r'Motion\s*(?:((?:19|20)\d\d)\s*(?::\s*(.*)|\s((?:I ?/ ?R|[A-ZÅÄÖ]{1,4}) ?\d{1,2}.{0,10})|$)|:\s*(.*))'
                       r'|Motion till Rikshemvärnstinget (?:19|20)\d\d\s*\(insänds[^)]*\)\.?\s*(.*)'
                       r'|Motion till (?:19|20)\d\d års RiksHvting\s*(.*)')  # 2007 Södertörn: "Motion till 2007 års RiksHvting MT 7"
# Beteckning i rubriken (2017): "ORG 01 - Utöka StabsAss"; "O4A" (bokstaven O) förekommer.
RUBRIK_KOD = re.compile(r'([A-ZÅÄÖ]{2,4}) ?([0-9O]{2}[A-Z]?)\b\s*[-–:]?\s*(.*)')
ALTERNATIV = ('Bifall', 'Avslag', 'Besvarad', 'I enlighet', 'Ekonomi', 'Organisation', 'Personal', 'Utbildning',
              'Fredsuppgifter', 'Material', 'Lokaler', 'Medinflytande', 'Centrala', 'Övrigt')
# kryssgrad(): ingen ruta 0, tom ruta 0,06–0,14, kryssad ≥ 0,20 (uppmätt på alla 2019-rutor). Mellanläget flaggas.
TOM, OSAKER, KRYSSAD = 0.05, 0.15, 0.19
OSAKER_TEXT = '(osäker kryssruta) '


def kryssgrad(sida, x0, y0, y1):
    """Hur ikryssad rutan närmast till vänster om x0 är (se TOM/OSAKER/KRYSSAD); 0 = ingen ruta."""
    h = y1 - y0
    pix = sida.get_pixmap(clip=pymupdf.Rect(x0 - h - 4, y0, x0 - 0.3, y1), dpi=300, colorspace=pymupdf.csGRAY)
    w, s = pix.width, pix.samples
    kolumner = {i % w for i, v in enumerate(s) if v < 128}
    if not kolumner:
        return 0.0
    # Rutan = sammanhängande mörka kolumner närmast texten. Rutan sitter ibland tätt intill texten,
    # och på rader med flera alternativ kan föregående ord ligga längre till vänster.
    xb = max(kolumner)
    xa = xb
    while xa - 1 in kolumner or xa - 2 in kolumner or xa - 3 in kolumner:
        xa -= 1
    rader_ = [i // w for i, v in enumerate(s) if v < 128 and xa <= i % w <= xb]
    ya, yb = min(rader_), max(rader_)
    if xb - xa < 5 or yb - ya < 5:
        return 0.0
    # Insidan av rutan (mittersta halvan): tom ruta ~0, kryssad har diagonalerna.
    ix = range(xa + (xb - xa) // 4, xb - (xb - xa) // 4)
    iy = range(ya + (yb - ya) // 4, yb - (yb - ya) // 4)
    inne = [s[y * w + x] < 128 for y in iy for x in ix]
    return 0.06 + sum(inne) / max(len(inne), 1)  # +0,06: en ruta hittades (tom ≥ TOM)


def sidrader(sida, sortera=False):
    """Sidans textrader. Svarsalternativ med kryssruta får ☒/☐ framför, som stycken() i importera.py
    förstår. Står flera alternativ på samma rad ("☐ Bifall ☐ Avslag ☒ Besvarad") blir de egna rader."""
    rader = []
    for block in sida.get_text('dict', sort=sortera)['blocks']:
        for rad in block.get('lines', []):
            delar = []
            for span in rad['spans']:
                if not delar or span['text'].strip().startswith(ALTERNATIV):
                    delar.append([])
                delar[-1].append(span)
            delar = [d for d in delar if ''.join(x['text'] for x in d).strip()]
            if len(delar) > 1 and not all(''.join(x['text'] for x in d).strip().startswith(ALTERNATIV) for d in delar):
                delar = [[x for d in delar for x in d]]  # vanlig brödtext som råkar innehålla ett alternativord
            for d in delar or [rad['spans']]:
                t = nfc(''.join(x['text'] for x in d)).strip()
                if t.startswith(ALTERNATIV) and len(t) < 70:
                    x0 = min(x['bbox'][0] for x in d if x['text'].strip())
                    grad = kryssgrad(sida, x0, rad['bbox'][1], rad['bbox'][3])
                    if grad >= KRYSSAD:
                        t = '☒ ' + t
                    elif grad >= OSAKER:
                        t = '☐ ' + OSAKER_TEXT + t
                    elif grad >= TOM:
                        t = '☐ ' + t
                    rader.append(t)
                else:
                    rader.append(nfc(''.join(x['text'] for x in d)))
    return rader


def behall_valda_grupper(rader):
    """Tingets beslut 2019 har tre grupper ("Beslut enligt ...") med var sin uppsättning rutor.
    Gruppens rubrik behålls bara om något i gruppen är ikryssat."""
    ut = []
    for i, r in enumerate(rader):
        if r.strip().startswith('Beslut enligt'):
            foljande = []
            for x in rader[i + 1:]:
                if not x.strip():
                    continue
                alternativ = x.lstrip('☒☐ ').strip()
                if not x.startswith(('☒', '☐')) or not (alternativ in ('Avslag', 'Besvarad') or alternativ.startswith('Bifall till Rikshemvärnsrådet')):
                    break  # bara tingets tre alternativ hör till gruppen
                foljande.append(x)
            if foljande and not any(x.startswith('☒') for x in foljande):  # 2017: fritext utan rutor behålls
                continue
        ut.append(r)
    return ut


def importera(kallmapp, tvinga=False):
    ar = int(kallmapp.name)
    kallor = ROT / 'motioner' / str(ar) / 'kallor'
    kallor.mkdir(parents=True, exist_ok=True)
    motioner, varningar = [], []
    for pdf in sorted(kallmapp.glob('*.pdf')):
        shutil.copy2(pdf, kallor / nfc(pdf.name))
        dok = pymupdf.open(pdf)
        # Fritextmallen (2013–2015) har textrutor i fel ordning i PDF:en; sortera då efter position.
        # Inte för 2017–2019: där bryter sorteringen stycken på fel ställen.
        sortera = any('insänd av' in nfc(s.get_text()).lower() for s in dok)
        sidor = [sidrader(s, sortera) for s in dok]
        nycklar = [next((x.strip() for x in r if START.match(x.strip())), None) for r in sidor]
        # Sidor som rattelser.yml säger ska hoppas över (dubblerade avsnitt i källan) ingår inte i någon motion.
        fran_till = RATTELSER.get('_kallor', {}).get(nfc(pdf.name), {}).get('hoppa_over_sidor')
        hoppa = set(range(fran_till[0] - 1, fran_till[1])) if fran_till else set()
        if hoppa:
            varningar.append(f'{pdf.name}: sidorna {fran_till[0]}–{fran_till[1]} hoppas över enligt rattelser.yml')
        radlista = [(i, x) for i, r in enumerate(sidor) if i not in hoppa for x in r]
        if ar <= 2011 and any(MOTION_AR.match(x.strip()) for _, x in radlista):
            # 2005–2009: motionerna börjar mitt på sidorna ("Motion 2005: U 1") – dela per rad.
            # Sidutdraget blir alla sidor motionen berör; en delad sida hamnar i båda motionernas original.
            # "Motion 2009: E 7" + "Sidan 2 (2)" är sidhuvudet på en fortsättningssida, inte en ny motion.
            def fortsattning(k):
                nasta = next((x.strip() for _, x in radlista[k + 1:k + 3] if x.strip()), '')
                return re.match(r'Sidan\s*([2-9]|\d{2,})\s*\(', nasta)
            idx = [k for k, (_, x) in enumerate(radlista) if MOTION_AR.match(x.strip()) and not fortsattning(k)]
            # Står startraden överst på sidan hör sidans första rader (ofta rubrikrutan, 2009) till motionen.
            sidstart = {}
            for k, (sida, _) in enumerate(radlista):
                sidstart.setdefault(sida, k)
            # Men bara om raderna ser ut som en rubrik: annars är de föregående motions fortsättning
            # (2009 P 2: "Enligt rådet och utskottet, avslag." överst på nästa sida).
            def ser_ut_som_rubrik(rader):
                text = [x.strip() for _, x in rader if x.strip()]
                return text and all(len(x) < 100 and not re.search(r'(?i)bifall|avsl|besvarad|enligt (rådet|utskottet)|beslut', x)
                                    for x in text)
            idx = [sidstart[radlista[k][0]] if k - sidstart[radlista[k][0]] <= 2
                   and ser_ut_som_rubrik(radlista[sidstart[radlista[k][0]]:k]) else k for k in idx]
            segment = [([x for _, x in radlista[a:b]], radlista[a][0], radlista[b - 1][0] + 1)
                       for a, b in zip(idx, idx[1:] + [len(radlista)])]
        else:
            starter = [i for i, k in enumerate(nycklar) if i not in hoppa and k]
            if starter and starter[0] != 0:
                varningar.append(f'{pdf.name}: sidorna 1–{starter[0]} hör inte till någon motion (finns kvar i kallor/)')
            segment = []
            for fran in starter:
                till = min([i for i in starter + sorted(hoppa) if i > fran] + [len(dok)])
                segment.append(([x for s in sidor[fran:till] for x in s], fran, till))
        if not segment:
            varningar.append(f'{pdf.name}: hittade ingen motion'); continue
        for nr, (alla, fran, till) in enumerate(segment, 1):
            rader, datum, bet = utan_sidhuvud(alla)
            rader = behall_valda_grupper(rader)  # efter sidhuvudet: en grupp kan delas av en sidbrytning
            falt = dela_upp(rader)
            rubrik = falt.get('rubrik', '')
            # 2013: rubrikrutan är ett eget textblock som hamnar före "Insänd av" i stället för efter "Ärendemening"
            start = next((k for k, x in enumerate(rader) if START.match(x.strip())), 0)
            if not rubrik and start:
                rubrik = ' '.join(x.strip() for x in rader[:start] if x.strip() and not GAMMAL_BETECKNING.fullmatch(x.strip())
                                  and not MOTION_AR.match(x.strip()))
            # 2013–2015: rubriken står ofta utan etikett på raden efter motionären:
            # "Insänd av: Namn" + "Rubrik", eller "Insänd av" + "Namn" + "Rubrik".
            if not rubrik and re.match(r'(?i)(insänd|inlämnad) av', rader[start].strip()):
                block = []
                for x in rader[start + 1:]:
                    if re.match(r'(Förslag|Motiv|Bakgrund)\s*(:|$)|Ärendemening', x.strip(), re.I):  # inte "Förslag till ..."-rubriker
                        break
                    if x.strip() and not GAMMAL_BETECKNING.fullmatch(x.strip()):
                        block.append(x.strip())
                inline = re.sub(r'(?i)^(insänd|inlämnad) av\s*:?\s*', '', rader[start].strip())
                # "Insänd av: Namn" kan fortsätta på nästa rad (2005: telefonnummer): rubriken är då sista raden.
                namn, resten = ([inline] + block[:-1], block[-1:]) if inline else (block[:1], block[1:])
                if resten:
                    falt['motionar'], rubrik = ' '.join(namn), ' '.join(resten)
            if m := RUBRIK_KOD.match(rubrik):
                bet = bet or m.group(1) + m.group(2)[:2].replace('O', '0') + m.group(2)[2:]
                rubrik = m.group(3)
            # 2013: koden står på egen rad nära "Insänd av", eller sist på den raden ("... C Ledningspluton U 2")
            for x in rader[:12]:
                x = x.strip()
                if bet:
                    break
                if ar_rad := MOTION_AR.match(x):  # "Motion 2009: U 7.1" (eller platshållare, då står koden på nästa rad)
                    x = re.sub(r'\(Klassas.*?\)', '', ar_rad.group(2) or ar_rad.group(3) or ar_rad.group(4) or ar_rad.group(5) or ar_rad.group(6) or '').strip()
                if m := GAMMAL_BETECKNING.fullmatch(x) or (START.match(x) and re.search(r'\s' + GAMMAL_BETECKNING.pattern + '$', x)):
                    bet = gammal_beteckning(m)
            granska = ['osäker kryssruta, kontrollera mot original.pdf'] if any(OSAKER_TEXT in x for x in alla) else []
            # Samma motion finns ibland två gånger i källan (2013), ibland med annan radbrytning.
            innehall = re.sub(r'\W', '', (falt.get('forslag', '') + falt.get('motiv', '')).lower())
            # Samma text med egen beteckning (2015 MTR04B/C) är en egen motion hos kansliet och behålls.
            if innehall and (tidigare := next((mo for mo in motioner if mo['innehall'] == innehall
                                               and (bet is None or mo['bet'] == bet)), None)):
                varningar.append(f'{pdf.name} s. {fran + 1}: samma motion som {tidigare["bet"]} – dubblett i källan, hoppar över')
                continue
            if bet in {mo['bet'] for mo in motioner}:
                granska.append(f'beteckningen {bet} förekommer flera gånger i källan')
                bet += f'-{sum(1 for mo in motioner if mo["bet"].split("-")[0] == bet) + 1}'
            if not bet:
                bet = re.sub(r'[^A-ZÅÄÖ]', '', nfc(pdf.stem)[5:].upper())[:3] + f'X{nr:02d}'
                granska.append('beteckning saknas, tillfällig beteckning')
            if not rubrik and (forsta := re.split(r'(?<=[.!?])\s', falt.get('forslag', ''))[0].strip()):
                # Tom rubrikruta i originalet: använd förslagets första mening så att motionen går att känna igen.
                rubrik = forsta if len(forsta) <= 90 else forsta[:87].rsplit(' ', 1)[0] + '…'
                granska.append('rubrik saknas i originalet; hämtad ur förslaget')
            if not rubrik:
                granska.append('rubrik saknas')
            # Saknas kategorifält (2013–2015) står kategorin i filnamnet: "2013 INFORMATION_REKRYTERING.pdf"
            kategori, historisk = kategorisera(falt.get('kategori') or nfc(pdf.stem).replace('_', ' och '), bet)
            if not kategori:
                granska.append('okänd kategori')
            if not harled_beslut(falt):
                granska.append('tingets beslut hittades inte')
            if not any(falt.get(k) for k in ('forslag', 'motiv')):
                granska.append('förslag och motiv saknas')
            motioner.append(dict(fil=pdf, typ='pdf', prop='proposition' in pdf.name.lower(), bet=bet, datum=datum, rubrik=rubrik or f'(utan rubrik, sida {fran + 1})',
                                 kategori=kategori, taggar=[historisk] if historisk else [], falt=falt, lista={},
                                 sidor=(pdf, fran, till), granska=granska, innehall=innehall))
    # Saknar hela året tingsbeslut (2007: källan innehåller bara inskickade motioner) är det en egenskap
    # hos källan, inte hos varje motion: en varning i stället för en flagga per motion.
    if motioner and all('tingets beslut hittades inte' in m['granska'] for m in motioner):
        varningar.append(f'inga tingsbeslut i källan för {ar} – beslut saknas för alla motioner')
        for m in motioner:
            m['granska'].remove('tingets beslut hittades inte')
    skriv_ar(ar, motioner, varningar, {}, tvinga)
    flaggade = [m for m in motioner if m['granska']]
    if flaggade:
        print(f'  att granska ({len(flaggade)}):')
        for m in flaggade:
            print(f'    {m["bet"]:8} {", ".join(m["granska"])}')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--tvinga']
    if len(args) != 1 or not Path(args[0]).is_dir():
        sys.exit(__doc__)
    importera(Path(args[0]).resolve(), tvinga='--tvinga' in sys.argv)
