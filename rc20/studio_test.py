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
  p.set_default_timeout(25000)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.route('https://**',lambda r:r.abort())
  p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
  p.goto(url)
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('salvato nel browser')",timeout=60000)
  p.keyboard.press('/')
  assert p.locator('#q').evaluate('e=>document.activeElement===e')
  p.locator('.recentSearch20 button').first.click()
  p.wait_for_function("document.querySelector('#grid .open')?.textContent.includes('Frieren')")
  p.locator('#clear19').click()
  assert 'Frieren' in p.locator('.recentSearch20').inner_text()
  p.locator('.recentSearch20 button').first.click()
  p.locator('#grid .card .open').first.click()
  p.wait_for_selector('.detailNav20')
  assert p.locator('.detailNav20 span').inner_text().startswith('1 /')
  p.locator('.detailNav20 button').nth(2).click()
  assert p.locator('.detailNav20 span').inner_text().startswith('2 /')
  p.locator('.detailNav20 button').last.click()
  assert p.evaluate("Object.keys(JSON.parse(localStorage.getItem('ga-favorites'))).length")==1
  p.locator('#detailBack').click()
  p.wait_for_function('document.activeElement.classList.contains("open")')
  assert p.locator('#q').input_value()=='Frieren'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.evaluate("window.originalSet=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw Error('quota')};void 0")
  p.locator('#grid .fav').first.click()
  p.locator('#saveWarning20').wait_for()
  assert p.locator('#grid .fav').first.get_attribute('aria-pressed')=='false'
  p.evaluate("Storage.prototype.setItem=window.originalSet;void 0")
  p.locator('#dbImport').set_input_files({'name':'test.json','mimeType':'application/json','buffer':b'{"data":[{"title":"Test","sources":[]},{}]}'})
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('annullata')")
  assert p.evaluate("localCatalog.length")>=41546
  p.reload()
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
  assert p.evaluate('localCatalog.length')>=41546
  assert not errors,errors
  print(w,'search, navigation, favorites, invalid catalog, reload PASS',flush=True)
  p.close()
