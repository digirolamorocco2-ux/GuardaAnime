"""Actual Worker Chromium; optional local HTML overlay for preliminary checks."""
import os,sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/');snapshot=Path(os.environ['PLAY89_SNAPSHOT']) if 'PLAY89_SNAPSHOT' in os.environ else None
with sync_playwright() as pw:
 kw={'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}
 if snapshot and (os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')):kw['proxy']={'server':os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')}
 b=pw.chromium.launch(**kw)
 for width,lang in [(320,'it'),(1280,'en'),(360,'es')]:
  c=b.new_context(viewport={'width':width,'height':860},locale=lang,ignore_https_errors=bool(snapshot),reduced_motion='reduce')
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  def route(r):
   if not r.request.url.startswith(origin+'/') or r.request.method not in ('GET','HEAD'):return r.abort()
   if snapshot:
    path=urlsplit(r.request.url).path.lstrip('/')
    path=path+'index.html' if not path or path.endswith('/') else path if '.' in path.split('/')[-1] else path+'.html'
    f=snapshot/path
    if f.is_file():return r.fulfill(status=200,body=f.read_bytes(),content_type={'.html':'text/html; charset=utf-8','.css':'text/css','.json':'application/json','.js':'application/javascript'}.get(f.suffix,'text/plain'))
    if r.request.resource_type in ('media','image','font'):return r.abort()
   return r.continue_()
  c.route('**/*',route);p=c.new_page();p.set_default_timeout(20000)
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  nav=p.locator('header nav .play87-discover');expect(nav).to_be_visible();assert nav.get_attribute('href')=='/local-video/catalogo#play87-search'
  fav=p.locator('header nav .play89-favourites');expect(fav).to_be_visible();assert fav.get_attribute('href')=='/local-video/catalogo?collection=saved#play87-search'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'home overflow' 
  p.locator('header nav .play87-discover').click()
  expect(p.locator('#play87-form')).to_be_visible()
  q=p.locator('#play87-q');f=p.locator('#play87-kind');results=p.locator('#play87-results li')
  q.fill('Bluey');expect(results).to_have_count(1);assert results.first.locator('a').get_attribute('href')=='https://www.raiplay.it/programmi/bluey'
  q.fill('pokemon');expect(results).to_have_count(2);assert any('Pokémon' in a.inner_text() for a in results.all())
  q.fill('nonexistent 789234');expect(results).to_have_count(0);assert p.locator('#play87-status').inner_text()
  p.locator('#play87-clear').click();expect(q).to_have_value('');expect(f).to_have_value('all')
  f.select_option('local');expect(results).to_have_count(28);assert 'collection=local' in p.url
  expect(p.locator('#play87-form')).to_have_attribute('role','search')
  expect(p.locator('#play87-q')).to_have_attribute('aria-describedby','play87-status')
  # Favourite sync for existing video and legal external catalogue source.
  q.fill('Spring');expect(results).to_have_count(1);results.first.locator('button').click();expect(results.first.locator('button')).to_have_attribute('aria-pressed','true')
  assert p.evaluate("window.gaStore27.getItem('ga.watch.spring')")=='1'
  p.locator('#play87-clear').click();q.fill('Bluey');expect(results).to_have_count(1);results.first.locator('button').click()
  p.locator('#play87-clear').click();f.select_option('saved');expect(results).to_have_count(2)
  results.filter(has_text='Bluey').locator('button').click();expect(results).to_have_count(1)
  p.locator('#play87-clear').click()
  f.select_option('archive');expect(results).to_have_count(8)
  f.select_option('sport');expect(results).to_have_count(15)
  q.fill('inter como');expect(results).to_have_count(1)
  p.locator('#play87-clear').click();expect(p.locator('#sport87 article')).to_have_count(15)
  f.select_option('gameplay');expect(results).to_have_count(5)
  assert any(a.get_attribute('href').endswith('#gameplay-87') for a in results.locator('a').all())
  for slug in ('football-87','gameplay-87','gameplay-88','animation-88','fantasmagorie-89'):
   clip=p.locator('#'+slug+' video');assert clip.evaluate('v=>v.controls&&v.playsInline')
   assert p.locator('#'+slug+' .play87-credit a').count()==2
  assert p.locator('#sport87 iframe').count()==0
  p.locator('#sport87 .play87-embed').first.click();expect(p.locator('#sport87 iframe')).to_have_count(1)
  assert p.locator('#sport87 iframe').get_attribute('src')=='https://www.youtube-nocookie.com/embed/k6NFICckV3g'
  expect(p.locator('.play88-close')).to_be_visible();p.locator('.play88-close').click();expect(p.locator('#sport87 iframe')).to_have_count(0)
  heidi=p.locator('#family87 article').filter(has_text='Heidi 3D')
  expect(heidi.locator('.play88-card-save')).to_have_attribute('aria-pressed','false')
  heidi.locator('.play88-card-save').click()
  expect(heidi.locator('.play88-card-save')).to_have_attribute('aria-pressed','true')
  p.locator('[data-play88-kind="saved"]').click();expect(f).to_have_value('saved')
  expect(results.filter(has_text='Heidi 3D')).to_have_count(1)
  results.filter(has_text='Heidi 3D').locator('button').click()
  expect(heidi.locator('.play88-card-save')).to_have_attribute('aria-pressed','false')
  p.goto(origin+'/local-video/catalogo?collection=gameplay#play87-search',wait_until='domcontentloaded')
  expect(f).to_have_value('gameplay');expect(results).to_have_count(5)
  f.select_option('cartoon');q.fill('Tears of Steel');expect(results).to_have_count(0)
  p.locator('#play87-clear').click();expect(p.locator('#family87 article')).to_have_count(25);assert 'collection=' not in p.url
  desc=p.locator('#play89-fantasmagorie-description');desc.locator('summary').click();assert desc.evaluate('e=>e.open')
  expect(p.locator('#fantasmagorie-89 video')).to_have_attribute('aria-describedby','play89-fantasmagorie-description')
  p.locator('header nav .play89-favourites').click();expect(f).to_have_value('saved')
  results.filter(has_text='Spring').locator('button').click();expect(results).to_have_count(0)
  expect(p.locator('#play87-status')).to_have_text({'it':'Nessun preferito. Salva un titolo per ritrovarlo qui.','en':'No favourites yet. Save a title to find it here.','es':'Todavía no hay favoritos. Guarda un título para encontrarlo aquí.'}[lang])
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'catalog overflow'
  assert p.goto(origin+'/local-video/spring',wait_until='domcontentloaded').status==200
  expect(p.locator('header nav .play87-discover')).to_be_visible()
  expect(p.locator('#play77Controls')).to_have_attribute('data-play87-player','true')
  v=p.locator('video');assert v.evaluate('v=>v.controls&&v.playsInline')
  v.evaluate('v=>v.playbackRate=1.5');expect(p.locator('.controlsPlayer19 select')).to_have_value('1.5')
  assert p.locator('#play77Toggle').bounding_box()['height']>=44
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'player overflow'
  print(f'PASS M89 Chromium {width} {lang}: search, filters, rights links, navigation, native player speed synchronization, touch-size controls',flush=True)
  c.close()
 if not snapshot:
  c=b.new_context();p=c.new_page();assert p.goto(origin+'/local-video/catalogo',wait_until='domcontentloaded').status==200
  # The hash-pinned gameplay transcode is 854x480, SAR 853:854; Chromium may expose natural display size 854x481 or 853x480.
  for slug,w,h in [('football-87',1920,1080),('gameplay-87',1920,1080),('gameplay-88',854,480),('animation-88',1620,1080),('fantasmagorie-89',640,480)]:
   v=p.locator('#'+slug+' video');v.evaluate('v=>{v.muted=true;v.play()}')
   p.wait_for_function("args=>{const v=document.querySelector('#'+args[0]+' video');const exact=v.videoWidth===args[1]&&v.videoHeight===args[2];const anamorphic=args[0]==='gameplay-88'&&((v.videoWidth===854&&v.videoHeight===481)||(v.videoWidth===853&&v.videoHeight===480));return v.currentTime>0.4&&(exact||anamorphic)&&!v.error}",arg=[slug,w,h],timeout=30000)
   v.evaluate('v=>v.pause()')
  v=p.locator('#animation-88 video');v.evaluate("v=>{v.currentTime=12;v.play()}")
  p.wait_for_function("document.querySelector('#animation-88 video').currentTime>12.2")
  v.evaluate('v=>v.pause()')
  p.wait_for_function("Number(window.gaStore27.getItem('play88.watch.animation-88.v1'))>=12")
  p.reload(wait_until='domcontentloaded')
  resume=p.locator('#animation-88 .play88-resume');expect(resume).to_be_visible()
  assert v.evaluate('v=>v.paused&&v.currentTime===0')
  resume.locator('button').first.click()
  p.wait_for_function("document.querySelector('#animation-88 video').currentTime>=12")
  assert v.evaluate('v=>v.paused')
  resume.locator('button').last.click();expect(resume).to_be_hidden()
  assert p.evaluate("window.gaStore27.getItem('play88.watch.animation-88.v1')") is None
  v.evaluate('v=>{v.muted=true;v.play()}');p.wait_for_function("!document.querySelector('#animation-88 video').paused")
  other=p.locator('#gameplay-88 video');other.evaluate('v=>{v.muted=true;v.play()}')
  p.wait_for_function("!document.querySelector('#gameplay-88 video').paused&&document.querySelector('#animation-88 video').paused")
  print('PASS M89 real WebM decoding, 480p/1080p, explicit saved resume, reset, exclusive playback',flush=True)
  c.close();c=b.new_context();p=c.new_page()
  media=origin+'/local-video/fantasmagorie-89.webm'
  c.route(media,lambda r:r.abort())
  assert p.goto(origin+'/local-video/catalogo',wait_until='domcontentloaded').status==200
  v=p.locator('#fantasmagorie-89 video')
  v.evaluate("v=>{v.muted=true;v.play().catch(()=>{})}")
  problem=p.locator('#fantasmagorie-89 .play89-error');expect(problem).to_be_visible(timeout=20000)
  c.unroute(media)
  problem.locator('button').click();expect(problem).to_be_hidden(timeout=20000)
  v.evaluate("v=>{v.muted=true;v.play().catch(()=>{})}")
  p.wait_for_function("document.querySelector('#fantasmagorie-89 video').currentTime>0.4")
  print('PASS M89 real media failure and retry recovery',flush=True)
  c.close();c=b.new_context();p=c.new_page();assert p.goto(origin+'/anime/21' ,wait_until='domcontentloaded').status==200
  expect(p.locator('header nav .play87-discover')).to_be_visible()
  assert p.locator('header nav a').first.inner_text().strip()=='Play'
  expect(p.locator('header nav .play89-favourites')).to_be_visible()
  c.close()
 b.close()
