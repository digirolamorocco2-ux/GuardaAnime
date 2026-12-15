"""Actual Chromium on the reconstructed Worker, including a failed cover request."""
import json,sys
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,motion in [(360,'reduce'),(1280,'no-preference')]:
  c=b.new_context(viewport={'width':width,'height':860},locale='it-IT',has_touch=width<600,reduced_motion=motion)
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(30000)
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  spot=p.locator('[data-play76-featured]');dots=spot.locator('.slides18 button')
  data=json.loads(p.locator('#featured76Data').text_content())
  def selected(i):
   d=data[i];expect(spot).to_have_attribute('data-issue',str(i))
   expect(spot.locator('#name18')).to_have_text(d['title'])
   expect(spot.locator('#meta18')).to_have_text(d['meta'])
   expect(spot.locator('#story18')).to_have_text(d['story'])
   expect(spot.locator('#cover18')).to_have_attribute('src',d['poster'])
   expect(spot.locator('#watch18')).to_have_attribute('href',d['href'])
   expect(spot.locator('#credits76')).to_have_attribute('href',d['creditHref'])
   assert spot.locator('.slides18 [aria-pressed=true]').count()==1
   expect(dots.nth(i)).to_have_attribute('aria-pressed','true')
  selected(0)
  spot.locator('.arrows18 button').last.click();selected(1)
  dots.nth(1).focus();p.keyboard.press('ArrowRight');selected(2)
  expect(dots.nth(2)).to_be_focused()
  p.keyboard.press('ArrowRight');selected(0)
  expect(dots.nth(0)).to_be_focused()
  p.keyboard.press('End');selected(2)
  expect(dots.nth(2)).to_be_focused()
  assert all(data[i]['poster'] in dots.nth(i).evaluate('e=>e.style.backgroundImage') for i in range(3))
  assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  spot.locator('#credits76').click()
  expect(p.locator('#crediti-play')).to_be_visible()
  actual=urlsplit(p.url);expected=urlsplit(data[2]['creditHref'])
  # Cloudflare Assets redirects .html to the canonical extensionless path.
  assert actual.path.removesuffix('.html')==expected.path.removesuffix('.html') and actual.fragment==expected.fragment,p.url
  expect(p.locator('h1.local-title')).to_have_text(data[2]['title'])
  expect(p.locator('#crediti-play a[href*="creativecommons.org"]')).to_be_visible()
  assert p.goto(origin+'/anime/',wait_until='domcontentloaded').status==200
  selected(0)
  assert json.loads(p.locator('#featured76Data').text_content())==data
  # The catalogue view may intentionally hide its hero: its data still agree.
  assert p.goto(origin+'/local-video/catalogo.html',wait_until='domcontentloaded').status==200
  expect(p.locator('#external76title')).to_be_visible()
  expect(p.locator('.external76 a').first).to_have_attribute('href','https://studio.blender.org/projects/agent-327/')
  assert p.locator('.external76 video,.external76 iframe').count()==0
  c.close()
  print(f'PASS M76 actual Chromium {width}px: hero, links, keyboard wrap, catalogue and attribution',flush=True)
 c=b.new_context(java_script_enabled=False)
 p=c.new_page()
 for route in ('/','/anime/'):
  assert p.goto(origin+route,wait_until='domcontentloaded').status==200
  assert p.locator('#name18').text_content()=='Spring'
  assert p.locator('#meta18').text_content()=='Fantasy · 7 min 44 s'
  assert p.locator('#watch18').get_attribute('href')=='/local-video/spring.html'
  assert p.locator('.slides18').get_attribute('hidden') is not None
 c.close()
 c=b.new_context()
 c.route('**/*',lambda r:r.abort() if not r.request.url.startswith(origin+'/') or r.request.url.endswith('/spring.webp') else r.continue_())
 p=c.new_page()
 assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
 expect(p.locator('[data-play76-featured]')).to_have_attribute('data-cover-error','true')
 expect(p.locator('.coverFallback76')).to_be_visible()
 expect(p.locator('.arrival27')).to_be_hidden()
 p.locator('.arrows18 button').last.click()
 expect(p.locator('[data-play76-featured]')).to_have_attribute('data-cover-error','false')
 expect(p.locator('#cover18')).to_have_attribute('src','/local-video/wing-it.webp')
 p.wait_for_function("document.querySelector('#cover18').naturalWidth>0")
 expect(p.locator('.coverFallback76')).to_be_hidden()
 c.close()
 print('PASS M76 no-JS metadata and real cover error/recovery',flush=True)
 b.close()
