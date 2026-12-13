from pathlib import Path
import re,sys,shutil
d=Path(sys.argv[1]).resolve()
for name in ['signals.mjs','rooms.mjs']:
 shutil.copy2(Path(__file__).parent/name,d/name)
cfg=d/'wrangler.toml'
s=cfg.read_text()
s,n=re.subn(r'(?m)^main\s*=\s*[^\n]+','main = "rooms.mjs"',s,count=1)
assert n==1
s+="""
[[durable_objects.bindings]]
name = "GA_ROOM"
class_name = "FilmRoom"

[[migrations]]
tag = "ga-film-room-1"
new_sqlite_classes = ["FilmRoom"]
"""
cfg.write_text(s)

# Apply after all page generators so inline script hashes match the final HTML.
import base64, hashlib
from html.parser import HTMLParser

class Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.inline = False
        self.hashes = set()

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            a = dict(attrs)
            self.inline = 'src' not in a and a.get('type') != 'application/json'

    def handle_data(self, data):
        if self.inline:
            digest = hashlib.sha256(data.encode('utf-8')).digest()
            self.hashes.add("'sha256-" + base64.b64encode(digest).decode() + "'")

    def handle_endtag(self, tag):
        if tag == 'script':
            self.inline = False

for section in ('profilo', 'film', 'scopri'):
    page = d / 'public' / section / 'index.html'
    html = page.read_text(encoding='utf-8')
    scripts = Scripts()
    scripts.feed(html)
    scripts.close()
    # Keep any earlier policy in effect. Film uses Commons and same-site rooms.
    origins = {
        'profilo': '',
        'scopri': '',
        'film': ' https://commons.wikimedia.org https://upload.wikimedia.org wss://guardaanime.digirolamorocco.workers.dev',
    }
    policy = ("script-src 'self' " + ' '.join(sorted(scripts.hashes)) +
              "; script-src-attr 'none'; base-uri 'none'; object-src 'none'; "
              "form-action 'self'; connect-src 'self'" + origins[section])
    meta = '<meta http-equiv="Content-Security-Policy" content="' + policy + '">'
    if '<head>' not in html:
        raise ValueError('Missing head in ' + section)
    if 'name="referrer"' not in html:
        meta += '<meta name="referrer" content="no-referrer">'
    # Keep the encoding declaration within the first 1024 bytes.
    marker = '<meta charset="utf-8">'
    if marker not in html[:512]:
        raise ValueError('Missing UTF-8 declaration in ' + section)
    page.write_text(html.replace(marker, marker + meta, 1), encoding='utf-8')
