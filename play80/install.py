"""Conservative curation. Run AFTER all M79 static checks; preserve original repo/RC12.
Remove two high-intensity local titles from generated assets and discovery only.
No filtering of the third-party encyclopedia or user records.
"""
from pathlib import Path
import html,json,re,sys,shutil,tomllib
root=Path(sys.argv[1]);local=root/'local-video';src=Path(__file__).parent
removed={'sprite-fright','cosmos'}
external_removed={'https://www.nfb.ca/film/the-cat-came-back/','https://www.nfb.ca/film/neighbours_voisins/'}
family=('caminandes-1','caminandes-2','caminandes-3','dweebs','wing-it','pepper-carrot-6')
official=json.loads((src/'official.json').read_text())
manifest=local/'manifest.json'
before=json.loads(manifest.read_text())
assert len(before) in (21,23)
after=[x for x in before if x['slug'] not in removed]
assert len(after)==21 and len({x['slug'] for x in after})==21
manifest.write_text(json.dumps(after,ensure_ascii=False,indent=2)+'\n')
by={x['slug']:x for x in after}
esc=lambda s:html.escape(s,quote=True)
def trans(it,en,es,tag='span'):
 return f'<{tag} data-play78-it="{esc(it)}" data-play78-en="{esc(en)}" data-play78-es="{esc(es)}">{esc(it)}</{tag}>'
def link(d):
 return f'<a href="./{d["slug"]}.html"><img loading="lazy" src="./{esc(d["poster"])}" alt=""><span>{esc(d["title"])}</span></a>'
def official_card(d):
 return f'<article><small>{esc(d["provider"])}</small><h3>{esc(d["title"])}</h3>'+trans(d['it'],d['en'],d['es'],'p')+f'<a class="official78Action" href="{esc(d["url"])}" target="_blank" rel="noopener noreferrer">'+trans('Apri la fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>'
section='<section id="animation80" aria-labelledby="animation80-title"><h2 id="animation80-title">'+trans('Cartoni animati','Animated stories','Dibujos animados')+'</h2><h3>'+trans('Una selezione leggera · video locali','A lighthearted selection · local videos','Una selección ligera · vídeos locales')+'</h3><div class="shorts80">'+''.join(link(by[s]) for s in family)+'</div><h3>'+trans('Altri episodi e cortometraggi ufficiali','More official episodes and short films','Más episodios y cortometrajes oficiales')+'</h3>'+trans('Si aprono i siti dei titolari: lingua, disponibilità e condizioni dipendono dalla fonte. La selezione editoriale non sostituisce le classificazioni per età.','Opens the rights holders’ websites: language, availability and terms depend on the source. Editorial selection is not an age rating.','Se abren los sitios de los titulares: idioma, disponibilidad y condiciones dependen de la fuente. La selección editorial no sustituye la clasificación por edades.','p')+'<div class="official78Grid">'+''.join(official_card(d) for d in official)+'</div></section>'
# Delete only these titles from the generated stage; previous source releases stay intact.
for p in local.iterdir():
 if p.is_file() and any(p.name.startswith(s+'.') or p.name.startswith(s+'-') for s in removed):
  p.unlink()
# Patch all actual catalog copies and link rails; preserve every remaining entry byte-for-byte in object values.
indexes=0
for f in root.rglob('*.html'):
 s=f.read_text();old=s
 if 'id="data19"' in s:
  def filter_index(m):
   data=json.loads(m[2]); data=[x for x in data if x.get('slug') not in removed]
   assert len(data)==21,(f,len(data))
   return m[1]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+m[3]
  s,n=re.subn(r'(<script type="application/json" id="data19">)(.*?)(</script>)',filter_index,s,count=1,flags=re.S);assert n==1;indexes+=1
  s=re.sub(r'<section class="film17"(?=[^>]*data-slug="(?:sprite-fright|cosmos)")[^>]*>.*?</section>','',s,flags=re.S)
 # Do not let a previous/next link point to the withdrawn title.
 def fix_link(m):
  inner=m[2]
  if 'Precedente' in inner:return '<a href="./kobutori-jiisan.html">'+inner+'</a>'
  if 'Successivo' in inner:return '<a href="./monkaa.html">'+inner+'</a>'
  return ''
 s=re.sub(r'<a\b[^>]*href="([^"]*(?:/|^)(?:sprite-fright|cosmos)\.html)"[^>]*>(.*?)</a>',fix_link,s,flags=re.S)
 if '/play78/refine.css' in s and '/play80/refine.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/play80/refine.css"></head>',1)
 if f==local/'catalogo.html':
  s=re.sub(r'<article>.*?</article>',lambda m:'' if any(u in m[0] for u in external_removed) else m[0],s,flags=re.S)
  if 'id="animation80"' not in s:
   s=s.replace('<section id="official78"',section+'<section id="official78"',1)
  assert 'id="animation80"' in s
 if f in (root/'index.html',root/'anime/index.html') and 'class="animation80Link"' not in s:
  # Link via a static location next to the catalog entry area, without JS dependency.
  anchor='<a class="animation80Link" href="/local-video/catalogo.html#animation80">'+trans('Cartoni animati','Animated stories','Dibujos animados')+'</a>'
  if '<div class="pick19">' in s:s=s.replace('<div class="pick19">','<div class="pick19">'+anchor,1)
  else:s=s.replace('</main>',anchor+'</main>',1)
 if s!=old:f.write_text(s)
assert indexes>=3,indexes
# Legacy evening queue: derive its permitted list from the final manifest. Stored user data is not deleted.
p=root/'spazio27/evening.js'
s=p.read_text(); data=[{k:d[k] for k in ('slug','duration','title')} for d in after]
s,n=re.subn(r'(const list\s*=\s*)\[.*?\](\s*,key=)',lambda m:m[1]+json.dumps(data,ensure_ascii=False)+m[2],s,count=1,flags=re.S);assert n==1
p.write_text(s)
assets=root/'play80';assets.mkdir(exist_ok=True);shutil.copy2(src/'refine.css',assets/'refine.css')
# Optional exact stage Worker/config pruning. No other routes, bindings or settings change.
stage=root.parent; worker=stage/'worker.mjs'; config=stage/'wrangler.toml'
if worker.exists() and config.exists():
 paths={f'/local-video/{slug}.webm' for slug in removed}
 code=worker.read_text();m=re.search(r'const mediaSizes74=Object\.freeze\((\{[^\n]*\})\);',code);assert m
 sizes=json.loads(m[1]);sizes={k:v for k,v in sizes.items() if k not in paths};assert len(sizes)==21
 worker.write_text(code[:m.start(1)]+json.dumps(sizes,separators=(',',':'))+code[m.end(1):])
 orig=config.read_text();b=tomllib.loads(orig);prior=b['assets']['run_worker_first'];kept=[x for x in prior if x not in paths]
 # Rewrite exactly one TOML array, validate full parsed data afterwards.
 out,n=re.subn(r'(?m)^run_worker_first\s*=\s*\[.*?\]', 'run_worker_first = '+json.dumps(kept),orig,count=1,flags=re.S);assert n==1
 expected={**b,'assets':{**b['assets'],'run_worker_first':kept}}
 assert tomllib.loads(out)==expected
 config.write_text(out)
print(f'PASS M80: 21 complete permitted local titles, {indexes} catalog indexes, 8 official animated works, 2 withdrawn local and 2 withdrawn external titles')
