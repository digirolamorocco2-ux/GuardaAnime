"""Play124 — matrice del guscio: pagine reali x larghezze x temi."""
import json, sys, threading, functools, http.server, socketserver
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve()
WIDTHS = [360, 393, 720, 768, 800, 1280, 1366, 1920]
PAGES = ['/', '/film/', '/serie-tv/', '/anime/', '/local-video/catalogo.html',
         '/local-video/episodi.html', '/local-video/spring.html', '/guarda/',
         '/profilo/', '/preferiti/', '/novita/', '/calendario/']
import os
PORT = int(os.environ.get('P124_PORT','0')) or 0
if not PORT:
    import socket
    _s=socket.socket(); _s.bind(('127.0.0.1',0)); PORT=_s.getsockname()[1]; _s.close()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{PORT}'

PROBE = """() => {
  const s=document.getElementById('p124shell')||document.getElementById('p123mast');
  if(!s)return {shell:false};
  const t=s.querySelector('.p124title'), n=s.querySelector('.p124nav,.p123links');
  const r=x=>x?x.getBoundingClientRect():null;
  const vis=[...t.querySelectorAll('span')].filter(x=>x.checkVisibility()).map(x=>x.textContent.trim());
  const small=[...s.querySelectorAll('a,button,summary')].filter(a=>{
    const b=a.getBoundingClientRect(); return b.width>0&&b.height>0&&b.height<44&&!a.closest('.p124more div');}).length;
  const tr=r(t), nr=r(n);
  return {shell:true, titles:vis.length, title:vis[0]||'', sub:(s.querySelector('.p124sub')||{}).textContent||'',
    clipped: t? t.scrollWidth > t.clientWidth+1 : true,
    overlap: (tr&&nr)? (tr.right>nr.left+1 && Math.abs(tr.top-nr.top)<24) : false,
    navH: nr?Math.round(nr.height):0, small, ov: document.documentElement.scrollWidth-window.innerWidth};
}"""

res = {'runs': [], 'issues': []}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for path in PAGES:
        for w in WIDTHS:
            for theme in ('light', 'dark'):
                ctx = b.new_context(viewport={'width': w, 'height': 900}, locale='it-IT')
                pg = ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:90]))
                pg.goto(BASE + path, wait_until='load', timeout=60000); pg.wait_for_timeout(400)
                if theme == 'dark':
                    pg.evaluate("() => { document.documentElement.dataset.drTheme='dark'; document.documentElement.dataset.theme='dark'; }")
                    pg.wait_for_timeout(200)
                r = pg.evaluate(PROBE); r.update({'path': path, 'w': w, 'theme': theme, 'errors': errs})
                bad = (not r.get('shell')) or r.get('titles') != 1 or r.get('clipped') or r.get('overlap') \
                      or r.get('ov', 0) > 0 or r.get('small', 0) > 0 or errs
                r['pass'] = not bad
                res['runs'].append(r)
                if bad:
                    res['issues'].append({k: r.get(k) for k in ('path', 'w', 'theme', 'titles', 'clipped', 'overlap', 'ov', 'small', 'errors')})
                ctx.close()
    b.close()
srv.shutdown()
res['summary'] = {'total': len(res['runs']), 'pass': sum(1 for r in res['runs'] if r['pass'])}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(res['summary']))
for i in res['issues'][:8]: print(' -', i)
