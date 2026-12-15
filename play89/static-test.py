from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]);s=(root/'local-video/catalogo.html').read_text();rows=json.loads((root/'play89/search.json').read_text())
assert len(rows)==len({r['href'] for r in rows})==96
assert sum(r['kind']=='local' for r in rows)==27
assert sum(r['kind']=='archive' for r in rows)==8
assert sum(bool(r.get('sport')) for r in rows)==14
assert sum(bool(r.get('gameplay')) for r in rows)==4
assert len(json.loads((root/'play88/search.json').read_text()))==87
assert len(json.loads((root/'play87/search.json').read_text()))==77
assert 'role="search" aria-labelledby="play87-title"' in s
assert 'aria-describedby="play89-fantasmagorie-description"' in s and 'id="play89-fantasmagorie-description"' in s
assert '<iframe' not in s
for d in json.loads((Path(__file__).parent/'clips.json').read_text()):
 card=re.search(r'<article id="'+d['slug']+r'".*?</article>',s,re.S)[0]
 assert 'preload="none"' in card and d['license'] in card and d['source'] in card and d['credit'] in card
 assert (root/'play89'/d['poster']).is_file()
for f in [root/'index.html',root/'anime/index.html',root/'local-video/catalogo.html',*(root/'local-video').glob('*.html')]:
 h=f.read_text();assert h.count('class="play89-favourites"')==1,f
 assert '/local-video/catalogo?collection=saved#play87-search' in h and '/play89/refine.css' in h,f
assert "fetch('/play89/search.json'" in (root/'play87/refine.js').read_text()
assert 'fantasmagorie-89' in (root/'play88/player.js').read_text()
print('PASS M89 static: 96 rights sources, 27 local, two prior indexes preserved, accessible discovery, direct favourites, no preloaded embeds')
