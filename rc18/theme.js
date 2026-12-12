(()=>{
 const nav=document.querySelector('.mast18 nav'),logo=nav.firstElementChild;
 logo.className='brand18';
 const list=document.createElement('div');
 list.className='links18';
 for(const item of [...nav.children].slice(1))if(item.id!=='theme')list.append(item);
 nav.append(list);
 logo.addEventListener('keydown',event=>{
  if(event.key!=='ArrowRight')return;
  event.preventDefault();event.stopPropagation();
  list.scrollLeft=0;list.querySelector('[data-view=top]').focus();
 });
 const bar=document.createElement('div');bar.className='bar18';nav.before(bar);
 bar.append(nav,document.querySelector('#search'),document.querySelector('#theme'));
 const next=document.createElement('button');
 next.className='next18';next.textContent='›';next.setAttribute('aria-label','Scorri sezioni');
 nav.append(next);
 function refresh(){
  next.hidden=list.scrollWidth<=list.clientWidth+2;
  next.textContent=list.scrollLeft+list.clientWidth>=list.scrollWidth-3?'‹':'›';
  next.classList.toggle('end18',next.textContent==='‹');
 }
 next.onclick=()=>list.scrollTo({left:next.textContent==='‹'?0:list.scrollLeft+list.clientWidth*.8,behavior:'smooth'});
 list.addEventListener('scroll',refresh);new ResizeObserver(refresh).observe(list);
 document.fonts.ready.then(refresh);
 const spot=document.querySelector('.spot18'),btns=[...spot.querySelectorAll('.slides18 button')];
 const titles=[
  ['Morevna','scene504','index', $('meta18').textContent,$('story18').textContent],
  ['Pepper & Carrot','pepper','pepper-carrot-6','Episodio 6 · 8 min · Sub ITA','A Komona si sfidano le streghe più inventive. Per vincere la gara di pozioni, Pepper ha in mente una sorpresa.'],
  ['Caminandes','llama','caminandes-1','Llama Drama · 2 min · Animazione 3D','Un lama, una strada e un ostacolo dopo l’altro. Riuscirà Koro ad arrivare dall’altra parte?']
 ];
 let active=0;
 function choose(i){
  active=(i+titles.length)%titles.length;
  const [name,pic,file,meta,story]=titles[active];
  $('cover18').src='/cinema18/'+pic+'.webp';
  $('name18').textContent=name;$('meta18').textContent=meta;$('story18').textContent=story;
  $('watch18').href='/local-video/'+file+'.html';
  btns.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===active)));
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)spot.querySelector('.copy18').animate([{opacity:.55},{opacity:1}],{duration:220});
 }
 btns.forEach((b,i)=>b.onclick=()=>choose(i));
 spot.querySelectorAll('.arrows18 button').forEach((b,i)=>b.onclick=()=>choose(active+(i?1:-1)));
 let start;
 spot.addEventListener('touchstart',e=>{start=e.touches[0]},{passive:true});
 spot.addEventListener('touchend',e=>{if(!start)return;const t=e.changedTouches[0],dx=t.clientX-start.clientX;if(Math.abs(dx)>55&&Math.abs(dx)>Math.abs(t.clientY-start.clientY)*1.6)choose(active-Math.sign(dx));start=null},{passive:true});
 const shelf=document.querySelector('#ga17home .ga17'),line=shelf.querySelector('.line'),tools=shelf.querySelector('.tools');
 line.insertBefore(tools,line.lastElementChild);
 const films=shelf.querySelector('.films');
 for(const [dir,label] of [[-1,'Video precedenti'],[1,'Video successivi']]){
  const b=document.createElement('button');b.className='scroll18';b.textContent=dir<0?'‹':'›';b.setAttribute('aria-label',label);
  b.onclick=()=>films.scrollBy({left:dir*films.clientWidth*.75,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
  line.append(b);
 }
})();
