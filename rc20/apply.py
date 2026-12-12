from pathlib import Path
import re,sys,shutil,colorsys
src=Path(__file__).parent
root=Path(sys.argv[1])
dest=root/'studio20';dest.mkdir()
for f in src.iterdir():
 if f.suffix in ('.svg','.ttf','.txt','.js','.css'):shutil.copy(f,dest)
base=root/'cinema18'
for file in ['mark.svg','manrope.ttf']:(base/file).unlink()
def palette(m):
 h=m[1];r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 hue,light,sat=colorsys.rgb_to_hls(r,g,b)
 if light<.32 and sat>.075:
  rgb=colorsys.hls_to_rgb(.52,min(.29,light),.115)
 elif .54<hue<.91 and sat>.11:
  rgb=colorsys.hls_to_rgb(.46,light,min(.68,sat))
 elif .07<hue<.18 and sat>.42:
  rgb=colorsys.hls_to_rgb(.196,light,.98)
 else:return m[0]
 return '#'+''.join('%02x'%round(x*255) for x in rgb)+h[6:]
def adapt(s):
 s=re.sub(r'#([a-fA-F0-9]{6}(?:[a-fA-F0-9]{2})?)\b',palette,s)
 return s.replace('Manrope','DMStudio').replace('cinema18/mark.svg','studio20/sign.svg').replace('GuardaAnime 3.0 RC19','GuardaAnime 3.0 RC20')
for f in [base/'theme.css',root/'local-video/style19.css',root/'anime-page.css']:
 s=adapt(f.read_text())
 if f.name=='theme.css':s=s.split('\n',1)[1]
 if f.name=='anime-page.css':s='@import url("/studio20/studio.css");\n'+s
 f.write_text(s)
for f in [root/'local-video/profile.js',root/'local-video/discover.js']:
 s=adapt(f.read_text())
 if f.name=='discover.js':s=s.replace("if(series)title.textContent=", "card.dataset.search20=card.dataset.search20||f.title;if(series)title.textContent=")
 f.write_text(s)
f=root/'local-video/search.js'
f.write_text(f.read_text().replace("title:c.querySelector('h3').textContent","title:c.querySelector('h3').textContent,keywords21:c.dataset.search20||''"))
f=base/'theme.js'
s=f.read_text()
a=s.index(' const titles=[');b=s.index(' let active=',a)
s=s[:a]+""" const titles=[
  ['Spring','spring','spring','Fantasy · 7 min 44 s','Una giovane pastora e il suo cane risvegliano gli spiriti della montagna. Il loro viaggio porta con sé la primavera.'],
  ['Wing It!','wing-it','wing-it','Commedia · 3 min 58 s','Un ingegnere e un aspirante pilota decollano per errore su una navetta fuori controllo.'],
  ['Caminandes · Llamigos','caminandes-3','caminandes-3','Commedia · 2 min 30 s','Un lama e un piccolo pinguino si contendono l’ultima bacca nella neve.']
 ];
"""+s[b:]
s=s.replace("'/cinema18/'+pic","'/local-video/'+pic").replace('let start;',"""choose(0);
 let start;""")
s=s.replace("const [name,pic,file,meta,story]=titles[active];","""const [name,pic,file,meta,story]=titles[active];
  spot.dataset.issue=active;spot.querySelector('.stamp18').textContent=['In copertina  /  01','Pausa comica  /  02','Sulla neve  /  03'][active];""")
f.write_text(s)
for f in [root/'index.html',*root.glob('*/index.html'),*(root/'local-video').glob('*.html')]:
 s=f.read_text()
 if 'cinema18/' not in s:continue
 s=re.sub(r'<style[^>]*>.*?</style>',lambda m:adapt(m[0]),s,flags=re.S)
 s=s.replace('cinema18/mark.svg','studio20/sign.svg').replace('GuardaAnime 3.0 RC19','GuardaAnime 3.0 RC20')
 s=s.replace('</head>','<link rel="stylesheet" href="/studio20/studio.css"></head>')
 if 'id="ga17home"' in s:
  s=s.replace('src="/cinema18/scene504.webp"','src="/local-video/spring.webp"').replace('id="name18">Morevna','id="name18">Spring')
  s=s.replace('Mostra Morevna','Mostra Spring').replace('Mostra Pepper e Carrot','Mostra Wing It!').replace('Mostra Caminandes','Mostra Llamigos')
  s=s.replace('id="watch18" href="/local-video/index.html"','id="watch18" href="/local-video/spring.html"')
  s=s.replace("section.classList.add(type?'shelf19':'official19');","section.classList.add(type?'shelf19':'official19');section.dataset.edition=type||'live';")
  s=s.replace("const c=animeCard(a);","""const c=animeCard(a);
   const genre=a.genres?.[0]?.name;
   if(genre)c.dataset.genre=genre;
   if(type==='tv'||type==='movie'){
    const sub=E('span',type==='tv'?(a.episodes?a.episodes+' ep.':'Serie TV'):'Film','kind20');
    c.querySelector('.flag19')?.replaceWith(sub);
   }
   if(type==='dragonball'&&a.year)c.querySelector('.flag19')?.replaceWith(E('span',String(a.year),'kind20'));""")
  s=s.replace("!card.textContent.toLowerCase().includes(q.value.trim().toLowerCase())","!((card.dataset.search20||'')+' '+card.textContent).toLowerCase().includes(q.value.trim().toLowerCase())")
  s=s.replace('</body>','<script src="/studio20/studio.js"></script></body>')
 f.write_text(s)
for f in [root/'index.html',*root.glob('*/index.html')]:
 s=f.read_text()
 if 'id="ga17home"' not in s:continue
 s=s.replace("function save(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}", """function save(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch{
  let warning=$('saveWarning20');if(!warning){warning=E('div',null,'saveWarning20');warning.id='saveWarning20';warning.setAttribute('role','alert');document.body.append(warning)}
  warning.textContent='Salvataggio non riuscito. Controlla lo spazio disponibile e i permessi del browser.';warning.hidden=false;
  clearTimeout(warning.timer);warning.timer=setTimeout(()=>warning.hidden=true,7000);return false}}""")
 s=s.replace("if(favorites[a.mal_id])delete favorites[a.mal_id];else favorites[a.mal_id]=a;save('ga-favorites',favorites);","""const fresh=read('ga-favorites',favorites);
 if(fresh[a.mal_id])delete fresh[a.mal_id];else fresh[a.mal_id]=a;
 if(!save('ga-favorites',fresh))return;favorites=fresh;""")
 s=s.replace("request.onsuccess = () => resolve(request.result);","request.onsuccess = () => {request.result.onversionchange=()=>request.result.close();resolve(request.result)};")
 s=s.replace(' function apply(raw) {',''' function valid20(raw){
  return Array.isArray(raw?.data)&&raw.data.length>0&&raw.data.every(r=>typeof r?.title==='string'&&r.title.trim()&&Array.isArray(r.sources)&&(!r.tags||Array.isArray(r.tags)));
 }
 function apply(raw) {
  if(!valid20(raw))throw Error('Importazione annullata. Esistono schede incomplete');''')
 s=s.replace("  apply(raw);\n  try {\n   await store('readwrite', bucket => bucket.put(raw, key));","""  if(key==='catalog'){
   if(!valid20(raw))throw Error('Importazione annullata. Controlla titoli e fonti');
   await store('readwrite',bucket=>bucket.put(raw,key));
   apply(raw);status.textContent+=' · salvato nel browser';return;
  }
  apply(raw);
  try {
   await store('readwrite', bucket => bucket.put(raw, key));""")
 s=s.replace('raw => raw ? apply(raw)', 'raw => valid20(raw)&&raw.data.length===41546 ? apply(raw)').replace('if (custom) apply(custom);','if (valid20(custom)) apply(custom);')
 s=s.replace("fetch('catalog-2026-27.json.gz?v=rc11'","fetch('/catalog-2026-27.json.gz?v=rc11'")
 s=s.replace("if (!response.ok) throw Error('HTTP '+response.status);\n   stream = response.body;","""if (!response.ok) throw Error('HTTP '+response.status);
   const payload=await response.arrayBuffer();
   if(crypto.subtle){
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',payload)),x=>x.toString(16).padStart(2,'0')).join('');
    if(hash!=='f443ec438c30ed7e67434682caaf64010309cd9ca2474a2cb58500f82f3fa1ef')throw Error('Archivio incompleto. Riprova');
   }
   stream=new Blob([payload]).stream();""")
 s=s.replace("function localSearch(q) {","""const memo20=new Map();
 function localSearch(q){
  const k=norm(q).slice(0,100);
  if(!k)return localCatalog.slice();
  if(!memo20.has(k)){
   const found=query20(q);
   if(memo20.size>=12)memo20.delete(memo20.keys().next().value);
   memo20.set(k,found);
  }
  return memo20.get(k).slice()
 }
 function query20(q) {""").replace('function importDatabase(raw){searchIndex=null','function importDatabase(raw){memo20.clear();searchIndex=null')
 s=s.replace("const card=E('article',null,'card'), poster=img(anime);","const card=E('article',null,'card'), poster=img(anime);card.anime20=anime;")
 s=s.replace("open.onclick=poster.onclick=()=>openDetail(anime);","open.onclick=poster.onclick=()=>{window.track20?.(card);openDetail(anime)};")
 s=s.replace("window.scrollTo({top:0,behavior:'smooth'});}\n$('detailBack')","if(!window.return20?.())window.scrollTo({top:0,behavior:'smooth'});}\n$('detailBack')")
 s=s.replace("async function openDetail(a){let n=", "async function openDetail(a){window.detail20?.(a);let n=")
 s=s.replace("fallback.onclick=poster.onclick;","fallback.onclick=poster.onclick;")
 s=s.replace('id="q"','id="q" enterkeyhint="search"')
 f.write_text(s)
(root/'poster-placeholder.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 360"><rect width="240" height="360" fill="#162020"/><circle cx="127" cy="148" r="85" fill="#78f3d9"/><path fill="#ff594e" d="M0 323 164 83l76 49v228H0Z"/><path fill="#101314" d="M0 220 202 103 83 293l157-80v147H0Z"/><path fill="#dfff55" d="m88 115 73 47-73 47Z"/></svg>''')
