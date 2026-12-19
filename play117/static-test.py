"""Controlli statici Play117: nessun poster su host che risponde 403, tessere presenti.
Uso: python3 play117/static-test.py <release_root>
"""
import json
import re
import sys
from pathlib import Path

pub = Path(sys.argv[1]) / "public"
BLOCK = ("cdn.anime-planet.com", "cdn.animenewsnetwork.com")

hits = []
for f in list(pub.rglob("*.html")) + list(pub.rglob("*.json")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if any(b in t for b in BLOCK):
        hits.append(str(f.relative_to(pub)))
assert not hits, f"poster ancora su host bloccati: {hits[:5]}"

tiles = sorted((pub / "play117" / "p").glob("*.svg"))
assert len(tiles) >= 12, "tessere locali mancanti"

used_tiles = set()
real = 0
for f in (pub / "data").glob("anime-*.json"):
    for rec in json.loads(f.read_text()).values():
        if not isinstance(rec, dict):
            continue
        pic = rec.get("picture") or ""
        if pic.startswith("/play117/p/"):
            used_tiles.add(pic)
        elif re.match(r"https://(s4\.anilist\.co|media\.kitsu\.app)/", pic):
            real += 1

for t in used_tiles:
    assert (pub / t.lstrip("/")).is_file(), f"tessera citata ma assente: {t}"
assert real >= 900, f"copertine reali recuperate troppo poche: {real}"
assert len(used_tiles) >= 6, f"varianti di tessera usate: {len(used_tiles)}"

print(
    f"PASS Play117: 0 poster su host bloccati, {real} copertine reali, "
    f"{len(used_tiles)} varianti di tessera in uso"
)
