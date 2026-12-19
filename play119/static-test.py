"""Verifica statica Play119: salto al contenuto, preconnect, immagini async.

Uso: python3 play119/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
css = pub / "play119" / "a11y.css"
assert css.is_file(), css
assert ".skip119:focus" in css.read_text(encoding="utf-8")

HOSTS = ("https://cdn.myanimelist.net", "https://media.kitsu.app", "https://s4.anilist.co")

pages = list(pub.rglob("*.html"))
assert pages

with_main = [f for f in pages if 'id="play83-content"' in f.read_text(encoding="utf-8")]
assert len(with_main) > 20, len(with_main)

for f in with_main:
    t = f.read_text(encoding="utf-8")
    body = re.search(r"<body\b[^>]*>", t, re.I)
    assert body, f
    first = t[body.end():].lstrip()
    assert first.startswith('<a class="skip119" href="#play83-content">'), f
    assert 'href="/play119/a11y.css"' in t, f
    assert '<link rel="stylesheet" href="/play118/contrast.css">' not in t or \
        t.index('href="/play119/a11y.css"') < t.index('href="/play118/contrast.css"'), f

hinted = 0
for f in pages:
    t = f.read_text(encoding="utf-8")
    for host in HOSTS:
        if host in t:
            assert f'rel="preconnect" href="{host}"' in t, (f, host)
            hinted += 1
    assert not re.search(r"<img(?![^>]*\bdecoding=)[^>]*>", t, re.I), f

print(
    f"PASS Play119: salto al contenuto su {len(with_main)} pagine, "
    f"{hinted} preconnect verso le origini delle copertine, nessuna img senza decoding async"
)
