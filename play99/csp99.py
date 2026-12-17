"""Play99 - CSP coerente: per ogni pagina con <meta http-equiv="Content-Security-Policy"> ricalcola l'elenco
'sha256-...' di script-src dagli script inline PRESENTI nel file (contenuto esatto), lasciando invariato tutto il
resto della politica ('self', script-src-attr 'none', base-uri, object-src, form-action, connect-src).
Corregge gli script inline bloccati (3 gia in Play91 su /profilo/, saliti a 9 dopo Play97). Applicare per ULTIMO.
Uso: python3 play99/csp99.py <release_root>"""
from pathlib import Path
import base64, hashlib, re, sys
pub = Path(sys.argv[1]) / 'public'
META = re.compile(r'(<meta[^>]+http-equiv="Content-Security-Policy"[^>]+content=")([^"]+)(")', re.I)
INLINE = re.compile(r'<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>', re.I)
h = lambda s: "'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'"
pages = changed = 0
for f in sorted(pub.rglob('*.html')):
    s = f.read_text(errors='surrogateescape')
    if not META.search(s): continue
    pages += 1; hashes = list(dict.fromkeys(h(x) for x in INLINE.findall(s)))
    def fix(m):
        csp = m.group(2); d = re.search(r"script-src(?!-)([^;]*)", csp); assert d, f
        keep = [t for t in d.group(1).split() if not t.startswith("'sha256-")]
        assert "'unsafe-inline'" not in keep and "'unsafe-eval'" not in keep, f
        return m.group(1) + csp.replace(d.group(0), 'script-src ' + ' '.join(keep + hashes), 1) + m.group(3)
    new = META.sub(fix, s)
    if new != s: f.write_text(new, errors='surrogateescape'); changed += 1
    for m in META.finditer(new):  # ogni meta: ogni script inline autorizzato
        assert all(h(x) in m.group(2) for x in INLINE.findall(new)), f
print(f'PASS CSP99: {pages} pagine con CSP, {changed} aggiornate; nessun unsafe-inline, politica invariata salvo gli hash')
