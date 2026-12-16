"""Static checks for Play96 (after install.py)."""
import hashlib, json, re, sys, tomllib
from pathlib import Path
root = Path(sys.argv[1]); pub = root / 'public'; p96 = pub / 'play96'
d = json.loads((p96 / 'catalog96-public.json').read_text())
raw = (p96 / 'catalog96-public.json').read_text()
for k in ('"reviewer"', '"history"', '"notes"', '"permission_ref"', '"evidence_urls"', '"reviewed_at"'):
    assert k not in raw, f'dato interno nel catalogo pubblico: {k}'
for w in d['works']:
    assert w['mode'] in ('player_interno', 'link_ufficiale'), w
    if w['mode'] == 'player_interno':
        f = pub / w['media'].lstrip('/'); assert f.is_file(), w['media']
    else:
        assert str(w.get('official_url') or w.get('source_url') or '').startswith('https://'), w['title']
    for s in w.get('seasons', []):
        for e in s['episodes']: assert e['official_url'].startswith('https://'), e
page = (p96 / 'scopri' / 'index.html').read_text()
assert page.count('<li class="card96">') == len(d['works'])
assert (not d['works'] or 'rel="noopener noreferrer"' in page) and '<video' not in page and '<iframe' not in page  # catalogo vuoto ammesso
for lang in ('it', 'en', 'es'): assert f'lang="{lang}" data-l' in page
# Play96 non aggiunge video: nessun file multimediale nuovo
assert not [p for p in p96.rglob('*') if p.suffix.lower() in ('.webm', '.mp4', '.mkv', '.mov')]
c = tomllib.loads((root / 'wrangler.toml').read_text())
assert c['migrations'] == [{'tag': 'ga-film-room-1', 'new_sqlite_classes': ['FilmRoom']}] and c['main'] == 'play73-entry.mjs'
print(f'PASS Play96 static: {len(d["works"])} opere pubbliche valide, nessun dato interno, nessun video aggiunto, config/DO invariati')
