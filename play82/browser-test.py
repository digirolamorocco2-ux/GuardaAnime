import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang,title in [(360,'it','Storie e cinema delle origini'),(1280,'en','Stories and early cinema'),(360,'es','Historias y cine de los orígenes')]:
  c=b.new_context(viewport={'width':width,'height':860},locale={'it':'it-IT','en':'en-US','es':'es-ES'}[lang])
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(20000); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  p.wait_for_function("()=>typeof window.localVideos19==='function'")
  assert p.evaluate("window.localVideos19('humorous phases').some(x=>x.direct19.includes('/humorous-phases.html'))")
  p.locator('.animation80Link').click()
  s=p.locator('#animation82');s.scroll_into_view_if_needed();expect(s.locator('h2')).to_have_text(title);expect(s.locator('article')).to_have_count(4)
  assert s.locator('video,iframe,audio').count()==0
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  for a in s.locator('a').all():assert a.bounding_box()['height']>=44
  s.locator('a[href="./humorous-phases.html"]').click()
  v=p.locator('video[data-slug="humorous-phases"]');expect(v).to_be_visible()
  p.wait_for_function("()=>document.querySelector('video').readyState>=2")
  assert v.evaluate('v=>[v.videoWidth,v.videoHeight]')==[640,480]
  assert abs(v.evaluate('v=>v.duration')-180)<.1
  assert v.evaluate('v=>v.paused&&!v.error')
  expect(p.locator('#crediti-play a[href*="publicdomain/mark"]')).to_be_visible()
  p.locator('#play77Toggle').click()
  p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.currentTime>1.5&&!v.paused}")
  p.locator('#play77Toggle').click()
  assert v.evaluate('v=>v.paused')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert not errors,errors
  print(f'PASS M82 Chromium {width} {lang}: search, 4 external cards, full silent local film playback 640x480, credits, no overflow',flush=True)
  c.close()
 b.close()
