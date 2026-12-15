"""Browser smoke test of the actual reconstructed static Play home."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright, expect
import sys
root=Path(sys.argv[1]).resolve()
assert (root/'index.html').is_file()
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (360,1280):
            context=browser.new_context(viewport={'width':width,'height':800},locale='it-IT',color_scheme='dark')
            context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
            page=context.new_page()
            assert page.goto(origin+'/').status==200
            trigger=page.locator('#drPrefs58Open')
            expect(trigger).to_be_visible()
            trigger.click()
            dialog=page.locator('#drPrefs58')
            expect(dialog).to_be_visible()
            dialog.locator('[name=theme]').select_option('auto')
            expect(page.locator('html')).to_have_attribute('data-dr-theme','dark')
            dialog.locator('[name=color]').select_option('violet')
            expect(page.locator('html')).to_have_attribute('data-dr-accent','violet')
            assert dialog.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            page.keyboard.press('Escape')
            expect(trigger).to_be_focused()
            page.reload()
            expect(page.locator('html')).to_have_attribute('data-dr-accent','violet')
            trigger.click()
            dialog.locator('[name=language]').select_option('es')
            expect(trigger).to_have_text('Aspecto e idioma')
            print(f'PASS Play reconstructed home {width}px: dialog, automatic theme, accent, focus, persistence, Spanish')
            context.close()
        browser.close()
finally:
    server.shutdown()
