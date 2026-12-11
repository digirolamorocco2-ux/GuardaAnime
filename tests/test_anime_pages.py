import json
import os
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

origin = 'http://127.0.0.1:8765'
catalog = Path(__file__).resolve().parents[1] / 'public' / 'data'
ids = {key for file in catalog.glob('anime-*.json') for key in json.loads(file.read_text())}
sitemap_ids = {
    key for file in catalog.glob('sitemap-*.json') for key in json.loads(file.read_text())
}
assert len(ids) == 41537 and sitemap_ids == ids
with urlopen(origin + '/sitemap.xml') as response:
    assert response.read().count(b'<sitemap>') == 9
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM'), args=['--no-sandbox'])
    for width in (390, 1440):
        page = browser.new_page(viewport={'width': width, 'height': 850})
        page.route('https://**/*', lambda route: route.abort())
        page.goto(origin + '/')
        page.locator('.priority-title').click()
        assert page.locator('h1').inner_text() == 'One Piece'
        assert page.locator('.episode-grid li').count() == 24
        assert page.get_by_role('link', name='Apri su Crunchyroll').count() == 4
        assert page.get_by_role('link', name='Apri su Crunchyroll').first.get_attribute('href').startswith('https://www.crunchyroll.com/it/watch/')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.get_by_role('link', name='Successiva').click()
        assert 'Episodio 25' in page.locator('.episode-grid li').first.inner_text()
        page.get_by_label('Cerca per numero o titolo').fill('1156')
        page.get_by_role('button', name='Filtra episodi').click()
        assert page.locator('.episode-grid li').count() == 1
        assert 'Elbaph' in page.locator('.episode-grid li').inner_text()
        page.goto(origin + '/anime/21?fonti=1&stagione=1999')
        assert page.locator('.episode-grid li').count() == 4
        page.goto(origin + '/?catalogo=1&q=One+Piece')
        page.wait_for_function("document.querySelector('#grid .page-link')?.getAttribute('href') === '/anime/21#episodi'")
        page.goto(origin + '/')
        page.wait_for_function('localCatalog.length === 41537')
        page.locator('#q').fill('NVADE SHOW')
        page.locator('#search button').click()
        page.locator('#grid .page-link').first.click()
        assert 'NVADE SHOW' in page.locator('h1').inner_text()
        non_mal = next(key for key in ids if key.startswith('x'))
        assert page.goto(origin + '/anime/' + non_mal).status == 200
        assert page.goto(origin + '/anime/999999999').status == 404
        print(f'PASS {width}px: One Piece, ricerca e pagina anime, record senza MAL, 404')
        page.close()
    browser.close()
print('PASS: 41537 chiavi uniche e sitemap completa')
