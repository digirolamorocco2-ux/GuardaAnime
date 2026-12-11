import os
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    for url,width in [('http://127.0.0.1:8765/',390),((root/'public/local-video/index.html').as_uri(),1440)]:
        page=browser.new_page(viewport={'width':width,'height':850},has_touch=width<500)
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url)
        if url.startswith('http:'):
            page.get_by_role('link',name='Guarda qui',exact=True).click()
            page.locator('section').filter(has_text='Morevna').get_by_role('link').click()
        assert 'Morevna' in page.locator('h1').inner_text()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('video').evaluate('(video) => {video.muted=true; return video.play();}')
        page.wait_for_function("document.querySelector('video').currentTime > 2")
        assert 617 <= page.locator('video').evaluate('v=>v.duration') <= 619
        assert page.locator('video').evaluate('v=>v.videoWidth') > 0
        assert page.locator('#player-message').is_hidden()
        page.close()
        print(f'PASS {width}px: Morevna video advances from {url.split(":",1)[0]}, external network blocked')
    browser.close()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    for url in ('http://127.0.0.1:8765/local-video/catalogo.html',(root/'public/local-video/catalogo.html').as_uri()):
        page=browser.new_page(viewport={'width':390,'height':850},has_touch=True)
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url)
        page.locator('section').filter(has_text='Pepper').get_by_role('link').tap()
        video=page.locator('video')
        assert video.evaluate('v=>v.textTracks[0].language') == 'it'
        assert video.evaluate('v=>v.textTracks[0].cues.length') == 99
        video.evaluate('(v) => {v.muted=true; return v.play();}')
        page.wait_for_function("document.querySelector('video').currentTime > 2")
        assert video.evaluate('v=>v.textTracks[0].activeCues.length') >= 1
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        print(f'PASS Pepper & Carrot: riproduzione e sottotitoli IT attivi, {url.split(":",1)[0]} offline')
        page.close()
    browser.close()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox'])
    for url in ('http://127.0.0.1:8765/local-video/catalogo.html',(root/'public/local-video/catalogo.html').as_uri()):
        for title, duration in [('Namakura Gatana',259),('Kobu-tori Jiisan',625)]:
            page=browser.new_page(viewport={'width':390,'height':850},has_touch=True)
            page.route('https://**/*',lambda route:route.abort())
            page.goto(url)
            page.locator('section').filter(has_text=title).get_by_role('link').tap()
            video=page.locator('video')
            video.evaluate('(v) => {v.muted=true; return v.play();}')
            page.wait_for_function("document.querySelector('video').currentTime > 2")
            assert abs(video.evaluate('v=>v.duration') - duration) < 1
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            print(f'PASS {title}: riproduzione, durata e layout, {url.split(":",1)[0]} con rete esterna bloccata')
            page.close()
    browser.close()
