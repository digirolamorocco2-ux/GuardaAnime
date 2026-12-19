"""Play107 — controlli strutturali e installer isolato.

Uso: python3 play107/test_play107.py
Non usa rete, non esegue deploy e non modifica il repository.
"""
from pathlib import Path
import hashlib, re, subprocess, sys, tempfile

here = Path(__file__).resolve().parent
css = (here / "play107.css").read_text(encoding="utf-8")
inst = (here / "install.py").read_text(encoding="utf-8")
apply = (here.parent / "scripts" / "apply-play92-97.sh").read_text(encoding="utf-8")

# Contenuto CSS richiesto.
for needle in (
    ':focus-visible', 'form#search:focus-within', 'var(--pe-focus',
    'article.card h3>button.open', ':is(.grid,.ga-shelf-track) .card:has(img.posterUnavailable) .info',
    '.official19 .collection-row:not(.ga-shelf-track) .card:has(img.posterUnavailable) .info',
    '.card .info', 'min-height:44px', 'min-height:24px',
    '@media (max-width:600px),(pointer:coarse)', 'prefers-reduced-motion:reduce',
    '::after', 'overflow-wrap:anywhere',
):
    assert needle in css, f"regola Play107 mancante: {needle}"

# Nessun cambio di identità o di comportamento vietato.
for banned in ("@import", "url(", "@font-face", "display:none", "visibility:hidden", "overflow-x:hidden"):
    assert banned not in css, f"Play107 non deve contenere {banned}"
for banned in ("session27", "gaStore27", "localStorage", "fetch(", "cookie", "wrangler", "deploy-release"):
    assert banned not in inst, f"Play107 non deve toccare {banned}"

# L'installer non tocca Worker, bundle, CSP o altri file.
assert "DESIGN93" not in inst and "play73-entry" not in inst and "csp99.py" not in inst.lower() and "http-equiv" not in inst.lower()
assert "apply-play92-97" not in inst
# Aggancio unico nella catena di installazione, dopo Play105 e prima di CSP99.
p105 = apply.index("play105/install.py")
p107 = apply.index("play107/install.py")
pcsp = apply.index("play99/csp99.py")
assert p105 < p107 < pcsp, "Play107 deve essere tra Play105 e CSP99"
assert apply.count("play107/install.py") == 1

with tempfile.TemporaryDirectory() as d:
    root = Path(d); pub = root / "public"
    (pub / "anime").mkdir(parents=True)
    (pub / "profilo").mkdir(parents=True)
    (pub / "altro").mkdir(parents=True)
    csp = '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; style-src \'self\'">'
    home = (f'<!doctype html><html lang="it" data-ga-home data-dr-play="true"><head>{csp}'
            f'<link rel="stylesheet" href="/play55.css"></head><body><main>Home</main></body></html>')
    anime = ('<!doctype html><html data-p105-sezione="catalogo" lang="it" data-dr-play="true"><head>'
             '<link rel="stylesheet" href="/play93/r.css?v=x"><link rel="stylesheet" href="/play78/refine.css">'
             '</head><body><main>Catalogo</main></body></html>')
    profilo = (f'<!doctype html><html lang="it" data-dr-play="true"><head>{csp}</head>'
               '<body><main>Profilo</main></body></html>')
    altro = '<!doctype html><html lang="it"><head></head><body>Altra pagina</body></html>'
    for rel, text in (("index.html", home), ("anime/index.html", anime),
                      ("profilo/index.html", profilo), ("altro/index.html", altro)):
        (pub / rel).write_text(text, encoding="utf-8")

    first = {rel: (pub / rel).read_text(encoding="utf-8") for rel in
             ("index.html", "anime/index.html", "profilo/index.html", "altro/index.html")}
    subprocess.run([sys.executable, str(here / "install.py"), str(root)], check=True)
    h = hashlib.sha256(css.encode()).hexdigest()[:14]
    files = list((pub / "play107").glob("play107-*.css"))
    assert len(files) == 1 and files[0].name == f"play107-{h}.css"
    assert files[0].read_text(encoding="utf-8") == css
    link = f'<link rel="stylesheet" href="/play107/play107-{h}.css" data-p107="1">'
    for rel in ("index.html", "anime/index.html", "profilo/index.html"):
        t = (pub / rel).read_text(encoding="utf-8")
        assert t.count('data-p107="1"') == 1 and t.count(link) == 1, rel
        assert t.index(link) < t.lower().index("</head>"), rel
        if csp in first[rel]:
            assert csp in t, f"CSP modificata in {rel}"
        assert first[rel].split("</head>")[1] == t.split("</head>")[1], f"body modificato in {rel}"
    t = (pub / "anime/index.html").read_text(encoding="utf-8")
    assert t.index('/play93/r.css') < t.index(link) < t.lower().index("</head>")
    assert (pub / "altro/index.html").read_text(encoding="utf-8") == first["altro/index.html"]

    second = {rel: (pub / rel).read_text(encoding="utf-8") for rel in
              ("index.html", "anime/index.html", "profilo/index.html", "altro/index.html")}
    subprocess.run([sys.executable, str(here / "install.py"), str(root)], check=True)
    for rel in second:
        assert (pub / rel).read_text(encoding="utf-8") == second[rel], f"non idempotente: {rel}"
    assert len(list((pub / "play107").glob("play107-*.css"))) == 1

print("PASS Play107: CSS strutturale, aggancio nella catena, installer isolato e idempotenza")
