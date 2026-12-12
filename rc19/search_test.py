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
  p.goto(url+'anime/',wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=55000)
  assert p.locator('#filterPanel19').is_hidden()
  p.locator('#q').fill('Frieren')
  p.locator('.suggest-item').first.wait_for()
  p.screenshot(path='/tmp/q19-'+str(w)+'.png')
  p.locator('.suggest-item').first.click()
  print(w,p.locator('#grid .open').first.inner_text(),errors,flush=True)
  assert p.locator('#grid .episodeLink19').count()>=1
  p.locator('#clear19').click()
  p.locator('#toggle19').click()
  p.locator('#genre').select_option('24')
  p.locator('#type').select_option('movie')
  p.locator('#minimum').select_option('7')
  assert p.locator('#activeFilters button').count()==3
  assert p.locator('#grid .card').count()>0
  p.screenshot(path='/tmp/filter'+str(w)+'.png')
  p.locator('#apply').click()
  assert p.locator('#filterPanel19').is_hidden()
  p.locator('#clearFilters').click()
  p.locator('#q').fill('caminandes')
  p.locator('#q').press('Enter')
  assert p.locator('.results19 a').count()==3
  p.locator('.results19 a').first.click()
  p.locator('video').wait_for()
  assert not errors,errors
  print(w,'search PASS',flush=True)
  p.close()
