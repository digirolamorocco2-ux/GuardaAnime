"""Controlli statici Play116: ordine delle sezioni nel catalogo.
Uso: python3 play116/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
t = (pub / "local-video" / "catalogo.html").read_text(encoding="utf-8")

search = t.index('id="play87-search"')
search_end = t.index("</section>", search)
sources = t.index('<section id="sources113"')
browse = t.index('<details class="play91-browse">')
pick = t.index('<div class="pick19">')
family = t.index('id="family87"')

assert search_end < sources, "le fonti devono stare dopo il blocco di ricerca"
assert sources < browse < pick, "le fonti devono precedere raccolte e 'Scegli cosa guardare'"
assert sources < family, "le fonti devono restare prima di family87"
assert t.count('<section id="sources113"') == 1, "sezione fonti duplicata"

# la sezione resta integra: 7 titoli e 4 canali come Play113
sec = t[sources : t.index("</section>", sources)]
assert sec.count("<article") >= 7 and sec.count("<button") >= 7, "schede fonti incomplete"

print("PASS Play116: fonti subito dopo la ricerca, prima di raccolte e 'Scegli cosa guardare'")
