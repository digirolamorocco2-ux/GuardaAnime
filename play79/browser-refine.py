import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang,slug,dimensions,label in [(360,'it','monkaa',(640,360),'Ricomincia'),(1280,'en','planet-earth',(320,240),'Restart')]:
  c=b.new_context(viewport={'width':width,'height':860},locale='it-IT',has_touch=width<600)
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(20000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  assert p.locator('.film17[data-slug="monkaa"]').count()==1
  assert p.locator('.film17[data-slug="planet-earth"]').count()==1
  p.wait_for_function("()=>typeof window.localVideos19==='function'")
  assert p.evaluate("window.localVideos19('monkaa').some(x=>x.direct19.includes('/monkaa.html'))")
  assert p.goto(origin+'/local-video/catalogo.html',wait_until='domcontentloaded').status==200
  expect(p.locator('#official79')).to_be_visible()
  assert p.locator('#official78 article').count()==6 and p.locator('#official79 article').count()==4
  assert p.locator('#official79 video,#official79 iframe').count()==0
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  p.locator(f'.film17[data-slug="{slug}"] a').click()
  expect(p.locator('video[data-slug="'+slug+'"]')).to_be_visible()
  v=p.locator('video[data-play77-player]');btn=p.locator('#play79Restart')
  expect(btn).to_have_text(label)
  p.wait_for_function("()=>document.querySelector('video').readyState>=2")
  assert v.evaluate('v=>[v.videoWidth,v.videoHeight]')==list(dimensions)
  assert v.evaluate('v=>v.paused&&!v.error')
  expect(btn).to_be_disabled()
  expect(p.locator('#play78Quality')).to_contain_text(f'{dimensions[0]} × {dimensions[1]}')
  expect(p.locator('#crediti-play a[href*="creativecommons.org"]')).to_be_visible()
  assert p.locator('#play77Track').count()==0 and p.locator('.controlsPlayer19 .seek19').is_hidden()
  v.evaluate('v=>v.muted=true');p.locator('#play77Toggle').click()
  p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.currentTime>2.2&&!v.paused}")
  p.locator('#play77Toggle').click();assert v.evaluate('v=>v.paused')
  p.evaluate("window.gaStore27.setItem('ga.video.'+document.querySelector('video').dataset.slug,JSON.stringify({time:2.2}))")
  expect(btn).to_be_enabled();btn.click()
  p.wait_for_function("()=>{const v=document.querySelector('video');return v.currentTime<.25&&!v.seeking&&v.paused}")
  expect(p.locator('#play79RestartStatus')).to_have_text('Riproduzione riportata all’inizio.' if lang=='it' else 'Playback returned to the beginning.')
  assert p.evaluate("window.gaStore27.getItem('ga.video.'+document.querySelector('video').dataset.slug)===null")
  expect(btn).to_be_disabled()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert not errors,errors
  print(f'PASS M79 real Chromium {slug} {width}px {lang}: search, catalogue, exact resolution, playback, native timeline, explicit restart clears only current title progress, license',flush=True)
  c.close()
 b.close()
