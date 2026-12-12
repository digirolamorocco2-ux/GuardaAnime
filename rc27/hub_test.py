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
 b=pw.chromium.launch(executable_path=os.getenv('GA_CHROMIUM'),args=['--disable-gpu'])
 for w,h in [(320,660),(390,844),(844,390),(1250,650),(1440,900)]:
  p=b.new_page(viewport=dict(width=w,height=h))
  p.set_default_timeout(12000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.route('https://**',lambda route:route.abort())
  p.goto(url+'guarda/')
  assert p.locator('.tile28:visible').count()==3
  assert p.locator('.guide283:visible').count()==8
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  p.screenshot(path=os.environ.get('GA_SCREENSHOTS','/tmp')+'/hub%d.png'%w)
  p.locator('#service283').select_option('Crunchyroll')
  p.locator('#find283').fill('friéren')
  assert p.locator('.guide283:visible').count()==1 and p.locator('.tile28:visible').count()==0
  p.reload()
  assert p.locator('.guide283:visible').count()==1
  p.locator('.guide283:visible').click()
  p.locator('#featured19 h3').wait_for()
  assert '52991' in p.url
  p.goto(url+'guarda/')
  p.locator('#find283').fill('Plund')
  p.locator('.tile28:visible').click()
  p.locator('#return28').click()
  p.wait_for_url('**/guarda/?q=Plund')
  assert p.locator('#find283').input_value()=='Plund'
  p.evaluate("""()=>{gaStore27.setItem('ga.lang21','"fr"');gaStore27.setItem('ga.hideTitles20','true')}""")
  p.goto(url+'guarda/?serie=hikari&ep=1&player=1')
  assert not p.locator('iframe').count()
  assert 'ginnastica' not in p.locator('#subtitle28').inner_text()
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  p.locator('#play28').click()
  assert 'cc_lang_pref=fr' in p.locator('iframe').get_attribute('src')
  assert p.locator('iframe').bounding_box()['height']>=200
  if w==844:
   box=p.locator('iframe').bounding_box()
   assert box['y']>=-1 and box['y']+box['height']<=h+1,box
  assert 'youtube.com/watch?v=' in p.locator('#open28').get_attribute('href')
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
  p.locator('#stop284').click()
  assert not p.locator('iframe').count()
  assert p.evaluate("document.activeElement===document.querySelector('#play28')")
  p.locator('#play28').click()
  assert p.locator('iframe').count()==1
  p.get_by_text('Successivo →').click()
  assert 'ep=2' in p.url and not p.locator('iframe').count()
  assert not errors,errors[:4]
  print(w,'PASS',flush=True)
  p.close()
