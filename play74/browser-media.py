"""Actual WebM playback and seek via the reconstructed local Worker (Chromium)."""
import sys
from playwright.sync_api import sync_playwright, expect
origin=sys.argv[1].rstrip("/")
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width,slug in [(360,"spring"),(1280,"caminandes-1")]:
        context=browser.new_context(viewport={"width":width,"height":850},locale="it-IT",has_touch=width<600)
        context.route("**/*",lambda route:route.continue_() if route.request.url.startswith(origin+"/") else route.abort())
        p=context.new_page()
        p.set_default_timeout(30000)
        failures=[]
        p.on("pageerror",lambda e:failures.append(str(e)))
        response=p.goto(origin+"/local-video/"+slug+".html",wait_until="domcontentloaded")
        assert response.status==200,(slug,response.status)
        expect(p.locator("video")).to_be_visible()
        assert "guardaanime" not in p.title().lower(),p.title()
        # Muted autoplay is a test-only action, not a change to the actual site.
        p.locator("video").evaluate("v=>{v.muted=true;v.play().catch(()=>{})}")
        p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.readyState>=2&&v.currentTime>0.8}",timeout=30000)
        before=p.locator("video").evaluate("v=>v.currentTime")
        p.locator('button[data-go="10"]').click()
        p.wait_for_function("t=>{const v=document.querySelector('video');return !v.error&&v.currentTime>=t&&!v.seeking}",arg=before+8,timeout=30000)
        after=p.locator("video").evaluate("v=>({time:v.currentTime,duration:v.duration,paused:v.paused,ready:v.readyState})")
        assert after["duration"]>after["time"]>=before+8,(slug,after)
        p.locator("video").evaluate("v=>v.pause()")
        assert p.locator("video").evaluate("v=>v.paused")
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
        assert not failures,failures
        print(f"PASS Chromium {width}px {slug}: actual decode/play {before:.2f}s, seek {after['time']:.2f}s, duration {after['duration']:.2f}s, pause",flush=True)
        context.close()
    # Actual recovery after a failed initial media request, preserving resume.
    context=browser.new_context(viewport={"width":360,"height":850},locale="it-IT")
    context.route("**/*",lambda route:route.continue_() if route.request.url.startswith(origin+"/") else route.abort())
    p=context.new_page();p.set_default_timeout(35000)
    p.goto(origin+"/serie-locali/",wait_until="domcontentloaded")
    p.evaluate("gaStore27.setItem('ga.video.caminandes-1',JSON.stringify({time:24,duration:90,at:Date.now()}))")
    target="**/caminandes-1.webm"
    p.route(target,lambda route:route.abort())
    p.goto(origin+"/local-video/caminandes-1.html",wait_until="domcontentloaded")
    p.locator("video").evaluate("v=>{v.muted=true;v.play().catch(()=>{})}")
    expect(p.locator("#player-message")).to_be_visible(timeout=20000)
    p.unroute(target)
    p.get_by_role("button",name="Riprova",exact=True).click()
    p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.currentTime>24.5}",timeout=35000)
    expect(p.locator("#player-message")).to_be_hidden()
    p.locator("video").evaluate("v=>v.pause()")
    print("PASS Chromium mobile: initial network error, explicit retry, resume >24.5s, warning cleared",flush=True)
    context.close();browser.close()
