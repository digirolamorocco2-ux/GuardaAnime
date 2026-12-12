(()=>{
 const $=s=>document.querySelector(s),films=JSON.parse($('#data19').textContent);
 const result=$('#result19'),mood=$('#mood19'),time=$('#time19'),shelf=$('.ga17');
 const grid=shelf.querySelector('.films'),query=shelf.querySelector('input'),filter=shelf.querySelector('select');
 const local=document.body.classList.contains('local18');
 function read(key){try{return JSON.parse(localStorage.getItem(key))}catch{}}
 function done(f){return !!read('ga.done.'+f.slug)}
 function update(){
  const n=films.filter(done).length;
  $('#score19').textContent=n===films.length?'Collezione completata!':n+' di '+films.length+' video visti qui';
  for(const f of films)grid.querySelector('[data-slug="'+f.slug+'"]').classList.toggle('done19',done(f));
 }
 let bag=[];
 function reset(){bag=[];result.hidden=true;result.replaceChildren()}
 mood.onchange=time.onchange=reset;
 $('.magic19').onclick=()=>{
  const pool=films.filter(f=>(!mood.value||mood.value===f.mood)&&f.duration<=Number(time.value));
  result.replaceChildren();result.hidden=false;
  if(!pool.length){result.textContent='Nessun corto per questa combinazione. Prova con più tempo.';return}
  if(!bag.length)bag=pool.filter(f=>!done(f));
  if(!bag.length)bag=pool.slice();
  const f=bag.splice(Math.floor(Math.random()*bag.length),1)[0],card=grid.querySelector('[data-slug="'+f.slug+'"] a');
  const a=document.createElement('a');a.href=card.href;
  const pic=document.createElement('img');pic.src=card.querySelector('img').src;pic.alt='';
  const line=document.createElement('div'),title=document.createElement('strong'),meta=document.createElement('small'),play=document.createElement('span');
  title.textContent=f.title;meta.textContent=f.info;play.textContent='Guarda →';
  line.append(title,meta);a.append(pic,line,play);result.append(a);
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)a.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:280});
 };
 const empty=document.createElement('button');empty.className='empty19';empty.textContent='Nessun risultato · Mostra tutti i video';grid.after(empty);
 const refresh=()=>{empty.hidden=!!grid.querySelector('.film17:not([hidden])')};
 empty.onclick=()=>{query.value=filter.value='';filter.dispatchEvent(new Event('change'))};
 function sync(){
  refresh();grid.scrollLeft=0;
  if(local){const u=new URL(location.href);u.searchParams.set('q',query.value);u.searchParams.set('tipo',filter.value);try{history.replaceState(null,'',u)}catch{}}
 }
 if(local){const params=new URLSearchParams(location.search);query.value=params.get('q')||'';filter.value=params.get('tipo')||'';if(filter.selectedIndex<0)filter.selectedIndex=0;filter.dispatchEvent(new Event('change'))}
 if(!local){try{sessionStorage.removeItem('ga.back19')}catch{}}
 if(local)document.addEventListener('click',event=>{
  if(!event.target.closest('.film17 a,#result19 a'))return;
  try{sessionStorage.setItem('ga.back19',location.search)}catch{}
 });
 query.addEventListener('input',sync);filter.addEventListener('change',sync);
 window.addEventListener('pageshow',()=>{update();refresh()});window.addEventListener('storage',update);update();refresh();
})();
(()=>{
 const root=document.querySelector('.ga17'),input=root.querySelector('input'),filter=root.querySelector('select');
 const data=JSON.parse(document.getElementById('data19').textContent);
 const bySlug=new Map(data.map(f=>[f.slug,f]));
 function saved(slug){try{return localStorage.getItem('ga.watch.'+slug)==='1'}catch{return false}}
 for(const card of root.querySelectorAll('.film17')){
  const f=bySlug.get(card.dataset.slug),b=document.createElement('button'),duration=document.createElement('span');
  b.className='bookmark19';duration.className='time19';duration.textContent=f.info.split(' · ').pop();
  card.querySelector('small').textContent=f.info.split(' · ').slice(0,-1).join(' · ');
  function display(){
   const on=saved(f.slug);b.textContent=on?'✓':'+';b.setAttribute('aria-pressed',String(on));
   b.title=on?'Rimuovi dalla lista':'Aggiungi alla lista';b.setAttribute('aria-label',b.title+' · '+f.title);
  }
  b.onclick=()=>{try{if(saved(f.slug))localStorage.removeItem('ga.watch.'+f.slug);else localStorage.setItem('ga.watch.'+f.slug,'1');display();if(filter.value==='saved')filter.dispatchEvent(new Event('change'))}catch{b.textContent='!'}};
  display();card.append(b,duration);
 }
 if(location.pathname.includes('catalogo')){
  const box=document.createElement('div');box.className='queue19';
  for(const [text,value] of [['Tutti',''],['La mia lista','saved'],['Da finire','resume'],['Già visti','seen']]){
   const b=document.createElement('button');b.textContent=text;b.dataset.value=value;
   b.onclick=()=>{filter.value=value;filter.dispatchEvent(new Event('change'))};box.append(b);
  }
  root.querySelector('.tools').after(box);
  function paint(){for(const b of box.children)b.setAttribute('aria-pressed',String(b.dataset.value===filter.value))}
  filter.addEventListener('change',paint);paint();
 }
})();
