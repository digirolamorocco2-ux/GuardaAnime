"""Traccia per fotogramma degli elementi del contenuto. Uso: trace_main.py BASE PATH W H"""
import sys
from playwright.sync_api import sync_playwright
B,P,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
INIT="""window.__tr=[];const S=['section.quick','#filterPanel19','.filters','#browseView','#ga17home','.rc14-section','header.mast18>nav:not([class])','.bar18','#heading'];
let last='';const f=()=>{const t=Math.round(performance.now());const row=S.map(s=>{const e=document.querySelector(s);if(!e)return s+':-';const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return s+':'+cs.display+'@'+[r.x,r.y,r.width,r.height].map(Math.round).join(',')}).join(' | ');if(row!==last){window.__tr.push(t+'ms '+row);last=row}if(t<3000)requestAnimationFrame(f)};requestAnimationFrame(f);
new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__tr.push(Math.round(e.startTime)+'ms SHIFT '+e.value.toFixed(3))}).observe({type:'layout-shift',buffered:true});"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  c=b.new_context(viewport={'width':W,'height':H},locale='it-IT');c.add_init_script(INIT);pg=c.new_page();pg.goto(B+P);pg.wait_for_timeout(3200)
  for x in pg.evaluate('window.__tr'):print(x)
  b.close()
