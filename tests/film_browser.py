"""Run from repository root with Playwright, Chromium and ffmpeg. No external traffic."""
import hashlib, json, os, subprocess, tempfile, urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

films=json.loads(Path('film/catalog.json').read_text())
server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    clip=Path(tmp)/'sample.webm'
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=160x90:d=3','-c:v','libvpx-vp9',str(clip)],check=True)
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for n,w,h in [(4,320,680),(5,390,780),(16,1280,800),(4,844,390),(5,740,360)]:
        p=b.new_page(viewport={'width':w,'height':h},is_mobile=w<950,has_touch=w<950)
        p.set_default_timeout(4500)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        rows=[dict(f) for f in films]
        good=[f for i,f in enumerate(rows) if i!=2]
        for f in good[:n]:
            f['local']='/film/'+f['sha256'][:20]+'.webm'
        remote=good[-1]
        if n<16: remote['sha256']=hashlib.sha256(clip.read_bytes()).hexdigest()
        data=[dict(title='File:'+f['file'],imageinfo=[dict(timestamp=f['stamp'],mime='video/webm',size=f['bytes'],url='https://upload.wikimedia.org/wikipedia/commons/a/ab/'+urllib.parse.quote(f['file'].replace(' ','_')))]) for f in rows]
        p.route('**/film/catalog.json',lambda r:r.fulfill(json=rows))
        p.route('**/film/*.webm',lambda r:r.fulfill(path=clip,content_type='video/webm'))
        p.route('https://commons.wikimedia.org/**',lambda r:r.fulfill(json={'query':{'pages':data}},headers={'Access-Control-Allow-Origin':'*'}))
        p.route('https://upload.wikimedia.org/**',lambda r:r.fulfill(path=clip,content_type='video/webm',headers={'Access-Control-Allow-Origin':'*'}))
        p.goto('http://127.0.0.1:%s/film/'%server.server_port)
        p.wait_for_selector('.card')
        cards=p.locator('.card')
        assert cards.count()==17 and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.fill('#query','melies')
        assert cards.count()==1
        p.click('#reset')
        p.click('#ready')
        assert cards.count()==n
        p.select_option('#sort','sec')
        p.click('#reset')
        cards.nth(2).click()
        assert p.locator('#verify').is_hidden() and p.locator('video').is_hidden() and p.locator('#outside').is_hidden()
        p.keyboard.press('Escape')
        cards.first.click()
        p.wait_for_function("document.querySelector('video').currentTime>0")
        assert p.locator('#outside').is_visible()==(n>=5)
        assert p.locator('#commonsPlay').is_visible()==(n>=5)
        if w<950:
            p.tap('#drCC')
            assert p.locator('#drCC').get_attribute('aria-pressed')=='true'
            assert p.locator('#detail').evaluate('d=>d.scrollWidth<=d.clientWidth')
            d=p.locator('#detail').bounding_box()
            v=p.locator('video').bounding_box()
            assert d['y']<=v['y'] and v['y']+v['height']<=d['y']+d['height']
        p.get_by_role('button',name='Rivedi',exact=True).click(timeout=12000)
        p.wait_for_function("document.querySelector('video').currentTime>0 && !document.querySelector('video').ended")
        p.get_by_text('Prossimo corto →').click()
        assert p.locator('#name').inner_text()==rows[1]['title']
        p.keyboard.press('Escape')
        if n<16:
            cards.last.click()
            p.click('#verify')
            p.wait_for_function("document.querySelector('video').currentTime>0")
            assert p.locator('#outside').get_attribute('href').startswith('blob:')
            p.keyboard.press('Escape')
            cards.nth(9).click()
            p.click('#verify')
            p.wait_for_function("document.querySelector('#status').innerText.includes('bloccata')")
            assert p.locator('video').is_hidden() and p.locator('#outside').is_hidden()
            p.keyboard.press('Escape')
        p.click('#archivio summary')
        p.locator('input[type=file]').set_input_files({'name':'test.txt','mimeType':'text/plain','buffer':b'invalid'})
        p.wait_for_selector('details :text("Archivio bloccato")')
        assert p.locator('#archivio button').first.is_hidden() and not errors,errors
        print(w,h,n,'OK')
        p.close()
    b.close()
server.shutdown()
