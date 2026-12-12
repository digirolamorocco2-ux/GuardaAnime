(async()=>{
'use strict';
const by=id=>document.getElementById(id), modal=by('detail'),video=by('screen'),ext=by('outside'),info=by('info');
const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[’']/g,' ');
const commons='https://commons.wikimedia.org',upload='https://upload.wikimedia.org/wikipedia/commons/';
let films,genre='Tutti',selected,waiting,verified=new Map();
try{films=await (await fetch('/film/catalog.json')).json()}catch{info.textContent='Catalogo non disponibile. Ricarica la pagina.';by('activate').hidden=true;return}
const duration=f=>Math.floor(f.sec/60)+':'+String(f.sec%60).padStart(2,'0');
function render(){
 const q=norm(by('query').value.trim()),grid=by('grid');grid.replaceChildren();
 for(const b of by('genres').children)b.setAttribute('aria-pressed',String(b.textContent===genre));
 films.forEach((f,i)=>{
  if((genre!=='Tutti'&&genre!==f.genre)||!norm([f.title,f.author,f.year,f.genre,f.file].join(' ')).includes(q))return;
  const b=document.createElement('button');b.className='card';
  b.innerHTML='<span class="art"><span></span><i></i></span><strong></strong><span class="credit"></span>';
  b.style.setProperty('--tone',['#b05335','#217379','#86603d','#833663','#577343','#424b99'][i%6]);
  b.querySelector('.art span').textContent=f.year;
  const poster=f.poster;
  if(poster){const img=new Image();img.alt='';img.loading='lazy';img.onerror=()=>img.remove();img.src=poster;b.querySelector('i').before(img)}
  b.querySelector('i').textContent='▶ '+duration(f);b.querySelector('strong').textContent=f.title;
  b.lastChild.textContent=f.genre+' · '+f.author;b.onclick=()=>openFilm(f);grid.append(b)
 });
 by('count').textContent=grid.children.length+' film';
 if(!grid.children.length)grid.textContent='Nessun risultato. Prova un altro titolo o genere.'
}
for(const g of new Set(['Tutti',...films.map(f=>f.genre)])){
 const b=document.createElement('button');b.textContent=g;b.onclick=()=>{genre=g;render()};by('genres').append(b)
}
const local=new Map(films.filter(f=>f.local==='/film/'+f.sha256.slice(0,20)+'.webm').map(f=>[f,{url:f.local}]));
verified=new Map(local);
if(local.size){
 info.textContent=local.size+' corti disponibili direttamente su GuardaAnime.'+(local.size<films.length?' Per gli altri puoi attivare Wikimedia Commons.':'');
 by('activate').textContent=local.size===films.length?'▶  Guarda il primo corto':'Attiva le altre copie';
}
by('query').oninput=render;render();
async function verify(){
 if(waiting)return waiting;
 waiting=(async()=>{
  by('activate').disabled=by('verify').disabled=true;
  info.textContent=by('status').textContent='Verifica delle copie in corso…';
  const next=new Map(local);
  try{
   const params=new URLSearchParams({action:'query',format:'json',formatversion:2,prop:'imageinfo',iiprop:'url|timestamp|size|mime',iiurlwidth:500,origin:'*',titles:films.map(f=>'File:'+f.file).join('|')});
   const response=await fetch(commons+'/w/api.php?'+params,{credentials:'omit',cache:'no-store',signal:AbortSignal.timeout(15000)});
   const data=await response.json();
   for(const p of data.query.pages){
    const f=films.find(f=>'File:'+f.file===p.title),ii=p.imageinfo?.[0];
    if(!f||local.has(f)||!ii||ii.mime!=='video/webm'||ii.timestamp!==f.stamp||ii.size!==f.bytes||!ii.url.startsWith(upload))continue;
    const filename=new URL(ii.url).pathname.split('/').pop();
    if(decodeURIComponent(filename).replaceAll('_',' ')!==f.file||!f.video.startsWith(upload))continue;
    next.set(f,{url:f.video});
   }
   info.textContent=next.size+' copie confermate su '+films.length+'. Le altre restano bloccate.';
  }catch{info.textContent='Wikimedia non raggiungibile. Riprova per verificare le copie.'}
  verified=next;render();by('activate').hidden=next.size===films.length;by('activate').textContent='Riprova verifica';
  by('activate').disabled=by('verify').disabled=false;
 })().finally(()=>waiting=null);
 return waiting
}
by('activate').onclick=local.size===films.length?()=>openFilm(films[0]):verify;
function play(f){
 const copy=verified.get(f);
 if(!copy){by('status').textContent='Copia non confermata. Riproduzione bloccata. '+info.textContent;return}
 by('verify').hidden=true;video.hidden=false;video.poster=f.poster;video.src=copy.url;
 if(verified.size>=5){ext.href=copy.url;ext.hidden=false}
 by('status').textContent='Film muto · Wikimedia Commons';
 video.onerror=()=>{
  if(!modal.open||selected!==f||!video.hasAttribute('src'))return;

  by('status').textContent='Il browser non riesce a caricare il film. Riprova più tardi.'
 };
 video.play().catch(()=>{})
}
function openFilm(f){
 selected=f;by('name').textContent=f.title;by('meta').textContent=f.year+' · '+f.genre+' · '+duration(f);
 by('desc').textContent=f.author+'. '+f.desc;
 by('source').href=commons+'/wiki/File:'+encodeURIComponent(f.file.replaceAll(' ','_'));
 ext.hidden=video.hidden=true;ext.removeAttribute('href');by('verify').hidden=false;
 by('status').textContent='La verifica e il video richiedono una connessione a Wikimedia Commons.';
 modal.showModal();if(verified.has(f))play(f);
}
by('verify').onclick=async()=>{const f=selected;await verify();if(modal.open&&selected===f)play(f)};
ext.onclick=()=>video.pause();
by('close').onclick=()=>modal.close();
modal.onclose=()=>{selected=null;video.onerror=null;video.pause();video.removeAttribute('src');video.load()};
window.addEventListener('pagehide',()=>{if(modal.open)modal.close()});
})();
