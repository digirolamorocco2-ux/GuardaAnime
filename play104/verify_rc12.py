#!/usr/bin/env python3
"""Play104-106 C14: verify an authentic RC12 archive before any rebuild.
No network, no deploy, no writes to the archive.
Usage: python3 play104/verify_rc12.py /path/to/GuardaAnime_RC12_Smart_Filters.zip
"""
from pathlib import Path
import hashlib,sys,zipfile
EXPECTED_SIZE=84784084
EXPECTED_SHA="69f65c173eccca8afdc3c4da07d3a25f2a1b3246514385e0fe65dab8534ded94"
if len(sys.argv)!=2:sys.exit("ERROR: provide RC12 archive path")
p=Path(sys.argv[1])
if not p.is_file():sys.exit("BLOCKED: RC12 archive not present")
size=p.stat().st_size
if size!=EXPECTED_SIZE:sys.exit(f"FAIL: size {size} != {EXPECTED_SIZE}")
h=hashlib.sha256()
with p.open("rb") as f:
 for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
if h.hexdigest()!=EXPECTED_SHA:sys.exit("FAIL: SHA-256 mismatch; refuse archive")
with zipfile.ZipFile(p) as z:
 bad=z.testzip()
 if bad:sys.exit(f"FAIL: ZIP CRC error: {bad}")
 names=z.namelist()
 if not any(n.endswith("wrangler.toml") for n in names):sys.exit("FAIL: missing wrangler.toml")
 if not any(n.endswith("public/index.html") for n in names):sys.exit("FAIL: missing public/index.html")
print(f"PASS authentic RC12 verified: {size} bytes, sha256 {EXPECTED_SHA}, {len(names)} entries")
