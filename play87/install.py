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
assert s.count('<section id="official86"')==1
s=s.replace('<section id="official86"',block+'<section id="official86"',1)
search='<section id="play87-search" aria-labelledby="play87-title"><h2 id="play87-title">'+tr('span','Trova film, serie e cartoni','Find films, series and cartoons','Busca películas, series y dibujos')+'</h2><div id="play87-form" hidden><div class="play87-fields"><label>'+tr('span','Titolo o parola chiave','Title or keyword','Título o palabra clave')+'<input id="play87-q" type="search" maxlength="120" enterkeyhint="search" aria-controls="play87-results"></label><label>'+tr('span','Raccolta','Collection','Colección')+'<select id="play87-kind"><option value="all">Tutti</option><option value="cartoon">Cartoni animati</option><option value="local">Video locali</option><option value="official">Fonti ufficiali</option><option value="archive">Archivi</option></select></label><button id="play87-clear" type="button">'+tr('span','Cancella','Clear','Borrar')+'</button></div><p id="play87-status" role="status" aria-live="polite"></p><ul id="play87-results"></ul></div><p id="play87-fallback">'+tr('span','Esplora per categoria qui sotto.','Explore by category below.','Explora las categorías a continuación.')+'</p></section>'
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
 if 'data-dr-play="true"' not in s or '<nav' not in s:continue
 if 'play87-discover' in s:continue
 # Only primary nav, after the logo; player controls and content links are untouched.
 s,n=re.subn(r'(<header\b[^>]*>\s*<nav\b[^>]*>.*?</(?:a|button)>)',lambda m:m[1]+nav,s,count=1,flags=re.S)
 if not n:continue
 s=s.replace('</head>',css+js+'</head>',1);p.write_text(s);count+=1
# Server-generated anime detail pages: reliable static navigation and label.
p=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'anime-pages.mjs'
s=p.read_text();old='<a href="/">GuardaAnime</a>';assert s.count(old)==1
# Dynamic string is quoted with apostrophes, keep additions free of single quotes.
s=s.replace(old,'<a href="/" class="brand18">Play</a>'+nav,1)
s=s.replace('<link rel="stylesheet" href="/anime-page.css">','<link rel="stylesheet" href="/anime-page.css">'+css+js,1)
p.write_text(s)
for file in ('refine.css','refine.js'):shutil.copy2(src/file,out/file)
assert count>=26, count
print(f'PASS M87 {count} static pages + generated anime routes; {len(data)} legal catalogue entries; 4 RaiPlay series')
