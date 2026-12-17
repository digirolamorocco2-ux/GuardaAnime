"""Play106: local-only visual stability QA. Usage: python3 play106/mobile_qa.py <staged_public_dir>.
Requires playwright + installed Chromium. No remote network and no deploy."""
import sys,threading,os
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
arg=sys.argv[1]
if arg.startswith("http"):   # C18: URL servito dal Worker reale (devserver), necessario per il DOM della Home
 root=None
else:
 root=Path(arg).resolve()
 assert (root/"index.html").is_file()
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kw):super().__init__(*args,directory=str(root),**kw)
 def log_message(self,*args):pass
server=None
if root is None:
 url=arg.rstrip("/")+"/"
else:
 server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=os.environ.get("CHROMIUM_BIN") or None)
 for w,h in [(360,800),(393,851),(1280,800)]:
  context=browser.new_context(viewport={"width":w,"height":h},is_mobile=w<600,has_touch=w<600)
  page=context.new_page()
  shifts=[]
  page.add_init_script("""window.__shifts=[];new PerformanceObserver(list=>{for(const e of list.getEntries())if(!e.hadRecentInput)window.__shifts.push(e.value)}).observe({type:'layout-shift',buffered:true})""")
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  response=page.goto(url,wait_until="domcontentloaded")
  assert response and response.status==200,(w,"home HTTP status",response.status if response else None)
  assert page.locator("html[data-dr-play=true]").count()==1,(w,"not a real Play DOM")
  page.wait_for_timeout(1800)
  metrics=page.evaluate("""() => ({width:document.documentElement.scrollWidth,inner:innerWidth,cls:(window.__shifts||[]).reduce((a,b)=>a+b,0),portal:!!document.querySelector('a.play104-portal-link[href="https://digirolamorocco.com/"]'),hero:!!document.querySelector('.spot18.hero101')})""")
  assert metrics["width"]<=metrics["inner"]+1,(w,metrics)
  assert metrics["portal"],(w,"missing portal link")
  assert page.locator("a.play104-portal-link").get_attribute("href")=="https://digirolamorocco.com/"
  assert page.locator("a.play104-portal-link").is_visible(),(w,"portal link not visible")
  assert metrics["hero"],(w,"hero absent: test cannot validate Play104 homepage")
  assert metrics["cls"]<0.1,(w,metrics)
  assert not errors,(w,errors)
  page.screenshot(path=os.environ.get("QA_OUT","/tmp")+f"/play106-{w}.png",full_page=False)
  print("PASS",w,metrics,flush=True)
  context.close()
 browser.close()
if server:server.shutdown()
