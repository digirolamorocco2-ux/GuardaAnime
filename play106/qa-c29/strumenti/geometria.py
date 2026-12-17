"""Geometria dell'intestazione prima (JS disattivato) e dopo JS. Uso: geometria.py BASE PATH W H"""
import sys,json
from playwright.sync_api import sync_playwright
B,P,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
J="""()=>{const h=document.querySelector('header.mast18');const out=[];const walk=(e,d)=>{for(const c of e.children){const r=c.getBoundingClientRect();if(r.height>0||d==0)out.push('  '.repeat(d)+c.tagName+(c.id?'#'+c.id:'')+(c.className?'.'+c.className.toString().split(' ')[0]:'')+' y='+Math.round(r.top)+' h='+Math.round(r.height)+' x='+Math.round(r.left)+' w='+Math.round(r.width)+(d==0?' disp='+getComputedStyle(c).display:''));if(d<1&&/bar18|NAV|FORM/.test(c.className+c.tagName))walk(c,d+1)}};walk(h,0);return out}"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for js in (False,True):
    c=b.new_context(viewport={'width':W,'height':H},java_script_enabled=js,locale='it-IT');pg=c.new_page();pg.goto(B+P);pg.wait_for_timeout(2500 if js else 600)
    print('==',P,W,'CON JS' if js else 'SENZA JS');[print(x) for x in pg.evaluate(J)];c.close()
  b.close()
