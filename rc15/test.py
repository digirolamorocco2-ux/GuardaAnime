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
    b=pw.chromium.launch()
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
        p.close()
    b.close()
