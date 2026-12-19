#!/usr/bin/env python3
"""C37 additional deterministic and mutation tests, offline only."""
import json,subprocess,sys,tempfile
from pathlib import Path
script=Path(__file__).with_name("fingerprint_c35.py")
sha="b"*40
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/"build";(root/"public").mkdir(parents=True)
 (root/"public"/"index.html").write_text("v1")
 (root/"worker.mjs").write_text("export default {}")
 (root/"wrangler.toml").write_text('name="test"')
 def run(commit=sha):
  p=subprocess.run([sys.executable,str(script),str(root),commit],capture_output=True,text=True)
  return p
 a=run();z=run();assert a.returncode==0 and a.stdout==z.stdout
 first=json.loads(a.stdout)
 assert first["file_count"]==3 and first["verified_cloudflare_match"] is False
 (root/"public"/"index.html").write_text("v2")
 changed=run();assert changed.returncode==0
 assert json.loads(changed.stdout)["tree_sha256"]!=first["tree_sha256"]
 assert run("invalid").returncode!=0
 (root/"worker.mjs").unlink()
 assert run().returncode!=0
 print("PASS C37: deterministic output, mutation detection, invalid SHA refusal, missing Worker refusal")
