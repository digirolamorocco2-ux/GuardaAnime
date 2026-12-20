#!/usr/bin/env python3
"""Prova il dialogo Play123 in Chromium con Playwright sincrono.

CHROME=/path/to/chrome python3 preferences-test.py LAB/public risultato.json
La directory è quella della candidata dopo play120/lab.py build. Cookie e
localStorage sono creati in contesti usa e getta su loopback. Non usa LIVE.
"""
import argparse
import hashlib
import json
import os
import threading
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from matrix import Local, Lab


LABELS = {'it':'Aspetto e lingua', 'en':'Appearance and language', 'es':'Aspecto e idioma'}
SNAP = """() => {
  const d=document.documentElement.dataset;
  const btn=document.querySelector('#playPrefsOpen');
  const dialog=document.querySelector('#drPrefs58');
  const r=dialog.getBoundingClientRect();
  const focus=document.activeElement;
  return {
    lang:document.documentElement.lang, theme:d.drTheme, accent:d.drAccent,
    bodyColor:getComputedStyle(document.body).backgroundColor,
    trigger:btn.innerText.trim(),focus:focus.id||focus.name||focus.tagName,
    opened:dialog.open, inside:dialog.contains(focus),
    inBounds:r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1,
    languageMode:dialog.querySelector('[name=language]').value,
    themeMode:dialog.querySelector('[name=theme]').value,
    colorMode:dialog.querySelector('[name=color]').value,
    pref:drPreferences58.actualLanguage(drPreferences58.state().language),
    i18n:window.drPlay93?.lang||'it',brand:drBrand97.lang,search:playSearch75.current(),
    visibleDialogs:document.querySelectorAll('dialog[open]').length,
    trace:window.__p123prefs
  };
}"""
PROBE = """() => {
  window.__p123prefs=[];
  let previous;
  const watch=()=>{
    if(!document.body)return;
    const r=document.documentElement;
    const state=[r.lang,r.dataset.drTheme,r.dataset.drAccent].join('/');
    if(state!==previous)window.__p123prefs.push([Math.round(performance.now()),state,document.readyState]);
    previous=state;
  };
  new MutationObserver(watch).observe(document,{subtree:true,childList:true,attributes:true,
    attributeFilter:['lang','data-dr-theme','data-dr-accent']});
}"""


def require(condition, reason):
    if not condition:
        raise AssertionError(reason)


def test_dialog(page, row):
    btn=page.locator('#playPrefsOpen')
    dialog=page.locator('#drPrefs58')
    theme=dialog.locator('[name=theme]')
    language=dialog.locator('[name=language]')
    color=dialog.locator('[name=color]')

    def check(step, *, lang, appearance, mode, accent='default', initial=False):
        data=page.evaluate(SNAP)
        row['checks'].append({'step':step,**data})
        require(all(data[k]==lang for k in ('lang','pref','i18n','brand','search')), 'disaccordo lingua '+step)
        require(data['trigger'].endswith(lang.upper()),'sigla errata '+step)
        require(data['theme']==appearance, 'tema effettivo '+step)
        require(data['languageMode']==mode, 'modalità lingua '+step)
        require(data['accent']==data['colorMode']==accent, 'colore '+step)
        if initial:
            expected='/'.join([lang,appearance,accent])
            require([e[1] for e in data['trace']]==[expected],'cambio durante il caricamento '+step)
        return data

    def open_dialog(lang, keyboard=False):
        expect(btn).to_have_count(1)
        expect(btn).to_be_visible()
        expect(btn).to_have_accessible_name(LABELS[lang],timeout=1500)
        if keyboard:
            btn.press('Enter')
        else:
            btn.click()
        expect(dialog).to_be_visible(timeout=2000)
        expect(dialog.locator('#drPrefs58Title')).to_have_text(LABELS[lang],timeout=1500)
        opened=page.evaluate(SNAP)
        row['checks'].append({'step':'keyboard' if keyboard else 'click',**opened})
        require(opened['inside'] and opened['visibleDialogs']==1 and opened['inBounds'],'focus o posizione dialogo')

    def close_dialog(esc):
        if esc:
            page.keyboard.press('Escape')
        else:
            dialog.locator('[value=close]').click()
        expect(dialog).to_be_hidden(timeout=2000)
        expect(btn).to_be_focused(timeout=1800)
        row['checks'].append({'step':'Escape' if esc else 'close','focus':page.evaluate('document.activeElement.id')})

    def switch_lang(value):
        with page.expect_navigation(wait_until='load',timeout=12000):
            language.select_option(value)

    case=row['case']
    first=check('open',initial=True,**row['expected'])
    open_dialog(first['lang'])
    close_dialog(True)
    if case=='preferences-mobile':
        open_dialog('en',keyboard=True)
        theme.select_option('paper')
        color.select_option('amber')
        check('edit',lang='en',appearance='paper',mode='auto',accent='amber')
        close_dialog(False)
        open_dialog('en')
        switch_lang('es')
        es=check('manual-es',lang='es',appearance='paper',mode='es',accent='amber',initial=True)
        require(es['themeMode']=='paper','tema carta perso')
        open_dialog('es')
        switch_lang('auto')
        check('browser-en',lang='en',appearance='paper',mode='auto',accent='amber',initial=True)
        open_dialog('en')
        theme.select_option('auto')
        close_dialog(False)
        page.emulate_media(color_scheme='light')
        expect(page.locator('html')).to_have_attribute('data-dr-theme','classic',timeout=1800)
        check('automatic-light',lang='en',appearance='classic',mode='auto',accent='amber')
        page.reload(wait_until='load')
        auto=check('reload-automatic',lang='en',appearance='classic',mode='auto',accent='amber',initial=True)
        require(auto['themeMode']=='auto','tema automatico perso al reload')
    elif case=='os-default':
        page.emulate_media(color_scheme='light')
        expect(page.locator('html')).to_have_attribute('data-dr-theme','classic',timeout=2000)
        auto=check('os-light',lang='it',appearance='classic',mode='auto')
        require(first['themeMode']==auto['themeMode']=='auto','tema di sistema interpretato come manuale')
    elif case=='menu-theme':
        menu=page.locator('#p123more summary')
        toggle=page.locator('#theme')
        menu.press('Enter')
        expect(toggle).to_be_visible(timeout=1600)
        expect(toggle).to_have_accessible_name('Cambiar tema',timeout=1600)
        bounds=toggle.bounding_box()
        row['themeButton']=bounds
        require(bounds and bounds['width']>=44 and bounds['height']>=44,'bersaglio cambio tema inferiore a 44px')
        toggle.click()
        expect(page.locator('html')).to_have_attribute('data-dr-theme','classic',timeout=2000)
        changed=check('change-theme',lang='es',appearance='classic',mode='auto')
        require(changed['bodyColor']!=first['bodyColor'],'il colore visibile non cambia')
        page.reload(wait_until='load')
        check('reload-theme',lang='es',appearance='classic',mode='auto',initial=True)
        menu.press('Enter')
        toggle.press('Enter')
        expect(page.locator('html')).to_have_attribute('data-dr-theme','dark',timeout=2000)
        expect(toggle).to_be_focused(timeout=1800)
        check('theme-enter',lang='es',appearance='dark',mode='auto')
        page.keyboard.press('Escape')
        expect(menu).to_be_focused(timeout=1800)


def run(root,output):
    for rel in ('index.html','play93/r.css'):
        if not (root/rel).is_file():
            raise SystemExit('Manca '+str(root/rel))
    cases=[
        ('preferences-mobile',393,'en-US','dark',{}, {},'en','dark','auto'),
        ('os-default',1366,'it-IT','dark',{}, {},'it','dark','auto'),
        ('menu-theme',393,'es-ES','dark',{}, {},'es','dark','auto'),
        ('cookie-primary',360,'it-IT','light',{'dr_language_v1':'es','dr_theme_v1':'gold'},
         {'dr_language_v1':'en'},'es','gold','es'),
        ('auto-over-legacy',720,'en-US','light',{'dr_language_v1':'auto'},
         {'dr-language-mode':'es','play.language.v1':'it'},'en','classic','auto'),
        ('fallback',768,'fr-FR','dark',{}, {},'it','dark','auto'),
        ('legacy-mode',800,'it-IT','light',{}, {'dr-language-mode':'es','play.language.v1':'en'},
         'es','classic','es'),
        ('legacy-local',1280,'es-ES','light',{},
         {'play.language.v1':'en','digirolamorocco-preferences-v1':'{"theme":"blue"}'},'en','blue','en'),
        ('invalid-cookie',1366,'es-ES','dark',{'dr_language_v1':'zz'}, {'dr_language_v1':'it'},'it','dark','it'),
    ]
    srv=Lab(('127.0.0.1',0),partial(Local,directory=str(root)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    origin='http://127.0.0.1:'+str(srv.server_port)
    report={'indexSHA256':hashlib.sha256((root/'index.html').read_bytes()).hexdigest(),
            'method':'Chromium, loopback only. Disposable localStorage and cookies. Browser changes via selects and clicks. Shared production cookie writes not tested on localhost.',
            'cases':[]}
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,
                args=['--no-proxy-server','--disable-background-networking',
                      '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
            report['browser']=browser.version
            try:
                for case,w,locale,scheme,cookies,storage,lang,appearance,mode in cases:
                    row={'case':case,'width':w,'locale':locale,'scheme':scheme,'cookies':cookies,'storage':storage,
                         'expected':{'lang':lang,'appearance':appearance,'mode':mode},'checks':[],'errors':[]}
                    report['cases'].append(row)
                    ctx=browser.new_context(viewport={'width':w,'height':844 if w<500 else 900},
                        locale=locale,color_scheme=scheme,service_workers='block',
                        storage_state={'cookies':[],'origins':[{'origin':origin,'localStorage':[
                           {'name':k,'value':v} for k,v in storage.items()]}]})
                    try:
                        ctx.add_cookies([{'url':origin+'/','name':k,'value':v} for k,v in cookies.items()])
                        page=ctx.new_page()
                        page.set_default_timeout(5000)
                        page.on('pageerror',lambda e: row['errors'].append(str(e)[:250]))
                        page.add_init_script('('+PROBE+')();')
                        page.goto(origin+'/',wait_until='load',timeout=15000)
                        test_dialog(page,row)
                    except Exception as exc:
                        row['errors'].append(str(exc)[:800])
                    finally:
                        ctx.close()
                    print(case,'PASS' if not row['errors'] else row['errors'],flush=True)
            finally:
                browser.close()
    finally:
        report['stableBuild']=report['indexSHA256']==hashlib.sha256((root/'index.html').read_bytes()).hexdigest()
        srv.shutdown()
        srv.server_close()
        report['summary']={'planned':len(cases),'completed':len(report['cases']),
                           'pass':sum(not r['errors'] for r in report['cases'])}
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return int(not report['stableBuild'] or report['summary']['pass']!=len(cases))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    raise SystemExit(run(args.root.resolve(),args.output))
