"""CLS audit for the play site on a local static build.

Usage:
  python3 play112/cls-audit.py http://127.0.0.1:8787/ [runs]
  python3 play112/cls-audit.py http://127.0.0.1:8787/local-video/episodi.html 3 1280 800

Prints CLS (max and mean), horizontal overflow, the largest shift with its
source nodes, and `swap=True` when header/main/footer change height between
first paint and the settled page (content replaced after paint).
Exit code 1 when a page exceeds the 0.1 budget.
Requires: pip install playwright && playwright install chromium
"""
from playwright.sync_api import sync_playwright
import sys

BUDGET = 0.1
VIEWPORTS = [(360, 800), (393, 851), (768, 1024), (1280, 800), (1920, 1080)]
GEOMETRY = (
    "()=>['header','main','footer'].map(s=>{const e=document.querySelector(s);"
    "return e?Math.round(e.getBoundingClientRect().height):0}).join(',')"
)
OBSERVER = (
    "window.__s=[];new PerformanceObserver(l=>{for(const e of l.getEntries())"
    "if(!e.hadRecentInput)window.__s.push([e.value,Math.round(e.startTime),"
    "(e.sources||[]).map(s=>s.node&&s.node.nodeType===1?"
    "s.node.tagName+'.'+[...s.node.classList].slice(0,2).join('.'):'?')])})"
    ".observe({type:'layout-shift',buffered:true})"
)

url = sys.argv[1]
runs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
viewports = VIEWPORTS
if len(sys.argv) > 4:
    viewports = [(int(sys.argv[3]), int(sys.argv[4]))]

fail = []
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    for width, height in viewports:
        values, sources, swaps, overflow = [], [], [], False
        for _ in range(runs):
            context = browser.new_context(
                viewport={"width": width, "height": height},
                is_mobile=width < 600,
                has_touch=width < 600,
            )
            page = context.new_page()
            page.add_init_script(OBSERVER)
            page.goto(url, wait_until="domcontentloaded")
            first = page.evaluate(GEOMETRY)
            page.wait_for_timeout(3000)
            entries = page.evaluate("window.__s")
            values.append(sum(e[0] for e in entries))
            overflow = overflow or page.evaluate("document.documentElement.scrollWidth>innerWidth+1")
            swaps.append(page.evaluate(GEOMETRY) != first)
            if entries:
                sources.append(max(entries, key=lambda e: e[0]))
            context.close()
        top = max(values)
        detail = sources[-1] if sources else None
        print(
            f"W{width}: CLS max={top:.3f} media={sum(values)/len(values):.3f} su {runs}; "
            f"overflow={overflow}; swap={any(swaps)}; shift maggiore={detail}"
        )
        if top > BUDGET:
            fail.append(width)
    browser.close()

if fail:
    print(f"FAIL CLS oltre {BUDGET}: {fail}")
    sys.exit(1)
print(f"PASS CLS entro {BUDGET}")
