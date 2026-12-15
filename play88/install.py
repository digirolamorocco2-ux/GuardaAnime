"""Add rights-checked content and scoped usability improvements to the M87 release."""
from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]);here=Path(__file__).parent;out=root/'play88';out.mkdir(exist_ok=True)
E=lambda s:html.escape(str(s),quote=True)
def tr(tag,it,en,es):return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
data=json.loads((root/'play87/search.json').read_text());assert len(data)==77
p=root/'local-video/catalogo.html';s=p.read_text()
def add(section,new):
 global s
 pattern=r'(<section id="'+section+r'"[^>]*>.*?)(</section>)'
 s,n=re.subn(pattern,lambda m:m[1]+new+m[2],s,count=1,flags=re.S);assert n==1
def cards(records,kind,collection):
 items=[]
 for title,href,provider,it,en,es in records:
  d=dict(title=title,href=href,kind=kind,provider=provider,cartoon=collection=='cartoon',desc=it,keywords=collection+' '+('calcio football fútbol Inter Champions League highlights sintesi' if collection=='sport' else 'cartoni animati animation dibujos' if collection=='cartoon' else 'videogiochi gameplay gaming'))
  if collection in ('sport','gameplay'):d[collection]=True
  data.append(d)
  items.append('<article><small>'+E(provider)+'</small><h3>'+E(title)+'</h3>'+tr('p',it,en,es)+'<a href="'+E(href)+'" target="_blank" rel="noopener noreferrer">'+(tr('span','Apri archivio','Open archive','Abrir archivo') if kind=='archive' else tr('span','Apri fonte ufficiale','Open official source','Abrir fuente oficial'))+'</a></article>')
 return '<div class="official78Grid play88-grid">'+''.join(items)+'</div>'
add('family87',cards([
 ('Heidi 3D','https://www.raiplay.it/programmi/heidi3d','RaiPlay','Una nuova interpretazione delle avventure di Heidi.','A new interpretation of Heidi’s adventures.','Una nueva interpretación de las aventuras de Heidi.'),
 ('Ape Maia 3D','https://www.raiplay.it/programmi/apemaia3d','RaiPlay','La piccola ape esplora la natura e scopre nuove amicizie.','The little bee explores nature and makes friends.','La pequeña abeja explora la naturaleza y hace amigos.'),
 ('Barbapapà · Una grande famiglia felice','https://www.raiplay.it/programmi/barbapapa-unagrandefamigliafelice/episodi/episodi','RaiPlay','Le avventure della famiglia Barbapapà.','The adventures of the Barbapapa family.','Las aventuras de la familia Barbapapá.')],'official','cartoon'))
old=['Video delle fonti ufficiali: nessun file calcistico è ospitato da Play.','Official sources: no football files are hosted by Play.','Fuentes oficiales: Play no aloja archivos de fútbol.']
new=['Le partite professionistiche sono disponibili soltanto presso i titolari dei diritti. Play ospita unicamente il breve video amatoriale con licenza aperta.','Professional match footage is available only through the rightsholders. Play hosts only the short open-licensed amateur video.','Los partidos profesionales están disponibles solo a través de los titulares de derechos. Play aloja únicamente el breve vídeo amateur con licencia abierta.']
for a,b in zip(old,new):
 assert E(a) in s;s=s.replace(E(a),E(b))
add('sport87',cards([
 ('Inter TV · Sintesi estese','https://www.inter.it/it/inter-tv/category/extended-highlights','Inter TV','Sintesi estese dalla fonte ufficiale; accesso secondo disponibilità.','Extended highlights from the official source; access subject to availability.','Resúmenes ampliados desde la fuente oficial; acceso según disponibilidad.'),
 ('UEFA.tv · Champions League','https://www.uefa.com/uefachampionsleague/uefatv/','UEFA','Video e highlights sul servizio ufficiale UEFA.','Videos and highlights on the official UEFA service.','Vídeos y resúmenes en el servicio oficial UEFA.'),
 ('Inter – Barcellona · Highlights UEFA','https://it.uefa.com/uefachampionsleague/video/025a-0ea094e7725a-9ab1781ca981-1000--highlights-inter-1-2-barcelona/','UEFA','Sintesi nell’archivio ufficiale UEFA.','Highlights in UEFA’s official archive.','Resumen en el archivo oficial UEFA.'),
 ('Dortmund – Inter · Highlights UEFA','https://www.uefa.com/news-media/video/02ac-2244ca2f1907-4c31ef28157b-1000--champions-league-highlights-b-dortmund-2-1-inter/','UEFA','Sintesi sul sito ufficiale UEFA.','Highlights on the official UEFA website.','Resumen en el sitio web oficial UEFA.')],'official','sport'))
add('game87',cards([('SuperTux · Frosted Fields speedrun','https://commons.wikimedia.org/wiki/File:SuperTux_Frosted_Fields_speedrun.webm','Wikimedia Commons · Dexxor','Speedrun nell’archivio pubblico; guarda l’originale e consulta la licenza GPL indicata nella fonte.','Speedrun in the public archive; view the original and the GPL licence on the source page.','Speedrun en el archivo público; consulta el vídeo original y su licencia GPL.')],'archive','gameplay'))
for d in json.loads((here/'clips.json').read_text()):
 slug=d['slug'];title=d['title'];item=dict(title=title,href='/local-video/catalogo#'+slug,kind='local',provider=d['provider'],cartoon=d['cartoon'],desc=d['desc'],keywords='animazione corto animation' if d['cartoon'] else '0 A.D. gameplay gaming videogiochi strategia',saveKey='ga.watch.'+slug)
 if d['section']=='gameplay':item['gameplay']=True
 data.append(item);shutil.copy2(here/'posters'/d['poster'],out/d['poster'])
 card='<article id="'+slug+'" class="play87-local-card"><h3>'+E(title)+'</h3>'+tr('p',d['desc'],d['en'],d['es'])+'<video controls playsinline preload="none" style="aspect-ratio:'+str(d['width'])+'/'+str(d['height'])+'" poster="/play88/'+E(d['poster'])+'" src="/local-video/'+slug+'.webm" aria-label="'+E(title)+'"><a href="/local-video/'+slug+'.webm">'+tr('span','Apri video locale','Open local video','Abrir vídeo local')+'</a></video><p class="play87-credit">'+E(d['credit'])+' · <a href="'+E(d['license'])+'">'+E(d['license_label'])+'</a> · '+E(d['edition'])+' · <a href="'+E(d['source'])+'">'+tr('span','Fonte e attribuzione','Source and attribution','Fuente y atribución')+'</a></p></article>'
 add('family87' if d['cartoon'] else 'game87',card)
s=s.replace(tr('span','Trova film, serie e cartoni','Find films, series and cartoons','Busca películas, series y dibujos'),tr('span','Trova qualcosa da guardare','Find something to watch','Encuentra algo para ver'))
collections=[('cartoon','Cartoni animati','Cartoons','Dibujos'),('sport','Calcio','Football','Fútbol'),('gameplay','Gameplay','Gameplay','Gameplay'),('local','Video locali','Local videos','Vídeos locales'),('saved','Preferiti','Favourites','Favoritos')]
nav='<nav class="play88-collections" aria-label="Raccolte / Collections">'+''.join('<a data-play88-kind="'+k+'" href="/local-video/catalogo?collection='+k+'#play87-search">'+tr('span',it,en,es)+'</a>' for k,it,en,es in collections)+'</nav>'
needle='<div id="play87-form" hidden>';assert s.count(needle)==1;s=s.replace(needle,nav+needle)
s=s.replace('</head>','<link rel="stylesheet" href="/play88/refine.css"><script defer src="/play88/player.js"></script></head>',1)
p.write_text(s)
assert len(data)==87 and len({d['href'] for d in data})==87
(out/'search.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
# Keep the M87 index and source unchanged; upgrade the generated JS using exact anchor assertions.
p=root/'play87/refine.js';js=p.read_text()
def patch(a,b):
 global js
 assert js.count(a)==1,a;js=js.replace(a,b)
patch("fetch('/play87/search.json'","fetch('/play88/search.json'")
patch('  function show(){', '''  const cardButtons=[];
  const collectionLinks=[...document.querySelectorAll('[data-play88-kind]')];
  for(const a of document.querySelectorAll('article')){
   const href=a.id?'/local-video/catalogo#'+a.id:null;
   const links=[...a.querySelectorAll('a[href]')].map(x=>x.getAttribute('href'));
   const d=rows.find(x=>x.href===href||links.includes(x.href));
   if(!d||!a.closest('#family87,#sport87,#game87,#official86,#official79,#official78,#animation80,#animation81,#animation82,#animation83'))continue;
   const b=make('button');b.type='button';b.className='play88-card-save';
   a.append(b);cardButtons.push([b,d]);
   b.onclick=()=>{toggle(d);show();};
  }
  function syncCards(){const w=t();for(const [b,d] of cardButtons){const yes=saved(d);b.disabled=!allowed();b.textContent=w[yes?18:17];b.setAttribute('aria-label',w[yes?18:17]+' · '+d.title);b.setAttribute('aria-pressed',String(yes));}}
  function show(){
   syncCards();
   for(const a of collectionLinks){if(a.dataset.play88Kind===filter.value)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');}''')
patch("star.onclick=()=>{toggle(d);if(filter.value==='saved')show();else state()};","star.onclick=()=>{toggle(d);if(filter.value==='saved'){show();filter.focus()}else{state();syncCards()}};")
patch("document.querySelector('#play87-fallback').hidden=true;form.hidden=false;show();",'''const start=new URLSearchParams(location.search).get('collection');
  if([...filter.options].some(o=>o.value===start))filter.value=start;
  for(const a of collectionLinks)a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;e.preventDefault();filter.value=a.dataset.play88Kind;q.value='';show();filter.focus();});
  const auth=new MutationObserver(show);auth.observe(document.documentElement,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pagehide',()=>auth.disconnect(),{once:true});
  document.querySelector('#play87-fallback').hidden=true;form.hidden=false;show();''')
p.write_text(js)
for f in ('refine.css','player.js'):shutil.copy2(here/f,out/f)
print('PASS M88: 87 catalogue entries, 26 local videos, 3 new RaiPlay series, 4 official football links, 1 archive gameplay, 2 local clips')
