"""Costruisce desk.html (autonomo) con rules.js e la coda iniziale dai dati Play esistenti.
Uso: python3 play96/build_desk.py <repo_root> <out.html>
I titoli gia online entrano IN VERIFICA, mai approvati: le conferme vanno date da una persona.
"""
import json, sys, hashlib
from pathlib import Path
repo, out = Path(sys.argv[1]), Path(sys.argv[2]); here = Path(__file__).parent
LIC = {'sa-3.0': ('CC BY-SA', 'https://creativecommons.org/licenses/by-sa/3.0/'), 'by-3.0': ('CC BY', 'https://creativecommons.org/licenses/by/3.0/')}
def base(title, typ='film'):
    return {'id': hashlib.sha1(title.encode()).hexdigest()[:12], 'type': typ, 'title': title, 'year': None, 'provider': '', 'it': '', 'en': '', 'es': '', 'keywords': '',
            'status': 'in_verifica', 'rights_basis': '', 'license': '', 'license_url': '', 'credit': '', 'source_url': '', 'official_url': '',
            'official_is_rightsholder_channel': False, 'territories': ['IT'], 'license_verified_at_source': False, 'copy_is_free': False,
            'file_unmodified': False, 'permission_ref': '', 'permission_scope': [], 'work_kind': 'cinematografica', 'authors': [], 'roles_absent': [],
            'evidence_urls': [], 'commercial_terms': '', 'notes': '', 'media_sha256': '', 'seasons': [],
            'history': [{'at': '2026-12-16T00:00:00Z', 'who': 'Play96 import', 'what': 'gia online in Play91: da riverificare (nessuna approvazione automatica)'}]}
seed = []
for f in ('play91/records.json', 'play79/official.json'):
    for r in json.loads((repo / f).read_text()):
        w = base(r['title'], 'serie' if f.startswith('play91') else 'film')
        w.update(provider=r.get('provider', ''), it=r.get('it', ''), en=r.get('en', ''), es=r.get('es', ''), keywords=r.get('keywords', ''),
                 official_url=r.get('href') or r.get('url', ''), rights_basis='distributore_ufficiale',
                 notes=f'Fonte dati: {f}. Confermare che il link sia del titolare o di un distributore autorizzato e la disponibilita in Italia.')
        seed.append(w)
for f in ('play79/local.json', 'play82/local.json', 'play87/clips.json', 'play88/clips.json', 'play89/clips.json', 'play90/clips.json'):
    d = json.loads((repo / f).read_text())
    for r in (d if isinstance(d, list) else [d]):
        w = base(r['title'])
        lab = r.get('license_label') or ''
        lic, url = LIC.get(r.get('license', ''), (lab.replace(' 4.0', '').replace(' 3.0', '').replace(' 2.5', '').strip(), r.get('license', '') if str(r.get('license', '')).startswith('http') else ''))
        if lab.lower().startswith('public domain'):
            w.update(rights_basis='pubblico_dominio_it', notes=f'Fonte dati: {f}. Indicato "{lab}": verificare autori e anni di morte (art. 32 LdA).')
        else:
            w.update(rights_basis='licenza_aperta', license=lic if lic in ('CC0', 'CC BY', 'CC BY-SA', 'CC BY-ND') else 'Altro', license_url=url,
                     notes=f'Fonte dati: {f}. Verificare la licenza sulla pagina della fonte.')
        w.update(provider=r.get('provider', ''), credit=r.get('credit', ''), source_url=r.get('source', ''), official_url=r.get('official', '') or '',
                 it=r.get('desc') or r.get('story') or '', en=r.get('en', ''), es=r.get('es', ''), keywords=r.get('keywords', ''),
                 media_sha256=r.get('sha256', ''), territories=['WORLD'])
        seed.append(w)
html = (here / 'desk.src.html').read_text()
html = html.replace('/*__RULES__*/', (here / 'rules.js').read_text()).replace('/*__SEED__*/[]', json.dumps(seed, ensure_ascii=False))
out.write_text(html)
print(f'PASS desk costruito: {len(seed)} opere in coda (tutte "in_verifica"), {len(html)} byte, regole incluse')
