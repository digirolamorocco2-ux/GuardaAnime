"""M90 Chromium on the actual local Worker; optional overlay for preliminary checks."""
import os,sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/');snapshot=Path(os.environ['PLAY90_SNAPSHOT']) if 'PLAY90_SNAPSHOT' in os.environ else None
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
    if f.is_file():return r.fulfill(status=200,body=f.read_bytes(),content_type={'.html':'text/html; charset=utf-8','.css':'text/css','.json':'application/json','.js':'application/javascript','.vtt':'text/vtt'}.get(f.suffix,'text/plain'))
    if r.request.resource_type in ('media','image','font'):return r.abort()
   return r.continue_()
  c.route('**/*',route);p=c.new_page();p.set_default_timeout(20000)
  assert p.goto(origin+'/local-video/catalogo?collection=cartoon&q=pitufos#play87-search',wait_until='domcontentloaded').status==200
  form=p.locator('#play87-form');expect(form).to_be_visible()
  q=p.locator('#play87-q');f=p.locator('#play87-kind');results=p.locator('#play87-results li')
  expect(q).to_have_value('pitufos');expect(f).to_have_value('cartoon');expect(results).to_have_count(2)
  assert all('Puffi' in x.inner_text() for x in results.all())
  expect(results.first.locator('a')).to_have_attribute('target','_blank')
  q.fill('Molang');expect(results).to_have_count(1)
  assert parse_qs(urlsplit(p.url).query)['q']==['Molang']
  p.reload(wait_until='domcontentloaded');expect(form).to_be_visible();expect(q).to_have_value('Molang');expect(results).to_have_count(1)
  q.press('Escape');expect(q).to_have_value('');assert 'q=' not in p.url
  p.locator('#play87-clear').click();expect(f).to_have_value('all')
  p.locator('[data-play88-kind="official"]').click();expect(f).to_have_value('official');expect(results).to_have_count(73)
  p.locator('[data-play88-kind="archive"]').click();expect(results).to_have_count(8)
  p.locator('#play87-clear').click();q.fill('Molang');expect(results).to_have_count(1)
  results.first.locator('button').click();expect(results.first.locator('button')).to_have_attribute('aria-pressed','true')
  q.fill('Pimpa');expect(results).to_have_count(2);results.first.locator('button').click()
  p.locator('header nav .play89-favourites').click();expect(f).to_have_value('saved');expect(results).to_have_count(2)
  results.first.locator('button').click();expect(results).to_have_count(1);expect(results.first.locator('button')).to_be_focused()
  results.first.locator('button').click();expect(results).to_have_count(0);expect(f).to_be_focused()
  clip=p.locator('#motion-graphics-90 video');assert clip.evaluate('v=>v.controls&&v.playsInline&&v.preload==="none"')
  assert clip.locator('track').count()==3
  control=p.locator('#motion-graphics-90 .play90-controls');expect(control).to_be_visible();expect(control.locator('button').first).to_be_disabled()
  assert control.locator('button').first.bounding_box()['height']>=44
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'catalog overflow'
  print(f'PASS M90 {width} {lang}: deep link, reload, escape, official/archive, keyboard favourite focus, caption tracks, no horizontal overflow',flush=True)
  c.close()
 if not snapshot:
  c=b.new_context();p=c.new_page();p.set_default_timeout(20000)
  assert p.goto(origin+'/local-video/catalogo',wait_until='domcontentloaded').status==200
  clip=p.locator('#motion-graphics-90 video');control=p.locator('#motion-graphics-90 .play90-controls')
  clip.evaluate('v=>{v.muted=true;v.play().catch(()=>{})}')
  p.wait_for_function("document.querySelector('#motion-graphics-90 video').currentTime>0.4 && document.querySelector('#motion-graphics-90 video').videoWidth===1920 && document.querySelector('#motion-graphics-90 video').videoHeight===1080")
  clip.evaluate('v=>v.pause()');expect(control.locator('button').last).to_be_enabled()
  control.locator('button').last.click();p.wait_for_function("document.querySelector('#motion-graphics-90 video').currentTime>=10")
  control.locator('button').first.click();p.wait_for_function("document.querySelector('#motion-graphics-90 video').currentTime<4")
  control.locator('select').select_option('1.5');assert clip.evaluate('v=>v.playbackRate')==1.5
  clip.evaluate("v=>{v.textTracks[0].mode='showing';v.currentTime=.5}")
  p.wait_for_function("document.querySelector('#motion-graphics-90 video').textTracks[0].cues?.length===12")
  assert clip.evaluate("v=>v.textTracks[0].cues[0].text.includes('motion graphics')")
  for lang in ('it','en','es'):
   response=c.request.get(origin+'/play90/'+lang+'.vtt');assert response.ok and response.text().startswith('WEBVTT')
  print('PASS M90 actual Full HD VP8 decoding, 10s seek, speed, Italian captions decoded, all three caption files',flush=True)
  c.close()
 b.close()
