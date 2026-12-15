from pathlib import Path
import json,re,sys
from html.parser import HTMLParser
root=Path(sys.argv[1]);src=Path(__file__).parent
class Tags(HTMLParser):
 def __init__(self,s):super().__init__();self.tags=[];self.feed(s)
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
s=(root/'local-video/catalogo.html').read_text()
assert s.count('id="animation81"')==1 and s.count('/play81/refine.css')==1
part=s.split('<section id="animation81"',1)[1].split('</section>',1)[0]
tags=Tags(part).tags
urls=[d['url'] for d in json.loads((src/'official.json').read_text())]
assert len(urls)==len(set(urls))==6
assert [a['href'] for t,a in tags if t=='a']==urls
assert all(s.count(u)==1 for u in urls)
assert all(a.get('target')=='_blank' and a.get('rel')=='noopener noreferrer' for t,a in tags if t=='a')
assert all(url.startswith('https://www.nfb.ca/film/') for url in urls)
assert sum(t=='article' for t,a in tags)==6
assert not any(t in ('iframe','video','audio','source','img','script') for t,a in tags)
assert all(k in a for t,a in tags if t in ('p','span') for k in ('data-play78-it','data-play78-en','data-play78-es'))
assert len(json.loads((root/'local-video/manifest.json').read_text()))==21
assert (root/'play81/refine.css').read_bytes()==(src/'refine.css').read_bytes()
print('PASS M81: six unique official links, translations, external-only, 21 local films preserved')
