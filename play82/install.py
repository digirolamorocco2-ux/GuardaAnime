"""Install one full hash-pinned silent film and four official external links after M81."""
from pathlib import Path
import base64,hashlib,html,json,re,shutil,subprocess,sys,tomllib
root=Path(sys.argv[1]);cache=Path(sys.argv[2]) if len(sys.argv)>2 else None
src=Path(__file__).parent;local=root/'local-video'
d=json.loads((src/'local.json').read_text());official=json.loads((src/'official.json').read_text())
slug=d['slug'];assert slug=='humorous-phases'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(p):
 assert p.stat().st_size==d['size']<25000000 and sha(p)==d['sha256']
 with p.open('rb') as f:assert f.read(4)==b'\x1a\x45\xdf\xa3'
media=local/(slug+'.webm')
if not media.exists():
 tmp=media.with_suffix('.download');assert not tmp.exists()
 try:
  if cache:shutil.copyfile(cache/d['filename'],tmp)
  else:
   assert d['media_url'].startswith('https://upload.wikimedia.org/wikipedia/commons/')
   subprocess.run(['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--retry','2','--max-time','90','--max-filesize','25000000','-o',str(tmp),d['media_url']],check=True)
  verify(tmp);tmp.rename(media)
 finally:
  if tmp.exists():tmp.unlink()
verify(media)
poster=base64.b64decode(d['poster_base64'],validate=True)
assert hashlib.sha256(poster).hexdigest()==d['poster_sha256']; p=local/d['poster']
if p.exists():assert p.read_bytes()==poster
else:p.write_bytes(poster)
fields=('slug','title','mood','kind','duration','poster','sha256','source','credit','license','info','keywords','story')
new={k:d[k] for k in fields}
def extend(old):
 assert len(old) in (21,22)
 if any(x['slug']==slug for x in old):assert old[-1]==new
 else:old.append(new)
 assert len(old)==22==len({x['slug'] for x in old})
 return old
manifest=local/'manifest.json'
manifest.write_text(json.dumps(extend(json.loads(manifest.read_text())),ensure_ascii=False,indent=2)+'\n')
e=lambda s:html.escape(s,quote=True)
def t(it,en,es,tag='span'):
 return f'<{tag} data-play78-it="{e(it)}" data-play78-en="{e(en)}" data-play78-es="{e(es)}">{e(it)}</{tag}>'
def card(prefix):
 return f'<section class="film17" data-search20="{e(d["title"]+" "+d["keywords"]+" "+d["credit"]+" "+d["info"])}" data-kind="{d["kind"]}" data-slug="{slug}"><a href="{prefix}{slug}.html"><img loading="lazy" src="{prefix}{d["poster"]}" alt=""><progress hidden max="1"></progress><h3>{e(d["title"])}</h3><small>{e(d["info"])}</small><b>Guarda ora</b></a></section>'
def patch_rail(s,active=False):
 if '<div class="rail19">' not in s:return s
 if f'href="./{slug}.html"' in s.split('<div class="rail19">',1)[1].split('</div>',1)[0]:return s
 a=f'<a href="./{slug}.html"'+(' aria-current="page"' if active else '')+f'><img loading="lazy" src="./{d["poster"]}" alt=""><span>{e(d["title"])}</span></a>'
 return re.sub(r'(<div class="rail19">.*?)(</div>)',lambda m:m[1]+a+m[2],s,count=1,flags=re.S)
target=local/(slug+'.html')
if not target.exists():
 s=(local/'glass-half.html').read_text()
 def once(a,b):
  global s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
 for a,b in [('<title>Glass Half | Play</title>',f'<title>{e(d["title"])} | Play</title>'),('content="Glass Half · Play"',f'content="{e(d["title"])} · Play"'),('content="https://guardaanime.digirolamorocco.workers.dev/local-video/glass-half"',f'content="https://play.digirolamorocco.com/local-video/{slug}"'),('content="Commedia · 3:13"',f'content="{e(d["info"])}"'),('content="https://guardaanime.digirolamorocco.workers.dev/local-video/glass-half.webp"',f'content="https://play.digirolamorocco.com/local-video/{d["poster"]}"'),('<h1 class="local-title">Glass Half</h1>',f'<h1 class="local-title">{e(d["title"])}</h1>'),('<p>Commedia · 3:13</p>',t(d['info'],'Silent historical animation · 3:00','Animación histórica muda · 3:00','p')),('data-slug="glass-half"',f'data-slug="{slug}"'),('poster="./glass-half.webp"',f'poster="./{d["poster"]}"')]:once(a,b)
 assert s.count('./glass-half.webm')==3
 s=s.replace('./glass-half.webm','./'+slug+'.webm').replace('href="./glass-half.html" aria-current="page"','href="./glass-half.html"')
 s,n=re.subn(r'<div class="pager19">.*?</div>',f'<div class="pager19"><a href="./planet-earth.html">‹ Precedente</a><a href="./catalogo.html">Tutti i video</a><a href="./singularity.html">Successivo ›</a></div>',s,count=1,flags=re.S);assert n==1
 credits='<section id="crediti-play" tabindex="-1"><h2>Crediti e licenza</h2><p>'+e(d['credit'])+'</p>'+t(d['edition'],d['edition_en'],d['edition_es'],'p')+'<p><a href="https://creativecommons.org/publicdomain/mark/1.0/">Public Domain Mark 1.0</a></p><p><a href="'+e(d['source'])+'" target="_blank" rel="noopener noreferrer">Wikimedia Commons ↗</a></p><p><a href="'+e(d['official'])+'" target="_blank" rel="noopener noreferrer">Library of Congress ↗</a></p></section>'
 s,n=re.subn(r'<section id="crediti-play".*?</section>',lambda _:credits,s,count=1,flags=re.S);assert n==1
 s=patch_rail(s,True);assert '<track' not in s
 target.write_text(s)
# Add to every generated embedded search index, every local rail and explicit card catalogues.
indexes=players=0
for f in root.rglob('*.html'):
 s=f.read_text();before=s
 if 'id="data19"' in s:
  s,n=re.subn(r'(<script type="application/json" id="data19">)(.*?)(</script>)',lambda m:m[1]+json.dumps(extend(json.loads(m[2])),ensure_ascii=False,separators=(',',':'))+m[3],s,count=1,flags=re.S);assert n==1
  if 'data-slug="planet-earth"' in s and f'data-slug="{slug}"' not in s:
   prefix='./' if f==local/'catalogo.html' else '/local-video/'
   s,n=re.subn(r'(<section class="film17"[^>]*data-slug="planet-earth"[^>]*>.*?</section>)',lambda m:m[1]+card(prefix),s,count=1,flags=re.S);assert n==1
  indexes+=1
 if 'data-play77-player="true"' in s:s=patch_rail(s);players+=1
 if "filter.value==='new21'" in s and "'dweebs','humorous-phases'" not in s:
  s=s.replace("'sintel','dweebs'].includes(card.dataset.slug)","'sintel','dweebs','humorous-phases'].includes(card.dataset.slug)")
 if f==local/'planet-earth.html':
  s,n=re.subn(r'(<div class="pager19">.*?<a href="\./)singularity(\.html">Successivo)',r'\g<1>'+slug+r'\g<2>',s,count=1,flags=re.S)
 if f==local/'catalogo.html':
  assert 'id="animation81"' in s
  if 'id="animation82"' not in s:
   cards=[]
   for x in official:
    assert x['url'].startswith('https://www.nfb.ca/film/')
    cards.append('<article><small>National Film Board of Canada</small><h3>'+e(x['title'])+'</h3>'+t(x['it'],x['en'],x['es'],'p')+'<a class="official78Action" href="'+e(x['url'])+'" target="_blank" rel="noopener noreferrer">'+t('Apri la fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
   section='<section id="animation82" aria-labelledby="animation82-title"><h2 id="animation82-title">'+t('Storie e cinema delle origini','Stories and early cinema','Historias y cine de los orígenes')+'</h2><div class="play82Local"><img loading="lazy" alt="" src="./'+d['poster']+'"><div><h3>'+e(d['title'])+'</h3>'+t('Film integrale muto · 3 min. Caricature storiche e una scena di fumo.','Complete silent film · 3 min. Historical caricatures and a smoking scene.','Película muda completa · 3 min. Caricaturas históricas y una escena de tabaco.','p')+'<a class="official78Action" href="./'+slug+'.html">'+t('Guarda su Play','Watch on Play','Ver en Play')+'</a></div></div>'+t('Altre quattro storie animate sul sito ufficiale NFB; disponibilità, lingua ed eventuali condizioni dipendono dalla fonte.','Four more animated stories from the official NFB site; access, language and any terms depend on the source.','Cuatro historias animadas más del sitio oficial NFB; el acceso, idioma y condiciones dependen de la fuente.','p')+'<div class="official78Grid">'+''.join(cards)+'</div></section>'
   assert s.count('<section id="official78"')==1;s=s.replace('<section id="official78"',section+'<section id="official78"',1)
  if '/play82/refine.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/play82/refine.css"></head>',1)
 if s!=before:f.write_text(s)
assert players==22 and indexes>=3,(players,indexes)
p=root/'spazio27/evening.js';s=p.read_text();items=[{k:x[k] for k in ('slug','duration','title')} for x in json.loads(manifest.read_text())]
s,n=re.subn(r'(const list\s*=\s*)\[.*?\](\s*,key=)',lambda m:m[1]+json.dumps(items,ensure_ascii=False)+m[2],s,count=1,flags=re.S);assert n==1;p.write_text(s)
a=root/'play82';a.mkdir(exist_ok=True);shutil.copy2(src/'refine.css',a/'refine.css')
# Extend exactly one explicit static WebM route; preserve all other bindings.
stage=root.parent; w=stage/'worker.mjs'; config=stage/'wrangler.toml'
if w.exists() and config.exists():
 path=f'/local-video/{slug}.webm';code=w.read_text();m=re.search(r'const mediaSizes74=Object\.freeze\((\{[^\n]*\})\);',code);assert m
 old=json.loads(m[1]);assert len(old) in (21,22);assert path not in old or old[path]==d['size']
 all_sizes={**old,path:d['size']};assert len(all_sizes)==22
 w.write_text(code[:m.start(1)]+json.dumps(all_sizes,separators=(',',':'))+code[m.end(1):])
 orig=config.read_text();b=tomllib.loads(orig);prior=b['assets']['run_worker_first'];expected=prior if path in prior else [path]+prior
 out,n=re.subn(r'(?m)^run_worker_first\s*=\s*\[.*?\]', 'run_worker_first = '+json.dumps(expected),orig,count=1,flags=re.S);assert n==1
 assert tomllib.loads(out)=={**b,'assets':{**b['assets'],'run_worker_first':expected}}
 config.write_text(out)
print(f'PASS M82: {players} local players, {indexes} indexes, one exact silent film, four official links')
