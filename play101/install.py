"""Play101 - Banner Home dinamico. Applicare DOPO Play98 e PRIMA di csp99 (la catena lo fa).
Titoli: SOLO film locali autorizzati = pagine /local-video/<slug>.html con sezione "crediti-play" e copertina presente.
Novita: primo ciclo playNN/search.json in cui il titolo compare (dato del repository, nessuna data inventata).
Testi IT/EN/ES dalle descrizioni gia pubblicate in search.json. featured76Data e il test Play76 restano invariati.
Uso: python3 play101/install.py <release_root>"""
from pathlib import Path
import hashlib, html, json, re, sys
root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
h14 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:14]
# 1) indici per ciclo (novita)
cycles = sorted((int(m[1]), p) for p in pub.glob('play*/search.json') if (m := re.fullmatch(r'play(\d+)', p.parent.name)))
first, desc = {}, {}
for n, p in cycles:
    for x in json.loads(p.read_text()):
        if not isinstance(x, dict) or x.get('kind') != 'local': continue
        href = x.get('href', '')
        m = re.fullmatch(r'/local-video/(?:([a-z0-9-]+)(?:\.html)?|catalogo#([a-z0-9-]+))', href)
        if not m: continue
        slug = m[1] or m[2]
        first.setdefault(slug, n)
        desc[slug] = {'it': x.get('desc', ''), 'en': x.get('desc_en', ''), 'es': x.get('desc_es', ''), 'provider': x.get('provider', '')}
first = {k: (0 if v == min(n for n, _ in cycles) else v) for k, v in first.items()}  # presenti dal primo indice = base
# 1b) manifesti dei cicli che hanno aggiunto film con pagina propria (repository): il ciclo piu recente vince
for n in (79, 82):
    mf = here.parent / f'play{n}' / 'local.json'
    if mf.is_file():
        data = json.loads(mf.read_text())
        for x in (data if isinstance(data, list) else [data]):
            if isinstance(x, dict) and re.fullmatch(r'[a-z0-9-]+', str(x.get('slug', ''))):
                first[x['slug']] = n
# 2) titoli autorizzati
items = []
for page in sorted((pub / 'local-video').glob('*.html')):
    slug = page.stem
    if not re.fullmatch(r'[a-z0-9-]+', slug): continue
    s = page.read_text(errors='ignore')
    if 'crediti-play' not in s: continue
    poster = next((f'/local-video/{slug}.{e}' for e in ('webp', 'jpg') if (pub / 'local-video' / f'{slug}.{e}').is_file()), None)
    t = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    if not poster or not t: continue
    title = html.unescape(re.sub(r'<[^>]+>', '', t[1])).strip()
    d = desc.get(slug) or desc.get(re.sub(r'-\d+$', '', slug)) or {}
    items.append({'slug': slug, 'title': title[:90], 'href': f'/local-video/{slug}.html', 'poster': poster,
                  'creditHref': f'/local-video/{slug}.html#crediti-play',
                  'story': {k: (d.get(k) or d.get('it') or '')[:240] for k in ('it', 'en', 'es')}, 'cycle': first.get(slug, 0)})
assert len(items) >= 10, f'troppo pochi titoli autorizzati: {len(items)}'
items.sort(key=lambda x: (-x['cycle'], x['slug']))
payload = json.dumps(items, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
js = (here / 'hero101.src.js').read_text(); jh = h14(js); css = (here / 'hero101.css').read_text(); ch = h14(css)
out = pub / 'play101'; out.mkdir(exist_ok=True)
(out / f'hero101-{jh}.js').write_text(js); (out / f'hero101-{ch}.css').write_text(css)
pages = 0
for f in pub.rglob('*.html'):
    s = f.read_text(errors='surrogateescape')
    if 'data-play76-featured' not in s or s.count('</body>') != 1: continue
    s = re.sub(r'<script type="application/json" id="featured101Data">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<script defer src="/play101/hero101-[0-9a-f]+\.js"></script>', '', s)
    s = s.replace('</body>', f'<script type="application/json" id="featured101Data">{payload}</script><script defer src="/play101/hero101-{jh}.js"></script></body>')
    f.write_text(s, errors='surrogateescape'); pages += 1
assert pages >= 1
entry = root / 'play73-entry.mjs'; e = entry.read_text()
m = re.search(r'const DESIGN93=\[([^\]]*)\];', e); assert m
lst = re.sub(r',"/play101/hero101-[0-9a-f]+\.css"', '', m[1])
e = e.replace(m[0], f'const DESIGN93=[{lst},"/play101/hero101-{ch}.css"];', 1)
mv = re.search(r"const V93='([0-9a-f]+)';", e); e = e.replace(mv[0], f"const V93='{h14(mv[1] + ch)}';", 1)
entry.write_text(e)
newest = [x['title'] for x in items[:3]]
print(f'PASS Play101 installed: {len(items)} titoli autorizzati nel banner su {pages} pagine; novita: {newest}; hero101-{jh}.js, hero101-{ch}.css nel bundle')
