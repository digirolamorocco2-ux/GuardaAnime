"""Collaudo barra Valuta / Aggiungi a lista su scheda film e serie (server di laboratorio su 8799)."""
import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8799'; R={}
FILM,SERIE='/local-video/bunny.html','/anime/51478'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
    c=b.new_context(viewport={'width':360,'height':780},is_mobile=True,locale='it-IT'); c.add_cookies([{'name':'dr_language_v1','value':'it','url':B}])
    p=c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)[:100]))
    p.goto(B+FILM,wait_until='load'); p.wait_for_timeout(900)
    R['barra_film']=p.locator('#s98-bar').count()==1; R['player_presente']=p.locator('video').count()>=1
    p.click('#s98-bar button[aria-controls=s98-rate]'); R['aria_expanded']=p.get_attribute('#s98-bar button[aria-controls=s98-rate]','aria-expanded')=='true'
    p.click('label[for=s98-s4]'); p.fill('#s98-note','Finale sorprendente'); p.check('#s98-sp'); p.click('#s98-rate button[type=submit]')
    p.click('#s98-bar button[aria-controls=s98-addlist]'); p.select_option('#s98-sel',''); p.fill('#s98-nn','Animazione'); p.click('#s98-addlist button[type=submit]')
    p.reload(wait_until='load'); p.wait_for_timeout(800)
    R['voto_mostrato']='4/5' in p.locator('#s98-bar button[aria-controls=s98-rate]').text_content()
    d=p.evaluate('drSocial98.read()'); r=d['ratings'].get('/local-video/bunny')
    R['voto_salvato']=bool(r) and r['stars']==4 and r['spoiler'] is True and r['title']!=''
    R['lista_creata']=[(l['name'],[i['path'] for i in l['items']]) for l in d['lists']]==[('Animazione',['/local-video/bunny'])]
    R['overflow_360_film']=p.evaluate('document.documentElement.scrollWidth>innerWidth')
    p.locator('#s98-bar').scroll_into_view_if_needed(); p.click('#s98-bar button[aria-controls=s98-rate]'); p.screenshot(path='/tmp/s99-bar.png')
    p.goto(B+SERIE,wait_until='load'); p.wait_for_timeout(800)
    R['barra_serie']=p.locator('#s98-bar').count()==1
    p.click('#s98-bar button[aria-controls=s98-addlist]'); R['lista_esistente_proposta']=p.locator('#s98-sel option').first.text_content()=='Animazione'
    p.click('#s98-addlist button[type=submit]'); p.wait_for_timeout(200)
    R['serie_aggiunta']=[i['path'] for i in p.evaluate('drSocial98.read().lists[0].items')]==['/local-video/bunny','/anime/51478']
    p.goto(B+'/profilo/',wait_until='load'); p.wait_for_timeout(900)
    R['profilo_mostra_spoiler_chiuso']=p.evaluate("(()=>{const d=document.querySelector('#social98 details');return !!d&&!d.open})()")
    for l,word in (('en','Rate'),('es','Valorar')):
        c2=b.new_context(locale='it-IT'); c2.add_cookies([{'name':'dr_language_v1','value':l,'url':B}]); q=c2.new_page(); q.goto(B+FILM,wait_until='load'); q.wait_for_timeout(700)
        R['lingua_'+l]=word in q.locator('#s98-bar').text_content(); c2.close()
    R['errori_js']=errs; b.close()
for k,v in R.items(): print(f'{k:30} {v}')
ok=all(v is True for k,v in R.items() if not k.startswith(('overflow','errori')))and R['overflow_360_film'] is False and not R['errori_js']
sys.exit(0 if ok else 1)
