import json,time,urllib.request,urllib.parse,sys,os,hashlib
from pathlib import Path
IDS=[1,20,21,1535,5114,16498,31964,38000,40748,44511]
failures={}

def get(path,base='https://api.jikan.moe/v4/') :
    cache=Path(os.environ.get('RC16_CACHE','.rc16-cache')) / (hashlib.sha256((base+path).encode()).hexdigest()+'.json')
    if cache.exists(): return json.loads(cache.read_text())
    if failures.get(base,0)>=2:
        raise RuntimeError('Source temporarily unavailable: '+base)
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(base+path,headers={'User-Agent':'GuardaAnime metadata importer','Accept':'application/vnd.api+json' if 'kitsu' in base else 'application/json'}),timeout=8) as r:
                data=json.load(r)
                cache.parent.mkdir(parents=True,exist_ok=True)
                cache.write_text(json.dumps(data))
                failures[base]=0
                return data
        except Exception:
            if attempt==1:
                failures[base]=failures.get(base,0)+1
                raise
            time.sleep(3*(attempt+1))
def kitsu(aid,rows):
    base='https://kitsu.io/api/edge/'
    q=urllib.parse.urlencode({'filter[externalSite]':'myanimelist/anime','filter[externalId]':str(aid),'include':'item'})
    mapping=get('mappings?'+q,base)
    ids={m['relationships']['item']['data']['id'] for m in mapping['data'] if m['attributes']['externalSite']=='myanimelist/anime' and str(m['attributes']['externalId'])==str(aid) and m['relationships']['item']['data']['type']=='anime'}
    if len(ids)!=1: return False
    kid=ids.pop()
    for page in range(100):
        q=urllib.parse.urlencode({'filter[mediaId]':kid,'filter[mediaType]':'Anime','page[limit]':20,'page[offset]':page*20,'sort':'number'})
        data=get('episodes?'+q,base)
        for e in data['data']:
            a=e['attributes']
            n=a.get('number')
            if type(n) is int and n>0:
                row=rows.setdefault(n,{'mal_id':n})
                if not row.get('title'): row['title']=a.get('canonicalTitle') or ''
                row.setdefault('metadata_source','Kitsu')
        if not data.get('links',{}).get('next'): return bool(rows)
        time.sleep(1)
    return False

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
        if not complete:
            try: complete=kitsu(aid,rows)
            except Exception as exc: print(f'Kitsu unavailable {aid}: {exc}',flush=True)
        old.update(episodes=[rows[n] for n in sorted(rows)],complete=complete,metadata_source='Jikan / MyAnimeList; Kitsu fallback')
        if rows:
            tmp=dest.with_suffix('.tmp')
            tmp.write_text(json.dumps(old,ensure_ascii=False),encoding='utf-8')
            tmp.replace(dest)
        total+=len(rows)-before
        print(aid,before,len(rows),flush=True)
    print('New metadata records:',total)
if __name__=='__main__':
    run(Path(sys.argv[1]))
