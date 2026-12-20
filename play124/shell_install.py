"""Play124 — guscio condiviso su tutte le pagine.

Una sola testata (shell.html) per le pagine secondarie; la Home conserva la
testata Play123 e cambia solo identità: titolo localizzato e Castle House come
identificativo secondario. Il logo Castle House non viene modificato.
"""
import hashlib, json, re, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSS_SRC, HTML_SRC, JS_SRC = HERE / 'shell.css', HERE / 'shell.html', HERE / 'shell.js'
MARKER = '.play124.json'
HOME_BRAND = ('<span><span class="p123sr">Home </span>'
              '<span class="p124title">'
              '<span class="p124-i" lang="it">Film e Serie TV</span>'
              '<span class="p124-e" lang="en">Movies &amp; TV Series</span>'
              '<span class="p124-s" lang="es">Películas y Series</span></span>'
              '<span class="p124sub">Castle House</span></span>')
NAV_PREFIXES = ('/film/', '/serie-tv/', '/anime/', '/novita/', '/local-video/')


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:14]


def _publish(pub, src):
    target = pub / 'play124'
    target.mkdir(exist_ok=True)
    name = f'{src.stem}-{_sha(src)}{src.suffix}'
    shutil.copy2(src, target / name)
    return name


def _add_attr(html, attr, value):
    m = re.search(r'<html([^>]*)>', html)
    if not m:
        raise ValueError('Play124: elemento html assente')
    if attr in m.group(0):
        return html
    return html[:m.start()] + f'<html{m.group(1)} {attr}="{value}">' + html[m.end():]


def _add_link(html, href):
    link = f'<link rel="stylesheet" href="{href}">'
    if href in html:
        return html
    last = None
    for last in re.finditer(r'<link[^>]+rel="stylesheet"[^>]*>', html):
        pass
    if last:
        return html[:last.end()] + link + html[last.end():]
    return html.replace('</head>', link + '</head>', 1)


def _add_script(html, src):
    tag = f'<script defer src="{src}"></script>'
    return html if src in html else html.replace('</body>', tag + '</body>', 1)


def _nav_for(rel):
    if rel == 'index.html':
        return '/'
    for prefix in NAV_PREFIXES:
        if rel.startswith(prefix.strip('/')):
            return prefix
    return ''


def _insert_header(html, fragment, rel):
    if 'id="p124shell"' in html:
        return html
    skip = re.search(r'<a class="play83Skip".*?</a>', html, re.S)
    body = re.search(r'<body[^>]*>', html)
    at = skip.end() if skip else (body.end() if body else None)
    if at is None:
        raise ValueError('Play124: corpo assente')
    frag = fragment
    nav = _nav_for(rel)
    if nav:
        frag = frag.replace(f'data-p124-nav="{nav}"', f'data-p124-nav="{nav}" aria-current="page"')
    return html[:at] + frag + html[at:]


def _home_identity(html):
    old = '<span><span class="p123sr">Home </span>Digirolamo Rocco</span>'
    if 'p124names' in html:
        return html
    if old not in html:
        raise ValueError('Play124: identità della Home non riconosciuta')
    return html.replace(old, HOME_BRAND, 1)


def apply(stage):
    stage = Path(stage).resolve()
    pub = stage / 'public'
    if not (pub / 'index.html').exists():
        raise SystemExit(f'Play124: {pub} non sembra un rilascio')
    css = _publish(pub, CSS_SRC)
    js = _publish(pub, JS_SRC)
    shutil.copy2(HTML_SRC, pub / 'play124' / 'shell-fragment.html')
    fragment = HTML_SRC.read_text(encoding='utf-8').strip()

    touched = []
    for path in sorted(pub.rglob('*.html')):
        rel = path.relative_to(pub).as_posix()
        if rel.startswith('play124/'):
            continue
        html = before = path.read_text(encoding='utf-8')
        html = _add_attr(html, 'data-dr-play', 'true')
        html = _add_link(html, f'/play124/{css}')
        html = _home_identity(html) if rel == 'index.html' else _insert_header(html, fragment, rel)
        html = _add_script(html, f'/play124/{js}')
        if html != before:
            keep = stage / '.play125-backup' / rel
            if not keep.exists():
                keep.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, keep)
            path.write_text(html, encoding='utf-8')
            touched.append(rel)

    legacy = stage / '.play124-local.json'
    if legacy.exists():
        data = json.loads(legacy.read_text())
        out = data.get('out', {})
        if 'index.html' in out:
            out['index.html'] = hashlib.sha256((pub / 'index.html').read_bytes()).hexdigest()
            legacy.write_text(json.dumps(data, indent=1), encoding='utf-8')

    (stage / MARKER).write_text(json.dumps({
        'css': f'/play124/{css}', 'js': f'/play124/{js}',
        'fragment': '/play124/shell-fragment.html', 'pages': len(touched)}, indent=1), encoding='utf-8')
    print(f'PASS Play124 guscio — {len(touched)} pagine, foglio {css}, script {js}')
    return len(touched)
