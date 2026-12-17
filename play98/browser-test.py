# Collaudo browser Play98 (richiede il server di laboratorio sulla porta 8798 con l'albero Play98)
import json,base64
from playwright.sync_api import sync_playwright
B='http://127.0.0.1:8798'
def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
res={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
    c=b.new_context(viewport={'width':360,'height':780},is_mobile=True,locale='it-IT'); c.add_cookies([{'name':'dr_language_v1','value':'it','url':B}]); p=c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)[:120]))
    p.on('dialog',lambda d:d.dismiss())
    p.goto(B+'/profilo/',wait_until='load'); p.wait_for_timeout(1200)
    p.evaluate("localStorage.setItem('guardaanime.progress.x','{\"t\":5}');localStorage.setItem('ga.watch.y','1')")
    before=p.evaluate("Object.fromEntries(Object.keys(localStorage).filter(k=>!k.includes('social98')).map(k=>[k,localStorage.getItem(k)]))")
    res['pannello']=p.locator('#social98').count()==1
    p.locator('.s98-pick button').nth(3).click(); p.fill('#s98-bio','Mi piacciono i film d’animazione'); p.click('#social98 >> text=Salva')
    p.fill('#s98-new','Da vedere'); p.click('#social98 >> text=Crea'); 
    p.evaluate("""()=>{const d=drSocial98.read();const id=d.lists[0].id;drSocial98.addToList(id,'/local-video/bunny.html','Big Buck Bunny');drSocial98.addToList(id,'javascript:alert(1)','X');drSocial98.addToList(id,'//evil.example/x','Y');drSocial98.rate('/local-video/sintel.html','Sintel',4,'Il drago alla fine…',true)}""")
    p.reload(wait_until='load'); p.wait_for_timeout(1000)
    d=p.evaluate('drSocial98.read()'); res['salvato']=d['profile']=={'avatar':3,'bio':'Mi piacciono i film d’animazione'}
    res['solo_percorsi_validi']=[i['path'] for i in d['lists'][0]['items']]==['/local-video/bunny.html']
    res['spoiler_nascosto']=p.evaluate("(()=>{const det=document.querySelector('#social98 details');return !!det&&!det.open&&det.querySelector('p').textContent.includes('drago')})()")
    res['chiave_nel_profilo']=p.evaluate("Object.keys(localStorage).filter(k=>k.includes('social98'))")
    after=p.evaluate("Object.fromEntries(Object.keys(localStorage).filter(k=>!k.includes('social98')).map(k=>[k,localStorage.getItem(k)]))")
    res['altre_chiavi_invariate']=before==after
    share=p.evaluate("'/play98/raccolta/#d='+drSocial98.encodeShare(drSocial98.read().lists[0])")
    res['link_senza_dati_personali']=not any(x in base64.urlsafe_b64decode(share.split('#d=')[1]+'==').decode() for x in ('animazione','drago','Sintel'))
    p2=c.new_page(); p2.goto(B+share,wait_until='load'); p2.wait_for_timeout(800)
    res['raccolta_mostrata']=p2.locator('#social98-shared li a').first.get_attribute('href')=='/local-video/bunny.html'
    p2.click('text=Salva nelle mie liste'); p2.wait_for_timeout(300); res['import']=len(p2.evaluate('drSocial98.read().lists'))==2
    evil=b64({'n':'<img src=x onerror=alert(1)>','i':[['/ok.html','<b>Titolo</b>'],['javascript:alert(1)','x'],['https://evil.example/','y']]})
    p2.goto(B+'/play98/raccolta/#d='+evil,wait_until='load'); p2.wait_for_timeout(600)
    res['xss_come_testo']=p2.evaluate("document.querySelector('#social98-shared h1').textContent==='<img src=x onerror=alert(1)>'&&!document.querySelector('#social98-shared img')&&document.querySelectorAll('#social98-shared li').length===1")
    p2.goto(B+'/play98/raccolta/#d=%%%rotto',wait_until='load'); p2.wait_for_timeout(400); res['link_rotto_gestito']=p2.locator('text=non è valido').count()==1
    for l,word in (('en','Your personal space'),('es','Tu espacio personal')):
        c2=b.new_context(); c2.add_cookies([{'name':'dr_language_v1','value':l,'url':B}]); q=c2.new_page(); q.goto(B+'/profilo/',wait_until='load'); q.wait_for_timeout(900)
        res['lingua_'+l]=q.locator('#social98 h2').text_content()==word; c2.close()
    res['overflow_360']=p.evaluate('document.documentElement.scrollWidth>innerWidth')
    p.locator('#social98').scroll_into_view_if_needed(); p.screenshot(path='/tmp/s98-m.png',full_page=False)
    res['errori_js_nuovi']=[e for e in errs if not any(x in e for x in ('$ is not defined','openDetail','E is not defined','setting \'hidden\''))]; b.close()
for k,v in res.items(): print(f'{k:28} {v}')
