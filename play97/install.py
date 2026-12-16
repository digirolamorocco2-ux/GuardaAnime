"""Play97 - Identita "Film e Serie TV" + allineamento editoriale al portale. Applicare DOPO play96.
 - Nome pubblico: GuardaAnime / Play -> "Film e Serie TV" (IT), "Films & TV Series" (EN), "Películas y Series de TV" (ES)
   in titoli, metadati SEO, marchio, testi, condivisione, privacy, pagine anime generate, dizionario i18n.
 - Identificativi tecnici INVARIATI: IndexedDB GuardaAnimeCatalog, chiavi guardaanime.progress.*, ga.*,
   evento guardaanime-cast-ready, formato backup GuardaAnime-27, dati crittografici GuardaAnime/registro,
   domini *.workers.dev, controllo hostname guardaanime., Worker, repository, route, binding, Durable Object.
 - castle97.css entra nel bundle unico /play93/r.css (nessuna richiesta in piu).
 - brand97.js sostituisce /play73/editorial.js (stesso ruolo, nome localizzato).
Uso: python3 play97/install.py <release_root>
"""
from pathlib import Path
import hashlib, re, sys

root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
IT, EN, ES = 'Film e Serie TV', 'Films & TV Series', 'Películas y Series de TV'
h14 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:14]
changed = {}

# File da NON toccare: titoli anime reali ("Play" e un titolo), etichetta del pulsante play del player,
# vecchio strato marchio (sostituito da brand97), dati JSON grezzi di catalogo.
SKIP = re.compile(r'(^data/anime-[^/]*\.json$|^play77/player\.js$|^play73/editorial\.js$|^spazio27/front-4925fe19d308d1\.js$)')  # RC legacy immutabile
TEXT = {'.html', '.js', '.json', '.webmanifest', '.xml', '.txt'}

PROTECT = ['GuardaAnimeCatalog', 'GuardaAnime/registro', 'GuardaAnime-27']
def ga(s):
    for i, p in enumerate(PROTECT): s = s.replace(p, f'\x00{i}\x00')
    s = s.replace("'GuardaAnime-'+", "'Film-e-Serie-TV-'+").replace('GuardaAnime-progressi.json', 'Film-e-Serie-TV-progressi.json')
    s = s.replace('GuardaAnime-Registro-Diritti', 'Film-e-Serie-TV-Registro-Diritti')
    s = s.replace('Scegli un backup GuardaAnime.', 'Scegli un backup di ' + IT + '.')
    s = s.replace('GUARDAANIME', IT.upper()).replace('GuardaAnime', IT)
    for i, p in enumerate(PROTECT): s = s.replace(f'\x00{i}\x00', p)
    return s

RULES = [  # (regex, sostituzione) - marchio precedente "Play", mai il verbo/pulsante
    (r"home:\{it:'Play · Home',en:'Play · Home',es:'Play · Inicio'\}", f"home:{{it:'{IT} · Home',en:'{EN} · Home',es:'{ES} · Inicio'}}"),
    (r'\bon Play\b', 'on ' + EN), (r'\bby Play\b', 'by ' + EN),
    (r'\ben Play\b', 'en ' + ES), (r'\bPlay no aloja\b', ES + ' no aloja'),
    (r'\bsu Play\b', 'su ' + IT),
    (r' \| RC28\.5(?=[<"])', ''),
    (r'(\s[|·]\s)Play(?=["\'<\n]|$)', r'\g<1>' + IT),
    (r'(?<=[>"\'])Play(?=\s·\s)', IT),
    (r'>Play<', '>' + IT + '<'), (r'(◀[\s　]*)Play(?=<)', r'\g<1>' + IT),
    (r'content="Play"', f'content="{IT}"'), (r'"provider":"Play"', f'"provider":"{IT}"'),
    (r'aria-label="Play Home"', f'aria-label="{IT} · Home"'), (r'aria-label="Play"', f'aria-label="{IT}"'),
]
DICT_ADD = (f'"{IT}":["{EN}","{ES}"],"{IT} · Home":["{EN} · Home","{ES} · Inicio"],'
            f'"Scoperta legale":["Legal discovery","Descubrimiento legal"],')

# 1) play55: sincronizzazione del marchio con il nome localizzato (prima delle regole generiche)
p55 = pub / 'play55.js'; s = p55.read_text()
old55 = (" if(brand&&brand.textContent!=='Play')brand.textContent='Play';\n"
         " const b=q('.brand18');if(b&&b.getAttribute('aria-label')!=='Play Home')b.setAttribute('aria-label','Play Home');\n"
         " if(document.title.includes('GuardaAnime'))document.title=document.title.replaceAll('GuardaAnime','Play');\n")
assert s.count(old55) == 1, 'play55 sync non trovato'
new55 = (f" const N=(window.drBrand97&&window.drBrand97.name)||'{IT}',H=N+' · '+((window.drBrand97&&window.drBrand97.lang)==='es'?'Inicio':'Home');\n"
         " if(brand&&brand.textContent!==N)brand.textContent=N;\n"
         " const b=q('.brand18');if(b&&b.getAttribute('aria-label')!==H)b.setAttribute('aria-label',H);\n")
s = s.replace(old55, new55); p55.write_text(s); changed['play55.js'] = 1

# 2) Regole testuali su tutto l'albero pubblico
for f in sorted(pub.rglob('*')):
    if not f.is_file() or f.suffix not in TEXT: continue
    rel = f.relative_to(pub).as_posix()
    if SKIP.search(rel) or f.stat().st_size > 8_000_000: continue
    s0 = f.read_text(errors='surrogateescape'); s = ga(s0)
    for rx, to in RULES: s = re.sub(rx, to, s)
    if 'const D={"exact":{' in s and DICT_ADD not in s:
        s = s.replace('const D={"exact":{', 'const D={"exact":{' + DICT_ADD, 1)
    if s != s0: f.write_text(s, errors='surrogateescape'); changed[rel] = 1

# 3) Pagine anime generate dal Worker
ap = root / 'anime-pages.mjs'
if ap.exists():
    s0 = ap.read_text(); s = ga(s0)
    for rx, to in RULES: s = re.sub(rx, to, s)
    if s != s0: ap.write_text(s); changed['anime-pages.mjs'] = 1

# 4) Nuovo strato marchio + CSS editoriale nel bundle
out = pub / 'play97'; out.mkdir(exist_ok=True)
bj = (here / 'brand97.src.js').read_text(); bh = h14(bj); (out / f'brand97-{bh}.js').write_text(bj)
css = (here / 'castle97.css').read_text(); ch = h14(css); (out / f'castle97-{ch}.css').write_text(css)

entry = root / 'play73-entry.mjs'; e = entry.read_text()
def once(a, b):
    global e
    assert e.count(a) == 1, f'entry: {a[:60]}'
    e = e.replace(a, b, 1)
once("const rename=s=>s.replace(/\\bguarda\\s*anime\\b(?![.-][\\w])/gi,'Play');",
     f"const BRAND97='{IT}';const rename=s=>s.replace(/\\bguarda\\s*anime\\b(?![.-][\\w])/gi,BRAND97).replace(/(\\s[|·]\\s)Play$/,'$1'+BRAND97).replace(/^Play(\\s·\\s)/,BRAND97+'$1').replace(/^Play$/,BRAND97);")
once('<script defer src="/play73/editorial.js"></script>', f'<script defer src="/play97/brand97-{bh}.js"></script>')
once(".on('title',", f".on('script[src=\"/play73/editorial.js\"]',{{element(el){{el.setAttribute('src','/play97/brand97-{bh}.js')}}}})\n  .on('title',")
n_html = 0
for f in pub.rglob('*.html'):
    t = f.read_text(errors='surrogateescape')
    if '/play73/editorial.js' in t:
        f.write_text(t.replace('/play73/editorial.js', f'/play97/brand97-{bh}.js'), errors='surrogateescape'); n_html += 1
print(f'  strato marchio aggiornato in {n_html} pagine HTML')
once(".on('.brand24,.logo28',{element(el){el.setInnerContent('Play');el.setAttribute('aria-label','Play');",
     ".on('.brand24,.logo28',{element(el){el.setInnerContent(BRAND97);el.setAttribute('aria-label',BRAND97+' · Home');")
once(".on('.brand18 strong',{element(el){el.setInnerContent('Play')}})", ".on('.brand18 strong',{element(el){el.setInnerContent(BRAND97)}})")
once(".on('.brand18[aria-label]',{element(el){el.setAttribute('aria-label','Play')}})", ".on('.brand18[aria-label]',{element(el){el.setAttribute('aria-label',BRAND97+' · Home')}})")
m = re.search(r'const DESIGN93=\[([^\]]*)\];', e); assert m
e = e.replace(m.group(0), f'const DESIGN93=[{m.group(1)},"/play97/castle97-{ch}.css"];', 1)
mv = re.search(r"const V93='([0-9a-f]+)';", e); assert mv
e = e.replace(mv.group(0), f"const V93='{h14(mv.group(1) + ch + bh)}';", 1)

# 5) File con hash nel nome modificati: nuovo hash, vecchio file rimosso, riferimenti aggiornati
texts = [p for p in pub.rglob('*') if p.is_file() and (p.suffix in TEXT | {'.css'} or p.name in ('_headers', '_redirects'))]
for rel in list(changed):
    mh = re.search(r'^(.*-)([0-9a-f]{14})(\.(?:js|css))$', rel)
    if not mh: continue
    f = pub / rel; s = f.read_text(errors='surrogateescape')
    nrel = f'{mh.group(1)}{h14(s)}{mh.group(3)}'
    if nrel == rel: continue
    (pub / nrel).write_text(s, errors='surrogateescape')
    f.unlink()  # sostituito: i riferimenti (HTML, Worker, _headers) puntano al nuovo nome
    a, b = '/' + rel, '/' + nrel; e = e.replace(a, b)
    for t in texts:
        if t.exists():
            ts = t.read_text(errors='surrogateescape')
            if a in ts: t.write_text(ts.replace(a, b), errors='surrogateescape')
    print(f'  rinominato {rel} -> {nrel}')
entry.write_text(e)
print(f'PASS Play97 installed: {len(changed)} file pubblici aggiornati, brand97-{bh}.js, castle97-{ch}.css nel bundle')
