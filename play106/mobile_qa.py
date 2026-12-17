"""Play106: local-only visual stability QA. Usage: python3 play106/mobile_qa.py <staged_public_dir>.
Requires playwright + installed Chromium. No remote network and no deploy."""
import sys,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
assert (root/"index.html").is_file()
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(root),**kw)
 def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path="/usr/bin/chromium")
 for w,h in [(360,800),(393,851),(1280,800)]:
  context=browser.new_context(viewport={"width":w,"height":h},is_mobile=w<600,has_touch=w<600)
  page=context.new_page()
  shifts=[]
  page.add_init_script("""window.__shifts=[];new PerformanceObserver(list=>{for(const e of list.getEntries())if(!e.hadRecentInput)window.__shifts.push(e.value)}).observe({type:'layout-shift',buffered:true})""")
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url,wait_until="domcontentloaded")
  page.wait_for_timeout(1800)
  metrics=page.evaluate("""() => ({width:document.documentElement.scrollWidth,inner:innerWidth,cls:(window.__shifts||[]).reduce((a,b)=>a+b,0),portal:!!document.querySelector('a.play104-portal-link[href="https://digirolamorocco.com/"]'),hero:!!document.querySelector('.spot18.hero101')})""")
  assert metrics["width"]<=metrics["inner"]+1,(w,metrics)
  assert metrics["portal"],(w,"missing portal link")
  assert metrics["hero"],(w,"hero absent: test cannot validate Play104 homepage")
  assert metrics["cls"]<0.1,(w,metrics)
  assert not errors,(w,errors)
  page.screenshot(path=f"/tmp/play106-{w}.png",full_page=True)
  print("PASS",w,metrics,flush=True)
  context.close()
 browser.close()
server.shutdown()
