from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,os
class Handler(SimpleHTTPRequestHandler):
 def copyfile(self,source,out):
  try:super().copyfile(source,out)
  except (BrokenPipeError,ConnectionResetError):pass
 def do_GET(self):
  if self.path.endswith('.webm') and 'Range' in self.headers:
   path=self.translate_path(self.path)
   n=os.path.getsize(path)
   start=int(self.headers['Range'].split('=')[1].split('-')[0])
   self.send_response(206)
   self.send_header('Accept-Ranges','bytes')
   self.send_header('Content-Range',f'bytes {start}-{n-1}/{n}')
   self.send_header('Content-Length',str(n-start))
   self.send_header('Content-Type','video/webm')
   self.end_headers()
   with open(path,'rb') as f:
    f.seek(start)
    self.copyfile(f,self.wfile)
  else:super().do_GET()
 def log_message(self,*a):pass
os.chdir(os.environ["GA_PUBLIC"])
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:%s/'%server.server_port
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('GA_CHROMIUM'))
 for w in [390,1280,320,768,1440]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.set_default_timeout(10000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  def shot(name):
   p.evaluate('document.fonts.ready')
   p.evaluate("Promise.all(document.getAnimations().filter(a=>a.effect.getTiming().iterations===1).map(a=>a.finished.catch(()=>{})))")
   p.screenshot(path='/tmp/qa19-'+name+str(w)+'.png')
   print(w,name,p.evaluate('document.documentElement.scrollWidth'),errors,flush=True)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
  p.goto(url+'local-video/catalogo.html')
  p.locator('#mood19').select_option('Risate')
  p.locator('#time19').select_option('180')
  p.locator('.magic19').click()
  first=p.locator('#result19 a').get_attribute('href')
  p.locator('.magic19').click()
  assert first!=p.locator('#result19 a').get_attribute('href')
  shot('pick')
  p.locator('.ga17 input').fill('caminandes')
  assert p.locator('.film17:visible').count()==3
  p.locator('[data-slug="caminandes-2"] a').click()
  p.locator('.pager19 a').last.click()
  assert 'Llamigos' in p.locator('h1').text_content()
  assert p.locator('.rail19 a').count()==3
  p.locator('.mark19').click()
  shot('player')
  p.locator('nav a[href="./episodi.html"]').click()
  p.locator('#links19').click()
  p.locator('#featured19 a').wait_for()
  p.locator('#series19 [data-id="2224"]').click()
  p.wait_for_function("document.querySelectorAll('#list19 button').length===19")
  shot('guide')
  p.locator('#series19 [data-id="21"]').click()
  p.wait_for_function('document.querySelectorAll("#list19 button").length===4')
  assert 'crunchyroll' in p.locator('#featured19 a').get_attribute('href')
  p.locator('#all19').click()
  p.locator('#after19').click()
  p.wait_for_function('document.querySelector("#page19").options.length>2')
  p.locator('#page19').select_option('5')
  assert '101' in p.locator('#featured19 small').inner_text()
  p.locator('#seriesQuery').fill('frieren')
  p.locator('#series19 button').first.click()
  p.locator('#episodeQuery').fill('12')
  p.wait_for_function('document.querySelectorAll("#list19 button").length===1')
  assert not p.locator('#featured19 a').count()
  p.locator('#featured19 button').last.click()
  p.reload()
  p.locator('#featured19 button[aria-pressed=true]').wait_for()
  p.locator('#state19').select_option('seen')
  assert p.locator('#list19 button').count()==1
  shot('seen')
  p.close()
