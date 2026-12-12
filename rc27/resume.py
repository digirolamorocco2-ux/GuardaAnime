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
  p=b.new_page(viewport=dict(width=w,height=760))
  p.set_default_timeout(12000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.route('https://**',lambda route:route.abort())
  p.goto(url+'profilo/',wait_until='domcontentloaded')
  p.evaluate("""()=>{gaStore27.setItem('ga.video.bunny',JSON.stringify({time:24,duration:596,at:1}));gaStore27.setItem('ga.watch.spring','1')}""")
  p.reload(wait_until='domcontentloaded')
  p.locator('.toggle281').first.wait_for()
  assert p.locator('.head281').count()==2
  p.locator('.recent19').scroll_into_view_if_needed()
  p.screenshot(path=os.environ.get('GA_SCREENSHOTS','/tmp')+'/recent%d.png'%w)
  p.locator('.toggle281').first.click()
  assert p.locator('.head281').count()==1
  assert p.evaluate("JSON.parse(gaStore27.getItem('ga.video.bunny')).time===24")
  p.goto(url+'local-video/catalogo.html?tipo=resume')
  assert p.locator('.films [data-slug=bunny]:visible').count()==0
  p.goto(url+'profilo/')
  p.locator('.hidden281 summary').click()
  p.locator('.toggle281').first.click()
  assert p.locator('.head281').count()==2
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors[:3]
  print(w,'Resume PASS',flush=True)
  p.close()
