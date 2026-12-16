"""Play92 performance overlay (progressive, no feature removal).
1. Carousel bounds(): coalesce layout reads into one requestAnimationFrame per frame.
   The fix is shipped under a NEW content-hashed file name; the old immutable file stays.
2. Static asset caching in the existing entry Worker: non-HTML static assets that would be
   revalidated on every view get a short cache with background revalidation.
   HTML, video/audio, API and any response with an explicit long cache stay untouched.
No account, storage, media, route, binding or Durable Object change.
Usage: python3 play92/install.py <release_root>
"""
from pathlib import Path
import hashlib, re, sys

root = Path(sys.argv[1]); pub = root / 'public'
OLD = 'front-4925fe19d308d1.js'
old = pub / 'spazio27' / OLD
src = old.read_text()

needle = (" rail.addEventListener('scroll',bounds);new ResizeObserver(bounds).observe(rail);\n"
          " new MutationObserver(bounds).observe(rail,{attributes:true,attributeFilter:['hidden'],subtree:true,childList:true});")
assert src.count(needle) == 1, 'carousel wiring not found exactly once'
patched = src.replace(needle,
    " let bounds92=0;const schedule92=()=>{if(!bounds92)bounds92=requestAnimationFrame(()=>{bounds92=0;bounds()})};\n"
    " rail.addEventListener('scroll',schedule92,{passive:true});new ResizeObserver(schedule92).observe(rail);\n"
    " new MutationObserver(schedule92).observe(rail,{attributes:true,attributeFilter:['hidden'],subtree:true,childList:true});")
digest = hashlib.sha256(patched.encode()).hexdigest()[:14]
NEW = f'front-{digest}.js'
(pub / 'spazio27' / NEW).write_text(patched)

refs = 0
for f in pub.rglob('*.html'):
    t = f.read_text()
    if OLD in t:
        f.write_text(t.replace('/spazio27/' + OLD, '/spazio27/' + NEW)); refs += 1
assert refs >= 1, 'no HTML references updated'

headers = pub / '_headers'
h = headers.read_text()
block = f"/spazio27/{NEW}\n  Cache-Control: public, max-age=31536000, immutable\n"
if NEW not in h:
    headers.write_text(h.rstrip('\n') + '\n\n' + block)

entry = root / 'play73-entry.mjs'
e = entry.read_text()
old_export = "export default {async fetch(request,env,ctx){return editorial(await rooms.fetch(request,env,ctx),request)}};"
assert e.count(old_export) == 1, 'entry export changed upstream'
cache92 = (
 "// Play92: short cache + background revalidation for static non-HTML assets only.\n"
 "const static92=/\\.(?:css|js|mjs|webp|avif|jpe?g|png|gif|svg|ico|woff2?|ttf|vtt)$/i;\n"
 "export function cache92(response,request){\n"
 " if(request.method!=='GET'||response.status!==200)return response;\n"
 " const path=new URL(request.url).pathname;\n"
 " if(path.startsWith('/api/')||!static92.test(path))return response;\n"
 " if((response.headers.get('content-type')||'').toLowerCase().includes('text/html'))return response;\n"
 " const cc=response.headers.get('cache-control');\n"
 " if(cc&&!/(?:^|[\\s,])(?:max-age=0|no-cache)(?:$|[\\s,])/i.test(cc))return response;\n"
 " const headers=new Headers(response.headers);headers.set('Cache-Control','public, max-age=3600, stale-while-revalidate=86400');\n"
 " return new Response(response.body,{status:response.status,statusText:response.statusText,headers});\n"
 "}\n"
 "export default {async fetch(request,env,ctx){return cache92(editorial(await rooms.fetch(request,env,ctx),request),request)}};")
entry.write_text(e.replace(old_export, cache92))
print(f'PASS Play92 carousel rAF fix as /spazio27/{NEW} ({refs} HTML), static asset cache policy in existing entry')
