"""Play107 installer. Run after Play105, before CSP99. No deployment, no network.

- copia play107.css in public/play107/play107-<hash>.css;
- aggiunge un solo <link> stesso-origine prima di </head> in ogni pagina costruita
  che ha html[data-dr-play="true"]; non modifica il resto dell'HTML;
- rimuove il link precedente e i vecchi file play107-*.css;
- idempotente: una seconda esecuzione non cambia nulla.
"""
from pathlib import Path
import hashlib, re, sys

root = Path(sys.argv[1]); pub = root / "public"; here = Path(__file__).parent
assert (pub / "index.html").is_file(), "public/index.html missing: pass a built Play tree"
css = (here / "play107.css").read_text(encoding="utf-8")
h = hashlib.sha256(css.encode()).hexdigest()[:14]
out = pub / "play107"; out.mkdir(exist_ok=True)
for old in out.glob("play107-*.css"):
    old.unlink()
(out / f"play107-{h}.css").write_text(css, encoding="utf-8")

LINK_RE = re.compile(r'<link\b[^>]*\bdata-p107="1"[^>]*>\s*', re.I)
HTML_RE = re.compile(r'<html\b[^>]*\bdata-dr-play="true"[^>]*>', re.I)
HEAD_RE = re.compile(r'</head\s*>', re.I)
LINK = f'<link rel="stylesheet" href="/play107/play107-{h}.css" data-p107="1">'
pages = skipped = 0

for page in sorted(pub.rglob("*.html")):
    t = page.read_text(encoding="utf-8")
    if not HTML_RE.search(t):
        skipped += 1
        continue
    head = HEAD_RE.search(t)
    assert head, f"Play page without </head>: {page.relative_to(pub)}"
    t = LINK_RE.sub("", t)
    head = HEAD_RE.search(t)
    assert head, f"Play page without </head> after cleanup: {page.relative_to(pub)}"
    t = t[:head.start()] + LINK + "\n" + t[head.start():]
    assert t.count('data-p107="1"') == 1, f"duplicate Play107 link: {page.relative_to(pub)}"
    page.write_text(t, encoding="utf-8")
    pages += 1

assert pages > 0, "no built Play pages found"
print(f"PASS Play107: play107-{h}.css; link aggiunto a {pages} pagine Play; {skipped} pagine non Play ignorate")
