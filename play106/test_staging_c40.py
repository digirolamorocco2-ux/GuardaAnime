#!/usr/bin/env python3
"""C40 safety guard tests; fixture only, no network/deploy."""
import subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).parent
draft=(base/"wrangler-staging-C40-DRAFT.toml").read_text()
checker=base/"check_staging_c40.py"
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"staging.toml"
 def check(text):
  p.write_text(text)
  return subprocess.run([sys.executable,str(checker),str(p)],capture_output=True,text=True)
 assert check(draft).returncode==0
 assert check(draft.replace('guardaanime-staging','guardaanime')).returncode!=0
 assert check(draft+'\nroute = "digirolamorocco.com/*"\n').returncode!=0
 assert check(draft+'\n[[durable_objects.bindings]]\nname="GA_ROOM"\nclass_name="FilmRoom"\n').returncode!=0
 assert check(draft.replace('workers_dev = false','workers_dev = true')).returncode!=0
 print("PASS C40: isolated draft and 4 unsafe configuration refusals")
