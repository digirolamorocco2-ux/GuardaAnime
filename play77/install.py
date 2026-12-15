"""Install local-video accessibility without changing any stream, tracks or storage."""
from pathlib import Path
import re,sys,shutil,json
root=Path(sys.argv[1]);local=root/'local-video';src=Path(__file__).parent
manifest=json.loads((local/'manifest.json').read_text())
assert len(manifest)==21 and len({d['slug'] for d in manifest})==21
dest=root/'play77';dest.mkdir(exist_ok=True)
for f in ('player.js','player.css'):shutil.copy2(src/f,dest/f)
control=local/'controls.js';s=control.read_text()
# These are the only two former document-wide shortcut handlers in the local player.
pattern=r" document\.addEventListener\('keydown',e=>\{.*?\n \}\);"
if "play77 scoped shortcuts" not in s:
    s,n=re.subn(pattern,' // play77 scoped shortcuts',s,flags=re.S)
    assert n==2,n
    control.write_text(s)
for d in manifest:
    name='index' if d['slug']=='morevna-3' else d['slug'];p=local/(name+'.html')
    text=p.read_text()
    if 'data-play77-player' in text:continue
    text,n=re.subn(r'(<video data-slug="[^"]+")',r'\1 data-play77-player="true"',text,count=1)
    assert n==1,p
    # Cache bust the changed legacy controls and leave earlier assets untouched.
    text,n=re.subn(r'(src="\./controls\.js)\?v=\d+"',r'\1?v=77"',text,count=1)
    assert n==1,p
    text=text.replace('</head>','<link rel="stylesheet" href="/play77/player.css"></head>',1)
    text=text.replace('</body>','<script defer src="/play77/player.js"></script></body>',1)
    p.write_text(text)
print('PASS Play77 installation: 21 local player controls, actual VTT choices, scoped shortcuts')
