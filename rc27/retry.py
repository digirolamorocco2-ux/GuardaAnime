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
  p.route('https://**',lambda route:route.abort())
  p.set_default_timeout(40000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.goto(url+'serie-locali/')
  p.evaluate("gaStore27.setItem('ga.video.caminandes-1',JSON.stringify({time:24,duration:90,at:Date.now()}))")
  video='**/caminandes-1.webm'
  p.route(video,lambda route:route.abort())
  p.goto(url+'local-video/caminandes-1.html',wait_until='domcontentloaded')
  p.locator('#player-message').wait_for()
  p.unroute(video)
  p.locator('video').evaluate('v=>v.muted=true')
  p.get_by_role('button',name='Riprova',exact=True).click()
  p.wait_for_function("document.querySelector('video').currentTime>24.5")
  assert p.locator('#player-message').is_hidden()
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors[:5]
  print(w,'video after network failure and resume PASS',flush=True)
  p.close()
