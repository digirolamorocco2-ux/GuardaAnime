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
 for w in [390,1366]:
  for sample in range(3):
   p=b.new_page(viewport=dict(width=w,height=820),has_touch=w<500)
   p.route('https://**',lambda route:route.abort())
   p.route('**/api/**',lambda r:r.fulfill(json={'data':[],'pagination':{'has_next_page':False}}))
   dev=p.context.new_cdp_session(p)
   dev.send("Network.enable")
   dev.send("Network.emulateNetworkConditions",{"offline":False,"latency":120,"downloadThroughput":600000,"uploadThroughput":250000})
   p.add_init_script("""(()=>{
    window.marks={lcp:0,shift:0};
    new PerformanceObserver(e=>{for(const r of e.getEntries())if(!r.hadRecentInput)marks.shift+=r.value}).observe({type:'layout-shift',buffered:true});
    new PerformanceObserver(e=>{for(const r of e.getEntries()){marks.lcp=Math.round(r.startTime);marks.el=r.element?.id||r.element?.tagName}}).observe({type:'largest-contentful-paint',buffered:true});
    function tick(){const img=document.querySelector('#cover18');if(!marks.hero&&img?.naturalWidth&&img.offsetWidth)marks.hero=Math.round(performance.now());
     if(!marks.controls&&document.querySelector('.arrows18 button')?.onclick)marks.controls=Math.round(performance.now());
     if(!marks.hero||!marks.controls)requestAnimationFrame(tick)}
    requestAnimationFrame(tick)
   })()""")
   p.goto(url,wait_until='domcontentloaded',timeout=65000)
   p.wait_for_function('marks.controls&&marks.hero',timeout=30000)
   p.wait_for_timeout(2500)
   print(w,sample,json.dumps(p.evaluate("""()=>({...marks,shift:Math.round(marks.shift*1000)/1000,fcp:Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime),dcl:Math.round(performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd)})""")),flush=True)
   p.close()
