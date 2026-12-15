"""Add the editorial skin after preferences58. Retain all inline script bytes/CSP."""
import re, shutil, sys, json, struct, zlib
from pathlib import Path
src=Path(__file__).parent
base=Path(sys.argv[1])
root=base/'public'
dest=root/'play73'
dest.mkdir(exist_ok=True)
for name in ('editorial.css','editorial.js'):
    shutil.copy2(src/name,dest/name)
# Explicit neutral tab icon, so the former branded favicon never appears.
def chunk(tag, data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
(dest/'tab.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\x00\x00\x00\x00'))+chunk(b'IEND',b''))
assets='<link rel="icon" href="/play73/tab.png"><link rel="stylesheet" href="/play73/editorial.css"><script defer src="/play73/editorial.js"></script>'
legacy=re.compile(r'\bguarda\s*anime\b(?![.-][\w])',re.I)
protected=re.compile(r'(<script\b[^>]*>.*?</script\s*>|<style\b[^>]*>.*?</style\s*>|<!--.*?-->)',re.I|re.S)
tag=re.compile(r'(<[^>]+>)',re.S)
def rename(s): return legacy.sub('Play',s)
def patch_part(s):
    s=re.sub(r'Guarda\s*<span\b[^>]*>\s*Anime\s*</span>', 'Play', s,flags=re.I)
    s=re.sub(r'<img\b[^>]*\bsrc\s*=\s*["\'][^"\']*(?:/studio20/sign\.svg|/cinema18/mark\.svg)[^"\']*["\'][^>]*>', '',s,flags=re.I)
    s=re.sub(r'<link\b(?=[^>]*\brel\s*=\s*["\'][^"\']*\bicon\b)[^>]*>', '',s,flags=re.I)
    parts=tag.split(s)
    for i, p in enumerate(parts):
        if i%2==0:
            parts[i]=rename(p)
        elif re.match(r'<meta\b',p,re.I) and re.search(r'(?:og:(?:title|site_name)|twitter:title|application-name|description|apple-mobile-web-app-title)',p,re.I):
            parts[i]=re.sub(r'(\bcontent\s*=\s*)(["\'])(.*?)\2',lambda m:m[1]+m[2]+rename(m[3])+m[2],p,flags=re.I|re.S)
        else:
            parts[i]=re.sub(r'(\b(?:aria-label|alt|title)\s*=\s*)(["\'])(.*?)\2',lambda m:m[1]+m[2]+rename(m[3])+m[2],p,flags=re.I|re.S)
    return ''.join(parts)
def transform(s):
    if '/play73/editorial.css' in s:return s
    if not re.search(r'</head\s*>',s,re.I):return s
    parts=protected.split(s)
    for i in range(0,len(parts),2):parts[i]=patch_part(parts[i])
    s=''.join(parts)
    s=re.sub(r'<html\b([^>]*)>',lambda m:'<html'+m[1]+('' if 'data-dr-play=' in m[1] else ' data-dr-play="true"')+'>',s,count=1,flags=re.I)
    s=re.sub(r'</head\s*>',assets+'</head>',s,count=1,flags=re.I)
    return s
count=0
for file in root.rglob('*.html'):
    old=file.read_text(encoding='utf-8')
    new=transform(old)
    if new!=old:file.write_text(new,encoding='utf-8');count+=1
# PWA display fields only: app identity, scope, start_url and storage keys remain unchanged.
for file in [*root.rglob('*.webmanifest'),*root.rglob('manifest.json')]:
    try: data=json.loads(file.read_text())
    except (ValueError,UnicodeDecodeError):continue
    if not isinstance(data,dict) or not any(k in data for k in ('start_url','display','short_name')):continue
    changed=False
    for field in ('name','short_name','description'):
        if isinstance(data.get(field),str) and rename(data[field])!=data[field]:data[field]=rename(data[field]);changed=True
    if isinstance(data.get('icons'),list) and any(re.search(r'(sign|mark)\.svg',str(x.get('src',''))) for x in data['icons'] if isinstance(x,dict)):
        data['icons']=[x for x in data['icons'] if not isinstance(x,dict) or not re.search(r'(sign|mark)\.svg',str(x.get('src','')))];changed=True
    if changed:file.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
# Wrap the existing Worker: no changes in media, API, redirects, WebSockets or Durable Object.
shutil.copy2(src/'entry.mjs',base/'play73-entry.mjs')
cfg=base/'wrangler.toml'
s=cfg.read_text()
s,n=re.subn(r'(?m)^main\s*=\s*["\']rooms\.mjs["\']\s*$', 'main = "play73-entry.mjs"',s,count=1)
assert n==1 or 'main = "play73-entry.mjs"' in s,'Unexpected worker entry'
cfg.write_text(s)
print('Editorial theme applied to',count,'static pages')
