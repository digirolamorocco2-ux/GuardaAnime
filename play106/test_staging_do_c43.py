import subprocess,sys,tempfile
from pathlib import Path
base=Path(__file__).parent
original=(base/'wrangler-staging-C43-DO-DRAFT.toml').read_text()
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'draft.toml'
 def run(s):
  p.write_text(s)
  return subprocess.run([sys.executable,str(base/'check_staging_do_c43.py'),str(p)],capture_output=True,text=True)
 assert run(original).returncode==0
 cases={
 'production name':original.replace('guardaanime-staging','guardaanime'),
 'public exposure':original.replace('workers_dev = false','workers_dev = true'),
 'production DO class':original.replace('class_name = "FilmRoom"','class_name = "OtherRoom"'),
 'migration mismatch':original.replace('ga-film-room-staging-1','ga-film-room-1'),
 'unreviewed route':original+'\nroute="example.com/*"\n',
 'extra binding':original+'\n[[kv_namespaces]]\nbinding="PROD"\nid="abcd"\n',
 }
 for name,content in cases.items():
  r=run(content)
  assert r.returncode!=0,(name,r.stdout,r.stderr)
 print('PASS: 1 accepted draft and 6 unsafe fixtures rejected')
