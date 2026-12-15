"""Real reconstructed catalogue and search, exact identity selection (Chromium)."""
import sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,lang in [(360,'it'),(1280,'es')]:
  c=b.new_context(viewport={'width':width,'height':850},locale='it-IT',has_touch=width<600)
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','it')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(30000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/anime/',wait_until='domcontentloaded').status==200
  p.wait_for_function("()=>typeof localCatalog!=='undefined'&&localCatalog.length>=40000",timeout=90000)
  q=p.locator('#q');assert q.get_attribute('aria-label')==('Cerca un anime per titolo, studio, genere o personaggio' if lang=='it' else 'Buscar por título, estudio, género o personaje')
  q.fill('One Piece')
  opts=p.locator('#suggest [role=option][data-play75-key]')
  expect(opts.first).to_be_visible(timeout=30000)
  choices=opts.evaluate_all("els=>els.map(e=>({key:e.dataset.play75Key,label:e.getAttribute('aria-label')}))")
  twins=[x for x in choices if x['label'].startswith('One Piece ·') and 'Anime News Network' in x['label']]
  assert len(twins)>=1,choices
  target=twins[0];index=choices.index(target)
  # No local video has an exact One Piece title; indexes in this query are exact combobox options.
  for _ in range(index+1):q.press('ArrowDown')
  selected=p.locator('#suggest [aria-selected=true]')
  expect(selected).to_have_attribute('data-play75-key',target['key'])
  assert q.get_attribute('aria-activedescendant')==selected.get_attribute('id')
  q.press('Enter')
  expect(p.locator('.sheet24')).to_have_attribute('data-key',target['key'])
  expect(p.locator('#detailPage')).to_be_visible()
  p.locator('#detailBack').click()
  expect(q).to_be_focused()
  q.fill('One Piece 1999');q.press('Enter')
  expect(p.locator('#grid [data-play75-key]').first).to_be_visible()
  found=p.locator('#grid [data-play75-key]').evaluate_all("els=>els.map(e=>({key:e.dataset.play75Key,title:e.querySelector('h3')?.textContent,meta:e.querySelector('.open')?.getAttribute('aria-label'),source:e.querySelector('.source75')?.textContent}))")
  exact=[x for x in found if x['title']=='One Piece']
  assert len(exact)==2 and len({x['key'] for x in exact})==2,found[:8]
  assert all('1999' in x['meta'] for x in exact),exact
  assert any('MyAnimeList' in x['source'] for x in exact) and any('Anime News Network' in x['source'] for x in exact),exact
  assert p.locator('#heading').inner_text()==('Risultati della ricerca' if lang=='it' else 'Resultados de búsqueda')
  # Accent/alias and zero-results do not destroy query, filter options or focus.
  q.fill('Nausicaa');q.press('Enter')
  expect(p.locator('#grid .open').first).to_be_visible()
  assert 'Nausica' in p.locator('#grid .open').first.inner_text()
  q.fill('qqqqzzzxxyy999999');q.press('Enter')
  expect(p.locator('#status')).to_contain_text('Nessuna scheda' if lang=='it' else 'No se encontraron')
  assert p.locator('#grid [data-play75-key]').count()==0
  q.fill('One Piece');q.press('Escape')
  expect(p.locator('#suggest')).to_be_hidden()
  assert q.get_attribute('aria-expanded')=='false'
  assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  assert not errors,errors
  print(f'PASS M75 Chromium {width}px {lang}: full catalog, distinct sources/IDs, ARIA, exact suggestion, focus return, year filter, accented title and zero results',flush=True)
  c.close()
 b.close()
