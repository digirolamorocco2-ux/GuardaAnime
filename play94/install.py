"""Play94: Castle House design system v2 + original SVG icon system. Apply AFTER play92 and play93 --design.
 - castle94.css joins the existing single /play93/r.css bundle (no extra request); bundle version updated.
 - ui94.js (deferred, read-only) loaded right after the i18n script.
No account, storage, media, route, binding or Durable Object change.
Usage: python3 play94/install.py <release_root>
"""
from pathlib import Path
import hashlib, re, sys
root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
out = pub / 'play94'; out.mkdir(exist_ok=True)
css = (here / 'castle94.css').read_text(); ch = hashlib.sha256(css.encode()).hexdigest()[:14]
(out / f'castle94-{ch}.css').write_text(css)
js = (here / 'ui94.src.js').read_text(); jh = hashlib.sha256(js.encode()).hexdigest()[:14]
(out / f'ui94-{jh}.js').write_text(js)
entry = root / 'play73-entry.mjs'; e = entry.read_text()
m = re.search(r'const DESIGN93=("[^"]*");', e); assert m and m.group(1) != '""', 'play93 --design required'
e = e.replace(m.group(0), f'const DESIGN93=[{m.group(1)},"/play94/castle94-{ch}.css"];', 1)
old = 'if(DESIGN93)files.push(DESIGN93);'; assert e.count(old) == 1
e = e.replace(old, 'for(const f of [].concat(DESIGN93||[]))files.push(f);')
mv = re.search(r"const V93='([0-9a-f]+)';", e); assert mv
nv = hashlib.sha256((mv.group(1) + ch).encode()).hexdigest()[:14]
e = e.replace(mv.group(0), f"const V93='{nv}';", 1)
mi = re.search(r'<script defer src=\\?"/play93/(i18n-[0-9a-f]+\.js)\\?"></script>', e); assert mi, 'i18n injection not found'
# un solo file: strato lingue (invariato) + icone/contrasto, nello stesso ordine di esecuzione
both = (pub / 'play93' / mi.group(1)).read_text() + '\n;\n' + js
bh = hashlib.sha256(both.encode()).hexdigest()[:14]
(out / f'ui-{bh}.js').write_text(both)
e = e.replace(mi.group(0), f'<script defer src="/play94/ui-{bh}.js"></script>', 1)
entry.write_text(e)
print(f'PASS Play94 installed: castle94-{ch}.css in bundle v={nv}, ui-{bh}.js (i18n + ui94, 1 richiesta)')
