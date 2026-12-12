from pathlib import Path
import sys,json,hashlib,subprocess
root=Path(sys.argv[1])/'local-video'
for i,item in enumerate(json.loads(Path(__file__).with_name('sources.json').read_text())):
    file=root/f'ga{i}.webm'
    if not file.exists():
        subprocess.run(['curl','-fsSL','--retry','3','--max-time','110',item['url'],'-o',str(file)],check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest()!=item['sha']:raise ValueError(file)
