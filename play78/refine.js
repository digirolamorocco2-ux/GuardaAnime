/* Additive nav/player polish: does not touch player src, tracks, progress or credentials. */
(()=>{
 'use strict';
 const lang=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||(['it','en','es'].includes(document.documentElement.lang)?document.documentElement.lang:'it');
 const text={
  nav:{it:'Navigazione principale',en:'Main navigation',es:'Navegación principal'},
  official:{it:'Video su fonti ufficiali',en:'Videos on official sites',es:'Vídeos en sitios oficiales'},
  local:{it:'Video locale',en:'Local video',es:'Vídeo local'},
  home:{it:'Play · Home',en:'Play · Home',es:'Play · Inicio'}
 };
 const tr=k=>text[k][lang()]||text[k].it;
 const h=document.querySelector('body>header nav');
 if(h){h.dataset.play78Nav='true';h.setAttribute('aria-label',tr('nav'));
  const word=h.querySelector('.brand18,.brand24,.logo28,.drPlayWordmark');
  if(word)word.setAttribute('aria-label',tr('home'));
 }
 const menu=document.querySelector('#nav19 section');
 if(menu&&!menu.querySelector('[data-play78-official]')){
  const a=document.createElement('a');a.href='/local-video/catalogo.html#official78';a.dataset.play78Official='true';a.textContent=tr('official');menu.append(a);
 }
 for(const e of document.querySelectorAll('[data-play78-it]'))e.textContent=e.getAttribute('data-play78-'+lang())||e.getAttribute('data-play78-it');
 const v=document.querySelector('video[data-play77-player]');
 if(!v||!window.session27?.valid())return;
 const row=document.querySelector('.playback27'),state=row?.querySelector('.playState27');
 if(!row||!state||row.querySelector('#play78Quality'))return;
 row.dataset.play78State='true';
 const q=document.createElement('span');q.id='play78Quality';q.hidden=true;state.after(q);
 const sr=document.createElement('span');sr.className='play78StateA11y';sr.setAttribute('role','status');sr.setAttribute('aria-live','polite');sr.setAttribute('aria-atomic','true');row.append(sr);
 const dictionary={
 'Pronto':['Ready','Listo'],'In pausa':['Paused','En pausa'],'In visione':['Playing','Reproduciendo'],
 'Caricamento…':['Loading…','Cargando…'],'Connessione lenta':['Slow connection','Conexión lenta'],
 'Video interrotto':['Playback interrupted','Reproducción interrumpida'],'Sei offline':['You are offline','Estás sin conexión'],
 'Video non disponibile':['Video unavailable','Vídeo no disponible'],'Ricarico…':['Reloading…','Recargando…'],
 'Premi play':['Press play','Pulsa reproducir'],'Terminato':['Finished','Finalizado']
 };
 function status(){const raw=state.textContent.trim(),translated=dictionary[raw],l=lang(),label=translated?(l==='en'?translated[0]:l==='es'?translated[1]:raw):raw;if(label!==sr.textContent)sr.textContent=label}
 function quality(){const w=v.videoWidth,hh=v.videoHeight;if(!w||!hh||v.error||v.readyState===0){q.hidden=true;q.textContent='';return}q.textContent=tr('local')+' · '+w+' × '+hh;q.hidden=false}
 new MutationObserver(status).observe(state,{childList:true,characterData:true,subtree:true});
 for(const name of ['loadedmetadata','resize','emptied','error'])v.addEventListener(name,quality);
 status();quality();
})();
