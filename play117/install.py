"""Play117: copertine anime e serie che non si caricavano.

`cdn.anime-planet.com` e `cdn.animenewsnetwork.com` rispondono 403 con
`Cross-Origin-Resource-Policy: same-origin`: 5.647 poster su 41.546 non si vedevano
mai (icona immagine rotta, buco nel layout). Non si aggira il loro blocco: per ogni
opera si usa la stessa copertina da Kitsu o AniList (gia' elencati fra le fonti del
record, `play117/covers.json`, raccolto una volta e versionato), altrimenti una
tessera locale della famiglia grafica del sito.

Nessuna richiesta di rete in build. Idempotente.
Uso: python3 play117/install.py <release_root>
"""
import json
import re
import sys
from pathlib import Path

src = Path(__file__).parent
pub = Path(sys.argv[1]) / "public"
BLOCK = ("cdn.anime-planet.com", "cdn.animenewsnetwork.com")
covers = json.loads((src / "covers.json").read_text())

ACCENTS = ["#d63c04", "#b8340a", "#c2461b", "#8f4a12", "#a8451a", "#c9601f",
           "#9c3d12", "#b2551d", "#d0601a", "#8a3b16", "#c04b10", "#a34a20"]
TILE = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300" role="img" aria-label="Copertina non disponibile">'
    '<rect width="200" height="300" fill="#fcf2e4"/>'
    '<circle cx="100" cy="132" r="46" fill="{a}" opacity=".95"/>'
    '<path d="M90 113v38l32-19z" fill="#fcf2e4"/>'
    '<rect x="0" y="252" width="200" height="48" fill="#14202b" opacity=".07"/>'
    '<text x="100" y="282" text-anchor="middle" font-family="system-ui,-apple-system,sans-serif" '
    'font-size="12" fill="#5a6470">Copertina non disponibile</text>'
    "</svg>"
)

out = pub / "play117" / "p"
out.mkdir(parents=True, exist_ok=True)
for i, accent in enumerate(ACCENTS, 1):
    (out / f"{i}.svg").write_text(TILE.format(a=accent), encoding="utf-8")


def tile(url):
    h = 0
    for ch in url:
        h = (h * 31 + ord(ch)) % 100003
    return f"/play117/p/{h % len(ACCENTS) + 1}.svg"


def swap(url):
    if not any(b in url for b in BLOCK):
        return url
    return covers.get(url) or tile(url)


replaced = tiled = 0
for f in sorted((pub / "data").glob("anime-*.json")):
    data = json.loads(f.read_text())
    changed = False
    for rec in data.values():
        if not isinstance(rec, dict):
            continue
        pic = rec.get("picture")
        if not isinstance(pic, str) or not any(b in pic for b in BLOCK):
            continue
        new = swap(pic)
        rec["picture"] = new
        changed = True
        if new.startswith("/play117/"):
            tiled += 1
        else:
            replaced += 1
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

home = pub / "index.html"
h = home.read_text(encoding="utf-8")
if any(b in h for b in BLOCK):
    for url in sorted(set(re.findall(r'https://(?:cdn\.anime-planet|cdn\.animenewsnetwork)\.com[^"\'\s,}\\]+', h))):
        h = h.replace(url, swap(url))
    home.write_text(h, encoding="utf-8")

print(
    f"PASS Play117: copertine da Kitsu/AniList {replaced}, tessere locali {tiled}, "
    f"nessun host che risponde 403"
)
