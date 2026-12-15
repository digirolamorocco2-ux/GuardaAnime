import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang,title in [(360,'it','Piccole storie animate'),(1280,'en','Little animated stories'),(360,'es','Pequeñas historias animadas')]:
  c=b.new_context(viewport={'width':width,'height':860},locale={'it':'it-IT','en':'en-US','es':'es-ES'}[lang])
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(12000)
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  p.locator('.animation80Link').click()
  s=p.locator('#animation81');s.scroll_into_view_if_needed();expect(s.locator('h2')).to_have_text(title)
  expect(s.locator('article')).to_have_count(6)
  assert s.locator('video,iframe,audio').count()==0
  for a in s.locator('a').all():
   assert a.get_attribute('href').startswith('https://www.nfb.ca/film/')
   assert a.get_attribute('target')=='_blank'
   assert a.bounding_box()['height']>=44
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert p.locator('#animation80 article').count()==8
  print(f'PASS M81 Chromium {width}px {lang}: six additional official cards, translations, external targets, touch-sized links, no overflow')
  c.close()
 b.close()
