(()=>{
'use strict';
const words={it:['Riprendi da','Ricomincia','Chiudi player esterno'],en:['Resume from','Start over','Close external player'],es:['Continuar desde','Empezar de nuevo','Cerrar reproductor externo']};
const t=()=>words[window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang]||words.it;
const store=window.gaStore27,allowed=()=>!!store&&window.session27?.valid();
const clips=[...document.querySelectorAll('.play87-local-card video')];
function stopFrames(except){for(const slot of document.querySelectorAll('.play87-embed-slot'))if(slot!==except){const frame=slot.querySelector('iframe');if(frame){frame.remove();slot.previousElementSibling.hidden=false}slot.querySelector('.play88-close')?.remove()}}
for(const v of clips){
 const slug=v.closest('article').id;if(!/^(football-87|gameplay-87|gameplay-88|animation-88)$/.test(slug))continue;
 const key='play88.watch.'+slug+'.v1',row=document.createElement('div'),resume=document.createElement('button'),reset=document.createElement('button');
 row.className='play88-resume';resume.type=reset.type='button';row.append(resume,reset);v.after(row);
 let last=0;
 function read(){try{const n=Number(allowed()?store.getItem(key):0);return Number.isFinite(n)&&n>=5&&n<86400?n:0}catch{return 0}}
 function sync(){const n=read();row.hidden=!n;resume.disabled=reset.disabled=!allowed();resume.textContent=t()[0]+' '+Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0');reset.textContent=t()[1]}
 function persist(){if(!allowed()||!Number.isFinite(v.duration)||v.duration<=0)return;try{if(v.ended||v.currentTime>=v.duration-5)store.removeItem(key);else if(v.currentTime>=5)store.setItem(key,String(Math.floor(v.currentTime)));sync()}catch{}}
 function clear(){if(!allowed())return;try{store.removeItem(key)}catch{}sync()}
 function seek(n){if(!allowed())return;v.pause();const apply=()=>{if(allowed()&&Number.isFinite(v.duration))v.currentTime=Math.max(0,Math.min(n,v.duration-.1))};if(v.readyState)apply();else{v.addEventListener('loadedmetadata',apply,{once:true});v.preload='metadata';v.load()}}
 resume.onclick=()=>seek(read());reset.onclick=()=>{seek(0);clear()};
 v.addEventListener('timeupdate',()=>{if(Date.now()-last>=5000){last=Date.now();persist()}});
 v.addEventListener('pause',persist);v.addEventListener('ended',clear);
 v.addEventListener('play',()=>{if(!allowed()){v.pause();return}for(const other of clips)if(other!==v)other.pause();stopFrames(null)});
 window.addEventListener('pageshow',sync);window.addEventListener('storage',sync);window.addEventListener('pagehide',persist);
 const observer=new MutationObserver(()=>{if(!allowed())v.pause();sync()});observer.observe(document.documentElement,{attributes:true,attributeFilter:['class']});window.addEventListener('pagehide',()=>observer.disconnect(),{once:true});sync();
}
for(const button of document.querySelectorAll('.play87-embed')){
 const slot=button.nextElementSibling;
 button.addEventListener('click',()=>{if(!allowed())return;for(const v of clips)v.pause();stopFrames(slot);
 // Earlier click handler creates the iframe only on the explicit user action.
 if(!slot.querySelector('iframe')||slot.querySelector('.play88-close'))return;
 const close=document.createElement('button');close.type='button';close.className='play88-close';close.textContent=t()[2];close.onclick=()=>{stopFrames(null);button.focus()};slot.append(close);
 },false);
}
})();
