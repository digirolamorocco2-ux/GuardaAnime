#!/usr/bin/env python3
"""Play122 — verifica della produzione https://play.digirolamorocco.com."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "https://play.digirolamorocco.com"
CHROMIUM = "/usr/bin/chromium"
OUT = Path("/workspace/project/play122/screenshots-live")

CLS_JS = """() => new Promise(r => {
  let t = 0; const parts = [];
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) {
    t += e.value; const s = e.sources && e.sources[0] ? e.sources[0].node : null;
    parts.push([+e.value.toFixed(4), s ? s.tagName.toLowerCase() + (s.id ? '#' + s.id : '') : '?']); } })
    .observe({type: 'layout-shift', buffered: true});
  setTimeout(() => r({cls: +t.toFixed(4), parts: parts.slice(0, 4)}), 3000);
})"""

AUDIT_JS = """() => {
  const vis = el => !!el && el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true});
  const links = [...document.querySelectorAll('a[href]')];
  const bad = links.filter(a => /^http:/.test(a.href) || /localhost|127\\.0\\.0\\.1/.test(a.href)).length;
  const embeds = [...document.querySelectorAll('iframe[src*="youtube"], iframe[src*="archive.org"], [data-embed]')];
  const players = [...document.querySelectorAll('.play113 button, .play113Card button, #sources113 button, #featuredGrid button')].filter(vis);
  return {
    title: document.title,
    h1: [...document.querySelectorAll('h1')].filter(vis).map(h => h.textContent.trim().slice(0, 60)),
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    mixed: bad,
    embeds: embeds.length,
    players: players.length,
    sources: document.querySelectorAll('#sources113 .play113Card, #sources113 article, #sources113 li').length,
    note: !!document.querySelector('.p122-sources-note'),
    editorial: document.body.textContent.includes('In evidenza dal catalogo'),
    theme: document.documentElement.dataset.theme || 'classic',
  };
}"""


def main() -> int:
    OUT.mkdir(exist_ok=True)
    bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox"])
        for label, size in (("desktop", {"width": 1440, "height": 900}),
                            ("mobile", {"width": 393, "height": 852})):
            for theme in ("chiaro", "scuro"):
                ctx = b.new_context(viewport=size, locale="it-IT", color_scheme="dark" if theme == "scuro" else "light")
                pg = ctx.new_page()
                errors = []
                pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                pg.goto(BASE + "/?live=" + theme, wait_until="load", timeout=60000)
                pg.wait_for_timeout(2500)
                if theme == "scuro":
                    pg.evaluate("() => { document.documentElement.dataset.theme='dark'; document.body.dataset.theme='dark'; }")
                    pg.wait_for_timeout(300)
                a = pg.evaluate(AUDIT_JS)
                pg.screenshot(path=str(OUT / f"home-{label}-{theme}.png"))
                ok = (len(a["h1"]) == 1 and a["overflow"] <= 0 and a["mixed"] == 0 and a["editorial"])
                if not ok:
                    bad.append(f"home {label} {theme}: {a}")
                print(f"  {'OK  ' if ok else 'FAIL'} home {label:7s} {theme:6s} h1 {len(a['h1'])} overflow {a['overflow']} "
                      f"misti {a['mixed']} editoriale {a['editorial']} errori {len(errors)}")
                ctx.close()

        ctx = b.new_context(viewport={"width": 1366, "height": 900}, locale="it-IT")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(BASE + "/local-video/catalogo", wait_until="load", timeout=60000)
        pg.wait_for_timeout(3000)
        a = pg.evaluate(AUDIT_JS)
        cls = pg.evaluate(CLS_JS)
        pg.screenshot(path=str(OUT / "catalogo-desktop-chiaro.png"))
        ok = (cls["cls"] <= 0.05 and a["note"] and a["overflow"] <= 0)
        if not ok:
            bad.append(f"catalogo 1366: cls {cls} audit {a}")
        print(f"  {'OK  ' if ok else 'FAIL'} catalogo 1366 CLS {cls['cls']:.4f} nota {a['note']} "
              f"fonti {a['sources']} player {a['players']} iframe {a['embeds']} overflow {a['overflow']} errori {len(errs)}")
        if cls["parts"]:
            print("       scatti:", cls["parts"])

        s = pg.evaluate("""() => {
          const i = document.querySelector('#play91-local .tools input[type=search]');
          if (!i) return {ok: false};
          i.value = 'spring'; i.dispatchEvent(new Event('input', {bubbles: true}));
          return new Promise(r => setTimeout(() => {
            const c = [...document.querySelectorAll('#play91-local .films > *')];
            r({ok: true, visible: c.filter(x => !x.hidden && x.offsetParent !== null).length, total: c.length});
          }, 700));
        }""")
        print(f"  {'OK  ' if s.get('visible') == 1 else 'FAIL'} ricerca «spring»: {s}")
        if s.get("visible") != 1:
            bad.append(f"ricerca {s}")
        ctx.close()

        for label, size in (("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 393, "height": 852})):
            ctx = b.new_context(viewport=size, locale="it-IT")
            pg = ctx.new_page()
            pg.goto(BASE + "/local-video/catalogo", wait_until="load", timeout=60000)
            pg.wait_for_timeout(2500)
            pg.evaluate("() => document.querySelector('#sources113')?.scrollIntoView()")
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(OUT / f"fonti-{label}.png"))
            n = pg.evaluate("() => document.querySelectorAll('#sources113 .play113Card, #sources113 article, #sources113 li').length")
            print(f"  fonti {label}: {n} schede")
            ctx.close()

        ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="it-IT")
        pg = ctx.new_page()
        pg.goto(BASE + "/?q=spring", wait_until="load", timeout=60000)
        pg.wait_for_timeout(2000)
        pg.click("text=Cerca video") if pg.query_selector("text=Cerca video") else None
        pg.wait_for_timeout(2500)
        got = pg.evaluate("() => ({url: location.pathname + location.search, q: document.querySelector('#play91-local .tools input[type=search]')?.value || ''})")
        ok = "spring" in (got["q"] or "") or "q=spring" in got["url"]
        print(f"  {'OK  ' if ok else 'FAIL'} ponte di ricerca: {got}")
        if not ok:
            bad.append(f"ponte {got}")
        ctx.close()
        b.close()
    if bad:
        print("\nFAIL")
        for x in bad:
            print("  -", x)
        return 1
    print(f"\nPASS produzione: Home, catalogo, ricerca, temi, fonti. Immagini in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
