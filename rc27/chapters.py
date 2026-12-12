"""Append the licensed Pepper & Carrot collection to RC26."""
import io,hashlib,json,re,zipfile,os
from pathlib import Path
def append(root):
 src=Path(__file__).parent/'media'
 meta=json.loads((src/'series.json').read_text())
 dest=root/'serie-locali'
 raw=b''.join(f.read_bytes() for f in sorted(Path(os.environ.get('GA_PARTS27',src)).glob('pages.part*')))
 assert hashlib.sha256(raw).hexdigest()==meta['sha']
 expected=set()
 for n,ep in enumerate(meta['episodes'],21):
  assert set(ep['langs'])=={'it','de','fr','en','es','pt'}
  for lang,item in ep['langs'].items():
   assert item['credit'] and item['url'].startswith('https://www.peppercarrot.com/'+lang+'/webcomic/')
   for i,page in enumerate(item['pages']):
    assert page==f'{lang}-{n}-{i}.jpg'
    expected.add(page)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert set(z.namelist())==expected
  for name in sorted(expected):
   page=z.read(name)
   if (dest/name).exists():assert (dest/name).read_bytes()==page
   else:(dest/name).write_bytes(page)
 index=dest/'index.html'
 html=index.read_text()
 old=re.search('id="book22">(.*?)</script>',html,re.S)[1]
 items=json.loads(old)
 assert len(items)==20
 items.extend(meta['episodes'])
 assert len(items)==23
 html=html.replace(old,json.dumps(items,ensure_ascii=False).replace('<','\\u003c')).replace('Leggi · 20','Leggi · 23').replace('20 episodi','23 capitoli')
 index.write_text(html)
 site=dest/'site.js'
 site.write_text(site.read_text().replace('20 episodi da leggere','23 capitoli da leggere'))
 reader=dest/'reader.js'
 reader.write_text(reader.read_text().replace("n>16?","n>20?").replace("img.src=entry.pages[page];","img.fetchPriority='high';img.src=entry.pages[page];").replace("if(!start||paper.","if(e.touches.length||!start||paper."))
 js=root/'local-video/cinema21.js'
 limits=json.dumps([len(ep['langs']['it']['pages'])-2 for ep in items])
 js.write_text(js.read_text().replace('18,19,20].map','18,19,20,21,22,23].map').replace('i<=20;i++','i<=23;i++').replace("n<=9)add('ga.page22.","n<="+limits+"[i-1])add('ga.page22."))
 return items
