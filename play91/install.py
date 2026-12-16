"""M91: restrained editorial navigation and catalog hierarchy; preserve local playback."""
from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]);here=Path(__file__).parent;out=root/'play91';out.mkdir(exist_ok=True)
E=lambda s:html.escape(str(s),quote=True)
def tr(tag,it,en,es):
 return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
rows=json.loads((root/'play90/search.json').read_text())
assert len(rows)==105
cards=[]
for r in json.loads((here/'records.json').read_text()):
 rows.append(dict(title=r['title'],href=r['href'],kind='official',provider=r['provider'],cartoon=True,desc=r['it'],desc_en=r['en'],desc_es=r['es'],keywords=r['keywords']+' cartoni animati animation cartoons dibujos'))
 cards.append('<article><small>RaiPlay</small><h3>'+E(r['title'])+'</h3>'+tr('p',r['it'],r['en'],r['es'])+'<a href="'+E(r['href'])+'" target="_blank" rel="noopener noreferrer">'+tr('span','Apri su RaiPlay','Open RaiPlay','Abrir RaiPlay')+'</a></article>')
p=root/'local-video/catalogo.html';s=p.read_text()
s,n=re.subn(r'(<section id="family87"[^>]*>.*?)(</section>)',lambda m:m[1]+'<div class="official78Grid play88-grid">'+''.join(cards)+'</div>'+m[2],s,count=1,flags=re.S);assert n==1
# One page-level heading, search takes priority. Retain the local shelf and its filters.
old='<h2 id="play87-title"><span data-play78-it="Trova qualcosa da guardare" data-play78-en="Find something to watch" data-play78-es="Encuentra algo para ver">Trova qualcosa da guardare</span></h2>'
new='<h1 id="play87-title">'+tr('span','Catalogo video','Video catalogue','Catálogo de vídeos')+'</h1>'
assert s.count(old)==1;s=s.replace(old,new)
old='<div class="ga17"><div class="line"><h1>Video locali</h1></div>'
new='<div class="ga17" id="play91-local"><div class="line"><h2>'+tr('span','Video locali','Local videos','Vídeos locales')+'</h2></div>'
assert s.count(old)==1;s=s.replace(old,new)
s=s.replace('<body class="local18">','<body class="local18 play91-catalog">',1)
s=s.replace('<title>Film e cortometraggi | Play</title>','<title>Catalogo video | Play</title>',1)
# Real anchors are useful even when script or index is unavailable.
links=[('play91-local','Video locali','Local videos','Vídeos locales'),('family87','Cartoni animati','Cartoons','Dibujos animados'),('sport87','Calcio','Football','Fútbol'),('game87','Gameplay','Gameplay','Gameplay'),('official86','Fonti ufficiali','Official sources','Fuentes oficiales')]
nav='<details class="play91-browse"><summary>'+tr('span','Vai alle raccolte','Browse collections','Ir a las colecciones')+'</summary><nav class="play91-sections" aria-label="Sezioni catalogo">'+''.join('<a href="#'+i+'">'+tr('span',it,en,es)+'</a>' for i,it,en,es in links)+'</nav></details>'
# Use exact search section boundary
start=s.index('<section id="play87-search"');end=s.index('</section>',start)+len('</section>')
s=s[:end]+nav+s[end:]
# Catalog heading is an accessible, localized name for search. Keep filter labels and selectors.
p.write_text(s)
assert len(rows)==len({r['href'] for r in rows})==109
(out/'search.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
p=root/'play87/refine.js';s=p.read_text()
assert s.count("fetch('/play90/search.json'")==1
s=s.replace("fetch('/play90/search.json'","fetch('/play91/search.json'")
old="if(shortcut){if(filter.value==='saved')shortcut.setAttribute('aria-current','true');else shortcut.removeAttribute('aria-current');}"
new="for(const [el,active] of [[document.querySelector('header nav .play87-discover'),filter.value!=='saved'],[shortcut,filter.value==='saved']])if(el){el.toggleAttribute('data-play91-current',active);if(active)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current')}"
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
# Same stylesheet and script on every existing Play view with the shared discovery navigation.
inject='<link rel="stylesheet" href="/play91/refine.css"><script defer src="/play91/nav.js"></script>'
count=0
for p in root.rglob('*.html'):
 s=p.read_text()
 if 'class="play87-discover"' not in s:continue
 assert s.count('</head>')==1,p
 p.write_text(s.replace('</head>',inject+'</head>',1));count+=1
p=root.parent/'anime-pages.mjs';s=p.read_text();needle='<link rel="stylesheet" href="/play89/refine.css">'
assert s.count(needle)==1;p.write_text(s.replace(needle,needle+inject,1))
for f in ('refine.css','nav.js'):shutil.copy2(here/f,out/f)
print(f'PASS M91 109 legal records; {count} static views and generated anime pages; earlier indices untouched')
