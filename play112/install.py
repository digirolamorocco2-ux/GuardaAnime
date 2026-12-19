"""Play112: reserve space for elements that are mounted by JS after first paint.

Measured on the built tree (static server, Playwright, 5 widths):
- secondary pages: the preferences slot is created and then moved into the nav,
  so the nav grows by 67-84 px and pushes main down;
- video pages: the <video> box had no intrinsic ratio, so controls and the
  episode rail moved when metadata arrived;
- /local-video/catalogo: the search form is unhidden after a fetch (+44 px).

The fix keeps the final layout from the first paint: the slot exists in the
static HTML with a reserved height, preferences58 reuses it, and the video
reserves a 16/9 box. Idempotent.
Usage: python3 play112/install.py <release_root>
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
public = root / "public"
MARK = "/* Play112: reserve boxes before JS mounts content */"
CSS = (
    MARK
    + "\nbody.local18 video{aspect-ratio:16/9;width:100%;height:auto;object-fit:contain}"
    + "\n.drPrefs58Slot{display:flex;align-items:center;min-height:52px;min-width:44px}\n"
)
SLOT = '<div class="drPrefs58Slot play91-prefs"></div>'
done = []


def patch_css():
    target = public / "play73" / "editorial.css"
    text = target.read_text(encoding="utf-8")
    if MARK in text:
        assert text.count(MARK) == 1, "Play112 marker duplicated"
        return
    target.write_text(text.rstrip("\n") + "\n\n" + CSS, encoding="utf-8")
    done.append("editorial.css")


def patch_preferences():
    target = public / "preferences58.js"
    text = target.read_text(encoding="utf-8")
    old = "const slot=document.createElement('div');slot.className='drPrefs58Slot';slot.append(trigger);"
    new = "const slot=document.querySelector('.drPrefs58Slot')||document.createElement('div');slot.classList.add('drPrefs58Slot');slot.append(trigger);"
    old_insert = "if(main&&main.parentElement)main.before(slot);else document.body.prepend(slot);"
    new_insert = "if(!slot.isConnected){if(main&&main.parentElement)main.before(slot);else document.body.prepend(slot)}"
    if new in text:
        assert new_insert in text, "Play112: partial preferences58 patch"
        return
    assert text.count(old) == 1, f"preferences58 anchor count {text.count(old)}"
    assert text.count(old_insert) == 1, f"preferences58 insert anchor count {text.count(old_insert)}"
    target.write_text(text.replace(old, new, 1).replace(old_insert, new_insert, 1), encoding="utf-8")
    done.append("preferences58.js")


def patch_pages():
    for page in sorted(public.rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        if "preferences58.js" not in text or "drPrefs58Slot" in text:
            continue
        header = re.search(r"<header\b.*?</header>", text, re.S)
        block = header.group(0) if header else ""
        end = block.rfind("</nav>")
        main = re.search(r"<main\b", text)
        if header and end != -1 and "links18" not in block:
            pos = header.start() + end
            text = text[:pos] + SLOT + text[pos:]
        elif main:
            text = text[: main.start()] + '<div class="drPrefs58Slot"></div>' + text[main.start():]
        else:
            continue
        page.write_text(text, encoding="utf-8")
        done.append(page.relative_to(public).as_posix())


def patch_catalogue():
    target = public / "local-video" / "catalogo.html"
    text = target.read_text(encoding="utf-8")
    shown = '<div id="play87-form" role="search" aria-labelledby="play87-title">'
    if shown in text:
        return
    hidden_form = '<div id="play87-form" role="search" aria-labelledby="play87-title" hidden>'
    assert text.count(hidden_form) == 1, f"catalogo form anchor count {text.count(hidden_form)}"
    text = text.replace(hidden_form, shown, 1)
    assert '<p id="play87-fallback">' in text, "catalogo fallback anchor missing"
    text = text.replace('<p id="play87-fallback">', '<p id="play87-fallback" hidden>', 1)
    target.write_text(text, encoding="utf-8")
    done.append("local-video/catalogo.html")


patch_css()
patch_preferences()
patch_pages()
patch_catalogue()
if done:
    print(f"PASS Play112: {len(done)} file aggiornati ({', '.join(done[:4])}{'...' if len(done) > 4 else ''})")
else:
    print("PASS Play112: already applied")
