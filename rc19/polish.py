from pathlib import Path
import sys
root=Path(sys.argv[1])
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 s=s.replace('card.append(poster,favorite,info);',"""const art=E('div',null,'art19');
 const color=Array.from(title(anime)).reduce((h,ch)=>(h*31+ch.codePointAt(0))%360,0);
 art.style.setProperty('--tone',color+'deg');
 const fallback=E('span',title(anime),'fallback19');fallback.setAttribute('aria-hidden','true');
 fallback.onclick=poster.onclick;
 art.append(poster,fallback);
 const flag=anime.mediaKind||trIt(anime.type);
 if(flag)art.append(E('small',flag,'flag19'));
 const meta=info.querySelector('.meta');
 if(meta)meta.textContent=[anime.year||anime.aired?.prop?.from?.year,anime.ageLabel,anime.score?'★ '+anime.score:null].filter(Boolean).join(' · ');
 if(art.querySelector('.flag19')&&meta&&!meta.textContent)meta.remove();
 if(info.querySelector('.episodeLink19'))info.querySelector('.page-link')?.remove();
 else if(info.querySelector('.page-link'))info.querySelector('.page-link').textContent='Scheda ↗';
 card.append(art,favorite,info);""")
 s=s.replace('</body>','<script src="/local-video/profile.js"></script></body>')
 f.write_text(s)
for f in (root/'local-video').glob('*.html'):
 s=f.read_text()
 if '<video ' in s:
  s=s.replace('</body>','<script src="./controls.js"></script></body>')
 f.write_text(s)
import json
src=Path(__file__).parent
files=sorted('/local-video/'+p.name for p in (root/'local-video').glob('*.webm'))
assert len(files)==21
conf=root.parent/'wrangler.toml'
conf.write_text(conf.read_text().replace('run_worker_first = [','run_worker_first = ['+json.dumps(files)[1:-1]+', '))
w=root.parent/'worker.mjs'
sizes={path:(root/path.lstrip('/')).stat().st_size for path in files}
assert all(0<size<=25000000 for size in sizes.values()), sizes
worker=w.read_text()
assert worker.count('    const page =')==1
worker=worker.replace('    const page =','    if (Object.hasOwn(mediaSizes74,path))return serveVideo(request,env,mediaSizes74[path]);\n    const page =')
worker='const mediaSizes74=Object.freeze('+json.dumps(sizes,separators=(',',':'))+');\n'+worker
w.write_text(worker+'\n'+(src/'range.js').read_text())
for f in [root/'index.html',*root.glob('*/index.html'),root/'local-video/catalogo.html']:
 s=f.read_text()
 if 'id="data19"' not in s:continue
 s=s.replace('<option value="resume">Continua a guardare</option>','<option value="resume">Continua a guardare</option><option value="saved">La mia lista</option><option value="seen">Già visti</option>')
 s=s.replace("filter.value==='resume'?!active:filter.value&&filter.value!==card.dataset.kind","filter.value==='resume'?!active:filter.value==='saved'?!saved19:filter.value==='seen'?!seen19:filter.value&&filter.value!==card.dataset.kind")
 s=s.replace('card.hidden=!!((filter.value',"""let saved19=false,seen19=false;
   try{saved19=localStorage.getItem('ga.watch.'+card.dataset.slug)==='1';seen19=!!localStorage.getItem('ga.done.'+card.dataset.slug)}catch{}
   card.hidden=!!((filter.value""")
 f.write_text(s)
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if "row.append(...anime.map(animeCard))" not in s:continue
 s=s.replace('row.append(...anime.map(animeCard));',"""section.classList.add(type?'shelf19':'official19');
  if(!type)action.textContent='Tutte le fonti';
  row.append(...anime.map(a=>{
   const c=animeCard(a);
   if(type)return c;
   const info=c.querySelector('.info'),many=a.mal_id===2224;
   info.querySelectorAll('.meta,.watch-meta,.page-link,.episodeLink19').forEach(n=>n.remove());
   c.querySelector('.flag19')?.remove();
   info.prepend(E('small','Yamato Animation','studio19'));
   info.append(E('span',watchCatalog.get(a.mal_id),'sub19'));
   const play=E('button',many?'Scegli episodio →':'▶ Guarda ep. 1','playOfficial19');
   play.setAttribute('aria-label',play.textContent+' · '+title(a));
   play.onclick=()=>{if(many)location.href='/local-video/episodi.html?tipo=link&serie=2224';
    else document.dispatchEvent(new CustomEvent('startOfficial19',{detail:a.mal_id===37345?'Plunderer':'Fire Force'}))};
   info.append(play);
   return c;
  }));""").replace("function playEpisode(episode, series) {","""document.addEventListener('startOfficial19',e=>{
 const item=entries.find(x=>x.id&&x.series===e.detail);
 if(item)playEpisode(item,item.series);
});
function playEpisode(episode, series) {""")
 f.write_text(s)
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if "art.append(poster,fallback)" not in s:continue
 s=s.replace("art.append(poster,fallback);","""art.append(poster,fallback);
 const reveal19=()=>{if(poster.naturalWidth>=16&&!poster.classList.contains('posterUnavailable'))art.classList.add('loaded19')};
 poster.addEventListener('load',reveal19);reveal19();""")
 f.write_text(s)
guide=(root/'local-video/episodi.html').read_text()
data=guide.split('id="seriesData">',1)[1].split('</script>',1)[0]
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 s=s.replace('<script src="/local-video/profile.js">',f'<script type="application/json" id="seriesData20">{data}</script><script src="/local-video/profile.js">')
 f.write_text(s)
