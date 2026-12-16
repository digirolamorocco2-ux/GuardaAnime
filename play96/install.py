"""Play96: integra nel catalogo Play SOLO le opere approvate dal Rights Desk.
Uso: python3 play96/install.py <release_root> <catalog96.json>
 - Ogni opera viene rivalutata con rules.py (autorevole): stato approvato/pubblicato + modalita non bloccata.
 - player_interno solo se il file e GIA presente in public/ con lo stesso SHA-256; altrimenti -> link.
   Play96 non scarica, copia o incorpora video.
 - Pubblica /play96/scopri/ (IT/EN/ES) e /play96/catalog96-public.json senza dati interni
   (revisori, note, storico, riferimenti contrattuali).
"""
import hashlib, html, json, sys
from pathlib import Path
here = Path(__file__).parent; sys.path.insert(0, str(here))
import rules

root, src = Path(sys.argv[1]), Path(sys.argv[2]); pub = root / 'public'
data = json.loads(src.read_text())
assert data.get('format') == 'castle-house-play96', 'formato export non riconosciuto'
year = int(data.get('year_rules') or 2026)

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''): h.update(ch)
    return h.hexdigest()

local = {}
for p in (pub / 'local-video').glob('*.webm'):
    local.setdefault('pending', []).append(p)
def find_local(digest):
    if not digest: return None
    for p in local.get('pending', []):
        if p.stat().st_size < 30_000_000 and sha(p) == digest: return '/local-video/' + p.name
    return None

PUBLIC = ('title', 'type', 'year', 'provider', 'it', 'en', 'es', 'keywords', 'license', 'license_url', 'credit', 'source_url', 'official_url')
published, skipped = [], []
for w in data.get('works', []):
    if w.get('status') not in ('approvato', 'pubblicato'):
        skipped.append((w.get('title'), 'stato ' + str(w.get('status')))); continue
    ev = rules.evaluate(w, {'year': year, 'commercialSite': True})
    if ev['mode'] == 'bloccato':
        skipped.append((w.get('title'), 'bloccato dalle regole: ' + ' '.join(ev['why']))); continue
    if not [u for u in (w.get('evidence_urls') or []) if str(u).startswith('https://')]:
        skipped.append((w.get('title'), 'senza prove')); continue
    mode, media = ev['mode'], None
    if mode == 'player_interno':
        media = find_local(w.get('media_sha256'))
        if not media:
            mode = 'link_ufficiale' if (w.get('official_url') or w.get('source_url')) else None
            if not mode:
                skipped.append((w.get('title'), 'player consentito ma file assente e nessun link')); continue
    item = {k: w.get(k) for k in PUBLIC if w.get(k) not in (None, '', [])}
    item['mode'] = mode
    if media: item['media'] = media
    if w.get('type') == 'serie':
        item['seasons'] = [{'number': s.get('number'), 'title': s.get('title') or '',
                            'episodes': [{'number': e.get('number'), 'title': e.get('title') or '', 'official_url': e.get('official_url')}
                                         for e in (s.get('episodes') or []) if str(e.get('official_url') or '').startswith('https://')]}
                           for s in sorted(w.get('seasons') or [], key=lambda s: s.get('number') or 0)]
    published.append(item)

out = pub / 'play96'; (out / 'scopri').mkdir(parents=True, exist_ok=True)
(out / 'catalog96-public.json').write_text(json.dumps({'generated_from': 'Rights Desk export (solo opere approvate)', 'works': published}, ensure_ascii=False, indent=1))

E = lambda s: html.escape(str(s or ''), quote=True)
def tri(it, en, es, tag='p', cls=''):
    it = it or ''; en = en or it; es = es or it
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c}><span lang="it" data-l>{E(it)}</span><span lang="en" data-l>{E(en)}</span><span lang="es" data-l>{E(es)}</span></{tag}>'
def action(w):
    if w.get('media'):
        return f'<a class="cta96" href="{E(w["media"])}">' + tri('Guarda qui', 'Watch here', 'Ver aquí', 'span') + '</a>'
    url = w.get('official_url') or w.get('source_url')
    prov = w.get('provider') or ''
    return (f'<a class="cta96" href="{E(url)}" rel="noopener noreferrer" target="_blank">'
            + tri(f'Guarda su {prov} ↗', f'Watch on {prov} ↗', f'Ver en {prov} ↗', 'span') + '</a>')
cards = []
for kind, it, en, es in (('film', 'Film e corti', 'Films and shorts', 'Películas y cortos'), ('serie', 'Serie TV e anime', 'TV series and anime', 'Series de TV y anime')):
    rows = [w for w in published if (w.get('type') or 'film') == kind]
    if not rows: continue
    cards.append(tri(it, en, es, 'h2'))
    cards.append('<ul class="grid96">')
    for w in rows:
        meta = ' · '.join(x for x in (str(w.get('year') or ''), w.get('provider') or '', w.get('license') or '') if x)
        eps = ''
        if w.get('seasons'):
            eps = '<details class="eps96"><summary>' + tri('Stagioni ed episodi', 'Seasons and episodes', 'Temporadas y episodios', 'span') + '</summary>'
            for s in w['seasons']:
                eps += '<h4>' + tri(f'Stagione {s["number"]}', f'Season {s["number"]}', f'Temporada {s["number"]}', 'span') + (f' · {E(s["title"])}' if s['title'] else '') + '</h4><ol>'
                eps += ''.join(f'<li value="{E(e["number"])}"><a href="{E(e["official_url"])}" rel="noopener noreferrer" target="_blank">{E(e["title"])} ↗</a></li>' for e in s['episodes'])
                eps += '</ol>'
            eps += '</details>'
        credit = f'<p class="credit96">{E(w.get("credit"))}' + (f' · <a href="{E(w["license_url"])}" rel="license noopener" target="_blank">{E(w.get("license"))}</a>' if w.get('license_url') else '') + '</p>' if w.get('credit') else ''
        cards.append(f'<li class="card96"><h3>{E(w["title"])}</h3><p class="meta96">{E(meta)}</p>{tri(w.get("it"), w.get("en"), w.get("es"))}{credit}{action(w)}{eps}</li>')
    cards.append('</ul>')
page = f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scoperta legale · Play</title><meta name="description" content="Film, serie TV e anime da fonti legali verificate.">
<style>
html:not([lang=en]):not([lang=es]) [data-l]:not([lang=it]),html[lang=en] [data-l]:not([lang=en]),html[lang=es] [data-l]:not([lang=es]){{display:none}}
main.p96{{max-width:1120px;margin:0 auto;padding:24px 20px 96px}}
.grid96{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}}
.card96{{background:var(--pe-panel,#efe7d7);border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:6px;min-height:200px}}
.card96 h3{{margin:0;font-size:18px}}.meta96,.credit96{{font-size:13px;color:var(--pe-muted,#4d5a63);margin:0}}
.cta96{{margin-top:auto;align-self:flex-start;display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:8px;background:var(--pe-action,#a8432a);color:var(--pe-on,#fffaf2);font-weight:600;text-decoration:none}}
.eps96 ol{{margin:4px 0 8px}}.eps96 h4{{margin:8px 0 0;font-size:14px}}
.note96{{font-size:14px;color:var(--pe-muted,#4d5a63);max-width:70ch}}
</style></head><body><header><nav aria-label="Play"><a href="/" class="brand18" aria-label="Play">Play</a></nav></header>
<main class="p96" id="main">{tri('Scoperta legale', 'Legal discovery', 'Descubrimiento legal', 'h1')}
{tri('Opere con diritti verificati: pubblico dominio in Italia, licenze compatibili o link ai distributori ufficiali. Ogni titolo e approvato da una persona prima della pubblicazione.',
     'Works with verified rights: public domain in Italy, compatible licences or links to official distributors. Every title is approved by a person before publication.',
     'Obras con derechos verificados: dominio público en Italia, licencias compatibles o enlaces a distribuidores oficiales. Cada título lo aprueba una persona antes de publicarse.', 'p', 'note96')}
{''.join(cards) if cards else tri('Nessuna opera approvata.', 'No approved works yet.', 'Aún no hay obras aprobadas.')}
</main></body></html>'''
(out / 'scopri' / 'index.html').write_text(page)
print(f'PASS Play96: {len(published)} opere pubblicate (solo approvate), {len(skipped)} escluse')
for t, why in skipped[:40]: print('   esclusa:', t, '-', why[:110])
