"""Navigazione senza JavaScript. Uso: nojs.py BASE"""
import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1]
J="""()=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'};const h=document.querySelector('header.mast18,body>header');
const links=[...h.querySelectorAll('a[href],button')].filter(vis).map(a=>(a.textContent.trim()||a.getAttribute('aria-label')||'').slice(0,18)+(a.tagName==='A'?'→'+a.getAttribute('href'):'[btn]'));
const f=document.querySelector('form#search');return {link:links,ricerca:!!f&&vis(f),ricercaAction:f&&f.getAttribute('action'),main:[...document.querySelectorAll('main a[href]')].filter(vis).length,skip:!!document.querySelector('.play83Skip')}}"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for path in ('/','/anime/','/cinema/','/profilo/'):
    for W in (360,1280):
      c=b.new_context(viewport={'width':W,'height':900},java_script_enabled=False);pg=c.new_page();pg.goto(B+path);pg.wait_for_timeout(400)
      r=pg.evaluate(J);print(path,W,'barra:',len(r['link']),r['link'][:14],'| ricerca visibile',r['ricerca'],'action',r['ricercaAction'],'| link nel main',r['main']);c.close()
  b.close()
