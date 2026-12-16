(()=>{
'use strict';
const words={it:['Indietro 10 secondi','Avanti 10 secondi','Velocità','Carica il video per spostarti nella riproduzione','Sottotitoli'],en:['Back 10 seconds','Forward 10 seconds','Speed','Load the video before seeking','Subtitles'],es:['Retroceder 10 segundos','Avanzar 10 segundos','Velocidad','Carga el vídeo antes de desplazarte','Subtítulos']};
const lang=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang||'it';
const t=()=>words[lang()]||words.it,allowed=()=>!!window.session27?.valid();
const clips=[...document.querySelectorAll('.play87-local-card video')];
for(const v of clips){
 const row=document.createElement('div'),back=document.createElement('button'),next=document.createElement('button'),label=document.createElement('label'),speed=document.createElement('select'),name=document.createElement('span'),status=document.createElement('span');
 row.className='play90-controls';back.type=next.type='button';back.textContent='−10 s';next.textContent='+10 s';status.className='play90-status';status.setAttribute('role','status');
 for(const n of [.5,.75,1,1.25,1.5,2]){const opt=document.createElement('option');opt.value=String(n);opt.textContent=n+'×';speed.append(opt)}
 label.append(name,speed);row.append(back,next,label,status);v.after(row);
 function sync(){const w=t(),ready=allowed()&&Number.isFinite(v.duration)&&v.duration>0;back.disabled=next.disabled=!ready;speed.disabled=!allowed();back.setAttribute('aria-label',w[0]);next.setAttribute('aria-label',w[1]);name.textContent=w[2];speed.value=String(v.playbackRate);status.textContent=allowed()&&!ready?w[3]:''}
 function seek(delta){if(!allowed()||!Number.isFinite(v.duration))return;v.currentTime=Math.max(0,Math.min(v.currentTime+delta,Math.max(0,v.duration-.05)))}
 back.onclick=()=>seek(-10);next.onclick=()=>seek(10);speed.onchange=()=>{if(allowed())v.playbackRate=Number(speed.value);sync()};
 for(const event of ['loadedmetadata','durationchange','emptied','ratechange','error'])v.addEventListener(event,sync);
 const observer=new MutationObserver(sync);observer.observe(document.documentElement,{attributes:true,attributeFilter:['class','lang']});window.addEventListener('pageshow',sync);window.addEventListener('pagehide',()=>observer.disconnect(),{once:true});sync();
}
})();
