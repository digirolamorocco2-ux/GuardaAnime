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
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url,wait_until='domcontentloaded')
  p.locator('#ga17home .films[role=region]').wait_for()
  p.evaluate('document.fonts.ready')
  p.locator('#ga17home .ga17').evaluate('e=>e.scrollIntoView({behavior:"instant"})')
  p.wait_for_timeout(200)
  p.screenshot(path='/tmp/film20-'+str(w)+'.png')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert p.locator('.film17:visible').count()==19
  assert p.locator('.film17 b:visible').count()==19
  assert p.locator('.ga17 .tools select').evaluate('e=>e.clientWidth>=115')
  assert p.evaluate("[...document.querySelectorAll('.film17 a')].every(a=>a.scrollWidth<=a.clientWidth+1&&a.scrollHeight<=a.clientHeight+1)")
  p.locator('.film17 .bookmark19').first.click()
  p.locator('.ga17 .tools select').select_option('saved')
  assert p.locator('.film17:visible').count()==1
  p.locator('.ga17 .tools select').select_option('')
  p.locator('.ga17 input').fill('caminandes')
  assert p.locator('.film17:visible').count()==3
  p.locator('.film17:visible a').first.click()
  p.locator('video').wait_for()
  assert not errors,errors
  print(w,'cards PASS',flush=True)
  p.close()
