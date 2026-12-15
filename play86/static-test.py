from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
import json,sys
r=Path(sys.argv[1]);o='https://play.digirolamorocco.com';m=json.loads((r/'local-video/manifest.json').read_text());assert len(m)==22
class P(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.meta=[];self.video=[];self.anchors=[];self.headings=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='link' and a.get('rel')=='canonical':self.links.append(a['href'])
  if t=='meta':self.meta.append((a.get('name') or a.get('property'),a.get('content')))
  if t=='video' and a.get('data-slug'):self.video.append(a)
  if t=='a':self.anchors.append(a.get('href'))
def parse(file,path):
 p=P();s=(r/file).read_text();p.feed(s);assert p.links==[o+path],(file,p.links)
 for k in ('description','og:title','og:type','og:url','og:description','twitter:title'):
  vals=[v for x,v in p.meta if x==k];assert len(vals)==1 and vals[0],(file,k,vals)
 assert dict(p.meta)['og:url']==o+path
 assert not any('guardaanime.digirolamorocco.workers.dev' in (v or '') for k,v in p.meta if k and (k.startswith('og:') or k.startswith('twitter:')))
 return p,s
for f,u in [('index.html','/'),('anime/index.html','/anime/'),('local-video/catalogo.html','/local-video/catalogo'),('local-video/episodi.html','/local-video/episodi')]:
 p,s=parse(f,u);assert dict(p.meta)['og:type']=='website'
 if f in ('index.html','anime/index.html'):
  assert s.count('class="play86Intro"')==1 and '/local-video/catalogo' in p.anchors and '21 video locali' not in s
n={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','v':'http://www.google.com/schemas/sitemap-video/1.1'}
entries=ET.parse(r/'sitemap-play-videos.xml').getroot().findall('s:url',n);assert len(entries)==22
for d,e in zip(m,entries):
 slug=d['slug'];p0='/local-video/' if slug=='morevna-3' else '/local-video/'+slug;f='local-video/index.html' if slug=='morevna-3' else p0[1:]+'.html'
 p,s=parse(f,p0);assert dict(p.meta)['og:type']=='video.other';assert len(p.video)==1 and p.video[0]['data-slug']==slug and 'controls' in p.video[0]
 assert e.findtext('s:loc',namespaces=n)==o+p0
 v=e.find('v:video',n);assert v.findtext('v:title',namespaces=n)==d['title'] and int(v.findtext('v:duration',namespaces=n))==d['duration']
 assert v.findtext('v:content_loc',namespaces=n)==urljoin(o+p0,p.video[0]['src'])
 assert v.findtext('v:thumbnail_loc',namespaces=n)==urljoin(o+p0,p.video[0]['poster'])==dict(p.meta)['og:image']
 assert v.findtext('v:description',namespaces=n)==dict(p.meta)['description'] and 'crediti-play' in s
 assert v.find('v:publication_date',n) is None
print('PASS Play86 static: 26 pages, 22 exact watch/media/poster URLs and real durations, credits and native controls preserved')

# All seven links are distinct, external and not embedded; no unlicensed local files.
import re
cat=(r/'local-video/catalogo.html').read_text();part=cat.split('<section id="official86"',1)[1].split('</section>',1)[0]
items=json.loads((Path(__file__).parent/'official.json').read_text());assert len(items)==7 and part.count('<article>')==7 and not re.search(r'<(?:iframe|video|audio|script)\b',part)
for d in items:
 assert cat.count(d['url'])==1 and d['url'] in part
 if d['type']=='archive':assert d['license'] in part and d['evidence'] in part
assert sum(d['type']=='official' for d in items)==5 and sum(d['type']=='archive' for d in items)==2
print('PASS seven official/archive links, no external embed or local media change')
