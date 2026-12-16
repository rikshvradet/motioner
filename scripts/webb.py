"""MkDocs-hook (se mkdocs.yml): bygger start- och årssidor ur motionernas metadata och visar
metadatan överst på varje motion. Inget skrivs till motioner/ – sidorna skapas bara i bygget."""
import collections, posixpath, re
from pathlib import Path

import yaml
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File

MOTIONER = {}  # id -> (src_uri, meta)
ROT = Path(__file__).parent.parent
NOTISER = ROT / 'arsnotiser.yml'  # luckor i underlaget, visas på årssidan
# Äldre kategorinamn (kategorier.yml, "historisk") visas vid kategorin i stället för som egna taggar.
HISTORISKA = {n for v in yaml.safe_load((ROT / 'kategorier.yml').read_text(encoding='utf-8')).values()
              for n in v.get('historisk', [])}
# Tingets beslutsunderlag per år, om filen finns i motioner/<år>/: (fil, kort namn, lång text).
BESLUTSFILER = [('tingsprotokoll.pdf', 'Tingsprotokoll', 'Tingsprotokollet (PDF)'),
                ('sammanstallning-beslut.pdf', 'Sammanställning', 'Tingets sammanställning av beslut (PDF)'),
                ('sammanstallning-beslut.xlsx', 'Sammanställning (Excel)', 'Tingets sammanställning av beslut (Excel)')]
# Årssidorna och taggsidan innehåller alla rubriker och skulle annars ge dubbla träffar i sökningen.
UTAN_SOK = '---\nsearch:\n  exclude: true\n---\n\n'
BESLUT_ORDNING = ['Bifall', 'Avslag', 'Besvarad', 'Överlämnad', None]


def las_meta(fil):
    m = re.match(r'---\n(.*?)\n---\n', Path(fil).read_text(encoding='utf-8'), re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def ar_i(docs_dir):
    return sorted((int(p.name) for p in Path(docs_dir).iterdir() if p.is_dir() and p.name.isdigit()), reverse=True)


def on_config(config):
    config['nav'] = [{'Start': 'index.md'}] + [{str(a): f'{a}/index.md'} for a in ar_i(config['docs_dir'])] \
                    + [{'Kategorier och beslut': 'taggar.md'}, {'Om arkivet': 'om.md'}]
    return config


def on_files(files, config):
    MOTIONER.clear()
    for f in files.documentation_pages():
        if f.src_uri.endswith('/motion.md') and (meta := las_meta(f.abs_src_path)).get('id'):
            MOTIONER[meta['id']] = (f.src_uri, meta)
    ar_lista = ar_i(config['docs_dir'])
    for a in ar_lista:
        files.append(File.generated(config, f'{a}/index.md', content=arssida(a, config['docs_dir'])))
    files.append(File.generated(config, 'index.md', content=startsida(ar_lista, config['docs_dir'])))
    files.append(File.generated(config, 'sok.md', content='# Sökresultat\n\n<div id="sok-traffar"></div>\n'))
    files.append(File.generated(config, 'sok.js', abs_src_path=str(Path(__file__).with_name('sok.js'))))
    files.append(File.generated(config, 'taggar.md', content=UTAN_SOK + '# Kategorier och beslut\n\n<!-- material/tags -->\n'))
    return files


def beslut_text(b):
    return b or 'Beslut saknas'  # tinget beslutade, men beslutet finns inte i arkivet


def sammanfattning(motioner):
    c = collections.Counter(m.get('beslut') for m in motioner)
    return ', '.join(f'{beslut_text(b)} {c[b]}' for b in BESLUT_ORDNING if c[b])


def antal(n):
    return f'{n:,}'.replace(',', '\u00a0')  # 1 161 med hårt mellanslag


def notiser():
    return yaml.safe_load(NOTISER.read_text(encoding='utf-8')) or {}


def cell(text):
    return str(text or '').replace('|', '\\|').replace('\n', ' ')


def arssida(ar, docs_dir):
    rader = sorted(((uri, m) for uri, m in MOTIONER.values() if m['ar'] == ar), key=lambda x: x[1]['beteckning'])
    ut = [UTAN_SOK + f'# Rikshemvärnstinget {ar}', '',
          f'{len(rader)} motioner och propositioner. {sammanfattning([m for _, m in rader])}.', '']
    if notis := notiser().get(ar):
        ut += ['!!! warning "Luckor i underlaget"', f'    {notis}', '']
    for fil, _, text in BESLUTSFILER:
        if (Path(docs_dir) / str(ar) / fil).exists():
            ut += [f'[{text}]({fil})', '']
    per_kategori = collections.defaultdict(list)
    for uri, m in rader:
        per_kategori[m.get('kategori') or 'Okänd kategori'].append((uri, m))
    for kat in sorted(per_kategori):
        ut += [f'## {kat}', '', '| Beteckning | Rubrik | Beslut |', '|---|---|---|']
        for uri, m in per_kategori[kat]:
            typ = ' *(proposition)*' if m.get('typ') == 'proposition' else ''
            ut.append(f'| [{m["beteckning"]}]({posixpath.relpath(uri, str(ar))}) | {cell(m["rubrik"])}{typ} | {beslut_text(m.get("beslut"))} |')
        ut.append('')
    return '\n'.join(ut)


def startsida(ar_lista, docs_dir):
    alla = [m for _, m in MOTIONER.values()]
    ut = ['# Motioner till Rikshemvärnstinget', '',
          f'Arkiv med {antal(len(alla))} motioner och propositioner. Sök med rutan uppe till höger, '
          'eller bläddra per tingsår och per [kategori och beslut](taggar.md).', '',
          '| Tingsår | Antal | Beslut | Tingets beslut |', '|---|---|---|---|']
    for a in ar_lista:
        m = [x for x in alla if x['ar'] == a]
        filer = ', '.join(f'[{namn}]({a}/{fil})' for fil, namn, _ in BESLUTSFILER if (Path(docs_dir) / str(a) / fil).exists())
        ofullst = ' [*(ofullständigt)*]({}/index.md)'.format(a) if a in notiser() else ''
        ut.append(f'| [{a}]({a}/index.md) | {antal(len(m))}{ofullst} | {sammanfattning(m)} | {filer} |')
    return '\n'.join(ut) + '\n'


@event_priority(100)  # före tags-pluginet, som läser page.meta['tags']
def on_page_markdown(markdown, page, config, files):
    meta = page.meta
    if not meta.get('id'):
        return markdown
    historisk = [t for t in meta.get('taggar', []) if t in HISTORISKA]
    page.meta['tags'] = [t for t in (meta.get('kategori'), beslut_text(meta.get('beslut')), *meta.get('taggar', []))
                         if t and t not in HISTORISKA]
    har = posixpath.dirname(page.file.src_uri)
    kedja = meta.get('beslutskedja', {})
    namn = {'hemvarnsradet': 'Hemvärnsrådet', 'rikshemvarnsradet': 'Rikshemvärnsrådet', 'utskottet': 'Utskottet',
            'tinget': 'Tinget', 'tillagg': 'Tillägg', 'tingsprotokollet': 'Tingsprotokollet'}
    relaterade = [f'[{r}]({posixpath.relpath(MOTIONER[r][0], har)})' if r in MOTIONER else r
                  for r in meta.get('relaterade', [])]
    info = [
        ('Tingsår', f'[{meta["ar"]}]({posixpath.relpath(f"{meta["ar"]}/index.md", har)})'),
        ('Typ', 'Proposition' if meta.get('typ') == 'proposition' else None),
        ('Kategori', meta.get('kategori', '') + ''.join(f' (ursprungligen {h})' for h in historisk)),
        ('Beslut', beslut_text(meta.get('beslut'))),
        ('Motionär', meta.get('motionar')),
        ('Förband/råd', meta.get('forband')),
        ('Datum', meta.get('datum')),
        ('Uppföljning', f'{u["arbetslage"]} % genomfört ({u["redovisad"]})' if 'arbetslage' in (u := meta.get('uppfoljning') or {})
                        else f'redovisad vid {u["redovisad"]}, se nedan' if u else None),
        ('Relaterade', ', '.join(relaterade)),
        ('Original', f'[{meta["original"]}]({meta["original"]})' if meta.get('original') else None),
        ('Att granska', '; '.join(meta.get('granska', []))),
    ]
    rader = [f'- **{k}:** {cell(v)}' for k, v in info if v]
    if kedja:
        rader += ['', '??? note "Beslutskedja"', ''] + [f'    - **{namn.get(k, k)}:** {cell(v)}' for k, v in kedja.items()]
    rubrik, _, resten = markdown.partition('\n')
    rubrik = rubrik.rstrip(' .') + f' ({meta["ar"]})'  # samma beteckning finns flera år; syns i sökträffar och på taggsidan
    return '\n'.join([rubrik, '', *rader, '', resten])
