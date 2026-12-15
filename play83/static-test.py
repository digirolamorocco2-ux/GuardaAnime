from pathlib import Path
from html.parser import HTMLParser
import re,sys,json
root=Path(sys.argv[1]);src=Path(__file__).parent;count=0
for f in root.rglob('*.html'):
 s=f.read_text()
 if 'data-dr-play="true"' not in s or not re.search(r'<main\b',s):continue
 assert s.count('class="play83Skip"')==1 and s.count('/play83/refine.css')==1,(f, 'skip')
 tag=re.search(r'<main\b[^>]*>',s)[0]; id=re.search(r'\bid="([^"]+)"',tag)[1]
 assert f'class="play83Skip" href="#{id}"' in s and 'tabindex=' in tag
 assert s.index('class="play83Skip"')<s.index('<main')
 count+=1
assert count>=25
m=json.loads((root/'local-video/manifest.json').read_text());assert len(m)==22
s=(root/'local-video/catalogo.html').read_text();part=s.split('<section id="animation83"',1)[1].split('</section>',1)[0]
assert part.count('<article>')==4 and not re.search(r'<(?:iframe|video|audio|script)\b',part)
for x in json.loads((src/'official.json').read_text()):assert s.count(x['url'])==1 and x['url'] in part
print(f'PASS M83 static: {count} keyboard routes, 22 local titles, 4 nonduplicated official links')
