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
 for w in [320,390,1366]:
  p=b.new_page(viewport=dict(width=w,height=820),has_touch=w<500)
  p.route('https://**',lambda route:route.abort())
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_default_timeout(15000)
  def width():
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(w,p.url,p.evaluate("document.documentElement.scrollWidth"))
  p.goto(url+'profilo/')
  p.locator('.pick27 select').select_option('3')
  p.locator('.pick27 button').filter(has_text='Risate').click()
  assert p.evaluate("""()=>{const f=JSON.parse(document.querySelector('#data19').textContent).find(x=>x.title===document.querySelector('.result27 h3').textContent);return f.duration<=180&&f.mood==='Risate'}""")
  p.locator('.goals27 summary').click()
  assert p.locator('.goalList27 a').count()==5
  width()
  p.locator('.create27 button').click()
  p.locator('.plan21 button').wait_for()
  p.locator('.plan21 select').select_option('45')
  p.locator('.plan21 button').click()
  p.locator('.start27').wait_for()
  width()
  assert p.locator('.queue21 a').count()>2
  p.locator('.start27').click()
  p.locator('.lineup27').wait_for()
  p.locator('.lineup27 summary').click()
  assert p.evaluate("gaTemp27.getItem('ga.lineup27')!==null")
  old=p.locator('.step27 a').nth(1).get_attribute('href')
  p.locator('.step27 button').first.click()
  assert p.locator('.step27 a').first.get_attribute('href')==old
  width()
  p.locator('.lineup27 summary').click()
  p.locator('.mark19').click()
  p.locator('.head27 a').click()
  p.locator('.lineup27').wait_for()
  width()
  p.goto(url+'profilo/')
  assert p.locator('.pick27 select').input_value()=='3'
  assert p.locator('.lineup27').is_visible()
  p.locator('.goals27 summary').click()
  assert p.locator('.earned27').count()>0
  p.goto(url)
  p.locator('.lineup27').wait_for()
  p.locator('.lineup27 summary').click()
  p.get_by_role('button',name='Chiudi la serata').click()
  assert not p.locator('.lineup27').count()
  width()
  assert not errors,errors[:5]
  print(w,'recommendation, lineup, reorder, progress, home PASS',flush=True)
  p.close()
