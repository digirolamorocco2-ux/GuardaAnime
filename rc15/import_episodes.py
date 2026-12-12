"""Refresh Jikan metadata without losing local links or complete snapshots."""
import json,sys,time,urllib.request
from pathlib import Path

def load_page(aid,page):
    for delay in (1.3,4,10):
        time.sleep(delay)
        try:
            url=f'https://api.jikan.moe/v4/anime/{aid}/episodes?page={page}'
            with urllib.request.urlopen(url,timeout=15) as response:
                data=json.load(response)
            rows=data['data']
            more=data['pagination']['has_next_page']
            if not isinstance(rows,list) or not rows or type(more)!=bool:raise ValueError('invalid page')
            if any(not isinstance(e,dict) or type(e.get('mal_id'))!=int or e['mal_id']<=0 for e in rows):raise ValueError('invalid episode')
            return rows,more
        except (OSError,ValueError,TypeError,KeyError) as exc:
            print(aid,page,str(exc),flush=True)
    return None

def refresh(out,aid,fetch=load_page):
    path=out/f'{aid}.json'
    old=json.loads(path.read_text()) if path.exists() else {'episodes':[]}
    eps={e['mal_id']:e for e in old['episodes']}
    seen=set()
    complete=False
    for page in range(1,101):
        response=fetch(aid,page)
        if not response:break
        rows,more=response
        numbers={e['mal_id'] for e in rows}
        if not numbers-seen:break
        seen.update(numbers)
        for e in rows:
            row=eps.setdefault(e['mal_id'],{'mal_id':e['mal_id']})
            for key in ('title','title_japanese','aired','filler','recap'):
                if e.get(key)!=None and not (key=='title' and row.get('provider')):row[key]=e[key]
        if not more:
            complete=True
            break
    if not seen or (old.get('complete') and not complete):return 0,False
    data=dict(anime_id=aid,source='Jikan/MyAnimeList',complete=complete,episodes=[eps[n] for n in sorted(eps)])
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False))
    tmp.replace(path)
    return len(eps)-len(old['episodes']),complete

if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    ids=list(dict.fromkeys(map(int,sys.argv[2:])))
    results={aid:refresh(out,aid) for aid in ids}
    print(json.dumps(results))
    if not ids or not all(ok for _,ok in results.values()):sys.exit('Incomplete import, keep previous deployment')
