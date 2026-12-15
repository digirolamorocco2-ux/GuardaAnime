"""Actual Worker Chromium; optional local HTML overlay for preliminary checks."""
import os,sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/');snapshot=Path(os.environ['PLAY87_SNAPSHOT']) if 'PLAY87_SNAPSHOT' in os.environ else None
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
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'home overflow'
  p.locator('header nav .play87-discover').click()
  expect(p.locator('#play87-form')).to_be_visible()
  q=p.locator('#play87-q');f=p.locator('#play87-kind');results=p.locator('#play87-results li')
  q.fill('Bluey');expect(results).to_have_count(1);assert results.first.locator('a').get_attribute('href')=='https://www.raiplay.it/programmi/bluey'
  q.fill('pokemon');expect(results).to_have_count(2);assert any('Pokémon' in a.inner_text() for a in results.all())
  q.fill('nonexistent 789234');expect(results).to_have_count(0);assert p.locator('#play87-status').inner_text()
  p.locator('#play87-clear').click();expect(q).to_have_value('');expect(f).to_have_value('all')
  f.select_option('local');expect(results).to_have_count(24)
  # Favourite sync for existing video and legal external catalogue source.
  q.fill('Spring');expect(results).to_have_count(1);results.first.locator('button').click();expect(results.first.locator('button')).to_have_attribute('aria-pressed','true')
  assert p.evaluate("window.gaStore27.getItem('ga.watch.spring')")=='1'
  p.locator('#play87-clear').click();q.fill('Bluey');expect(results).to_have_count(1);results.first.locator('button').click()
  p.locator('#play87-clear').click();f.select_option('saved');expect(results).to_have_count(2)
  results.filter(has_text='Bluey').locator('button').click();expect(results).to_have_count(1)
  p.locator('#play87-clear').click()
  f.select_option('archive');expect(results).to_have_count(6)
  f.select_option('sport');expect(results).to_have_count(8)
  q.fill('inter como');expect(results).to_have_count(1)
  p.locator('#play87-clear').click();expect(p.locator('#sport87 article')).to_have_count(8)
  f.select_option('gameplay');expect(results).to_have_count(1)
  assert results.first.locator('a').get_attribute('href').endswith('#gameplay-87')
  for slug in ('football-87','gameplay-87'):
   clip=p.locator('#'+slug+' video');assert clip.evaluate('v=>v.controls&&v.playsInline')
   assert p.locator('#'+slug+' .play87-credit a').count()==2
  assert p.locator('#sport87 iframe').count()==0
  p.locator('#sport87 .play87-embed').first.click();expect(p.locator('#sport87 iframe')).to_have_count(1)
  assert p.locator('#sport87 iframe').get_attribute('src')=='https://www.youtube-nocookie.com/embed/k6NFICckV3g'
  f.select_option('cartoon');q.fill('Tears of Steel');expect(results).to_have_count(0)
  p.locator('#play87-clear').click();expect(p.locator('#family87 article')).to_have_count(4)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'catalog overflow'
  assert p.goto(origin+'/local-video/spring',wait_until='domcontentloaded').status==200
  expect(p.locator('header nav .play87-discover')).to_be_visible()
  expect(p.locator('#play77Controls')).to_have_attribute('data-play87-player','true')
  v=p.locator('video');assert v.evaluate('v=>v.controls&&v.playsInline')
  v.evaluate('v=>v.playbackRate=1.5');expect(p.locator('.controlsPlayer19 select')).to_have_value('1.5')
  assert p.locator('#play77Toggle').bounding_box()['height']>=44
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'player overflow'
  print(f'PASS M87 Chromium {width} {lang}: search, filters, rights links, navigation, native player speed synchronization, touch-size controls',flush=True)
  c.close()
 if not snapshot:
  c=b.new_context();p=c.new_page();assert p.goto(origin+'/local-video/catalogo',wait_until='domcontentloaded').status==200
  for slug in ('football-87','gameplay-87'):
   v=p.locator('#'+slug+' video');v.evaluate('v=>{v.muted=true;v.play()}');p.wait_for_function("id=>{const v=document.querySelector('#'+id+' video');return v.currentTime>0.4&&v.videoWidth===1920&&v.videoHeight===1080&&!v.error}",arg=slug,timeout=30000);v.evaluate('v=>v.pause()')
  c.close();c=b.new_context();p=c.new_page();assert p.goto(origin+'/anime/21',wait_until='domcontentloaded').status==200
  expect(p.locator('header nav .play87-discover')).to_be_visible()
  assert p.locator('header nav a').first.inner_text().strip()=='Play'
  c.close()
 b.close()
