"""Play119: collegamento "Vai al contenuto", preconnect per le copertine, immagini async.

Tre interventi misurati sulle pagine pubblicate:
- le pagine con `<main id="play83-content">` non avevano un modo per saltare la
  navigazione da tastiera (WCAG 2.4.1);
- le copertine arrivano da `cdn.myanimelist.net`, `media.kitsu.app` e
  `s4.anilist.co`, tre origini mai annunciate con `preconnect`;
- molte `<img>` statiche non dichiaravano `decoding="async"`.

Idempotente. Uso: python3 play119/install.py <release_root>
"""
import re
import shutil
import sys
from pathlib import Path

src = Path(__file__).parent
pub = Path(sys.argv[1]) / "public"

LINK = '<link rel="stylesheet" href="/play119/a11y.css">'
CONTRAST = '<link rel="stylesheet" href="/play118/contrast.css">'
SKIP = '<a class="skip119" href="#play83-content">Vai al contenuto</a>'
MAIN = 'id="play83-content"'

HOSTS = {
    "cdn.myanimelist.net": "https://cdn.myanimelist.net",
    "media.kitsu.app": "https://media.kitsu.app",
    "s4.anilist.co": "https://s4.anilist.co",
}

IMG = re.compile(r"<img(?![^>]*\bdecoding=)([^>]*)>", re.I)
BODY = re.compile(r"<body\b[^>]*>", re.I)

out = pub / "play119"
out.mkdir(exist_ok=True)
shutil.copy2(src / "a11y.css", out / "a11y.css")

styled = skipped = hinted = decoded = 0
for f in sorted(pub.rglob("*.html")):
    t = f.read_text(encoding="utf-8")
    before = t

    if LINK not in t and "</head>" in t:
        # Il foglio di contrasto resta l'ultimo dell'<head> (Play118).
        if CONTRAST in t:
            t = t.replace(CONTRAST, LINK + CONTRAST, 1)
        else:
            t = t.replace("</head>", LINK + "</head>", 1)
        styled += 1

    body = BODY.search(t)
    if body and MAIN in t and 'class="skip119"' not in t:
        t = t[: body.end()] + SKIP + t[body.end():]
        skipped += 1

    missing = [url for host, url in HOSTS.items()
               if host in t and f'rel="preconnect" href="{url}"' not in t]
    if missing:
        hints = "".join(f'<link rel="preconnect" href="{u}">' for u in missing)
        t = t.replace("</head>", hints + "</head>", 1)
        hinted += 1

    t, n = IMG.subn(r'<img decoding="async"\1>', t)
    decoded += n

    if t != before:
        f.write_text(t, encoding="utf-8")

print(
    f"PASS Play119: foglio su {styled} pagine, salto al contenuto su {skipped}, "
    f"preconnect su {hinted}, decoding async su {decoded} immagini"
)
