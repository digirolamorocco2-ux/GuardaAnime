"""Verifica statica Play120.

Uso: python3 play120/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"

CASTLES = {"play93": "castle-*.css", "play97": "castle97-*.css", "play102": "castle102-*.css"}
SEL = (r":root[data-dr-play=true]:not([data-dr-theme]),"
       r":root[data-dr-play=true][data-dr-theme=classic]")

owners = {}
for layer, pattern in CASTLES.items():
    path = next(iter((pub / layer).glob(pattern)))
    m = re.search(re.escape(SEL) + r"\{([^}]*)\}", path.read_text(encoding="utf-8"))
    assert m, f"palette assente in {path}"
    for raw in m.group(1).split(";"):
        if ":" in raw:
            prop = raw.split(":", 1)[0].strip()
            assert prop not in owners, f"{prop} dichiarata due volte: {owners.get(prop)} e {layer}"
            owners[prop] = layer
assert len(owners) >= 12, owners

pages = {f: f.read_text(encoding="utf-8") for f in pub.rglob("*.html")}
assert pages

def visible_h1(text):
    # Le viste `hidden` (lettore, dialoghi) mostrano un titolo alla volta:
    # non contano come secondo h1 della pagina.
    text = re.sub(r"<section[^>]*\shidden[^>]*>.*?</section>", "", text, flags=re.S)
    return len(re.findall(r"<h1\b", text))


for f, t in pages.items():
    assert visible_h1(t) <= 1, (f, visible_h1(t))

home = pages[pub / "index.html"]
assert home.count('class="play120Band"') == 1
assert 'id="p120q"' in home and 'action="/local-video/catalogo.html"' in home
cats = re.findall(r'<li><a href="(/[^"#]*)[^"]*"', home)
assert len(cats) == 6, cats
for href in cats:
    target = pub / href.strip("/") / "index.html" if href.endswith("/") else pub / href.lstrip("/")
    assert target.exists(), (href, target)
assert 'class="play120"' in home.split(">", 2)[1] or "play120" in re.search(r"<body[^>]*>", home).group(0)
assert home.index('href="/play120/editorial.css"') < home.index('href="/play118/contrast.css"')

for f, t in pages.items():
    if f != pub / "index.html":
        assert 'href="/play120/editorial.css"' not in t, f
        assert "play120" not in (re.search(r"<body[^>]*>", t).group(0)), f

cat = pages[pub / "local-video" / "catalogo.html"]
assert 'src="/play120/search-bridge.js"' in cat

local_imgs = dimless = 0
for f, t in pages.items():
    for tag in re.findall(r"<img\b[^>]*>", t, re.I):
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if not src or src.group(1).startswith(("http", "data:")):
            continue
        local_imgs += 1
        if 'width="' not in tag or 'height="' not in tag:
            dimless += 1
assert dimless == 0, f"{dimless} immagini locali senza dimensioni su {local_imgs}"

print(f"PASS Play120: palette con {len(owners)} proprieta' a dichiarazione unica, "
      f"mai piu' di un h1 su {len(pages)} pagine, {local_imgs} immagini locali con dimensioni, "
      f"fascia editoriale con 6 categorie, ponte ricerca sul catalogo")
