from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(root/'castle-mark.svg')=='d1a9a35c554a4f63d7157e6b3528630034d6874618b7483f8d635109772f77a4'
assert sha(root.parent/'play119.mjs')=='eae16fd5431103768eaf7b7933c8462bb13152dec01c927e633b9af440d19c36'
data={};names={}
for name,mime in [('castle-mark.svg','image/svg+xml'),('home.css','text/css'),('search.js','application/javascript')]:
    p=root/name
    url=f'/ch-play-c8/{p.stem}-{sha(p)[:14]}{p.suffix}'
    names[p.suffix]=url
    data[url]=[mime+'; charset=utf-8',p.read_text()]
raw=(root/'worker-tail.txt').read_text()
raw=raw.replace('@@FILES@@',json.dumps(data,ensure_ascii=True,separators=(',',':')))
for key,path in names.items():raw=raw.replace('@@'+key+'@@',path)
assert '@@' not in raw
(root/'suffix.mjs').write_text('\n'+raw)
print(names)
