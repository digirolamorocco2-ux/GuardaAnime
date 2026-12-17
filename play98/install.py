"""Play98 - Social privato locale (aggiornamento 1). Applicare DOPO play97.
Aggiunge /play98/social98-<hash>.js (pannello nel /profilo/ + pagina /play98/raccolta/), CSS nel bundle unico.
Nessun server, nessuna API, nessun dato inviato; usa window.gaStore27 (profilo attivo e blocco PIN esistenti).
Uso: python3 play98/install.py <release_root>"""
from pathlib import Path
import hashlib, re, sys
root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
h14 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:14]
js = (here / 'social98.src.js').read_text(); jh = h14(js)
css = (here / 'social98.css').read_text(); ch = h14(css)
out = pub / 'play98'; out.mkdir(exist_ok=True)
(out / f'social98-{jh}.js').write_text(js); (out / f'social98-{ch}.css').write_text(css)
tag = f'<script defer src="/play98/social98-{jh}.js"></script>'
prof = pub / 'profilo' / 'index.html'; p = prof.read_text()
assert '/spazio27/session.js' in p and p.count('</body>') == 1, 'profilo inatteso'
if '/play98/social98-' not in p: prof.write_text(p.replace('</body>', tag + '</body>'))
# pagina raccolta condivisa: stessa testa del profilo (sessione, preferenze, marchio), corpo minimo
head = p[:p.index('<body')]
head = re.sub(r'<title>[^<]*</title>', '<title>Raccolta condivisa | Film e Serie TV</title>', head, count=1)
head = re.sub(r'<link rel="canonical"[^>]*>', '', head)
head = head.replace('<head>', '<head><meta name="robots" content="noindex">', 1)
(out / 'raccolta').mkdir(exist_ok=True)
(out / 'raccolta' / 'index.html').write_text(head + f'<body><main id="social98-shared"></main>{tag}</body></html>\n')
entry = root / 'play73-entry.mjs'; e = entry.read_text()
m = re.search(r'const DESIGN93=\[([^\]]*)\];', e); assert m
if 'social98-' not in m.group(1):
    e = e.replace(m.group(0), f'const DESIGN93=[{m.group(1)},"/play98/social98-{ch}.css"];', 1)
    mv = re.search(r"const V93='([0-9a-f]+)';", e); e = e.replace(mv.group(0), f"const V93='{h14(mv.group(1) + ch)}';", 1)
entry.write_text(e)
print(f'PASS Play98 installed: social98-{jh}.js su /profilo/ e /play98/raccolta/, social98-{ch}.css nel bundle')
