"""Una tantum: per i poster su host che rispondono 403 (anime-planet, ANN) cerca la
stessa opera su Kitsu e AniList, che servono le immagini. Scrive play117/covers.json
mappa "url bloccato" -> "url funzionante". La build resta offline: usa solo il file.
"""
import json
import re
import time
import urllib.request
from pathlib import Path

PUB = Path("/tmp/ga-116/public")
OUT = Path("/workspace/project/play117/covers.json")
BLOCK = ("cdn.anime-planet.com", "cdn.animenewsnetwork.com")


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "play117/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


kitsu_ids, anilist_ids = {}, {}
for f in sorted((PUB / "data").glob("anime-*.json")):
    for _, v in json.loads(f.read_text()).items():
        if not isinstance(v, dict):
            continue
        pic = v.get("picture") or ""
        if not any(h in pic for h in BLOCK):
            continue
        for s in v.get("sources", []):
            m = re.search(r"kitsu\.app/anime/(\d+)", s)
            if m:
                kitsu_ids.setdefault(int(m.group(1)), pic)
            m = re.search(r"anilist\.co/anime/(\d+)", s)
            if m:
                anilist_ids.setdefault(int(m.group(1)), pic)

print(f"kitsu id: {len(kitsu_ids)}  anilist id: {len(anilist_ids)}")
covers = {}

kids = sorted(kitsu_ids)
for i in range(0, len(kids), 20):
    chunk = kids[i : i + 20]
    url = "https://kitsu.io/api/edge/anime?page[limit]=20&filter[id]=" + ",".join(map(str, chunk))
    try:
        data = get(url)
    except Exception as e:
        print("kitsu errore", i, e)
        continue
    for row in data.get("data", []):
        img = (row.get("attributes") or {}).get("posterImage") or {}
        src = img.get("medium") or img.get("large") or img.get("small")
        pic = kitsu_ids.get(int(row["id"]))
        if src and pic and pic not in covers:
            covers[pic] = src
    print(f"kitsu {i + len(chunk)}/{len(kids)} coperti {len(covers)}", flush=True)
    time.sleep(0.8)

aids = sorted(anilist_ids)
QUERY = "query($ids:[Int]){Page(perPage:50){media(id_in:$ids,type:ANIME){id coverImage{large extraLarge}}}}"
for i in range(0, len(aids), 50):
    chunk = aids[i : i + 50]
    try:
        data = get(
            "https://graphql.anilist.co",
            data=json.dumps({"query": QUERY, "variables": {"ids": chunk}}).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "play117/1.0"},
        )
    except Exception as e:
        print("anilist errore", i, e)
        continue
    for row in data["data"]["Page"]["media"]:
        src = (row.get("coverImage") or {}).get("large") or (row.get("coverImage") or {}).get("extraLarge")
        pic = anilist_ids.get(row["id"])
        if src and pic and pic not in covers:
            covers[pic] = src
    print(f"anilist {i + len(chunk)}/{len(aids)} coperti {len(covers)}", flush=True)
    time.sleep(0.7)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(covers, ensure_ascii=False, indent=0, sort_keys=True))
print("scritto", OUT, len(covers), "copertine")
