(()=>{
 const root=document.querySelector('.ga17');
 const grid=root.querySelector('.films');
 const cards=[...grid.children];
 const q=root.querySelector('input'),filter=root.querySelector('select');
 function update(){
  for(const card of cards){
   let p;
   try{p=JSON.parse(localStorage.getItem('ga.video.'+card.dataset.slug))}catch{}
   const active=p?.time>=2&&p.time<p.duration-3;
   card.dataset.at=active?p.at:0;
   card.querySelector('progress').hidden=!active;
   card.querySelector('progress').value=active?p.time/p.duration:0;
   card.querySelector('b').textContent=active?'Riprendi da '+Math.floor(p.time/60)+':'+String(Math.floor(p.time%60)).padStart(2,'0'):'Guarda ora';
   card.hidden=!!((filter.value==='resume'?!active:filter.value&&filter.value!==card.dataset.kind)||!card.textContent.toLowerCase().includes(q.value.trim().toLowerCase()));
  }
  grid.append(...[...cards].sort((a,b)=>b.dataset.at-a.dataset.at));
  const n=cards.filter(c=>!c.hidden).length;
  root.querySelector('output').textContent=n?n+' di '+cards.length:'Nessun video trovato';
 }
 q.oninput=filter.onchange=update;window.addEventListener('pageshow',update);window.addEventListener('storage',update);update();
})();
