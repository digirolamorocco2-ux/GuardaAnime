from pathlib import Path
import sys,re,shutil
src=Path(__file__).parent
root=Path(sys.argv[1])
assets=root/'cinema18'
assets.mkdir(exist_ok=True)
for f in src.iterdir():
 if f.suffix in ('.css','.webp','.ttf','.txt','.js','.svg'):shutil.copy(f,assets)
brand='<img src="/cinema18/mark.svg" alt="" width="34" height="34"><strong>Guarda<span>Anime</span></strong>'
style='<link rel="icon" href="/cinema18/mark.svg"><link rel="stylesheet" href="/cinema18/theme.css">'
hero="""<section class="spot18" aria-label="In evidenza">
<img id="cover18" src="/cinema18/scene504.webp" alt="" fetchpriority="high">
<div class="copy18" aria-live="polite">
<div class="stamp18">In evidenza</div>
<h1 id="name18">Morevna</h1>
<div id="meta18">Episodio 3 · 10 min · Audio inglese</div>
<p id="story18">Una fiaba russa tra officine e giganti d’acciaio. Nel cuore della notte, Ivan affronta una macchina fuori controllo.</p>
<div class="actions18"><a id="watch18" href="/local-video/index.html"><svg width="16" height="18" viewBox="0 0 16 18" aria-hidden="true"><path fill="currentColor" d="M1 1Q1 0 3 1L15 8Q16 9 15 10L3 17Q1 18 1 17Z"/></svg>Guarda ora</a><a href="/local-video/catalogo.html">Tutti i video</a></div>
</div>
<div class="slides18"><button aria-label="Mostra Morevna" aria-pressed="true"></button><button aria-label="Mostra Pepper e Carrot" aria-pressed="false"></button><button aria-label="Mostra Caminandes" aria-pressed="false"></button></div>
<div class="arrows18"><button aria-label="Titolo precedente">‹</button><button aria-label="Titolo successivo">›</button></div></section>"""
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 s=s.replace("card.querySelector('b').textContent=active","card.querySelector('b').classList.toggle('idle18',!active);card.querySelector('b').textContent=active")
 if 'id="ga17home"' not in s:continue
 a=s.index('<section class="hero">')
 b=s.index('</header>',a)
 search=re.search('<form class="search".*?</form>',s[a:b],re.S)[0]
 search=search.replace('<button>Cerca</button>','<button aria-label="Cerca"><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg></button>')
 s=s[:a]+search+hero+s[b:]
 s=s.replace('<body><header><nav>','<body><header class="mast18"><nav>').replace('<strong>GuardaAnime.</strong>',brand)
 s=s.replace('<div id="home-collections"', '<div class="extra18"><button id="feature-stream">La leggenda di Hikari · 19 episodi Sub ITA ↗</button><a href="/anime/21#episodi">One Piece · Episodi ufficiali ↗</a></div><div id="home-collections"')
 s=s.replace('GuardaAnime 3.0 RC17','GuardaAnime 3.0 RC18').replace('</head>',style+'</head>').replace('</body>', '<script src="/cinema18/theme.js"></script></body>')
 s=s.replace('/local-video/morevna-3.jpg','/cinema18/scene519.webp').replace('/local-video/pepper-carrot-6.jpg','/cinema18/pepper.webp')
 s=s.replace('placeholder="Cerca nei video locali"','placeholder="Cerca video"').replace('placeholder="Cerca un anime…"','placeholder="Cerca"')
 f.write_text(s)
for f in (root/'local-video').glob('*.html'):
 s=f.read_text().replace('</head>',style+'</head>').replace('<body>','<body class="local18">')
 s=s.replace("card.querySelector('b').textContent=active","card.querySelector('b').classList.toggle('idle18',!active);card.querySelector('b').textContent=active")
 s=s.replace('href="../">GuardaAnime</a>','href="../" class="brand18">'+brand+'</a>')
 for old,new in [('morevna-3','scene519'),('pepper-carrot-6','pepper')]:
  s=s.replace('./'+old+'.jpg','/cinema18/'+new+'.webp')
 if f.stem in ('index','pepper-carrot-6','caminandes-1'):
  s=s.replace('</section>','<p>Immagini di copertina e anteprime tratte dal film indicato, ridimensionate e ritagliate per GuardaAnime. Alcune sono riflesse orizzontalmente. Si applicano gli stessi crediti e la stessa licenza del film.</p></section>')
 s=s.replace('placeholder="Cerca nei video locali"','placeholder="Cerca video"').replace('placeholder="Cerca un anime…"','placeholder="Cerca"')
 s=s.replace('"/cinema18/','"../cinema18/')
 f.write_text(s)
