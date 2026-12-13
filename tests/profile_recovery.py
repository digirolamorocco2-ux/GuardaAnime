"""Offline recovery tests. Pass a staged web root and Chromium path. Only temporary browser profiles."""
from pathlib import Path
from urllib.parse import urlparse
import sys
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import threading
class Static(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw):
        super().__init__(*args,directory=str(root),**kw)
    def log_message(self,*args):pass

httpd=ThreadingHTTPServer(('127.0.0.1',0),Static)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(httpd.server_port)+'/profilo/'
first,second='358247','615382'

def serve(route):
    u=urlparse(route.request.url)
    if u.hostname!='127.0.0.1' or u.port!=httpd.server_port or route.request.method!='GET':
        return route.abort()
    route.continue_()

def submit(p,values):
    form=p.locator('dialog.modal27[open] .form27:visible').last
    for i,value in enumerate(values):form.locator('input').nth(i).fill(value)
    form.locator('.primary27').click()

def button(p,name):
    p.get_by_role('button',name=name,exact=True).last.click()

def login(p,pin):
    p.fill('.gate27 input',pin)
    button(p,'Apri profilo')

def expect_error(p):
    p.wait_for_selector('dialog.modal27[open] .error27:not(:empty)')

def code(p):
    p.wait_for_selector('.recoveryCode41')
    return p.locator('.recoveryCode41').text_content()

def unlocked(p):
    p.wait_for_selector('.private27:visible')
    assert p.evaluate('session27.valid()')

def page(ctx):
    p=ctx.new_page()
    p.set_default_timeout(15000)
    p.goto(url)
    return p

def run(browser,w,h):
    ctx=browser.new_context(viewport=dict(width=w,height=h),is_mobile=w<950,has_touch=w<950)
    ctx.route('**/*',serve)
    errors=[]
    ctx.on('weberror',lambda e: errors.append(type(e.error).__name__))
    p=page(ctx)
    unlocked(p)
    p.evaluate("gaStore27.setItem('ga.watch.spring','1')")
    button(p,'Attiva PIN')
    submit(p,[first,first])
    p.wait_for_selector('.recovery41')
    assert not p.evaluate('session27.canRecover("main")')
    button(p,'Crea codice di recupero')
    submit(p,[second])
    expect_error(p)
    assert p.locator('.recoveryCode41').count()==0
    submit(p,[first])
    draft=code(p)
    assert len(draft)==39
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert p.evaluate('c=>!JSON.stringify(localStorage).includes(c)&&!JSON.stringify(sessionStorage).includes(c)',draft)
    button(p,'Chiudi')
    p.wait_for_selector('.modal27',state='detached')
    assert not p.evaluate('session27.canRecover("main")')
    button(p,'Crea codice di recupero')
    submit(p,[first])
    active=code(p)
    assert draft!=active
    submit(p,['ZZZZ'])
    expect_error(p)
    submit(p,[active[-4:]])
    p.get_by_text('Codice monouso attivo',exact=True).wait_for()
    assert p.evaluate('c=>!JSON.stringify(localStorage).toLowerCase().includes(c)',active.replace('-','').lower())
    other=page(ctx)
    other.wait_for_selector('.gate27')
    button(other,'PIN dimenticato?')
    submit(other,[draft,second,second])
    expect_error(other)
    submit(other,[active,second,first])
    expect_error(other)
    assert p.evaluate('session27.valid()')
    submit(other,[active.lower().replace('-',' '),second,second])
    other.wait_for_selector('.gate27 [role=status]:not(:empty)')
    p.wait_for_selector('.gate27')
    assert not p.evaluate('session27.valid()||session27.canRecover("main")')
    assert other.evaluate('gaStore27.getItem("ga.watch.spring")===null')
    login(other,first)
    other.wait_for_selector('.gate27 .error27:not(:empty)')
    login(other,second)
    unlocked(other)
    assert other.evaluate('gaStore27.getItem("ga.watch.spring")==="1"')
    button(other,'Crea codice di recupero')
    submit(other,[second])
    new=code(other)
    submit(other,[new[-4:]])
    other.wait_for_selector('.recovery41 .danger27')
    button(p,'PIN dimenticato?')
    submit(p,[active,first,first])
    expect_error(p)
    assert other.evaluate('session27.valid()')
    p.close()
    button(other,'Disattiva codice')
    submit(other,[second])
    other.get_by_text('Codice non attivato',exact=True).wait_for()
    phrase='Solo per questa prova locale'
    button(other,'Backup cifrato')
    with other.expect_download() as result:
        submit(other,[phrase,phrase])
    copy=result.value.path()
    button(other,'Blocca ora')
    other.wait_for_selector('.gate27')
    button(other,'PIN dimenticato?')
    assert other.locator('.modal27 input').count()==0
    button(other,'Vai a Ospite')
    other.wait_for_selector('.backup27')
    assert other.evaluate('session27.active==="guest"&&gaStore27.getItem("ga.watch.spring")===null')
    button(other,'Ripristina copia')
    assert other.locator('dialog[open] input[type=file]').count()==1
    other.locator('dialog[open] input[type=file]').set_input_files(copy)
    other.locator('dialog[open] input[type=password]').fill(phrase+'!')
    button(other,'Verifica copia')
    expect_error(other)
    assert other.evaluate('session27.profiles().length===1')
    other.locator('dialog[open] input[type=password]').fill(phrase)
    button(other,'Verifica copia')
    other.get_by_role('button',name='Crea dal backup').wait_for()
    submit(other,['Copia prova',first,second])
    expect_error(other)
    assert other.evaluate('session27.profiles().length===1')
    submit(other,['Copia prova',first,first])
    other.get_by_text('Codice non attivato',exact=True).wait_for()
    assert other.evaluate('session27.active!=="main"&&session27.profiles().length===2&&session27.protected("main")&&session27.protected(session27.active)')
    assert other.evaluate('gaStore27.getItem("ga.watch.spring")==="1"')
    button(other,'Blocca ora')
    other.wait_for_selector('.gate27')
    login(other,first)
    unlocked(other)
    assert other.evaluate('session27.label(session27.active)==="Copia prova"')
    assert not errors,errors
    print(w,h,'OK',flush=True)
    ctx.close()

with sync_playwright() as pw:
    for w,h in [(393,851),(320,640),(851,393),(1366,800)]:
        b=pw.chromium.launch(executable_path=sys.argv[2])
        try:run(b,w,h)
        finally:b.close()
