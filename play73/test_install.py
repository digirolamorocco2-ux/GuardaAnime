"""Regression of safe static transformation. The supplied tree must be reconstructed."""
import re,sys,hashlib,subprocess
from pathlib import Path
import tempfile,shutil
script_re=re.compile(r'<script\b[^>]*>.*?</script\s*>',re.I|re.S)
path=Path(sys.argv[1]).resolve()
source=Path(__file__).parent
before={}
for f in (path/'public').rglob('*.html'):
    data=f.read_text()
    before[f]=(script_re.findall(data),re.findall(r'\b(?:src|href)=(["\'])([^"\']+)\1',data))
subprocess.run([sys.executable,str(source/'install.py'),str(path)],check=True)
count=0
for f,(scripts,links) in before.items():
    text=f.read_text()
    if '</head>' not in text:continue
    assert '/play73/editorial.css' in text and 'data-dr-play="true"' in text,f
    assert all(x in text for x in scripts),f'Inline script or CSP input changed: {f}'
    for quote,url in links:
        if ('/studio20/sign.svg' in url or '/cinema18/mark.svg' in url or re.search(r'favicon\.',url)):continue
        assert url in text,(f,url)
    title=re.search(r'<title>(.*?)</title>',text,re.I|re.S)
    assert not title or 'guardaanime' not in title.group(1).lower(),f
    count+=1
# A second pass must leave HTML bytes unchanged.
digests={f:hashlib.sha256(f.read_bytes()).digest() for f in before}
subprocess.run([sys.executable,str(source/'install.py'),str(path)],check=True)
assert all(hashlib.sha256(f.read_bytes()).digest()==h for f,h in digests.items())
print('PASS static branding, script/URL preservation and idempotence',count,'pages')
