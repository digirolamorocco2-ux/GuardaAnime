import os
from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    for width in (390, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 900}, has_touch=width == 390)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://**/*', lambda route: route.abort())
        page.goto('http://127.0.0.1:8765/')
        page.wait_for_function('localCatalog.length === 41537')
        headings = page.locator('#home-collections h2').all_text_contents()
        assert headings == ['Episodi da fonti ufficiali', 'Serie da scoprire', 'Film anime'], headings
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=f'/tmp/guardaanime-rc3-{width}.png', animations='disabled')
        page.locator('#feature-stream').click()
        assert page.locator('#legalList .hybridCard').count() == 1
        assert page.locator('#legalList select option').count() == 19
        page.locator('#legalClose').click()
        page.locator('.collection').last.get_by_role('button', name='Vedi tutti').click()
        assert page.locator('#type').input_value() == 'movie'
        assert page.locator('#grid .card').count() == 24
        page.locator('#sort').select_option('title')
        page.locator('#apply').click()
        assert page.evaluate("""() => {
            const names = [...document.querySelectorAll('#grid .open')].map(e=>e.textContent);
            const collator = new Intl.Collator('it', {sensitivity:'base',numeric:true});
            return names.every((name,i)=>!i||collator.compare(names[i-1],name)<=0);
        }""")
        assert not errors, errors
        print(f'PASS {width}px: sezioni, hero Hikari, filtro film, ordine A–Z, larghezza viewport')
        page.close()
    browser.close()
