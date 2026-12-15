from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]);s=(root/'local-video/catalogo.html').read_text();rows=json.loads((root/'play88/search.json').read_text())
assert len(rows)==len({r['href'] for r in rows})==87
assert sum(r['kind']=='local' for r in rows)==26
assert sum(r['kind']=='archive' for r in rows)==7
assert sum(bool(r.get('sport')) for r in rows)==12
assert sum(bool(r.get('gameplay')) for r in rows)==3
assert len(json.loads((root/'play87/search.json').read_text()))==77
assert len(re.findall(r'data-play88-kind="',s))==5 and '<iframe' not in s
assert 'nessun file calcistico' not in s
for d in json.loads((Path(__file__).parent/'clips.json').read_text()):
 card=re.search(r'<article id="'+d['slug']+r'".*?</article>',s,re.S)[0]
 assert 'preload="none"' in card and d['license'] in card and d['source'] in card and d['credit'] in card
 assert (root/'play88'/d['poster']).is_file()
for a in rows:
 if a['kind']!='local':assert a['href'].startswith('https://')
assert "fetch('/play88/search.json'" in (root/'play87/refine.js').read_text()
assert '/play88/player.js' in s
print('PASS M88 static catalogue, preserved M87 search index, exact licences, saved collection, no preloaded external player')
