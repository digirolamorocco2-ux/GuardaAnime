#!/usr/bin/env python3
"""Offline deterministic build fingerprint; never deploys.
Usage: python3 play106/fingerprint_c35.py BUILD_DIR COMMIT_SHA [OUTPUT_JSON]
"""
import hashlib,json,pathlib,sys
if len(sys.argv) not in (3,4): sys.exit('usage: fingerprint_c35.py BUILD_DIR COMMIT_SHA [OUTPUT_JSON]')
root=pathlib.Path(sys.argv[1]).resolve(); sha=sys.argv[2]
if len(sys.argv)==4 and (pathlib.Path(sys.argv[3]).resolve()==root or root in pathlib.Path(sys.argv[3]).resolve().parents): sys.exit('FAIL: output manifest must be outside build tree')
if not root.is_dir() or len(sha)!=40 or any(c not in '0123456789abcdef' for c in sha): sys.exit('FAIL: missing build or invalid commit SHA')
files=[]
for base in ('public','worker.mjs','wrangler.toml'):
 p=root/base
 if not p.exists() or p.is_symlink():sys.exit('FAIL: missing or symlinked '+base)
 items=p.rglob('*') if p.is_dir() else [p]
 for q in items:
  if q.is_symlink():sys.exit('FAIL: symlink in build: '+str(q))
  if q.is_file():
   rel=q.relative_to(root).as_posix(); h=hashlib.sha256()
   with q.open('rb') as f:
    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
   files.append({'path':rel,'size':q.stat().st_size,'sha256':h.hexdigest()})
if not files:sys.exit('FAIL: empty build')
files.sort(key=lambda x:x['path'])
canonical=json.dumps(files,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
manifest={'schema':'play-c35-fingerprint-v1','source_commit':sha,'tree_sha256':hashlib.sha256(canonical).hexdigest(),'file_count':len(files),'files':files,'cloudflare_version_id':None,'cloudflare_deployment_id':None,'verified_cloudflare_match':False}
result=json.dumps(manifest,ensure_ascii=False,indent=2)+'\n'
if len(sys.argv)==4:pathlib.Path(sys.argv[3]).write_text(result,encoding='utf-8')
else:print(result,end='')
