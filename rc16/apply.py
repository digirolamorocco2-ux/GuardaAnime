from pathlib import Path
import json,shutil,sys,re
src=Path(__file__).parent
root=Path(sys.argv[1])
shutil.copytree(src/'art',root/'ga16',dirs_exist_ok=True)
data=json.loads((src/'sources.json').read_text())
for file in [root/'index.html',*[root/x/'index.html' for x in ('anime','novita','prossimamente','calendario','preferiti','cinema','serie-tv','profilo')]]:
    s=file.read_text()
    if 'ga16-shelf' in s:continue
    s=s.replace('GuardaAnime 3.0 RC10','GuardaAnime 3.0 RC16').replace('GuardaAnime 3.0 RC15','GuardaAnime 3.0 RC16')
    s=s.replace('href="./local-video/catalogo.html"','href="/local-video/catalogo.html"')
    s=s.replace('</head>','<style>'+(src/'home.css').read_text()+'</style></head>')
    s=s.replace('</body>','<script>'+(src/'home.js').read_text().replace('SOURCE_LINKS',json.dumps([x['source'] for x in data]))+'</script></body>')
    file.write_text(s)
catalog=root/'local-video/catalogo.html'
s=catalog.read_text()
if 'guarda=0' not in s:
    links=''.join(f'<section><h2>{name}</h2><a class="action" href="/?guarda={i}">Riproduci</a></section>' for i,name in enumerate(['Pepper &amp; Carrot · Gli ingredienti segreti','Caminandes · Llama Drama','Caminandes · Gran Dillama','Caminandes · Llamigos']))
    catalog.write_text(s.replace('</main>',links+'</main>'))
