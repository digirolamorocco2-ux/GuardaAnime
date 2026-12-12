from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,os
class Handler(SimpleHTTPRequestHandler):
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
  p.goto(url+'local-video/caminandes-1.html')
  v=p.locator('video')
  v.evaluate('(v)=>{v.muted=true;return v.play()}')
  slider=p.locator('.seek19 input')
  slider.wait_for()
  slider.fill('47')
  p.wait_for_function('document.querySelector("video").currentTime>=48')
  assert v.evaluate('v=>v.currentTime<52 && v.seekable.end(0)>48')
  assert not errors,errors
  print(w,'47s PASS',flush=True)
  p.close()
