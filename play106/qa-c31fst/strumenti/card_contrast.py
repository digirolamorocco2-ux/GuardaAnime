"""Contrasto del testo nelle schede (prima scheda visibile). Uso: card_contrast.py BASE PATH W H TEMA(dark|light) PNG"""
import sys
from playwright.sync_api import sync_playwright
B,P,W,H,T,PNG=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
def lum(c):
  c=[float(x) for x in c.replace('rgba','').replace('rgb','').strip('()').split(',')[:3]]
  f=lambda v:(v/255)/12.92 if v/255<=0.03928 else ((v/255+0.055)/1.055)**2.4
  return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600,locale='it-IT',color_scheme=T);pg=c.new_page()
  pg.goto(B+P);pg.wait_for_timeout(2500)
  pg.evaluate("window.__c=[...document.querySelectorAll('main article.card')].find(e=>e.getBoundingClientRect().height>100);window.__c.scrollIntoView({block:'center'})");pg.wait_for_timeout(400)
  bb=pg.evaluate("(()=>{const r=window.__c.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
  pg.screenshot(path=PNG,clip={'x':max(0,bb[0]),'y':max(0,bb[1]),'width':bb[2],'height':min(bb[3],H-max(0,bb[1]))})
  res=pg.evaluate("""()=>{const a=window.__c;const out=[];const bg=e=>{while(e){const c=getComputedStyle(e).backgroundColor;if(!/rgba\\(0, 0, 0, 0\\)|transparent/.test(c))return c;e=e.parentElement}return 'rgb(255, 255, 255)'};
   a.querySelectorAll('*').forEach(e=>{if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&e.getBoundingClientRect().height>0){const s=getComputedStyle(e);out.push([e.tagName+'.'+e.className.toString().slice(0,22),e.textContent.trim().slice(0,28),s.color,bg(e),s.fontSize])}});return out}""")
  low=0
  for t,txt,col,bgc,fs in res:
    L1,L2=lum(col),lum(bgc);cr=(max(L1,L2)+.05)/(min(L1,L2)+.05);low+=cr<4.5
    print(f'{cr:5.2f}',t,'«'+txt+'»',col,'su',bgc,fs)
  print('sotto 4,5:',low,'su',len(res))
  b.close()
