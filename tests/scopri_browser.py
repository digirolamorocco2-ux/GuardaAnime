"""Offline catalog checks with synthetic metadata only. Pass a Chromium path in argv[1]."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'rc27/scopri.html').read_text().replace('</head>', '<script defer src="/film/accesso.js"></script><link rel="stylesheet" href="/film/accesso.css"></head>')
movie=dict(title='Uscita dalle officine Lumière',year=1895,genre='Città',sec=40,author='Louis Lumière',poster='/test',local='/film/'+'a'*20+'.webm',sha256='a'*64,reviewed=True)
rows=[dict(movie,title='Duplicato'),movie,dict(movie,title='Escluso',reviewed=False),
      dict(movie,title='Incoerente',local='/film/'+'b'*20+'.webm')]
def serve(route):
 path=route.request.url.split('test.invalid')[-1]
 if path=='/scopri/':route.fulfill(body=html,content_type='text/html; charset=utf-8')
 elif path=='/film/catalog.json':route.fulfill(json=rows)
 elif path in ['/film/accesso.js','/film/accesso.css']:route.fulfill(path=root/path[1:])
 elif path=='/local-video/spring.html':route.fulfill(body=html[:html.index('<body>')]+'<body><main><h1>Spring</h1><video controls></video></main></body></html>',content_type='text/html; charset=utf-8')
 else:route.fulfill(status=204)
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}))
 for w,h in [(320,640),(393,851),(851,393),(1366,800)]:
  p=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<950,has_touch=w<950)
  p.route('**/*',serve)
  p.set_default_timeout(5000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.goto('https://test.invalid/scopri/#cerca=Lumi%C3%A8re%20officine')
  p.wait_for_selector('#cinema a')
  assert p.locator('#cinema a').count()==1
  p.click('#reset')
  assert p.get_attribute('#watch','href')=='/local-video/spring.html'
  p.click('#following')
  assert p.get_attribute('#watch','href')=='/local-video/wing-it.html'
  p.click('#previous')
  p.click('button[data-type=anime]')
  assert not p.is_visible('#spot')
  p.go_back()
  p.wait_for_selector('#spot')
  p.fill('#search','存在しない作品')
  assert p.is_visible('#empty') and p.inner_text('#count')=='0 risultati'
  p.fill('#search','ep 6')
  assert p.locator('#anime a:visible').count()==3
  p.click('#reset')
  assert p.locator('#locali a').count()==19
  assert p.locator('#classici a').count()==2
  assert p.locator('#locali strong').all_text_contents()[:3]==['Spring','Wing It!','Caminandes · Llamigos']
  assert p.locator('#shelves section').evaluate_all("aa=>aa.map(a=>a.id)")==['locali','classici','cinema','anime','calcio']
  p.click('button[data-type=locali]')
  p.select_option('#genre','Classico giapponese')
  p.reload()
  assert p.locator('#classici a:visible').count()==2 and p.locator('#locali a:visible').count()==0
  p.select_option('#duration','300')
  assert p.locator('#classici strong:visible').all_text_contents()==['Namakura Gatana']
  p.click('#reset')
  for query in ['Kenshiro','Goku','Ichigo','Gon','yugioh','Naruto','Rufy','Shanks','ナルト ep 6','ワンピース ep. 06','遊戯王 ep6','北斗の拳','ブリーチ','ドラゴンボール','ハンターハンター']:
   p.fill('#search',query)
   assert p.locator('.external:visible').count()==1,query
  links=p.locator('#anime a').evaluate_all("aa=>aa.map(a=>[a.hostname,a.pathname,a.rel,a.target])")
  assert len(links)==35 and len(set(tuple(a) for a in links))==35
  for domain,path,rel,target in links:
   assert path.startswith({'www.crunchyroll.com':('/watch/','/it/watch/'),'www.yugioh.com':'/yu-gi-oh/','tv.apple.com':'/it/episode/'}[domain])
   assert 'noopener' in rel and 'noreferrer' in rel and target=='_blank'
  for query,hits in [('Naruto ep. 3',1),('Bleach puntata 2',1),('YuGiOh ep4',1),('Hunter ep 3',0),('Gon',1),('ep 4',3)]:
   p.fill('#search',query)
   assert p.locator('#anime article:visible').count()==hits,query
  for query,hits in [('ep 05',3),('Naruto ep. 5',1),('One Piece puntata 05',1),('Naruto ep 10',0),('Naruto ep 5 Sakura',0)]:
   p.fill('#search',query)
   labels=p.locator('#anime a:visible').all_text_contents()
   assert len(labels)==hits and all(label.startswith('Episodio 5 ') for label in labels),labels
  p.fill('#search','Naruto')
  assert p.locator('#anime a:visible').count()==8
  for q,n in [('Naruto S01E07',1),('One Piece 1x07',1),('遊戯王 Ｅ０７',1),('ep. 07',3),('Naruto S02E07',0)]:
   p.fill('#search',q)
   titles=p.locator('#anime a:visible').all_text_contents()
   assert len(titles)==n and all(t.startswith('Episodio 7 ') for t in titles),q
  p.click('#reset')
  assert p.inner_text('#onSite')=='22 sul sito' and '34 episodi' in p.inner_text('#offSite')
  assert p.inner_text('#count')=='60 risultati'
  assert 'Indice parziale' in p.inner_text('#scope')
  p.click('button[data-type=anime]')
  for service,n in [('Crunchyroll',20),('Apple TV',7),('Yu-Gi-Oh!',8)]:
   p.select_option('#service',service)
   assert p.locator('#anime a:visible').count()==n
   assert not p.is_visible('#onSite') and not p.is_visible('#duration')
  p.fill('#search','Mokuba')
  p.reload()
  assert p.input_value('#service')=='Yu-Gi-Oh!'
  assert p.locator('#anime a:visible').count()==1
  assert p.locator('#anime a:visible').get_attribute('href').endswith('/everythings-relative/206')
  p.select_option('#service','Apple TV')
  assert 'sottotitoli in italiano' in p.inner_text('#sourceNote')
  p.fill('#search','Dragon Ball ep 2')
  assert 'Comincia il viaggio' in p.inner_text('#anime a:visible')
  p.select_option('#service','')
  assert p.locator('#anime a:visible').count()==2
  assert p.inner_text('#count')=='1 risultato'
  assert p.locator('#anime .alternate:visible').count()==1
  p.select_option('#service','Crunchyroll')
  assert 'Inglese' in p.inner_text('#anime a:visible')
  assert not p.locator('#anime .alternate:visible').count()
  p.click('#reset')
  for query,word in [('Bleach 3','Orihime'),('Dragon Ball S01E03','tartaruga'),('One Piece 8','vincitore'),('Naruto ep8','giuramento')]:
   p.fill('#search',query)
   assert p.locator('#anime a:visible').count()==1 and word in p.inner_text('#anime a:visible'),query
  for query,slug in [('Caminandes 2','caminandes-2'),('Caminandes 03','caminandes-3'),('pilota navetta','wing-it'),('pastora cane','spring')]:
   p.fill('#search',query)
   assert p.locator('#locali a:visible').get_attribute('href')=='/local-video/'+slug+'.html',query
  p.click('#reset')
  p.fill('#search','Naruto Sakura Kakashi')
  assert p.is_visible('#empty')
  p.fill('#search','Naruto Sakura')
  assert p.locator('#anime a:visible').count()==1 and 'Episodio 3' in p.inner_text('#anime a:visible')
  p.click('#reset')
  p.click('button[data-type=locali]')
  p.click('#textGuide')
  assert p.inner_text('#onSite')=='7 sul sito' and not p.is_visible('#offSite')
  p.select_option('#duration','180')
  p.reload()
  assert p.inner_text('#onSite')=='3 sul sito' and p.get_attribute('#textGuide','aria-pressed')=='true'
  p.click('button[data-type=cinema]')
  assert not p.is_visible('#service') and p.input_value('#duration')==''
  assert p.locator('#cinema a').count()==1 and 'Duplicato' not in p.inner_text('#cinema')
  p.click('#reset')
  p.fill('#search','CC scene')
  assert p.locator('#locali a:visible').first.get_attribute('href')=='/local-video/spring.html'
  for section in ['calcio','anime','locali','cinema']:
   p.click('#reset')
   p.click('button[data-type='+section+']')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,section)
  p.select_option('#genre','Città')
  p.select_option('#duration','60')
  p.route('**/film/catalog.json',lambda route:route.fulfill(status=503),times=1)
  p.reload()
  p.click('#retry')
  p.wait_for_selector('#cinema a')
  assert p.locator('#cinema').count()==1
  assert p.input_value('#genre')=='Città' and p.input_value('#duration')=='60'
  p.click('button[data-type=locali]')
  p.select_option('#genre','Commedia')
  p.select_option('#duration','60')
  assert p.locator('#locali a:visible').count()==1
  p.click('button[data-type=calcio]')
  assert p.locator('#calcio a:visible').count()==4
  p.fill('#search','amichevole')
  assert p.locator('#calcio a:visible').count()==2
  p.fill('#search','Lugano 2022')
  assert p.locator('#calcio a:visible').get_attribute('href')=='https://www.inter.it/it/inter-tv/0_9m87zjby'
  assert p.locator('#calcio a:visible').get_attribute('target')=='_blank'
  assert p.locator('#calcio video').count()==0
  p.fill('#search','Serie A')
  assert p.locator('#calcio a:visible').count()==2
  p.goto('https://test.invalid/local-video/spring.html')
  assert 'Digirolamo Rocco' in p.inner_text('.drCredit') and not errors,errors
  print(w,'OK')
  p.close()
 b.close()
