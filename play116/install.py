"""Play116: la sezione fonti ufficiali sale subito dopo il blocco di ricerca del catalogo.

Prima stava dopo "Vai alle raccolte" e dopo la card "Scegli cosa guardare": su un
telefono la prima scheda (Holly e Benji) finiva molto sotto la piega. Ora `#sources113`
sta fra la ricerca e quei due blocchi, che restano dove sono ma più in basso.

Sposta, non riscrive: il file mantiene la stessa lunghezza. Idempotente.
Uso: python3 play116/install.py <release_root>
"""
import re
import sys
from pathlib import Path

page = Path(sys.argv[1]) / "public" / "local-video" / "catalogo.html"
text = page.read_text(encoding="utf-8")

START = '<section id="sources113"'
ANCHOR = '<details class="play91-browse">'
if START not in text or ANCHOR not in text:
    print("PASS Play116: nulla da spostare")
    raise SystemExit(0)

start = text.index(START)
depth = 0
end = None
for m in re.finditer(r"<(/?)section\b", text[start:]):
    depth += -1 if m.group(1) else 1
    if depth == 0:
        end = start + text.index(">", start + m.end()) + 1
        break
assert end, "chiusura della sezione fonti non trovata"

if text.index(ANCHOR) < start:
    before = len(text)
    block = text[start:end]
    text = text[:start] + text[end:]
    text = text.replace(ANCHOR, block + ANCHOR, 1)
    assert len(text) == before, "lunghezza cambiata"
    page.write_text(text, encoding="utf-8")
    print("PASS Play116: fonti ufficiali subito dopo la ricerca del catalogo")
else:
    print("PASS Play116: gia' in posizione")
