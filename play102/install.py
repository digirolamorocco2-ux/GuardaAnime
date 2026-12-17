"""Play102 - strato grafico Castle House Fluent (blu notte, oro). Solo CSS nel bundle unico /play93/r.css.
Applicare dopo Play101 e prima di csp99. Uso: python3 play102/install.py <release_root>"""
from pathlib import Path
import hashlib, re, sys
root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
h14 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:14]
css = (here / 'castle102.css').read_text(); ch = h14(css)
assert 'backdrop-filter:' not in css.replace('backdrop-filter (','')
(pub / 'play102').mkdir(exist_ok=True); (pub / 'play102' / f'castle102-{ch}.css').write_text(css)
entry = root / 'play73-entry.mjs'; e = entry.read_text()
m = re.search(r'const DESIGN93=\[([^\]]*)\];', e); assert m
lst = re.sub(r',"/play102/castle102-[0-9a-f]+\.css"', '', m[1])
e = e.replace(m[0], f'const DESIGN93=[{lst},"/play102/castle102-{ch}.css"];', 1)
mv = re.search(r"const V93='([0-9a-f]+)';", e); e = e.replace(mv[0], f"const V93='{h14(mv[1] + ch)}';", 1)
entry.write_text(e)
print(f'PASS Play102 installed: castle102-{ch}.css ultimo strato del bundle (nessun backdrop-filter)')
