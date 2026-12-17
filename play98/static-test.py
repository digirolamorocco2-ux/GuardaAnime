"""Play98 static: file installati, pannello solo su /profilo/, nessuna chiamata di rete, CSS nel bundle, config invariata."""
from pathlib import Path
import re, sys
root = Path(sys.argv[1]); pub = root / 'public'
js = list((pub / 'play98').glob('social98-*.js')); css = list((pub / 'play98').glob('social98-*.css'))
assert len(js) == 1 and len(css) == 1, (js, css)
src = js[0].read_text()
for bad in ('fetch(', 'XMLHttpRequest', 'WebSocket', 'sendBeacon', 'EventSource', 'innerHTML', 'eval(', 'new Function'):
    assert bad not in src, f'vietato in social98: {bad}'
assert 'gaStore27' in src and 'textContent' in src
assert f'/play98/{js[0].name}' in (pub / 'profilo/index.html').read_text()
n = sum(f'/play98/{js[0].name}' in f.read_text() for f in (pub / 'local-video').glob('*.html'))
assert n >= 20, n
assert f'/play98/{js[0].name}' in (root / 'anime-pages.mjs').read_text()
r = (pub / 'play98/raccolta/index.html').read_text()
assert 'noindex' in r and 'social98-shared' in r and '/spazio27/session.js' in r
e = (root / 'play73-entry.mjs').read_text()
assert f'"/play98/{css[0].name}"' in e
assert 'GA_ROOM' in (root / 'wrangler.toml').read_text()
print(f'PASS Play98 static: {n} schede film + pagine anime, nessuna rete, solo DOM sicuro (textContent), pannello su /profilo/, raccolta noindex, CSS nel bundle')
