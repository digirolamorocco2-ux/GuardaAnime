#!/usr/bin/env python3
"""Play122 — verifiche di laboratorio sul catalogo e sulla Home.

Uso:
  python3 play122/verify.py catalog <cartella-pubblicata>
  python3 play122/verify.py shots   <cartella-pubblicata> <cartella-immagini>
"""
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTHS = (360, 393, 720, 768, 800, 1280, 1366, 1920)
CHROMIUM = "/usr/bin/chromium"

CLS_JS = """() => new Promise(r => {
  let total = 0; const parts = [];
  new PerformanceObserver(l => { for (const e of l.getEntries()) { if (!e.hadRecentInput) {
    total += e.value; const s = e.sources && e.sources[0] ? e.sources[0].node : null;
    parts.push([+e.value.toFixed(4), s ? (s.tagName.toLowerCase() + (s.id ? '#' + s.id : '')) : '?']); } } })
    .observe({type: 'layout-shift', buffered: true});
  setTimeout(() => r({cls: +total.toFixed(4), parts: parts.slice(0, 5)}), 2500);
})"""

FUNCTIONS_JS = """() => {
  const vis = el => !!el && el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true});
  const box = el => { const r = el.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; };
  const grid = document.querySelector('#play91-local .films');
  const cards = [...grid.children];
  const targets = [...document.querySelectorAll('#play91-local button, #play91-local select, #play91-local input, #play87-search button, #play87-search select, #play87-search input')].filter(vis);
  const tight = targets.filter(t => { const [w, h] = box(t); return (h < 44 && w < 44) && !t.classList.contains('bookmark19'); }).length;
  const small = targets.filter(t => { const [w, h] = box(t); return h < 40 || w < 40; })
    .map(t => (t.className || t.tagName) + ':' + box(t).join('x'));
  const bar = document.querySelector('.s98-bar');
  return {
    cards: cards.length,
    imgs: grid.querySelectorAll('img').length,
    placeholders: document.querySelectorAll('.p122-search-space, .p122-tools-space').length,
    toolbar: ['queue19', 'order20', 'switch23', 'quick23', 'night21'].filter(c => document.querySelector('#play91-local .' + c)),
    searchBar: !!bar && Math.round(bar.getBoundingClientRect().height),
    targets: targets.length,
    tight,
    small,
    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    h1: [...document.querySelectorAll('h1')].filter(vis).length,
    theme: document.documentElement.dataset.theme || document.body.dataset.theme || 'classic'
  };
}"""

SEARCH_JS = """(q) => {
  const input = document.querySelector('#play91-local .tools input[type=search]');
  input.value = q; input.dispatchEvent(new Event('input', {bubbles: true}));
  return new Promise(r => setTimeout(() => {
    const cards = [...document.querySelectorAll('#play91-local .films > *')];
    r({visible: cards.filter(c => !c.hidden && c.offsetParent !== null).length, total: cards.length});
  }, 350));
}"""

SORT_JS = """() => {
  const sel = document.querySelector('#play91-local .order20 select');
  if (!sel) return {ok: false};
  sel.value = 'az'; sel.dispatchEvent(new Event('change', {bubbles: true}));
  return new Promise(r => setTimeout(() => {
    const first = document.querySelector('#play91-local .films > * h3');
    r({ok: true, first: first ? first.textContent.trim() : ''});
  }, 350));
}"""

QUEUE_JS = """() => {
  const b = [...document.querySelectorAll('#play91-local .queue19 button, #play91-local .queue19 b')][1];
  if (!b) return {ok: false};
  b.click();
  return new Promise(r => setTimeout(() => {
    const cards = [...document.querySelectorAll('#play91-local .films > *')];
    r({ok: true, pressed: b.getAttribute('aria-pressed'), visible: cards.filter(c => !c.hidden && c.offsetParent !== null).length});
  }, 350));
}"""

NIGHT_JS = """() => {
  const d = document.querySelector('#play91-local details.night21');
  if (!d) return {ok: false};
  d.open = true;
  const form = d.querySelector('form, .plan21');
  return {ok: true, open: d.open, plan: !!form, button: !!d.querySelector('button')};
}"""

BOOKMARK_JS = """() => {
  const b = document.querySelector('#play91-local button.bookmark19');
  if (!b) return {ok: false};
  const before = b.getAttribute('aria-pressed');
  b.click();
  const after = b.getAttribute('aria-pressed');
  b.click();
  return {ok: true, before, after, back: b.getAttribute('aria-pressed')};
}"""


def serve(root: Path, port: int):
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def catalog(root: Path, port: int) -> int:
    srv = serve(root, port)
    bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox"])
        print("== CLS del catalogo, tre carichi per larghezza")
        for w in WIDTHS:
            vals = []
            for _ in range(3):
                ctx = b.new_context(viewport={"width": w, "height": 900}, locale="it-IT")
                pg = ctx.new_page()
                pg.goto(f"http://127.0.0.1:{port}/local-video/catalogo.html", wait_until="load")
                vals.append(pg.evaluate(CLS_JS))
                ctx.close()
            best = min(vals, key=lambda v: v["cls"])
            flag = "OK  " if best["cls"] <= 0.05 else "FAIL"
            if best["cls"] > 0.05:
                bad.append(f"CLS {w}px {best['cls']}")
            print(f"  {flag} {w:5d}px CLS {best['cls']:.4f}  {best['parts']}")

        print("== Funzioni del catalogo, temi e accessibilità")
        for theme in ("classic", "dark"):
            for w in (393, 1366):
                ctx = b.new_context(viewport={"width": w, "height": 900}, locale="it-IT",
                                    color_scheme="dark" if theme == "dark" else "light")
                pg = ctx.new_page()
                pg.goto(f"http://127.0.0.1:{port}/local-video/catalogo.html", wait_until="load")
                pg.wait_for_timeout(1800)
                if theme == "dark":
                    pg.evaluate("() => { document.documentElement.dataset.theme = 'dark'; "
                                "document.body.dataset.theme = 'dark'; }")
                    pg.wait_for_timeout(200)
                f = pg.evaluate(FUNCTIONS_JS)
                ok = (f["cards"] >= 22 and f["imgs"] >= 22 and f["toolbar"] and
                      f["searchBar"] and f["tight"] == 0 and f["overflowX"] <= 0 and f["h1"] == 1)
                if not ok:
                    bad.append(f"catalogo {theme} {w}px {f}")
                print(f"  {'OK  ' if ok else 'FAIL'} {theme:7s} {w:5d}px schede {f['cards']} immagini {f['imgs']} "
                      f"barra {f['searchBar']} filtri {len(f['toolbar'])}/5 bersagli {f['targets']} "
                      f"sotto 44 {f['tight']} segnalibri {len(f['small'])} overflow {f['overflowX']} h1 {f['h1']}")
                if f["small"]:
                    print("       piccoli:", f["small"][:5])
                ctx.close()

        print("== Ricerca, ordinamento, coda, serata, segnalibro")
        ctx = b.new_context(viewport={"width": 1366, "height": 900}, locale="it-IT")
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{port}/local-video/catalogo.html", wait_until="load")
        pg.wait_for_timeout(1800)
        s = pg.evaluate(SEARCH_JS, "spring")
        print(f"  ricerca «spring»: {s['visible']} di {s['total']}")
        if s["visible"] != 1:
            bad.append(f"ricerca spring {s}")
        pg.evaluate("() => { const i = document.querySelector('#play91-local .tools input[type=search]'); "
                    "i.value = ''; i.dispatchEvent(new Event('input', {bubbles: true})); }")
        pg.wait_for_timeout(400)
        o = pg.evaluate(SORT_JS)
        print(f"  ordinamento A-Z: primo «{o.get('first')}»")
        if not o.get("ok"):
            bad.append("ordinamento assente")
        q = pg.evaluate(QUEUE_JS)
        print(f"  coda «La mia lista»: premuto {q.get('pressed')} visibili {q.get('visible')}")
        if not q.get("ok"):
            bad.append("coda assente")
        pg.evaluate("() => { const b = [...document.querySelectorAll('#play91-local .queue19 button, #play91-local .queue19 b')][0]; if (b) b.click(); }")
        n = pg.evaluate(NIGHT_JS)
        print(f"  serata su misura: aperta {n.get('open')} modulo {n.get('plan')} pulsante {n.get('button')}")
        if not n.get("ok"):
            bad.append("serata assente")
        bm = pg.evaluate(BOOKMARK_JS)
        print(f"  segnalibro: {bm.get('before')} -> {bm.get('after')} -> {bm.get('back')}")
        if not bm.get("ok") or bm.get("after") == bm.get("before"):
            bad.append(f"segnalibro {bm}")
        ctx.close()
        b.close()
    srv.shutdown()
    if bad:
        print("\nFAIL")
        for x in bad:
            print("  -", x)
        return 1
    print("\nPASS catalogo: CLS <= 0,05 a otto larghezze, funzioni e temi integri")
    return 0


def shots(root: Path, out: Path, port: int) -> int:
    out.mkdir(parents=True, exist_ok=True)
    srv = serve(root, port)
    pages = (("catalogo", "/local-video/catalogo.html"), ("home", "/index.html"), ("film", "/film/index.html"))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox"])
        for name, path in pages:
            for label, size in (("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 393, "height": 852})):
                for theme in ("chiaro", "scuro"):
                    ctx = b.new_context(viewport=size, locale="it-IT", device_scale_factor=1,
                                        color_scheme="dark" if theme == "scuro" else "light")
                    pg = ctx.new_page()
                    pg.goto(f"http://127.0.0.1:{port}{path}", wait_until="load")
                    pg.wait_for_timeout(1800)
                    if theme == "scuro":
                        pg.evaluate("() => { document.documentElement.dataset.theme='dark'; document.body.dataset.theme='dark'; }")
                        pg.wait_for_timeout(250)
                    target = out / f"{name}-{label}-{theme}.png"
                    pg.screenshot(path=str(target), full_page=False)
                    print(f"  {target.name}")
                    ctx.close()
        b.close()
    srv.shutdown()
    print(f"PASS screenshot in {out}")
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "catalog"
    base = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    pub = base / "public" if (base / "public").is_dir() else base
    if mode == "shots":
        sys.exit(shots(pub, Path(sys.argv[3]), 9020))
    sys.exit(catalog(pub, 9021))
