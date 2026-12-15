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
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  assert p.locator('.film17[data-slug="sprite-fright"],.film17[data-slug="cosmos"]').count()==0
  p.wait_for_function("()=>typeof window.localVideos19==='function'")
  for q in ["sprite fright","cosmos laundromat"]:
   assert not p.evaluate("q=>window.localVideos19(q).some(x=>/sprite-fright|cosmos\\.html/.test(x.direct19))",q)
  p.locator('.animation80Link').click()
  s=p.locator('#animation80');expect(s).to_be_visible()
  expect(s.locator('h2')).to_have_text('Cartoni animati' if lang=='it' else 'Animated stories')
  assert s.locator('.shorts80 a').count()==6 and s.locator('article').count()==8
  assert s.locator('iframe,video').count()==0
  assert p.locator('#official79 article').count()==2
  assert p.locator('a[href*="the-cat-came-back"],a[href*="neighbours_voisins"]').count()==0
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  for slug in ('sprite-fright','cosmos'):
   resp=c.request.get(origin+'/local-video/'+slug+'.html',max_redirects=0)
   assert resp.status>=400 or 'data-play77-player="true"' not in resp.text(),(slug,resp.status)
   resp=c.request.head(origin+'/local-video/'+slug+'.webm')
   assert resp.status>=400 or not resp.headers.get('content-type','').startswith('video/'),(slug,resp.status)
  print(f'PASS M80 Chromium {width}px {lang}: catalog search, six picks, 8 official links, removed direct player/media not playable')
  c.close()
 b.close()
