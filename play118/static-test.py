"""Controlli statici Play118: il foglio di contrasto c'e', e' l'ultimo e copre i casi noti.
Uso: python3 play118/static-test.py <release_root>
"""
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
LINK = '<link rel="stylesheet" href="/play118/contrast.css">'

assert (pub / "play118" / "contrast.css").is_file(), "foglio di contrasto assente"
css = (pub / "play118" / "contrast.css").read_text(encoding="utf-8")
for need in ("#streamingSection", ".kind20", "--pe-ink", "summary"):
    assert need in css, f"regola mancante: {need}"

pages = sorted(pub.rglob("*.html"))
missing = [str(p.relative_to(pub)) for p in pages if LINK not in p.read_text(encoding="utf-8")]
assert not missing, f"pagine senza foglio di contrasto: {missing[:5]}"

# deve essere l'ultimo foglio del head, altrimenti lo sovrascrive il tema scuro
for p in pages:
    t = p.read_text(encoding="utf-8")
    head = t[: t.index("</head>")]
    links = re.findall(r'<link rel="stylesheet" href="([^"]+)"', head)
    assert links and links[-1] == "/play118/contrast.css", f"{p.name}: ultimo foglio {links[-1] if links else '-'}"

print(f"PASS Play118: contrasto su {len(pages)} pagine, foglio per ultimo nel head")
