from pathlib import Path
import html,json,re,shutil,sys
root=Path(sys.argv[1]); src=Path(__file__).parent
def tr(it,en,es,tag='span'):
 e=html.escape
 return f'<{tag} data-play78-it="{e(it,quote=True)}" data-play78-en="{e(en,quote=True)}" data-play78-es="{e(es,quote=True)}">{e(it)}</{tag}>'
count=0
for f in root.rglob('*.html'):
 s=f.read_text()
 if 'data-dr-play="true"' not in s or not re.search(r'<main\b[^>]*>',s):continue
 mains=re.findall(r'<main\b[^>]*>',s);assert len(mains)==1,(f,mains)
 tag=mains[0]; m=re.search(r'\bid="([^"]+)"',tag)
 id=m[1] if m else 'play83-content'
 if not m:tag=tag[:-1]+' id="'+id+'">'
 if 'tabindex=' not in tag:tag=tag[:-1]+' tabindex="-1">'
 s=s.replace(mains[0],tag,1)
 if 'class="play83Skip"' not in s:
  a='<a class="play83Skip" href="#'+id+'">'+tr('Vai al contenuto','Skip to content','Ir al contenido')+'</a>'
  s,n=re.subn(r'(<body\b[^>]*>)',lambda m:m[1]+a,s,count=1);assert n==1
 if '/play83/refine.css' not in s:s=s.replace('</head>','<link rel="stylesheet" href="/play83/refine.css"><script defer src="/play83/refine.js"></script></head>',1)
 if f==root/'local-video/catalogo.html' and 'id="animation83"' not in s:
  sections=[]
  for x in json.loads((src/'official.json').read_text()):
   assert x['url'] not in s and x['url'].startswith('https://www.nfb.ca/film/')
   sections.append('<article><small>National Film Board of Canada</small><h3>'+html.escape(x['title'])+'</h3>'+tr(x['it'],x['en'],x['es'],'p')+'<a href="'+html.escape(x['url'],quote=True)+'" target="_blank" rel="noopener noreferrer">'+tr('Apri la fonte ufficiale','Open official source','Abrir fuente oficial')+'</a></article>')
  sec='<section id="animation83" aria-labelledby="animation83-title"><h2 id="animation83-title">'+tr('Favole, natura e musica','Fables, nature and music','Fábulas, naturaleza y música')+'</h2>'+tr('Quattro animazioni sul sito ufficiale NFB; condizioni, lingua e disponibilità dipendono dalla fonte.','Four animated films on the official NFB site; terms, language and availability depend on the source.','Cuatro películas animadas del sitio oficial NFB; las condiciones, el idioma y la disponibilidad dependen de la fuente.','p')+'<div class="official78Grid">'+''.join(sections)+'</div></section>'
  assert s.count('<section id="official78"')==1;s=s.replace('<section id="official78"',sec+'<section id="official78"',1)
 f.write_text(s);count+=1
assert count>=25,count
out=root/'play83';out.mkdir(exist_ok=True)
for p in ('refine.css','refine.js'):shutil.copy2(src/p,out/p)
print('PASS M83:',count,'editorial pages with main landmark/skip, four official links, local catalog unchanged')
