"""Chromium smoke on the actual reconstructed Worker; overlay option is local-only diagnostic."""
import os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/');snapshot=Path(os.environ['PLAY86_SNAPSHOT']) if 'PLAY86_SNAPSHOT' in os.environ else None
paths={'/':'index.html','/anime/':'anime/index.html','/local-video/catalogo':'local-video/catalogo.html','/local-video/':'local-video/index.html','/local-video/humorous-phases':'local-video/humorous-phases.html','/play86/refine.css':'play86/refine.css','/sitemap-play-videos.xml':'sitemap-play-videos.xml'}
with sync_playwright() as pw:
 kw={'executable_path':os.environ['CHROMIUM_BIN']} if 'CHROMIUM_BIN' in os.environ else {}
 if snapshot and (os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")):kw["proxy"]={"server":os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")}
 b=pw.chromium.launch(**kw)
 for width,lang,title in [(320,'it','Film e serie'),(1280,'en','Films and series'),(360,'es','Películas y series')]:
  c=b.new_context(viewport={'width':width,'height':860},locale={'it':'it-IT','en':'en-US','es':'es-ES'}[lang],reduced_motion='reduce',ignore_https_errors=bool(snapshot))
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  def route(r):
   from urllib.parse import urlsplit
   u=urlsplit(r.request.url)
   if not r.request.url.startswith(origin+'/'):return r.abort()
   if snapshot and u.path in paths:
    p=snapshot/paths[u.path];return r.fulfill(status=200,body=p.read_bytes(),content_type='text/css' if p.suffix=='.css' else 'application/xml' if p.suffix=='.xml' else 'text/html; charset=utf-8')
   if snapshot and r.request.resource_type in ('media','image','font'):return r.abort()
   return r.continue_()
  c.route('**/*',route);p=c.new_page();p.set_default_timeout(25000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/',wait_until='domcontentloaded').status==200
  expect(p.locator('.play86Intro h1')).to_have_text(title);expect(p.locator('.play86Intro a')).to_have_count(3)
  assert p.locator('.play86Intro a').first.get_attribute('href')=='/anime/'
  assert p.locator('.play86Intro a').nth(1).get_attribute('href')=='/local-video/catalogo' and p.locator('.play86Intro a').last.get_attribute('href')=='/local-video/catalogo#official86'
  for a in p.locator('.play86Intro a').all():assert a.bounding_box()['height']>=44
  assert p.locator('meta[property="og:url"]').get_attribute('content')=='https://play.digirolamorocco.com/'
  assert p.locator('meta[property="og:type"]').get_attribute('content')=='website'
  if snapshot and not p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'):
   print('OVERFLOW',p.evaluate('''()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,items:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+2&&e.getBoundingClientRect().width>0).slice(0,12).map(e=>[e.tagName,e.id,e.className?.toString(),Math.round(e.getBoundingClientRect().right)])})'''),flush=True)
   p.screenshot(path='/tmp/play86-overflow.png')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  if snapshot:p.screenshot(path=f'/tmp/play86-{width}.png',animations='disabled')
  # Crawlable link is an actual navigation, not a JS-only filter.
  p.locator('.play86Intro a').nth(1).click();expect(p.locator('h1')).to_be_visible()
  assert p.url.endswith('/local-video/catalogo'),p.url
  assert p.locator('link[rel=canonical]').get_attribute('href')=='https://play.digirolamorocco.com/local-video/catalogo'
  section=p.locator('#official86');expect(section.locator('article')).to_have_count(7)
  assert section.locator('video,iframe,audio').count()==0
  for a in section.locator('.play86OfficialAction').all():assert a.bounding_box()['height']>=44
  for uri,slug in [('/local-video/','morevna-3'),('/local-video/humorous-phases','humorous-phases')]:
   assert p.goto(origin+uri,wait_until='domcontentloaded').status==200
   v=p.locator('video[data-slug]');expect(v).to_have_attribute('data-slug',slug);assert v.evaluate('v=>v.controls&&v.playsInline')
   assert p.locator('link[rel=canonical]').get_attribute('href')=='https://play.digirolamorocco.com'+uri
   expect(p.locator('meta[property="og:type"]')).to_have_attribute('content','video.other');assert p.locator('#crediti-play').count()==1
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  assert not errors,errors
  print(f'PASS M86 {"overlay" if snapshot else "Worker"} Chromium {width} {lang}: localised heading, links and navigation, canonical, native player and credits',flush=True);c.close()
 # Real Worker (not overlay) must expose the sitemap through the current index.
 if not snapshot:
  c=b.new_context();r=c.request.get(origin+'/sitemap.xml');assert r.ok and '/sitemap-play-videos.xml' in r.text() and '/sitemap-9.xml' in r.text()
  r=c.request.get(origin+'/sitemap-play-videos.xml');assert r.ok and r.text().count('<video:video>')==22
  c.close()
 b.close()
