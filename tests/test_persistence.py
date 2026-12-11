from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(); page.route('https://**/*',lambda r:r.abort()); page.goto(Path('public/index.html').resolve().as_uri()); page.locator('#dbImport').set_input_files({'name':'fixture.json','mimeType':'application/json','buffer':json.dumps({'data':[{'title':'Fixture persistence','sources':['https://myanimelist.net/anime/99999999']}]}).encode()}); page.wait_for_function('localCatalog.length===76'); page.reload(); page.wait_for_function('localCatalog.length===76'); page.locator('#dbClear').click(); page.wait_for_function('localCatalog.length===75'); page.reload(); page.wait_for_function('localCatalog.length===75'); b.close(); print('PASS: IndexedDB import, reload, removal, reload')
