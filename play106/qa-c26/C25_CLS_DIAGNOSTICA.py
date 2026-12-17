#!/usr/bin/env python3
"""Read-only browser CLS diagnostics for an already-running LOCAL Play104 build."""
import argparse,json, pathlib
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('url',help='local URL, e.g. http://127.0.0.1:8787/');p.add_argument('--out',default='qa-c25');a=p.parse_args()
if not a.url.startswith(('http://127.0.0.1:', 'http://localhost:')):p.error('Only localhost is allowed')
out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
init="""window.__cls=[];new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__cls.push({time:e.startTime,value:e.value,hadRecentInput:e.hadRecentInput,sources:(e.sources||[]).map(s=>({node:s.node?.outerHTML?.slice(0,200)||null,previousRect:s.previousRect,currentRect:s.currentRect}))})}}).observe({type:'layout-shift',buffered:true});"""
rows=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for w in [360,393,720,768,800,1280,1920]:
  for i in range(3):
   ctx=browser.new_context(viewport={'width':w,'height':900});page=ctx.new_page();page.add_init_script(init)
   try:
    page.goto(a.url,wait_until='load',timeout=20000);page.wait_for_timeout(2600)
    shifts=page.evaluate('window.__cls');score=sum(s['value'] for s in shifts if not s['hadRecentInput']);row={'width':w,'run':i+1,'cls_sum':score,'shifts':shifts,'overflow':page.evaluate('document.documentElement.scrollWidth>innerWidth')}
    page.screenshot(path=str(out/f'home-{w}-run{i+1}.png'))
   except Exception as exc:row={'width':w,'run':i+1,'error':str(exc)}
   rows.append(row);ctx.close()
 browser.close()
(out/'cls-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for w in [360,393,720,768,800,1280,1920]:
 vals=[r['cls_sum'] for r in rows if r['width']==w and 'cls_sum' in r]
 print(w, 'MAX '+str(round(max(vals),5)) if len(vals)==3 else 'INCOMPLETE', 'PASS' if len(vals)==3 and max(vals)<=.1 else 'FAIL/UNKNOWN')
