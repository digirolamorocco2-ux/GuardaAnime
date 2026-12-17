import sys
from playwright.sync_api import sync_playwright
url=sys.argv[1];runs=int(sys.argv[2]) if len(sys.argv)>2 else 3
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for W,H in [(360,800),(393,851),(720,1024),(768,1024),(800,1024),(1280,800),(1920,1080)]:
    vals=[];src=None
    for i in range(runs):
      c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600);pg=c.new_page()
      pg.add_init_script("window.__s=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__s.push([e.value,Math.round(e.startTime),(e.sources||[]).map(s=>s.node&&s.node.nodeType===1?s.node.tagName+'.'+[...s.node.classList].slice(0,2).join('.'):'?')])}).observe({type:'layout-shift',buffered:true})")
      pg.goto(url,wait_until='domcontentloaded');pg.wait_for_timeout(2500)
      s=pg.evaluate('window.__s');vals.append(sum(x[0] for x in s));ov=pg.evaluate('document.documentElement.scrollWidth>innerWidth+1')
      if s:src=max(s,key=lambda x:x[0])
      c.close()
    print(f'W{W}: CLS max={max(vals):.3f} media={sum(vals)/len(vals):.3f} su {runs} caricamenti; overflow={ov}; shift maggiore={src}')
  b.close()
