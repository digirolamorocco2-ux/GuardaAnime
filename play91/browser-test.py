"""Actual Chromium on the release worker, with narrow mobile and wide desktop UI."""
import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang in [(320,'it'),(393,'es'),(1280,'en')]:
  c=b.new_context(viewport={'width':width,'height':860},locale=lang,reduced_motion='reduce')
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(16000)
  assert p.goto(origin+'/',wait_until='load').status==200
  nav=p.locator('header .play91-nav');expect(nav).to_be_visible()
  expect(nav.locator('.play91-key')).to_have_count(3)
  expect(nav.locator('.play91-secondary').first).to_be_hidden()
  for a in nav.locator('.play91-key').all():
   expect(a).to_be_visible();r=a.bounding_box();assert r['height']>=43 and r['x']>=-1 and r['x']+r['width']<=width+1,r
  logo=nav.locator('.play91-brand');logo.focus();logo.press('ArrowRight');expect(nav.locator('.play87-discover')).to_be_focused()
  nav.locator('.all19').click();menu=p.locator('#nav19');expect(menu).to_be_visible()
  assert menu.bounding_box()['y']>=nav.locator('.all19').bounding_box()['y']
  for url in ('/anime','/cinema','/serie-tv','/novita','/prossimamente','/calendario','/preferiti','/guarda/','/profilo'):
   assert menu.locator('a[href="'+url+'"]').count(),url
  p.keyboard.press('Escape');expect(menu).to_be_hidden();expect(nav.locator('.all19')).to_be_focused()
  nav.locator('.play87-discover').click();expect(p.locator('#play87-form')).to_be_visible()
  expect(p.locator('h1')).to_have_count(1)
  expect(p.locator('#play87-title')).to_have_text({'it':'Catalogo video','es':'Catálogo de vídeos','en':'Video catalogue'}[lang])
  expect(p.locator('#play87-status')).to_contain_text('109')
  nav=p.locator('header .play91-nav');expect(nav.locator('.play87-discover')).to_have_attribute('aria-current','page')
  settings=nav.locator('#drPrefs58Open');expect(settings).to_be_visible();settings.click()
  dialog=p.locator('#drPrefs58');expect(dialog).to_be_visible();dialog.locator('[name=theme]').select_option('dark');expect(p.locator('html')).to_have_attribute('data-dr-theme','dark')
  dialog.locator('[name=theme]').select_option('classic');p.keyboard.press('Escape');expect(settings).to_be_focused()
  browse=p.locator('.play91-browse');browse.locator('summary').click();expect(browse.locator('a[href="#family87"]')).to_be_visible()
  browse.locator('a[href="#family87"]').click();assert p.url.endswith('#family87')
  q=p.locator('#play87-q');f=p.locator('#play87-kind');results=p.locator('#play87-results li')
  q.fill('Peanuts');expect(results).to_have_count(1)
  expect(results.first.locator('a')).to_have_attribute('href','https://www.raiplay.it/programmi/peanuts')
  results.first.locator('button').click();expect(results.first.locator('button')).to_have_attribute('aria-pressed','true')
  nav.locator('.play89-favourites').click();expect(f).to_have_value('saved');expect(results).to_have_count(1)
  expect(nav.locator('.play89-favourites')).to_have_attribute('aria-current','page')
  results.first.locator('button').click();expect(results).to_have_count(0)
  p.locator('#play87-clear').click()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'catalog reflow'
  assert p.goto(origin+'/local-video/spring',wait_until='load').status==200
  expect(p.locator('header .play91-prefs #drPrefs58Open')).to_be_visible()
  v=p.locator('video');assert v.evaluate('v=>v.controls&&v.playsInline')
  p.wait_for_function('document.querySelector("video").videoWidth>0',timeout=30000)
  v.evaluate('v=>v.muted=true');p.locator('#play77Toggle').click()
  p.wait_for_function('document.querySelector("video").currentTime>0.5&&!document.querySelector("video").paused')
  p.locator('#play77Toggle').click();assert v.evaluate('v=>v.paused')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'player reflow'
  print(f'PASS M91 {width}px {lang}: three primary links, menu and keyboard, actual section anchors, 109-record search, source saving, theme, native media decoding and reflow',flush=True)
  c.close()
 b.close()
