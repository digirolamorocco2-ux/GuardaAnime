from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]);here=Path(__file__).parent
rows=json.loads((root/'play91/search.json').read_text())
old=json.loads((root/'play90/search.json').read_text())
assert len(rows)==len({r['href'] for r in rows})==109 and rows[:105]==old
assert sum(r['kind']=='local' for r in rows)==28
assert sum(r['kind']=='official' for r in rows)==73
assert sum(r['kind']=='archive' for r in rows)==8
s=(root/'local-video/catalogo.html').read_text()
assert len(re.findall(r'<h1(?:\s|>)',s))==1 and 'id="play87-title"' in s
assert '<iframe' not in s and s.count('id="play87-search"')==1
for d in json.loads((here/'records.json').read_text()):
 assert d['href'] in s and len([r for r in rows if r['href']==d['href'] and r['kind']=='official'])==1
 assert re.search(r'<a href="'+re.escape(d['href'])+r'" target="_blank" rel="noopener noreferrer">',s)
for anchor in ('play91-local','family87','sport87','game87','official86'):
 assert 'href="#'+anchor+'"' in s and 'id="'+anchor+'"' in s
for p in root.rglob('*.html'):
 if 'class="play87-discover"' in p.read_text():
  assert p.read_text().count('/play91/refine.css')==1 and p.read_text().count('/play91/nav.js')==1,p
assert '/play91/refine.css' in (root.parent/'anime-pages.mjs').read_text()
assert "fetch('/play91/search.json'" in (root/'play87/refine.js').read_text()
print('PASS M91 109 unique legal records, frozen prior indexes, semantic heading, direct section anchors, 4 RaiPlay sources and shared nav')
