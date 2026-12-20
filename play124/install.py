"""Play124 — rifinitura editoriale della Home, dopo Play123 e prima di CSP99.
Nessuna rete, nessuna azione Git. Sostituisce il foglio Play123 della Home con
una versione rifinita e aggiunge etichette di lingua, filtro e suggerimenti."""
from pathlib import Path
import sys, json, re, hashlib, os, shutil
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shell_install

src = Path(__file__).resolve().parent

def sha(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()

def once(text, old, new, why):
    if text.count(old) != 1:
        raise ValueError(f'Play124: atteso un solo {why}')
    return text.replace(old, new, 1)

BADGES = {
    'audio_it': ('Audio IT', 'Italian audio', 'Audio IT'),
    'audio_orig': ('Audio originale', 'Original audio', 'Audio original'),
    'sub_it': ('Sottotitoli IT', 'Italian subtitles', 'Subtítulos IT'),
    'sub_en': ('Sottotitoli EN', 'English subtitles', 'Subtítulos EN'),
    'geo': ('Italia da verificare', 'Italy unconfirmed', 'Italia por confirmar'),
}
CLASS = {'audio_it': 'p124b p124b-audio p124b-it', 'audio_orig': 'p124b p124b-audio',
         'sub_it': 'p124b p124b-sub', 'sub_en': 'p124b p124b-sub', 'geo': 'p124b p124b-geo'}

def badge(key):
    it, en, es = BADGES[key]
    return (f'<span class="{CLASS[key]}">'
            f'<span class="p123-it" lang="it">{it}</span>'
            f'<span class="p123-en" lang="en">{en}</span>'
            f'<span class="p123-es" lang="es">{es}</span></span>')

def add_ranks(home):
    def repl(m):
        tag, inner = m.group(1), m.group(2)
        meta = re.search(r'<div class="p123meta">(.*?)</div>', inner, re.S)
        text = meta.group(1) if meta else ''
        def rank(code):
            if code == 'it':
                return 0 if re.search('Audio IT', text) else 1 if re.search('Sub IT', text) else 2
            if code == 'en':
                return 0 if re.search('Sub EN', text) else 1 if re.search('Audio IT', text) else 2
            return 0 if re.search('Sub ES', text) else 1 if re.search('Audio IT', text) else 2
        attrs = (f' data-p124-rank-it="{rank("it")}" data-p124-rank-en="{rank("en")}"'
                 f' data-p124-rank-es="{rank("es")}"')
        return '<article' + tag + attrs + '>' + inner + '</article>'
    return re.sub(r'<article([^>]*)>(.*?)</article>', repl, home, flags=re.S)

LANG_TAIL = re.compile(r'\s*·\s*(Audio IT|Sub IT|Sub EN|Italian audio|English subtitles|'
                       r'Subtítulos IT|Subtítulos EN|Audio original|Original audio)\s*')

def strip_meta(inner):
    def one(m):
        return m.group(1) + LANG_TAIL.sub('', m.group(2)) + m.group(3)
    return re.sub(r'(<span class="p123-(?:it|en|es)"[^>]*>)(.*?)(</span>)', one, inner, flags=re.S)

def badges_for(item):
    out = [badge('audio_it' if item.get('audio') == 'it' else 'audio_orig')]
    meta = (item.get('meta') or {}).get('it', '')
    if re.search(r'Sub IT', meta):
        out.append(badge('sub_it'))
    elif re.search(r'Sub EN', meta):
        out.append(badge('sub_en'))
    out.append(badge('geo'))
    return ''.join(out)

def compile_files(pub):
    home = (pub / 'index.html').read_text(encoding='utf-8')
    if 'id="p123sources"' not in home or '.play123-local.json' not in ''.join(p.name for p in pub.parent.iterdir()):
        raise ValueError('Play124: richiesta la build Play123 completa')
    items = json.loads((src.parent / 'play123/home-sources.json').read_text())['items']
    if len(items) != 7:
        raise ValueError('Play124: registro fonti inatteso')

    # 1. Ranghi di lingua calcolati una volta sola, prima delle etichette.
    home = add_ranks(home)

    # 2. Etichette audio, sottotitoli e disponibilità su ogni fonte ufficiale.
    added = 0
    for item in items:
        anchor = f'data-p123-id="{item["id"]}"'
        if home.count(anchor) != 1:
            raise ValueError(f'Play124: fonte {item["id"]} non unica')
        i = home.index(anchor)
        m = re.compile(r'<div class="p123meta">(.*?)</div>', re.S).search(home, i)
        if not m or m.start() - i > 600:
            raise ValueError(f'Play124: meta assente per {item["id"]}')
        if 'p124b' in m.group(1):
            continue
        cleaned = strip_meta(m.group(1))
        home = home[:m.start(1)] + cleaned + badges_for(item) + home[m.end(1):]
        added += 1

    # 2. Filtro lingua nella testata delle fonti (HTML statico: nessuno scatto).
    heading = ('<div class="p124filter" role="group" aria-label="Ordina le fonti per lingua">'
               '<button type="button" data-lang="it" aria-pressed="false">IT</button>'
               '<button type="button" data-lang="en" aria-pressed="false">EN</button>'
               '<button type="button" data-lang="es" aria-pressed="false">ES</button></div>')
    h2 = home.index('id="p123st"')
    close = home.index('</h2>', h2) + len('</h2>')
    if 'p124filter' in home[h2:close + 400]:
        raise ValueError('Play124: filtro già presente')
    home = home[:close] + heading + home[close:]

    # 3. Fascia di raccomandazioni: vuota e nascosta, riempita dai gusti locali.
    picks = ('<section id="p124picks" hidden aria-labelledby="p124picksTitle">'
             '<div class="p123heading"><h2 id="p124picksTitle">'
             '<span class="p123-it" lang="it">Scelti per te</span>'
             '<span class="p123-en" lang="en">Picked for you</span>'
             '<span class="p123-es" lang="es">Elegidos para ti</span></h2></div>'
             '<div class="p124picksList"></div></section>')
    home = once(home, '<div id="ga17home">', picks + '<div id="ga17home">', 'inizio catalogo locale')

    # 4. Avvio: la lingua memorizzata entra prima del primo disegno, senza scatti.
    boot = ('<script data-p124-boot>try{var v=localStorage.getItem("play124.lang");'
            'if(v)document.documentElement.dataset.p124lang=v}catch(e){}</script>')
    i = home.index('<script data-p123-boot>')
    j = home.index('</script>', i) + len('</script>')
    home = home[:j] + boot + home[j:]

    # 5. Un solo foglio della Home: quello Play123 viene sostituito, non affiancato.
    refs = re.findall(r'<link rel="stylesheet" href="/(play123/home-[0-9a-f]{14}\.css)">', home)
    if len(refs) != 1:
        raise ValueError('Play124: foglio Play123 della Home non unico')
    old_css = refs[0]
    base_css = (pub / old_css).read_text(encoding='utf-8')
    css = base_css.rstrip() + '\n\n' + (src / 'editorial.css').read_text(encoding='utf-8')
    css_name = f'play124/editorial-{sha(css)[:14]}.css'
    home = home.replace('/' + old_css, '/' + css_name)

    # 6. Script di rifinitura dopo quello Play123, senza toccare il suo comportamento.
    refs = re.findall(r'<script defer src="/(play123/home-[0-9a-f]{14}\.js)">', home)
    if len(refs) != 1:
        raise ValueError('Play124: script Play123 della Home non unico')
    js = (src / 'home.js').read_bytes()
    js_name = f'play124/home-{sha(js)[:14]}.js'
    tag = f'<script defer src="/{refs[0]}"></script>'
    if home.count(tag) != 1:
        raise ValueError('Play124: tag script Play123 non unico')
    home = home.replace(tag, tag + f'<script defer src="/{js_name}"></script>', 1)

    return home, {css_name: css.encode(), js_name: js}, old_css, added

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.play124tmp')
    with tmp.open('xb') as f:
        f.write(data)
    os.replace(tmp, path)

def module_sha():
    names = ['install.py', 'home.js', 'editorial.css']
    return sha(''.join(sha((src / n).read_bytes()) for n in names).encode())

def install(root):
    pub = root / 'public'
    key = root / '.play124-local.json'
    if key.exists():
        record = json.loads(key.read_text())
        if record.get('module') != module_sha():
            raise ValueError('Play124: modulo cambiato, usare un nuovo albero')
        if not all((pub / n).is_file() and sha((pub / n).read_bytes()) == d for n, d in record['out'].items()):
            raise ValueError('Play124: build già modificata, ripartire da una copia pulita')
        print('Play124 già applicato e identico')
        return
    home, assets, old_css, added = compile_files(pub)
    backup = root / '.play124-backup'
    backup.mkdir(exist_ok=True)
    shutil.copy2(pub / old_css, backup / Path(old_css).name)
    shutil.copy2(pub / 'index.html', backup / 'index.html')
    for name, data in assets.items():
        if (pub / name).exists():
            raise FileExistsError(name)
        write(pub / name, data)
    before = sha((pub / 'index.html').read_bytes())
    write(pub / 'index.html', home.encode())
    (pub / old_css).unlink()
    out = {n: sha(d) for n, d in assets.items()}
    out['index.html'] = sha(home)
    record = {'module': module_sha(), 'before': {'index.html': before},
              'removed': [old_css], 'out': out}
    write(key, json.dumps(record, indent=2).encode())
    print(f'PASS Play124 — etichette su {added} fonti, filtro lingua, '
          f'raccomandazioni, un foglio e uno script rifiniti')

def undo(root):
    pub = root / 'public'
    key = root / '.play124-local.json'
    record = json.loads(key.read_text())
    for name in record['out']:
        if name != 'index.html' and (pub / name).exists():
            (pub / name).unlink()
    for name in record.get('removed', []):
        shutil.copy2(root / '.play124-backup' / Path(name).name, pub / name)
    shutil.copy2(root / '.play124-backup' / 'index.html', pub / 'index.html')
    key.unlink()
    print('RIPRISTINATO Play124: foglio Play123 riportato, file Play124 rimossi')

if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    if '--undo' in sys.argv:
        undo(root)
    else:
        install(root)
        shell_install.apply(root)
