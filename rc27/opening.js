(()=>{
 const spot=document.querySelector('.spot18'),cover=spot.querySelector('#cover18'),intro=spot.querySelector('.arrival27');
 const loaded=()=>{
  if(!cover.complete)return;
  if(!cover.naturalWidth){
   intro.hidden=false;
   intro.querySelector('b').textContent='GuardaAnime';
   return
  }
  intro.hidden=true;
  spot.classList.add('arrived27')
 };
 cover.addEventListener('load',loaded);cover.addEventListener('error',loaded);loaded();
 const $=id=>document.getElementById(id);
 // COVER_CONTROLS
 spot.addEventListener('keydown',event=>{
  if(!['ArrowLeft','ArrowRight'].includes(event.key)||event.altKey||event.metaKey||event.ctrlKey)return;
  event.preventDefault();choose(active+(event.key==='ArrowRight'?1:-1))
 })
})();
