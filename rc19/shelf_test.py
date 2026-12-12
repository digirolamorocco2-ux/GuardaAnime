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
 for w in [320,390,768,1280,1440]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url)
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=55000)
  cards=p.locator('.playOfficial19')
  assert cards.count()==3
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('.official19 .card')].every(c=>c.getBoundingClientRect().right<=innerWidth && c.scrollWidth<=c.clientWidth+1)")
  row=p.locator('.shelf19 .collection-row').first
  row.evaluate('e=>e.scrollBy({left:600,behavior:"instant"})')
  p.wait_for_function("document.querySelector('.shelf19 .collection-row').scrollLeft>0")
  for i,vid in [('Plunderer','QU6Ez3_2G6o'),('Fire','v0uLPa_yPL8')]:
   p.locator(f'.playOfficial19[aria-label*={i}]').click()
   p.wait_for_selector('#screen28 iframe')
   assert vid in p.locator('#screen28 iframe').get_attribute('src')
   p.locator('#return28').click();cards.first.wait_for()
  p.locator('.playOfficial19[aria-label*=Hikari]').click()
  p.wait_for_selector('#featured19 h3')
  assert p.locator('#list19 button').count()==19
  assert not errors,errors
  print(w,'shelves PASS',flush=True)
  p.close()
