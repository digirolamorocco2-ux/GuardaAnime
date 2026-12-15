"""Real Chromium tests at phone and desktop sizes on staged site/Worker."""
import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang in [(360,'it'),(1280,'en')]:
  c=b.new_context(viewport={'width':width,'height':860},locale='it-IT',has_touch=width<600)
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(12000)
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  brand=p.locator('.bar18 .brand18');expect(brand).to_have_text('Play')
  expect(p.locator('.bar18 nav')).to_have_attribute('data-play78-nav','true')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  r=p.evaluate("""()=>Object.fromEntries(['.bar18 .brand18','#search','.all19','#theme','#playPrefsOpen','.links18'].map(s=>[s,document.querySelector(s).getBoundingClientRect().toJSON()]))""")
  keys=list(r)
  for i,a in enumerate(keys):
   for k in keys[i+1:]:
    x,y=r[a],r[k]
    assert not (min(x['right'],y['right'])-max(x['left'],y['left'])>1 and min(x['bottom'],y['bottom'])-max(x['top'],y['top'])>1),(width,a,k,x,y)
  if width==360:
   assert r['#search']['width']>=width-30 and r['#search']['top']>=r['.all19']['bottom']
  else:
   assert abs(r['#search']['y']-r['#theme']['y'])<3 and abs(r['#search']['y']-r['.bar18 .brand18']['y'])<6
   expect(p.locator('.avatar19')).to_have_text('P')
  p.locator('.all19').click();expect(p.locator('#nav19')).to_be_visible()
  link=p.locator('#nav19 [data-play78-official]');expect(link).to_be_visible();link.click()
  expect(p.locator('#official78')).to_be_visible()
  assert p.locator('#official78 article').count()==6
  assert p.locator('#official78 iframe,#official78 video').count()==0
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert p.goto(origin+'/local-video/pepper-carrot-6.html',wait_until='domcontentloaded').status==200
  v=p.locator('video[data-play77-player]')
  expect(p.locator('#play77Controls')).to_be_visible()
  p.wait_for_function("()=>{const v=document.querySelector('video');return v.videoWidth>0&&v.readyState>=1}")
  q=p.locator('#play78Quality');expect(q).to_be_visible()
  dims=v.evaluate('v=>v.videoWidth+" × "+v.videoHeight')
  assert q.inner_text().endswith(dims),q.inner_text()
  assert p.locator('.controlsPlayer19 .seek19').is_hidden()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  v.evaluate('v=>v.muted=true');p.locator('#play77Toggle').click()
  p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.currentTime>1.2&&!v.paused}")
  expect(p.locator('#play77Toggle')).to_have_text('Pausa' if lang=='it' else 'Pause')
  p.locator('#play77Toggle').click();assert v.evaluate('v=>v.paused')
  expect(p.locator('.play78StateA11y')).to_have_text('In pausa' if lang=='it' else 'Paused')
  p.locator('#play77Mute').click();assert not v.evaluate('v=>v.muted')
  assert all(p.locator(x).bounding_box()['height']>=43 for x in ('#play77Toggle','#play77Mute'))
  assert not errors,errors
  print(f'PASS M78 Chromium {width}px {lang}: non-overlapping nav, menu & official links, six external titles, actual playback/pause/mute, accurate {dims}, native timeline',flush=True)
  c.close()
 b.close()
