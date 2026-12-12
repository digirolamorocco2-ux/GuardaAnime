(()=>{
 const v=document.querySelector('video'),key='ga.video.'+v.dataset.slug;
 let last=0;
 function save(){
  if(!Number.isFinite(v.duration)||v.duration<=0||v.currentTime<1)return;
  try{
   if(v.ended||v.duration-v.currentTime<3)localStorage.removeItem(key);
   else localStorage.setItem(key,JSON.stringify({time:v.currentTime,duration:v.duration,at:Date.now()}));
  }catch{}
 }
 function resume(){
  let t;
  try{t=JSON.parse(localStorage.getItem(key))?.time}catch{}
  if(!(t>=2&&t<v.duration-3))return;
  v.currentTime=t;
  const reset=document.createElement('button');
  reset.className='action';reset.textContent='Ricomincia da capo';
  reset.onclick=()=>{v.currentTime=0;try{localStorage.removeItem(key)}catch{}reset.remove()};
  v.after(reset);
 }
 if(v.readyState)resume();else v.addEventListener('loadedmetadata',resume,{once:true});
 v.addEventListener('timeupdate',()=>{if(Date.now()-last>3000){save();last=Date.now()}});
 v.addEventListener('pause',save);v.addEventListener('ended',save);window.addEventListener('pagehide',save);
})();
