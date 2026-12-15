from pathlib import Path
import json,re,sys,hashlib
from html.parser import HTMLParser
root=Path(sys.argv[1]);local=root/'local-video';src=Path(__file__).parent
d=json.loads((src/'local.json').read_text());slug=d['slug'];m=json.loads((local/'manifest.json').read_text())
assert len(m)==22==len({x['slug'] for x in m}) and m[-1]['slug']==slug
assert {'monkaa','planet-earth'}<={x['slug'] for x in m} and not {'cosmos','sprite-fright'}&{x['slug'] for x in m}
if len(sys.argv)>2:assert m[:-1]==json.loads((Path(sys.argv[2])/'local-video/manifest.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert (local/(slug+'.webm')).stat().st_size==d['size']<25000000
assert sha(local/(slug+'.webm'))==d['sha256'] and sha(local/d['poster'])==d['poster_sha256']
class Tags(HTMLParser):
 def __init__(self,s):super().__init__();self.tags=[];self.feed(s)
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
players=tracks=indexes=0
for f in root.rglob('*.html'):
 s=f.read_text()
 if 'id="data19"' in s:
  a=json.loads(re.search(r'id="data19">(.*?)</script>',s,re.S)[1]);assert a==m,(f,len(a));indexes+=1
 if 'data-play77-player="true"' in s:
  players+=1;tags=Tags(s).tags;tracks+=sum(t=='track' for t,a in tags)
  assert f'href="./{slug}.html"' in s
assert players==22 and tracks==31 and indexes>=3
s=(local/(slug+'.html')).read_text();tags=Tags(s).tags
assert len([a for t,a in tags if t=='video'])==1 and not any(t=='track' for t,a in tags)
assert all(x in s for x in (d['source'],d['official'],'https://creativecommons.org/publicdomain/mark/1.0/','id="crediti-play"','data-play77-player="true"'))
for f in (root/'index.html',root/'anime/index.html',local/'catalogo.html'):assert f.read_text().count('data-slug="'+slug+'"')==1
cat=(local/'catalogo.html').read_text();assert cat.count('id="animation82"')==1
part=cat.split('<section id="animation82"',1)[1].split('</section>',1)[0];tags=Tags(part).tags
assert [a['href'] for t,a in tags if t=='a' and a.get('target')=='_blank']==[x['url'] for x in json.loads((src/'official.json').read_text())]
assert sum(t=='article' for t,a in tags)==4 and not any(t in ('iframe','video','audio','script') for t,a in tags)
assert all(a.get('rel')=='noopener noreferrer' for t,a in tags if t=='a' and a.get('target')=='_blank')
assert (root/'play82/refine.css').read_bytes()==(src/'refine.css').read_bytes()
assert f'"slug": "{slug}"' in (root/'spazio27/evening.js').read_text()
print(f'PASS M82 static: {players} local players, {tracks} captions, {indexes} indexes, exact media and poster, four official links')
