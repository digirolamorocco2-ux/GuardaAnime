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
 p=b.new_page(viewport=dict(width=390,height=844))
 p.route('https://**',lambda route:route.abort())
 p.goto(url+'serie-locali/',wait_until='domcontentloaded')
 with p.expect_navigation(wait_until='domcontentloaded'):
  p.evaluate('()=>{session27.configure("", "651892",5)}')
 p.goto(url+'local-video/bunny.html',wait_until='domcontentloaded')
 p.evaluate("""async()=>{const v=document.querySelector('video');v.muted=true;v.loop=true;await v.play()}""")
 start=time.time()
 print('Video started',start,flush=True)
 for minute in range(1,2):
  time.sleep(max(0,start+minute*35-time.time()))
  state=p.evaluate("""()=>{const v=document.querySelector('video');return [session27.valid(),document.hidden, v.paused,v.currentTime,Date.now()-JSON.parse(sessionStorage.getItem('ga27.open')).at]}""")
  print(minute,state,flush=True)
  assert state[:3]==[True,False,False] and state[4]<30000
 p.evaluate("document.querySelector('video').pause()")
 last=p.evaluate("JSON.parse(sessionStorage.getItem('ga27.open')).at")/1000
 print('Paused',time.time(),last,flush=True)
 p.locator('.gate27').wait_for(timeout=330000)
 elapsed=time.time()-last
 assert 300<=elapsed<330,elapsed
 print('PASS play, pause and five minutes of inactivity',elapsed,flush=True)
