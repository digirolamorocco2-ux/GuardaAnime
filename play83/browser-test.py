import os,sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}))
 for width,lang,title,label in [(320,'it','Favole, natura e musica','Vai al contenuto'),(1280,'en','Fables, nature and music','Skip to content'),(360,'es','Fábulas, naturaleza y música','Ir al contenido')]:
  c=b.new_context(viewport={'width':width,'height':860},locale={'it':'it-IT','en':'en-US','es':'es-ES'}[lang],reduced_motion='reduce')
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  for path in ['/','/anime/','/local-video/catalogo.html','/local-video/humorous-phases.html']:
   assert p.goto(origin+path,wait_until='domcontentloaded').status==200
   link=p.locator('.play83Skip');expect(link).to_have_count(1);expect(link).to_have_text(label)
   p.keyboard.press('Tab');expect(link).to_be_focused()
   rect=link.bounding_box();assert rect and rect['y']>=0 and rect['width']>=44
   p.keyboard.press('Enter');expect(p.locator('main')).to_be_focused()
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,path,p.evaluate('document.documentElement.scrollWidth'))
   if path.endswith('catalogo.html'):
    s=p.locator('#animation83');expect(s.locator('h2')).to_have_text(title);expect(s.locator('article')).to_have_count(4)
    for a in s.locator('a').all():assert a.bounding_box()['height']>=44
    assert s.locator('video,iframe,audio').count()==0
  assert not errors,errors
  print(f'PASS M83 Chromium {width} {lang}: 4 keyboard routes, translated skip, no page overflow, four official links',flush=True)
  c.close()
 b.close()
