"""CLS di una pagina con sorgenti. Uso: cls_pagina.py BASE PATH W H [n]"""
import sys
from playwright.sync_api import sync_playwright
B,P,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);N=int(sys.argv[5]) if len(sys.argv)>5 else 1
INIT="""window.__ls=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__ls.push({v:e.value,t:Math.round(e.startTime),s:e.sources.slice(0,9).map(s=>{const n=s.node;return (n?(n.nodeType===1?n.tagName+'.'+(n.className||'').toString().split(' ')[0]+'#'+(n.id||''):'#text'):'null')+' '+JSON.stringify([s.previousRect.x,s.previousRect.y,s.previousRect.width,s.previousRect.height].map(Math.round))+'→'+JSON.stringify([s.currentRect.x,s.currentRect.y,s.currentRect.width,s.currentRect.height].map(Math.round))})})}).observe({type:'layout-shift',buffered:true});"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for i in range(N):
    c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600,locale='it-IT');c.add_init_script(INIT);pg=c.new_page();pg.goto(B+P);pg.wait_for_timeout(3000)
    ls=pg.evaluate('window.__ls');tot=sum(x['v'] for x in ls)
    print(P,W,'CLS %.3f'%tot)
    for x in sorted(ls,key=lambda x:-x['v'])[:2]:print('   %.3f t=%d'%(x['v'],x['t']));[print('      ',s) for s in x['s']]
    c.close()
  b.close()
