#!/usr/bin/env python3
"""Play122 — verifica le fonti incorporate: esistenza, incorporabilità,
canale ufficiale e riproducibilità dall'Italia.

Uso: python3 play122/verify-sources.py [file-di-uscita]
Non usa chiavi API: oEmbed pubblico e pagina del video con gl=IT.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "play113" / "sources.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122 Safari/537.36"


def get(url: str, data: bytes | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA,
                                                          "Accept-Language": "it-IT,it;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # rete assente o timeout
        return 0, str(e)


def oembed(kind: str, vid: str) -> dict:
    if kind == "playlist":
        url = "https://www.youtube.com/playlist?list=" + vid
    else:
        url = "https://www.youtube.com/watch?v=" + vid
    status, body = get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe=""))
    if status == 200:
        d = json.loads(body)
        return {"ok": True, "status": status, "title": d.get("title", ""),
                "author": d.get("author_name", ""), "author_url": d.get("author_url", "")}
    return {"ok": False, "status": status}


def italy(kind: str, vid: str) -> dict:
    url = ("https://www.youtube.com/playlist?list=" if kind == "playlist"
           else "https://www.youtube.com/watch?v=") + vid
    status, body = get(url + "&gl=IT&hl=it")
    if status != 200 or not body:
        return {"ok": False, "status": status}
    m = re.search(r'"playabilityStatus":\{"status":"([A-Z_]+)"', body)
    reason = re.search(r'"playabilityStatus":\{[^}]*"reason":"([^"]{0,160})"', body)
    region = re.search(r'"regionRestriction":\{("allowed":\[[^\]]*\]|"blocked":\[[^\]]*\])', body)
    geo = re.search(r'"isAvailableInCountry":(true|false)', body)
    return {"ok": m is not None and m.group(1) == "OK",
            "status": m.group(1) if m else "SCONOSCIUTO",
            "reason": reason.group(1) if reason else "",
            "regionRestriction": region.group(1)[:200] if region else "",
            "isAvailableInCountry": geo.group(1) if geo else ""}


def main(out: Path) -> int:
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    results = []
    for item in data["items"]:
        vid, kind = item["id"], item["kind"]
        emb = oembed(kind, vid)
        it = italy(kind, vid)
        results.append({"id": vid, "kind": kind, "title": item["title"],
                        "channel": item["channel"], "embed": emb, "italia": it})
        print(f"{'OK  ' if emb['ok'] else 'NO  '} {kind:8s} {vid:36s} "
              f"embed {emb.get('status')} | italia {it.get('status')} "
              f"{(emb.get('author') or '')[:28]}")
        time.sleep(0.4)
    payload = {"format": "castle-house-play122-verifica", "version": 1,
               "data": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "metodo": "oEmbed pubblico + pagina del video con gl=IT, senza chiavi API",
               "nota": ("La pagina con gl=IT risponde come se la richiesta arrivasse dall'Italia; "
                        "resta una verifica indiretta, da ripetere da un collegamento italiano."),
               "items": results}
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\nscritto {out}")
    return 0


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "play122" / "sources-verifica.json"
    sys.exit(main(target))
