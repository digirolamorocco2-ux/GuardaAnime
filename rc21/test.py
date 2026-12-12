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
  p.goto(url+'local-video/namakura-gatana.html')
  v=p.locator('video')
  assert p.locator('track').count()==6
  p.locator('#lang21').select_option('en')
  v.evaluate('(v)=>{v.muted=true;return v.play()}')
  p.locator('[data-at="48"]').click()
  p.wait_for_function("document.querySelector('video').textTracks[1].activeCues?.[0]?.text.includes('shop')")
  v.evaluate("v=>v.pause()")
  p.screenshot(path='/tmp/namakura-gatananew'+str(w)+'.png')
  assert 'namakura-gatana' in p.locator('.share21 a').last.get_attribute('href')
  p.goto(url+'local-video/caminandes-1.html')
  assert p.locator('#lang21').input_value()=='en'
  p.goto(url+'local-video/catalogo.html')
  p.locator('.night21 summary').click()
  p.locator('.plan21 button').click()
  assert p.locator('.queue21 a').count()
  p.locator('.ga17 .tools select').select_option('new21')
  assert p.locator('.film17:visible').count()==7
  p.goto(url+'profilo/')
  p.locator('.langpref21 select').select_option('es')
  p.locator('.avatars21 span').nth(1).click()
  p.locator('.settings19 button').click()
  p.reload()
  assert p.locator('.langpref21 select').input_value()=='es'
  assert p.locator('.circle19').inner_text()=='★'
  with p.expect_download() as dl:p.locator('a.export21[download], a.export21').first.click()
  assert dl.value.suggested_filename.endswith('.json')
  assert not errors,errors
  print(w,'PASS',flush=True)
  p.close()
