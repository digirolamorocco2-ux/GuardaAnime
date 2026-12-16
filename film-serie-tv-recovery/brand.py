#!/usr/bin/env python3
"""New reconstruction (NOT recovered Play92): conservative public branding patch.
Run only against an isolated, already built Play91 public directory.
No network, no deployment, no catalog or playback changes.
"""
from pathlib import Path
import sys
root = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else None
if root is None or not root.is_dir():
    raise SystemExit("usage: python3 film-serie-tv-recovery/brand.py /path/to/isolated/public")
target = root / "local-video" / "catalogo.html"
if not target.is_file():
    raise SystemExit("missing built Play91 catalog: " + str(target))
old = "<title>Catalogo video | Play</title>"
new = "<title>Film e Serie TV | Castle House Play</title>"
s = target.read_text(encoding="utf-8")
if new in s and old not in s:
    print("PASS idempotent: already branded")
    raise SystemExit(0)
if s.count(old) != 1:
    raise SystemExit("STOP unexpected Play91 title; no file changed")
target.write_text(s.replace(old, new), encoding="utf-8")
assert target.read_text(encoding="utf-8").count(new) == 1
print("PASS isolated catalog title branding")
