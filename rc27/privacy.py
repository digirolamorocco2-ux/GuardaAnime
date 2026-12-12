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
 import time
 for w in (360,1280):
  c=b.new_context(viewport=dict(width=w,height=810))
  c.route('https://**',lambda r:r.abort())
  errors=[]
  def tab(path):
   x=c.new_page()
   x.on('pageerror',lambda e:errors.append(str(e)))
   x.set_default_timeout(12000)
   x.goto(url+path,wait_until='domcontentloaded')
   return x
  def click(x,name):x.get_by_role('button',name=name,exact=True).click()
  def values(x,*args):
   for j,v in enumerate(args):x.locator('.form27 input').nth(j).fill(v)
  p=tab('profilo/')
  p.evaluate("gaStore27.setItem('ga.watch.bunny','1')")
  click(p,'Attiva PIN');pin='972631';values(p,pin,pin);click(p,'Salva PIN')
  p.locator('.lock27').wait_for()
  q=tab('serie-locali/')
  q.locator('.gate27').wait_for()
  values(q,pin);click(q,'Apri profilo')
  q.locator('.lock27').wait_for()
  assert q.evaluate("gaStore27.getItem('ga.watch.bunny')==='1'")
  click(q,'Blocca')
  for x in (p,q):
   x.locator('.gate27').wait_for()
   assert x.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print(w,'all tabs locked PASS',flush=True)
  for n in range(5):
   values(p,'555555');click(p,'Apri profilo')
   p.locator('.form27 button.primary27:enabled').wait_for()
   if n<4:assert 'PIN errato' in p.locator('.error27').inner_text()
  assert 'Troppi tentativi' in p.locator('.error27').inner_text()
  values(q,pin);click(q,'Apri profilo')
  q.locator('.error27').filter(has_text='Attendi').wait_for()
  print(w,'cooldown shared PASS',flush=True)
  click(p,'＋ Crea profilo')
  p.locator('dialog input').fill('Nami')
  click(p,'Crea e apri');p.locator('.night27').wait_for()
  name=p.evaluate('session27.active')
  assert name not in ('main','guest')
  p.evaluate("gaStore27.setItem('ga.watch.spring','1')")
  p.locator('.manage27 summary').click()
  click(p,'Elimina profilo');values(p,'Errore');click(p,'Elimina definitivamente')
  p.locator('.error27').filter(has_text='nome esatto').wait_for()
  assert p.evaluate("gaStore27.getItem('ga.watch.spring')==='1'")
  values(p,'Nami');click(p,'Elimina definitivamente')
  p.get_by_role('button',name='Esci da Ospite',exact=True).wait_for()
  assert p.evaluate("id=>!Object.keys(localStorage).some(k=>k.includes(id))&&localStorage.getItem('ga.watch.bunny')==='1'",name)
  assert not errors,errors[:5]
  print(w,'secondary profile removal and isolation PASS',flush=True)
  c.close()
