import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('GA_CHROMIUM'),args=['--no-sandbox'])
 for width in [390,1280]:
  p=b.new_page(viewport=dict(width=width,height=850))
  p.on('pageerror',lambda e: print('ERROR',e))
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:8556/') else r.abort())
  p.goto('http://127.0.0.1:8556/',wait_until='domcontentloaded')
  p.set_default_timeout(6500)
  p.screenshot(path='/tmp/ga%d.png'%width)
  for i in [0,4,1,2,3,5,6,7]:
   p.locator('.gaCard[data-play="%s"]'%i).click()
   p.wait_for_function("document.querySelector('#gaPlayer video').currentTime>.08")
   if i==4:p.wait_for_function("document.querySelector('#gaPlayer video').textTracks[0]?.cues.length>0")
   print(width,i,'playing')
   p.keyboard.press('Escape')
   p.wait_for_timeout(120)
  p.locator(".gaSpot [data-play]").click()
  p.wait_for_function("document.querySelector('#gaPlayer video').currentTime>1.1")
  p.keyboard.press("Escape")
  p.get_by_text("Riprendi · Gli ingredienti segreti").wait_for()
  p.locator(".gaSpot [data-play]").click()
  p.locator("#gaNext").click()
  p.wait_for_function("document.querySelector('#gaPlayer video').currentSrc.includes('pepper-carrot-6')")
  print(width,"resume and next PASS")
  p.close()
 b.close()
