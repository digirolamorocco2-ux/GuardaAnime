"""Collaudo profili secondari e protetti da PIN con Play98 social privato (server di laboratorio su 8799)."""
import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8799'; R={}
def nav(p,fn):
    with p.expect_navigation(wait_until='load'): p.evaluate(fn)
    p.wait_for_timeout(900)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
    c=b.new_context(locale='it-IT'); c.add_cookies([{'name':'dr_language_v1','value':'it','url':B}]); p=c.new_page(); errs=[]
    p.on('pageerror',lambda e:errs.append(str(e)[:100])); p.on('dialog',lambda d:d.dismiss())
    p.goto(B+'/profilo/',wait_until='load'); p.wait_for_timeout(900)
    p.evaluate("drSocial98.createList('Lista principale')")
    # profilo secondario
    try:
        nav(p,"session27.create('Secondo collaudo')")
    except Exception: p.wait_for_timeout(900)
    sid=p.evaluate("session27.profiles().find(id=>session27.label(id)==='Secondo collaudo')")
    R['secondario_creato']=bool(sid)
    nav(p,f"session27.switch('{sid}')")
    R['secondario_attivo']=p.evaluate("session27.active")==sid
    R['isolamento_liste']=p.evaluate("drSocial98.read().lists.length")==0
    p.evaluate("drSocial98.createList('Lista secondaria');drSocial98.setProfile({bio:'bio secondaria'})")
    R['chiave_con_prefisso']=p.evaluate(f"!!localStorage.getItem('ga27.p.{sid}.ga.social98')")
    R['pannello_secondario']=p.locator('#social98 h2').count()==1
    # PIN
    nav(p,"session27.configure(null,'482691',5)")
    R['pin_impostato']=p.evaluate("session27.protected(session27.active)")
    nav(p,"session27.lock()")
    R['bloccato']=p.evaluate("session27.startedLocked")
    R['dati_nascosti_se_bloccato']=p.evaluate("drSocial98.read().lists.length")==0
    R['pannello_sola_lettura']=p.locator('#social98 >> text=Profilo bloccato').count()==1
    R['scrittura_rifiutata']=p.evaluate("(()=>{try{drSocial98.createList('X');return false}catch{return true}})()")
    R['dati_ancora_in_archivio']='Lista secondaria' in (p.evaluate(f"localStorage.getItem('ga27.p.{sid}.ga.social98')") or '')
    try: p.evaluate(f"session27.switch('{sid}','000000')"); R['pin_errato_rifiutato']=False
    except Exception: R['pin_errato_rifiutato']=True
    nav(p,f"session27.switch('{sid}','482691')")
    R['sblocco_con_pin']=p.evaluate("drSocial98.read().lists.map(l=>l.name)")==['Lista secondaria']
    nav(p,"session27.switch('main')")
    R['principale_intatto']=p.evaluate("drSocial98.read().lists.map(l=>l.name)")==['Lista principale']
    R['errori_js']=errs; b.close()
for k,v in R.items(): print(f'{k:28} {v}')
sys.exit(0 if all(v is True for k,v in R.items() if k!='errori_js') and not R['errori_js'] else 1)
