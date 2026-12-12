(()=>{
 const v=document.querySelector('video[data-slug]');
 if(!v||!window.session27?.valid())return;
 const find=s=>document.querySelector(s),panel=find('.controlsPlayer19'),warning=find('#player-message');
 const make=(tag,text,cls)=>{const a=document.createElement(tag);if(cls)a.className=cls;if(text)a.textContent=text;return a};
 const row=make('div',null,'playback27'),stamp=make('span'),track=make('div',null,'timeTrack27'),played=make('i'),cached=make('b');
 const state=make('span','Pronto','playState27');
 row.append(state,track,stamp);track.append(cached,played);panel.before(row);
 const retry=make('button','Riprova','b27 primary27');
 retry.type='button';warning.prepend(retry);
 let stalled,point=0,waiting=false;
 const time=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 function paint(){
  const t=v.currentTime,d=v.duration;
  if(!Number.isFinite(d)||d<=0){stamp.textContent='–:––';return}
  if(!v.error&&t>0&&t<d-2)point=t;
  stamp.textContent=time(t)+' / '+time(d);
  played.style.width=(100*t/d)+'%';
  let end=0;
  for(let i=0;i<v.buffered.length;i++)if(v.buffered.start(i)<=t+.25&&v.buffered.end(i)>=t)end=v.buffered.end(i);
  cached.style.width=Math.min(100,end/d*100)+'%';
  if(!waiting&&!v.error)state.textContent=v.ended?'Terminato':v.paused?t>1?'In pausa':'Pronto':'In visione'
 }
 const stop=()=>{clearTimeout(stalled);waiting=false;paint()};
 function wait(){
  if(waiting||v.paused||v.ended||v.error)return;
  waiting=true;state.textContent='Caricamento…';
  stalled=setTimeout(()=>{if(waiting&&!v.paused){state.textContent='Connessione lenta';warning.hidden=false}},12000)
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
  warning.hidden=true;waiting=false;state.textContent='Ricarico…';
  v.addEventListener('loadedmetadata',()=>{
   if(resume>1&&resume<v.duration-2)v.dispatchEvent(new CustomEvent('ga-seek',{detail:resume}));
   paint()
  },{once:true});
  v.load();v.play().catch(()=>{if(!v.error)state.textContent='Premi play'})
 };
 for(const name of ['progress','durationchange','timeupdate','seeked','ratechange'])v.addEventListener(name,paint);
 for(const name of ['playing','canplay','pause','ended'])v.addEventListener(name,stop);
 for(const name of ['stalled','waiting'])v.addEventListener(name,wait);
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
