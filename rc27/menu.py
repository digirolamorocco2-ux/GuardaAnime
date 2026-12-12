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
 for w in [320,390,1250]:
  p=b.new_page(viewport=dict(width=w,height=650))
  p.set_default_timeout(12000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.route('https://**',lambda route:route.abort())
  p.goto(url+'profilo/',wait_until='domcontentloaded')
  p.locator('.all19').click()
  p.locator('#nav19 a').first.wait_for()
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth&&!document.querySelector('dialog[open]')&&document.activeElement===document.querySelector('#nav19 a')")
  assert p.locator('#nav19 a[aria-current=page]').inner_text()=='Profilo'
  p.screenshot(path=os.environ.get('GA_SCREENSHOTS','/tmp')+'/menu%d.png'%w)
  p.keyboard.press('Escape')
  assert p.evaluate("document.activeElement===document.querySelector('.all19')&&document.querySelector('#nav19').hidden")
  p.locator('.all19').click()
  p.locator('#nav19 a[href="/guarda/"]').click()
  p.locator('.tile28').first.wait_for()
  assert not errors,errors[:3]
  print(w,'Menu PASS',flush=True)
  p.close()
