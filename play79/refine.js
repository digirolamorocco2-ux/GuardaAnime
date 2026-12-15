/* Explicit restart using the existing recovery path. No new timeline or autoplay. */
(()=>{
 'use strict';
 const v=document.querySelector('video[data-play77-player]'),row=document.querySelector('#play77Controls');
 if(!v||!row||!window.session27?.valid()||document.querySelector('#play79Restart'))return;
 const lang=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||'it';
 const words={it:{restart:'Ricomincia',done:'Riproduzione riportata all’inizio.',failed:'Non è stato possibile tornare all’inizio. Riprova.'},en:{restart:'Restart',done:'Playback returned to the beginning.',failed:'Could not return to the beginning. Try again.'},es:{restart:'Reiniciar',done:'Reproducción desde el principio.',failed:'No se pudo volver al inicio. Inténtalo de nuevo.'}};
 const t=()=>words[lang()]||words.it;
 const button=document.createElement('button');button.type='button';button.id='play79Restart';button.textContent=t().restart;
 const status=document.createElement('span');status.id='play79RestartStatus';status.className='play77Status';status.setAttribute('role','status');
 row.insertBefore(button,row.querySelector('#play77Status'));row.append(status);
 let pending=false,timer;
 const update=()=>{button.disabled=pending||v.seeking||!!v.error||!Number.isFinite(v.duration)||v.currentTime<.5;};
 const finish=(ok)=>{
  if(!pending)return;
  pending=false;clearTimeout(timer);
  if(ok){try{window.gaStore27.removeItem('ga.video.'+v.dataset.slug)}catch{}}
  status.textContent=ok?t().done:t().failed;update();
 };
 button.addEventListener('click',()=>{
  if(!window.session27?.valid()||button.disabled)return;
  pending=true;status.textContent='';update();
  timer=setTimeout(()=>finish(false),30000);
  try{
   v.dispatchEvent(new CustomEvent('ga-seek',{detail:0}));
   if(!v.seeking&&v.currentTime<.25)finish(true);
  }catch{finish(false)}
 });
 v.addEventListener('seeked',()=>{if(pending&&v.currentTime<.25)finish(true);update()});
 v.addEventListener('error',()=>{finish(false);update()});
 for(const name of ['loadedmetadata','timeupdate','seeking','emptied','ended'])v.addEventListener(name,update);
 window.addEventListener('pagehide',()=>clearTimeout(timer));
 update();
})();
