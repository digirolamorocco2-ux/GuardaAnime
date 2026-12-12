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
  p.set_default_timeout(30000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.goto(url,wait_until='domcontentloaded')
  p.locator('.playOfficial19[aria-label*=Plunderer]').click()
  print(p.url,errors,flush=True)
  assert 'QU6Ez3_2G6o' in p.locator('#screen28 iframe').get_attribute('src')
  assert p.evaluate("!document.querySelector('dialog[open]')&&document.documentElement.scrollWidth<=innerWidth")
  p.locator('#return28').click()
  p.locator('.playOfficial19').first.wait_for()
  p.goto(url+'guarda/?serie=hikari&ep=2',wait_until='domcontentloaded')
  assert not p.locator('iframe').count()
  assert p.locator('.entry28').count()==19
  p.locator('#play28').click()
  p.locator('#screen28 iframe').wait_for()
  assert not errors,errors
  print(w,'PASS',flush=True)
  p.close()
