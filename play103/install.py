"""Play103 - banner cinematografico, barra, player (CSS, ultimo strato del bundle /play93/r.css)
e tema automatico predefinito: senza scelta salvata segue il tema del sistema (preferences58.js supporta già «auto»).
Applicare dopo Play102 e prima di csp99. Uso: python3 play103/install.py <release_root>"""
from pathlib import Path
import hashlib, re, sys
root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
h14 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:14]
css = (here / 'castle103.css').read_text(); ch = h14(css)
assert 'backdrop-filter' not in css
(pub / 'play103').mkdir(exist_ok=True); (pub / 'play103' / f'castle103-{ch}.css').write_text(css)
entry = root / 'play73-entry.mjs'; e = entry.read_text()
m = re.search(r'const DESIGN93=\[([^\]]*)\];', e); assert m and 'castle102' in m[1], 'Play102 mancante'
lst = re.sub(r',"/play103/castle103-[0-9a-f]+\.css"', '', m[1])
e = e.replace(m[0], f'const DESIGN93=[{lst},"/play103/castle103-{ch}.css"];', 1)
mv = re.search(r"const V93='([0-9a-f]+)';", e); e = e.replace(mv[0], f"const V93='{h14(mv[1] + ch)}';", 1)
entry.write_text(e)
pref = pub / 'preferences58.js'; p = pref.read_text()
old = "themes.includes(previous)?previous:'classic'"; new = "themes.includes(previous)?previous:(previous?'classic':'auto')"
if new not in p:
    assert p.count(old) == 1, 'preferences58.js: punto di modifica non trovato'
    pref.write_text(p.replace(old, new, 1))
print(f'PASS Play103 installed: castle103-{ch}.css + tema automatico predefinito (scelte salvate rispettate)')
