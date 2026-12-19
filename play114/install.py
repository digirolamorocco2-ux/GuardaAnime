"""Play114: le fonti ufficiali in evidenza e l'icona allineata al sito principale.

- Il catalogo apre con la sezione delle fonti ufficiali (Play113) subito dopo il
  titolo e la ricerca, non più in fondo: Holly e Benji è la prima scheda.
- Sotto il titolo un richiamo esplicito con ancora a `#sources113`.
- In home, "Fonti ufficiali" diventa il primo link di `play86Links`.
- Favicon: stesso linguaggio dell'icona di digirolamorocco.com (quadrato crema
  arrotondato, cerchio rosso #d63c04, segno crema) con il triangolo di play.

Idempotente. Uso: python3 play114/install.py <release_root>
"""
import html
import re
import shutil
import sys
from pathlib import Path

src = Path(__file__).parent
root = Path(sys.argv[1])
pub = root / "public"
E = lambda v: html.escape(str(v), quote=True)


def tr(it, en, es):
    return (
        f'<span data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</span>'
    )


LEAD = (
    '<p id="play114Lead" class="play114Lead"><a href="#sources113">'
    + tr("In evidenza: Holly e Benji, Fire Force, Pokémon, Gundam", "Featured: Holly e Benji, Fire Force, Pokémon, Gundam", "Destacado: Holly e Benji, Fire Force, Pokémon, Gundam")
    + "</a></p>"
)

page = pub / "local-video" / "catalogo.html"
text = page.read_text(encoding="utf-8")

if 'href="/play114/lead114.css"' not in text:
    text = text.replace(
        "</head>", '<link rel="stylesheet" href="/play114/lead114.css"></head>', 1
    )

if 'id="play114Lead"' not in text:
    title = text.index('id="play87-title"')
    after_h1 = text.index("</h1>", title) + len("</h1>")
    text = text[:after_h1] + LEAD + text[after_h1:]

start = text.index('<section id="sources113"')
end = text.index("</section>", start) + len("</section>")
sources = text[start:end]
anchor = '<div class="ga17" id="play91-local">'
if text.index(anchor) < start:
    text = text[:start] + text[end:]
    text = text.replace(anchor, sources + anchor, 1)
    moved = True
else:
    moved = False

page.write_text(text, encoding="utf-8")

home = pub / "index.html"
h = home.read_text(encoding="utf-8")
link = (
    '<a href="/local-video/catalogo#sources113">'
    + tr("Fonti ufficiali", "Official sources", "Fuentes oficiales")
    + "</a>"
)
if '/local-video/catalogo#sources113' not in h:
    marker = '<div class="play86Links">'
    assert h.count(marker) == 1, "blocco link home non trovato"
    h = h.replace(marker, marker + link, 1)
    home.write_text(h, encoding="utf-8")
    home_link = True
else:
    home_link = False

out = pub / "play114"
out.mkdir(exist_ok=True)
for name in ("icon.svg", "tab114.png", "lead114.css"):
    shutil.copy2(src / name, out / name)

ICONS = re.compile(
    r'<link rel="icon" href="/play73/tab\.png">'
    r'|<link rel="icon" href="/play93/castle-icon\.svg" type="image/svg\+xml">'
)
icons = 0
for f in pub.rglob("*.html"):
    t = f.read_text(encoding="utf-8")
    new = ICONS.sub(
        lambda m: '<link rel="icon" href="/play114/tab114.png" sizes="64x64">'
        if "tab.png" in m.group(0)
        else '<link rel="icon" href="/play114/icon.svg" type="image/svg+xml">',
        t,
    )
    if new != t:
        f.write_text(new, encoding="utf-8")
        icons += 1

print(
    f"PASS Play114: sezione {'spostata in alto' if moved else 'già in alto'}, "
    f"richiamo {'aggiunto' if 'id=\"play114Lead\"' in page.read_text(encoding='utf-8') else 'presente'}, "
    f"link home {'aggiunto' if home_link else 'già presente'}, icone aggiornate su {icons} pagine"
)
