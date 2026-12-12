import os,mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
root=Path(os.environ["GA_PUBLIC"])
def serve(r):
    path=urlparse(r.request.url).path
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
        for route,label in [("/cinema","Cinema"),("/serie-tv","Serie TV"),("/profilo","Profilo")]:
            p.locator('nav a[href="'+route+'"]').click()
            assert urlparse(p.url).path==route
            assert p.locator(".rc14-section").is_visible()
            assert p.title()==label+" | GuardaAnime"
        p.locator('input[name=name]').fill("Test locale")
        p.locator('select[name=lang]').select_option("en")
        p.locator('.rc14-section button').click()
        p.reload()
        assert p.locator('input[name=name]').input_value()=="Test locale"
        assert p.locator('select[name=lang]').input_value()=="en"
        print(width,"sections and local persistence PASS")
        p.close()
    b.close()
