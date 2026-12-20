"""Join the release's original metadata to its 128 public shards without renumbering titles."""
import sys,json,re,gzip,collections,shutil
from pathlib import Path
src=Path(__file__).parent
root=Path(sys.argv[1])
output=root/'schede24'
output.mkdir(exist_ok=True)
notes={}
for line in (src/'notes.txt').read_text().splitlines():
 key,title,people,summary=line.split('|')
 assert key not in notes
 notes[key]=dict(title=title,people=people.split(', '),summary=summary)
providers=json.loads((src/'providers.json').read_text())
for id,sites in providers.items():
 assert id in notes
 for k,u in sites.items():
  assert re.fullmatch({'Crunchyroll':r'https://www\.crunchyroll\.com/(?:it/)?series/[a-zA-Z0-9]+(?:/[\w-]+)?','Netflix':r'https://www\.netflix\.com/it/title/\d+'}[k],u),u
guides={}
# Preserve the exact reviewed C10 episode-guide order across filesystems.
# Future guide IDs are appended in stable lexical order; content is not changed.
guide_order={key:index for index,key in enumerate(["40748","44511","50265","20","1735","1","54789","269","2224","813","5114","38000","52991","13601","37521","23273","41467","11061","30276","31964","30","223","1535","1575","9253","21","20583","16498","48583","11757"])}
for f in sorted((root/'episode-catalog').glob('*.json'),key=lambda p:(guide_order.get(p.stem,len(guide_order)),p.stem)):
 d=json.loads(f.read_text());rows=d['episodes']
 guides[f.stem]=dict(n=len(rows),partial=not bool(d.get('complete')),links=sum(bool(r.get('url')) for r in rows))
assert guides.keys()<=notes.keys()
def dump(path,d):path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
def identity(a):return (a['title'],tuple(sorted(a['sources'])))
def load():
 with gzip.open(root/'catalog-2026-27.json.gz','rt') as f:raw=json.load(f)
 db=dict(notes=notes,guides=guides,providers=providers,date='.'.join(raw['lastUpdate'].split('-')[::-1]))
 dump(output/'catalog.json',db)
 return {identity(d):{k:d[k] for k in ('studios','producers','duration','score','synopsisIT','mediaKind','ageLabel','contentWarning') if d.get(k)} for d in raw['data']}
metadata=load()
files=sorted((root/'data').glob('anime-*.json'))
assert len(files)==128
titles={};reverse={};overlap=set()
for f in files:
 for id,a in json.loads(f.read_text()).items():
  assert id not in titles
  titles[id]=dict(id=id,name=notes.get(id,{}).get('title',a['title']),type=a['type'],year=a['animeSeason'].get('year'))
  for u in a['sources']:
   if u in reverse and reverse[u]!=id:overlap.add(u)
   reverse[u]=id
assert notes.keys()<=titles.keys(),notes.keys()-titles.keys()
for u in overlap:del reverse[u]
stat=collections.Counter()
for f in files:
 data=json.loads(f.read_text())
 for id,a in data.items():
  fields=metadata.get(identity(a))
  if fields is None:
   stat['unmatched']+=1
  else:
   a.update(fields)
  stat['records']+=1
  for k in ('duration','studios','score','synopsisIT'):
   if a.get(k):stat[k]+=1
  related=set(reverse[u] for u in a.get('relatedAnime',[]) if u in reverse)-{id}
  if related:
   stat['related']+=1
   a['near24']=sorted((titles[k] for k in related),key=lambda d:(d['year'] or 9999,d['name'],d['id']))[:8]
 dump(f,data)
print('RC24',dict(stat),len(notes),'notes,',len(providers),'titles with platform pages',flush=True)
assert stat['records']==41546 and not stat['unmatched']
