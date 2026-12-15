(()=>{
'use strict';
const words={it:['Impossibile caricare il video. Puoi provare di nuovo senza perdere il preferito.','Riprova il caricamento'],en:['Unable to load the video. You can try again without losing your favourite.','Retry loading'],es:['No se pudo cargar el vídeo. Puedes reintentarlo sin perder tu favorito.','Reintentar carga']};
const t=()=>words[window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang]||words.it;
for(const v of document.querySelectorAll('.play87-local-card video')){
 const panel=document.createElement('div'),status=document.createElement('span'),retry=document.createElement('button');
 panel.className='play89-error';panel.hidden=true;status.setAttribute('role','status');retry.type='button';retry.className='play89-retry';panel.append(status,retry);v.after(panel);
 function show(){if(!window.session27?.valid())return;const w=t();status.textContent=w[0];retry.textContent=w[1];panel.hidden=false;}
 v.addEventListener('error',show);
 v.addEventListener('loadedmetadata',()=>{panel.hidden=true;status.textContent=''});
 retry.addEventListener('click',()=>{if(!window.session27?.valid())return;v.pause();v.preload='metadata';v.load();});
}
})();
