import json,time,sys,urllib.request,urllib.error
from pathlib import Path
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
ids=[int(x) for x in sys.argv[2:]]
def count():return sum(len(json.loads(p.read_text())["episodes"]) for p in out.glob("[0-9]*.json"))
before=count()
for aid in ids:
    dest=out/f"{aid}.json"
    old=json.loads(dest.read_text()) if dest.exists() else {"episodes":[]}
    episodes={e["mal_id"]:e for e in old["episodes"]}
    page=1;complete=False
    while page<=100:
        time.sleep(1.2)
        try:
            with urllib.request.urlopen(f"https://api.jikan.moe/v4/anime/{aid}/episodes?page={page}",timeout=15) as response:
                data=json.load(response)
            for e in data["data"]:
                episodes[e["mal_id"]]={k:e.get(k) for k in ("mal_id","title","title_japanese","aired","filler","recap")}
            if not data["pagination"]["has_next_page"]:
                complete=True;break
            page+=1
        except (OSError,ValueError,KeyError) as exc:
            print(aid,page,"upstream unavailable",str(exc));break
    if episodes:
        tmp=dest.with_suffix(".tmp")
        tmp.write_text(json.dumps({"anime_id":aid,"source":"Jikan/MyAnimeList","complete":complete,"episodes":sorted(episodes.values(),key=lambda e:e["mal_id"])},ensure_ascii=False))
        tmp.replace(dest)
print(json.dumps({"before":before,"after":count(),"added":count()-before}))
if count()==0:sys.exit("No verified episode metadata retrieved")
