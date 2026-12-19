#!/usr/bin/env python3
"""C36 offline negative/positive gates; never invokes Cloudflare."""
import json,subprocess,sys,tempfile
from pathlib import Path
script=Path(__file__).with_name('fingerprint_c35.py')
sha='a'*40
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp)/'build'; (root/'public').mkdir(parents=True)
 (root/'public'/'index.html').write_text('<h1>fixture</h1>')
 (root/'worker.mjs').write_text('export default {}')
 (root/'wrangler.toml').write_text('name="fixture"')
 out=Path(tmp)/'manifest.json'
 def run(*args):return subprocess.run([sys.executable,str(script),*map(str,args)],capture_output=True,text=True)
 good=run(root,sha,out)
 assert good.returncode==0,good.stderr+good.stdout
 obj=json.loads(out.read_text());assert obj['file_count']==3 and obj['verified_cloudflare_match'] is False
 assert run(root,sha,root/'manifest.json').returncode!=0
 (root/'public'/'linked').symlink_to(root/'worker.mjs')
 assert run(root,sha,out).returncode!=0
 print('PASS: C36 synthetic fingerprint, in-tree output refusal, symlink refusal')
