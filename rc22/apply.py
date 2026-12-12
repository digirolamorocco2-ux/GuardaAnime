from pathlib import Path
import json,sys,hashlib,zipfile,io,shutil,re
root=Path(sys.argv[1]);src=Path(__file__).parent;local=root/'local-video'
dest=root/'serie-locali';dest.mkdir(exist_ok=True)
for f in [*src.glob('*.css'),*src.glob('*.js')]:shutil.copy(f,dest)
book={'episodes':[]}
for batch in [src,src.parent/'rc23',src.parent/'rc24',src.parent/'rc25',src.parent/'rc26']:
 data=json.loads((batch/'series.json').read_text())
 raw=b''.join(f.read_bytes() for f in sorted(batch.glob('pages.part*')))
 assert hashlib.sha256(raw).hexdigest()==data['sha']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  for name in z.namelist():
   assert re.fullmatch('[a-z]{2}-(?:[1-9]|1[0-9]|20)-[0-9]+[.]jpg',name)
   (dest/name).write_bytes(z.read(name))
 book['episodes'].extend(data['episodes'])
assert len(book['episodes'])==20
for n,comic in enumerate(book['episodes'],1):
 assert len(comic['langs'])==6
 for lang,version in comic['langs'].items():
  assert all((dest/page).is_file() and page.startswith(f'{lang}-{n}-') for page in version['pages'])
films=json.loads((local/'manifest.json').read_text())
head='<link rel="stylesheet" href="/serie-locali/site.css"><script defer src="/serie-locali/site.js"></script>'
for p in sorted({root/'index.html',*root.glob('*/index.html'),*local.glob('*.html')}):
 s=p.read_text()
 if 'cinema21.js' not in s:continue
 s=s.replace('</head>',head+'</head>')
 if 'id="data19"' in s:
  for slug in ['caminandes-1','caminandes-2','caminandes-3','namakura-gatana','kobutori-jiisan']:
   pos=s.index('<small>',s.index('data-slug="'+slug+'"'))
   s=s[:pos+7]+'Guida in 6 lingue · '+s[pos+7:]

 p.write_text(s)
module=root.parent/'anime-pages.mjs'
module.write_text(module.read_text().replace('</head><body>',head+'</head><body class="detail22">'))
template=(src/'collection.html').read_text()
(dest/'index.html').write_text(template.replace('BOOK22',json.dumps(book['episodes'],ensure_ascii=False).replace('<','\\u003c')).replace('HEAD22',head))
