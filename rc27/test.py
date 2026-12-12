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
 import json
 for w in [390,1280]:
  p=b.new_page(viewport=dict(width=w,height=880),has_touch=w<500)
  p.route('https://**',lambda r:r.abort())
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('console',lambda e:errors.append(e.text[:140]) if 'Content Security Policy' in e.text else None)
  p.set_default_timeout(55000)
  def click(name):p.get_by_role('button',name=name,exact=True).click()
  def inputs(*values):
   for j,v in enumerate(values):p.locator('.form27 input:not([type=file])').nth(j).fill(v)
  def active(value):
   p.wait_for_function('id=>window.session27?.active===id&&!!document.querySelector(".night27")',arg=value)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  def submit(name):
   with p.expect_navigation(wait_until='domcontentloaded'):click(name)
   p.locator(".night27,.gate27").first.wait_for(state="attached")
  p.goto(url+'profilo/',wait_until='domcontentloaded')
  active('main')
  p.locator('input[name=name]').fill('Akira')
  click('Salva preferenze')
  p.evaluate("""()=>{
   gaStore27.setItem('ga.watch.bunny','1');gaStore27.setItem('ga.seen.52991','[1,2]');
   gaStore27.setItem('ga.page22.1','2');gaStore27.setItem('ga.done.spring','true');
   gaStore27.setItem('ga-favorites',JSON.stringify({52991:{title:'unsafe'}}));
   gaTemp27.setItem('ga.queries20','["one"]')
  }""")
  click('Cancella ricerche')
  assert p.evaluate("!gaTemp27.getItem('ga.queries20')")
  click('Risate')
  prev=p.locator('.result27 h3').inner_text();click('Un altro')
  assert p.locator('.result27 h3').inner_text()!=prev
  click('Backup cifrato');secret='test phrase example 27';inputs(secret,secret)
  with p.expect_download() as dl:click('Scarica copia')
  raw=dl.value.path().read_bytes();assert b'Akira' not in raw and b'bunny' not in raw
  print(w,'export PASS',flush=True)
  click('Ripristina copia')
  def upload(payload):p.locator('.form27 input[type=file]').set_input_files(dict(name='copia.ga27',mimeType='application/octet-stream',buffer=payload))
  upload(raw);inputs('wrong');click('Verifica copia')
  p.locator('.error27').filter(has_text='Frase errata').wait_for()
  broken=json.loads(raw);broken['content']='BBBB'+broken['content'][4:]
  upload(json.dumps(broken).encode());inputs(secret);click('Verifica copia')
  p.locator('.error27').filter(has_text='Frase errata').wait_for()
  assert p.evaluate('session27.profiles().length===1')
  upload(raw);click('Verifica copia')
  p.locator('.form27 input[type=text]').fill('Mika')
  submit('Crea dal backup')
  other=p.evaluate('session27.active')
  assert other!='main';active(other)
  assert p.evaluate("""gaStore27.getItem('ga.watch.bunny')==='1'&&gaStore27.getItem('ga.seen.52991')==='[1,2]'&&gaStore27.getItem('ga.page22.1')==='2'&&JSON.parse(gaStore27.getItem('ga-favorites'))[52991]?.title==='Frieren - Oltre la fine del viaggio'""")
  print(w,'restore PASS',flush=True)
  submit('Ospite');active('guest')
  assert p.evaluate("!gaStore27.getItem('ga.watch.bunny')")
  p.evaluate("gaStore27.setItem('ga.watch.spring','1')")
  click('Esci da Ospite');p.locator('.list27 button').filter(has_text='Akira').click()
  active('main')
  assert p.evaluate("!gaStore27.getItem('ga.watch.spring')&&!Object.keys(sessionStorage).some(k=>k.startsWith('ga27.p.guest.'))")
  click('＋ Crea profilo');inputs('Tom');submit('Crea e apri')
  assert p.evaluate("!gaStore27.getItem('ga.watch.bunny')")
  click('Cambia profilo');p.locator('.list27 button').filter(has_text='Akira').click()
  active('main')
  print(w,'switch PASS',flush=True)
  click('Attiva PIN');pin='952861';inputs('123456','123456');click('Salva PIN')
  p.locator('.error27').filter(has_text='Scegli').wait_for()
  inputs(pin,pin);submit('Salva PIN')
  active('main')
  assert p.evaluate("!JSON.stringify(localStorage).includes('952861')")
  submit('Blocca ora')
  p.locator('.gate27').wait_for()
  assert not p.locator('.profile19').is_visible()
  assert p.evaluate("gaStore27.getItem('ga.watch.bunny')===null")
  inputs('111111');click('Apri profilo');p.locator('.error27').filter(has_text='PIN errato').wait_for()
  inputs(pin);submit('Apri profilo');active('main')
  print(w,'lock PASS',flush=True)
  p.evaluate("""()=>{const a=JSON.parse(sessionStorage.getItem('ga27.open'));a.at-=3600000;sessionStorage.setItem('ga27.open',JSON.stringify(a));document.dispatchEvent(new Event('visibilitychange'))}""")
  p.locator('.gate27').wait_for()
  p.goto(url+'local-video/bunny.html',wait_until='domcontentloaded');p.locator('.gate27').wait_for()
  assert not p.locator('video').is_visible()
  p.goto(url+'profilo/',wait_until='domcontentloaded')
  inputs(pin);submit('Apri profilo');active('main')
  click('Modifica PIN');click('Rimuovi PIN');inputs(pin);submit('Conferma rimozione')
  active('main');assert p.evaluate("!session27.protected('main')")
  assert not errors,errors[:6]
  print(w,'expiry, direct video and PIN removal PASS',flush=True)
  p.close()
