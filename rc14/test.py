import os,mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
root=Path(os.environ["GA_PUBLIC"])
routes={"top":"/","search":"/anime","now":"/novita","upcoming":"/prossimamente","schedule":"/calendario","favorites":"/preferiti"}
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
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.route("**/*",serve)
        p.goto("https://guardaanime.test/")
        p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
        for v,path in routes.items():
            p.locator(f'nav [data-view="{v}"]').last.click()
            assert urlparse(p.url).path==path
            assert p.locator(".rc14-page").is_visible()
            assert p.locator(f'nav [data-view="{v}"]').last.get_attribute("aria-current")=="page"
        p.go_back()
        assert urlparse(p.url).path=="/calendario"
        p.go_forward()
        assert urlparse(p.url).path=="/preferiti"
        p.reload()
        assert p.locator('nav [data-view="favorites"]').last.get_attribute("aria-current")=="page"
        assert not errors,errors
        print(width,"RC14 routes PASS")
        p.close()
    b.close()
