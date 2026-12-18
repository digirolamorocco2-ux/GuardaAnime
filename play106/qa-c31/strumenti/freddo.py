"""Riproduce il caricamento a freddo ritardando preferences58.js. Uso: freddo.py BASE PATH W H RITARDO_MS [n]"""
import sys,time
from playwright.sync_api import sync_playwright
B,P,W,H,D=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);N=int(sys.argv[6]) if len(sys.argv)>6 else 1
INIT="""window.__ls=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__ls.push({v:e.value,t:Math.round(e.startTime),s:e.sources.slice(0,6).map(s=>{const n=s.node;return (n&&n.nodeType===1?n.tagName+'.'+(n.className||'').toString().split(' ')[0]+'#'+(n.id||''):'?')+' '+JSON.stringify([s.previousRect.y,s.previousRect.height].map(Math.round))+'→'+JSON.stringify([s.currentRect.y,s.currentRect.height].map(Math.round))})})}).observe({type:'layout-shift',buffered:true});"""
G="""()=>{const r=s=>{const e=document.querySelector(s);if(!e)return '-';const b=e.getBoundingClientRect(),cs=getComputedStyle(e);return Math.round(b.top)+'+'+Math.round(b.height)+' mt'+cs.marginTop+' mb'+cs.marginBottom+' pos'+cs.position};return {header:r('body>header'),slot:r('.drPrefs58Slot'),main:r('main')}}"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for i in range(N):
    c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600,locale='it-IT');c.add_init_script(INIT)
    def slow(route):
      time.sleep(D/1000);route.continue_()
    c.route('**/*preferences58*',slow)
    pg=c.new_page();pg.goto(B+P,wait_until='commit');pg.wait_for_timeout(250);prima=pg.evaluate(G);pg.wait_for_timeout(D+2500)
    ls=pg.evaluate('window.__ls');print(P,W,'ritardo',D,'CLS %.3f'%sum(x['v'] for x in ls),'| prima',prima,'| dopo',pg.evaluate(G))
    for x in sorted(ls,key=lambda x:-x['v'])[:2]:print('   %.3f t=%d'%(x['v'],x['t']),x['s'])
    c.close()
  b.close()
