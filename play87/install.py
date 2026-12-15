"""Navigation, legal video discovery and light player polish; preserve existing media and user data."""
from pathlib import Path
import html,json,re,shutil,sys
from urllib.parse import urlsplit
root=Path(sys.argv[1]); src=Path(__file__).parent
local=root/'local-video'; out=root/'play87'; out.mkdir(exist_ok=True)
E=lambda s:html.escape(str(s),quote=True)
def plain(s):return html.unescape(re.sub(r'<[^>]+>','',s)).strip()
def tr(tag,it,en,es):return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
def row(title,href,kind,provider,cartoon,desc='',kw=''):
 return dict(title=title,href=href,kind=kind,provider=provider,cartoon=cartoon,desc=desc,keywords=kw)
data=[]
for d in json.loads((local/'manifest.json').read_text()):
 slug=d['slug']; data.append(row(d['title'],'/local-video/' if slug=='morevna-3' else '/local-video/'+slug,'local','Play',d.get('kind')!='vfx',d.get('story') or d['info'],d.get('keywords','')))
assert len(data)==22
p=local/'catalogo.html';s=p.read_text()
for group in ('animation80','animation81','animation82','animation83','official78','official79','official86'):
 section=re.search(r'<section[^>]*id="'+group+r'"[^>]*>.*?</section>',s,re.S)[0]
 for card in re.findall(r'<article>.*?</article>',section,re.S):
  title=plain(re.search(r'<h3>(.*?)</h3>',card,re.S)[1]); provider=plain(re.search(r'<small>(.*?)</small>',card,re.S)[1])
  action=re.search(r'<a class="play86OfficialAction" href="([^"]+)"',card) or re.search(r'<a[^>]*href="(https://[^"]+)"',card)
  url=html.unescape(action[1]); desc=plain(re.search(r'<p[^>]*>(.*?)</p>',card,re.S)[1])
  archive=group=='official86' and title.startswith(('Elephants Dream','Le Voyage'))
  animation=group.startswith('animation') or title.startswith(('Morevna','Pepper','The Present','The OceanMaker','The Sweater','Sonic','Pokémon','POKÉTOON','Shaun','Elephants Dream'))
  data.append(row(title,url,'archive' if archive else 'official',provider,animation,desc))
jp=re.search(r'<section class="jp21">.*?</section>',s,re.S)[0]
for href,label in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>',jp,re.S):
 data.append(row(plain(label).replace('↗','').strip(),href,'archive','National Film Archive of Japan',True))
data.append(row('Agent 327: Operation Barbershop','https://studio.blender.org/projects/agent-327/','official','Blender Studio',True))
family=[
 ('Bluey','bluey','Bluey cartoon cartoni animati','Disponibilità degli episodi sul servizio ufficiale, alcuni contenuti in scadenza.','Episode availability on the official service; some content is expiring.','Disponibilidad en el servicio oficial; algunos contenidos caducan.'),
 ('Peppa Pig','peppapig','cartoni animati peppa','Le avventure quotidiane di Peppa e della sua famiglia.','Peppa and her family’s everyday adventures.','Las aventuras cotidianas de Peppa y su familia.'),
 ('Masha e Orso','mashaeorso','Masha and the Bear Masha y el Oso','Le avventure di Masha e del suo amico Orso.','The adventures of Masha and her friend Bear.','Las aventuras de Masha y su amigo Oso.'),
 ('Pocoyo','pocoyo','cartoni animati pocoyó','Piccole scoperte con Pocoyo e i suoi amici.','Little discoveries with Pocoyo and his friends.','Pequeños descubrimientos con Pocoyó y sus amigos.')]
cards=[]
for title,slug,kw,it,en,es in family:
 href='https://www.raiplay.it/programmi/'+slug
 data.append(row(title,href,'official','RaiPlay',True,it,kw))
 cards.append('<article><small>RaiPlay</small><h3>'+E(title)+'</h3>'+tr('p',it,en,es)+'<a href="'+href+'" target="_blank" rel="noopener noreferrer">'+tr('span','Apri su RaiPlay','Open RaiPlay','Abrir RaiPlay')+'</a></article>')
block='<section id="family87" aria-labelledby="family87-title"><h2 id="family87-title">'+tr('span','Cartoni animati da conoscere','Animated favourites','Dibujos animados populares')+'</h2>'+tr('p','Serie sul servizio ufficiale RaiPlay. Disponibilità, territorio, lingua ed eventuale accesso dipendono da RaiPlay. Play non ospita né scarica questi episodi.','Series on the official RaiPlay service. Availability, region, language and access depend on RaiPlay. Play does not host or download these episodes.','Series en RaiPlay. Disponibilidad, región, idioma y acceso dependen de RaiPlay. Play no aloja ni descarga estos episodios.')+'<div class="official78Grid">'+''.join(cards)+'</div></section>'
sports=[
 ('Inter TV · Highlights','https://www.inter.it/it/inter-tv/categoria/highlights','Inter TV','Sintesi delle partite sul canale ufficiale.','Match highlights on the official channel.','Resúmenes en el canal oficial.',''),
 ('Inter TV · Partite integrali','https://www.inter.it/it/inter-tv/category/partite-integrali','Inter TV','Replay ufficiali; alcuni richiedono Inter Plus.','Official replays; some require Inter Plus.','Repeticiones oficiales; algunas requieren Inter Plus.',''),
 ('Inter TV · Partite storiche','https://www.inter.it/it/inter-tv/category/partite-storiche?channel=prima-squadra','Inter TV','Archivio storico sul sito della società.','Historical archive on the club website.','Archivo histórico del club.',''),
 ('Inter 24/7','https://www.inter.it/it/inter-24-7','Inter TV','Canale ufficiale gratuito con storiche partite, sintesi e format.','Free official channel with historic matches, highlights and programmes.','Canal oficial gratuito con partidos históricos, resúmenes y programas.',''),
 ('Inter–Torino · Highlights','https://www.legaseriea.it/videos/serie-a-enilive-2026-2027-inter-torino','Lega Serie A','Sintesi ufficiale del campionato.','Official league highlights.','Resumen oficial de la liga.',''),
 ('Inter–Como · Highlights','https://www.youtube.com/watch?v=k6NFICckV3g','Lega Serie A','Sintesi ufficiale, video sul canale verificato.','Official highlights on the verified channel.','Resumen oficial en el canal verificado.','k6NFICckV3g'),
 ('Roma–Inter · Extended highlights','https://www.youtube.com/watch?v=8UThxV3IHh4','Lega Serie A','Sintesi estesa sul canale verificato.','Extended highlights on the verified channel.','Resumen ampliado en el canal verificado.','8UThxV3IHh4')]
sportcards=[]
for title,href,provider,it,en,es,embed in sports:
 d=row(title,href,'official',provider,False,it,'calcio football fútbol Inter Serie A highlights sintesi');d['sport']=True;data.append(d)
 extra=('<button type="button" class="play87-embed" data-video-id="'+embed+'">'+tr('span','Carica player YouTube','Load YouTube player','Cargar reproductor YouTube')+'</button><div class="play87-embed-slot"></div>') if embed else ''
 sportcards.append('<article><small>'+E(provider)+'</small><h3>'+E(title)+'</h3>'+tr('p',it,en,es)+extra+'<a href="'+E(href)+'" target="_blank" rel="noopener noreferrer">'+tr('span','Apri fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
sportblock='<section id="sport87" aria-labelledby="sport87-title"><h2 id="sport87-title">'+tr('span','Calcio · Inter','Football · Inter','Fútbol · Inter')+'</h2>'+tr('p','Video delle fonti ufficiali: nessun file calcistico è ospitato da Play. Caricando il player YouTube si attiva un servizio esterno; disponibilità e condizioni dipendono dal titolare.','Official sources: no football files are hosted by Play. Loading YouTube activates an external service; availability and terms depend on the provider.','Fuentes oficiales: Play no aloja archivos de fútbol. Cargar YouTube activa un servicio externo; disponibilidad y condiciones dependen del proveedor.')+'<div class="official78Grid">'+''.join(sportcards)+'</div></section>'
clips=json.loads((src/'clips.json').read_text())
clipcards=[]
for d in clips:
 slug=d['slug'];title=d['title'];href='/local-video/catalogo#'+slug
 item=row(title,href,'local',d['provider'],False,d['desc'],'full hd '+('calcio football fútbol gol' if d['section']=='sport' else 'gameplay videogiochi gaming strategy 0 AD'));item[d['section']]=True;item['saveKey']='ga.watch.'+slug;data.append(item)
 shutil.copy2(src/'posters'/d['poster'],out/d['poster'])
 clipcards.append('<article id="'+slug+'" class="play87-local-card"><h3>'+E(title)+'</h3>'+tr('p',d['desc'],d['en'],d['es'])+'<video controls playsinline preload="none" poster="/play87/'+E(d['poster'])+'" src="/local-video/'+slug+'.webm" aria-label="'+E(title)+'"><a href="/local-video/'+slug+'.webm">'+tr('span','Apri video locale','Open local video','Abrir vídeo local')+'</a></video><p class="play87-credit">'+E(d['credit'])+' · <a href="'+E(d['license'])+'">'+E(d['license_label'])+'</a> · '+tr('span','Conversione originale Wikimedia a 1080p; fotogramma tratto dal video.','Wikimedia 1080p transcode; still from the video.','Transcodificación Wikimedia 1080p; fotograma del vídeo.')+' <a href="'+E(d['source'])+'">'+tr('span','Fonte e attribuzione','Source and attribution','Fuente y atribución')+'</a></p></article>')
sportblock=sportblock.replace('<div class="official78Grid">','<div class="official78Grid">'+clipcards[0],1)
gameblock='<section id="game87" aria-labelledby="game87-title"><h2 id="game87-title">'+tr('span','Gameplay con licenza aperta','Open-licensed gameplay','Gameplay con licencia abierta')+'</h2>'+clipcards[1]+'</section>'
assert s.count('<section id="official86"')==1
s=s.replace('<section id="official86"',block+sportblock+gameblock+'<section id="official86"',1)
search='<section id="play87-search" aria-labelledby="play87-title"><h2 id="play87-title">'+tr('span','Trova film, serie e cartoni','Find films, series and cartoons','Busca películas, series y dibujos')+'</h2><div id="play87-form" hidden><div class="play87-fields"><label>'+tr('span','Titolo o parola chiave','Title or keyword','Título o palabra clave')+'<input id="play87-q" type="search" maxlength="120" enterkeyhint="search" aria-controls="play87-results"></label><label>'+tr('span','Raccolta','Collection','Colección')+'<select id="play87-kind"><option value="all">Tutti</option><option value="cartoon">Cartoni animati</option><option value="local">Video locali</option><option value="official">Fonti ufficiali</option><option value="archive">Archivi</option><option value="sport">Calcio</option><option value="gameplay">Gameplay</option><option value="saved">Preferiti</option></select></label><button id="play87-clear" type="button">'+tr('span','Cancella','Clear','Borrar')+'</button></div><p id="play87-status" role="status" aria-live="polite"></p><ul id="play87-results"></ul></div><p id="play87-fallback">'+tr('span','Esplora per categoria qui sotto.','Explore by category below.','Explora las categorías a continuación.')+'</p></section>'
# Place after main's opening, before existing catalogue sections, no changes to existing search.
s,n=re.subn(r'(<main\b[^>]*>)',lambda m:m[1]+search,s,count=1);assert n==1;p.write_text(s)
assert len({d['href'] for d in data})==len(data)
for d in data:
 u=urlsplit(d['href']);assert d['href'].startswith('/local-video/') if d['kind']=='local' else u.scheme=='https' and u.netloc
(out/'search.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
nav='<a class="play87-discover" href="/local-video/catalogo#play87-search">'+tr('span','Cerca video','Find videos','Buscar vídeos')+'</a>'
css='<link rel="stylesheet" href="/play87/refine.css">'
js='<script defer src="/play87/refine.js"></script>'
count=0
for p in root.rglob('*.html'):
 s=p.read_text()
 if 'data-dr-play="true"' not in s or '<main' not in s:continue
 if 'play87-discover' in s:continue
 # Attach to the primary navigation if available; otherwise preserve the page's
 # existing header and place a compact real link immediately inside main.
 s,n=re.subn(r'(<header\b[^>]*>\s*<nav\b[^>]*>.*?</(?:a|button)>)',lambda m:m[1]+nav,s,count=1,flags=re.S)
 if not n:
  s,n=re.subn(r'(<main\b[^>]*>)',lambda m:m[1]+'<nav class="play87-extra-nav" aria-label="Video">'+nav+'</nav>',s,count=1)
 assert n==1,p
 s=s.replace('</head>',css+js+'</head>',1);p.write_text(s);count+=1
# RC24 replaces the original brand with a classed anchor containing an image.
# Recognize the actual server template, not one exact legacy wordmark.
p=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'anime-pages.mjs'
s=p.read_text()
s,n=re.subn(r'(<header\b[^>]*>\s*<nav\b[^>]*>)<a\b(?=[^>]*\bhref="/")[^>]*>.*?</a>',lambda m:m[1]+'<a href="/" class="brand24">Play</a>'+nav,s,count=1,flags=re.S)
assert n==1,'generated primary header missing'
assert s.count('</head>')==1
s=s.replace('</head>',css+js+'</head>',1)
p.write_text(s)
for file in ('refine.css','refine.js'):shutil.copy2(src/file,out/file)
assert count>=26, count
print(f'PASS M87 {count} static pages + generated anime routes; {len(data)} legal catalogue entries; 4 RaiPlay series, 7 official football sources, 2 local clips')
