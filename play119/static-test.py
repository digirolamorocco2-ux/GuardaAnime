"""Verifica statica Play119: preconnect per le copertine, immagini async.

Uso: python3 play119/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"

HOSTS = ("https://cdn.myanimelist.net", "https://media.kitsu.app", "https://s4.anilist.co")

pages = list(pub.rglob("*.html"))
assert pages

with_main = [f for f in pages if 'id="play83-content"' in f.read_text(encoding="utf-8")]
assert len(with_main) > 20, len(with_main)
for f in with_main:
    t = f.read_text(encoding="utf-8")
    assert 'class="skip119"' not in t, f
    assert t.count('play83Skip') == 1, f

hinted = 0
for f in pages:
    t = f.read_text(encoding="utf-8")
    for host in HOSTS:
        if host in t:
            assert f'rel="preconnect" href="{host}"' in t, (f, host)
            hinted += 1
    assert not re.search(r"<img(?![^>]*\bdecoding=)[^>]*>", t, re.I), f

print(
    f"PASS Play119: {hinted} preconnect verso le origini delle copertine, "
    f"nessuna img senza decoding async, un solo salto al contenuto su {len(with_main)} pagine"
)
