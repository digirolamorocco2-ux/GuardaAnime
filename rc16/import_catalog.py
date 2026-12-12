import json,time,urllib.request,sys,os
from pathlib import Path
IDS=[1,20,21,1535,5114,16498,31964,38000,40748,44511]
def get(path):
    cache=Path(os.environ.get('RC16_CACHE','.rc16-cache')) / (path.replace('/','_').replace('?','_')+'.json')
    if cache.exists(): return json.loads(cache.read_text())
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://api.jikan.moe/v4/'+path,headers={'User-Agent':'GuardaAnime metadata importer'}),timeout=20) as r:
                data=json.load(r)
                cache.parent.mkdir(parents=True,exist_ok=True)
                cache.write_text(json.dumps(data))
                return data
        except Exception:
            if attempt==2: raise
            time.sleep(3*(attempt+1))
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    total=0
    for aid in IDS:
        dest=out/f'{aid}.json'
        old=json.loads(dest.read_text()) if dest.exists() else {'anime_id':aid,'episodes':[]}
        rows={e['mal_id']:e for e in old['episodes']}
        before=len(rows)
        complete=False
        for page in range(1,21):
            try:
                data=get(f'anime/{aid}/episodes?page={page}')
            except Exception as exc:
                print(f'Unavailable {aid} page {page}: {exc}',flush=True)
                break
            for e in data['data']:
                n=e['mal_id']
                if type(n) is int and n>0:
                    row=rows.setdefault(n,{'mal_id':n})
                    row.setdefault('title',e.get('title') or '')
            time.sleep(1)
            if not data['pagination']['has_next_page']:
                complete=True
                break
        old.update(episodes=[rows[n] for n in sorted(rows)],complete=complete,metadata_source='Jikan / MyAnimeList')
        if rows:
            tmp=dest.with_suffix('.tmp')
            tmp.write_text(json.dumps(old,ensure_ascii=False),encoding='utf-8')
            tmp.replace(dest)
        total+=len(rows)-before
        print(aid,before,len(rows),flush=True)
    print('New metadata records:',total)
if __name__=='__main__':
    run(Path(sys.argv[1]))
