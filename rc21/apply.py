from pathlib import Path
import sys,json,shutil,re,html
root=Path(sys.argv[1]);local=root/'local-video';src=Path(__file__).parent
films=json.loads((local/'manifest.json').read_text())
assert len(films)==21
for file in [*src.glob('*.css'),*src.glob('*.js')]:shutil.copy(file,local)
for f in sorted({root/'index.html',*root.glob('*/index.html'),*local.glob('*.html')}):
 s=f.read_text()
 if 'studio20/studio.css' not in s:continue
 s=s.replace('GuardaAnime 3.0 RC20','GuardaAnime 3.0 RC23')
 s=s.replace('</head>','<link rel="stylesheet" href="/local-video/cinema21.css"></head>')
 s=s.replace('</body>','<script src="/local-video/cinema21.js"></script></body>')
 if 'id="data19"' in s:
  s=s.replace('!card.textContent.toLowerCase().includes(q.value.trim().toLowerCase())',"!((card.dataset.search20||'')+' '+card.textContent).toLowerCase().includes(q.value.trim().toLowerCase())")
  s=s.replace('<option value="resume">','<option value="multi22">6 lingue · sottotitoli o guide</option><option value="japan22">Classici giapponesi</option><option value="new21">Novità locali</option><option value="resume">')
  s=s.replace("filter.value==='resume'?!active:","filter.value==='multi22'?!['namakura-gatana','kobutori-jiisan','caminandes-1','caminandes-2','caminandes-3'].includes(card.dataset.slug):filter.value==='japan22'?!['namakura-gatana','kobutori-jiisan'].includes(card.dataset.slug):filter.value==='new21'?!['tears','cosmos','singularity','sprite-fright','bunny','dream','sintel','dweebs'].includes(card.dataset.slug):filter.value==='resume'?!active:")
  s=s.replace('placeholder="Cerca video"','placeholder="Titolo o autore"')
 if f==local/'catalogo.html':
  s=s.replace('</main>','''<section class="jp21"><small>ARCHIVIO ESTERNO · GIAPPONE</small><h2>Alle origini degli anime</h2><p>Apri le schede del National Film Archive of Japan. La disponibilità delle opere dipende dall’archivio.</p><div>'''+''.join(f'<a href="https://animation.filmarchives.jp/en/works/view/{i}" target="_blank" rel="noopener noreferrer"><strong>{year}</strong>{title} ↗</a>' for i,year,title in [('42154',1924,'La lepre e la tartaruga'),('41061',1926,'Il re delle scimmie'),('41087',1928,'Momotaro'),('49032',1929,'Il treno di Taro')])+'</div></section></main>')
 if '<video ' in s:
  film=next(d for d in films if 'data-slug="'+d['slug']+'"' in s)
  slug=film["slug"]
  if slug=='cosmos':s=s.replace('<video ','<p class="warning22">13+ · Questo corto affronta il tema del suicidio.</p><video ')
  if slug=='sprite-fright':s=s.replace('<video ','<p class="warning22">Horror · Sangue e violenza animata.</p><video ')
  if slug in ('namakura-gatana','kobutori-jiisan'):s=s.replace('<div class="pager19">','<p class="story21">Guida facoltativa in sei lingue. Le brevi descrizioni accompagnano le immagini. I cartelli restano in giapponese.</p><div class="pager19">')
  if film.get('story'):s=s.replace('<div class="pager19">','<p class="story21">'+html.escape(film['story'])+'</p><div class="pager19">')
  canonical='https://guardaanime.digirolamorocco.workers.dev/local-video/'
  slug=film['slug']
  meta={'og:title':film['title']+' · GuardaAnime','og:type':'video.other','og:url':canonical+('' if f.stem=='index' else f.stem),'og:description':film.get('story') or film['info'],'og:image':canonical+film['poster']}
  s=s.replace('</head>','<meta name="twitter:card" content="summary_large_image">'+''.join(f'<meta property="{k}" content="{html.escape(v)}">' for k,v in meta.items())+'</head>')
  if slug=='spring':
   s=s.replace('</video>','<track kind="captions" label="Italiano · Scene" srclang="it" src="./spring-it.vtt?v=381"></video>')
  if slug in ('namakura-gatana','kobutori-jiisan') or slug.startswith('caminandes-'):
   tracks=''.join(f'<track kind="subtitles" label="{label}" srclang="{code}" src="./{slug}-{code}.vtt">' for code,label in [('it','Italiano'),('en','English'),('es','Español'),('fr','Français'),('de','Deutsch'),('pt','Português')])
   s=s.replace('</video>',tracks+'</video>')
 f.write_text(s)
