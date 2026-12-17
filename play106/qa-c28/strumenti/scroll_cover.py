"""Quota di schermo coperta dall'intestazione dopo lo scorrimento. Uso: scroll_cover.py BASE PATH W H [png]"""
import sys
from playwright.sync_api import sync_playwright
B,P,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);png=sys.argv[5] if len(sys.argv)>5 else None
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<950,has_touch=W<950,locale='it-IT');pg=c.new_page();pg.goto(B+P);pg.wait_for_timeout(1800)
  pg.evaluate('scrollTo(0,1500)');pg.wait_for_timeout(500)
  r=pg.evaluate("()=>{const h=document.querySelector('header.mast18,body>header');const r=h.getBoundingClientRect();let cov=0,n=0;for(let y=5;y<innerHeight;y+=20){n++;const t=document.elementFromPoint(innerWidth/2,y);if(t&&h.contains(t))cov++}return {scrollY:Math.round(scrollY),headerTop:Math.round(r.top),headerBottom:Math.round(r.bottom),copertura:Math.round(100*cov/n)+'%'}}")
  print(P,W,r)
  if png:pg.screenshot(path=png)
  b.close()
