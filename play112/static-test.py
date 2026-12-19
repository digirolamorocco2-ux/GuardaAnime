"""Static checks for Play112 on a built release tree.
Usage: python3 play112/static-test.py <release_root>
"""
from pathlib import Path
import re
import sys

public = Path(sys.argv[1]) / "public"
MARK = "/* Play112: reserve boxes before JS mounts content */"

css = (public / "play73" / "editorial.css").read_text(encoding="utf-8")
assert css.count(MARK) == 1, "Play112 marker missing or duplicated"
assert "aspect-ratio:16/9" in css and ".drPrefs58Slot" in css, "Play112 rules missing"

prefs = (public / "preferences58.js").read_text(encoding="utf-8")
assert "document.querySelector('.drPrefs58Slot')" in prefs, "preferences58 does not reuse the static slot"
assert "if(!slot.isConnected)" in prefs, "preferences58 still moves the slot"

pages = [p for p in public.rglob("*.html") if "preferences58.js" in p.read_text(encoding="utf-8")]
assert pages, "no pages with preferences58"
for page in pages:
    text = page.read_text(encoding="utf-8")
    header = re.search(r"<header\b.*?</header>", text, re.S)
    header = header.group(0) if header else ""
    if not header and "<main" not in text:
        continue
    assert text.count("drPrefs58Slot") == 1, f"{page}: expected one slot, found {text.count('drPrefs58Slot')}"
    if "</nav>" in header and "links18" not in header:
        assert '<div class="drPrefs58Slot play91-prefs"></div></nav>' in text, f"{page}: nav slot missing"
    else:
        assert '<div class="drPrefs58Slot"></div>' in text, f"{page}: slot before main missing"

cat = (public / "local-video" / "catalogo.html").read_text(encoding="utf-8")
assert '<div id="play87-form" role="search" aria-labelledby="play87-title">' in cat, "search form still hidden"
assert '<p id="play87-fallback" hidden>' in cat, "fallback still visible"

print(f"PASS Play112: {len(pages)} pagine con slot riservato, CSS e video 16/9 presenti")
