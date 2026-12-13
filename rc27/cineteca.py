from pathlib import Path
import json,sys,html,urllib.parse
root=Path(sys.argv[1])
(root/'scopri').mkdir(exist_ok=True)
(root/'scopri/index.html').write_text(Path(__file__).with_name('scopri.html').read_text())
rows=json.loads((root/'film/catalog.json').read_text())
valid=[f for f in rows if f.get('reviewed') and f.get('local')]
genres=sorted(set(f['genre'] for f in valid))
links=''.join('<a href="/film/?genere='+urllib.parse.quote(g)+'#count">'+html.escape(g)+'</a>' for g in genres)
strip='<section id="drHome" aria-label="Film dal vero per genere"><a class="drTitle" href="/film/">Cinema storico →</a><span>'+str(len(valid))+' corti sul sito</span><div class="drGenres">'+links+'</div></section>'
head='<link rel="stylesheet" href="/film/accesso.css?v=402"><script defer src="/film/accesso.js?v=402"></script>'
for p in root.rglob('*.html'):
 s=p.read_text()
 if '</head>' not in s or '</body>' not in s: continue
 if p==root/'index.html':
  s=s.replace('</body>',strip+'</body>',1)
 p.write_text(s.replace('</head>',head+'</head>',1))
