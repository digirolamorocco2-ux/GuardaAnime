"""python3 play123/smoke.py LAB/public"""
import os,sys,threading
from functools import partial
from matrix import Local,Lab
from playwright.sync_api import sync_playwright
s=Lab(('127.0.0.1',0),partial(Local,directory=sys.argv[1]))
threading.Thread(target=s.serve_forever,daemon=True).start()
url='http://127.0.0.1:%s/'%s.server_port
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None)
 for w,l in [(393,'it'),(768,'es'),(1366,'en')]:
  p=b.new_page(viewport={'width':w,'height':900},locale=l)
  p.set_default_timeout(10000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.goto(url)
  p.locator('#p123more summary').click()
  assert p.locator('#nav19').evaluate('e=>e.scrollWidth<=e.clientWidth && e.querySelectorAll("a").length>=18')
  p.keyboard.press('Escape')
  assert p.evaluate("document.activeElement.matches('#p123more summary')")
  assert p.evaluate("document.querySelector('#watch18').getBoundingClientRect().right<=document.querySelector('.copy18').getBoundingClientRect().right")
  a=p.locator('#watch18').get_attribute('href')
  p.locator('.hero101-btn').last.click()
  assert p.locator('#watch18').get_attribute('href')!=a
  p.locator('.hero101-btn').first.click()
  assert p.locator('#watch18').get_attribute('href')==a
  p.locator('#p123mode').click()
  p.locator('#q').fill('Naruto')
  p.locator('#suggest .suggest-item').first.wait_for()
  p.keyboard.press('Escape')
  p.locator('#p123mode').click()
  p.locator('#p120q').fill('spring')
  p.locator('#p120q').press('Enter')
  p.wait_for_url('**/catalogo.html?q=spring')
  p.locator('#play87-results li').first.wait_for()
  assert p.locator('#play87-q').input_value()=='spring' and p.locator('#play87-kind').is_visible()
  p.goto(url+a.lstrip('/'))
  assert p.locator('video[controls]').first.is_visible()
  assert not errors,errors
  print('PASS',w,l,'menu, Escape, carousel, anime, GET, filter and video controls',flush=True)
  p.close()
 b.close()
s.shutdown()
