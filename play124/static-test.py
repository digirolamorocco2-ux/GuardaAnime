"""Verifica degli artefatti Play124 prima di CSP99."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from install import module_sha, sha

def check(ok, why):
    if not ok:
        raise ValueError('Play124 — ' + why)

root = Path(sys.argv[1]); pub = root / 'public'
record = json.loads((root / '.play124-local.json').read_text())
check(record['module'] == module_sha(), 'origine del modulo')
home = (pub / 'index.html').read_text(encoding='utf-8')

css_text = ''
for name, digest in record['out'].items():
    check(sha((pub / name).read_bytes()) == digest, name)
    if name.endswith('.css'):
        css_text = (pub / name).read_text(encoding='utf-8')
    if name.endswith(('.js', '.css')):
        check(digest[:14] in name and '/' + name in home, name + ' versione o collegamento')
    elif name.endswith('.html'):
        check(sha((pub / name).read_bytes()) == digest, name + ' pagina registrata')
check(len([n for n in record['out'] if n.endswith('.css')]) == 1, 'un solo foglio Play124')
check(len([n for n in record['out'] if n.endswith('.js')]) == 1, 'un solo script Play124')

# Un solo foglio per la Home: Play123 sostituito, non affiancato.
check(len(re.findall(r'/play123/home-[0-9a-f]{14}\.css', home)) == 0, 'foglio Play123 ancora collegato')
check(len(re.findall(r'/play124/editorial-[0-9a-f]{14}\.css', home)) == 1, 'foglio Play124 non unico')
check(len(re.findall(r'/play123/home-[0-9a-f]{14}\.js', home)) == 1, 'script Play123 assente')
check(len(re.findall(r'/play124/home-[0-9a-f]{14}\.js', home)) == 1, 'script Play124 non unico')
check(home.index('/play123/home-') < home.index('/play124/home-'), 'ordine degli script')

# Etichette di lingua su tutte e sette le fonti, con audio, sottotitoli e Italia.
items = json.loads((Path(__file__).resolve().parent.parent / 'play123/home-sources.json').read_text())['items']
check(len(items) == 7, 'registro fonti')
# Sei schede per sette raccolte: Holly e Benji ha due raccolte nella stessa scheda.
check(home.count('class="p124b ') == 16, 'etichette attese sedici')
check(home.count('p124b-geo') == 6, 'etichetta Italia mancante')
check(home.count('p124b-audio') == 6, 'etichetta audio mancante')
check(home.count('p124b-sub') == 4, 'etichette sottotitoli attese quattro')
for i in items:
    check(home.count('data-p123-id="' + i['id'] + '"') == 1, i['id'] + ' duplicato')

# Ranghi di lingua scritti nel markup, ordine in CSS, avvio senza scatti.
check(home.count('data-p124-rank-it=') == 6 and home.count('data-p124-rank-en=') == 6
      and home.count('data-p124-rank-es=') == 6, 'ranghi di lingua sulle schede')
check(home.count('<script data-p124-boot>') == 1, 'avvio lingua memorizzata')
check('data-p124lang=it' in css_text and 'data-p124lang=en' in css_text, 'regole di ordine in CSS')

# Filtro lingua, raccomandazioni e gerarchia.
check(home.count('class="p124filter"') == 1 and home.count('data-lang="it"') == 1, 'filtro lingua')
check(home.count('id="p124picks"') == 1 and 'id="p124picks" hidden' in home, 'raccomandazioni nascoste all avvio')
check(home.index('id="p124picks"') < home.index('id="ga17home"'), 'ordine raccomandazioni')
check(home.count('<h1 ') == 1, 'un solo H1')
check('class="play83Skip"' in home, 'salta al contenuto')
check('<iframe' not in home.split('id="p123sources"')[1].split('id="ga17home"')[0], 'player prematuro')

# Budget: il foglio unico non cresce oltre il necessario.
css = next((pub / n) for n in record['out'] if n.endswith('.css'))
check(css.stat().st_size < 27000, f'foglio troppo grande: {css.stat().st_size} byte')
js = next((pub / n) for n in record['out'] if n.endswith('.js'))
check(js.stat().st_size < 12000, f'script troppo grande: {js.stat().st_size} byte')
subprocess.run(['node', '--check', str(js)], check=True)
print(f'PASS Play124 statico — {css.stat().st_size} B CSS, {js.stat().st_size} B JS, '
      f'16 etichette su 6 schede, filtro lingua, raccomandazioni, un solo foglio')


# Guscio condiviso: una testata per pagina, titolo localizzato, Castle House.
shell = json.loads((root / '.play124.json').read_text())
css_name, js_name = shell['css'].lstrip('/'), shell['js'].lstrip('/')
check((pub / css_name).exists() and (pub / js_name).exists(), 'fogli del guscio')
fragment = (pub / 'play124' / 'shell-fragment.html').read_text(encoding='utf-8')
for label in ('Film e Serie TV', 'Movies &amp; TV Series', 'Películas y Series'):
    check(label in fragment, 'titolo localizzato ' + label)
check('Castle House' in fragment, 'identificativo secondario')
check('/play93/castle-mark.svg' in fragment, 'logo originale')
check('https://digirolamorocco.com/' in fragment, 'collegamento al portale')
pages = [p for p in pub.rglob('*.html') if not p.relative_to(pub).as_posix().startswith('play124/')]
check(len(pages) == 39, 'pagine attese trentanove')
for page in pages:
    text = page.read_text(encoding='utf-8')
    rel = page.relative_to(pub).as_posix()
    check('data-dr-play="true"' in text, rel + ' senza guscio')
    check(shell['css'] in text and shell['js'] in text, rel + ' senza fogli del guscio')
    check(text.count('id="p124shell"') == (0 if rel == 'index.html' else 1), rel + ' testate')
    if rel == 'index.html':
        check('id="p123mast"' in text and 'p124title' in text and 'p124sub' in text,
              'identità della Home')
        check('<span><span class="p123sr">Home </span>Digirolamo Rocco</span>' not in text,
              'vecchia marca nella testata della Home')
print('PASS Play124 guscio statico — 39 pagine, titoli, Castle House, logo, portale')
