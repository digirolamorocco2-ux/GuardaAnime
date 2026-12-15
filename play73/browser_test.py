"""Real reconstructed pages, Chromium mobile and desktop. No third-party playback."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import sys
root=Path(sys.argv[1]).resolve()
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for width in (360,1280):
   context=browser.new_context(viewport={'width':width,'height':860},locale='it-IT',color_scheme='dark',reduced_motion='no-preference')
   context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
   p=context.new_page()
   assert p.goto(origin+'/').status==200
   expect(p.locator('#drPrefs58Open')).to_be_visible()
   expect(p.locator('html')).to_have_attribute('data-dr-theme','classic')
   assert 'guardaanime' not in p.title().lower()
   assert p.locator('.brand18').first.inner_text().strip()=='Play'
   assert p.locator('header img[src*="sign.svg"],header img[src*="mark.svg"]').count()==0
   assert p.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(255, 253, 249)'
   assert 'Georgia' in p.locator('#name18').evaluate("e=>getComputedStyle(e).fontFamily")
   primary=p.locator('#watch18')
   assert primary.evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(20, 61, 64)'
   assert primary.evaluate("e=>getComputedStyle(e).borderRadius")=='6px'
   assert p.locator('.pick19').first.evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(245, 240, 229)'
   original=p.locator('#name18').inner_text()
   p.locator('.arrows18 button').last.click()
   expect(p.locator('#name18')).not_to_have_text(original)
   assert p.locator('.slides18 button[aria-pressed=true]').count()==1
   href=primary.get_attribute('href')
   assert href.startswith('/local-video/') and (root/href[1:]).is_file()
   # Artwork references and local/official channels stay untouched.
   assert p.locator('#cover18').get_attribute('src')
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
   trigger=p.locator('#drPrefs58Open')
   trigger.click()
   dialog=p.locator('#drPrefs58')
   expect(dialog).to_be_visible()
   dialog.locator('[name=theme]').select_option('dark')
   expect(p.locator('html')).to_have_attribute('data-dr-theme','dark')
   assert p.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(27, 34, 37)'
   dialog.locator('[name=theme]').select_option('classic')
   dialog.locator('[name=color]').select_option('violet')
   expect(p.locator('html')).to_have_attribute('data-dr-accent','violet')
   p.keyboard.press('Escape')
   expect(trigger).to_be_focused()
   p.reload()
   expect(p.locator('html')).to_have_attribute('data-dr-accent','violet')
   for page in ('/scopri/','/film/','/guarda/','/profilo/','/serie-locali/','/local-video/catalogo.html',href):
    response=p.goto(origin+page,wait_until='domcontentloaded')
    assert response.status==200,page
    expect(p.locator('html')).to_have_attribute('data-dr-play','true')
    assert 'guardaanime' not in p.title().lower(),page
    assert p.locator('header img[src*="sign.svg"],header img[src*="mark.svg"]').count()==0,page
    assert p.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(255, 253, 249)',page
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),page
   print('PASS editorial home / carousel / preferences / film / series / profile / official / local video',width)
   context.close()
  browser.close()
finally:server.shutdown()
