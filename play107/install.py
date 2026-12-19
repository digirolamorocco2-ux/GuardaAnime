"""Play107: write the /play93/r.css bundle, icon and /play94/ui-*.js script into static HTML.
Workers Assets serves existing files without running the Worker; the Worker skips duplicate tags.
Idempotent; no account, storage, media, route, binding or Durable Object change.
Usage: python3 play107/install.py <release_root>
"""
from pathlib import Path
import json, re, sys

root = Path(sys.argv[1]); pub = root / 'public'
entry = root / 'play73-entry.mjs'; e = entry.read_text()

layers = json.loads(re.search(r'const LAYERS93=(\[[^\]]*\]);', e)[1])
v93 = re.search(r"const V93='([0-9a-f]+)';", e)[1]
design = json.loads(re.search(r'const DESIGN93=(\[[^\]]*\]|"[^"]*");', e)[1])
if isinstance(design, str): design = [design] if design else []
assert '/play93/castle-' in ' '.join(design), 'play93 --design required'
ui = list((pub / 'play94').glob('ui-*.js')); assert len(ui) == 1, 'play94 ui bundle missing'
ui_src = f'/play94/{ui[0].name}'
i18n = re.compile(r'<script defer src="/play93/i18n-[0-9a-f]+\.js"></script>')

# Worker: skip its injection when the static HTML already carries the tags.
if 'let r93=[],h93=false;' not in e:
    old = "export function editorial(response,request){\n let r93=[];"
    assert e.count(old) == 1, 'play93 worker hook missing'
    e = e.replace(old, "export function editorial(response,request){\n let r93=[],h93=false;", 1)
if "head link[href^=\"/play93/r.css\"]" not in e:
    old = ".on('head link[rel=\"stylesheet\"][href$=\"/refine.css\"]'"
    assert e.count(old) == 1, 'play93 refine hook missing'
    e = e.replace(old, ".on('head link[href^=\"/play93/r.css\"]',{element(){h93=true}})" + old, 1)
old = "el.onEndTag(tag=>{tag.before('<link rel=\"stylesheet\" href=\"/play93/r.css?s='"
if old in e:
    e = e.replace(old, "el.onEndTag(tag=>{if(h93)return;tag.before('<link rel=\"stylesheet\" href=\"/play93/r.css?s='", 1)
assert "if(h93)return;tag.before('<link rel=\"stylesheet\" href=\"/play93/r.css?s='" in e
entry.write_text(e)

link = f'<link rel="stylesheet" href="/play93/r.css?s={".".join(layers)}&v={v93}">'
icon = '<link rel="icon" href="/play93/castle-icon.svg" type="image/svg+xml">'
script = f'<script defer src="{ui_src}"></script>'
head_tags = link + icon + script
layer_set = set(layers)
link_re = re.compile(r'<link\b[^>]*>', re.I)
def drop_refine(m):
    tag = m.group(0)
    href = re.search(r'href\s*=\s*["\']([^"\']+)["\']', tag)
    if href and re.fullmatch(r'/play(\d{2})/refine\.css', href.group(1)):
        if href.group(1)[5:7] in layer_set and not re.search(r'\bmedia\s*=', tag, re.I):
            return ''
    return tag
pages = 0
for page in sorted(pub.rglob('*.html')):
    t = page.read_text(encoding='utf-8'); orig = t
    t = link_re.sub(drop_refine, t)
    t = i18n.sub(script, t)
    cur = re.search(r'<link rel="stylesheet" href="/play93/r\.css\?s=[0-9.]*&(?:amp;)?v=[0-9a-f]+">', t)
    if cur:
        t = t.replace(cur.group(0), link, 1)
        if icon not in t or script not in t:
            tags = (link if link in t else '') + (icon if icon not in t else '') + (script if script not in t else '')
            h = re.search(r'</head\s*>', t, re.I)
            if h and tags: t = t[:h.start()] + tags + t[h.start():]
    else:
        h = re.search(r'</head\s*>', t, re.I)
        if h: t = t[:h.start()] + head_tags + t[h.start():]
    if t != orig:
        page.write_text(t, encoding='utf-8'); pages += 1

index = (pub / 'index.html').read_text(encoding='utf-8')
assert link in index and icon in index and script in index, 'static head tags missing on index.html'
assert not re.search(r'href="/play\d{2}/refine\.css"', index), 'refine links still present'
print(f'PASS Play107: {pages} static HTML pages carry r.css v={v93} ({len(layers)} layers), icon and {ui_src}; Worker skips duplicate injection')
