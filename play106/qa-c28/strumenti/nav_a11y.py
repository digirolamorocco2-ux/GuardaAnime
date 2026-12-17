"""C28 audit navigazione/accessibilità sul Worker reale. Uso: python3 nav_a11y.py URL [out.json]"""
import sys,json
from playwright.sync_api import sync_playwright
URL=sys.argv[1]; OUT=sys.argv[2] if len(sys.argv)>2 else None
W=[(360,800),(393,851),(720,1024),(768,1024),(800,1024),(1280,800),(1920,1080)]
STATIC="""()=>{
const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
const name=e=>(e.getAttribute('aria-label')||(e.getAttribute('aria-labelledby')||'').split(' ').map(i=>document.getElementById(i)?.textContent||'').join(' ')||e.textContent||e.getAttribute('title')||e.querySelector('img[alt]')?.alt||e.value||'').trim();
const ctl=[...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],summary')].filter(vis);
const lab=e=>{if(!['INPUT','SELECT','TEXTAREA'].includes(e.tagName))return name(e);return (e.getAttribute('aria-label')||(e.id&&document.querySelector('label[for="'+e.id+'"]')?.textContent)||e.closest('label')?.textContent||e.getAttribute('placeholder')&&('[solo placeholder] '+e.placeholder)||'').trim()};
const senzaNome=ctl.filter(e=>!lab(e)).map(e=>e.outerHTML.slice(0,110));
const soloPh=ctl.filter(e=>lab(e).startsWith('[solo placeholder]')).map(e=>e.outerHTML.slice(0,110));
const piccoli=ctl.filter(e=>{const r=e.getBoundingClientRect();return (r.width<24||r.height<24)&&!e.closest('p,li:not(nav li)')&&getComputedStyle(e).display!=='inline'}).map(e=>{const r=e.getBoundingClientRect();return e.tagName+'.'+e.className.toString().slice(0,30)+' '+Math.round(r.width)+'x'+Math.round(r.height)+' «'+name(e).slice(0,25)+'»'});
const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);const dup=[...new Set(ids.filter((v,i)=>ids.indexOf(v)!==i))];
const skip=[...document.querySelectorAll('a[href^="#"]')].find(a=>/salta|skip|contenuto|content/i.test(a.textContent));
const s=document.querySelector('form#search');const si=s?.querySelector('input');
const l=document.querySelector('a.play104-portal-link');
const menuBtn=[...document.querySelectorAll('button')].filter(vis).find(b=>/^\\s*(menu)\\s*$/i.test(b.textContent));
return {lang:document.documentElement.lang,title:document.title,
 landmark:{header:!!document.querySelector('header,[role=banner]'),nav:[...document.querySelectorAll('nav,[role=navigation]')].filter(vis).map(n=>n.getAttribute('aria-label')||'(senza nome)'),main:document.querySelectorAll('main,[role=main]').length,h1:[...document.querySelectorAll('h1')].filter(vis).length},
 skip:skip?{href:skip.getAttribute('href'),target:!!document.querySelector(skip.getAttribute('href'))}:null,
 ricerca:s?{role:s.getAttribute('role')||s.tagName.toLowerCase(),inputNome:lab(si),tipo:si?.type,action:s.getAttribute('action')}:null,
 portale:l?{visibile:vis(l),href:l.href,nome:name(l)}:null,
 menu:menuBtn?{expanded:menuBtn.getAttribute('aria-expanded'),controls:menuBtn.getAttribute('aria-controls'),haspopup:menuBtn.getAttribute('aria-haspopup')}:null,
 controlliVisibili:ctl.length,senzaNome,soloPlaceholder:soloPh,piccoli24:piccoli,idDuplicati:dup}}"""
FOCUS="""()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e);const r=e.getBoundingClientRect();
return {el:e.tagName+(e.className?'.'+e.className.toString().split(' ')[0]:''),nome:(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,30),
anello:(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||s.boxShadow!=='none'||(!!e.form&&e.form.matches(':focus-within')&&getComputedStyle(e.form).outlineStyle!=='none'&&parseFloat(getComputedStyle(e.form).outlineWidth)>0),inVista:r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth}}"""
res={}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for w,h in W:
    c=b.new_context(viewport={'width':w,'height':h},is_mobile=w<600,has_touch=w<600,locale='it-IT')
    pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
    pg.goto(URL);pg.wait_for_timeout(1800)
    r=pg.evaluate(STATIC)
    # tastiera: primi 25 Tab
    seq=[]
    for i in range(25):
      pg.keyboard.press('Tab');f=pg.evaluate(FOCUS)
      if f:seq.append(f)
    r['tab_primi']=[x['el']+'«'+x['nome']+'»' for x in seq[:8]]
    r['tab_senzaAnello']=[x['el']+'«'+x['nome']+'»' for x in seq if not x['anello']]
    r['tab_fuoriVista']=[x['el']+'«'+x['nome']+'»' for x in seq if not x['inVista']]
    # menu: apertura/chiusura
    m=pg.locator('button[aria-controls=nav19]:visible').first
    if m.count():
      pg.keyboard.press('Escape');m.focus();before=m.get_attribute('aria-expanded');pg.keyboard.press('Enter');pg.wait_for_timeout(400)
      after=m.get_attribute('aria-expanded');opened=pg.evaluate("()=>{const d=[...document.querySelectorAll('dialog[open],[role=dialog],[aria-modal=true],.open,.is-open,[data-open]')].filter(e=>e.getBoundingClientRect().height>0);return d.map(e=>e.tagName+'.'+e.className.toString().slice(0,30))}")
      foc=pg.evaluate(FOCUS);pg.keyboard.press('Escape');pg.wait_for_timeout(300)
      r['menu_test']={'expanded_prima':before,'expanded_dopo':after,'aperto':opened,'focus_dopo_apertura':foc and foc['el']+'«'+foc['nome']+'»','expanded_dopo_Esc':m.get_attribute('aria-expanded'),'focus_dopo_Esc':(pg.evaluate(FOCUS) or {}).get('el')}
    # ricerca
    si=pg.locator('form#search input').first
    if si.count():
      si.fill('felix');si.press('Enter');pg.wait_for_timeout(1200)
      r['ricerca_test']={'url':pg.url.replace(URL.rstrip('/'),''),'risultati':pg.evaluate("()=>document.querySelectorAll('main a[href]').length"),'h1':pg.evaluate("()=>document.querySelector('h1')?.textContent?.trim().slice(0,60)")}
    r['errori_js']=errs
    res[w]=r;c.close()
  b.close()
for w,r in res.items():
  print(f"\n=== {w}px ===");[print(' ',k,':',json.dumps(v,ensure_ascii=False)[:400]) for k,v in r.items()]
if OUT:json.dump(res,open(OUT,'w'),ensure_ascii=False,indent=1)
