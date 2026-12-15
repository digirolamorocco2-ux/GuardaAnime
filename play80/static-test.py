from pathlib import Path
import json,re,sys
from html.parser import HTMLParser
root=Path(sys.argv[1]);local=root/'local-video'
class Tags(HTMLParser):
 def __init__(self,s):super().__init__();self.tags=[];self.feed(s)
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
m=json.loads((local/'manifest.json').read_text());slugs={x['slug'] for x in m}
assert len(m)==len(slugs)==21 and {'monkaa','planet-earth'}<=slugs and not {'sprite-fright','cosmos'}&slugs
tracks=0;indexes=0
for f in root.rglob('*.html'):
 s=f.read_text();p=Tags(s)
 if 'id="data19"' in s:
  data=json.loads(re.search(r'id="data19">(.*?)</script>',s,re.S)[1]);assert {x['slug'] for x in data}==slugs and len(data)==21;indexes+=1
 for t,a in p.tags:
  if t in ('a','img','video','source'):
   for name in ('href','src','poster'):
    assert not re.search(r'(?:^|/)(?:sprite-fright|cosmos)(?:\.|/|$)',a.get(name,'')),(f,t,a)
  assert a.get('href') not in ('https://www.nfb.ca/film/neighbours_voisins/','https://www.nfb.ca/film/the-cat-came-back/'),f
 if 'data-play77-player="true"' in s:tracks+=sum(t=='track' for t,a in p.tags)
assert tracks==31 and indexes>=3
for slug in slugs:
 f=local/(('index' if slug=='morevna-3' else slug)+'.html');s=f.read_text()
 assert 'data-play77-player="true"' in s and 'id="crediti-play"' in s and '/play80/refine.css' in s
assert not any(f.name.startswith(('sprite-fright.','cosmos.','sprite-fright-','cosmos-')) for f in local.iterdir())
cat=(local/'catalogo.html').read_text()
section=cat.split('<section id="animation80"',1)[1].split('</section>',1)[0];tags=Tags(section).tags
urls=[d['url'] for d in json.loads((Path(__file__).parent/'official.json').read_text())]
assert [a['href'] for t,a in tags if t=='a' and a.get('target')=='_blank']==urls
assert sum(t=='article' for t,a in tags)==8 and sum(t=='img' for t,a in tags)==6
assert all(a.get('rel')=='noopener noreferrer' for t,a in tags if t=='a' and a.get('target')=='_blank')
assert not any(t in ('iframe','video','audio','source') for t,a in tags)
for f in (root/'index.html',root/'anime/index.html'):assert 'class="animation80Link"' in f.read_text()
assert (root/'play80/refine.css').is_file()
print(f'PASS M80 static: {indexes} indexes and 21 playable pages, 31 captions, excluded links absent, six local animation picks, eight official sources, no embedding')
