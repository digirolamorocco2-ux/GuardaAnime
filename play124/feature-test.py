"""Play124 — verifica delle funzioni nuove su server locale, solo loopback."""
import json, sys, threading, functools, http.server, socketserver
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve()
PORT = 8741
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{PORT}'
res = {'cases': [], 'summary': {}}
def case(name, ok, detail=''):
    res['cases'].append({'name': name, 'pass': bool(ok), 'detail': detail})

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1366, 'height': 900}, locale='it-IT')
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:100]))
    pg.on('console', lambda m: errs.append(m.text[:100]) if m.type == 'error' else None)
    pg.goto(BASE + '/', wait_until='load', timeout=60000); pg.wait_for_timeout(800)

    # 1. Etichette lingua
    badges = pg.evaluate("""() => [...document.querySelectorAll('#p123sources .p124b')]
      .filter(e => e.checkVisibility()).map(e => e.textContent.trim())""")
    case('etichette visibili', len(badges) >= 14, f'{len(badges)} etichette')
    case('audio e Italia distinti', any('Audio IT' in x for x in badges) and any('Italia' in x for x in badges), '')

    # 2. Filtro lingua: ordine, stato, memoria
    def first_visual():
        return pg.evaluate("""() => { const arts=[...document.querySelectorAll('#p123sources article')];
          arts.sort((a,b)=>(+getComputedStyle(a).order)-(+getComputedStyle(b).order));
          const m=arts[0].querySelector('.p123meta');
          const tipo=(m.textContent.match(/Serie|Stagione|Episodio|Riassunto|Fumetto/g)||[''])[0];
          const ling=[...arts[0].querySelectorAll('.p124b')].map(b=>b.textContent.trim()).join('/');
          return tipo + ' ' + ling; }""")
    first_it = first_visual()
    pg.click('.p124filter button[data-lang=en]'); pg.wait_for_timeout(300)
    first_en = first_visual()
    pressed = pg.evaluate("() => document.querySelector('.p124filter button[data-lang=en]').getAttribute('aria-pressed')")
    case('filtro EN riordina', 'Sottotitoli EN' in first_en and pressed == 'true', f'IT:{first_it} → EN:{first_en}')
    pg.reload(wait_until='load'); pg.wait_for_timeout(600)
    kept = pg.evaluate("() => document.querySelector('.p124filter button[data-lang=en]').getAttribute('aria-pressed')")
    case('filtro ricordato dopo ricarica', kept == 'true', '')

    # 3. Suggerimenti con meta e azione di ricerca
    pg.fill('#p120q', 'gundam'); pg.wait_for_timeout(500)
    hints = pg.evaluate("""() => { const h=document.getElementById('p123hints');
      return {hidden:h.hidden, rows:[...h.children].map(a=>({t:a.textContent.trim().slice(0,40), kind:a.dataset.p124Kind||'', meta:a.dataset.p124Meta||''})),
      action:[...h.children].filter(a=>a.dataset.p124Kind==='action').map(a=>a.getAttribute('href'))}; }""")
    case('suggerimenti mostrati', not hints['hidden'] and len(hints['rows']) >= 3, f"{len(hints['rows'])} righe")
    case('suggerimenti con meta', sum(1 for r in hints['rows'] if r['meta']) >= 2, '')
    case('azione cerca nel catalogo', bool(hints['action']) and 'q=gundam' in hints['action'][0], str(hints['action'][:1]))
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(150)
    act = pg.evaluate("() => document.getElementById('p120q').getAttribute('aria-activedescendant')")
    case('tastiera sui suggerimenti', bool(act), str(act))
    pg.keyboard.press('Escape')

    # 4. Raccomandazioni: nascoste all'avvio, visibili con cronologia locale
    hidden0 = pg.evaluate("() => document.getElementById('p124picks').hidden")
    case('raccomandazioni nascoste senza dati', hidden0 is True, '')
    pg.evaluate("""() => { const cards=[...document.querySelectorAll('#ga17home .film17')].slice(0,2)
      .map(c=>(c.dataset.kind||'')+'|'+(c.querySelector('h3')||{}).textContent);
      localStorage.setItem('play124.seen', JSON.stringify(cards)); }""")
    pg.reload(wait_until='load'); pg.wait_for_timeout(700)
    picks = pg.evaluate("""() => { const r=document.getElementById('p124picks');
      return {hidden:r.hidden, cards:r.querySelectorAll('.film17').length}; }""")
    case('raccomandazioni con preferenze locali', picks['hidden'] is False and picks['cards'] >= 2, f"{picks['cards']} schede")

    case('nessun errore JS', not errs, '; '.join(errs[:3]))
    ctx.close(); b.close()
srv.shutdown()
res['summary'] = {'pass': sum(1 for c in res['cases'] if c['pass']), 'total': len(res['cases'])}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'funzioni-play124.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
for c in res['cases']:
    print(('PASS ' if c['pass'] else 'FAIL ') + c['name'] + ((' — ' + c['detail']) if c['detail'] else ''))
print(res['summary'])
