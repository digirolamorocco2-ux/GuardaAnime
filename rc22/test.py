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
  p.set_default_timeout(30000)
  p.goto(url+'serie-locali/')
  assert p.locator('.books22 a').count()==27
  assert p.locator('#shows22 a').count()==5
  p.screenshot(path='/tmp/series'+str(w)+'.png')
  p.locator('.books22 a').first.click()
  p.locator('#paper22 img[lang]').wait_for()
  assert p.locator('.toolbar22 select').last.locator('option').count()==6
  p.locator('.toolbar22 select').last.select_option('es')
  p.wait_for_selector('#paper22 img[lang=es]')
  p.locator('#next22').click()
  p.wait_for_function("document.querySelector('#paper22 img[lang=es]')?.naturalWidth>0 && localStorage.getItem('ga.page22.1')==='2'")
  p.locator('#zoom22').click()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.goto(url+'serie-locali/')
  p.locator('#continue22').click()
  p.wait_for_selector('#paper22 img[src="es-1-2.jpg"]')
  p.goto(url+'local-video/catalogo.html?tipo=multi22')
  assert p.locator('.film17:visible').count()==5
  p.locator('.ga17 .tools select').select_option('japan22')
  assert p.locator('.film17:visible').count()==2
  p.locator('.film17:visible a').first.click()
  p.locator('#lang21').select_option('fr')
  p.wait_for_function("document.querySelector('track[srclang=fr]').readyState===2")
  p.goto(url+'local-video/cosmos.html?t=50')
  p.locator('video').evaluate('v=>{v.muted=true;return v.play()}')
  p.wait_for_function("document.querySelector('video').currentTime>50")
  assert p.locator('.warning22').is_visible()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.goto(url+'profilo/')
  field=p.locator('.export21 input[type=file][accept=".json,application/json"]')
  field.set_input_files(dict(name='example.json',mimeType='application/json',buffer=b'{"version":1,"films":{"singularity":{"saved":1}},"series":{}}'))
  p.get_by_text('Unisci progressi').click()
  p.wait_for_function("localStorage.getItem('ga.watch.singularity')==='1'")
  assert not errors,errors
  print(w,'series, languages, filters, scene, video, profile PASS',flush=True)
  p.close()
