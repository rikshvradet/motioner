"""Självtest av mallens fälttolkning. Kör: .venv/bin/python scripts/test_importera.py"""
from importera import dela_upp, harled_beslut, rensa_kategori, slug

# Påhittad motion i samma radform som PDF-texten (inga riktiga personuppgifter).
rader = """MOTIONSFORMULÄR HEMVÄRNETS MEDINFLYTANDESYSTEM
MOTIONÄR
(Förslagsställarens/rådets namn)
Testa Testsson
FÖRBAND/ENHET/RÅDET
(T ex xxx. komp/rådet)
99. hvkomp
MOTIONSKATEGORI
Motionen avser kategori: (3§ FFS 2007:3 ...
hemvärnsförbandens ekonomi, ... lokaler)
Välj en kategori i listan nedan.
Material
MOTIONENS RUBRIK
Bättre handskar
FÖRSLAG
(Beskriv kortfattat ditt motionsförslag i att-sats”Jag förslår att….”)
Jag föreslår att
* alla får handskar
* handskarna är varma
MOTIV
(Motivera förslaget)
Det är kallt på
vintern.

Rikshemvärnsrådet föreslår att vi tänker efter.
YTTRANDE OCH BESLUT
HEMVÄRNSRÅDET
Hemvärnsrådets yttrande
Klicka eller tryck här för att ange text.
Hemvärnsrådets beslut
välj ett beslut i listan nedan
Bifall till Rikshemvärnstinget
RIKSHEMVÄRNSRÅDET
Rikshemvärnsrådets yttrande
Bra idé.
Rikshemvärnsrådet föreslår
Att Rikshemvärnstinget anser motionen besvarad
UTSKOTTET
Utskottet föreslår
I enlighet med Rikshemvärnsrådets förslag
RIKSHEMVÄRNSTINGET
Rikshemvärnstingets beslut
Välj ett objekt.""".split('\n')

f = dela_upp(rader)
assert f['motionar'] == 'Testa Testsson', f
assert f['forband'] == '99. hvkomp'
assert rensa_kategori(f['kategori']) == 'Material'
assert f['rubrik'] == 'Bättre handskar'
assert f['forslag'] == 'Jag föreslår att\n\n- alla får handskar\n\n- handskarna är varma', repr(f['forslag'])
# Radbrytning fogas ihop; en brödtextrad som liknar en rubrik ("Rikshemvärnsrådet föreslår att ...") bryter inte fältet.
assert f['motiv'] == 'Det är kallt på vintern.\n\nRikshemvärnsrådet föreslår att vi tänker efter.', repr(f['motiv'])
assert 'hvr_yttrande' not in f  # bara platshållartext
assert f['rhvr_yttrande'] == 'Bra idé.'
assert 'ting_beslut' not in f
assert harled_beslut(f) == 'Besvarad'  # tinget tomt, utskottet "i enlighet med" -> rådets förslag
assert slug('Värmemössa 07 / Öl!') == 'varmemossa-07-ol'

# Tingsprotokoll (las_protokoll.py): löptext 2013–2019, förkortningar 2009, grupper och OCR-förväxlingar.
from las_protokoll import tolka
p = tolka(['MATERIEL', 'MTR 01A-C', 'Beslut enligt rådet och utskottet, besvarad.', 'O 3.1-3.3',
           'Beslut enligt utskottet, avslag med följande tillägg: rådet ska bifalla senare.', '011',
           'Beslut enligt rådet och utskottet, bitall.', 'UZ', 'Beslut enligt rådet, avslag.', 'Beslut enligt rådet, bifall.',
           'P 4', 'Utskottets yttrande: B Beslut: B', 'P 5', 'Utskottets yttrande: A Beslut: enl ovan', 'Tinget ajourneras.'])
assert [p[b]['beslut'] for b in ('MTR01A', 'MTR01C', 'O03A', 'O03C', 'O11')] == ['Besvarad'] * 2 + ['Avslag'] * 2 + ['Bifall']
assert p['U07']['beslut'] is None and 'osaker' in p['U07']  # två beslut: en beteckningsrad saknas
assert p['P04']['beslut'] is None and p['P05']['beslut'] == 'Avslag'  # "B" är tvetydigt, "A" = avslag
t = tolka(['RikshvTing', 'Ekonomi', 'EKOZA', 'Avgift FFO', 'Bifall', 'Avslag', 'Viktig fråga', 'Medinflytande |MED01', 'Medalj', 'Bifall', 'Bifall'], {'EK02A'})
assert t['EK02A']['beslut'] == 'Avslag' and t['EK02A']['text'].endswith('Tillägg: Viktig fråga') and t['MED01']['beslut'] == 'Bifall'
# Excel (las_excel.py): standardbibliotekets xlsx-läsare.
from las_excel import ROT, rader
x = rader(ROT / 'motioner' / '2019' / 'kallor' / 'motioner2.xlsx')
assert x[0][:6] == ['Motionsnamn', 'årtal', 'typ', 'rådsförslag', 'tingsbeslut', 'namn'] and ['2019', 'ekonomi', 'avslag', 'avslag', 'EK07'] == x[[r[5] if len(r) > 5 else None for r in x].index('EK07')][1:6]
from importera_samlad import MOTION_AR
assert MOTION_AR.match('Motion till 2007 års RiksHvting    P 2 ').group(6).strip() == 'P 2'  # Södertörns blankett 2007
from importera import utan_telefon
assert utan_telefon('Claes-Henric Löfgren (tfn 013-15 46 77 alt 16 18 65) och kn Göran Eriksson (tfn 013-703 94)') == 'Claes-Henric Löfgren och kn Göran Eriksson'
assert utan_telefon('KompC Jan Ågren (via 08/502 639 02') == 'KompC Jan Ågren (via)' and utan_telefon('Erik Andersson (0722292851)') == 'Erik Andersson' and utan_telefon('Rådet 2007-03-19') == 'Rådet 2007-03-19'

from importera import dela_motionar
assert dela_motionar('(Förslagsställarens/rådets nam\n\nTom Gjerrud)', '272.1') == ('Tom Gjerrud', '272.1')
assert dela_motionar('Förslagställarens/rådets namn\n\n136 Bevakningskompani', None) == ('136 Bevakningskompani', None)
assert dela_motionar('Hallandsgruppens hemvärnsråd\n\nFrågeschema vid rekrytering', None) == ('Hallandsgruppens hemvärnsråd', None)
assert dela_motionar('Lars Wessel och Åke Johansson\n\nIng 2 NSG Hemvärnsråd', None) == ('Lars Wessel och Åke Johansson', 'Ing 2 NSG Hemvärnsråd')
assert dela_motionar('Anna Berg', 'X') == ('Anna Berg', 'X')
from importera import rensa_text
assert rensa_text('MoƟonären vill Ɵlldela beﬁntliga hemvär- net möj- ligt') == 'Motionären vill tilldela befintliga hemvärnet möjligt'
assert rensa_text('bataljon- och kompanistab, in- eller utlämning, HV- Rådet') == 'bataljon- och kompanistab, in- eller utlämning, HV- Rådet'
assert rensa_text('Hem- värnet och Hv- insatsförbanden') == 'Hemvärnet och Hv- insatsförbanden'  # stor bokstav; Hv + ord är två egna ord
assert rensa_text('Obligatorisk utbildning- digital') == 'Obligatorisk utbildning- digital'  # tankstreck: båda är egna ord
assert rensa_text('(Föreslå en lösning på problemet. Lämna om möjligt förslag.)\n\nDet bör utredas.') == 'Det bör utredas.'
print('ok')
