"""Controlli statici Play114.
Uso: python3 play114/static-test.py <release_root>
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
pub = root / "public"
page = (pub / "local-video" / "catalogo.html").read_text(encoding="utf-8")

assert page.count('id="sources113"') == 1, "sezione fonti ufficiali assente o duplicata"
assert page.index('id="sources113"') < page.index('<div class="ga17" id="play91-local">'), (
    "le fonti ufficiali non sono in cima al catalogo"
)
assert page.index('id="play114Lead"') < page.index('class="play88-collections"'), "richiamo fuori posto"
assert page.count('href="#sources113"') == 1, "richiamo mancante o duplicato"
assert page.count('href="/play114/lead114.css"') == 1, "CSS Play114 non collegato"

section = page[page.index('id="sources113"') :]
section = section[: section.index("</section>")]
first = section[section.index("<article") :]
first = first[: first.index("</article>")]
assert "Holly e Benji" in first and 'data-kind="playlist"' in first, "Holly e Benji non è la prima scheda"
assert "<iframe" not in page, "iframe presente nell'HTML statico"

home = (pub / "index.html").read_text(encoding="utf-8")
assert home.count('href="/local-video/catalogo#sources113"') == 1, "link in home mancante o duplicato"

for name in ("icon.svg", "tab114.png", "lead114.css"):
    assert (pub / "play114" / name).stat().st_size > 0, name

stale = []
for f in pub.rglob("*.html"):
    t = f.read_text(encoding="utf-8")
    if "/play73/tab.png" in t or "/play93/castle-icon.svg" in t:
        stale.append(f.relative_to(pub))
assert not stale, f"favicon vecchie ancora collegate: {stale[:3]}"

with_icon = [f for f in pub.rglob("*.html") if "/play114/icon.svg" in f.read_text(encoding="utf-8")]
assert len(with_icon) >= 39, f"favicon nuova su troppe poche pagine: {len(with_icon)}"

print(
    f"PASS Play114: fonti ufficiali in cima al catalogo (Holly e Benji prima scheda), "
    f"richiamo e link home presenti, icona nuova su {len(with_icon)} pagine"
)
