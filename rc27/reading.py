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
 for w in [320,390,1280]:
  p=b.new_page(viewport=dict(width=w,height=820),has_touch=w<500)
  p.route('https://**',lambda route:route.abort())
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(40000)
  def width():
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(w,p.url,p.evaluate("document.documentElement.scrollWidth"))
  p.goto(url+'serie-locali/#leggi')
  p.locator('.filters27 select').select_option('nuovi')
  assert p.locator('.book27:visible').count()==4
  p.locator('.filters27 input').fill('25')
  assert p.locator('.book27:visible').count()==1
  p.locator('.book27:visible button').click()
  p.locator('.filters27 input').fill('')
  p.locator('.filters27 select').select_option('salvati')
  assert p.locator('.book27:visible').count()==1
  width()
  p.locator('.book27:visible a').click()
  p.locator('.strip27 select').select_option('9')
  p.wait_for_selector('#paper22 img[src="it-25-9.jpg"]')
  p.locator('.toolbar22 select').last.select_option('fr')
  p.wait_for_selector('#paper22 img[src="fr-25-9.jpg"]')
  p.get_by_role('button',name='Solo tavola').click()
  assert not p.locator('.toolbar22').is_visible()
  width()
  p.locator('#prev22').click()
  p.wait_for_selector('#paper22 img[src="fr-25-8.jpg"]')
  assert not p.locator('.toolbar22').is_visible()
  p.locator('#next22').click()
  p.wait_for_selector('#paper22 img[src="fr-25-9.jpg"]')
  p.keyboard.press('Escape')
  assert p.locator('.toolbar22').is_visible()
  p.locator('#next22').click()
  p.wait_for_selector('#paper22 img[src="fr-26-1.jpg"]')
  p.locator('#reader22>a').click()
  p.locator('.filters27').wait_for()
  assert p.locator('.filters27 select').input_value()=='salvati'
  p.goto(url+'profilo/')
  p.locator('.reading27 .resumeBook27').click()
  p.wait_for_selector('#paper22 img[src="fr-26-1.jpg"]')
  p.goto(url+'serie-locali/?ep=6')
  p.locator('.readTools27 a').click()
  p.locator('.chapter27').click()
  p.wait_for_selector('#paper22 img[lang=fr]')
  width()
  if w==390:
   for n in (21,22,23,24,25,26,27):
    for lang in ('it','fr','en','de','es','pt'):
     p.goto(url+f'serie-locali/?ep={n}&lang={lang}')
     p.wait_for_function("document.querySelector('#paper22 img[lang]')?.naturalWidth>0")
     assert p.locator('#paper22 img[lang]').get_attribute('lang')==lang
     width()
  assert not errors,errors[:5]
  print(w,'reading, chapters, languages, saved, index, motion comic PASS',flush=True)
  p.close()
