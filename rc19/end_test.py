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
  p.goto(url+'local-video/caminandes-1.html')
  video=p.locator('video')
  video.evaluate('(v)=>{v.muted=true;return v.play()}')
  p.locator('.save20').click()
  assert p.evaluate("localStorage.getItem('ga.watch.caminandes-1')")=='1'
  p.locator('h1').click()
  p.keyboard.press('m')
  assert video.evaluate('v=>!v.muted')
  p.keyboard.press('m')
  p.keyboard.press('k')
  assert video.evaluate('v=>v.paused')
  p.keyboard.press('l')
  assert video.evaluate('v=>v.currentTime>=10')
  p.keyboard.press('j')
  assert video.evaluate('v=>v.currentTime<5')
  p.keyboard.press('k')
  assert not video.evaluate('v=>v.paused')
  p.wait_for_selector('.remaining20')
  p.screenshot(path='/tmp/watch20-'+str(w)+'.png')
  video.evaluate('v=>v.currentTime=v.duration-.4')
  p.wait_for_selector('.after20:not([hidden])')
  assert 'caminandes-2.html' in p.locator('.after20 a').get_attribute('href')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.screenshot(path='/tmp/end20-'+str(w)+'.png')
  p.locator('.after20 button').click()
  p.wait_for_function('document.querySelector("video").currentTime<4')
  assert p.locator('.after20').is_hidden()
  assert not errors,errors
  print(w,'save, controls, recommendation, replay PASS',flush=True)
  p.close()
