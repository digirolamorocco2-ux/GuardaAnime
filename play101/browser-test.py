"""Collaudo Play101 (banner Home) su server di laboratorio: python3 play101/browser-test.py [base]"""
import sys,re
from playwright.sync_api import sync_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8801'; R={}
ARGS=['--no-sandbox','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
    c=b.new_context(viewport={'width':1280,'height':800},locale='it-IT'); c.add_cookies([{'name':'dr_language_v1','value':'it','url':B}])
    p=c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)[:100])); p.clock.install()
    p.goto(B+'/',wait_until='load'); p.clock.run_for(500)
    order=p.evaluate('drHero101.order()'); R['titoli_unici']=len(order)==len(set(order))==21
    R['parte_da_novita']=p.text_content('#name18').startswith('Humorous Phases')
    R['link_autorizzati']=p.evaluate("[...document.querySelectorAll('#watch18,#credits76')].every(a=>/^\\/local-video\\/[a-z0-9-]+\\.html(#crediti-play)?$/.test(a.getAttribute('href')))")
    t0=p.text_content('#name18'); p.mouse.move(5,30); p.clock.run_for(8200); t1=p.text_content('#name18')
    R['rotazione_automatica']=t1!=t0 and p.get_attribute('.copy18','aria-live')=='off'
    p.click('.hero101-toggle'); R['pausa_stato']=p.get_attribute('.hero101-toggle','aria-pressed')=='false'
    t2=p.text_content('#name18'); p.mouse.move(5,30); p.clock.run_for(20000); R['pausa_ferma']=p.text_content('#name18')==t2
    p.click('.hero101-btn[aria-label="Titolo successivo"]'); R['manuale_annunciato']=p.get_attribute('.copy18','aria-live')=='polite' and p.text_content('#name18')!=t2
    seen=[p.evaluate('drHero101.pos()')]
    for _ in range(25): p.evaluate('drHero101.next()'); seen.append(p.evaluate('drHero101.pos()'))
    R['nessuna_ripetizione_consecutiva']=all(a!=b2 for a,b2 in zip(seen,seen[1:]))
    p.focus('.hero101-btn[aria-label="Titolo successivo"]'); k0=p.evaluate('drHero101.pos()'); p.keyboard.press('ArrowLeft'); R['tastiera']=p.evaluate('drHero101.pos()')==(k0-1)%21
    last=p.text_content('#name18'); p.reload(wait_until='load'); p.clock.run_for(300); R['ricarica_non_ripete']=p.text_content('#name18')!=last or order[0]!=p.evaluate('drHero101.order()[drHero101.pos()]')
    R['errori_js']=errs; c.close()
    # telefono: swipe e larghezza
    c=b.new_context(viewport={'width':360,'height':780},is_mobile=True,has_touch=True,locale='it-IT'); p=c.new_page(); p.goto(B+'/',wait_until='load'); p.wait_for_timeout(400)
    a=p.evaluate('drHero101.pos()'); box=p.locator('.spot18').bounding_box(); y=box['y']+box['height']*0.35
    p.evaluate("""([x1,x2,y])=>{const s=document.querySelector('.spot18');const ev=(t,x)=>s.dispatchEvent(new PointerEvent(t,{pointerType:'touch',clientX:x,clientY:y,bubbles:true}));ev('pointerdown',x1);ev('pointerup',x2)}""",[300,120,y])
    R['swipe']=p.evaluate('drHero101.pos()')==(a+1)%21
    R['overflow_360']=p.evaluate('document.documentElement.scrollWidth>innerWidth')
    R['bersagli_44px']=p.evaluate("[...document.querySelectorAll('.hero101-btn')].every(b=>{const r=b.getBoundingClientRect();return r.width>=44&&r.height>=44})")
    p.screenshot(path='/tmp/h101-360.png'); c.close()
    c=b.new_context(locale='it-IT',reduced_motion='reduce'); p=c.new_page(); p.goto(B+'/',wait_until='load'); p.wait_for_timeout(300)
    R['movimento_ridotto_in_pausa']=p.evaluate('!drHero101.running()') and p.get_attribute('.hero101-toggle','aria-pressed')=='false'; c.close()
    for l,word in (('en','New'),('es','Novedad')):
        c=b.new_context(locale='it-IT'); c.add_cookies([{'name':'dr_language_v1','value':l,'url':B}]); p=c.new_page(); p.goto(B+'/',wait_until='load'); p.wait_for_timeout(300)
        R['lingua_'+l]=p.text_content('.stamp18')==word and bool(p.get_attribute('.hero101-toggle','aria-label')); c.close()
    b.close()
for k,v in R.items(): print(f'{k:32} {v}')
ok=all(v is True for k,v in R.items() if k not in('errori_js','overflow_360')) and R['overflow_360'] is False and not R['errori_js']
sys.exit(0 if ok else 1)
