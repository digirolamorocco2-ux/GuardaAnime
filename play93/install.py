"""Play93: one CSS request for the stacked refine layers, single IT/EN/ES layer, optional Castle House design.
Usage: python3 play93/install.py <release_root> [--design]
 - Worker (play73-entry.mjs, same entry, same exports): HEAD <link rel=stylesheet href=/playNN/refine.css>
   are removed and replaced by ONE /play93/r.css?s=NN.NN...&v=<hash> at the end of <head> (same order;
   checked: only scripts sit between/after them). The Worker serves r.css by concatenating the same files
   from ASSETS, immutable by content hash. Adds the deferred i18n script (and design layer with --design).
 - i18n: /play93/i18n-<hash>.js, read-only (no storage writes), sets <html lang>.
 - Two legacy text checks made language-neutral (player19 autoplay focus, accesso option dedupe).
No account, storage, media, route, binding or Durable Object change.
"""
from pathlib import Path
import hashlib, json, re, sys

root = Path(sys.argv[1]); pub = root / 'public'; here = Path(__file__).parent
design = '--design' in sys.argv[2:]
out = pub / 'play93'; out.mkdir(exist_ok=True)

# 1. i18n bundle
d = json.loads((here / 'dict.json').read_text())
assert 'Play Home' not in d['exact'] and 'Play Home' not in d['attr_exact'], 'brand label must stay'
src = (here / 'i18n.src.js').read_text().replace('__DICT__', json.dumps(d, ensure_ascii=False, separators=(',', ':')))
ih = hashlib.sha256(src.encode()).hexdigest()[:14]
(out / f'i18n-{ih}.js').write_text(src)

# 2. language-neutral legacy checks
def patch(path, old, new):
    p = pub / path; t = p.read_text(); assert t.count(old) == 1, (path, old); p.write_text(t.replace(old, new))
patch('local-video/player19.js', "if(next?.textContent.includes('Successivo'))",
      "if(/Successivo|Next|Siguiente/.test(next?.textContent||''))")
patch('film/accesso.js', "x.value==='classic'&&x.textContent==='Classici giapponesi'",
      "x.value==='classic'&&/^(Classici giapponesi|Japanese classics|Clásicos japoneses)$/.test(x.textContent.trim())")

# 3. design layer (optional)
dh = ''
if design:
    css = (here / 'castle.css').read_text()
    dh = hashlib.sha256(css.encode()).hexdigest()[:14]
    (out / f'castle-{dh}.css').write_text(css)
    for f in ('castle-mark.svg', 'castle-icon.svg'):
        (out / f).write_bytes((here / f).read_bytes())

# 4. content hash of every refine layer (bundle version)
layers = sorted(p.parent.name[4:] for p in pub.glob('play[0-9][0-9]/refine.css'))
vh = hashlib.sha256(b''.join((pub / f'play{n}' / 'refine.css').read_bytes() for n in layers) + dh.encode()).hexdigest()[:14]

entry = root / 'play73-entry.mjs'; e = entry.read_text()
anchor = ".on('head',{element(el){el.onEndTag(tag=>{if(!present)tag.before(skin,{html:true})})}})"
assert e.count(anchor) == 1, 'editorial head hook changed upstream'
e = e.replace("export function editorial(response,request){\n",
  "export function editorial(response,request){\n let r93=[];\n", 1)
assert ' let r93=[];' in e
e = e.replace(anchor, anchor +
  "\n  .on('head link[rel=\"stylesheet\"][href$=\"/refine.css\"]',{element(el){const m=/^\\/play(\\d{2})\\/refine\\.css$/.exec(el.getAttribute('href')||'');if(m&&!el.getAttribute('media')&&LAYERS93.includes(m[1])){r93.push(m[1]);el.remove()}}})"
  "\n  .on('head',{element(el){el.onEndTag(tag=>{tag.before('<link rel=\"stylesheet\" href=\"/play93/r.css?s='+r93.join('.')+'&v='+V93+'\">'+'" +
  (f'<link rel=\"icon\" href=\"/play93/castle-icon.svg\" type=\"image/svg+xml\">' if design else '') +
  f"<script defer src=\"/play93/i18n-{ih}.js\"></script>',{{html:true}})}})}}}})", 1)
cfg = (f"const LAYERS93={json.dumps(layers)};const V93='{vh}';const DESIGN93={json.dumps(f'/play93/castle-{dh}.css' if design else '')};\n"
  "async function css93(request,env){\n"
  " const url=new URL(request.url),s=url.searchParams.get('s')||'';\n"
  " if(s&&!/^\\d{2}(\\.\\d{2})*$/.test(s))return new Response('bad request',{status:400});\n"
  " const parts=s?s.split('.'):[];if(parts.some(n=>!LAYERS93.includes(n)))return new Response('bad request',{status:400});\n"
  " const files=parts.map(n=>'/play'+n+'/refine.css');if(DESIGN93)files.push(DESIGN93);\n"
  " const bodies=await Promise.all(files.map(async f=>{const r=await env.ASSETS.fetch(new Request(url.origin+f));if(!r.ok)throw new Error(f);return '/* '+f+' */\\n'+await r.text()}));\n"
  " return new Response(bodies.join('\\n'),{headers:{'content-type':'text/css; charset=utf-8','cache-control':url.searchParams.get('v')===V93?'public, max-age=31536000, immutable':'public, max-age=300'}});\n"
  "}\n")
e = e.replace("const skin=", cfg + "const skin=", 1)
old = "export default {async fetch(request,env,ctx){return cache92(editorial(await rooms.fetch(request,env,ctx),request),request)}};"
assert e.count(old) == 1, 'play92 entry export not found (apply play92 first)'
e = e.replace(old, "export default {async fetch(request,env,ctx){\n"
  " if(request.method==='GET'&&new URL(request.url).pathname==='/play93/r.css'){try{return await css93(request,env)}catch{return new Response('stylesheet unavailable',{status:503,headers:{'cache-control':'no-store'}})}}\n"
  " return cache92(editorial(await rooms.fetch(request,env,ctx),request),request)}};")
entry.write_text(e)
print(f'PASS Play93 installed: {len(layers)} refine layers -> 1 request (v={vh}), i18n-{ih}.js, legacy checks neutral' + (f', design castle-{dh}.css' if design else ''))
