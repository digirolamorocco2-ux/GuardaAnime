"""Install two hash-pinned, openly licensed full works and four official external links.
Run after previous static suites. The exact upstream WebM bytes are verified before
any catalogue mutation; an upstream change must never silently replace a film.
"""
from pathlib import Path
import base64,hashlib,html,json,re,shutil,subprocess,sys
root=Path(sys.argv[1]);cache=Path(sys.argv[2]) if len(sys.argv)>2 else None
src=Path(__file__).parent;local=root/'local-video'
items=json.loads((src/'local.json').read_text())
official=json.loads((src/'official.json').read_text())
assert len(items)==2 and len(official)==4
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def verify(path,d):
 assert path.stat().st_size==d['size'] and d['size']<25000000,(path,'size mismatch/asset limit')
 assert digest(path)==d['sha256'],(path,'sha256 mismatch')
 with path.open('rb') as f:assert f.read(4)==b'\x1a\x45\xdf\xa3',path
for d in items:
 path=local/(d['slug']+'.webm')
 if path.exists():verify(path,d)
 else:
  tmp=path.with_suffix('.download')
  assert not tmp.exists(),tmp
  try:
   if cache:shutil.copyfile(cache/d['filename'],tmp)
   else:
    assert d['media_url'].startswith('https://upload.wikimedia.org/wikipedia/commons/')
    subprocess.run(['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--retry','2','--max-time','90','--max-filesize','25000000','-o',str(tmp),d['media_url']],check=True)
   verify(tmp,d);tmp.rename(path)
  finally:
   if tmp.exists():tmp.unlink()
 poster=base64.b64decode(d['poster_base64'],validate=True)
 assert hashlib.sha256(poster).hexdigest()==d['poster_sha256']
 p=local/d['poster']
 if p.exists():assert p.read_bytes()==poster
 else:p.write_bytes(poster)
assets=root/'play79';assets.mkdir(exist_ok=True)
for f in ('refine.css','refine.js'):shutil.copy2(src/f,assets/f)

def esc(s):return html.escape(s,quote=True)
def trans(it,en,es,tag='span'):
 return f'<{tag} data-play78-it="{esc(it)}" data-play78-en="{esc(en)}" data-play78-es="{esc(es)}">{esc(it)}</{tag}>'
fields=('slug','title','mood','kind','duration','poster','sha256','original_sha256','source','credit','license','info','keywords','story')
additions=[{k:d[k] for k in fields} for d in items]
slugs={d['slug'] for d in items}
def extend(old):
 assert isinstance(old,list) and len(old) in (21,23)
 existing=[d for d in old if d['slug'] in slugs]
 if existing:assert existing==additions
 else:old.extend(additions)
 assert len(old)==23 and len({d['slug'] for d in old})==23
 return old
manifest=local/'manifest.json'
manifest.write_text(json.dumps(extend(json.loads(manifest.read_text())),ensure_ascii=False,indent=2)+'\n')
def card(d,prefix):
 return f'<section class="film17" data-search20="{esc(d["title"]+" "+d["keywords"]+" "+d["credit"]+" "+d["info"])}" data-kind="{d["kind"]}" data-slug="{d["slug"]}"><a href="{prefix}{d["slug"]}.html"><img loading="lazy" src="{prefix}{d["poster"]}" alt=""><progress hidden max="1"></progress><h3>{esc(d["title"])}</h3><small>{esc(d["info"])}</small><b>Guarda ora</b></a></section>'
def rail(d,current=False):
 return f'<a href="./{d["slug"]}.html"'+(' aria-current="page"' if current else '')+f'><img loading="lazy" src="./{d["poster"]}" alt=""><span>{esc(d["title"])}</span></a>'
def patch_rail(s,slug=None):
 if '<div class="rail19">' not in s or './monkaa.html' in s.split('<div class="rail19">',1)[1].split('</div>',1)[0]:return s
 return re.sub(r'(<div class="rail19">.*?)(</div>)',lambda m:m[1]+''.join(rail(d,slug==d['slug']) for d in items)+m[2],s,count=1,flags=re.S)
def credentials(d):
 lic='https://creativecommons.org/licenses/by-sa/'+d['license'][3:]+'/'
 return f'<section id="crediti-play" tabindex="-1"><h2>Crediti e licenza</h2><p>{esc(d["credit"])}</p>{trans(d["edition"],d["edition_en"],d["edition_es"],"p")}<p><a href="{lic}">CC BY-SA {d["license"][3:]}</a></p><p><a href="{d["source"]}" target="_blank" rel="noopener noreferrer">Originale, attribuzione e licenza ↗</a></p><p><a href="{d["official"]}" target="_blank" rel="noopener noreferrer">Fonte ufficiale / originale ↗</a></p></section>'
# Reuse the already validated local player template; only work-specific values change.
template=(local/'glass-half.html').read_text()
# A repeated install starts with the existing template including its new rail.
for d in items:
 target=local/(d['slug']+'.html')
 if target.exists():continue
 s=template
 def once(a,b):
  global s
  assert s.count(a)==1,(d['slug'],a[:100],s.count(a));s=s.replace(a,b,1)
 once('<title>Glass Half | Play</title>',f'<title>{esc(d["title"])} | Play</title>')
 once('content="Glass Half · Play"',f'content="{esc(d["title"])} · Play"')
 once('content="https://guardaanime.digirolamorocco.workers.dev/local-video/glass-half"',f'content="https://play.digirolamorocco.com/local-video/{d["slug"]}"')
 once('content="Commedia · 3:13"',f'content="{esc(d["info"])}"')
 once('content="https://guardaanime.digirolamorocco.workers.dev/local-video/glass-half.webp"',f'content="https://play.digirolamorocco.com/local-video/{d["poster"]}"')
 once('<h1 class="local-title">Glass Half</h1>',f'<h1 class="local-title">{esc(d["title"])}</h1>')
 once('<p>Commedia · 3:13</p>',f'<p>{esc(d["info"])}</p>')
 once('data-slug="glass-half"',f'data-slug="{d["slug"]}"')
 once('poster="./glass-half.webp"',f'poster="./{d["poster"]}"')
 assert s.count('./glass-half.webm')==3
 s=s.replace('./glass-half.webm','./'+d['slug']+'.webm')
 s=s.replace('href="./glass-half.html" aria-current="page"','href="./glass-half.html"')
 prev='cosmos' if d['slug']=='monkaa' else 'monkaa';nxt='planet-earth' if d['slug']=='monkaa' else 'singularity'
 s,n=re.subn(r'<div class="pager19">.*?</div>',f'<div class="pager19"><a href="./{prev}.html">‹ Precedente</a><a href="./catalogo.html">Tutti i video</a><a href="./{nxt}.html">Successivo ›</a></div>',s,count=1,flags=re.S);assert n==1
 s,n=re.subn(r'<section id="crediti-play".*?</section>',lambda _:credentials(d),s,count=1,flags=re.S);assert n==1
 s=patch_rail(s,d['slug'])
 # Existing template contains no caption track. Preserve a correct no-track state.
 assert '<track' not in s
 target.write_text(s)
catalog_count=0;players=0
for f in root.rglob('*.html'):
 s=f.read_text();before=s
 if 'id="data19"' in s:
  def patch(m):
   return m[1]+json.dumps(extend(json.loads(m[2])),ensure_ascii=False,separators=(',',':'))+m[3]
  s,n=re.subn(r'(<script type="application/json" id="data19">)(.*?)(</script>)',patch,s,count=1,flags=re.S);assert n==1
  if 'data-slug="cosmos"' in s and 'data-slug="monkaa"' not in s:
   prefix='./' if f==local/'catalogo.html' else '/local-video/'
   s,n=re.subn(r'(<section class="film17"[^>]*data-slug="cosmos"[^>]*>.*?</section>)',lambda m:m[1]+''.join(card(d,prefix) for d in items),s,count=1,flags=re.S);assert n==1
  catalog_count+=1
 if 'data-play77-player="true"' in s:
  s=patch_rail(s)
  if '/play79/refine.js' not in s:s=s.replace('</body>','<script defer src="/play79/refine.js"></script></body>',1)
  players+=1
 if 'data-dr-play="true"' in s and '/play78/refine.css' in s and '/play79/refine.css' not in s:
  s=s.replace('</head>','<link rel="stylesheet" href="/play79/refine.css"></head>',1)
 if f==local/'catalogo.html' and 'id="official79"' not in s:
  cards=[]
  for d in official:
   assert d['url'].startswith('https://')
   extra=' · '+esc(d['duration']) if d.get('duration') else ''
   cards.append(f'<article><small>{esc(d["provider"])}{extra}</small><h3>{esc(d["title"])}</h3>'+trans(d['it'],d['en'],d['es'],'p')+f'<a class="official78Action" href="{esc(d["url"])}" target="_blank" rel="noopener noreferrer">'+trans('Apri la fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
  section='<section id="official79" aria-labelledby="official79-title"><h2 id="official79-title">'+trans('Altre opere integrali su fonti ufficiali','More complete works on official sources','Más obras completas en fuentes oficiales')+'</h2><p>'+trans('Solo collegamenti ai siti ufficiali. Disponibilità, lingua e condizioni dipendono dal servizio.','Links to official websites only. Availability, language and terms depend on the service.','Solo enlaces a sitios oficiales. Disponibilidad, idioma y condiciones dependen del servicio.')+'</p><div class="official78Grid">'+''.join(cards)+'</div></section>'
  s=s.replace('</main>',section+'</main>',1)
 if s!=before:f.write_text(s)
assert players==23 and catalog_count>=3,(players,catalog_count)
print(f'PASS M79 installation: {players} local players, {catalog_count} data indexes, two pinned media + posters, four new external official works')
