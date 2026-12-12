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
 for w in [int(os.environ["WIDTH"])]:
  p=b.new_page(viewport=dict(width=w,height=844),has_touch=w<500)
  p.set_default_timeout(8500)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url,wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=35000)
  print(w,p.locator('#dbStatus').inner_text(),errors,flush=True)
  p.screenshot(path='/tmp/home%d.png'%w)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert p.locator('.film17:visible').count()==20
  p.locator('.ga17 .tools select').select_option('3d')
  assert p.locator('.film17:visible').count()==14
  p.locator('.guide17 select').select_option('52991')
  p.locator('.guide17 button').click()
  p.locator('.rc15-episodes article').first.wait_for()
  p.get_by_text('Mostra altri episodi').click()
  assert p.locator('.rc15-episodes article').count()==28
  p.locator('.rc15-episodes input').fill('magic')
  assert p.locator('.rc15-episodes article').count()>0
  p.keyboard.press('Escape')
  p.locator('.guide17 select').select_option('21')
  p.locator('.guide17 button').click()
  p.locator('.rc15-episodes select').select_option('official')
  assert p.locator('.rc15-episodes article a').count()==4
  p.locator('#detailBack').click()
  p.locator('nav [data-view="search"]').click()
  assert p.locator('.ga17').is_hidden()
  p.locator('nav [data-view="top"]').first.click()
  p.locator('.ga17 .line a').click()
  assert p.locator('.film17').count()==20
  visited=set()
  for i in range(20):
   card=p.locator('.film17 a').nth(i)
   href=card.get_attribute('href')
   assert href not in visited,href
   visited.add(href)
   print(w,href,flush=True)
   p.goto(url+'local-video/'+href[2:])
   p.locator('video').evaluate('v=>{v.muted=true;return v.play()}')
   p.wait_for_function("document.querySelector('video').currentTime>2.1")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   p.evaluate('document.querySelector("video").pause()')
   p.goto(url+'local-video/catalogo.html')
   p.locator('.ga17 .tools select').select_option('resume')
   assert p.locator('.film17:visible').count()==1
   p.locator('.film17:visible a').click()
   p.get_by_text('Ricomincia da capo').wait_for()
   p.wait_for_function('document.querySelector("video").currentTime>=2')
   p.get_by_text('Ricomincia da capo').click()
   p.goto(url+'local-video/catalogo.html')
  assert not errors,errors
  print(w,'PASS',flush=True)
  p.close()
