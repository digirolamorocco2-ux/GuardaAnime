"""Install only pre-reviewed, byte-identical silent WebMs, with no runtime downloads on a cache hit."""
import concurrent.futures, hashlib, json, shutil, subprocess
from pathlib import Path
from urllib.parse import urlparse

def install(source,root):
    dest=root/'film'
    shutil.copytree(source,dest,dirs_exist_ok=True)
    records=json.loads((dest/'catalog.json').read_text())
    def get(f):
        assert urlparse(f['video']).hostname=='upload.wikimedia.org' and f['video'].startswith('https://')
        name=f['sha256'][:20]+'.webm'
        try:
            result=subprocess.run(['curl','-fsS','--max-time','35','--max-filesize','15000000',f['video']],stdout=subprocess.PIPE,timeout=40,check=True)
            if hashlib.sha256(result.stdout).hexdigest()==f['sha256']:
                (dest/name).write_bytes(result.stdout)
                f['local']='/film/'+name
        except (OSError,subprocess.SubprocessError):
            pass
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(get,records))
    print('Film dal vero, copie locali:',sum('local' in r for r in records))
    (dest/'catalog.json').write_text(json.dumps(records,ensure_ascii=False))
