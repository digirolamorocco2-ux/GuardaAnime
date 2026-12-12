import os,json,mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
root=Path(os.environ["GA_PUBLIC"])
def serve(r):
    path=urlparse(r.request.url).path
    if path=="/episode-catalog/123.json":return r.fulfill(json={"complete":True,"episodes":[{"mal_id":1,"title":"Test episode"}]})
    if path.startswith("/api/"):return r.fulfill(json={"data":[],"pagination":{"has_next_page":False}})
    f=root/(path.lstrip("/") or "index.html")
    if f.is_dir():f=f/"index.html"
    if f.is_file():return r.fulfill(body=f.read_bytes(),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv("GA_CHROMIUM"))
    for width in (390,1280):
        p=b.new_page(viewport={"width":width,"height":844})
        p.route("**/*",serve)
        p.goto("https://guardaanime.test/")
        p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
        p.evaluate("void openDetail({local:true,title:'Test anime',mal_id:123})")
        p.locator(".rc15-episodes article").wait_for()
        assert "Test episode" in p.locator(".rc15-episodes").inner_text()
        assert "Metadati, non video" in p.locator(".rc15-episodes").inner_text()
        print(width,"episode rendering PASS")
        for aid,total in ((21,4),(2224,19)):
            p.evaluate("id=>void openDetail({local:true,title:'Serie',mal_id:id})",aid)
            p.wait_for_function("n=>document.querySelectorAll('.rc15-episodes article').length===n",arg=total,timeout=6000)
            assert p.locator('.rc15-episodes a').count()==total
            assert p.locator('.rc15-episodes').evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        p.evaluate("void openDetail({local:true,title:'Test',mal_id:20,episodes:220})")
        p.get_by_text('220 episodi indicati',exact=False).wait_for(timeout=5000)
        assert not p.locator('.rc15-episodes article').count()
        print(width,'23 links and fallback PASS')
        p.close()
    b.close()

