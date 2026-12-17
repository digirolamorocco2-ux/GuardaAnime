import sys
from playwright.sync_api import sync_playwright
W,H=int(sys.argv[1]),int(sys.argv[2])
SEL=['.play104-portal-link','header.mast18>nav','.bar18','.spot18','#cover18','.copy18','.stamp18','#name18','#meta18','#story18','.actions18','.credits76Jump','main']
INIT="""window.__f=[];window.__s=[];const SEL=%s;let last='';function snap(){const t=Math.round(performance.now());const v=SEL.map(s=>{const e=document.querySelector(s);if(!e)return s+':-';const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return s+':'+Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.width)+'x'+Math.round(r.height)+(cs.display==='none'?' none':'')}).join(' | ');const txt=(document.querySelector('#name18')||{}).textContent||'';const k=v+' T='+txt.slice(0,30);if(k!==last){window.__f.push([t,k]);last=k}if(t<3000)requestAnimationFrame(snap)}requestAnimationFrame(snap);
new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__s.push([Math.round(e.startTime),+e.value.toFixed(3)])}).observe({type:'layout-shift',buffered:true});"""%(SEL,)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600);pg=c.new_page();pg.add_init_script(INIT)
  pg.goto('http://127.0.0.1:8787/',wait_until='load');pg.wait_for_timeout(2600)
  print('SHIFTS',pg.evaluate('window.__s'))
  f=pg.evaluate('window.__f');prev=None
  for t,k in f:
    parts=k.split(' | ')
    if prev:
      d=[f'{a} => {b2}' for a,b2 in zip(prev,parts) if a!=b2]
      print('t',t,d)
    else:print('t',t,'INIZIO',k[:400])
    prev=parts
  b.close()
