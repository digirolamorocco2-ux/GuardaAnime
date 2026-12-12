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
vault.innerHTML='<summary>Archivio diritti · accesso riservato</summary><p>Seleziona il file chiave personale. La chiave resta sul dispositivo. L’archivio si blocca dopo 10 minuti o uscendo dalla pagina.</p><input type="file" accept=".txt" aria-label="File chiave"><p role="status"></p><div hidden><button>Scarica registro completo</button> <button>Blocca</button></div>';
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
pdfButton.textContent='Scarica PDF';actions.append(pdfButton);
let pdfKey;
pdfButton.onclick=async()=>{
 if(!stillOpen()||!pdfKey)return;
 const id=generation;
 pdfButton.disabled=true;
 try{
  const r=await fetch('/film/registro.enc?v=20261212',{credentials:'omit',signal:AbortSignal.timeout(15000)});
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
 pdfKey=null;pdfButton.disabled=false;clearTimeout(expiry);until=0;items.replaceChildren();lookup.value="";index.hidden=true;generation++;records=[];one.hidden=actions.hidden=true;input.value='';input.disabled=false;note.textContent='';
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
let availableOnly=false,order='default',visible=[],activeURL,session=0,cancel;
const bar=document.createElement('section');
bar.className='filters';
bar.innerHTML='<button id="ready" aria-pressed="false">Sul sito</button><select id="sort" aria-label="Ordina i film"><option value="default">In evidenza</option><option value="year">Dal più antico</option><option value="sec">Dal più breve</option><option value="title">Titolo A–Z</option></select><button id="reset">Azzera filtri</button>';
by('grid').before(bar);
by('ready').onclick=()=>{availableOnly=!availableOnly;render()};
by('sort').onchange=e=>{order=e.target.value;render()};
by('reset').onclick=()=>{by('query').value='';availableOnly=false;genre='Tutti';by('sort').value=order='default';render();by('query').focus()};
by('count').setAttribute('aria-live','polite');
const again=document.createElement('button'),nextFilm=document.createElement('button');
again.id='again';again.hidden=true;by('status').after(again);
again.onclick=()=>{
 if(!selected||(!local.has(selected)&&video.error))return;
 if(video.error){openFilm(selected);return}
 video.currentTime=0;
 video.play().catch(()=>{by('status').textContent='Premi ▶︎ per ripartire.'})
};
nextFilm.textContent='Prossimo corto →';modal.append(nextFilm);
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
 video.onerror=video.onplaying=video.onended=video.onwaiting=null;again.hidden=true;video.pause();video.removeAttribute('src');video.load();
 ext.hidden=true;ext.removeAttribute('href');
 if(activeURL){URL.revokeObjectURL(activeURL);activeURL=null}
}
const duration=f=>Math.floor(f.sec/60)+':'+String(f.sec%60).padStart(2,'0');
function render(){
 const q=norm(by('query').value.trim()),grid=by('grid');grid.replaceChildren();
 for(const b of by('genres').children)b.setAttribute('aria-pressed',String(b.textContent===genre));
 by('ready').setAttribute('aria-pressed',String(availableOnly));
 visible=[];
 const list=films.slice();
 if(order!=='default')list.sort((a,b)=>order==='title'?a.title.localeCompare(b.title,'it'):a[order]-b[order]);
 list.forEach((f,i)=>{
  if(availableOnly&&!local.has(f))return;
  if((genre!=='Tutti'&&genre!==f.genre)||!norm([f.title,f.author,f.year,f.genre,f.file].join(' ')).includes(q))return;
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
by('query').oninput=render;render();
try{guide=window.cinetecaGuide?.({films:[...local.keys()],open:openFilm,video,modal,format:duration,nextButton:nextFilm})}
catch{const root=by('guide');if(root)root.hidden=true}
try{room=window.createFilmRoom?.({films:[...local.keys()],open:openFilm,video,modal})}
catch{const root=by('room');if(root)root.hidden=true}
if(genre!=='Tutti')requestAnimationFrame(()=>by('genres').scrollIntoView({block:'start'}));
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
    if(!f||local.has(f)||!ii||ii.mime!=='video/webm'||ii.timestamp!==f.stamp||ii.size!==f.bytes||!ii.url.startsWith(upload))continue;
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
async function play(f){
 const copy=verified.get(f),id=session;
 if(!eligible(f)||!copy){by('status').textContent='Copia non confermata. Riproduzione bloccata. '+info.textContent;return}
 by('verify').hidden=true;
 let url=copy.url;
 if(!local.has(f)){
  if(activeURL){URL.revokeObjectURL(activeURL);activeURL=null}
  by('status').textContent='Controllo della copia video in corso…';
  cancel=new AbortController();
  const controller=cancel,timer=setTimeout(()=>controller.abort(),30000);
  try{
   const r=await fetch(url,{signal:controller.signal,credentials:'omit',redirect:'error'});
   const max=15000000;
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
   confirmed.delete(f.sha256);
   by('status').textContent='Copia non verificabile. Riproduzione bloccata. Riprova più tardi.';
   by('verify').hidden=false;return
  }finally{clearTimeout(timer)}
 }
 video.hidden=false;video.poster=f.poster||'';video.src=url;
 confirmed.add(f.sha256);
 if(confirmed.size>=5){ext.href=url;ext.hidden=false}
 const current=()=>modal.open&&session===id&&selected===f;
 by('status').textContent='Caricamento del film muto…';
 video.onplaying=()=>{
  if(!current())return;
  again.hidden=true;by('status').textContent='Film muto · Wikimedia Commons'
 };
 video.onwaiting=()=>{if(current()&&!video.paused)by('status').textContent='Caricamento del film muto…'};
 video.onended=()=>{
  if(!current())return;
  again.textContent='Rivedi';again.hidden=false;
  by('status').textContent='Fine del corto. '+(following(f)?'A seguire, '+following(f).title+'.':'Hai raggiunto la fine della selezione.')
 };
 video.onerror=()=>{
  if(!modal.open||selected!==f||!video.hasAttribute('src'))return;
  by('status').textContent='Il browser non riesce a caricare il film.';
  if(local.has(f)){again.textContent='Riprova';again.hidden=false}
  else by('verify').hidden=false
 };
 video.play().catch(()=>{if(id===session&&!video.error)by('status').textContent='Premi ▶︎ per avviare il film muto.'})
}
function openFilm(f,from=0,route=false){
 cleanup();guide?.enter(f,from,route);room?.set(f);modal.scrollTop=0;
 const after=following(f);
 nextFilm.hidden=!after;
 nextFilm.textContent=after?'Prossimo corto → '+after.title:'Prossimo corto →';
 selected=f;one.hidden=!record();by('name').textContent=f.title;by('meta').textContent=f.year+' · '+f.genre+' · '+duration(f);
 by('desc').textContent=f.author+'. '+f.desc;
 by('source').href=commons+'/wiki/File:'+encodeURIComponent(f.file.replaceAll(' ','_'));
 ext.hidden=video.hidden=true;ext.removeAttribute('href');by('verify').hidden=false;
 by('status').textContent='La verifica e il video richiedono una connessione a Wikimedia Commons.';
 if(!modal.open)modal.showModal();else by('close').focus();
 if(!eligible(f)){
  by('verify').hidden=true;by('status').textContent='Proiezione sospesa. Le informazioni sui diritti sono in fase di verifica.';return
 }
 if(local.has(f))play(f);
 else by('status').textContent='Premi Verifica per contattare Wikimedia e scaricare il video. Prima di avviarlo controlliamo la copia.';
}
by('verify').onclick=async()=>{const f=selected,id=session;if(!eligible(f))return;by('status').textContent='Verifica in corso…';await verify();if(modal.open&&id===session&&selected===f)await play(f)};
ext.onclick=()=>video.pause();
by('close').onclick=()=>modal.close();
modal.onclose=()=>{selected=null;cleanup()};
window.addEventListener('pagehide',()=>{if(modal.open)modal.close()});
})();
