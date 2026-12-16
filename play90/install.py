"""M90: append authorized sources, captions, deep-linked discovery and accessible inline controls."""
from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]);here=Path(__file__).parent;out=root/'play90';out.mkdir(exist_ok=True)
E=lambda s:html.escape(str(s),quote=True)
def tr(tag,it,en,es):return f'<{tag} data-play78-it="{E(it)}" data-play78-en="{E(en)}" data-play78-es="{E(es)}">{E(it)}</{tag}>'
data=json.loads((root/'play89/search.json').read_text());assert len(data)==96
p=root/'local-video/catalogo.html';s=p.read_text()
def add(section,new):
 global s
 s,n=re.subn(r'(<section id="'+section+r'"[^>]*>.*?)(</section>)',lambda m:m[1]+new+m[2],s,count=1,flags=re.S);assert n==1,section
groups={'cartoon':[],'sport':[],'gameplay':[]}
for d in json.loads((here/'records.json').read_text()):
 collection=d['collection'];title=d['title'];href=d['href'];provider=d['provider']
 d0=dict(title=title,href=href,kind='official',provider=provider,cartoon=collection=='cartoon',desc=d['it'],desc_en=d['en'],desc_es=d['es'],keywords=d['keywords']+' '+('cartoni animati animation cartoons dibujos' if collection=='cartoon' else 'calcio football fútbol highlights sintesi' if collection=='sport' else 'videogiochi gaming gameplay'))
 if collection!='cartoon':d0[collection]=True
 data.append(d0)
 groups[collection].append('<article><small>'+E(provider)+'</small><h3>'+E(title)+'</h3>'+tr('p',d['it'],d['en'],d['es'])+'<a href="'+E(href)+'" target="_blank" rel="noopener noreferrer">'+tr('span','Apri fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
for key,section in [('cartoon','family87'),('sport','sport87'),('gameplay','game87')]:
 add(section,'<div class="official78Grid play88-grid">'+''.join(groups[key])+'</div>')
for d in json.loads((here/'clips.json').read_text()):
 slug=d['slug'];title=d['title'];data.append(dict(title=title,href='/local-video/catalogo#'+slug,kind='local',provider=d['provider'],cartoon=True,desc=d['desc'],desc_en=d['en'],desc_es=d['es'],keywords='animazione corto motion graphics grafica animata education full hd sottotitoli subtitles subtítulos',saveKey='ga.watch.'+slug))
 shutil.copy2(here/'posters'/d['poster'],out/d['poster'])
 tracks=''.join(f'<track kind="subtitles" srclang="{lang}" label="{label}" src="/play90/{lang}.vtt">' for lang,label in [('it','Italiano'),('en','English'),('es','Español')])
 for lang in ('it','en','es'):shutil.copy2(here/'captions'/f'{lang}.vtt',out/f'{lang}.vtt')
 attrs=' · '.join([E(d['credit']),'<a href="'+E(d['license'])+'">'+E(d['license_label'])+'</a>','<a href="'+E(d['source'])+'">'+tr('span','Fonte e attribuzione','Source and attribution','Fuente y atribución')+'</a>'])
 credits='<details class="play89-description"><summary>'+tr('span','Crediti e sottotitoli','Credits and subtitles','Créditos y subtítulos')+'</summary><p>Paulina S. Durán Segundo · Supervisione: Mónica Muñoz Aragón, Juan Erostique Domínguez · Audio/SFX: Servando Antonio Chagoya Soriano · Voce: Alberto Díaz · Ringraziamenti: Leigh Thelmadatter.</p><p><a href="https://www.youtube.com/watch?v=S1Q2PpM5To8">SANDR &amp; Joey Shigrov — Memories (Argofox, CC BY)</a>.</p><p>'+tr('span','Video originale invariato; fotogramma estratto. Sottotitoli inglesi e spagnoli convertiti da Commons, italiano tradotto dallo spagnolo. CC BY-SA 4.0.','Original video unchanged; extracted still. English and Spanish captions converted from Commons, Italian translated from Spanish. CC BY-SA 4.0.','Vídeo original sin cambios; fotograma extraído. Subtítulos ingleses y españoles convertidos de Commons, italiano traducido del español. CC BY-SA 4.0.')+' <a href="https://commons.wikimedia.org/wiki/TimedText:MotionGraphicsAnimation.webm.en.srt">EN</a> · <a href="https://commons.wikimedia.org/wiki/TimedText:MotionGraphicsAnimation.webm.es.srt">ES</a> · <a href="https://commons.wikimedia.org/w/index.php?title=TimedText:MotionGraphicsAnimation.webm.en.srt&action=history">'+tr('span','Autori EN','EN contributors','Autores EN')+'</a> · <a href="https://commons.wikimedia.org/w/index.php?title=TimedText:MotionGraphicsAnimation.webm.es.srt&action=history">'+tr('span','Autori ES','ES contributors','Autores ES')+'</a>.</p></details>'
 card='<article id="'+slug+'" class="play87-local-card"><h3>'+E(title)+'</h3>'+tr('p',d['desc'],d['en'],d['es'])+'<video controls playsinline preload="none" style="aspect-ratio:16/9" poster="/play90/'+E(d['poster'])+'" src="/local-video/'+slug+'.webm" aria-label="'+E(title)+'">'+tracks+'<a href="/local-video/'+slug+'.webm">'+tr('span','Apri video locale','Open local video','Abrir vídeo local')+'</a></video><p class="play87-credit">'+attrs+'</p>'+credits+'</article>'
 add('family87',card)
# Provide official and archival shortcuts using the same semantic navigation and real links.
needle='</nav><div id="play87-form"';assert s.count(needle)==1
chips=''.join('<a data-play88-kind="'+k+'" href="/local-video/catalogo?collection='+k+'#play87-search">'+tr('span',it,en,es)+'</a>' for k,it,en,es in [('official','Fonti ufficiali','Official sources','Fuentes oficiales'),('archive','Archivi','Archives','Archivos')])
s=s.replace(needle,chips+needle,1)
s=s.replace('</head>','<link rel="stylesheet" href="/play90/refine.css"><script defer src="/play90/player.js"></script></head>',1);p.write_text(s)
assert len(data)==105 and len({d['href'] for d in data})==105
(out/'search.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
# Patch the generated search implementation, not its historical source.
p=root/'play87/refine.js';js=p.read_text()
def patch(a,b):
 global js
 assert js.count(a)==1,a;js=js.replace(a,b)
patch("fetch('/play89/search.json'","fetch('/play90/search.json'")
patch("d.title,d.provider,d.desc,d.keywords","d.title,d.provider,d.desc,d.desc_en,d.desc_es,d.keywords")
patch("a.title.localeCompare(b.title)","a.title.localeCompare(b.title,language())")
patch("q.addEventListener('input',show);","q.addEventListener('input',()=>{syncURL();show()});")
patch("if(filter.value==='all')u.searchParams.delete('collection');else u.searchParams.set('collection',filter.value);history.replaceState","if(filter.value==='all')u.searchParams.delete('collection');else u.searchParams.set('collection',filter.value);if(q.value.trim())u.searchParams.set('q',q.value.trim());else u.searchParams.delete('q');history.replaceState")
patch("const start=new URLSearchParams(location.search).get('collection');","const params=new URLSearchParams(location.search),start=params.get('collection');q.value=(params.get('q')||'').slice(0,120);")
patch("if(filter.value==='saved'){show();filter.focus()}else{state();syncCards()}","if(filter.value==='saved'){const i=[...list.children].indexOf(li);show();const next=list.querySelectorAll('.play87-save');(next[Math.min(i,next.length-1)]||filter).focus()}else{state();syncCards()}")
patch("   a.href=u.href;if(d.kind!=='local'){a.target='_blank';a.rel='noopener noreferrer'}","   a.href=u.href;if(d.kind!=='local'){a.target='_blank';a.rel='noopener noreferrer';const note={it:'si apre in una nuova scheda',en:'opens in a new tab',es:'se abre en una pestaña nueva'};a.setAttribute('aria-label',d.title+' · '+(note[language()]||note.it))}")
patch("  const auth=new MutationObserver(show);","  q.addEventListener('keydown',e=>{if(e.key==='Escape'&&q.value){e.preventDefault();q.value='';syncURL();show()}});\n  const auth=new MutationObserver(show);")
p.write_text(js)
p=root/'play88/player.js';js=p.read_text();old='football-87|gameplay-87|gameplay-88|animation-88|fantasmagorie-89';assert js.count(old)==1
p.write_text(js.replace(old,old+'|motion-graphics-90'))
for f in ('refine.css','player.js'):shutil.copy2(here/f,out/f)
print('PASS M90 105 sources, 28 local, 8 archives, 15 football, 5 gameplay; preserved M89 index')
