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
 b=pw.chromium.launch(executable_path=os.getenv('GA_CHROMIUM'),args=['--disable-gpu'])
 for w in [360,1250]:
  p=b.new_page(viewport=dict(width=w,height=650))
  p.set_default_timeout(25000)
  errors=[];index=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.on('request',lambda r:index.append(r.url) if 'index26-' in r.url else None)
  p.route('https://**',lambda route:route.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url,wait_until='domcontentloaded')
  c=p.locator('.playOfficial19[aria-label*=Plunderer]')
  c.scroll_into_view_if_needed()
  p.wait_for_timeout(1200)
  assert len(index)==0,index
  print(w,p.evaluate("[...document.querySelectorAll('#home-collections .collection-row')].map(e=>e.childElementCount)"),flush=True)
  c.click()
  p.locator('#return28').click()
  p.wait_for_url(url,wait_until="domcontentloaded")
  c.wait_for()
  p.wait_for_timeout(1600)
  print(w,'return',c.bounding_box(),errors[:3],flush=True)
  assert 0<=c.bounding_box()['y']<=650 and not index
  p.locator('#q').fill('Frieren')
  p.locator('#q').press('Enter')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
  print(w,p.locator('#dbStatus').inner_text(),len(index),p.locator('#grid .card').count(),flush=True)
  assert len(index)==1 and p.locator('#grid .card').count()>0
  assert p.evaluate("localCatalog.length>41500")
  assert not errors,errors[:3]
  p.close()
