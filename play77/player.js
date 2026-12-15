/* Accessible alternative controls for existing local video. No new media or storage. */
(() => {
 'use strict';
 const v=document.querySelector('video[data-slug][data-play77-player]'), panel=document.querySelector('.controlsPlayer19');
 if(!v||!panel||!window.session27?.valid()||document.querySelector('#play77Controls'))return;
 const lang=window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||'it';
 const words={
  it:{group:'Comandi di riproduzione',play:'Riproduci',pause:'Pausa',mute:'Disattiva audio',unmute:'Riattiva audio',full:'Schermo intero',exit:'Esci da schermo intero',tracks:'Sottotitoli e didascalie',off:'Disattivati',none:'Nessuna traccia disponibile',trackError:'Traccia non disponibile. Scegline un’altra.',playError:'Riproduzione non avviata. Riprova con il lettore.',fullError:'Schermo intero non disponibile.',help:'Tasti rapidi',keys:'Con il focus sul video o sui suoi comandi: J/L −10/+10 s, K riproduci/pausa, M audio, F schermo intero. Esc esce da Cinema.'},
  en:{group:'Playback controls',play:'Play',pause:'Pause',mute:'Mute',unmute:'Unmute',full:'Full screen',exit:'Exit full screen',tracks:'Subtitles and captions',off:'Off',none:'No tracks available',trackError:'Track unavailable. Choose another.',playError:'Playback did not start. Try the player again.',fullError:'Full screen unavailable.',help:'Keyboard shortcuts',keys:'With focus on the video or its controls: J/L −10/+10 s, K play/pause, M mute, F full screen. Esc leaves Cinema.'},
  es:{group:'Controles de reproducción',play:'Reproducir',pause:'Pausa',mute:'Silenciar',unmute:'Activar audio',full:'Pantalla completa',exit:'Salir de pantalla completa',tracks:'Subtítulos y descripciones',off:'Desactivados',none:'No hay pistas disponibles',trackError:'Pista no disponible. Elige otra.',playError:'No se inició la reproducción. Intenta de nuevo.',fullError:'Pantalla completa no disponible.',help:'Atajos de teclado',keys:'Con el foco en el vídeo o sus controles: J/L −10/+10 s, K reproducir/pausar, M audio, F pantalla completa. Esc sale de Cine.'}
 };
 const t=words[lang]||words.en, allowed=()=>window.session27?.valid()===true;
 const el=(tag,attrs={},label='')=>{const n=document.createElement(tag);for(const [k,val] of Object.entries(attrs))n.setAttribute(k,val);if(label)n.textContent=label;return n};
 const row=el('div',{id:'play77Controls',role:'group','aria-label':t.group,lang:words[lang]?lang:'en'});
 const status=el('div',{id:'play77Status',role:'status',class:'play77Status'});
 const button=(id,label,fn)=>{const b=el('button',{id,type:'button'},label);b.addEventListener('click',()=>{if(allowed())fn()});row.append(b);return b};
 const togglePlay=()=>{if(!allowed())return;status.textContent='';if(v.paused||v.ended)v.play().catch(()=>{status.textContent=t.playError});else v.pause()};
 const play=button('play77Toggle',t.play,togglePlay);
 const toggleMute=()=>{if(!allowed())return;v.muted=!v.muted};
 const mute=button('play77Mute',t.mute,toggleMute);
 function fullActive(){return document.fullscreenElement===v||!!v.webkitDisplayingFullscreen}
 async function full(){
  if(!allowed())return;
  try{
   status.textContent='';
   if(document.fullscreenElement)await document.exitFullscreen();
   else if(v.webkitDisplayingFullscreen&&v.webkitExitFullscreen)v.webkitExitFullscreen();
   else if(v.requestFullscreen&&document.fullscreenEnabled)await v.requestFullscreen();
   else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();
   else status.textContent=t.fullError;
  }catch{status.textContent=t.fullError}
 }
 const fullscreen=button('play77Full',t.full,full);
 function update(){play.textContent=v.paused||v.ended?t.play:t.pause;mute.textContent=v.muted?t.unmute:t.mute;fullscreen.textContent=fullActive()?t.exit:t.full}
 for(const name of ['play','pause','ended','volumechange','webkitbeginfullscreen','webkitendfullscreen'])v.addEventListener(name,update);
 document.addEventListener('fullscreenchange',update);
 const entries=[...v.querySelectorAll('track[kind="captions"],track[kind="subtitles"]')];
 if(entries.length){
  const label=el('label',{class:'play77Tracks',for:'play77Track'},t.tracks);
  const select=el('select',{id:'play77Track'});
  select.append(el('option',{value:'off'},t.off));
  for(let i=0;i<entries.length;i++){
   const track=entries[i];select.append(el('option',{value:String(i)},track.label||track.srclang||String(i+1)));
   track.addEventListener('error',()=>{
    if(select.value===String(i)||track.track.mode==='showing'){
     track.track.mode='disabled';select.value='off';status.textContent=t.trackError;
    }
   });
  }
  function syncTracks(){const i=entries.findIndex(track=>track.track.mode==='showing');select.value=i<0?'off':String(i)}
  select.addEventListener('change',()=>{
   if(!allowed()){syncTracks();return}
   const chosen=select.value;status.textContent='';
   entries.forEach((track,i)=>{track.track.mode=chosen===String(i)?'showing':'disabled'});
   if(chosen!=='off'&&entries[Number(chosen)].readyState===3){entries[Number(chosen)].track.mode='disabled';status.textContent=t.trackError}
   syncTracks();
  });
  v.textTracks.addEventListener('change',syncTracks);syncTracks();
  row.append(label,select);
 }else row.append(el('span',{class:'play77NoTrack'},t.none));
 row.append(status);panel.before(row);
 const help=document.querySelector('.help20');
 if(help){help.lang=words[lang]?lang:'en';help.querySelector('summary').textContent=t.help;help.querySelector('span').textContent=t.keys}
 v.tabIndex=0;v.setAttribute('aria-keyshortcuts','J L K M F');
 // The old document-wide single-letter listeners are removed at build time.
 // Only focus on the player/its controls opts in to these shortcuts.
 document.addEventListener('keydown',e=>{
  if(e.defaultPrevented||!allowed()||e.ctrlKey||e.altKey||e.metaKey||e.shiftKey||e.repeat||e.isComposing)return;
  if(document.querySelector('dialog[open]'))return;
  const target=e.target;
  if(!(target instanceof Element))return;
  const scoped=target===v||row.contains(target)||panel.contains(target);
  if(!scoped||target.closest('input,select,textarea,[contenteditable="true"],[role="textbox"]'))return;
  const key=e.key.toLowerCase();
  if(key==='escape'&&document.body.classList.contains('cinema19')&&!document.fullscreenElement){
   e.preventDefault();e.stopPropagation();panel.querySelector('.wide19')?.click();return;
  }
  if(!['j','l','k','m','f'].includes(key))return;
  e.preventDefault();e.stopPropagation();
  if(key==='j'||key==='l')panel.querySelector(key==='j'?'[data-go="-10"]':'[data-go="10"]')?.click();
  else if(key==='k')togglePlay();
  else if(key==='m')toggleMute();
  else if(key==='f')full();
 });
 update();
})();
