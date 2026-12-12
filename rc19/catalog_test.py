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
 for w in [390,1280,320,768,1440,960]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.set_default_timeout(12000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url+'local-video/catalogo.html')
  p.locator('#time19').select_option('180')
  p.locator('#mood19').select_option('Risate')
  p.locator('.order20 select').select_option('short')
  cards=p.locator('.film17:visible')
  assert cards.count()==4
  assert cards.first.get_attribute('data-slug')=='dweebs'
  p.screenshot(path='/tmp/catalog20-'+str(w)+'.png')
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert p.locator('.order20 select').evaluate("e=>e===document.elementFromPoint(e.getBoundingClientRect().x+10,e.getBoundingClientRect().y+10)")
  cards.first.locator('a').click()
  p.locator('.pager19 a[href*="catalogo"]').click()
  p.locator(".order20 select").wait_for()
  assert cards.count()==4
  assert p.locator('.order20 select').input_value()=='short'
  p.locator('#mood19').select_option('Incanto')
  assert cards.count()==0
  p.locator('.empty19').click()
  assert cards.count()==21
  assert p.locator('#time19').input_value()=='999'
  p.goto(url+'local-video/episodi.html?serie=2224&tipo=link')
  p.locator('#featured19 h3').wait_for()
  assert not p.locator('iframe').count()
  p.evaluate("""localStorage.setItem('ga.lang21', JSON.stringify('fr'))""")
  p.locator('.embed20 button').click()
  assert 'cc_lang_pref=fr' in p.locator('iframe').get_attribute('src')
  assert 'youtube-nocookie.com/embed/wcJaSiAeV1k' in p.locator('iframe').get_attribute('src')
  p.locator('.controls19 button').nth(1).click()
  assert not p.locator('iframe').count()
  p.locator('.embed20 button').click()
  assert 'vybCAhEra3s' in p.locator('iframe').get_attribute('src')
  p.locator('.embed20 button').click()
  assert not p.locator('iframe').count()
  assert not errors,errors
  print(w,'catalog, embed PASS',flush=True)
  p.close()
