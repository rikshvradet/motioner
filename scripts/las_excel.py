"""Läser beslutslistor i Excel (.xlsx) från Slack.

  .venv/bin/python scripts/las_excel.py beslut 2025 "underlag/ovrigt/utfall motioner.xlsx"
      Kolumner: Motionsslag | Bet Nr | Rådets förslag | Tingets beslut  ->  tingsbeslut/2025.yml
      (samma format som las_protokoll.py; inläsningen använder det före beslutet i motionstexten).

  .venv/bin/python scripts/las_excel.py forteckning 2019 underlag/ovrigt/motioner2.xlsx EK01A MED01 … [--tvinga]
      Kolumner: Motionsnamn | årtal | typ | rådsförslag | tingsbeslut | namn(=beteckning) | anmärkning
      Skapar poster utan motionstext (som forteckning.py) för de angivna beteckningarna.
      Tingsprotokollets beslut (tingsbeslut/<år>.yml) gäller före Excelns.

Mappning av avvikande beteckningar (EK02 -> EK02A) anges som EK02=EK02A.
"""
import re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import yaml

from importera import ROT, kategorisera, normalisera_beslut, skriv_ar

M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def rader(xlsx):
    """Första arkets rader som listor av strängar (tomma celler = None). Bara standardbiblioteket."""
    z = zipfile.ZipFile(xlsx)
    ss = [''.join(t.text or '' for t in si.iter(M + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
    ut = []
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(M + 'row'):
        r = {}
        for c in row.iter(M + 'c'):
            v = c.find(M + 'v')
            val = ss[int(v.text)] if c.get('t') == 's' and v is not None else \
                ''.join(t.text or '' for t in c.iter(M + 't')) if c.get('t') == 'inlineStr' else (v.text if v is not None else None)
            kol = sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(re.match(r'[A-Z]+', c.get('r')).group())))
            if val and val.strip():
                r[kol - 1] = val.strip()
        if r:
            ut.append([r.get(i) for i in range(max(r) + 1)])
    return ut


def beslut(ar, xlsx, byt):
    ut = {}
    for kat, bet, rad, ting, *_ in [r + [None] * 4 for r in rader(xlsx)[1:]]:
        b = byt.get(bet.replace(' ', ''), bet.replace(' ', ''))
        ut[b] = {'beslut': normalisera_beslut(ting), 'text': f'{ting} (Rikshemvärnsrådet föreslog {rad.lower()})'}
    fil = ROT / 'tingsbeslut' / f'{ar}.yml'
    fil.write_text(f'# Tingets beslut per motion ur {xlsx.name} (Excel från Slack). Skapad av scripts/las_excel.py – rätta inte här,\n'
                   '# utan i rattelser.yml.\n' + yaml.safe_dump(ut, allow_unicode=True, sort_keys=False, width=1000), encoding='utf-8')
    print(f'{len(ut)} beslut till {fil.relative_to(ROT)}')


def forteckning(ar, xlsx, valda, tvinga):
    protokoll = (yaml.safe_load((ROT / 'tingsbeslut' / f'{ar}.yml').read_text(encoding='utf-8'))
                 if (ROT / 'tingsbeslut' / f'{ar}.yml').exists() else {}) or {}
    motioner, varningar = [], []
    for namn, artal, typ, rad, ting, bet, *rest in [r + [None] * 7 for r in rader(xlsx)[1:]]:
        if artal != str(ar) or bet not in valda:
            continue
        prot = (protokoll.get(bet) or {}).get('beslut')
        if prot and prot != normalisera_beslut(ting):
            varningar.append(f'{bet}: Excel säger {ting}, tingsprotokollet {prot} – protokollet gäller')
        kategori, historisk = kategorisera(typ or '', bet)
        motioner.append(dict(
            fil=xlsx, typ='xlsx', prop=False, bet=bet, datum=None, rubrik=namn.rstrip('. '), kategori=kategori,
            taggar=['Motionstext saknas'] + ([historisk] if historisk else []),
            falt={'rhvr_forslag': (rad or '').capitalize() or None, 'ting_beslut': (ting or '').capitalize() or None}, lista={'tillagg': rest[0]} if rest[0] else {},
            notis=f'!!! info "Motionstexten saknas"\n    Rubrik och beslut kommer från en sammanställning i Excel '
                  f'({xlsx.name}). Originalet (original.xlsx) är hela sammanställningen.'))
    saknas = sorted(set(valda) - {m['bet'] for m in motioner})
    if saknas:
        varningar.append(f'finns inte i Excel för {ar}: {", ".join(saknas)}')
    skriv_ar(ar, motioner, varningar, {}, tvinga)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--tvinga']
    byt = dict(a.split('=') for a in args if '=' in a)
    args = [a for a in args if '=' not in a]
    if len(args) < 3 or args[0] not in ('beslut', 'forteckning'):
        sys.exit(__doc__)
    if args[0] == 'beslut':
        beslut(int(args[1]), Path(args[2]), byt)
    else:
        forteckning(int(args[1]), Path(args[2]), args[3:], '--tvinga' in sys.argv)
