from pathlib import Path
import hashlib,json,re,sys
from html.parser import HTMLParser
root=Path(sys.argv[1]);local=root/'local-video'
src=Path(__file__).parent
items=json.loads((src/'local.json').read_text());official=json.loads((src/'official.json').read_text())
m=json.loads((local/'manifest.json').read_text());assert len(m)==23 and len({d['slug'] for d in m})==23
if len(sys.argv)>2:
 old=Path(sys.argv[2])/'local-video'/'manifest.json'
 assert m[:21]==json.loads(old.read_text())
class Tags(HTMLParser):
 def __init__(self,s):super().__init__();self.tags=[];self.feed(s)
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
tracks=0
for d in m:
 f=local/(('index' if d['slug']=='morevna-3' else d['slug'])+'.html')
 s=f.read_text();tags=Tags(s).tags
 assert s.count('/play79/refine.js')==1 and s.count('/play79/refine.css')==1,f
 v=[a for t,a in tags if t=='video' and 'data-play77-player' in a]
 assert len(v)==1 and 'controls' in v[0] and 'playsinline' in v[0],f
 tracks+=sum(t=='track' for t,a in tags)
 assert 'id="crediti-play"' in s
 if len(sys.argv)>2 and d in m[:21]:
  old=Path(sys.argv[2])/'local-video'/f.name
  oldtags=Tags(old.read_text()).tags
  assert [a for t,a in oldtags if t in ('video','track')]==[a for t,a in tags if t in ('video','track')],f
assert tracks==31
for d in items:
 p=local/(d['slug']+'.webm')
 assert p.stat().st_size==d['size'] and d['size']<25000000 and sha(p)==d['sha256']
 assert sha(local/d['poster'])==d['poster_sha256']
 tags=Tags((local/(d['slug']+'.html')).read_text()).tags
 assert any(a.get('href')==d['source'] for t,a in tags if t=='a')
 assert any(a.get('href')=='https://creativecommons.org/licenses/by-sa/'+d['license'][3:]+'/' for t,a in tags if t=='a')
 assert not any(t=='track' for t,a in tags)
for f in (root/'index.html',root/'anime/index.html',local/'catalogo.html'):
 s=f.read_text();data=json.loads(re.search(r'id="data19">(.*?)</script>',s,re.S)[1])
 assert data[-2:]==m[-2:] and len(data)==23,f
 for d in items:assert s.count('data-slug="'+d['slug']+'"')==1,f
cat=(local/'catalogo.html').read_text()
section=cat.split('<section id="official79"',1)[1].split('</section>',1)[0]
tags=Tags('<section id="official79"'+section+'</section>').tags
assert not any(t in ('video','iframe','source','audio') for t,a in tags)
links=[a for t,a in tags if t=='a']
assert [a['href'] for a in links]==[d['url'] for d in official]
assert all(a['target']=='_blank' and a['rel']=='noopener noreferrer' for a in links)
assert 'id="official78"' in cat
print('PASS M79 static: 23 players, 31 existing subtitle tracks, two exact media/poster hashes, four official links, old manifest entries preserved')
