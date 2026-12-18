"""Play105 staging installer (C28). Run after Play104, before CSP99. No deployment, no auth changes.

- aggiunge play105-nav.css al bundle DESIGN93 (dopo Play104);
- link statico al portale sulle altre pagine con header.mast18: DISATTIVATO di default (C28). Con il link sulle pagine
  secondarie /anime/ a 360 px ha mostrato un salto intermittente (CLS 0,60-0,67 in 3 caricamenti su 33; 0 su 26 senza
  il link). Si riattiva solo per prove con PLAY105_LINK_PAGINE=1, finché non c'è una riserva di spazio collaudata;
- marca il modulo di ricerca come area «search» (role="search") dove esiste form#search.
Idempotente: rieseguirlo non duplica nulla.
"""
from pathlib import Path
import hashlib, os, re, sys

root = Path(sys.argv[1]); pub = root / "public"; here = Path(__file__).parent
css = (here / "play105-nav.css").read_text(encoding="utf-8")
h = hashlib.sha256(css.encode()).hexdigest()[:14]
out = pub / "play105"; out.mkdir(exist_ok=True)
for old in out.glob("nav-*.css"):
    old.unlink()
(out / f"nav-{h}.css").write_text(css, encoding="utf-8")

entry = root / "play73-entry.mjs"; s = entry.read_text()
m = re.search(r"const DESIGN93=\[([^\]]*)\];", s)
assert m and "/play104/mobile-" in m.group(1), "Play104 CSS missing: run play104/install.py first"
current = f'"/play105/nav-{h}.css"'
if current not in m.group(1):
    parts = re.sub(r',"/play105/nav-[0-9a-f]+\.css"', '', m.group(1))
    s = s.replace(m.group(0), f"const DESIGN93=[{parts},{current}];", 1)
    v = re.search(r"const V93='([0-9a-f]+)';", s)
    assert v, "bundle version missing"
    s = s.replace(v.group(0), f"const V93='{hashlib.sha256((v.group(1) + h).encode()).hexdigest()[:14]}';", 1)
    entry.write_text(s)

LINK = ('<a class="play104-portal-link" href="https://digirolamorocco.com/" '
        'aria-label="Torna alla Home Digirolamo Rocco">Home Digirolamo Rocco</a>')
SEZIONI = {f"{d}/index.html": ("extra" if d in ("cinema", "serie-tv") else "catalogo" if d == "anime" else "vista")
           for d in ("anime", "cinema", "serie-tv", "novita", "calendario", "prossimamente", "preferiti")}
pages_link = pages_role = 0
for page in sorted(pub.rglob("*.html")):
    t = page.read_text(encoding="utf-8"); orig = t
    head = re.search(r'<header class="mast18"[^>]*>', t)
    if os.environ.get("PLAY105_LINK_PAGINE") == "1" and head and "play104-portal-link" not in t:
        t = t[:head.end()] + LINK + t[head.end():]
    t = re.sub(r'<form class="search" id="search"(?![^>]*\brole=)', '<form class="search" id="search" role="search"', t, count=1)
    # C30: marca le pagine di sezione (rc14 nasconde #ga17home) per la regola 5 del CSS; esclusi Home e /profilo/.
    rel = page.relative_to(pub).as_posix()
    if rel in SEZIONI and "data-p105-sezione" not in t:
        # "extra": pagine in cui rc14 aggiunge anche .rc14-section prima di #browseView (cinema, serie-tv).
        t = re.sub(r"<html\b", f'<html data-p105-sezione="{SEZIONI[rel]}"', t, count=1)
    if t != orig:
        pages_link += ("play104-portal-link" in t) and ("play104-portal-link" not in orig)
        pages_role += ('role="search"' in t) and ('role="search"' not in orig)
        page.write_text(t, encoding="utf-8")
print(f"PASS Play105: CSS nav-{h}.css nel bundle; link portale aggiunto a {pages_link} pagine; role=search su {pages_role} pagine; auth invariata")
