"""M89: add a curated legal collection and accessible, deep-linkable discovery."""
from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]);here=Path(__file__).parent;out=root/'play89';out.mkdir(exist_ok=True)
E=lambda s:html.escape(str(s),quote=True)
def tr(tag,it,en,es):return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
data=json.loads((root/'play88/search.json').read_text());assert len(data)==87
p=root/'local-video/catalogo.html';s=p.read_text()
def add(section,new):
 global s
 s,n=re.subn(r'(<section id="'+section+r'"[^>]*>.*?)(</section>)',lambda m:m[1]+new+m[2],s,count=1,flags=re.S);assert n==1
def cards(records,kind,collection):
 items=[]
 for title,href,provider,it,en,es in records:
  d=dict(title=title,href=href,kind=kind,provider=provider,cartoon=collection=='cartoon',desc=it,keywords=collection+' '+('calcio football fútbol Inter sintesi highlights' if collection=='sport' else 'cartoni animati animation dibujos' if collection=='cartoon' else 'videogiochi gameplay racing trailer'))
  if collection in ('sport','gameplay'):d[collection]=True
  data.append(d)
  label=tr('span','Apri archivio','Open archive','Abrir archivo') if kind=='archive' else tr('span','Apri fonte ufficiale','Open official source','Abrir fuente oficial')
  items.append('<article><small>'+E(provider)+'</small><h3>'+E(title)+'</h3>'+tr('p',it,en,es)+'<a href="'+E(href)+'" target="_blank" rel="noopener noreferrer">'+label+'</a></article>')
 return '<div class="official78Grid play88-grid">'+''.join(items)+'</div>'
add('family87',cards([
 ('44 Gatti','https://www.raiplay.it/raiplay/programmi/44gatti','RaiPlay','Quattro gatti musicisti e le loro avventure.','Four musician cats and their adventures.','Cuatro gatos músicos y sus aventuras.'),
 ('Topo Gigio','https://www.raiplay.it/programmi/topogigio','RaiPlay','Le avventure del piccolo topolino e dei suoi amici.','The adventures of a little mouse and his friends.','Las aventuras de un ratoncito y sus amigos.'),
 ('Bing','https://www.raiplay.it/programmi/bing','RaiPlay','Piccole scoperte e sfide quotidiane.','Little discoveries and everyday challenges.','Pequeños descubrimientos y retos cotidianos.'),
 ('Grisù','https://www.raiplay.it/programmi/grisu','RaiPlay','Un draghetto che sogna di diventare pompiere.','A young dragon who dreams of becoming a firefighter.','Un dragoncito que sueña con ser bombero.')],'official','cartoon'))
add('family87',cards([('Gertie the Dinosaur (1914)','https://commons.wikimedia.org/wiki/File:Winsor_McCay_(1914)Gertie_the_Dinosaur.webm','Wikimedia Commons','Il classico di Winsor McCay nella copia d’archivio.','The Winsor McCay classic in an archival copy.','El clásico de Winsor McCay en una copia de archivo.')],'archive','cartoon'))
add('sport87',cards([
 ('Inter Women · Video e sintesi','https://www.inter.it/it/inter-tv/canale/femminile','Inter TV','Partite, sintesi e contenuti della squadra femminile dalla fonte ufficiale.','Women’s team videos and highlights from the official source.','Vídeos y resúmenes del equipo femenino desde la fuente oficial.'),
 ('Inter · Settore giovanile','https://www.inter.it/it/inter-tv/canale/primavera','Inter TV','Sintesi e video della Primavera e del settore giovanile.','Youth and Primavera highlights and videos.','Resúmenes y vídeos de la cantera.')],'official','sport'))
add('game87',cards([('SuperTuxKart 1.5 · Trailer ufficiale','https://www.youtube.com/watch?v=H1Lo7PlTGBk','SuperTuxKart','Trailer pubblicato dal canale ufficiale del gioco di corse open source.','Trailer published by the official open-source racing game channel.','Tráiler publicado por el canal oficial del juego de carreras de código abierto.')],'official','gameplay'))
for d in json.loads((here/'clips.json').read_text()):
 slug=d['slug'];title=d['title'];data.append(dict(title=title,href='/local-video/catalogo#'+slug,kind='local',provider=d['provider'],cartoon=True,desc=d['desc'],keywords='animazione corto cinema muto Émile Cohl 1908 animation silent',saveKey='ga.watch.'+slug))
 shutil.copy2(here/'posters'/d['poster'],out/d['poster'])
 card='<article id="'+slug+'" class="play87-local-card"><h3>'+E(title)+'</h3>'+tr('p',d['desc'],d['en'],d['es'])+'<video controls playsinline preload="none" style="aspect-ratio:4/3" poster="/play89/'+E(d['poster'])+'" src="/local-video/'+slug+'.webm" aria-label="'+E(title)+'" aria-describedby="play89-fantasmagorie-description"><a href="/local-video/'+slug+'.webm">'+tr('span','Apri video locale','Open local video','Abrir vídeo local')+'</a></video><p class="play87-credit">'+E(d['credit'])+' · <a href="'+E(d['license'])+'">'+E(d['license_label'])+'</a> · '+E(d['edition'])+' · <a href="'+E(d['source'])+'">'+tr('span','Fonte e attribuzione','Source and attribution','Fuente y atribución')+'</a></p><details class="play89-description" id="play89-fantasmagorie-description"><summary>'+tr('span','Descrizione visiva','Visual description','Descripción visual')+'</summary>'+tr('p','Un film muto con linee chiare su sfondo scuro: figure disegnate a mano si trasformano continuamente in personaggi, oggetti e nuove forme.','A silent film with pale lines against a dark background: hand-drawn figures continuously transform into characters, objects and new shapes.','Película muda con líneas claras sobre fondo oscuro: figuras dibujadas a mano se transforman en personajes, objetos y nuevas formas.')+'</details></article>'
 add('family87',card)
# A real labelled search landmark; status and input relationships for assistive technology.
needle='<div id="play87-form" hidden>';assert s.count(needle)==1;s=s.replace(needle,'<div id="play87-form" role="search" aria-labelledby="play87-title" hidden>')
s=s.replace('id="play87-q" type="search"','id="play87-q" aria-describedby="play87-status" type="search"',1)
s=s.replace('id="play87-kind"','id="play87-kind" aria-controls="play87-results" aria-describedby="play87-status"',1)
s=s.replace('</head>','<script defer src="/play89/player.js"></script></head>',1);p.write_text(s)
assert len(data)==96 and len({d['href'] for d in data})==96
(out/'search.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
# Preserve previously generated asset paths and the two earlier indexes.
p=root/'play87/refine.js';js=p.read_text()
def patch(a,b):
 global js
 assert js.count(a)==1,a;js=js.replace(a,b)
patch("fetch('/play88/search.json'","fetch('/play89/search.json'")
patch('status.textContent=matches.length?matches.length+\' \'+w[5]:w[6];', '''const emptySaved={it:'Nessun preferito. Salva un titolo per ritrovarlo qui.',en:'No favourites yet. Save a title to find it here.',es:'Todavía no hay favoritos. Guarda un título para encontrarlo aquí.'};
   const lockedSaved={it:'Sblocca il profilo per accedere ai preferiti.',en:'Unlock your profile to access favourites.',es:'Desbloquea tu perfil para acceder a favoritos.'};
   status.textContent=matches.length?matches.length+' '+w[5]:kind==='saved'&&!allowed()?(lockedSaved[language()]||lockedSaved.it):kind==='saved'&&!query?(emptySaved[language()]||emptySaved.it):w[6];''')
patch("q.addEventListener('input',show);filter.addEventListener('change',show);",'''q.addEventListener('input',show);
  function syncURL(){try{const u=new URL(location.href);if(filter.value==='all')u.searchParams.delete('collection');else u.searchParams.set('collection',filter.value);history.replaceState(null,'',u.pathname+u.search+u.hash)}catch{}}
  filter.addEventListener('change',()=>{syncURL();show()});''')
patch("q.value='';filter.value='all';show();q.focus()", "q.value='';filter.value='all';syncURL();show();q.focus()")
patch("filter.value=a.dataset.play88Kind;q.value='';show();filter.focus()", "filter.value=a.dataset.play88Kind;q.value='';syncURL();show();filter.focus()")
patch("  const collectionLinks=[...document.querySelectorAll('[data-play88-kind]')];", "  const collectionLinks=[...document.querySelectorAll('[data-play88-kind]')];const shortcut=document.querySelector('.play89-favourites');")
patch("   syncCards();", "   syncCards();if(shortcut){if(filter.value==='saved')shortcut.setAttribute('aria-current','true');else shortcut.removeAttribute('aria-current');}")
patch("  const auth=new MutationObserver(show);", '''  if(shortcut)shortcut.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;e.preventDefault();filter.value='saved';q.value='';syncURL();show();filter.focus();});
  const auth=new MutationObserver(show);''')

patch(" }).catch(()=>{});"," }).catch(()=>{const msg={it:'Ricerca non disponibile. Esplora le raccolte qui sotto.',en:'Search unavailable. Browse the collections below.',es:'Búsqueda no disponible. Explora las colecciones a continuación.'};const fallback=document.querySelector('#play87-fallback');if(fallback){fallback.hidden=false;fallback.textContent=msg[language()]||msg.it}});")
p.write_text(js)
p=root/'play88/player.js';js=p.read_text()
old='football-87|gameplay-87|gameplay-88|animation-88';assert js.count(old)==1
p.write_text(js.replace(old,old+'|fantasmagorie-89'))
# A small crawlable favourites shortcut reaches the existing profile-scoped collection.
fav='<a class="play89-favourites" href="/local-video/catalogo?collection=saved#play87-search">'+tr('span','Preferiti','Favourites','Favoritos')+'</a>'
css='<link rel="stylesheet" href="/play89/refine.css">'
count=0
for p in root.rglob('*.html'):
 s=p.read_text()
 if 'class="play87-discover"' not in s:continue
 s,n=re.subn(r'(<a class="play87-discover"[^>]*>.*?</a>)',lambda m:m[1]+fav,s,count=1,flags=re.S);assert n==1,p
 s=s.replace('</head>',css+'</head>',1);p.write_text(s);count+=1
p=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'anime-pages.mjs'
s=p.read_text();s,n=re.subn(r'(<a class="play87-discover"[^>]*>.*?</a>)',lambda m:m[1]+fav,s,count=1,flags=re.S);assert n==1
p.write_text(s.replace('</head>',css+'</head>',1))
for f in ('refine.css','player.js'):shutil.copy2(here/f,out/f)
assert count>=26
print(f'PASS M89 {count} static pages + generated routes, 96 sources, 27 local, 8 archives, 14 football, 4 gameplay')
