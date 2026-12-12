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
 for w in [390,1280]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  for path,kind in [('cinema','movie'),('serie-tv','tv'),('anime',''),('profilo',None)]:
   p.goto(url+path+'/',wait_until='domcontentloaded')
   p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=55000)
   if kind is not None:
    assert p.locator('#type').input_value()==kind
    assert p.locator('#grid .card').count()==24
    assert p.locator('#browseView').is_visible()
   else:assert p.locator('.stats19').is_visible()
   p.screenshot(path='/tmp/'+path+str(w)+'.png')
   p.locator('.all19').click()
   p.locator('#nav19').wait_for()
   p.screenshot(path='/tmp/map'+str(w)+'.png')
   p.keyboard.press('Escape')
   p.wait_for_function("document.querySelector('.all19').getAttribute('aria-expanded')==='false'")
   assert p.locator('#nav19').is_hidden() and p.locator('.all19').get_attribute('aria-expanded')=='false'
   p.locator('.brand18').click()
   assert p.locator('.rc14-section:visible').count()==0
   p.go_back()
   p.wait_for_function("!location.pathname.endsWith('/')")
   if kind is not None:assert p.locator('#type').input_value()==kind
   assert not errors,errors
   print(w,path,'PASS',flush=True)
  p.close()
