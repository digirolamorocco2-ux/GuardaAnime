(()=>{
 const $=s=>document.querySelector(s),make=(tag,cls,label)=>{const a=document.createElement(tag);a.className=cls||'';a.textContent=label||'';return a};
 const link=(href,label,cls)=>{const a=make('a',cls,label);a.href=href;return a};
 const p=location.pathname,local='/local-video/',books='/serie-locali/';
 const jump=$('.jump20');
 if(jump)jump.prepend(link('/local-video/episodi.html?tipo=link','Fonti ufficiali','fast21'));
 if(jump)jump.prepend(link(books,'Serie locali','fast21 seriesBtn22'));
 if($('.links18'))$('.links18 a[href*="catalogo"]')?.after(link(books,'Serie locali'));
 const target=$('.jp21');
 if(target){
  const featured=link(books,'','seriesLink22');
  const img=make('img');img.src=books+'it-1-1.jpg';img.alt='';
  const t=make('div');t.append(make('small','','SERIE LOCALI'),make('strong','','Pepper & Carrot'),make('span','','16 episodi da leggere · 6 lingue'));
  featured.append(img,t,make('b','','→'));if($('.jp21'))$('.jp21').before(featured);else target.after(featured)
 }
 if($('.jp21')){
  const picks=make('div','switch23 quick23');
  for(const [key,name] of [['new21','Novità'],['multi22','6 lingue'],['japan22','Giappone'],['resume','Riprendi']]){
   const btn=make('button','',name),filter=$('.ga17 .tools select');
   const refresh=()=>btn.setAttribute('aria-pressed',String(filter.value===key));
   btn.onclick=()=>{filter.value=filter.value===key?'':key;filter.dispatchEvent(new Event('change'));refresh()};
   filter.addEventListener('change',refresh);refresh();picks.append(btn)
  }
  $('.night21').before(picks)
 }
 const toolbar=make('nav','dock22');toolbar.setAttribute('aria-label','Scorciatoie');
 const items=[['/','Home','M3 10 12 3 21 10V21H15V14H9V21H3Z'],['/anime','Cerca','M17 17 22 22M19 11a8 8 0 1 1-16 0 8 8 0 1 1 16 0'],[local+'catalogo.html','Video','M3 5H21V19H3ZM10 9 15 12 10 15Z'],[books,'Serie','M3 5H10L12 7 14 5H21V19H14L12 21 10 19H3ZM12 7V21'],[local+'episodi.html','Episodi','M3 6H5M9 6H21M3 12H5M9 12H21M3 18H5M9 18H21'],['/profilo','Profilo','M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0']];
 const active=()=>{const path=location.pathname;return path.startsWith(books.slice(0,-1))?3:path.startsWith(local+'episodi')?4:path.startsWith(local)?2:path.startsWith('/profilo')?5:path.startsWith('/anime')?1:path==='/'?0:-1};
 for(const [url,label,d] of items){
  const a=link(url,label);
  a.insertAdjacentHTML('afterbegin','<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>');
  toolbar.append(a)
 }
 function update(){
  const current=active();
  for(const [i,a] of [...toolbar.children].entries())if(i===current)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
  toolbar.classList.toggle('show22',scrollY>115||(!$('.mast18')&&!$('#paper22')));
 }
 document.body.append(toolbar);update();
 window.addEventListener('scroll',update,{passive:true});window.addEventListener('popstate',update);
 document.addEventListener('click',()=>requestAnimationFrame(update));
 if($('.local18 header nav')||$('.detail22 header nav')){
  const nav=$('header nav');nav.append(link(books,'Serie locali','desk22'),link('/profilo','Profilo','desk22'))
 }
 const mq=matchMedia('(prefers-reduced-motion: reduce)');
 const cards='.film17,.card,.books22 a,#shows22>div,.seriesLink22,.premiere21,.episode19';
 if(!mq.matches&&'IntersectionObserver' in window){
  const io=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){
   io.unobserve(e.target);if(!mq.matches)e.target.animate([{opacity:.55,transform:'translateY(7px)'},{opacity:1,transform:'translateY(0px)'}],{duration:245,easing:'ease-out'})
  }});
  const observe=root=>{if(root.matches(cards))io.observe(root);root.querySelectorAll(cards).forEach(n=>io.observe(n))};
  observe(document.body);
  new MutationObserver(list=>{for(const m of list)for(const n of m.addedNodes)if(n.nodeType===1&&n.matches('.card,.episode19'))io.observe(n)}).observe(document.body,{childList:true,subtree:true});
 }
 const v=$('video[data-slug]');
 if(v&&$('.share21')){
  const b=make('button','moment22','Copia scena'),msg=$('.share21 output');
  b.onclick=async()=>{const u=new URL(location.pathname,location.origin);u.searchParams.set('t',Math.floor(v.currentTime));
   try{await navigator.clipboard.writeText(u.href);msg.textContent='Link alla scena copiato'}catch{msg.textContent=u.href}};
  msg.before(b);
  const t=Number(new URLSearchParams(location.search).get('t'));
  if(Number.isSafeInteger(t)&&t>0){
   const seek=()=>{if(t<v.duration)v.dispatchEvent(new CustomEvent('ga-seek',{detail:t}))};
   if(v.readyState)seek();else v.addEventListener('loadedmetadata',seek,{once:true})
  }
 }
})();
(()=>{
 const shelf=document.querySelector('.seriesLink22');
 if(!shelf)return;
 const row=document.createElement('nav');
 row.className='fresh25';
 row.setAttribute('aria-label','Nuovi capitoli di Pepper & Carrot');
 ['Pigiama party','Il Dente di Drago','La sfera di cristallo','Il Saggio della montagna'].forEach((title,i)=>{
  const link=document.createElement('a'),num=document.createElement('b');
  link.href='/serie-locali/?ep='+(13+i);num.textContent='Ep. '+(13+i);
  link.append(num,title);row.append(link);
 });
 shelf.after(row)
})();
