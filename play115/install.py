"""Play115: i CSS arrivano prima degli script, così il primo paint non è senza stile.

Il `<head>` della Home è ~150 KB e il primo `<link rel="stylesheet">` stava al byte
148.000: il browser dipingeva il contenuto grezzo (voci di menu attaccate, testi
neri su bianco) prima di scoprire i CSS. Qui tutti i `<style>` e i
`<link rel="stylesheet">` del head salgono subito dopo il `<meta charset>`,
mantenendo esattamente lo stesso ordine tra loro (la cascata non cambia).

Idempotente. Uso: python3 play115/install.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
STYLE = re.compile(r'<link\b[^>]*\brel="stylesheet"[^>]*>|<style\b[^>]*>[\s\S]*?</style>', re.I)
HEAD = re.compile(r"<head\b[^>]*>", re.I)
CHARSET = re.compile(r'<meta\b[^>]*(?:charset|http-equiv="Content-Type")[^>]*>', re.I)

moved = 0
checked = 0
for f in sorted(pub.rglob("*.html")):
    text = f.read_text(encoding="utf-8", errors="surrogateescape")
    head_end = text.lower().find("</head>")
    if head_end < 0:
        continue
    head = text[:head_end]
    found = list(STYLE.finditer(head))
    if not found:
        continue
    checked += 1
    block = "".join(m.group(0) for m in found)
    stripped = head
    for m in reversed(found):
        stripped = stripped[: m.start()] + stripped[m.end() :]

    first_script = stripped.lower().find("<script")
    first_style = min((m.start() for m in found), default=len(head))
    if first_script < 0 or first_style < first_script:
        continue

    open_tag = HEAD.search(stripped)
    assert open_tag, f
    # il charset resta dov'è: il blocco CSS va subito dopo, così i byte iniziali non cambiano
    charset = CHARSET.search(stripped)
    at = charset.end() if charset and charset.start() < first_script else open_tag.end()
    new_head = stripped[:at] + block + stripped[at:]
    assert len(new_head) == len(head), f"dimensione head cambiata in {f}"
    f.write_text(new_head + text[head_end:], encoding="utf-8", errors="surrogateescape")
    moved += 1

print(f"PASS Play115: CSS prima degli script su {moved} pagine (controllate {checked})")
