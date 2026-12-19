"""Play108: Jikan public API was discontinued on 2026-10-01; use the Jikan v4
compatible mirror jikan.aarecords.tech so anime catalogue, details and shelves
load instead of timing out.
Patches the Cloudflare Function proxy and the static HTML dev fallback URL.
Idempotent; no account, storage, media, route, binding or Durable Object change.
Usage: python3 play108/install.py <release_root>
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
OLD = "https://api.jikan.moe/v4/"
NEW = "https://jikan.aarecords.tech/v4/"

proxy = root / "functions" / "api" / "jikan" / "[[path]].js"
if proxy.exists():
    text = proxy.read_text(encoding="utf-8")
    if OLD in text:
        proxy.write_text(text.replace(OLD, NEW), encoding="utf-8")
    assert NEW in proxy.read_text(encoding="utf-8"), "proxy mirror missing"
    assert OLD not in proxy.read_text(encoding="utf-8"), "proxy still uses dead Jikan"

pages = 0
for page in sorted((root / "public").rglob("*.html")):
    text = page.read_text(encoding="utf-8")
    if OLD in text:
        page.write_text(text.replace(OLD, NEW), encoding="utf-8")
        pages += 1

assert NEW in (proxy.read_text(encoding="utf-8") if proxy.exists() else "") or any(
    NEW in p.read_text(encoding="utf-8") for p in (root / "public").rglob("*.html")
), "no Jikan URL migrated"
print(f"PASS Play108: Jikan base URL migrated to mirror ({pages} HTML pages, proxy={'yes' if proxy.exists() else 'no'})")
