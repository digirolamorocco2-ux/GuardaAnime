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
 const sort=document.createElement('select'),clear=document.createElement('button');
 if(local){
  const u=new URLSearchParams(location.search);
  for(const [field,k] of [[mood,'atmosfera'],[time,'minuti']]){
   const value=u.get(k);if(value&&Array.from(field.options).some(o=>o.value===value))field.value=value;
  }
  const opts=document.createElement('div');opts.className='order20';
  sort.setAttribute('aria-label','Ordina video');
  for(const [id,title] of [['','Consigliati'],['short','Più brevi'],['long','Più lunghi'],['az','Titolo A–Z']])sort.add(new Option(title,id));
  sort.value=u.get('ordine')||'';if(sort.selectedIndex<0)sort.selectedIndex=0;
  clear.textContent='Azzera filtri';clear.className='clear20';
  opts.append(sort,clear);shelf.querySelector('.tools').after(opts);
  document.querySelector('.pick19 strong').textContent='Scegli cosa guardare';
  shelf.querySelector('output').setAttribute('aria-live','polite');
 }
 const allCards=[...grid.querySelectorAll('.film17')];
 const details=new Map(films.map(f=>[f.slug,f]));
 function narrow(){
  if(!local)return;
  for(const c of allCards){
   const f=details.get(c.dataset.slug);
   if((mood.value&&mood.value!==f.mood)||f.duration>Number(time.value))c.hidden=true;
  }
  const order=sort.value;
  if(order){
   const ordered=allCards.slice().sort((a,b)=>{
    const x=details.get(a.dataset.slug),y=details.get(b.dataset.slug);
    return order==='az'?x.title.localeCompare(y.title,'it'):(x.duration-y.duration)*(order==='long'?-1:1)
   });
   grid.append(...ordered);
  }
  const n=allCards.filter(c=>!c.hidden).length;
  shelf.querySelector('output').textContent=n?n+' di '+films.length:'Nessun video trovato';
  clear.disabled=!(query.value||filter.value||mood.value||time.value!=='999'||sort.value);
 }
 function reset(){bag=[];result.hidden=true;result.replaceChildren()}
 mood.onchange=time.onchange=sort.onchange=()=>{reset();if(local)filter.dispatchEvent(new Event('change'))};
 $('.magic19').onclick=()=>{
  const pool=films.filter(f=>!['cosmos','sprite-fright'].includes(f.slug)&&(!local||!grid.querySelector('[data-slug="'+f.slug+'"]').hidden)&&(!mood.value||mood.value===f.mood)&&f.duration<=Number(time.value));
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
 empty.onclick=clear.onclick=()=>{query.value=filter.value=mood.value=sort.value='';time.value='999';filter.dispatchEvent(new Event('change'))};
 function sync(){
  if(local){reset();narrow()}refresh();grid.scrollLeft=0;
  if(local){const u=new URL(location.href);for(const [k,v] of Object.entries({q:query.value,tipo:filter.value,atmosfera:mood.value,minuti:time.value==='999'?'':time.value,ordine:sort.value})){if(v)u.searchParams.set(k,v);else u.searchParams.delete(k)}try{history.replaceState(null,'',u)}catch{}}
 }
 if(local){const params=new URLSearchParams(location.search);query.value=params.get('q')||'';filter.value=params.get('tipo')||'';if(filter.selectedIndex<0)filter.selectedIndex=0;filter.dispatchEvent(new Event('change'))}
 if(!local){try{sessionStorage.removeItem('ga.back19')}catch{}}
 if(local)document.addEventListener('click',event=>{
  if(!event.target.closest('.film17 a,#result19 a'))return;
  try{sessionStorage.setItem('ga.back19',location.search)}catch{}
 });
 query.addEventListener('input',sync);filter.addEventListener('change',sync);
 const redraw=()=>{update();narrow();refresh()};
 window.addEventListener('pageshow',redraw);window.addEventListener('storage',redraw);redraw();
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
  display();window.addEventListener('pageshow',display);window.addEventListener('storage',display);card.append(b,duration);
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
(()=>{
 const shelf=document.querySelector('#ga17home .ga17');
 if(!shelf)return;
 const data=JSON.parse(document.getElementById('data19').textContent);
 const rail=shelf.querySelector('.films'),heading=shelf.querySelector('.line h2');
 heading.textContent='Video locali';
 for(const f of data){
  const card=rail.querySelector('[data-slug="'+f.slug+'"]'),link=card.querySelector('a');
  const label=link.querySelector('small'),title=link.querySelector('h3');
  const chapter=f.info.split(' · ')[0];
  const series=f.slug.startsWith('caminandes-');
  label.textContent=series?'Caminandes   /   Ep. '+f.slug.slice(-1):chapter;
  if(series)title.textContent=f.title.replace(/^Caminandes\s*·\s*/,'');
  const time=card.querySelector('.time19');link.append(time);
  link.setAttribute('aria-label',f.title+' · '+chapter+' · '+time.textContent);
  link.querySelector('progress').setAttribute('aria-label','Progresso '+f.title);
 }
 const controls=shelf.querySelectorAll('.scroll18');
 function bounds(){
  controls[0].disabled=rail.scrollLeft<2;
  controls[1].disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-2;
 }
 for(const [i,b] of controls.entries())b.onclick=()=>{
  const first=rail.querySelector('.film17:not([hidden])');if(!first)return;
  rail.scrollBy({left:(i?1:-1)*(first.offsetWidth+parseFloat(getComputedStyle(rail).columnGap)),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
 };
 rail.addEventListener('scroll',bounds);new ResizeObserver(bounds).observe(rail);
 new MutationObserver(bounds).observe(rail,{attributes:true,attributeFilter:['hidden'],subtree:true,childList:true});
 rail.setAttribute('aria-label','Video locali');rail.setAttribute('role','region');rail.tabIndex=0;
 bounds();
})();
