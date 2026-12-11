from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(); page.route('https://**/*',lambda r:r.abort()); page.set_content(Path('public/index.html').read_text()); assert page.evaluate('localCatalog.length')>=75
 assert page.evaluate('''importDatabase({data:[{title:'Fixture test',sources:['https://myanimelist.net/anime/99999999'],type:'MOVIE',animeSeason:{year:2020},tags:['action']}]})''')==1
 assert page.evaluate('''importDatabase({data:[{title:'Duplicate',sources:['https://myanimelist.net/anime/99999999']}]})''')==0
 page.locator('#q').fill('Fixture test');page.locator('#type').select_option('movie'); assert page.evaluate('filteredLocal().length')==1
 page.locator('#type').select_option('tv');assert page.evaluate('filteredLocal().length')==0
 b.close();print('PASS: import fixture, deduplication, offline format filter')
