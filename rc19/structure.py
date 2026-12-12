from pathlib import Path
import sys
root=Path(sys.argv[1])
worker=root.parent/'worker.mjs'
source=worker.read_text()
anchor="    if (path.startsWith('/anime/'))"
assert source.count(anchor)==1
worker.write_text(source.replace(anchor,"    if (path === '/anime/' || path === '/anime') return env.ASSETS.fetch(request);\n"+anchor))
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 s=s.replace('<body><header class="mast18">',"""<body><script>if(/^\\/(anime|novita|prossimamente|calendario|preferiti|cinema|serie-tv|profilo)\\/$/.test(location.pathname))history.replaceState(history.state,'',location.pathname.slice(0,-1)+location.search+location.hash)</script><header class="mast18">""")
 s=s.replace('go=function(v){originalGo(v);',"""go=function(v){const extra=document.querySelector('.rc14-section');if(extra)extra.hidden=true;
 nav.querySelectorAll('.rc14-link').forEach(x=>x.removeAttribute('aria-current'));originalGo(v);""")
 s=s.replace("const section=document.createElement('main');section.className='rc14-section';nav.after(section);","""const section=document.createElement('div');section.className='rc14-section';document.querySelector('#browseView').before(section);
 const sectionPath=location.pathname;
 function showSection(){
  if(location.pathname!==sectionPath)return;
  document.title=label+' | GuardaAnime';
  document.querySelector('.rc14-page').textContent=label;
  nav.querySelectorAll('[aria-current]').forEach(n=>n.removeAttribute('aria-current'));
  nav.querySelector('a[href="'+sectionPath+'"]').setAttribute('aria-current','page');
  section.hidden=false;$('detailPage').hidden=true;
  $('browseView').hidden=sectionPath==='/profilo';
  if(sectionPath!=='/profilo'){
   view='search';page=1;
   for(const id of ['genre','year','state','minimum','q'])$(id).value='';
   $('searchSource').value='local';$('sort').value='score';$('type').value=sectionPath==='/cinema'?'movie':'tv';load();
  }
 }
 window.addEventListener('popstate',showSection);showSection();""")
 start=s.index("section.innerHTML='<h2>Catalogo '+label")
 end=s.index('\n}',start)
 s=s[:start]+"""section.innerHTML=sectionPath==='/cinema'?'<strong>Film di animazione</strong><a href="/local-video/catalogo.html">Corti da vedere qui →</a>':'<strong>Serie di animazione</strong><a href="/local-video/episodi.html">Sfoglia le guide agli episodi →</a>';"""+s[end:]
 s=s.replace("if(e.key==='Escape'&&!$('detailPage').hidden)", "if(e.key==='Escape'&&!document.querySelector('dialog[open]')&&!$('detailPage').hidden)")
 s=s.replace('<script src="/local-video/discover.js"></script>','<script src="/local-video/discover.js"></script><script src="/local-video/navigation.js"></script>')
 f.write_text(s)
