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
p = re.sub(r'<script defer src="/play98/social98-[0-9a-f]+\\.js"></script>', '', p); prof.write_text(p.replace('</body>', tag + '</body>'))
# schede: film locali autorizzati (/local-video/<slug>.html con sessione profili) e pagine serie anime generate
films = 0
for f in sorted((pub / 'local-video').glob('*.html')):
    t = f.read_text()
    if not re.fullmatch(r'[a-z0-9-]+\.html', f.name) or '/spazio27/session.js' not in t or '<h1' not in t or t.count('</body>') != 1: continue
    t = re.sub(r'<script defer src="/play98/social98-[0-9a-f]+\.js"></script>', '', t)
    f.write_text(t.replace('</body>', tag + '</body>')); films += 1
assert films >= 1, 'nessuna scheda film'
ap = root / 'anime-pages.mjs'; a = ap.read_text()
a = re.sub(r'<script defer src="/play98/social98-[0-9a-f]+\.js"></script>', '', a)
assert a.count('</body>') == 1 and '/spazio27/session.js' in a, 'anime-pages inatteso'
ap.write_text(a.replace('</body>', tag + '</body>'))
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
print(f'PASS Play98 installed: social98-{jh}.js su /profilo/, /play98/raccolta/, {films} schede film e pagine serie anime, social98-{ch}.css nel bundle')
