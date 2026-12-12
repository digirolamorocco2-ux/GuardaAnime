(()=>{
 const v=document.querySelector('video'),src=v.src;
 const panel=document.createElement('div');panel.className='controlsPlayer19';
 panel.innerHTML='<button data-go="-10" aria-label="Indietro di 10 secondi">−10 s</button><button data-go="10" aria-label="Avanti di 10 secondi">+10 s</button><select aria-label="Velocità di riproduzione"><option value=".75">0,75×</option><option value="1" selected>1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option><option value="2">2×</option></select><button class="wide19" aria-pressed="false">Cinema</button><output role="status"></output>';
 v.after(panel);
 const output=panel.querySelector('output'),speed=panel.querySelector('select');
 let fallback=false,pending=0,objectURL,working=false;
 const key='ga.video.'+v.dataset.slug;
 let initial=0;try{initial=JSON.parse(localStorage.getItem(key))?.time||0;speed.value=localStorage.getItem('ga.speed19')||'1'}catch{}
 if(!speed.value)speed.value='1';
 function apply(){v.playbackRate=Number(speed.value)}
 speed.onchange=()=>{apply();try{localStorage.setItem('ga.speed19',speed.value)}catch{}};
 function playable(){return v.seekable.length&&v.seekable.end(v.seekable.length-1)>0}
 async function buffer(t){
  pending=t;if(working||fallback)return;
  working=true;output.textContent='Preparazione del salto…';
  try{
   const res=await fetch(src);if(!res.ok)throw Error();
   const blob=await res.blob();objectURL=URL.createObjectURL(blob);
   const playing=!v.paused;fallback=true;
   v.addEventListener('loadedmetadata',()=>{
    bar.hidden=true;v.currentTime=Math.min(pending,v.duration-.1);apply();
    if(playing)v.play().catch(()=>{output.textContent='Premi Riproduci per proseguire.'});
    output.textContent='';
   },{once:true});
   v.src=objectURL;
  }catch{output.textContent='Salto non disponibile. Riprova tra poco.'}finally{working=false}
 }
 function jump(delta){
  if(!Number.isFinite(v.duration)){output.textContent='Attendi il caricamento del video.';return}
  const t=Math.min(v.duration-.1,Math.max(0,(working?pending:v.currentTime)+delta));
  if(!playable()&&!fallback&&location.protocol!=='file:')return buffer(t);
  v.currentTime=t;output.textContent='';
 }
 const bar=document.createElement('div');bar.className='seek19';bar.hidden=true;
 bar.innerHTML='<input aria-label="Vai al minuto" type="range" min="0" value="0" step="1"><span></span>';
 panel.prepend(bar);
 const slider=bar.firstChild,clock=bar.lastChild;
 let dragging=false;
 function stamp(t){return Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')}
 function displayTime(t){
  slider.value=t;clock.textContent=stamp(t)+' / '+stamp(v.duration);
  slider.setAttribute('aria-valuetext',clock.textContent);
 }
 slider.oninput=()=>{dragging=true;displayTime(slider.valueAsNumber)};
 slider.onchange=()=>{dragging=false;buffer(slider.valueAsNumber)};
 slider.onblur=()=>{dragging=false};
 v.addEventListener('timeupdate',()=>{if(!bar.hidden&&!dragging&&!working)displayTime(v.currentTime)});
 v.addEventListener('ga-seek',e=>{
  const seconds=Number(e.detail);
  if(!Number.isFinite(seconds)||seconds<0)return;
  if(!Number.isFinite(v.duration)){v.addEventListener('loadedmetadata',()=>v.dispatchEvent(new CustomEvent('ga-seek',{detail:seconds})),{once:true});return}
  if(!playable()&&!fallback&&location.protocol!=='file:')buffer(seconds);
  else v.currentTime=Math.min(seconds,v.duration-.1);
 });
 function ready(){
  apply();
  if(!playable()&&!fallback&&location.protocol!=='file:'){
   if(!Number.isFinite(v.duration))return;
   slider.max=Math.floor(v.duration);bar.hidden=false;displayTime(v.currentTime);
   if(initial>=2&&initial<v.duration-3)buffer(initial);
   else output.textContent='Sposta la barra dorata per scegliere il punto di partenza.';
  }
 }
 if(v.readyState)ready();else v.addEventListener('loadedmetadata',ready,{once:true});
 for(const b of panel.querySelectorAll('[data-go]'))b.onclick=()=>jump(Number(b.dataset.go));
 const wide=panel.querySelector('.wide19');
 wide.onclick=()=>{wide.setAttribute('aria-pressed',String(document.body.classList.toggle('cinema19')));v.scrollIntoView({block:'center'})};
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&document.body.classList.contains('cinema19'))return wide.click();
  if(e.ctrlKey||e.altKey||e.metaKey||e.target.matches('button,input,select,a,textarea'))return;
  const k=e.key.toLowerCase();
  if(k==='j'||k==='l'){e.preventDefault();jump(k==='j'?-10:10)}
  if(k==='k'){e.preventDefault();if(v.paused)v.play().catch(()=>{});else v.pause()}

 });
 window.addEventListener('pagehide',e=>{if(!e.persisted&&objectURL)URL.revokeObjectURL(objectURL)});
})();
(()=>{
 const v=document.querySelector('video'),title=document.querySelector('.local-title'),panel=document.querySelector('.controlsPlayer19');
 const rail=document.querySelector('.rail19'),current=rail.querySelector('[aria-current]');
 function make(tag,cls,text){const n=document.createElement(tag);n.className=cls;if(text)n.textContent=text;return n}
 const meta=title.nextElementSibling;
 const head=make('div','filmHead20'),about=make('div','about20'),save=make('button','save20');
 const key='ga.watch.'+v.dataset.slug;
 const read=k=>{try{return localStorage.getItem(k)}catch{}};
 function state(){
  const yes=read(key)==='1';
  save.setAttribute('aria-pressed',String(yes));
  save.textContent=yes?'✓ In lista':'＋ Lista';
  save.setAttribute('aria-label',(yes?'Rimuovi dalla lista ':'Aggiungi alla lista ')+title.textContent);
 }
 save.onclick=()=>{try{read(key)==='1'?localStorage.removeItem(key):localStorage.setItem(key,'1');state()}catch{save.textContent='Lista non disponibile'}};
 state();window.addEventListener('pageshow',state);window.addEventListener('storage',state);
 title.before(head);about.append(title,meta);head.append(about,save);
 v.setAttribute('aria-label',title.textContent);
 const remaining=make('span','remaining20');
 function show(){
  if(!Number.isFinite(v.duration))return;
  const seconds=Math.max(0,Math.ceil((v.duration-v.currentTime)/v.playbackRate));
  const text=seconds?'Restano '+Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0'):'Fine';
  if(text!==remaining.textContent)remaining.textContent=text;
 }
 for(const evt of ['timeupdate','durationchange','ratechange','ended'])v.addEventListener(evt,show);
 show();
 const help=make('details','help20'),summary=make('summary','','Tasti rapidi');
 help.append(summary,make('span','','J / L  −10 s / +10 s    ·    K  Pausa o riprendi    ·    M  Audio    ·    F  Schermo intero    ·    Esc  Esci'));
 const row=make('div','runtime20');row.append(remaining,help);panel.after(row);
 document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.repeat||e.target.matches('button,input,select,a,textarea,summary,[contenteditable]'))return;
  if(e.key.toLowerCase()==='m'){e.preventDefault();v.muted=!v.muted}
  if(e.key.toLowerCase()==='f'){
   e.preventDefault();
   if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
   else if(v.requestFullscreen)v.requestFullscreen().catch(()=>{});
   else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();
  }
 });
 const after=make('section','after20');after.hidden=true;after.setAttribute('aria-label','A fine video');row.after(after);
 function recommend(){
  const choices=[...rail.querySelectorAll('a')].filter(a=>a!==current);
  const next=current.nextElementSibling;
  const trilogy=v.dataset.slug.startsWith('caminandes-');
  const unseen=a=>!read('ga.done.'+(a.pathname.split('/').pop().split('.')[0].replace(/^index$/,'morevna-3')));
  const pick=trilogy?next:(next&&unseen(next)?next:choices.find(unseen)||next||choices[0]);
  after.replaceChildren();after.hidden=false;
  const label=make('strong','',trilogy?(next?'Prossimo episodio':'Trilogia conclusa'):'Un altro corto per te');
  const again=make('button','','Riguarda');
  again.onclick=()=>{v.currentTime=0;v.play().catch(()=>{v.focus()})};
  const link=pick?pick.cloneNode(true):make('a','','Esplora i video →');
  if(!pick)link.href='./catalogo.html';
  link.removeAttribute('aria-current');
  after.append(label,link,again);
  if(!document.fullscreenElement)after.scrollIntoView({block:'nearest'});
 }
 v.addEventListener('ended',recommend);
 v.addEventListener('play',()=>{after.hidden=true});
 const heading=rail.previousElementSibling;
 const around=make('div','railTitle20');heading.before(around);around.append(heading);
 for(const dir of [-1,1]){
  const b=make('button','',dir<0?'‹':'›');
  around.append(b);b.setAttribute('aria-label',dir<0?'Scorri indietro':'Scorri avanti');
  b.onclick=()=>rail.scrollBy({left:dir*rail.clientWidth*.85,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
  function status(){b.hidden=rail.scrollWidth<=rail.clientWidth+2;b.disabled=dir<0?rail.scrollLeft<2:rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2}
  rail.addEventListener('scroll',status);new ResizeObserver(status).observe(rail);status();
 }
})();
