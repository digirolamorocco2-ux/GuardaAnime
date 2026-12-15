from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]); catalog=(root/'local-video/catalogo.html').read_text();data=json.loads((root/'play87/search.json').read_text())
assert len(data)==77 and len({d['href'] for d in data})==77
assert len([d for d in data if d['kind']=='local'])==24
assert len([d for d in data if d['kind']=='archive'])==6
for slug in ('bluey','peppapig','mashaeorso','pocoyo'):
 assert f'https://www.raiplay.it/programmi/{slug}' in catalog
 assert len([d for d in data if d['href']==f'https://www.raiplay.it/programmi/{slug}' and d['cartoon'] and d['kind']=='official'])==1
family=re.search(r'<section id="family87".*?</section>',catalog,re.S)[0]
assert len(re.findall('<article>',family))==4 and not re.search(r'<(?:iframe|video|audio)\b',family)
assert catalog.count('id="play87-search"')==1
assert 'src="/local-video/football-87.webm"' in catalog and 'src="/local-video/gameplay-87.webm"' in catalog
sport=re.search(r'<section id="sport87".*?</section>',catalog,re.S)[0]
assert sum(bool(d.get('sport')) for d in data)==8
assert sport.count('class="play87-embed"')==2 and '<iframe' not in sport
for d in data:
 if d['kind']=='local':
  path=d['href'].split('/')[-1]
  if '#' in path:assert 'id="'+path.split('#')[-1]+'"' in catalog
  else:assert (root/'local-video'/(path+'.html' if path else 'index.html')).is_file()
 else:assert d['href'].startswith('https://')
for f in [root/'index.html',root/'anime/index.html',root/'local-video/catalogo.html',root/'local-video/episodi.html',*(root/'local-video').glob('*.html')]:
 s=f.read_text();assert s.count('class="play87-discover"')==1,f
 assert '/play87/refine.js' in s and '/play87/refine.css' in s,f
 if f.parent.name=='local-video' and f.name not in ('catalogo.html','episodi.html') and '<video' in s:assert len(re.findall(r'<video\b',s))==1 and 'controls playsinline' in s,f
print('PASS M87 static: 77 sources, 24 local, 4 RaiPlay, 6 archive sources, all primary static routes, no preloaded third-party embeds')
