"""Generate compact Workers Static Assets from the bundled licensed snapshot."""
import gzip
import json
from pathlib import Path
from collections import defaultdict

root=Path(__file__).resolve().parents[1]
output=root/'public/data'
output.mkdir(exist_ok=True)
with gzip.open(root/'public/catalog-2026-27.json.gz','rt') as source:
    snapshot=json.load(source)

def key_for(row):
    for url in row['sources']:
        if url.startswith('https://myanimelist.net/anime/'):
            number=url.split('/')[4]
            if number.isascii() and number.isdigit():
                return str(int(number))
    seed='local:'+json.dumps(sorted(row['sources']),ensure_ascii=False,separators=(',',':'))+':'+row['title']
    value=0x811c9dc5
    for byte in seed.encode():
        value=((value^byte)*0x01000193)&0xffffffff
    return f'x{value:08x}'

buckets=defaultdict(dict)
seen={}
for row in snapshot['data']:
    key=key_for(row)
    if key in seen:
        if key.startswith('x') and seen[key]!=row['title']:
            raise ValueError(f'Collision for {key}')
        continue
    seen[key]=row['title']
    vector=int(key[1:],16) if key.startswith('x') else int(key)
    fields=('title','type','episodes','status','animeSeason','picture','synonyms','sources','tags','relatedAnime')
    buckets[vector%128][key]={field:row[field] for field in fields if field in row}
assert len(seen)==len(snapshot['data']),len(seen)
for bucket, rows in buckets.items():
    (output/f'anime-{bucket}.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
keys=list(seen)
for index, start in enumerate(range(0,len(keys),5000),1):
    (output/f'sitemap-{index}.json').write_text(json.dumps(keys[start:start+5000],separators=(',',':')))
print(f'{len(seen)} anime in {len(buckets)} shards')
