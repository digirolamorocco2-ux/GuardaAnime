from pathlib import Path
import json,sys,subprocess
root=Path(sys.argv[1]).resolve()
out=root/'public/episode-catalog'
out.mkdir(exist_ok=True)
entries=json.JSONDecoder().raw_decode((root/'public/index.html').read_text().split('const entries=')[1])[0]
h=next(x for x in entries if x['title']=='La leggenda di Hikari')
op=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {onePiece} from './one-piece.mjs';console.log(JSON.stringify(onePiece.episodes))"],cwd=root))
for aid,source,rows in [(21,'Crunchyroll',op),(2224,'Yamato Animation',[(x['episode'],x['title'],'https://www.youtube.com/watch?v='+x['id']) for x in h['episodes']])]:
    dest=out/f'{aid}.json'
    data=json.loads(dest.read_text()) if dest.exists() else dict(anime_id=aid,source=source,complete=False,episodes=[])
    eps={e['mal_id']:e for e in data['episodes']}
    for n,title,url in rows:
        eps.setdefault(n,dict(mal_id=n)).update(title=title,url=url,provider=source)
    data['episodes']=[eps[k] for k in sorted(eps)]
    if aid==2224 and set(eps)==set(range(1,20)):data['complete']=True
    dest.write_text(json.dumps(data,ensure_ascii=False))
    print(aid,len(eps))
