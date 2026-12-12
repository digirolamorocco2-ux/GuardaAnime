from pathlib import Path
import json,gzip,sys,shutil,re,html
src=Path(__file__).resolve().parent
root=Path(sys.argv[1])
media=root/'local-video'
shutil.copytree(src/'assets',media,dirs_exist_ok=True)
import hashlib
video=b"".join((src/("cam2-"+part)).read_bytes() for part in ("aa","ab","ac"))
assert hashlib.sha256(video).hexdigest()=="ce39397b16b255e37b60bad9604218290f91316a98f9abc4cbce1a21d6fa434f"
(media/"caminandes-2.webm").write_bytes(video)
films=[
 ('morevna-3','Morevna · Episodio 3','Anime indipendente · EN · 10:18','anime'),
 ('pepper-carrot-6','Pepper & Carrot · La gara di pozioni','Motion comic · Sub ITA · 7:35','anime'),
 ('caminandes-1','Caminandes · Llama Drama','Animazione 3D · 1:30','3d'),
 ('caminandes-2','Caminandes · Gran Dillama','Animazione 3D · 2:26','3d'),
 ('namakura-gatana','Namakura Gatana (1917)','Classico giapponese · Muto · 4:19','classic'),
 ('kobutori-jiisan','Kobu-tori Jiisan (1929)','Classico giapponese · Muto · 10:25','classic')]
template=(media/'namakura-gatana.html').read_text()
cards=''
for slug,title,info,kind in films:
 page='index' if slug=='morevna-3' else slug
 file=media/(page+'.html')
 if kind=='3d':
  first=slug.endswith('1')
  lic,code,url=('BY','by','Caminandes-_Llama_Drama_-_Short_Movie.ogv') if first else ('BY-SA','by-sa','Caminandes_-_Gran_Dillama_-_Blender_Foundation%27s_new_Open_Movie.webm')
  s=template.replace('Namakura Gatana (1917)',title).replace('namakura-gatana.webm',slug+'.webm')
  s=s[:s.index('<p>')]+f'<p>{info}</p>'+s[s.index('<video'):]
  s=s[:s.index('<section>')]+f"""<section><h2>Crediti</h2><p>(CC) caminandes.com · Pablo Vazquez, Beorn Leonard e Francesco Siddi. Musica e suono di Jan Morgenstern.</p>
  <p>Film ricodificato in WebM a 540p e anteprima estratta dal film. Entrambi distribuiti con licenza <a href="https://creativecommons.org/licenses/{code}/3.0/">CC {lic} 3.0</a>. <a href="https://commons.wikimedia.org/wiki/File:{url}">Fonte e attribuzione</a></p>
  <a class="action" href="./caminandes-{2 if first else 1}.html">{'Episodio successivo' if first else 'Episodio precedente'}</a>"""+s[s.index('</section>'):]
 else:
  s=file.read_text().replace('</section>','<p>Anteprima tratta dal video con la stessa licenza indicata nei crediti.</p></section>')
 assert 1000000<(media/(slug+'.webm')).stat().st_size<25000000
 file.write_text(s.replace('<video ',f'<video data-slug="{slug}" poster="./{slug}.jpg" ').replace('</body>','<script>'+(src/'player.js').read_text()+'</script></body>'))
 cards+=f'<section class="film17" data-kind="{kind}" data-slug="{slug}"><a href="./{page}.html"><img src="./{slug}.jpg" alt=""><progress hidden max="1"></progress><h3>{html.escape(title)}</h3><small>{info}</small><b>Guarda ora</b></a></section>'
css='<style>'+(src/'style.css').read_text()+'</style>'
shelf="""<div class="ga17"><div class="line"><h2>Guarda qui</h2><a href="./catalogo.html">Tutti i video →</a></div>
<div class="tools"><input type="search" aria-label="Cerca nei video locali" placeholder="Cerca nei video locali"><select aria-label="Filtra video locali"><option value="">Tutti i video</option><option value="resume">Continua a guardare</option><option value="anime">Anime e fumetti</option><option value="classic">Classici giapponesi</option><option value="3d">Animazione 3D</option></select><output></output></div><div class="films">"""+cards+'</div></div><script>'+(src/'shelf.js').read_text()+'</script>'
cat=media/'catalogo.html'
cat.write_text(cat.read_text().split('<main>')[0].replace('</head>',css+'</head>').replace('../?catalogo=1','../anime')+'<main>'+shelf.replace('<h2>Guarda qui</h2><a href="./catalogo.html">Tutti i video →</a>','<h1>Guarda qui</h1>')+'</main></body></html>')
data=json.load(gzip.open(root/'catalog-2026-27.json.gz'))['data']
lookup={int(s.split('/')[-1]):a for a in data for s in a['sources'] if re.fullmatch('https://myanimelist.net/anime/[0-9]+',s)}
dest=root/'episode-catalog'
dest.mkdir(exist_ok=True)
options=[]
total=links=0
for f in [*(src/'base').glob('*.json'),*(src/'episodes').glob('*.json')]:
 d=json.loads(f.read_text()); aid=d['anime_id'];a=lookup[aid];rows=d['episodes']
 ids=[e['mal_id'] for e in rows]
 assert ids and ids==sorted(set(ids)) and min(ids)>0 and f.stem==str(aid)
 if f.parent.name=='episodes':
  assert d['metadata_source'].replace('/api/edge','').removesuffix('/episodes') in a['sources']
  assert ids==list(range(1,a['episodes']+1)),(aid,len(ids),a['episodes'])
  d['complete']=True
 total+=len(ids);links+=sum(bool(e.get('url')) for e in rows)
 (dest/f.name).write_text(json.dumps(d,ensure_ascii=False))
 options.append((a['title'],aid,len(ids)))
print(len(options),total,links)
guide='<div class="guide17"><strong>Guida agli episodi</strong><select aria-label="Serie con elenco episodi">'+''.join(f'<option value="{i}">{html.escape(t)} · {n}</option>' for t,i,n in sorted(options))+f'''</select><button type="button">Vedi episodi</button><small>{len(options)} serie · {total} schede · {links} link ufficiali</small></div>
<script>(()=>{{
 const box=document.querySelector('.guide17'),btn=box.querySelector('button');
 btn.onclick=async()=>{{
 const id=Number(box.querySelector('select').value);
 const a=localCatalog.find(x=>x.mal_id===id);
 if(!a){{btn.textContent='Catalogo in caricamento…';setTimeout(()=>btn.textContent='Vedi episodi',1500);return}}
 await openDetail(a);
 document.querySelector('.rc15-episodes')?.scrollIntoView({{block:'start'}});
 }};
}})()</script>'''
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="rc15-panel"' not in s:continue
 s=s.replace('GuardaAnime 3.0 RC16','GuardaAnime 3.0 RC17').replace('GuardaAnime 3.0 RC10','GuardaAnime 3.0 RC17').replace('</head>',css+'</head>')
 s=s.replace('Cerca serie, film o personaggio…','Cerca un anime…')
 s=s.replace('href="./local-video/', 'href="/local-video/')
 s=s.replace('<p>Streaming ufficiale · Sub ITA</p><h2 id="feature-title">La leggenda di Hikari</h2><p>Stagione 1 · 19 episodi</p>', '<p>IN EVIDENZA · 10 MIN</p><h2 id="feature-title">Morevna</h2><a class="direct17" href="/local-video/index.html">▶ Guarda l’episodio 3</a><p>La leggenda di Hikari · 19 episodi Sub ITA</p>')
 s=s.replace('<div id="home-collections"', '<div id="ga17home">'+shelf.replace('="./','="/local-video/')+guide+'</div><div id="home-collections"')
 s=s.replace("home.hidden=view!=='top';","home.hidden=view!=='top';$('ga17home').hidden=home.hidden;")
 s=s.replace("if(section.closest('.hero,.rc15-episodes')","if(section.closest('.hero,.rc15-episodes,.ga17')")
 s=s.replace("host?.querySelector('.rc15-episodes')?.remove();","if(token!==seq)return result;host?.querySelector('.rc15-episodes')?.remove();")
 s=s.replace("const result=await original.call","document.querySelector('.rc15-episodes')?.remove();const result=await original.call")
 s=s.replace("const search=add(panel,'input','');","if(data.metadata_source)add(panel,'small',String(data.metadata_source).includes('kitsu.app')?'Fonte dei titoli · Kitsu':data.metadata_source);const search=add(panel,'input','');")
 f.write_text(s)
