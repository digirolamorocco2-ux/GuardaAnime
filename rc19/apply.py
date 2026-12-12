import hashlib,html,json,re,shutil,sys
from pathlib import Path
src=Path(__file__).parent
root=Path(sys.argv[1])
folder=root/'local-video'
library=json.loads((src/'manifest.json').read_text())
extra=src.parent/'rc21'
new=json.loads((extra/'additions.json').read_text())
library=[new[0],library[0],new[1],library[1],new[2],*library[2:5],new[3],*library[5:9],new[4],*library[9:],new[5],new[6]]
assert len(set(d['slug'] for d in library))==20
for file in [*src.glob('*.css'),*src.glob('*.js'),src/'manifest.json',*src.glob('posters/*'),*extra.glob('posters/*'),*extra.glob('tracks/*')]:
 shutil.copy(file,folder)
(folder/'manifest.json').write_text(json.dumps(library,ensure_ascii=False,indent=2))
esc=html.escape
template=(folder/'caminandes-2.html').read_text()
for d in library:
 slug=d['slug']
 if 'sha256' not in d:continue
 movie=b''.join(p.read_bytes() for p in sorted(((extra if d in new else src)/'media').glob(slug+'.part*')))
 assert hashlib.sha256(movie).hexdigest()==d['sha256'] and len(movie)<25000000
 (folder/(slug+'.webm')).write_bytes(movie)
 s=template.replace('caminandes-2.jpg',slug+'.webp').replace('caminandes-2',slug).replace('Caminandes · Gran Dillama',esc(d['title'])).replace('Animazione 3D · 2:26',d['info'])
 if slug=='fuel':
  s=s[:s.index('<section>')]+'<section><h2>FUEL · Episodio 1</h2><p>Opera di Digirolamo Rocco. Montaggio per GuardaAnime con mix stereo e sottotitoli selezionabili. Tutti i diritti riservati.</p>'+s[s.index('</section>'):]
  (folder/'fuel.html').write_text(s)
  continue
 s=s[:s.index('<section>')]+f"""<section><h2>Crediti e licenza</h2><p>{esc(d['credit'])}</p>
 <p>Film completo ricodificato in WebM, con audio Opus. Anteprima ricavata da un fotogramma ridimensionato. Film e anteprima sono distribuiti con licenza <a href="https://creativecommons.org/licenses/by/{d['license']}/">CC BY {d['license']}</a>.</p>
 <p><a href="{d['source']}">Originale, attribuzione e licenza su Wikimedia Commons ↗</a></p>"""+s[s.index('</section>'):]
 if d['license'].startswith('sa-'):s=s.replace('by/sa-','by-sa/').replace('CC BY sa-','CC BY-SA ')
 (folder/(slug+'.html')).write_text(s)
def page(d):
 return ('index' if d['slug']=='morevna-3' else d['slug'])+'.html'
def card(d,prefix):
 return f"""<section class="film17" data-search20="{esc(' '.join(str(d.get(k,'')) for k in ['title','keywords','credit','info']))}" data-kind="{d['kind']}"  data-slug="{d['slug']}"><a href="{prefix}{page(d)}"><img loading="lazy" src="{prefix}{d['poster']}" alt=""><progress hidden max="1"></progress><h3>{esc(d['title'])}</h3><small>{esc(d['info'])}</small><b>Guarda ora</b></a></section>"""
def player(d):
 f=folder/page(d);s=f.read_text()
 s=re.sub('<a class="action" href="./caminandes-.*?</a>','',s)
 s=s.replace('</nav>','<a href="./episodi.html">Episodi</a></nav>')
 group=[x for x in library if x['slug'].startswith('caminandes-')] if d['slug'].startswith('caminandes-') else library
 if len(group)==3:group=sorted(group,key=lambda x:x['slug'])
 index=group.index(d)
 title='Caminandes · 3 episodi' if len(group)==3 else 'Altri corti da scoprire'
 def link(i,text):
  return f'<a href="./{page(group[i])}">{text}</a>' if 0<=i<len(group) else ''
 rail='<div class="pager19">'+link(index-1,'‹ Precedente')+'<a href="./catalogo.html">Tutti i video</a>'+link(index+1,'Successivo ›')+'</div>'
 rail+=f'<h2>{title}</h2><div class="rail19">'
 for x in group:
  mark=' aria-current="page"' if x==d else ''
  rail+=f'<a href="./{page(x)}"{mark}><img loading="lazy" src="./{x["poster"]}" alt=""><span>{esc(x["title"])}</span></a>'
 rail+='</div>'
 s=s.replace('<section>',rail+'<section>',1).replace('</head>','<link rel="stylesheet" href="./style19.css"></head>')
 s=s.replace('</body>','<script src="./player19.js"></script></body>')
 f.write_text(s)
for d in library:player(d)
catalog=folder/'catalogo.html'
series=[]
home=(root/'index.html').read_text()
for aid,label in re.findall(r'<option value="(\d+)">([^<>]+)</option>',home.split('aria-label="Serie con elenco episodi">')[1].split('</select>')[0]):
 rows=json.loads((root/'episode-catalog'/(aid+'.json')).read_text())['episodes']
 name={'2224':'La leggenda di Hikari','52991':'Frieren · Oltre la fine del viaggio','30':'Neon Genesis Evangelion','38000':'Demon Slayer','16498':'Attack on Titan'}.get(aid,html.unescape(label).rsplit(' · ',1)[0])
 series.append(dict(id=int(aid),name=name,n=len(rows),links=sum(bool(r.get('url')) for r in rows)))
series.sort(key=lambda i:(-i['links'],i['name'].lower()))
assert len(series)==30 and sum(i['links'] for i in series)==23
header=catalog.read_text().split('<main>')[0].replace('Guarda qui · GuardaAnime','Episodi · GuardaAnime').replace('</nav>','<a href="./catalogo.html">Video locali</a></nav>').replace('</head>','<link rel="stylesheet" href="./style19.css"></head>')
guide=header+(src/'guide.html').read_text().replace('SERIES_JSON',json.dumps(series,ensure_ascii=False).replace('<','\\u003c'))
(folder/'episodi.html').write_text(guide)
for f in [root/'index.html',*root.glob('*/index.html'),catalog]:
 s=f.read_text()
 local=f==catalog
 if not local and 'id="ga17home"' not in s:continue
 prefix='./' if local else '/local-video/'
 s=s.replace('GuardaAnime 3.0 RC18','GuardaAnime 3.0 RC19')
 s=s.replace('</head>',f'<link rel="stylesheet" href="{prefix}style19.css"></head>')
 s=s.replace('</body>',f'<script src="{prefix}discover.js"></script></body>')
 s=s.replace('<option value="3d">','<option value="short">Corti animati</option><option value="3d">')
 start=s.index('<div class="films">')+len('<div class="films">')
 end=s.index('</div></div><script>',start)
 s=s[:start]+''.join(card(d,prefix) for d in library)+s[end:]
 s=s.replace('<div class="ga17">',(src/'discover.html').read_text().replace('FILMS_JSON',json.dumps(library,ensure_ascii=False).replace('<','\\u003c'))+'<div class="ga17">',1)
 if local:
  s=s.replace('</nav>','<a href="./episodi.html">Episodi</a></nav>').replace('<h1>Guarda qui</h1>','<h1>Video locali</h1>')
 else:
  s=s.replace('<button data-view="now">','<a href="/local-video/catalogo.html">Video</a><a href="/local-video/episodi.html">Episodi</a><button data-view="now">').replace('<a href="/local-video/catalogo.html">Guarda qui</a>','')
  s=s.replace("const rows=data.episodes.filter", """const guide=add(panel,'a','Guida interattiva · Cerca e segna come visto →');guide.className='open19';guide.href='/local-video/episodi.html?serie='+id;
  const rows=data.episodes.filter""")
  s=s.replace('<div class="extra18">','<div class="extra18"><a href="/local-video/episodi.html?tipo=link">Tutti i link ufficiali ↗</a>')
 f.write_text(s)
module=root.parent/'anime-pages.mjs'
s=module.read_text().replace('<a href="/anime/21">One Piece</a>','<a href="/local-video/catalogo.html">Video locali</a><a href="/local-video/episodi.html">Episodi</a>')
s=s.replace("    (alternativeTitles.length?", "    ("+str([str(x['id']) for x in series])+".includes(key)?'<a class=\"action\" href=\"/local-video/episodi.html?serie='+key+'\">Sfoglia episodi</a>':'')+\n    (alternativeTitles.length?")
module.write_text(s)
