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
