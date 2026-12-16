"""Skapar motioner utan motionstext ur tingets förteckning över motioner, för år där motionerna saknas.

Användning:  .venv/bin/python scripts/forteckning.py 2011 "underlag/protokoll/2011/… motioner bilaga 5.pdf" [--tvinga]

Förteckningen (2011 bilaga 5) har per motion: beteckning, rubrik, tingets beslut och hemvärnsrådet.
Varje motion får förteckningens sida som original och taggen "Motionstext saknas". Hittas de riktiga
motionerna senare läses de in som vanligt med --tvinga och ersätter posterna (samma id).
Kör scripts/las_protokoll.py för året först, så kommer tingsprotokollets text med i beslutskedjan.
"""
import re, sys
from pathlib import Path

import pymupdf

from importera import kategorisera, nfc, skriv_ar
from las_protokoll import BET_RAD, KATEGORIRAD, beteckningar

HUVUD = re.compile(r'Beteckn\.?|Motionens förslag|Beslut|Hvråd|Bilaga \d+|Motioner till\s+Rikshemvärnsting \d{4}')
BESLUT = re.compile(r'Beslut |Behandlas ej')
RAD = re.compile(r'[A-ZÅÄÖ][A-Za-zÅÄÖåäö]{1,5}')  # hemvärnsrådets förkortning: "LJG", "LivGG", "SÖD"


def tolka(pdf):
    """-> lista med dict(bet, rubrik, beslut, rad, kategori, sida)."""
    ut, kategori = [], ''
    for nr, sida in enumerate(pymupdf.open(pdf)):
        for r in (x.strip() for x in nfc(sida.get_text()).split('\n')):
            if not r or HUVUD.fullmatch(r):
                continue
            if (m := BET_RAD.fullmatch(r)) and not KATEGORIRAD.fullmatch(r):
                ut += [dict(bet=b, rubrik=[], beslut=[], rad=None, kategori=kategori, sida=nr) for b in beteckningar(m)]
            elif KATEGORIRAD.fullmatch(r) or r == 'Info-Rekrytering':
                kategori = r
            elif ut and ut[-1]['rad'] is None:
                m = ut[-1]
                if BESLUT.match(r) or m['beslut']:
                    if m['beslut'] and RAD.fullmatch(r):
                        m['rad'] = r
                    else:
                        m['beslut'].append(r)
                else:
                    m['rubrik'].append(r)
    return ut


def main(ar, pdf, tvinga):
    motioner, varningar = [], []
    for m in tolka(pdf):
        rubrik = ' '.join(m['rubrik']).rstrip('.')
        kategori, historisk = kategorisera(m['kategori'].replace('Info-Rekrytering', 'Information och rekrytering'), m['bet'])
        if not rubrik or not m['beslut']:
            varningar.append(f'{m["bet"]}: rubrik eller beslut saknas i förteckningen')
        motioner.append(dict(
            fil=pdf, typ='pdf', prop=False, bet=m['bet'], datum=None, rubrik=rubrik or '(rubrik saknas)',
            kategori=kategori, taggar=['Motionstext saknas'] + ([historisk] if historisk else []),
            falt={'forband': m['rad']}, lista={'ting': ' '.join(m['beslut'])}, sidor=(pdf, m['sida'], m['sida'] + 1),
            notis=f'!!! info "Motionstexten saknas"\n    Uppgifterna kommer från tingets förteckning över motioner '
                  f'({pdf.name}). Originalet (original.pdf) är förteckningens sida.'))
    skriv_ar(ar, motioner, varningar, {}, tvinga)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--tvinga']
    main(int(args[0]), Path(args[1]), '--tvinga' in sys.argv)
