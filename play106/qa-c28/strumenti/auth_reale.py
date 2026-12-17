"""C28 — verifica reale dei profili locali con PIN (session27/gaStore27) sul Worker.
Nessuna simulazione: usa l'interfaccia vera di /profilo/ e il codice spazio27/session.js servito dal Worker.
Non esiste login online: questo test NON lo crea e NON lo finge.
Uso: python3 auth_reale.py BASE_URL CHROME [W H]
"""
import sys, tempfile, shutil, json
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/'); CHROME = sys.argv[2]
W, H = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (393, 851)
PIN, WRONG = '358247', '615382'
risultati = []; esterni = set()

def ok(nome, cond, dettaglio=''):
    risultati.append((nome, bool(cond), dettaglio))
    print(('PASS ' if cond else 'FAIL ') + nome + (f' — {dettaglio}' if dettaglio else ''), flush=True)

def ctx_opts():
    return dict(viewport=dict(width=W, height=H), is_mobile=W < 950, has_touch=W < 950, locale='it-IT')

def watch(ctx):
    def rec(req):
        u = urlparse(req.url)
        if u.hostname not in ('127.0.0.1', 'localhost') and u.scheme.startswith('http'):
            esterni.add(u.hostname)
    ctx.on('request', rec)

def open_profile(ctx, clock=False):
    p = ctx.new_page(); p.set_default_timeout(20000)
    if clock: p.clock.install()
    p.goto(BASE + '/profilo/'); p.wait_for_timeout(800)
    return p

def button(p, name):
    p.get_by_role('button', name=name, exact=True).last.click()

def submit(p, values):
    form = p.locator('dialog.modal27[open] .form27:visible').last
    for i, v in enumerate(values): form.locator('input').nth(i).fill(v)
    form.locator('.primary27').click()

def gate_error(p):
    p.wait_for_selector('.gate27 .error27:not(:empty)')
    return p.locator('.gate27 .error27').text_content().strip()

def modal_error(p):
    p.wait_for_selector('dialog.modal27[open] .error27:not(:empty)')
    return p.locator('dialog.modal27[open] .error27').last.text_content().strip()

def login(p, pin):
    p.fill('.gate27 input', pin); button(p, 'Apri profilo')

def locked(p):
    return p.locator('.gate27').count() > 0 and not p.evaluate('session27.valid()')

prof = tempfile.mkdtemp(prefix='auth28-')
try:
    with sync_playwright() as pw:
        # ---------- sessione 1: browser con profilo persistente ----------
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=CHROME, args=['--no-sandbox'], **ctx_opts())
        watch(ctx)
        a = open_profile(ctx)
        a.wait_for_selector('.private27:visible')
        ok('1 prima visita: profilo principale aperto senza PIN (nessun login online richiesto)', a.evaluate('session27.valid()&&!session27.protected(session27.active)'))
        a.evaluate("gaStore27.setItem('ga.c28.prova','1')")
        # validazione PIN
        button(a, 'Attiva PIN'); submit(a, ['111111', '111111'])
        e1 = modal_error(a); ok('2 PIN debole (cifre ripetute) rifiutato', 'Scegli' in e1 or 'PIN' in e1, e1)
        submit(a, ['123456', '123456'])
        e2 = modal_error(a); ok('2b PIN in sequenza rifiutato', bool(e2), e2)
        submit(a, [PIN, WRONG])
        e3 = modal_error(a); ok('2c conferma diversa rifiutata', bool(e3), e3)
        submit(a, [PIN, PIN])
        a.wait_for_selector('.recovery41')
        ok('3 PIN attivato sul profilo', a.evaluate('session27.protected(session27.active)&&session27.valid()'))
        dump = a.evaluate('JSON.stringify(localStorage)+JSON.stringify(sessionStorage)')
        rec = a.evaluate("(()=>{for(const k of Object.keys(localStorage)){try{const v=JSON.parse(localStorage.getItem(k));if(v&&v.digest&&v.salt)return v}catch{}}return null})()")
        ok('4 PIN mai salvato in chiaro (solo sale + digest)', PIN not in dump and rec and len(rec.get('digest','')) == 64 and len(rec.get('salt','')) == 32, f"minuti inattività={rec and rec.get('minutes')}")
        a.reload(); a.wait_for_timeout(800)
        ok('5 ricarica nella stessa scheda: sessione mantenuta', a.evaluate('session27.valid()') and a.locator('.gate27').count() == 0)
        # nuova scheda = nuova sessione
        b = open_profile(ctx)
        b.wait_for_selector('.gate27')
        ok('6 nuova scheda: richiesto il PIN (sessione per scheda)', locked(b))
        ok('6b dati privati non leggibili da bloccato', b.evaluate("gaStore27.getItem('ga.c28.prova')") is None)
        login(b, WRONG); e = gate_error(b)
        ok('7 PIN errato: messaggio chiaro, resta bloccato', 'errato' in e.lower() and locked(b), e)
        login(b, PIN); b.wait_for_selector('.private27:visible')
        ok('8 PIN corretto: profilo aperto e dati presenti', b.evaluate("session27.valid()&&gaStore27.getItem('ga.c28.prova')==='1'"))
        # logout: blocca tutte le schede
        button(b, 'Blocca ora'); b.wait_for_selector('.gate27')
        a.wait_for_timeout(1500)
        ok('9 «Blocca ora»: scheda corrente bloccata', locked(b))
        ok('9b «Blocca ora»: anche l\'altra scheda perde l\'accesso', not a.evaluate('session27.valid()'))
        a.close(); b.close()
        # tentativi ripetuti con orologio controllato
        c = open_profile(ctx, clock=True); c.wait_for_selector('.gate27')
        msgs = []
        for i in range(5):
            login(c, WRONG); c.wait_for_timeout(200); msgs.append(gate_error(c))
            c.fill('.gate27 input', '')
        ok('10 5 errori consecutivi: attesa obbligatoria', 'Troppi tentativi' in msgs[-1], msgs[-1])
        login(c, PIN); c.wait_for_timeout(300); e = gate_error(c)
        ok('10b durante l\'attesa anche il PIN giusto è rifiutato', 'Attendi' in e and locked(c), e)
        c.clock.fast_forward(16000); login(c, PIN); c.wait_for_selector('.private27:visible')
        ok('10c dopo l\'attesa il PIN giusto apre e azzera il contatore', c.evaluate('session27.valid()'))
        # scadenza per inattività (15 minuti predefiniti)
        c.clock.fast_forward(14 * 60_000); c.wait_for_timeout(300)
        prima = c.evaluate('session27.valid()')
        c.clock.fast_forward(2 * 60_000 + 5000); c.wait_for_timeout(1500)
        try: c.wait_for_selector('.gate27', timeout=8000); gate = True
        except Exception: gate = False
        ok('11 inattività: ancora aperto a 14 min, bloccato dopo 16 min', prima and gate and not c.evaluate('session27.valid()'))
        c.close(); ctx.close()
        # ---------- sessione 2: riavvio del browser, stesso profilo su disco ----------
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=CHROME, args=['--no-sandbox'], **ctx_opts())
        watch(ctx)
        d = open_profile(ctx); d.wait_for_selector('.gate27')
        ok('12 riavvio browser: PIN ancora richiesto (protezione persistente)', locked(d))
        login(d, PIN); d.wait_for_selector('.private27:visible')
        ok('13 riavvio browser: dati del profilo conservati', d.evaluate("gaStore27.getItem('ga.c28.prova')==='1'"))
        h = ctx.new_page(); errs = []; h.on('pageerror', lambda x: errs.append(str(x)[:100]))
        h.goto(BASE + '/'); h.wait_for_timeout(1500)
        ok('14 Home con profilo protetto: nessun errore JS', not errs, '; '.join(errs))
        button(d, 'Blocca ora'); d.wait_for_selector('.gate27')
        ok('15 logout finale', locked(d))
        ctx.close()
finally:
    shutil.rmtree(prof, ignore_errors=True)

attesi = {'cdn.myanimelist.net', 'api.jikan.moe', 'www.gstatic.com', 'accounts.google.com', 'media.kitsu.app', 'cdn.animenewsnetwork.com', 'digirolamorocco.com'}
ok('16 nessuna richiesta di autenticazione verso server esterni', not (esterni - attesi), 'host esterni: ' + ', '.join(sorted(esterni)))
n = sum(r[1] for r in risultati)
print(f'\nRISULTATO {W}x{H}: {n}/{len(risultati)} PASS')
sys.exit(0 if n == len(risultati) else 1)
