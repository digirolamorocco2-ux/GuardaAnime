#!/usr/bin/env python3
"""Play121 — verifiche di laboratorio su /film/ (CLS) e sul design Play120.

Uso:
  python3 play121/verify.py film     <cartella-pubblicata>
  python3 play121/verify.py matrix   <cartella-pubblicata>
  python3 play121/verify.py headings <cartella-pubblicata>
"""
import json
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WIDTHS = (360, 393, 720, 768, 800, 1280, 1920)
FILM_WIDTHS = (360, 393, 720, 768, 800, 1280, 1366, 1920)
NO_H1 = ("/preferiti/", "/serie-tv/", "/cinema/", "/novita/", "/calendario/",
         "/prossimamente/", "/profilo/", "/play98/raccolta/")

CLS_JS = """() => new Promise(r => {
  let total = 0; const parts = [];
  new PerformanceObserver(l => { for (const e of l.getEntries()) { if (!e.hadRecentInput) {
    total += e.value; const s = e.sources && e.sources[0] ? e.sources[0].node : null;
    parts.push([+e.value.toFixed(4), s ? (s.tagName.toLowerCase() + (s.id ? '#' + s.id : '') +
      (s.className ? '.' + String(s.className).split(' ')[0] : '')) : '?']); } } })
    .observe({type: 'layout-shift', buffered: true});
  setTimeout(() => r({cls: +total.toFixed(4), parts: parts.slice(0, 6)}), 1300);
})"""

AUDIT_JS = open(Path(__file__).with_name("..") / "play120" / "lab.py", encoding="utf-8").read()
AUDIT_JS = AUDIT_JS.split('AUDIT_JS = """')[1].split('"""')[0]

HEAD_JS = """() => {
  const vis = el => !!el && el.checkVisibility && el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true});
  const heads = [...document.querySelectorAll('h1,h2,h3')].filter(vis)
    .map(h => h.tagName + ':' + (h.textContent || '').trim().slice(0, 42));
  const nav = [...document.querySelectorAll('nav')].filter(vis);
  return {
    h1: [...document.querySelectorAll('h1')].filter(vis).length,
    headings: heads.slice(0, 8),
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    navLinks: [...document.querySelectorAll('header a, header button, nav a, nav button')]
      .filter(vis).length,
    main: !!document.querySelector('main'),
    skip: !!document.querySelector('.play83Skip'),
  };
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root: Path, port: int):
    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.4)
    return srv


def browser():
    from playwright.sync_api import sync_playwright
    p = sync_playwright().start()
    b = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    return p, b


def theme_js(theme):
    return ("t => { document.documentElement.setAttribute('data-dr-theme', t);"
            " document.body.classList.toggle('dark', t !== 'classic'); }")


# ---------------------------------------------------------------- cineteca
def film(root: Path) -> int:
    srv = serve(root, 8971)
    p, b = browser()
    bad = 0
    print("== /film/ — CLS per larghezza (due caricamenti, si tiene il minore)")
    for w in FILM_WIDTHS:
        runs = []
        for _ in range(2):
            ctx = b.new_context(viewport={"width": w, "height": 900}, locale="it-IT")
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:8971/film/index.html", wait_until="load")
            runs.append(pg.evaluate(CLS_JS))
            ctx.close()
        best = min(runs, key=lambda r: r["cls"])
        flag = "OK " if best["cls"] <= 0.05 else "ATT"
        bad += best["cls"] > 0.05
        print(f"  {flag} {w:5d}px CLS {best['cls']:.4f}  {best['parts']}")

    print("== /film/ — funzioni (catalogo, filtri, guida, sala, ricerca)")
    ctx = b.new_context(viewport={"width": 1366, "height": 900}, locale="it-IT")
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8971/film/index.html", wait_until="load")
    pg.wait_for_timeout(1500)
    state = pg.evaluate("""() => ({
      cards: document.querySelectorAll('#grid .card').length,
      imgs: document.querySelectorAll('#grid img').length,
      guide: (() => { const g = document.getElementById('guide');
        return g ? [!g.hasAttribute('hidden'), getComputedStyle(g).visibility] : null; })(),
      room: (() => { const r = document.getElementById('room');
        return r ? !r.hasAttribute('hidden') : null; })(),
      genres: document.querySelectorAll('#genres button').length,
      filters: document.querySelectorAll('.filters button, .filters select').length,
    })""")
    print("  ", json.dumps(state, ensure_ascii=False))
    imgs = pg.evaluate("""() => { const out = {assolute: 0, conProporzione: 0, senzaContenitore: 0};
      for (const i of document.querySelectorAll('#grid img')) {
        const cs = getComputedStyle(i), box = i.parentElement ? getComputedStyle(i.parentElement) : null;
        if (cs.position === 'absolute') out.assolute++;
        if (box && box.aspectRatio && box.aspectRatio !== 'auto') out.conProporzione++;
        else out.senzaContenitore++;
      }
      return out; }""")
    print("   immagini del catalogo:", json.dumps(imgs))
    if imgs["assolute"] != state["imgs"] or imgs["conProporzione"] != state["imgs"]:
        print("  FAIL immagini fuori da un contenitore con proporzione fissa"); bad += 1
    if state["cards"] != 25:
        print("  FAIL card del catalogo:", state["cards"]); bad += 1
    if not (state["guide"] and state["guide"][0] and state["guide"][1] == "visible"):
        print("  FAIL guida non visibile"); bad += 1
    if state["room"] is not True:
        print("  FAIL sala non visibile"); bad += 1

    if state["genres"]:
        before = state["cards"]
        pg.click("#genres button:nth-child(2)")
        pg.wait_for_timeout(400)
        after = pg.evaluate("() => document.querySelectorAll('#grid .card').length")
        ok = after != before and after > 0
        print(f"  {'OK ' if ok else 'FAIL'} filtro genere: {before} -> {after} schede")
        bad += 0 if ok else 1
        pg.click("#genres button:first-child")
        pg.wait_for_timeout(300)

    pg.fill("#query", "Méliès")
    pg.wait_for_timeout(500)
    found = pg.evaluate("() => document.querySelectorAll('#grid .card').length")
    ok = 0 < found < 25
    print(f"  {'OK ' if ok else 'FAIL'} ricerca «Méliès»: {found} schede")
    bad += 0 if ok else 1

    pg.fill("#askGuide", "viaggi 1 minuto")
    pg.click("#askForm button")
    pg.wait_for_timeout(600)
    guide_out = pg.evaluate("() => (document.getElementById('guideResults') || {}).children?.length || 0")
    ok = guide_out > 0
    print(f"  {'OK ' if ok else 'FAIL'} guida: {guide_out} suggerimenti")
    bad += 0 if ok else 1
    ctx.close()
    b.close()
    p.stop()
    srv.shutdown()
    return bad


# ---------------------------------------------------------------- design
def matrix(root: Path) -> int:
    srv = serve(root, 8972)
    p, b = browser()
    bad = 0
    print("== Home Play120 — 7 larghezze x 2 temi (overflow, H1, contrasto, fascia, nav)")
    for theme in ("classic", "dark"):
        for w in WIDTHS:
            ctx = b.new_context(viewport={"width": w, "height": 900}, locale="it-IT")
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:8972/index.html", wait_until="load")
            pg.evaluate(theme_js(theme), theme)
            pg.wait_for_timeout(1200)
            head = pg.evaluate(HEAD_JS)
            audit = pg.evaluate("(" + AUDIT_JS + ")()")
            band = pg.evaluate("""() => { const s = document.querySelector('.play120Band');
              if (!s) return null; const r = s.getBoundingClientRect();
              const q = document.getElementById('p120q'), g = document.getElementById('p120go');
              return {w: Math.round(r.width), x: Math.round(r.x),
                      q: Math.round(q.getBoundingClientRect().height),
                      go: Math.round(g.getBoundingClientRect().height),
                      cats: s.querySelectorAll('.play120Cats a').length}; }""")
            problems = []
            if head["overflow"] > 0:
                problems.append(f"overflow {head['overflow']}px")
            if head["h1"] != 1:
                problems.append(f"h1={head['h1']}")
            if audit["contrastoTotale"] > 0:
                problems.append(f"contrasto {audit['contrastoTotale']}")
            if not band:
                problems.append("fascia assente")
            else:
                if band["w"] > w:
                    problems.append(f"fascia {band['w']}px > {w}")
                if band["q"] < 44 or band["go"] < 44:
                    problems.append(f"controlli {band['q']}/{band['go']}px")
                if band["cats"] != 6:
                    problems.append(f"categorie {band['cats']}")
            if head["navLinks"] < 5:
                problems.append(f"nav {head['navLinks']} voci")
            if not head["main"]:
                problems.append("main assente")
            if not head["skip"]:
                problems.append("salto assente")
            bad += bool(problems)
            tag = "OK " if not problems else "ATT"
            print(f"  {tag} {theme:7s} {w:5d}px " +
                  (", ".join(problems) if problems else
                   f"fascia {band['w']}x? controlli {band['q']}/{band['go']} nav {head['navLinks']} contrasto 0"))
            ctx.close()

    print("== Home -> catalogo: ponte ?q=")
    for w in (393, 1280):
        ctx = b.new_context(viewport={"width": w, "height": 900}, locale="it-IT")
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:8972/index.html", wait_until="load")
        pg.wait_for_timeout(1200)
        pg.fill("#p120q", "spring")
        pg.click("#p120go")
        pg.wait_for_load_state("load")
        pg.wait_for_timeout(1200)
        url = pg.url
        val = pg.evaluate("() => (document.getElementById('play87-q') || {}).value || ''")
        results = pg.evaluate("""() => { const c = document.getElementById('play87-results') ||
          document.querySelector('[id$="results"]'); return c ? c.querySelectorAll('a,article,li').length : -1; }""")
        ok = "q=spring" in url and val == "spring" and results != 0
        print(f"  {'OK ' if ok else 'FAIL'} {w}px -> {url.split('8972')[1]} | input «{val}» | risultati {results}")
        bad += 0 if ok else 1
        ctx.close()

    print("== Catalogo: filtro rapido e ricerca esistente non toccati")
    ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="it-IT")
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8972/local-video/catalogo.html", wait_until="load")
    pg.wait_for_timeout(1500)
    base = pg.evaluate("() => document.querySelectorAll('#play87-results > *').length")
    statiche = pg.evaluate("() => document.querySelectorAll('.films > *').length")
    print(f"   schede statiche: {statiche}, risultati di ricerca iniziali: {base}")
    if statiche < 10:
        print("  FAIL il catalogo statico non è popolato"); bad += 1
    pg.fill("#play87-q", "spring")
    pg.wait_for_timeout(900)
    after = pg.evaluate("() => document.querySelectorAll('#play87-results > *').length")
    ok = after > 0
    print(f"  {'OK ' if ok else 'FAIL'} ricerca catalogo «spring»: {base} -> {after} risultati")
    if not ok:
        bad += 1
    pg.fill("#play87-q", "")
    pg.wait_for_timeout(700)
    svuotato = pg.evaluate("() => document.querySelectorAll('#play87-results > *').length")
    ok = svuotato == 0
    print(f"  {'OK ' if ok else 'FAIL'} svuotando la ricerca i risultati spariscono: {svuotato}")
    bad += 0 if ok else 1
    ctx.close()

    b.close()
    p.stop()
    srv.shutdown()
    return bad


# ---------------------------------------------------------------- H1
def headings(root: Path) -> int:
    srv = serve(root, 8973)
    p, b = browser()
    bad = 0
    print("== Percorsi senza H1 — struttura semantica")
    for path in NO_H1:
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="it-IT")
        pg = ctx.new_page()
        pg.goto("http://127.0.0.1:8973" + path, wait_until="load")
        pg.wait_for_timeout(1000)
        info = pg.evaluate("""() => {
          const vis = el => el.checkVisibility && el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true});
          const hs = [...document.querySelectorAll('h1,h2,h3,h4')].filter(vis);
          const counts = {h1: 0, h2: 0, h3: 0, h4: 0};
          for (const h of hs) counts[h.tagName.toLowerCase()]++;
          const first = hs[0] ? hs[0].tagName + ':' + hs[0].textContent.trim().slice(0, 50) : null;
          const dups = {};
          for (const h of hs) { const t = h.textContent.trim().toLowerCase(); if (t) dups[t] = (dups[t] || 0) + 1; }
          return {counts, first, dup: Object.entries(dups).filter(([, n]) => n > 1).map(([t]) => t.slice(0, 40)),
                  main: !!document.querySelector('main'), labelledby: [...document.querySelectorAll('[aria-labelledby]')]
                    .filter(e => !document.getElementById(e.getAttribute('aria-labelledby'))).length};
        }""")
        problems = []
        if info["counts"]["h1"] != 1:
            problems.append(f"h1={info['counts']['h1']}")
        if info["counts"]["h2"] == 0 and info["counts"]["h3"] == 0:
            info["nota"] = "una sola intestazione: pagina a blocco unico" 
        if info["dup"]:
            problems.append("titoli duplicati: " + "; ".join(info["dup"]))
        if info["labelledby"]:
            problems.append(f"{info['labelledby']} aria-labelledby rotti")
        if not info["main"]:
            problems.append("main assente")
        bad += bool(problems)
        print(f"  {'OK ' if not problems else 'ATT'} {path:22s} {info['counts']} | {info['first']}" +
              ("" if not problems else " | " + ", ".join(problems)) +
              (" | nota: " + info["nota"] if info.get("nota") else ""))
        ctx.close()
    b.close()
    p.stop()
    srv.shutdown()
    return bad


if __name__ == "__main__":
    mode = sys.argv[1]
    root = Path(sys.argv[2])
    fn = {"film": film, "matrix": matrix, "headings": headings}[mode]
    sys.exit(1 if fn(root) else 0)
