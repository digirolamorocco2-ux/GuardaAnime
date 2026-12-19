"""Controlli statici Play113 sull'albero di release.
Uso: python3 play113/static-test.py <release_root>
"""
import json
import re
import sys
from pathlib import Path

src = Path(__file__).parent
root = Path(sys.argv[1])
pub = root / "public"
page = (pub / "local-video" / "catalogo.html").read_text(encoding="utf-8")
data = json.loads((src / "sources.json").read_text(encoding="utf-8"))

assert page.count('id="sources113"') == 1, "sezione Play113 mancante o duplicata"
assert '<iframe' not in page, "iframe presente nell'HTML statico"
assert 'href="/play113/sources113.css"' in page, "CSS Play113 non collegato"
assert 'src="/play113/sources113.js"' in page, "JS Play113 non collegato"
assert (pub / "play113" / "sources113.css").stat().st_size > 0
assert (pub / "play113" / "sources113.js").stat().st_size > 0

section = page[page.index('id="sources113"') :]
section = section[: section.index("</section>")]
assert section.count("<article") == len(data["items"]) + len(data["channels"]), "numero schede errato"
for item in data["items"]:
    assert section.count(f'data-id="{item["id"]}"') == 1, item["title"]
    assert item["title"].replace("&", "&amp;") in section or item["title"] in section, item["title"]
for ch in data["channels"]:
    assert ch["url"] in section, ch["title"]
for blocked in data["blocked"]:
    assert blocked["id"] not in page, f"canale bloccato pubblicato: {blocked['title']}"

head = (pub / "_headers").read_text(encoding="utf-8")
csp = re.search(r"Content-Security-Policy: ([^\n]+)", head)[1]
assert "frame-src https://www.youtube-nocookie.com" in csp, "frame-src youtube-nocookie assente"
assert "https://archive.org" in csp, "frame-src archive.org assente"

for anchor in ('id="official86"', 'class="external76"', 'id="animation83"'):
    assert anchor in page, f"sezione esistente persa: {anchor}"

print(
    f"PASS Play113: {len(data['items'])} titoli, {len(data['channels'])} canali, "
    f"nessun iframe nell'HTML, CSP frame-src attiva"
)
