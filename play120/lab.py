"""Laboratorio locale Play120: rende la build fedele alla produzione e misura.

In produzione `/play93/r.css` lo genera il Worker concatenando i livelli di
DESIGN93; in locale quel file non esiste, quindi ogni misura fatta sulla sola
cartella statica ignora lo strato grafico principale. `build` ricostruisce
r.css nell'ordine dichiarato in `play73-entry.mjs` e punta il link al file
statico; `snapshot` misura CLS, contrasto, dimensioni e stili calcolati.

Uso:
  python3 play120/lab.py build    <stage> <labdir>
  python3 play120/lab.py snapshot <labdir> <out.json>
  python3 play120/lab.py compare  <base.json> <cand.json>
"""
import json
import re
import shutil
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGES = [
    "/index.html",
    "/local-video/catalogo.html",
    "/anime/index.html",
    "/serie-tv/index.html",
    "/film/index.html",
    "/novita/index.html",
]

CLS_JS = """() => new Promise(resolve => {
  let total = 0;
  const parts = [];
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) {
      if (!e.hadRecentInput) {
        total += e.value;
        const s = e.sources && e.sources[0] ? e.sources[0].node : null;
        const path = s ? (s.tagName.toLowerCase() + (s.id ? '#' + s.id : '') +
          (s.className ? '.' + (s.className || '').toString().trim().split(/[ \t]+/).join('.') : '')) : null;
        parts.push([Math.round(e.value * 10000) / 10000, path]);
      }
    }
  }).observe({type: 'layout-shift', buffered: true});
  const done = () => resolve({cls: Math.round(total * 10000) / 10000, shifts: parts.slice(0, 8)});
  if (document.readyState === 'complete') setTimeout(done, 1200);
  else addEventListener('load', () => setTimeout(done, 1200));
})"""

SNAP_JS = """() => {
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    const c = getComputedStyle(el);
    out.push([el.tagName, el.id, (el.className || '').toString().slice(0, 40),
      c.color, c.backgroundColor, c.fontSize, c.fontWeight, c.textTransform, c.display].join('|'));
  }
  return out;
}"""

AUDIT_JS = """() => {
  const rgba = c => {
    const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null;
    const p = m[1].split(',').map(Number);
    return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
  };
  const rel = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const lumOf = rgb => 0.2126 * rel(rgb[0]) + 0.7152 * rel(rgb[1]) + 0.0722 * rel(rgb[2]);
  const blend = (fg, bg) => [0, 1, 2].map(i => fg[i] * fg[3] + bg[i] * (1 - fg[3]));
  const bgOf = el => {
    const chain = [];
    let n = el;
    while (n && n !== document.documentElement) {
      const s = getComputedStyle(n);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = rgba(s.backgroundColor);
      if (c && c[3] > 0) chain.push(c);
      n = n.parentElement;
    }
    let base = [255, 255, 255, 1];
    for (let i = chain.length - 1; i >= 0; i--) base = blend(chain[i], base).concat(1);
    return base;
  };
  const pathOf = el => {
    const bits = [];
    let n = el;
    for (let i = 0; n && i < 4; i++, n = n.parentElement) {
      bits.unshift(n.tagName.toLowerCase() + (n.id ? '#' + n.id : '') +
        (n.className ? '.' + (n.className || '').toString().trim().split(/[ \\t]+/).join('.') : ''));
    }
    return bits.join(' > ');
  };
  const low = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!el.textContent || !el.textContent.trim() || el.children.length) continue;
    if (el.checkVisibility && !el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    const c = getComputedStyle(el);
    if (parseFloat(c.fontSize) < 12) continue;
    const fg = rgba(c.color); if (!fg) continue;
    const bg = bgOf(el); if (bg === null) continue;
    const text = blend(fg, bg);
    const l1 = lumOf(text), l2 = lumOf(bg);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    if (ratio < 4.5) low.push([Math.round(ratio * 100) / 100, c.color, pathOf(el)]);
  }
  return {
    h1: document.querySelectorAll('h1').length,
    imgs: document.images.length,
    imgsSenzaDimensioni: [...document.images].filter(i => !i.getAttribute('width') || !i.getAttribute('height')).length,
    contrasto: low.slice(0, 12),
    contrastoTotale: low.length,
    css: [...document.querySelectorAll('link[rel=stylesheet]')].length,
    script: [...document.querySelectorAll('script[src]')].length,
  };
}"""


def build(stage: Path, lab: Path) -> None:
    lab.mkdir(parents=True, exist_ok=True)
    shutil.copytree(stage, lab, dirs_exist_ok=True)
    entry = (lab / "play73-entry.mjs").read_text(encoding="utf-8")
    m = re.search(r'const LAYERS93=\[([^\]]*)\];.*?const DESIGN93=\[([^\]]*)\]', entry, re.S)
    assert m, "DESIGN93 non trovato"
    layers = re.findall(r'"([^"]+)"', m.group(1))
    design = re.findall(r'"([^"]+)"', m.group(2))
    webroot = lab / "public"
    files = [f"/play{n}/refine.css" for n in layers] + design
    css = []
    for f in files:
        p = webroot / f.lstrip("/")
        assert p.is_file(), f
        css.append(p.read_text(encoding="utf-8"))
    (webroot / "play93").mkdir(exist_ok=True)
    (webroot / "play93" / "r.css").write_text("\n".join(css), encoding="utf-8")
    n = 0
    for html in webroot.rglob("*.html"):
        t = html.read_text(encoding="utf-8")
        t2 = re.sub(r'href="/play93/r\.css\?[^"]*"', 'href="/play93/r.css"', t)
        if t2 != t:
            html.write_text(t2, encoding="utf-8")
            n += 1
    print(f"PASS lab build: r.css da {len(files)} livelli, {n} pagine ripuntate")


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(lab: Path, port: int):
    handler = partial(Quiet, directory=str(lab / "public"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def snapshot(lab: Path, out: Path) -> None:
    from playwright.sync_api import sync_playwright

    srv = serve(lab, 8901)
    time.sleep(0.5)
    data = {"pages": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        ctx = browser.new_context(viewport={"width": 1366, "height": 900}, locale="it-IT")
        for path in PAGES:
            pg = ctx.new_page()
            pg.goto("http://127.0.0.1:8901" + path, wait_until="load")
            cls = pg.evaluate(CLS_JS)
            audit = pg.evaluate(AUDIT_JS)
            snap = pg.evaluate(SNAP_JS)
            data["pages"][path] = {"cls": cls, "audit": audit, "style": snap}
            print(f"  {path}: CLS {cls['cls']}, h1 {audit['h1']}, "
                  f"img senza dim {audit['imgsSenzaDimensioni']}, contrasto {audit['contrastoTotale']}")
            pg.close()
        browser.close()
    srv.shutdown()
    out.write_text(json.dumps(data), encoding="utf-8")
    print(f"PASS snapshot in {out}")


def compare(base: Path, cand: Path) -> int:
    a = json.loads(base.read_text())["pages"]
    b = json.loads(cand.read_text())["pages"]
    problems = 0
    for path in a:
        if path not in b:
            print(f"MANCA {path}"); problems += 1; continue
        ca, cb = a[path], b[path]
        from collections import Counter
        ka, kb = Counter(ca["style"]), Counter(cb["style"])
        diff = [(k, ka[k], kb[k]) for k in set(ka) | set(kb) if ka[k] != kb[k]]
        dcls = round(cb["cls"]["cls"] - ca["cls"]["cls"], 4)
        ok = dcls <= 0.01 and cb["audit"]["contrastoTotale"] <= ca["audit"]["contrastoTotale"]
        print(f"{'OK ' if ok else 'ATT'} {path}: CLS {ca['cls']['cls']} -> {cb['cls']['cls']} ({dcls:+}), "
              f"stili diversi {len(diff)}/{len(ka)}, "
              f"contrasto {ca['audit']['contrastoTotale']} -> {cb['audit']['contrastoTotale']}, "
              f"img senza dim {ca['audit']['imgsSenzaDimensioni']} -> {cb['audit']['imgsSenzaDimensioni']}")
        for k, na, nb in sorted(diff, key=lambda z: -abs(z[1] - z[2]))[:6]:
            print(f"    {na}x -> {nb}x  {k[:110]}")
        if not ok:
            problems += 1
    return problems


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "snapshot":
        snapshot(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "compare":
        sys.exit(1 if compare(Path(sys.argv[2]), Path(sys.argv[3])) else 0)
    else:
        raise SystemExit(__doc__)
