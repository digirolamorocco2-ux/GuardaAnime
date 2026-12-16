from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]);here=Path(__file__).parent
rows=json.loads((root/'play90/search.json').read_text());old=json.loads((root/'play89/search.json').read_text())
assert len(rows)==len({r['href'] for r in rows})==105 and rows[:96]==old
assert sum(r['kind']=='local' for r in rows)==28
assert sum(r['kind']=='archive' for r in rows)==8
assert sum(bool(r.get('sport')) for r in rows)==15
assert sum(bool(r.get('gameplay')) for r in rows)==5
s=(root/'local-video/catalogo.html').read_text()
assert '<iframe' not in s and s.count('id="play87-search"')==1
for d in json.loads((here/'records.json').read_text()):
 assert d['href'] in s and len([r for r in rows if r['href']==d['href'] and r['kind']=='official'])==1
assert all(f'data-play88-kind="{k}"' in s for k in ('official','archive','saved'))
for d in json.loads((here/'clips.json').read_text()):
 card=re.search(r'<article id="'+d['slug']+r'".*?</article>',s,re.S)[0]
 assert 'preload="none"' in card and d['credit'] in card and d['source'] in card and d['license'] in card
 for lang in ('it','en','es'):
  assert f'srclang="{lang}"' in card
  a=(root/'play90'/f'{lang}.vtt').read_text()
  assert a.startswith('WEBVTT\n') and a.count('-->')==12
 assert (root/'play90'/d['poster']).is_file()
j=(root/'play87/refine.js').read_text()
assert "fetch('/play90/search.json'" in j and "params.get('q')" in j and "u.searchParams.set('q'" in j
assert 'motion-graphics-90' in (root/'play88/player.js').read_text()
assert len(json.loads((root/'play88/search.json').read_text()))==87
print('PASS M90 105 legal sources, 28 local, exact 96 prior rows and earlier indexes, captions and deep-link search')
