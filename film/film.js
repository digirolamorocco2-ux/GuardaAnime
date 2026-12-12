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
  const r=await fetch('/film/registro.enc?v=302',{credentials:'omit',signal:AbortSignal.timeout(15000)});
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
  if(typeof requestAnimationFrame==='function')requestAnimationFrame(()=>{
   if(current()&&video.ended&&!document.fullscreenElement&&!document.pictureInPictureElement&&document.hasFocus()){
    const target=modal.querySelector('.challenge:not([hidden])')||again;
    target.scrollIntoView({block:'nearest'})
   }
  });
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
 by('drAuthor').textContent='Regia · '+f.author;
 by('desc').textContent=f.desc;
 by('drSide').scrollTop=0;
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
