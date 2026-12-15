"""Preserve local videos, track counts, official links and editorial identity."""
from pathlib import Path
import json,re,sys
from html.parser import HTMLParser
root=Path(sys.argv[1]);local=root/'local-video'
class Tags(HTMLParser):
 def __init__(self,s):
  super().__init__();self.tags=[];self.feed(s)
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
data=json.loads((Path(__file__).parent/'official.json').read_text())
manifest=json.loads((local/'manifest.json').read_text())
count=tracks=0
for d in manifest:
 p=local/(('index' if d['slug']=='morevna-3' else d['slug'])+'.html')
 s=p.read_text();tags=Tags(s).tags
 assert s.count('/play78/refine.js')==1 and s.count('/play78/refine.css')==1,p
 v=[a for t,a in tags if t=='video' and 'data-play77-player' in a]
 assert len(v)==1 and 'controls' in v[0] and 'playsinline' in v[0] and d['slug'] in v[0]['src'],p
 assert 'id="crediti-play"' in s
 tr=[a for t,a in tags if t=='track'];tracks+=len(tr);count+=1
 if len(sys.argv)>2:
  old=Path(sys.argv[2])/'local-video'/p.name
  oldtags=Tags(old.read_text()).tags
  assert [a for t,a in oldtags if t=='video' or t=='track']==[a for t,a in tags if t=='video' or t=='track'],p
assert count==21 and tracks==31
cat=(local/'catalogo.html').read_text()
section=cat.split('<section id="official78"',1)[1].split('</section>',1)[0]
tags=Tags('<section id="official78"'+section+'</section>').tags
assert not any(t in ('video','iframe','source','audio') for t,a in tags)
links=[a for t,a in tags if t=='a']
assert len(links)==6 and [a['href'] for a in links]==[d['url'] for d in data]
assert all(a['target']=='_blank' and a['rel']=='noopener noreferrer' for a in links)
for p in (root/'index.html',root/'anime/index.html',local/'catalogo.html'):
 s=p.read_text();assert s.count('/play78/refine.js')==1 and s.count('/play78/refine.css')==1,p
for f in (root/'spazio27/front-4925fe19d308d1.js',root/'local-video/profile.js',root/'local-video/cinema21.js'):
 s=f.read_text();assert "toUpperCase()||'GA'" not in s and "toUpperCase()||'P'" in s,f
print(f'PASS M78 static: {count} local players, {tracks} original tracks, six distinct external rights-holder links, no external embed')
