(()=>{
'use strict';
const language=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang||'it';
const words={
 it:['Tutti','Cartoni animati','Video locali','Fonti ufficiali','Archivi','risultati','Nessun risultato. Prova un altro titolo.','Locale','Fonte ufficiale','Archivio','Cerca per titolo o scegli una raccolta.','Il lettore conserva i comandi nativi, sottotitoli disponibili e velocità.','Immagine nell’immagine','Modalità non disponibile.','Calcio','Gameplay','Preferiti','Salva nei preferiti','Rimuovi dai preferiti'],
 en:['All','Cartoons','Local videos','Official sources','Archives','results','No results. Try another title.','Local','Official source','Archive','Search a title or choose a collection.','Native controls, available captions and playback speed remain accessible.','Picture in picture','Mode unavailable.','Football','Gameplay','Favourites','Save to favourites','Remove from favourites'],
 es:['Todos','Dibujos animados','Vídeos locales','Fuentes oficiales','Archivos','resultados','Sin resultados. Prueba otro título.','Local','Fuente oficial','Archivo','Busca un título o elige una colección.','Controles nativos, subtítulos disponibles y velocidad accesibles.','Imagen en imagen','Modo no disponible.','Fútbol','Gameplay','Favoritos','Guardar en favoritos','Quitar de favoritos']
};
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const t=()=>words[language()]||words.it;
const make=(tag,txt)=>{const a=document.createElement(tag);if(txt)a.textContent=txt;return a};
const form=document.querySelector('#play87-form');
if(form){
 const q=document.querySelector('#play87-q'),filter=document.querySelector('#play87-kind'),list=document.querySelector('#play87-results'),status=document.querySelector('#play87-status');
 fetch('/play87/search.json',{credentials:'same-origin'}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(rows=>{
  if(!Array.isArray(rows))return;
  const externalKey='play87.saved.v1',store=window.gaStore27;
  const allowed=()=>!!store&&window.session27?.valid();
  const readExternal=()=>{try{const a=JSON.parse(allowed()?store.getItem(externalKey)||'[]':'[]');return Array.isArray(a)?a:[]}catch{return []}};
  const localKey=d=>d.saveKey||'ga.watch.'+(d.href==='/local-video/'?'morevna-3':d.href.split('/').pop());
  const saved=d=>{try{return allowed()&&(d.kind==='local'?store.getItem(localKey(d))==='1':readExternal().includes(d.href))}catch{return false}};
  function toggle(d){if(!allowed())return;try{if(d.kind==='local'){if(saved(d))store.removeItem(localKey(d));else store.setItem(localKey(d),'1')}else{const list=readExternal().filter(x=>x!==d.href);if(!saved(d))list.push(d.href);store.setItem(externalKey,JSON.stringify(list))}}catch{}}
  function show(){
   const w=t();[...filter.options].forEach((a,i)=>a.textContent=w[i>=5?i+9:i]);
   const query=norm(q.value),tokens=query.split(' ').filter(Boolean),kind=filter.value;list.replaceChildren();
   if(!query&&kind==='all'){status.textContent=w[10]+' ('+rows.length+')';return}
   const matches=rows.filter(d=>(kind==='all'||(kind==='cartoon'?d.cartoon:kind==='sport'?d.sport:kind==='gameplay'?d.gameplay:kind==='saved'?saved(d):d.kind===kind))&&tokens.every(x=>norm([d.title,d.provider,d.desc,d.keywords].join(' ')).includes(x)));
   matches.sort((a,b)=>Number(norm(b.title).startsWith(query))-Number(norm(a.title).startsWith(query))||a.title.localeCompare(b.title));
   status.textContent=matches.length?matches.length+' '+w[5]:w[6];
   for(const d of matches){
    const u=new URL(d.href,location.origin);if(d.kind==='local'?u.origin!==location.origin:u.protocol!=='https:')continue;
    const li=make('li'),a=make('a',d.title),small=make('small',w[d.kind==='local'?7:d.kind==='official'?8:9]+' · '+d.provider);
    a.href=u.href;if(d.kind!=='local'){a.target='_blank';a.rel='noopener noreferrer'}const star=make('button');star.type='button';star.className='play87-save';star.disabled=!allowed();
    function state(){const yes=saved(d);star.textContent=w[yes?18:17];star.setAttribute('aria-pressed',String(yes));star.setAttribute('aria-label',w[yes?18:17]+' · '+d.title)}
    star.onclick=()=>{toggle(d);if(filter.value==='saved')show();else state()};state();li.append(a,small,star);list.append(li)
   }
  }
  window.addEventListener('storage',show);window.addEventListener('pageshow',show);q.addEventListener('input',show);filter.addEventListener('change',show);
  document.querySelector('#play87-clear').addEventListener('click',()=>{q.value='';filter.value='all';show();q.focus()});
  document.querySelector('#play87-fallback').hidden=true;form.hidden=false;show();
 }).catch(()=>{});
}
// Rightsholder-provided embedded player, only after an affirmative click.
const approved=new Set(['k6NFICckV3g','8UThxV3IHh4']);
for(const button of document.querySelectorAll('.play87-embed')){
 button.addEventListener('click',()=>{
  const id=button.dataset.videoId,slot=button.nextElementSibling;
  if(!window.session27?.valid()||!approved.has(id)||!slot?.classList.contains('play87-embed-slot')||slot.firstChild)return;
  const frame=document.createElement('iframe');frame.title=button.closest('article').querySelector('h3').textContent+' · YouTube';
  frame.src='https://www.youtube-nocookie.com/embed/'+id;
  frame.allow='encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;
  frame.referrerPolicy='strict-origin-when-cross-origin';slot.append(frame);button.hidden=true;
  const stop=()=>{frame.remove();button.hidden=false;watch.disconnect()};
  const watch=new MutationObserver(()=>{if(!window.session27?.valid())stop()});watch.observe(document.documentElement,{attributes:true,attributeFilter:['class']});
  window.addEventListener('pagehide',stop,{once:true});
 });
}
// Keep native video controls; integrate optional browser PiP and sync the existing speed selector.
function player(){
 const v=document.querySelector('video[data-play77-player]'),row=document.querySelector('#play77Controls'),speed=document.querySelector('.controlsPlayer19 select');
 if(!v||!row||!speed||!window.session27?.valid()||row.dataset.play87Player)return;
 const w=t();row.dataset.play87Player='true';
 function sync(){const match=[...speed.options].find(o=>Math.abs(Number(o.value)-v.playbackRate)<.001);if(match)speed.value=match.value}
 v.addEventListener('ratechange',sync);sync();

}
function initPlayer(){
 if(!document.querySelector('video[data-play77-player]'))return;
 player();
 if(document.querySelector('#play77Controls[data-play87-player]'))return;
 const observer=new MutationObserver(()=>{player();if(document.querySelector('#play77Controls[data-play87-player]'))observer.disconnect()});
 observer.observe(document.body,{subtree:true,childList:true});
 window.addEventListener('pagehide',()=>observer.disconnect(),{once:true});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initPlayer,{once:true});else initPlayer();
})();
