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
 for w in [1280,390,320,768,1440]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.set_default_timeout(10000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url,wait_until='domcontentloaded')
  p.evaluate("document.fonts.ready")
  def check(name):
   p.screenshot(path='/tmp/'+name+str(w)+'.png')
   print(w,name,p.evaluate('document.documentElement.scrollWidth'),errors,flush=True)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
  check('show')
  for title in ['Pepper & Carrot','Caminandes','Morevna']:
   p.locator('.arrows18 button').last.click()
   assert p.locator('#name18').inner_text()==title
   p.wait_for_function('document.querySelector("#cover18").naturalWidth>0')
  p.locator('#watch18').click()
  assert p.locator('video').count()==1
  check('watch')
  p.locator('nav a[href="./catalogo.html"]').click()
  check('videos')
  p.close()
