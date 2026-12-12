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
  p.set_default_timeout(25000)
  p.goto(url+'local-video/catalogo.html')
  assert p.locator('.film17').count()==21
  p.locator('.quick23 button').first.click()
  assert p.locator('.film17:visible').count()==8
  p.locator('.film17[data-slug=singularity] a').click()
  p.locator('video').evaluate('v=>{v.muted=true;return v.play()}')
  p.wait_for_function("document.querySelector('video').currentTime>1.3")
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.goto(url+'serie-locali/?ep=9&lang=pt')
  p.wait_for_function("document.querySelector('img[lang=pt]')?.naturalWidth>0")
  p.goto(url+'local-video/episodi.html?serie=52991&tipo=link')
  p.locator('#featured19 .provider23').wait_for()
  assert p.locator('#series19 button').count()==9
  for i in [52991,44511,40748,20,31964,50265,38000]:
   p.locator('#series19 [data-id="'+str(i)+'"]').click()
   p.wait_for_function("id=>new URLSearchParams(location.search).get('serie')===id && !!document.querySelector('#featured19 .provider23')",arg=str(i))
   assert 'crunchyroll.com/it/watch/' in p.locator('#featured19 .controls19 a').get_attribute('href')
  assert not errors,errors
  print(w,'video, reader, seven external links PASS',flush=True)
  p.close()
