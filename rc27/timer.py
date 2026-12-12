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
 import time
 # Wall-clock check, no mocked clock or modification of the lease.
 cases=[]
 for minutes in (5,15,30):
  p=b.new_page(viewport=dict(width=390,height=844))
  p.route('https://**',lambda route:route.abort())
  p.goto(url+'serie-locali/',wait_until='domcontentloaded')
  with p.expect_navigation(wait_until='domcontentloaded'):
   p.evaluate('n=>{session27.configure("", "651892",n)}',minutes)
  p.locator('.books22').wait_for()
  assert p.evaluate("session27.minutes()") == minutes
  started=p.evaluate("JSON.parse(sessionStorage.getItem('ga27.open')).at")
  cases.append((minutes,p,started))
  print('Started',minutes,started,flush=True)
 for minutes,p,started in cases:
  left=minutes*60+started/1000-time.time()
  if left>10:time.sleep(left-10)
  assert not p.locator('.gate27').is_visible()
  p.locator('.gate27').wait_for(timeout=30000)
  elapsed=time.time()-started/1000
  assert minutes*60<=elapsed<minutes*60+15,elapsed
  print('PASS',minutes,round(elapsed,2),flush=True)
  p.close()
