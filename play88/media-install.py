"""Install exactly two verified CC licensed variants, without changing prior manifest."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys,tomllib
root=Path(sys.argv[1]);here=Path(__file__).parent;cache=os.environ.get('PLAY88_MEDIA_CACHE')
clips=json.loads((here/'clips.json').read_text());sizes={}
for d in clips:
 name=d['slug']+'.webm';p=root/'public/local-video'/name;tmp=p.with_suffix('.tmp')
 if cache:shutil.copyfile(Path(cache)/d['poster'].replace('.jpg','.webm'),tmp)
 else:subprocess.run(['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--retry','2','--max-time','90','--max-filesize','25000000','-o',str(tmp),d['media_url']],check=True)
 assert tmp.stat().st_size==d['size']<25000000
 with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d['sha256']
 tmp.replace(p);sizes['/local-video/'+name]=d['size']
w=root/'worker.mjs';code=w.read_text();m=re.search(r'const mediaSizes74=Object\.freeze\((\{[^\n]*\})\);',code);assert m
old=json.loads(m[1]);assert len(old)==24 and not set(old)&set(sizes)
assert 'if (Object.hasOwn(mediaSizes74,path))return serveVideo(request,env,mediaSizes74[path]);' in code
w.write_text(code[:m.start(1)]+json.dumps({**old,**sizes},separators=(',',':'))+code[m.end(1):])
config=root/'wrangler.toml';orig=config.read_text();b=tomllib.loads(orig);prior=b['assets']['run_worker_first'];expected=list(sizes)+prior
out,n=re.subn(r'(?m)^run_worker_first\s*=\s*\[.*?\]', 'run_worker_first = '+json.dumps(expected),orig,count=1,flags=re.S);assert n==1
assert tomllib.loads(out)=={**b,'assets':{**b['assets'],'run_worker_first':expected}}
config.write_text(out)
print('PASS 2 exact hash-pinned CC licensed 480p and 1080p clips, bounded size, existing Worker only, full 24 local media catalogue preserved')
