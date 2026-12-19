#!/usr/bin/env python3
"""C38 fixture checks: manifest verifier positive, mutation, forged attestation."""
import json,subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).parent
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/"build";(root/"public").mkdir(parents=True)
 (root/"public"/"index.html").write_text("fixture")
 (root/"worker.mjs").write_text("export default {}")
 (root/"wrangler.toml").write_text('name="fixture"')
 manifest=Path(d)/"manifest.json"
 gen=subprocess.run([sys.executable,str(base/"fingerprint_c35.py"),str(root),"a"*40,str(manifest)],capture_output=True,text=True)
 assert gen.returncode==0,gen.stderr+gen.stdout
 def verify():return subprocess.run([sys.executable,str(base/"verify_manifest_c38.py"),str(root),str(manifest)],capture_output=True,text=True)
 assert verify().returncode==0
 (root/"public"/"index.html").write_text("changed")
 assert verify().returncode!=0
 (root/"public"/"index.html").write_text("fixture")
 obj=json.loads(manifest.read_text());obj["verified_cloudflare_match"]=True
 manifest.write_text(json.dumps(obj))
 assert verify().returncode!=0
 print("PASS C38: authentic local manifest accepted; changed content and forged Cloudflare attestation rejected (synthetic)")
