import json,re,sys
from pathlib import Path
from html.parser import HTMLParser
root=Path(sys.argv[1]);local=root/'local-video'
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__();self.ids={};self.links=[];self.feed(s)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids[a['id']]=a
        if tag=='a':self.links.append(a)
m=json.loads((local/'manifest.json').read_text());count=0;data=None
for f in root.rglob('*.html'):
    s=f.read_text()
    if 'class="spot18"' not in s:continue
    p=Page(s);d=json.loads(re.search(r'id="featured76Data">(.*?)</script>',s,re.S)[1])
    if data is None:data=d
    assert data==d and len(d)==3
    assert p.ids['watch18']['href']==d[0]['href'] and p.ids['credits76']['href']==d[0]['creditHref']
    assert p.ids['cover18']['src']==d[0]['poster']
    for k in ('title','meta','story'):assert d[0][k] in s
    assert 'class="slides18" hidden' in s and 'class="arrows18" hidden' in s
    assert "const spot=document.querySelector('.spot18'),cover=" not in s
    count+=1
assert count>=2 and len(m)==21
assert "const spot=document.querySelector('.spot18')" not in (root/'cinema18/theme.js').read_text()
for d in m:
    f=local/(('index' if d['slug']=='morevna-3' else d['slug'])+'.html');s=f.read_text();p=Page(s)
    assert 'crediti-play' in p.ids and any(a.get('href')=='#crediti-play' for a in p.links),f
    if d.get('source'):assert any(a.get('href')==d['source'] for a in p.links),f
    if d.get('license'):
        license=d['license'];license_path='by-sa/'+license[3:] if license.startswith('sa-') else 'by/'+license
        assert any(a.get('href')=='https://creativecommons.org/licenses/'+license_path+'/' for a in p.links),f
s=(local/'catalogo.html').read_text();p=Page(s)
assert 'id="external76title"' in s
for url in ('https://studio.blender.org/projects/agent-327/','https://studio.blender.org/projects/agent-327/pages/about/'):
    assert any(a.get('href')==url and a.get('target')=='_blank' and {'noopener','noreferrer'}<=set(a.get('rel','').split()) for a in p.links)
print('PASS Play76 static checks:',count,'synchronized heroes, 21 existing credit sections, official external destination')
