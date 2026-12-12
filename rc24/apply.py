from pathlib import Path
import json,re,sys,shutil
root=Path(sys.argv[1]);src=Path(__file__).parent;dest=root/'schede24'
db=(dest/'catalog.json').read_text()
shared=(src/'sheet.js').read_text()
cards=(src/'card.js').read_text()
(dest/'base.js').write_text('window.catalog24='+db+';\n'+shared+'\nwindow.sheetTools24=createSheet24(window.catalog24);\n'+cards)
for name in ['sheet.css','client.js']:shutil.copy(src/name,dest)
style='<link rel="stylesheet" href="/schede24/sheet.css?v=31">'
client='<script src="/schede24/client.js?v=31"></script>'
filters='''<select id="provider24" aria-label="Guida o piattaforma"><option value="">Tutte le schede</option><option value="guides">Con guida</option><option value="official">Link episodi</option><option value="Crunchyroll">Crunchyroll</option><option value="Netflix">Netflix</option><option value="notes">Con trama</option></select><select id="length24" aria-label="Durata singola"><option value="">Tutte le durate</option><option value="short">Fino a 15 minuti</option><option value="medium">Oltre 15–30 min</option><option value="long">Oltre 30 minuti</option></select>'''
def once(s,frm,to):
 assert s.count(frm)==1,(frm[:70],s.count(frm))
 return s.replace(frm,to)
module=root.parent/'anime-pages.mjs'
s=module.read_text()
a=s.index("  const name=key==='21'");b=s.index('    new URL(\'/anime/\'+key',a)
s=s[:a]+"""  const name=tools24.facts(anime,key).display;
  const editorial=key==='21'?await episodeGuide(request,assets):'';
  return new Response(documentPage(name,tools24.render(anime,key,true)+editorial,
"""+s[b:]
s=s.replace('</head><body class="detail22">',style+'</head><body class="detail22">').replace('</footer></body></html>', '</footer>'+client+'</body></html>')
s=s.replace('<a href="/">GuardaAnime</a>','<a class="brand24" href="/"><img src="/studio20/sign.svg" width="32" height="32" alt="">Guarda<span>Anime</span></a>').replace('href="/?catalogo=1"','href="/anime"')
module.write_text(shared+'\nconst tools24=createSheet24('+db+');\n'+s)
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 s=s.replace('GuardaAnime 3.0 RC23 — Professional Search &amp; TV Casting','GuardaAnime · Anime, episodi e film | RC26')
 s=once(s,'</head>',style+'<script src="/schede24/base.js"></script></head>')
 s=once(s,'</body>',client+'</body>')
 s=once(s,'<select id="searchSource"',filters+'<select id="searchSource"')
 s=once(s,'function title(a){return aliases','function title(a){return window.catalog24.notes[a.mal_id]?.title||aliases')
 s=once(s,'const fullRecord={picture:r.picture',"""const fullRecord={sec24:window.sheetTools24.seconds(r.duration),studios:Array.isArray(r.studios)?r.studios.filter(s=>typeof s==='string'):[],producers:Array.isArray(r.producers)?r.producers.filter(s=>typeof s==='string'):[],season24:r.animeSeason?.season,picture:r.picture""")
 s=s.replace('seed.titles=[','seed.original24=r.title;seed.titles=[')
 s=once(s,'const base = localCatalog.slice();','const base = localCatalog.map(a=>({...a}));')
 s=once(s,'localCatalog.push(...base);','localCatalog.push(...base.map(a=>({...a})));')
 s=once(s,"const genreText = [","""const note24=window.catalog24.notes[anime.mal_id];
  const genreText = [...(anime.studios||[]).map(window.sheetTools24.brand),...(note24?.people||[]),...window.sheetTools24.labels((anime.genres||[]).map(g=>g.name||g)),""")
 s=once(s,"const synopsisText = norm([","const synopsisText = norm([note24?.summary,")
 s=once(s,"if (terms.every(term => doc.genreText.some", """if (doc.genreText.includes(query))score=Math.max(score,610);
  if (terms.every(term => doc.genreText.some""")
 s=once(s,'function matchesFilters(a,f){const tags=',"""function matchesFilters(a,f){
 const guide=window.catalog24.guides[a.mal_id],vendor=window.catalog24.providers[a.mal_id],p=f.provider24,d=f.length24;
 if(p&&!(p==='guides'?guide:p==='official'?guide?.links:p==='notes'?window.catalog24.notes[a.mal_id]:vendor?.[p]))return false;
 if(d&&(!a.sec24||(d==='short'?a.sec24>900:d==='medium'?a.sec24<=900||a.sec24>1800:a.sec24<=1800)))return false;
 if(!f.genre&&!f.year&&!f.minimum&&!f.type&&!f.state)return true;
 const tags=""")
 for keys in ["'genre','type','year','state','minimum'","'genre','year','type','state','minimum'","'genre','year','state','minimum'"]:
  s=s.replace('['+keys+']','['+keys+",'provider24','length24']").replace('['+keys+",'q']", '['+keys+",'provider24','length24','q']")
 s=once(s,"card.append(art,favorite,info);","card.append(art,favorite,info);polishCard24(card,anime);")
 s=s.replace("const sub=E('span',type==='tv'?(a.episodes?a.episodes+' ep.':'Serie TV'):'Film'","const sub=E('span',type==='tv'?'Serie TV':'Film'")
 s=s.replace("info.querySelectorAll('.meta,.watch-meta,.page-link,.episodeLink19')","info.querySelectorAll('.meta,.watch-meta,.page-link,.episodeLink19,.genres24')")
 s=s.replace("['Serie da scoprire',pick([21,1,5114,16498,1535,11061,40748,52991],series),'tv'],","""['Serie da scoprire',pick([52991,21,1,5114,16498,1535,11061,40748,50265,20583,37521,44511],series),'tv'],
  ['Su Netflix e Crunchyroll',inOrder([52701,58939,38668,33489,40060,40052,34933,36904,32182,34572,32995,13601]),'providers'],""")
 s=s.replace("['Film anime',pick([199,32281,523,431,512,28851,37786],films)","['Film anime',pick([199,32281,523,431,512,28851,164,16664,2890,513,597,50594],films)")
 s=s.replace("   $('type').value=type;go('search');","   $('type').value=type==='providers'?'':type;if(type==='providers')$('provider24').value='platforms';go('search');")
 s=s.replace('<option value="guides">Con guida','<option value="platforms">Piattaforme</option><option value="guides">Con guida')
 s=s.replace("p==='guides'?guide:", "p==='platforms'?vendor:p==='guides'?guide:")
 s=once(s,"try{if(!Number.isSafeInteger(a.mal_id) || a.local)","""if(window.show24){
 const record=a.local&&a.original24?a:localCatalog.find(r=>r.mal_id===a.mal_id);
 if(record?.local&&(record.sources?.length||record.synopsisIT||window.catalog24.notes[a.mal_id])){
  window.show24(record,d,()=>n===detailSeq);return;
 }
 }try{if(!Number.isSafeInteger(a.mal_id) || a.local)""")
 s=once(s,'if(!host||token!==seq||!Number.isSafeInteger(id)||id<1)return result;', 'if(!host||token!==seq||!Number.isSafeInteger(id)||id<1||!window.catalog24.guides[id])return result;')
 s=s.replace("visible.length+' episodi corrispondenti su '+rows.length+' censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video'","visible.length+' di '+rows.length+' episodi in guida · '+rows.filter(official).length+' link ufficiali'")
 s=s.replace("rows.length+' episodi censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video'","rows.length+' episodi in guida'")
 s=s.replace("'Guida interattiva · Cerca e segna come visto →'","'Apri la guida e segna gli episodi visti →'").replace("?'Ultimo episodio aperto: '+progress.number:'Nessun episodio aperto'","?'Ultimo episodio aperto · '+progress.number:''")
 s=s.replace("risultati nel catalogo locale","schede trovate").replace("risultato nel catalogo locale","scheda trovata")
 s=s.replace(r'crunchyroll\.com\/it\/watch\/',r'crunchyroll\.com\/(?:(?:it|es|id)\/)?watch\/[A-Z0-9]+\/[a-z0-9-]+$')
 s=once(s,'const seed=seen.has(id)',"""const duplicate24=!match&&r.title.toLowerCase().includes('frieren')&&['x4f88c25d','xed6f613c','x0098e3f1','x279b9d25','x87785f04','xb320dab9'].includes(animeKey(id));
 const seed=seen.has(id)""")
 s=once(s,'const fullRecord={sec24:', 'const fullRecord={duplicate24,sec24:')
 s=once(s,'for (const anime of localCatalog) {','for (const anime of localCatalog) {if(anime.duplicate24)continue;')
 s=s.replace('filter(a=>matchesFilters(a,f))','filter(a=>!a.duplicate24&&matchesFilters(a,f))')
 s=s.replace('const keep={...seed};','const keep={...seed};for(const k of ["genres","year","score","type","episodes","status","images","studios","sec24","season24"])if(fullRecord[k]&&fullRecord[k].length!==0)delete keep[k];')
 s=s.replace("const genreText = [...(anime.studios||[]).map(window.sheetTools24.brand)","const genreText = [...(anime.studios||[])")
 s=s.replace("if (score) ranked.push({anime:doc.anime,score:score+", "if (score) ranked.push({anime:doc.anime,score:score+(window.catalog24.notes[doc.anime.mal_id]?60:0)+")
 s=s.replace("d.replaceChildren(E('p','Caricamento scheda…'));window.scrollTo({top:0,behavior:'smooth'})","d.replaceChildren(E('p','Caricamento scheda…'));window.scrollTo({top:0,behavior:'instant'})")
 s=s.replace("13 video locali","21 video locali")
 s=s.replace("+(doc.anime.score||0)*0.01", "+(doc.anime.status==='Not yet aired'?0:(doc.anime.score||0)*0.01)")
 s=s.replace("if(type)return c;", """if(type==='providers'){
   const names=Object.keys(window.catalog24.providers[a.mal_id]||{}).join(' · ');
   if(names)c.querySelector('.flag19')?.replaceWith(E('span',names,'kind20'));
   }
   if(type)return c;""")
 f.write_text(s)
p=root/'local-video/search.js'
s=p.read_text().replace("['genre','year','type','state','minimum']","['genre','year','type','state','minimum','provider24','length24']")
p.write_text(s)
