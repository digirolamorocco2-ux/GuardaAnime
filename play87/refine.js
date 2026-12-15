(()=>{
'use strict';
const language=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang||'it';
const words={
 it:['Tutti','Cartoni animati','Video locali','Fonti ufficiali','Archivi','risultati','Nessun risultato. Prova un altro titolo.','Locale','Fonte ufficiale','Archivio','Cerca per titolo o scegli una raccolta.','Il lettore conserva i comandi nativi, sottotitoli disponibili e velocità.','Immagine nell’immagine','Modalità non disponibile.'],
 en:['All','Cartoons','Local videos','Official sources','Archives','results','No results. Try another title.','Local','Official source','Archive','Search a title or choose a collection.','Native controls, available captions and playback speed remain accessible.','Picture in picture','Mode unavailable.'],
 es:['Todos','Dibujos animados','Vídeos locales','Fuentes oficiales','Archivos','resultados','Sin resultados. Prueba otro título.','Local','Fuente oficial','Archivo','Busca un título o elige una colección.','Controles nativos, subtítulos disponibles y velocidad accesibles.','Imagen en imagen','Modo no disponible.']
};
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const t=()=>words[language()]||words.it;
const make=(tag,txt)=>{const a=document.createElement(tag);if(txt)a.textContent=txt;return a};
const form=document.querySelector('#play87-form');
if(form){
 const q=document.querySelector('#play87-q'),filter=document.querySelector('#play87-kind'),list=document.querySelector('#play87-results'),status=document.querySelector('#play87-status');
 fetch('/play87/search.json',{credentials:'same-origin'}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(rows=>{
  if(!Array.isArray(rows))return;
  function show(){
   const w=t();[...filter.options].forEach((a,i)=>a.textContent=w[i]);
   const query=norm(q.value),tokens=query.split(' ').filter(Boolean),kind=filter.value;list.replaceChildren();
   if(!query&&kind==='all'){status.textContent=w[10]+' ('+rows.length+')';return}
   const matches=rows.filter(d=>(kind==='all'||(kind==='cartoon'?d.cartoon:d.kind===kind))&&tokens.every(x=>norm([d.title,d.provider,d.desc,d.keywords].join(' ')).includes(x)));
   matches.sort((a,b)=>Number(norm(b.title).startsWith(query))-Number(norm(a.title).startsWith(query))||a.title.localeCompare(b.title));
   status.textContent=matches.length?matches.length+' '+w[5]:w[6];
   for(const d of matches){
    const u=new URL(d.href,location.origin);if(d.kind==='local'?u.origin!==location.origin:u.protocol!=='https:')continue;
    const li=make('li'),a=make('a',d.title),small=make('small',w[d.kind==='local'?7:d.kind==='official'?8:9]+' · '+d.provider);
    a.href=u.href;if(d.kind!=='local'){a.target='_blank';a.rel='noopener noreferrer'}li.append(a,small);list.append(li)
   }
  }
  q.addEventListener('input',show);filter.addEventListener('change',show);
  document.querySelector('#play87-clear').addEventListener('click',()=>{q.value='';filter.value='all';show();q.focus()});
  document.querySelector('#play87-fallback').hidden=true;form.hidden=false;show();
 }).catch(()=>{});
}
// Keep native video controls; integrate optional browser PiP and sync the existing speed selector.
function player(){
 const v=document.querySelector('video[data-play77-player]'),row=document.querySelector('#play77Controls'),speed=document.querySelector('.controlsPlayer19 select');
 if(!v||!row||!speed||!window.session27?.valid()||row.dataset.play87Player)return;
 const w=t();row.dataset.play87Player='true';
 function sync(){const match=[...speed.options].find(o=>Math.abs(Number(o.value)-v.playbackRate)<.001);if(match)speed.value=match.value}
 v.addEventListener('ratechange',sync);sync();

}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',player,{once:true});else player();
})();
