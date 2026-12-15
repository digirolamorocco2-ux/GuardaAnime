(()=>{
 const v=document.querySelector('video[data-slug]');
 if(!v||!window.session27?.valid())return;
 const find=s=>document.querySelector(s),panel=find('.controlsPlayer19'),warning=find('#player-message');
 const make=(tag,text,cls)=>{const a=document.createElement(tag);if(cls)a.className=cls;if(text)a.textContent=text;return a};
 const row=make('div',null,'playback27'),stamp=make('span');
 const state=make('span','Pronto','playState27');
 row.style.justifyContent='space-between';
 row.append(state,stamp);panel.before(row);
 // Only ask the browser for a device in response to an explicit click.
 const remote=v.remote,airplay=typeof v.webkitShowPlaybackTargetPicker==='function';
 if(!v.disableRemotePlayback&&(typeof remote?.prompt==='function'||airplay)){
  const cast=make('button','Trasmetti','cast38'),notice=make('output');
  cast.type='button';
  cast.style.minWidth='max-content';
  notice.setAttribute('role','status');
  panel.append(cast,notice);
  const connected=()=>remote?.state==='connected'||v.webkitCurrentPlaybackTargetIsWireless;
  const buffered=()=>[v.src,v.currentSrc].some(url=>url?.startsWith('blob:'));
  function update(){
   cast.textContent=connected()?'Gestisci TV':'Trasmetti';
   notice.textContent=connected()?'Trasmissione attiva.':remote?.state==='connecting'?'Connessione alla TV…':'';
  }
  for(const name of ['connecting','connect','disconnect'])remote?.addEventListener(name,update);
  v.addEventListener('webkitcurrentplaybacktargetiswirelesschanged',update);
  v.addEventListener('loadstart',update);
  update();
  cast.onclick=async()=>{
   if(!session27.valid()||cast.disabled)return;
   if(!connected()&&buffered()){
    notice.textContent='La copia in memoria non è trasmissibile. Riapri il video dall’inizio e scegli Trasmetti prima di saltare.';
    return;
   }
   cast.disabled=true;
   try{
    notice.textContent='';
    if(typeof remote?.prompt==='function')await remote.prompt();
    else v.webkitShowPlaybackTargetPicker();
    update();
   }catch(e){
    if(e.name==='NotAllowedError'||e.name==='AbortError')update();
    else notice.textContent='Trasmissione non disponibile. Verifica che la TV sia accesa e sulla stessa rete.';
   }finally{cast.disabled=false}
  };
 }
 const retry=make('button','Riprova','b27 primary27');
 retry.type='button';warning.prepend(retry);
 let stalled,point=0,waiting=false;
 const time=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 function paint(){
  const t=v.currentTime,d=v.duration;
  if(!Number.isFinite(d)||d<=0){stamp.textContent='–:––';return}
  if(!v.error&&t>0&&t<d-2)point=t;
  stamp.textContent=time(t)+' / '+time(d);
  if(!waiting&&!v.error)state.textContent=v.ended?'Terminato':v.paused?t>1?'In pausa':'Pronto':'In visione'
 }
 const stop=()=>{clearTimeout(stalled);waiting=false;paint()};
 let retrySeq=0;
 window.addEventListener('pagehide',()=>{clearTimeout(stalled);retrySeq++});
 function wait(){
  if(waiting||v.paused||v.ended||v.error)return;
  clearTimeout(stalled);
  waiting=true;state.textContent='Caricamento…';
  stalled=setTimeout(()=>{if(waiting&&!v.paused&&!v.ended&&!v.error){state.textContent='Connessione lenta';warning.hidden=false}},12000)
 }
 function failed(){
  clearTimeout(stalled);waiting=false;warning.hidden=false;
  state.textContent=navigator.onLine?'Video interrotto':'Sei offline';
  if(v.error?.code===4)state.textContent='Video non disponibile'
 }
 retry.onclick=()=>{
  if(!session27.valid())return;
  let resume=point;
  if(!resume)try{resume=Number(JSON.parse(gaStore27.getItem('ga.video.'+v.dataset.slug))?.time)||0}catch{}
  clearTimeout(stalled);warning.hidden=true;waiting=false;state.textContent='Ricarico…';
  const seq=++retrySeq;
  v.addEventListener('loadedmetadata',()=>{
   if(seq!==retrySeq)return;
   if(resume>1&&resume<v.duration-2)v.dispatchEvent(new CustomEvent('ga-seek',{detail:resume}));
   paint()
  },{once:true});
  v.load();v.play().catch(()=>{if(seq===retrySeq&&!v.error){stop();state.textContent='Premi play'}})
 };
 for(const name of ['durationchange','timeupdate','seeked','ratechange'])v.addEventListener(name,paint);
 for(const name of ['playing','canplay','pause','ended'])v.addEventListener(name,stop);
 for(const name of ['stalled','waiting','seeking'])v.addEventListener(name,wait);
 // Some browsers start playback in HAVE_NOTHING without firing 'waiting'
 // immediately. Start the same watchdog on the explicit first play.
 v.addEventListener('play',()=>{if(v.readyState<3)wait();else paint()});
 v.addEventListener('loadstart',()=>{if(!v.paused)wait()});
 v.addEventListener('error',failed);
 v.addEventListener('playing',()=>warning.hidden=true);
 v.addEventListener('ended',()=>{
  const lineup=find('.lineup27');
  if(lineup){
   const after=find('.after20');if(after)after.hidden=true;
   if(!document.fullscreenElement)lineup.scrollIntoView({block:'nearest'});
  }
 });
 v.setAttribute('aria-label',find('.local-title')?.textContent||'Riproduttore');
 if(v.error)failed();else paint();
})();
