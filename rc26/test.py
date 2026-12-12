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
 p=b.new_page(viewport=dict(width=390,height=880),has_touch=True)
 errors=[]
 requests=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.on('request',lambda r:requests.append(r.url) if '/index26-' in r.url else None)
 p.route('https://**',lambda route:route.abort())
 p.set_default_timeout(60000)
 p.goto(url+'anime/',wait_until='domcontentloaded')
 p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('salvato nel browser')")
 p.wait_for_function("searchIndex?.length>=41540 && !work26")
 assert len(requests)==1,requests
 print('idle index',p.evaluate('searchIndex.length'),flush=True)
 assert p.evaluate("localSearch('Naruto').length===49")
 assert p.evaluate("localSearch('frieern').length===10")
 p.reload(wait_until='domcontentloaded')
 p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')")
 assert len(requests)==1,requests
 print('reload without second catalog download PASS',flush=True)
 p.locator('#q').fill('Denji')
 p.locator('#q').press('Enter')
 p.wait_for_function("document.querySelector('#grid .open')?.textContent.includes('Chainsaw Man')")
 p.locator('#grid .open').first.click()
 assert '12 episodi con link' in p.locator('.watch24').inner_text()
 for ep in range(17,21):
  p.goto(url+f'serie-locali/?ep={ep}&lang=it')
  for lang in ['it','en','fr','pt','es','de']:
   p.locator('.toolbar22 select').last.select_option(lang)
   p.wait_for_function(f"document.querySelector('#paper22 img[lang={lang}]')?.naturalWidth>0")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert f'{lang}-{ep}-' in p.locator('#paper22 img[lang]').first.get_attribute('src')
  print(ep,'six translations PASS',flush=True)
 assert not errors,errors
 p.close()
