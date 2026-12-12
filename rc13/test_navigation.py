import os, mimetypes
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
root=Path(os.environ["GA_PUBLIC"])
def serve(r):
    path=urlparse(r.request.url).path
    if path.startswith("/api/"): return r.fulfill(json={"data":[],"pagination":{"has_next_page":False}})
    f=root / (path.lstrip("/") or "index.html")
    if f.is_file(): return r.fulfill(body=f.read_bytes(),content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")
    return r.fulfill(status=404,body="")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for width in (390,1280):
        p=b.new_page(viewport={"width":width,"height":844})
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.route("**/*",serve)
        p.goto("https://guardaanime.test/",wait_until="domcontentloaded")
        p.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=60000)
        for v in ["top","search","now","upcoming","schedule","favorites"]:
            p.evaluate("void openDetail({local:true,title:'Test anime',mal_id:123})")
            assert p.locator("#detailPage").is_visible()
            p.locator(f'nav [data-view="{v}"]').last.click()
            assert p.locator("#browseView").is_visible() and not p.locator("#detailPage").is_visible(),v
        p.locator('nav [data-view="top"]').first.focus()
        p.keyboard.press("ArrowRight")
        assert p.evaluate("document.activeElement.dataset.view")=="top"
        assert not errors,errors
        print(width,"navigation PASS")
        p.close()
    b.close()
