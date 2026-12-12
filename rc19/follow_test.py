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
  p.goto(url+'local-video/episodi.html?serie=2224&tipo=link')
  p.locator('#featured19 h3').wait_for()
  def check(tag):
   p.evaluate('document.fonts.ready')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
   p.screenshot(path='/tmp/'+tag+str(w)+'.png')
   assert not errors,errors
  p.locator('#follow20').click()
  p.locator('#spoiler20').check()
  assert p.locator('#featured19 h3').inner_text()=='Episodio 1'
  assert p.locator('#list19 span').nth(1).inner_text()=='Episodio 2'
  p.locator('#featured19 button').last.click()
  assert 'ginnastica' in p.locator('#featured19 h3').inner_text()
  assert p.locator('#progress20').evaluate('n=>n.value')==1
  p.locator('#next20').click()
  assert p.locator('#featured19 h3').inner_text()=='Episodio 2'
  p.evaluate('scrollTo({top:0,behavior:"instant"})')
  check('track20-')
  p.goto(url+'profilo/')
  follow=p.locator('.profile19 .series20 .items20 a')
  follow.wait_for()
  assert '1 di 19' in follow.inner_text()
  check('follow20-')
  follow.click()
  p.locator('#featured19 h3').wait_for()
  assert p.locator('#featured19 h3').inner_text()=='Episodio 2'
  assert p.locator('#spoiler20').is_checked()
  assert 'prossimo' not in p.url
  p.goto(url)
  p.locator('#ga17home .series20 .items20 a').wait_for()
  p.locator('#ga17home .series20').evaluate('e=>e.scrollIntoView({behavior:"instant"})')
  check('home20-')
  p.locator('#ga17home .series20 .items20 a').click()
  p.locator('#featured19 h3').wait_for()
  p.locator('#follow20').click()
  p.goto(url+'profilo/')
  p.wait_for_selector('.profile19')
  assert not p.locator('.profile19 .series20').is_visible()
  assert not errors,errors
  print(w,'follow, profile, home, spoilers, next PASS',flush=True)
  p.close()
