"""Play118: contrasto dei testi sulle pagine chiare.

`local-video/style19.css` e le variabili `--panel`/`--pe-*` arrivano dal tema scuro:
sulle pagine chiare i pannelli "Guarda qui" restavano scuri con testo scuro, i
riepiloghi diventavano menta su bianco e la numerazione "Pagina N" grigio chiaro.
Il foglio si aggiunge per ultimo nell'<head>, dopo ogni altro CSS.

Idempotente. Uso: python3 play118/install.py <release_root>
"""
import shutil
import sys
from pathlib import Path

src = Path(__file__).parent
pub = Path(sys.argv[1]) / "public"
LINK = '<link rel="stylesheet" href="/play118/contrast.css">'

out = pub / "play118"
out.mkdir(exist_ok=True)
shutil.copy2(src / "contrast.css", out / "contrast.css")

pages = 0
for f in sorted(pub.rglob("*.html")):
    t = f.read_text(encoding="utf-8")
    if LINK in t:
        continue
    if "</head>" not in t:
        continue
    f.write_text(t.replace("</head>", LINK + "</head>", 1), encoding="utf-8")
    pages += 1

print(f"PASS Play118: foglio di contrasto aggiunto su {pages} pagine")
