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
 for w in [390]:
  p=b.new_context(viewport=dict(width=w,height=880),has_touch=w<500).new_page()
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url)
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('salvato nel browser')",timeout=60000)
  other=p.context.new_page()
  other.route('https://**',lambda r:r.abort())
  other.goto(url)
  other.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
  def favorite(page,idx):return page.locator('.official19 .fav').nth(idx)
  favorite(p,0).click()
  other.wait_for_function("document.querySelector('.official19 .fav').getAttribute('aria-pressed')==='true'")
  favorite(other,1).click()
  p.wait_for_function("document.querySelectorAll('.official19 .fav[aria-pressed=true]').length===2")
  assert p.evaluate("Object.keys(JSON.parse(localStorage.getItem('ga-favorites'))).length")==2
  favorite(other,0).click()
  p.wait_for_function("document.querySelectorAll('.official19 .fav[aria-pressed=true]').length===1")
  assert favorite(p,1).get_attribute('aria-pressed')=='true'
  assert not errors,errors
  print('two tabs PASS',flush=True)
  b.close()
