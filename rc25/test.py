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
  p.set_default_timeout(40000)
  p.goto(url+'local-video/catalogo.html')
  assert p.locator('.fresh25 a').count()==4
  p.locator('.ga17 .tools select').select_option('vfx')
  assert p.locator('.film17:visible').count()==1
  p.locator('.film17:visible a').click()
  assert 'Tears of Steel' in p.locator('h1').text_content()
  assert 'CC BY 3.0' in p.locator('body').inner_text()
  p.locator('video').evaluate('v=>{v.muted=true;return v.play()}')
  p.wait_for_function('document.querySelector("video").currentTime>1.5')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print(w,'video PASS',flush=True)
  p.goto(url+'local-video/catalogo.html')
  p.locator('.fresh25').scroll_into_view_if_needed()
  p.screenshot(path='/tmp/chapters25-'+str(w)+'.png')
  p.locator('.fresh25 a').last.click()
  p.wait_for_function("document.querySelector('#paper22 img[lang=it]')?.naturalWidth>0")
  assert 'ep=20' in p.url
  for key,ep,slug in [(38000,26,'new-mission'),(44511,12,'katana-vs-chainsaw'),(40748,24,'accomplices'),(50265,9,'show-off-how-in-love-you-are'),(50265,12,'penguin-park')]:
   p.goto(url+f'local-video/episodi.html?serie={key}&tipo=link&ep={ep}')
   p.wait_for_selector('#featured19 .controls19 a')
   assert slug in p.locator('#featured19 .controls19 a').get_attribute('href')
   assert ('26 link' if key==38000 else '24 link' if key==40748 else '12 link') in p.locator('#subtitle19').inner_text()
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  print(w,'chapters and links PASS',flush=True)
  p.close()
