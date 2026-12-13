(async()=>{
'use strict';
const by=id=>document.getElementById(id), modal=by('detail'),video=by('screen'),ext=by('outside'),info=by('info');
const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[’']/g,' ');
const commons='https://commons.wikimedia.org',upload='https://upload.wikimedia.org/wikipedia/commons/';
let films,genre='Tutti',selected,waiting,verified=new Map();
try{
 const response=await fetch('/film/catalog.json',{cache:'no-cache'});
 films=await response.json();
 if(!Array.isArray(films)||!films.length)throw Error()
}catch{
 info.textContent='Catalogo temporaneamente non disponibile.';
 by('activate').textContent='Riprova';by('activate').onclick=()=>location.reload();return
}
const vault=document.createElement('details');
vault.innerHTML='<summary>Archivio diritti · accesso riservato</summary><p>Seleziona il file chiave personale. La chiave resta sul dispositivo. L’archivio si blocca dopo 10 minuti o uscendo dalla pagina.</p><input type="file" accept=".txt" aria-label="File chiave"><p role="status">Archivio bloccato.</p><div hidden><button>Scarica registro completo</button> <button>Blocca</button></div>';
by('cin').querySelector('footer').before(vault);vault.id='archivio';
if(location.hash==='#archivio'){vault.open=true}
const input=vault.querySelector('input'),note=vault.querySelector('[role=status]'),actions=vault.querySelector('div');
const one=document.createElement('button');
one.hidden=true;one.textContent='Scarica scheda diritti';by('source').parentElement.after(one);
const index=document.createElement('section'),items=document.createElement('div'),lookup=document.createElement('input');
index.className='archive-list';index.hidden=true;
lookup.type='search';lookup.placeholder='Cerca una scheda per titolo o autore';
lookup.setAttribute('aria-label','Cerca nelle schede dei diritti');
index.append(lookup);index.append(items);vault.append(index);
const report=document.createElement('button');
report.textContent='Versione stampabile';actions.append(report);
const pdfButton=document.createElement('button');
pdfButton.textContent='PDF storico · prime 17 schede';actions.append(pdfButton);
let pdfKey;
pdfButton.onclick=async()=>{
 if(!stillOpen()||!pdfKey)return;
 const id=generation;
 pdfButton.disabled=true;
 try{
  const r=await fetch('/film/registro.enc?v=32',{credentials:'omit',signal:AbortSignal.timeout(15000)});
  if(!r.ok)throw Error();if(id!==generation)return;
  const bytes=decode((await r.text()).trim());
  if(id!==generation||!stillOpen())return;
  const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12),additionalData:new TextEncoder().encode('GuardaAnime/registro/2026-12-12')},pdfKey,bytes.slice(12));
  if(id!==generation||!stillOpen())return;
  save('GuardaAnime-Registro-Diritti',data,'pdf')
 }catch{
  if(id===generation)note.textContent='PDF non disponibile. Riprova o scarica il registro in formato testo.'
 }finally{if(id===generation)pdfButton.disabled=false}
};
let until=0;
function stillOpen(){
 if(!records.length)return false;
 if(Date.now()<until)return true;
 lock();note.textContent='Archivio bloccato dopo 10 minuti.';return false
}
function downloadOne(d){
 if(stillOpen()&&records.includes(d))save('Diritti - '+d.title,d.body)
}
function displayRecords(){
 if(!stillOpen())return;
 items.replaceChildren();
 const q=norm(lookup.value.trim());
 for(const d of records){
  const film=films.find(f=>f.sha256===d.sha);
  if(!norm([d.title,film.author,film.year].join(' ')).includes(q))continue;
  const row=document.createElement('div'),title=document.createElement('span'),btn=document.createElement('button');
  title.textContent=d.title+' · '+film.year+(eligible(film)?'':' · In verifica');
  btn.textContent='Scarica TXT';btn.setAttribute('aria-label','Scarica TXT per '+d.title);
  btn.onclick=()=>downloadOne(d);row.append(title);row.append(btn);items.append(row)
 }
 note.textContent=items.children.length+' di '+records.length+' schede. I file scaricati restano leggibili senza chiave.'
}
lookup.oninput=displayRecords;
function printable(){
 const esc=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const pages=records.map(d=>{
  const lines=d.body.trim().split('\n').slice(3);
  const title=lines.shift();
  const content=lines.map(line=>{
   const url=/^https:\/\/(?:commons|upload)\.wikimedia\.org\//.test(line);
   return url?'<a href="'+esc(line)+'" rel="noreferrer">'+esc(decodeURI(line))+'</a>':esc(line)
  }).join('\n');
  return '<article><header>GUARDAANIME　 /　 ARCHIVIO DIRITTI　 /　 '+esc(d.body.split('\n')[1])+'</header><h1>'+esc(title)+'</h1><div>'+content+'</div></article>'
 }).join('');
 return '<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><title>GuardaAnime · Registro diritti</title><style>@page{size:A4;margin:18mm}body{margin:0;color:#242429;background:#efefeb;font:16px/1.45 system-ui}article{max-width:740px;padding:5%;margin:1rem auto;background:white}header{font-weight:bold;font-size:12px;letter-spacing:1px;color:#88532b;border-bottom:1px solid;padding-bottom:12px}h1{font:2rem Georgia}div{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#145473}@media print{body{background:white;font:10pt/1.32 Arial}article{padding:0;margin:0;max-width:none;break-after:page}article:last-child{break-after:auto}h1{font-size:19pt}}</style><body>'+pages+'</body></html>'
}
report.onclick=()=>{if(stillOpen())save('GuardaAnime - Registro stampabile',printable(),'html')};
let records=[],generation=0,expiry;
const record=()=>records.find(d=>d.sha===selected?.sha256);
function lock(){
 pdfKey=null;pdfButton.disabled=false;clearTimeout(expiry);until=0;items.replaceChildren();lookup.value="";index.hidden=true;generation++;records=[];one.hidden=actions.hidden=true;input.value='';input.disabled=false;note.textContent='Archivio bloccato.';
}
function save(name,body,format='txt'){
 const a=document.createElement('a');
 a.href=URL.createObjectURL(format==='pdf'?new Blob([body],{type:'application/pdf'}):new Blob(['\ufeff',body],{type:format==='html'?'text/html;charset=utf-8':'text/plain;charset=utf-8'}));
 a.download=name+'.'+format;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
one.onclick=()=>{const d=record();if(d)downloadOne(d)};
actions.children[0].onclick=()=>{if(stillOpen())save('GuardaAnime - Registro diritti',records.map(d=>d.body).join('\n\n────────────\n\n'))};
actions.children[1].onclick=()=>{lock();note.textContent='Archivio bloccato.';input.focus()};
window.addEventListener('pagehide',lock);
const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
input.onchange=async()=>{
 const file=input.files[0];lock();if(!file)return;
 const id=generation;input.disabled=true;
 try{
  if(file.size>128)throw Error();
  const key=await crypto.subtle.importKey('raw',decode((await file.text()).trim()),'AES-GCM',false,['decrypt']);
  const data=decode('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');
  const raw=await crypto.subtle.decrypt({name:'AES-GCM',iv:data.slice(0,12)},key,data.slice(12));
  if(id!==generation)return;
  records=JSON.parse(new TextDecoder().decode(raw)).filter(d=>films.some(f=>f.sha256===d.sha));
  for(const f of films.filter(x=>x.revision&&eligible(x)&&!records.some(r=>r.sha===x.sha))){
   const body=['GuardaAnime   /   Film dal vero','Scheda dei diritti • '+(f.reviewDate||'12 dicembre 2026'),'',f.title+' ('+f.year+')',f.author+' • Film muto','','Pubblico dominio indicato da Wikimedia Commons. Sintesi delle fonti pubbliche, senza garanzia per ogni territorio.','','File di origine',f.file,commons+'/w/index.php?oldid='+f.revision,'Versione • '+f.stamp,'Dimensione • '+f.bytes+' byte',f.video,'SHA-256',f.sha256].join('\n');
   records.push({sha:f.sha256,title:f.title,body})
  }
  pdfKey=key;until=Date.now()+600000;
  expiry=setTimeout(()=>{lock();note.textContent='Archivio bloccato dopo 10 minuti.'},600000);
  actions.hidden=!records.length;one.hidden=!record();
  index.hidden=!records.length;
  if(records.length)displayRecords();else note.textContent='Nessuna corrispondenza con questa edizione del catalogo.';
 }catch{if(id===generation)note.textContent='Archivio bloccato. Controlla il file chiave.'}
 finally{if(id===generation)input.disabled=false}
};

const held='a0996a8f446013c7965319d16e3389a4e28a1453d43593a0e11b9710ca109e9c';
const eligible=f=>f.sha256!==held && f.reviewed!==false;
const allowed=films.filter(eligible);
let availableOnly=false,withScenes=false,order=new URLSearchParams(location.search).get('ordine')==='recenti'?'recenti':'default',visible=[],activeURL,session=0,cancel;
const bar=document.createElement('section');
bar.className='filters';
bar.innerHTML='<button id="ready" aria-pressed="false">Sul sito</button><button id="sceneFilter" aria-pressed="false">Scene descritte</button><select id="sort" aria-label="Ordina i film"><option value="default">In evidenza</option><option value="recenti">Ultimi aggiunti</option><option value="year">Dal più antico</option><option value="sec">Dal più breve</option><option value="title">Titolo A–Z</option></select><button id="reset">Azzera filtri</button>';
by('grid').before(bar);by('sort').value=order;
by('ready').onclick=()=>{availableOnly=!availableOnly;render()};
by('sceneFilter').onclick=()=>{withScenes=!withScenes;render()};
by('sort').onchange=e=>{order=e.target.value;render()};
by('reset').onclick=()=>{
 const url=new URL(location.href);
 for(const key of ['genere','titolo','ordine'])url.searchParams.delete(key);
 if(url.href!==location.href)history.replaceState(history.state,'',url);
 by('query').value='';availableOnly=withScenes=false;genre='Tutti';by('sort').value=order='default';render();by('query').focus()};
by('count').setAttribute('aria-live','polite');
const again=document.createElement('button'),nextFilm=document.createElement('button');
again.id='again';again.hidden=true;by('status').after(again);
const full=document.createElement('button');full.type='button';full.textContent='Schermo intero';full.hidden=true;again.after(full);
full.onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen()}else if(video.requestFullscreen){await video.requestFullscreen()}else if(video.webkitEnterFullscreen){video.webkitEnterFullscreen()}else{by('status').textContent='Schermo intero non disponibile su questo dispositivo.'}}catch{by('status').textContent='Impossibile attivare lo schermo intero.'}};
video.addEventListener('loadedmetadata',()=>{full.hidden=!(video.requestFullscreen||video.webkitEnterFullscreen)});
document.addEventListener('fullscreenchange',()=>{full.textContent=document.fullscreenElement?'Esci da schermo intero':'Schermo intero'});

again.onclick=()=>{
 if(!selected||(!local.has(selected)&&video.error))return;
 if(video.error||video.getAttribute&&!video.getAttribute('src')){openFilm(selected);return}
 video.currentTime=0;
 video.play().catch(()=>{by('status').textContent='Premi ▶︎ per ripartire.'})
};
nextFilm.textContent='Prossimo corto →';nextFilm.id='drNext';by('drSequence').append(nextFilm);
let guide,room;
const following=f=>{
 const guided=guide?.next(f);if(guided!==undefined)return guided;
 const n=visible.indexOf(f);
 return n<0?undefined:visible.slice(n+1).find(x=>local.has(x))
};
nextFilm.onclick=()=>{const f=following(selected);if(f)openFilm(f,0,guide?.inRoute())};
function cleanup(){
 guide?.beforeClose();room?.set(null);
 session++;cancel?.abort();cancel=null;
 video.drSeek=video.onloadedmetadata=null;video.drLoading=false;
 video.onerror=video.onplaying=video.onended=video.onwaiting=video.onstalled=video.oncanplay=null;again.hidden=true;full.hidden=true;video.pause();video.removeAttribute('src');video.load();
 ext.hidden=true;ext.removeAttribute('href');by('commonsPlay').hidden=true;by('commonsPlay').removeAttribute('href');
 if(activeURL){URL.revokeObjectURL(activeURL);activeURL=null}
}
const duration=f=>Math.floor(f.sec/60)+':'+String(f.sec%60).padStart(2,'0');
function render(){
 const words=norm(by('query').value).split(/[^\p{L}\p{N}]+/u).filter(Boolean),grid=by('grid');grid.replaceChildren();
 for(const b of by('genres').children)b.setAttribute('aria-pressed',String(b.textContent===genre));
 by('ready').setAttribute('aria-pressed',String(availableOnly));
 by('sceneFilter').setAttribute('aria-pressed',String(withScenes));
 visible=[];
 const list=films.slice();
 if(order==='recenti')list.reverse();else if(order!=='default')list.sort((a,b)=>order==='title'?a.title.localeCompare(b.title,'it'):a[order]-b[order]);
 if(order==='default'){
  const rank=f=>local.has(f)?0:eligible(f)?1:2;
  list.sort((a,b)=>rank(a)-rank(b))
 }
 list.forEach((f,i)=>{
  if(availableOnly&&!local.has(f))return;
  if(withScenes&&(!local.has(f)||!f.scenes?.length))return;
  if(genre!=='Tutti'&&genre!==f.genre)return;
  const fields=norm([f.title,f.author,f.year,f.genre,f.file,f.desc,...(f.scenes||[]).map(x=>x[2])].join(' '));
  if(!words.every(word=>fields.includes(word)))return;
  const b=document.createElement('button');b.className=local.has(f)?'card local':'card';
  b.innerHTML='<span class="art"><span></span><i></i></span><strong></strong><span class="credit"></span>';
  b.style.setProperty('--tone',['#b05335','#217379','#86603d','#833663','#577343','#424b99'][i%6]);
  b.querySelector('.art span').textContent=f.year;b.querySelector('.art span').setAttribute('aria-hidden','true');
  const poster=eligible(f)&&f.poster;
  if(poster){const img=new Image();img.alt='';img.loading='lazy';img.onerror=()=>img.remove();img.src=poster;b.querySelector('i').before(img)}
  b.querySelector('i').textContent=(eligible(f)?'▶︎ ':'')+duration(f);b.querySelector('strong').textContent=f.title;
  b.lastChild.textContent=f.year+' · '+f.genre+' · '+f.author;const badge=document.createElement('span');badge.className='availability';
  badge.textContent=!eligible(f)?'Diritti in verifica':local.has(f)?'Sul sito':'Da Wikimedia';
  b.append(badge);visible.push(f);b.onclick=()=>openFilm(f);grid.append(b)
 });
 if(local.size&&local.size===allowed.length){
  const first=visible.find(f=>local.has(f));by('activate').disabled=!first;
  by('activate').textContent=first?'▶︎  Guarda il primo corto':'Nessun corto disponibile';
 }
 by('count').textContent=grid.children.length+' film';
 if(!grid.children.length)grid.textContent='Nessun risultato. Prova un altro titolo o genere.'
}
for(const g of new Set(['Tutti',...films.map(f=>f.genre)])){
 const b=document.createElement('button');b.textContent=g;b.onclick=()=>{genre=g;render()};by('genres').append(b)
}
const requestedGenre=new URLSearchParams(location.search).get('genere');
if(films.some(f=>f.genre===requestedGenre))genre=requestedGenre;
const local=new Map(allowed.filter(f=>f.local==='/film/'+f.sha256.slice(0,20)+'.webm').map(f=>[f,{url:f.local}]));
const confirmed=new Set([...local.keys()].map(f=>f.sha256));
verified=new Map(local);
if(!local.size){info.textContent="Attiva le copie per contattare Wikimedia Commons. I film in verifica restano sospesi."}
if(local.size){
 info.textContent=local.size+' corti disponibili direttamente su GuardaAnime.'+(local.size<allowed.length?' Per gli altri puoi attivare Wikimedia Commons.':'');
 by('activate').textContent=local.size===allowed.length&&local.size>0?'▶︎  Guarda il primo corto':'Attiva le altre copie';
}
const titleQuery=new URLSearchParams(location.search).get('titolo');
if(titleQuery)by('query').value=titleQuery.slice(0,130);
by('query').oninput=render;render();
try{guide=window.cinetecaGuide?.({films:[...local.keys()],open:openFilm,video,modal,format:duration,nextButton:nextFilm})}
catch{const root=by('guide');if(root)root.hidden=true}
try{room=window.createFilmRoom?.({films:[...local.keys()],open:openFilm,video,modal})}
catch{const root=by('room');if(root)root.hidden=true}
if(performance.getEntriesByType('navigation')[0]?.type!=='back_forward'&&location.hash==='#count')requestAnimationFrame(()=>by('count').scrollIntoView());else if(!location.hash&&genre!=='Tutti')requestAnimationFrame(()=>by('genres').scrollIntoView({block:'start'}));
if(vault.open)requestAnimationFrame(()=>vault.scrollIntoView());
async function verify(){
 if(waiting)return waiting;
 waiting=(async()=>{
  by('activate').disabled=by('verify').disabled=true;
  info.textContent='Verifica delle copie in corso…';
  const next=new Map(local);
  try{
   const params=new URLSearchParams({action:'query',format:'json',formatversion:2,prop:'imageinfo',iiprop:'url|timestamp|size|mime',iiurlwidth:500,origin:'*',titles:allowed.map(f=>'File:'+f.file).join('|')});
   const response=await fetch(commons+'/w/api.php?'+params,{credentials:'omit',cache:'no-store',signal:AbortSignal.timeout(15000)});
   const data=await response.json();
   for(const p of data.query.pages){
    const f=allowed.find(f=>'File:'+f.file===p.title),ii=p.imageinfo?.[0];
    if(!f||local.has(f)||!ii||ii.mime!=='video/webm'||(f.minute?ii.timestamp?.slice(0,16)+'Z':ii.timestamp)!==f.stamp||ii.size!==f.bytes||!ii.url.startsWith(upload))continue;
    const filename=new URL(ii.url).pathname.split('/').pop();
    if(decodeURIComponent(filename).replaceAll('_',' ')!==f.file||!f.video.startsWith(upload))continue;
    next.set(f,{url:f.video});
   }
   info.textContent=next.size+' copie individuate su '+allowed.length+'. Verifica del file remoto prima della visione.';
  }catch{info.textContent='Wikimedia non raggiungibile. Riprova per verificare le copie.'}
  verified=next;by('activate').hidden=next.size===allowed.length;by('activate').textContent='Riprova verifica';
  by('activate').disabled=by('verify').disabled=false;
 })().finally(()=>waiting=null);
 return waiting
}
by('activate').onclick=local.size===allowed.length&&local.size>0?()=>{
 const first=visible.find(f=>local.has(f));
 if(first)openFilm(first)
}:verify;
async function play(f,jump=null){
 const copy=verified.get(f),id=session;
 if(!eligible(f)||!copy){by('status').textContent='Copia non confermata. Riproduzione bloccata. '+info.textContent;return}
 by('verify').hidden=true;
 let url=copy.url;
 if(!local.has(f)||jump){
  if(activeURL){URL.revokeObjectURL(activeURL);activeURL=null}
  by('status').textContent='Controllo della copia video in corso…';
  cancel=new AbortController();
  const controller=cancel,timer=setTimeout(()=>controller.abort(),30000);
  try{
   const r=await fetch(url,{cache:'no-store',signal:controller.signal,credentials:'omit',redirect:'error'});
   const max=24000000;
   if(!r.ok||!r.body||Number(r.headers.get('Content-Length'))>max)throw Error();
   const reader=r.body.getReader(),chunks=[];let size=0;
   while(true){
    const {value,done}=await reader.read();if(done)break;
    size+=value.byteLength;if(size>max){controller.abort();throw Error()}
    chunks.push(value)
   }
   const blob=new Blob(chunks,{type:'video/webm'});
   const digest=await crypto.subtle.digest('SHA-256',await blob.arrayBuffer());
   if(Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('')!==f.sha256)throw Error();
   if(id!==session||!modal.open)return;
   url=activeURL=URL.createObjectURL(blob)
  }catch{
   if(id!==session)return;
   if(jump){
    video.drLoading=false;
    if(!video.hasAttribute('src')){
     by('status').textContent='Ripresa non disponibile. Riapri il film dall’inizio.';
     again.textContent='Guarda dall’inizio';again.hidden=false;return
    }
    by('status').textContent='Salto non disponibile. Riprova tra poco.';
    if(!jump.paused)video.play().catch(()=>{});
    return
   }
   confirmed.delete(f.sha256);
   by('status').textContent='Copia non verificabile. Riproduzione bloccata. Riprova più tardi.';
   by('verify').hidden=false;return
  }finally{clearTimeout(timer)}
 }
 video.drLoading=false;
 video.drSeek=t=>{
  if(id!==session||!modal.open||video.drLoading||!video.readyState)return;
  if(t===0||video.currentSrc.startsWith('blob:')||(video.seekable.length&&video.seekable.end(video.seekable.length-1)>=t)){
   video.currentTime=t;return
  }
  if(!local.has(f))return;
  const paused=video.paused;
  video.pause();video.drLoading=true;
  play(f,{time:t,paused})
 };
 video.onloadedmetadata=jump?()=>{
  if(id!==session||video.currentSrc!==url)return;
  video.onloadedmetadata=null;video.currentTime=jump.time;
  if(jump.paused)by('status').textContent='Film in pausa.'
 }:null;
 if(video.drDescriptionTrack){const track=video.drDescriptionTrack;for(const cue of Array.from(track.cues||[]))track.removeCue(cue);track.mode='disabled'}
 if(f.scenes?.length&&typeof VTTCue==='function'&&video.addTextTrack){
  try{const track=video.drDescriptionTrack||(video.drDescriptionTrack=video.addTextTrack('captions','Scene descritte · Italiano','it'));
   track.mode='hidden';
   for(const [start,end,description] of f.scenes){if(Number.isFinite(start)&&Number.isFinite(end)&&start>=0&&end>start&&typeof description==='string')track.addCue(new VTTCue(start,end,description))}
   track.mode='disabled';
  }catch{if(video.drDescriptionTrack)video.drDescriptionTrack.mode='disabled'}
 }
 video.drScenes=f.scenes||null;video.hidden=false;video.poster=f.poster||'';video.src=url;
 confirmed.add(f.sha256);
 if(confirmed.size>=5){
  ext.href=jump?copy.url:url;ext.hidden=false;
  if(f.video?.startsWith(upload)){
   by('commonsPlay').href=f.video;
   by('commonsPlay').hidden=false
  }
 }
 const current=()=>modal.open&&session===id&&selected===f;
 by('status').textContent='Caricamento del film muto…';
 video.onplaying=()=>{
  if(!current())return;
  again.hidden=true;by('status').textContent='Film muto · Wikimedia Commons'
 };
 video.onwaiting=()=>{if(current()&&!video.paused)by('status').textContent='Buffering… Attendi la ripresa del film.'};
 video.onstalled=()=>{if(current()&&!video.paused)by('status').textContent='Connessione lenta. Attendi o riprova.'};
 video.oncanplay=()=>{if(current()&&video.paused&&!video.ended)by('status').textContent='Film pronto · Premi ▶︎ per continuare.'};
 video.playsInline=true;
 video.onended=()=>{
  if(!current())return;
  again.textContent='Rivedi';again.hidden=false;
  if(typeof requestAnimationFrame==='function')requestAnimationFrame(()=>{
   if(current()&&video.ended&&!document.fullscreenElement&&!document.pictureInPictureElement&&document.hasFocus()){
    const target=modal.querySelector('.challenge:not([hidden])')||again;
    target.scrollIntoView({block:'nearest'})
   }
  });
  by('status').textContent='Fine del corto. '+(following(f)?'A seguire, '+following(f).title+'.':'Hai raggiunto la fine della selezione.')
 };
 video.onerror=()=>{
  if(!current()||!video.hasAttribute('src'))return;
  by('status').textContent='Il browser non riesce a caricare il film.';
  if(local.has(f)){again.textContent='Riprova';again.hidden=false}
  else by('verify').hidden=false
 };
 if(jump?.paused){video.load();return}
 video.play().catch(()=>{if(id===session&&!video.error)by('status').textContent='Premi ▶︎ per avviare il film muto.'})
}
const sceneIndex=by('sceneIndex');
function markScenes(){
 if(sceneIndex.hidden)return;
 const t=video.currentTime;
 for(const b of sceneIndex.querySelectorAll('button')){
  b.disabled=!video.readyState||!!video.error||!!video.drLoading;
  if(t>=Number(b.dataset.at)&&t<Number(b.dataset.end))b.setAttribute('aria-current','true');
  else b.removeAttribute('aria-current')
 }
}
function listScenes(f){
 sceneIndex.open=false;
 const list=sceneIndex.querySelector('div');
 list.replaceChildren();
 sceneIndex.hidden=!local.has(f)||!f.scenes?.length;
 if(sceneIndex.hidden)return;
 sceneIndex.querySelector('summary').textContent='Scene descritte · '+f.scenes.length;
 for(const [at,end,text] of f.scenes){
  const b=document.createElement('button'),stamp=document.createElement('span');
  b.type='button';b.disabled=true;b.dataset.at=at;b.dataset.end=end;
  stamp.textContent=duration({sec:Math.floor(at)});
  b.append(stamp,document.createTextNode(text));
  b.onclick=()=>{
   if(selected!==f||!modal.open||!video.readyState||video.drLoading)return;
   video.drSeek?.(at);
   video.scrollIntoView({block:'nearest'})
  };
  list.append(b)
 }
}
for(const event of ['loadedmetadata','error','emptied','seeked','timeupdate'])video.addEventListener(event,markScenes);
function openFilm(f,from=0,route=false){
 cleanup();guide?.enter(f,from,route);room?.set(f);modal.scrollTop=0;
 const after=following(f);
 nextFilm.hidden=!after;
 nextFilm.textContent=after?'Prossimo corto → '+after.title:'Prossimo corto →';
 selected=f;one.hidden=!record();by('name').textContent=f.title;by('meta').textContent=f.year+' · '+f.genre+' · '+duration(f);
 by('drAuthor').textContent='Regia · '+f.author;
 by('desc').textContent=f.desc;listScenes(f);
 by('drSide').scrollTop=0;
 by('source').href=commons+'/wiki/File:'+encodeURIComponent(f.file.replaceAll(' ','_'));
 ext.hidden=video.hidden=true;ext.removeAttribute('href');by('verify').hidden=false;
 by('status').textContent='La verifica e il video richiedono una connessione a Wikimedia Commons.';
 if(!modal.open)modal.showModal();else by('close').focus();
 if(!eligible(f)){
  by('verify').hidden=true;by('status').textContent='Proiezione sospesa. Le informazioni sui diritti sono in fase di verifica.';return
 }
 if(local.has(f))play(f,from>0?{time:from,paused:false}:null);
 else by('status').textContent='Premi Verifica per contattare Wikimedia e scaricare il video. Prima di avviarlo controlliamo la copia.';
}
by('verify').onclick=async()=>{const f=selected,id=session;if(!eligible(f))return;by('status').textContent='Verifica in corso…';await verify();if(modal.open&&id===session&&selected===f)await play(f)};
by('commonsPlay').onclick=ext.onclick=()=>video.pause();
by('close').onclick=()=>modal.close();
modal.onclose=()=>{selected=null;cleanup()};
window.addEventListener('pagehide',()=>{if(modal.open)modal.close()});
})();
