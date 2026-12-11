from playwright.sync_api import sync_playwright
import os

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    for width, height in [(390,844),(1440,1000)]:
        page = browser.new_page(viewport={'width': width, 'height': height}, has_touch=width<500)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://**/*', lambda route: route.abort())
        page.goto('http://127.0.0.1:8765/')
        page.wait_for_function('localCatalog.length > 41000', timeout=30000)
        count = page.evaluate('localCatalog.length')
        page.locator('[data-view=search]').click()
        assert page.locator('#grid .card').count()==24
        page.locator('#next').click()
        assert page.locator('#page').inner_text().startswith('Pagina 2')
        page.locator('#q').fill('NVADE SHOW')
        page.locator('#search button').click()
        assert 'NVADE SHOW' in page.locator('#grid').inner_text()
        assert page.locator('#grid .card').count()<24
        page.locator('#grid .open').first.click()
        page.locator('#modal').wait_for()
        page.locator('#close').click()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=f'/tmp/guardaanime-{width}.png', animations='disabled')
        if width<500:
            page.route('**/catalog-2026-27.json.gz',lambda route:route.abort())
            page.reload()
            page.wait_for_function(f'localCatalog.length === {count}', timeout=30000)
            assert 'schede ricercabili' in page.locator('#dbStatus').inner_text()
        assert not errors, errors
        print(f'PASS {width}x{height}: {count} unique local entries, pagination, alias, details, no overflow, no JS error')
        page.close()
    browser.close()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},has_touch=True)
    page.route('https://**/*',lambda route:route.abort())
    page.goto('http://127.0.0.1:8765/')
    page.locator('#legalOpen').tap()
    episodes=page.locator('#legalList').get_by_label('Episodio di La leggenda di Hikari')
    assert episodes.locator('option').count()==19
    episodes.select_option('19')
    page.locator('#legalList').get_by_role('button',name='Guarda l’episodio qui').tap()
    assert '/UF1Nf7Dz-Mo?' in page.locator('#hybridFrame').get_attribute('src')
    assert page.locator('#legalPlayer a').get_attribute('href').endswith('UF1Nf7Dz-Mo')
    page.locator('#legalClose').tap()
    page.wait_for_function("!document.querySelector('#hybridFrame').hasAttribute('src')")
    assert page.locator('.follow-up button').count()==3
    print('PASS: playlist 19 episodi, selezione touch, fallback, reset iframe, tre comandi')
    browser.close()
