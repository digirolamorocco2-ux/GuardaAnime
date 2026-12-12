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
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url+'local-video/catalogo.html')
  p.locator('[data-slug="spring"] .bookmark19').click()
  p.locator('[data-value="saved"]').click()
  assert p.locator('.film17:visible').count()==1
  p.reload()
  assert p.locator('.film17:visible').count()==1
  p.locator('.film17:visible a').click()
  p.locator('video').evaluate('(v)=>{v.muted=true;return v.play()}')
  p.locator('[data-go="10"]').click()
  p.wait_for_function('document.querySelector("video").currentTime>10')
  p.locator('[data-go="-10"]').click()
  assert p.locator('video').evaluate('v=>v.currentTime')<6
  p.locator('.controlsPlayer19 select').select_option('1.5')
  assert p.locator('video').evaluate('v=>v.playbackRate')==1.5
  p.locator('.wide19').click()
  p.keyboard.press('Escape')
  assert not p.locator('body.cinema19').count()
  p.goto(url+'profilo/')
  p.locator('input[name=name]').fill('Prova Locale')
  p.locator('input[value=pepper]').check()
  p.locator('.settings19 button').click()
  p.reload()
  assert p.locator('.circle19').inner_text()=='PL'
  assert p.locator('input[value=pepper]').is_checked()
  p.screenshot(path='/tmp/profile19-'+str(w)+'.png')
  p.goto(url)
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=55000)
  p.locator('#home-collections').evaluate('e=>e.scrollIntoView({behavior:"instant"})')
  p.wait_for_timeout(300)
  p.screenshot(path='/tmp/cards19-'+str(w)+'.png')
  assert not errors,errors
  print(w,'player, list, profile PASS',flush=True)
  p.close()
