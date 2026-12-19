"""Controlli statici Play115: CSS nel head prima di ogni script.
Uso: python3 play115/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
STYLE = re.compile(r'<link\b[^>]*\brel="stylesheet"[^>]*>|<style\b[^>]*>', re.I)

checked = 0
for f in sorted(pub.rglob("*.html")):
    text = f.read_text(encoding="utf-8", errors="surrogateescape")
    head_end = text.lower().find("</head>")
    if head_end < 0:
        continue
    head = text[:head_end]
    styles = list(STYLE.finditer(head))
    if not styles:
        continue
    checked += 1
    script = head.lower().find("<script")
    if script < 0:
        continue
    assert styles[0].start() < script, f"CSS dopo il primo script: {f.relative_to(pub)}"
    assert head[:1024].lower().find("charset") >= 0, f"charset fuori dai primi 1024 byte: {f.relative_to(pub)}"

head = (pub / "index.html").read_text(encoding="utf-8")
head = head[: head.lower().find("</head>")]
first_css = min(m.start() for m in STYLE.finditer(head))
assert first_css < 4096, f"primo CSS ancora troppo tardi nella home: byte {first_css}"

print(f"PASS Play115: CSS prima degli script su {checked} pagine; home con primo CSS al byte {first_css}")
