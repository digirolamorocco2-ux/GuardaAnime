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
  p.set_default_timeout(65000)
  p.on('pageerror',lambda e:print(e,flush=True))
  p.goto(url+'anime/',wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=90000)
  p.locator('#q').fill('Frieren');p.locator('#q').press('Enter')
  p.wait_for_function("document.querySelector('#grid .open')?.textContent.includes('Frieren')")
  print(w,p.locator('#grid .open').all_inner_texts()[:4],flush=True)
  p.screenshot(path='/tmp/catalog24-'+str(w)+'.png')
  p.locator('#grid .open').first.click()
  p.locator('.sheet24 .near24').first.wait_for()
  facts=p.locator('.facts24').inner_text()
  print(w,facts.replace('\n',' '),flush=True)
  assert all(t in facts for t in ['Madhouse','24 min','11 h 12 min','28'])
  assert p.locator('.sheet24 .people24 a').count()==4
  assert p.locator('.provider24').count()==3
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  p.screenshot(path='/tmp/sheet24-'+str(w)+'.png')
  p.wait_for_function("document.querySelectorAll('.rc15-episodes article a').length===20")
  p.locator('.rc15-episodes button').last.click()
  assert p.locator('.rc15-episodes article a').count()==28
  p.locator('#detailBack').click()
  p.locator('#q').fill('Satoru Gojo');p.locator('#q').press('Enter')
  p.wait_for_function("document.querySelector('#grid .open')?.textContent.includes('Jujutsu Kaisen')")
  p.locator('#clear19').click()
  p.locator('#toggle19').click()
  p.locator('#provider24').select_option('platforms')
  print(w,'providers',p.evaluate('filteredLocal().length'),flush=True)
  assert p.evaluate('filteredLocal().length')==53
  p.locator('#length24').select_option('long')
  assert p.evaluate('filteredLocal().every(a=>a.sec24>1800) && filteredLocal().length>0')
  assert p.locator('#activeFilters button').count()==2
  p.screenshot(path='/tmp/newfilter24-'+str(w)+'.png')
  p.locator('#apply').click();p.locator('#clearFilters').click()
  assert p.locator('#provider24').input_value()==p.locator('#length24').input_value()==''
  p.goto(url+'local-video/episodi.html?serie=52991&tipo=link&ep=22')
  p.wait_for_selector('#featured19 .controls19 a')
  assert 'future-enemies' in p.locator('#featured19 .controls19 a').get_attribute('href')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for n,lang in [(10,'de'),(11,'fr'),(12,'it'),(13,'pt'),(14,'es'),(15,'en'),(16,'it')]:
   p.goto(url+f'serie-locali/?ep={n}&lang={lang}')
   p.wait_for_function(f"document.querySelector('#paper22 img[lang={lang}]')?.naturalWidth>0")
  p.goto(url+'?catalogo=1&q=Satoru%20Gojo',wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=90000)
  print(w,p.locator('#q').input_value(),p.locator('#grid .open').all_inner_texts()[:3],errors,flush=True)
  assert 'Jujutsu Kaisen' in p.locator('#grid .open').first.inner_text()
  p.locator('#grid .open').first.click()
  p.locator('.sheet24 .main24').click()
  p.wait_for_selector('#featured19 .controls19 a')
  p.get_by_role('button',name='Segna come visto',exact=True).first.click()
  p.locator('#featured19 .controls19 button').nth(1).click()
  p.wait_for_function("localStorage.getItem('ga.cursor.40748')==='2'")
  p.go_back(wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=90000)
  assert p.locator("#q").input_value()=="Satoru Gojo"
  if not p.locator(".sheet24").is_visible():p.locator("#grid .open").filter(has_text="Jujutsu Kaisen").first.click()
  print(w,p.locator('.seen24').inner_text(),flush=True)
  assert '1 episodio visto' in p.locator('.seen24').inner_text()
  p.locator('.seen24 a').click()
  p.wait_for_function("document.querySelector('#featured19 small')?.textContent.includes('EPISODIO 2 ')")
  print(w,'saved progress and linked character PASS',errors,flush=True)
  assert not errors,errors
  print(w,'detail, search, filters, episodes, reader PASS',flush=True)
  p.close()
