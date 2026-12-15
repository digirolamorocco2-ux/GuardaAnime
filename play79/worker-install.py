"""Extend only the explicit WebM allowlist in generated Worker and asset config."""
from pathlib import Path
import json,re,sys,tomllib
root=Path(sys.argv[1]);items=json.loads((Path(__file__).parent/'local.json').read_text())
paths={f'/local-video/{d["slug"]}.webm':d['size'] for d in items}
for path,size in paths.items():assert (root/'public'/path[1:]).stat().st_size==size and size<25000000
w=root/'worker.mjs';code=w.read_text()
pattern=r'const mediaSizes74=Object\.freeze\((\{[^\n]*\})\);'
m=re.search(pattern,code);assert m,'generated media allowlist missing'
old=json.loads(m[1]);assert len(old) in (21,23)
assert all(path not in old or old[path]==size for path,size in paths.items())
all_sizes={**old,**paths};assert len(all_sizes)==23
assert 'if (Object.hasOwn(mediaSizes74,path))return serveVideo(request,env,mediaSizes74[path]);' in code
w.write_text(code[:m.start(1)]+json.dumps(all_sizes,separators=(',',':'))+code[m.end(1):])
config=root/'wrangler.toml';s=config.read_text();before=tomllib.loads(s)
prior=before['assets']['run_worker_first'];assert isinstance(prior,list)
assert all(path in prior for path in old if path not in paths)
missing=[path for path in paths if path not in prior]
if missing:
 marker='run_worker_first = [';assert s.count(marker)==1
 s=s.replace(marker,marker+json.dumps(missing)[1:-1]+', ',1)
after=tomllib.loads(s);expected={**before,'assets':{**before['assets'],'run_worker_first':missing+prior}}
assert after==expected and all(path in after['assets']['run_worker_first'] for path in all_sizes)
config.write_text(s)
print('PASS M79 Worker allowlist: 23 exact asset byte lengths, two new authorized routes, unchanged Worker/account/bindings')
