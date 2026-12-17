"""Verifica se i controlli di /profilo/ sono coperti dall'intestazione. Uso: occlusione.py BASE W H"""
import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1];W=int(sys.argv[2]);H=int(sys.argv[3])
J="""name=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===name);if(!b)return 'assente';b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect();const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
const h=document.querySelector('header.mast18');const hs=getComputedStyle(h);
return {coperto:!(t===b||b.contains(t)),da:t&&(t.tagName+'#'+t.id+'.'+t.className.toString().slice(0,25)),btnY:Math.round(r.top),header:{pos:hs.position,top:hs.top,z:hs.zIndex,h:Math.round(h.getBoundingClientRect().height),bottom:Math.round(h.getBoundingClientRect().bottom)},scrollY:Math.round(scrollY)}}"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<950,has_touch=W<950,locale='it-IT');pg=c.new_page();pg.goto(B+'/profilo/');pg.wait_for_timeout(2000)
  for n in ('Attiva PIN','Backup cifrato','Blocca ora'):print(W,n,pg.evaluate(J,n))
  b.close()
