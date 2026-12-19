#!/usr/bin/env python3
"""Play122 — misure di caricamento: richieste, byte, risorse bloccanti, tempi.

Uso: python3 play122/perf.py <cartella-pubblicata> [etichetta]
"""
import json
import statistics
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROMIUM = "/usr/bin/chromium"
PAGE = "/local-video/catalogo.html"

TIMING_JS = """() => new Promise(r => {
  const out = {fcp: 0, lcp: 0};
  const nav = performance.getEntriesByType('navigation')[0];
  out.dom = nav ? Math.round(nav.domContentLoadedEventEnd) : 0;
  out.load = nav ? Math.round(nav.loadEventEnd) : 0;
  const fcp = performance.getEntriesByName('first-contentful-paint')[0];
  out.fcp = fcp ? Math.round(fcp.startTime) : 0;
  new PerformanceObserver(l => { const e = l.getEntries(); out.lcp = Math.round(e[e.length-1].startTime); })
    .observe({type: 'largest-contentful-paint', buffered: true});
  setTimeout(() => r(out), 2600);
})"""

BLOCKING_JS = """() => {
  const blockingCss = [...document.querySelectorAll('link[rel=stylesheet]')]
    .filter(l => !l.media || l.media === 'all')
    .map(l => (l.getAttribute('href') || '').split('/').pop());
  const head = [...document.querySelectorAll('head script[src]')];
  const blockingJs = head.filter(s => !s.defer && !s.async && s.type !== 'module')
    .map(s => (s.getAttribute('src') || '').split('/').pop());
  const all = [...document.querySelectorAll('link[rel=stylesheet]')].length;
  return {blockingCss: blockingCss.length, blockingCssNames: blockingCss,
          blockingJs: blockingJs.length, blockingJsNames: blockingJs,
          sheets: all};
}"""


def measure(root: Path, port: int, runs: int = 3) -> dict:
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), partial(Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    rows = []
    blocking = None
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox"])
        for _ in range(runs):
            ctx = b.new_context(viewport={"width": 1366, "height": 900}, locale="it-IT")
            pg = ctx.new_page()
            cdp = ctx.new_cdp_session(pg)
            cdp.send("Network.enable")
            stats = {"count": 0, "bytes": 0, "by": {}}
            finished = {}

            def on_req(ev):
                finished[ev["requestId"]] = ev.get("type", "Other")

            def on_done(ev):
                rid = ev["requestId"]
                size = ev.get("encodedDataLength", 0)
                kind = finished.get(rid, "Other")
                stats["count"] += 1
                stats["bytes"] += size
                stats["by"][kind] = [stats["by"].get(kind, [0, 0])[0] + 1,
                                     stats["by"].get(kind, [0, 0])[1] + size]

            cdp.on("Network.requestWillBeSent", on_req)
            cdp.on("Network.loadingFinished", on_done)
            pg.goto(f"http://127.0.0.1:{port}{PAGE}", wait_until="load")
            t = pg.evaluate(TIMING_JS)
            if blocking is None:
                blocking = pg.evaluate(BLOCKING_JS)
            rows.append({"req": stats["count"], "kb": round(stats["bytes"] / 1024, 1),
                         "by": {k: [v[0], round(v[1] / 1024, 1)] for k, v in stats["by"].items()},
                         **t})
            ctx.close()
        b.close()
    srv.shutdown()
    med = {k: statistics.median([r[k] for r in rows]) for k in ("req", "kb", "fcp", "lcp", "dom", "load")}
    med["by"] = rows[0]["by"]
    med["blocking"] = blocking
    med["runs"] = rows
    return med


if __name__ == "__main__":
    base = Path(sys.argv[1])
    pub = base / "public" if (base / "public").is_dir() else base
    label = sys.argv[2] if len(sys.argv) > 2 else base.name
    m = measure(pub, 9030)
    print(f"== {label}")
    print(f"   richieste {m['req']}  trasferito {m['kb']} KB  FCP {m['fcp']} ms  LCP {m['lcp']} ms  "
          f"DOM {m['dom']} ms  load {m['load']} ms")
    for k in sorted(m["by"], key=lambda x: -m["by"][x][1]):
        print(f"   {k:12s} {m['by'][k][0]:3d} richieste {m['by'][k][1]:8.1f} KB")
    bl = m["blocking"]
    print(f"   fogli di stile {bl['sheets']}, bloccanti {bl['blockingCss']}: {', '.join(bl['blockingCssNames'])}")
    print(f"   script bloccanti nel head {bl['blockingJs']}: {', '.join(bl['blockingJsNames']) or '-'}")
    print(json.dumps(m["runs"], ensure_ascii=False)[:400])
