"""Static checks for Play93 (after install.py on the same release root, play92 applied before)."""
from pathlib import Path
import json, re, subprocess, sys, tomllib

root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
e = (root / 'play73-entry.mjs').read_text()
assert 'export { FilmRoom };' in e and e.count('export default') == 1 and 'cache92(editorial(' in e
assert "pathname==='/play93/r.css'" in e and 'LAYERS93' in e and "el.remove()" in e
layers = json.loads(re.search(r'const LAYERS93=(\[[^\]]*\])', e)[1])
assert layers == sorted(p.parent.name[4:] for p in pub.glob('play[0-9][0-9]/refine.css')), 'bundle must cover every refine layer'
i18n = list((pub / 'play93').glob('i18n-*.js')); assert len(i18n) == 1
src = i18n[0].read_text()
for banned in ('localStorage.setItem', 'sessionStorage', 'document.cookie=', 'indexedDB', 'fetch('):
    assert banned not in src, f'i18n must be read-only: {banned}'
assert 'document.documentElement.lang=lang' in src
# Play94 unisce lo strato lingue con le icone in /play94/ui-*.js: deve contenere il sorgente i18n invariato
merged = list((pub / 'play94').glob('ui-*.js')) if (pub / 'play94').is_dir() else []
assert f'/play93/{i18n[0].name}' in e or (len(merged) == 1 and f'/play94/{merged[0].name}' in e and merged[0].read_text().startswith(src)), 'i18n non caricato'
d = json.loads((here / 'dict.json').read_text())
for k in ('Play', 'Play Home'): assert k not in d['exact'] and k not in d['attr_exact'], 'brand labels stay'
for table in ('exact', 'attr_exact'):
    for it, (en, es) in d[table].items():
        assert en.strip() and es.strip(), it
        for ch in ('↗', '→', '›', '‹', '▶', '☆', '＋', '✦', '◉'):
            assert (ch in it) == (ch in en) == (ch in es), (it, ch)
for re_, en, es in d['patterns'] + d['attr_patterns']:
    n = re.compile(re_).groups
    for t in (en, es): assert set(re.findall(r'\$(\d)', t)) <= {str(i) for i in range(1, n + 1)}, (re_, t)
assert "/Successivo|Next|Siguiente/.test(" in (pub / 'local-video/player19.js').read_text()
assert 'Japanese classics|Clásicos japoneses' in (pub / 'film/accesso.js').read_text()
design = list((pub / 'play93').glob('castle-*.css'))
if design:
    css = design[0].read_text()
    assert 'barlowcondensed' not in css and css.count('@font-face') == 1 and 'font-display:optional' in css
    assert (pub / 'play93/castle-mark.svg').is_file() and (pub / 'play93/castle-icon.svg').is_file()
    assert f'/play93/{design[0].name}' in e
for f in (root / 'play73-entry.mjs', i18n[0]): subprocess.run(['node', '--check', str(f)], check=True)
c = tomllib.loads((root / 'wrangler.toml').read_text())
assert c['main'] == 'play73-entry.mjs' and c['migrations'] == [{'tag': 'ga-film-room-1', 'new_sqlite_classes': ['FilmRoom']}]
print(f'PASS Play93 static: {len(layers)} layers bundled, read-only i18n ({len(d["exact"])}+{len(d["attr_exact"])} strings, '
      f'{len(d["patterns"]) + len(d["attr_patterns"])} patterns), legacy checks neutral, design={bool(design)}, config/DO unchanged')
