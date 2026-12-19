"""Play119: preconnect per le copertine e `decoding="async"` sulle immagini statiche.

Le copertine recuperate in Play117 arrivano da `cdn.myanimelist.net`,
`media.kitsu.app` e `s4.anilist.co`: tre origini che nessuna pagina annunciava
con `preconnect`, quindi la prima copertina pagava DNS, TCP e TLS. Inoltre molte
`<img>` statiche non dichiaravano `decoding="async"`.

Il salto al contenuto esiste gia' da Play83 (`a.play83Skip`): qui non si aggiunge.

Idempotente. Uso: python3 play119/install.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"

HOSTS = {
    "cdn.myanimelist.net": "https://cdn.myanimelist.net",
    "media.kitsu.app": "https://media.kitsu.app",
    "s4.anilist.co": "https://s4.anilist.co",
}

IMG = re.compile(r"<img(?![^>]*\bdecoding=)([^>]*)>", re.I)

hinted = decoded = 0
for f in sorted(pub.rglob("*.html")):
    t = f.read_text(encoding="utf-8")
    before = t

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

print(f"PASS Play119: preconnect su {hinted} pagine, decoding async su {decoded} immagini")
