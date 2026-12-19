#!/usr/bin/env python3
"""C38 independent read-only verification of C35 build manifest.
Usage: python3 play106/verify_manifest_c38.py BUILD_DIR MANIFEST_JSON
No Cloudflare claims or network calls.
"""
import hashlib,json,pathlib,sys
def fail(reason):sys.exit("FAIL: "+reason)
if len(sys.argv)!=3:fail("usage BUILD_DIR MANIFEST_JSON")
root=pathlib.Path(sys.argv[1]).resolve(); mp=pathlib.Path(sys.argv[2]).resolve()
if not root.is_dir() or not mp.is_file():fail("build or manifest missing")
if mp==root or root in mp.parents:fail("manifest stored inside build")
try:m=json.loads(mp.read_text(encoding="utf-8"))
except (OSError,ValueError) as e:fail("invalid manifest "+str(e))
if m.get("schema")!="play-c35-fingerprint-v1":fail("unexpected schema")
sha=m.get("source_commit")
if not isinstance(sha,str) or len(sha)!=40 or any(c not in "0123456789abcdef" for c in sha):fail("invalid source commit")
if m.get("verified_cloudflare_match") is not False:fail("Cloudflare match must remain unverified")
if m.get("cloudflare_version_id") is not None or m.get("cloudflare_deployment_id") is not None:fail("unexpected Cloudflare attestation")
files=m.get("files")
if not isinstance(files,list) or not files:fail("empty manifest")
actual=[]
for base in ("public","worker.mjs","wrangler.toml"):
 p=root/base
 if not p.exists() or p.is_symlink():fail("missing or symlinked "+base)
 for q in (p.rglob("*") if p.is_dir() else [p]):
  if q.is_symlink():fail("symlink "+str(q))
  if q.is_file():
   h=hashlib.sha256()
   with q.open("rb") as stream:
    for chunk in iter(lambda:stream.read(1024*1024),b""):h.update(chunk)
   actual.append({"path":q.relative_to(root).as_posix(),"size":q.stat().st_size,"sha256":h.hexdigest()})
actual.sort(key=lambda x:x["path"])
if files!=actual or m.get("file_count")!=len(actual):fail("file inventory mismatch")
canonical=json.dumps(actual,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
if hashlib.sha256(canonical).hexdigest()!=m.get("tree_sha256"):fail("tree hash mismatch")
print("PASS: independent local build fingerprint; Cloudflare deployment NOT verified")
