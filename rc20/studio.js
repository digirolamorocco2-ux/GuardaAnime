(()=>{
 const q=$('q'),back=$('detailBack');
 q.placeholder='Cerca anime';
 document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.target.matches('input,textarea,select,[contenteditable]')||document.querySelector('dialog[open]'))return;
  if(e.key==='/'){e.preventDefault();q.focus();q.select()}
 });
 const nav=E('div',null,'detailNav20'),prev=E('button','← Precedente'),next=E('button','Successiva →'),pos=E('span'),toggle=E('button','♡');
 back.before(nav);nav.append(back,prev,pos,next,toggle);
 let collection=[],index=-1,original,at=0;
 window.track20=c=>{
  original=c;at=scrollY;collection=[...c.parentElement.children].filter(x=>x.anime20&&!x.hidden);
 };
 window.return20=()=>{
  if(!original)return false;
  const card=collection[index]||original;
  const top=at;original=null;collection=[];
  requestAnimationFrame(()=>{window.scrollTo({top,behavior:'instant'});if(card.isConnected){card.querySelector('.open')?.focus({preventScroll:true});card.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'})}});
  return true;
 };
 window.detail20=a=>{
  index=collection.findIndex(c=>c.anime20.mal_id===a.mal_id);
  for(const n of [prev,next,pos,toggle])n.hidden=index<0;
  if(index<0)return;
  prev.disabled=index===0;next.disabled=index===collection.length-1;
  pos.textContent=(index+1)+' / '+collection.length;
  const paint=()=>{const on=!!favorites[a.mal_id];toggle.textContent=on?'♥':'♡';toggle.setAttribute('aria-pressed',String(on));toggle.setAttribute('aria-label',(on?'Rimuovi dai preferiti ':'Aggiungi ai preferiti ')+title(a))};
  toggle.onclick=()=>{collection[index]?.querySelector('.fav').click();paint()};paint();
 };
 prev.onclick=()=>{if(index>0)openDetail(collection[index-1].anime20)};
 next.onclick=()=>{if(index>=0&&index+1<collection.length)openDetail(collection[index+1].anime20)};
 window.addEventListener('storage',e=>{
  if(e.key!=='ga-favorites')return;
  favorites=read('ga-favorites',{});
  for(const b of document.querySelectorAll('.fav[data-anime-id]')){
   const yes=!!favorites[b.dataset.animeId];b.textContent=yes?'♥':'♡';b.setAttribute('aria-pressed',String(yes));
  }
  if(index>=0&&collection[index])window.detail20(collection[index].anime20);
  if(view==='favorites'&&$('detailPage').hidden)load();
 });
 const home=$('ga17home');
 const jump=E('div',null,'jump20');jump.setAttribute('role','navigation');jump.setAttribute('aria-label','Scorciatoie Home');
 for(const [text,css] of [['Corti','.ga17'],['Episodi','.official19'],['Serie','[data-edition=tv]'],['Film','[data-edition=movie]'],['Saghe','[data-edition=dragonball]'],['Esplora','#heading']]){
  const b=E('button',text);
  b.onclick=()=>{const n=document.querySelector(css);if(n){n.tabIndex=-1;n.focus({preventScroll:true});n.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})}};
  jump.append(b);
 }
 home.prepend(jump);
 const top=E('button','↑','top20');top.setAttribute('aria-label','Torna in alto');document.body.append(top);top.hidden=true;
 window.addEventListener('scroll',()=>top.hidden=scrollY<750,{passive:true});
 top.onclick=()=>{scrollTo({top:0,behavior:'instant'});document.querySelector('.brand18').focus()};
 const lead=home.querySelector('.pick19');lead.querySelector('strong').textContent='Che voglia hai oggi?';
 const recent=E('div',null,'recentSearch20');
 $('search').append(recent);recent.hidden=true;
 function get(){try{const a=JSON.parse(sessionStorage.getItem('ga.queries20'));return Array.isArray(a)?a.filter(x=>typeof x==='string').slice(0,5):[]}catch{return []}}
 function remember(){
  const term=q.value.trim().slice(0,90);if(!term)return;
  try{sessionStorage.setItem('ga.queries20',JSON.stringify([term,...get().filter(x=>x!==term)].slice(0,5)))}catch{}
 }
 $('search').addEventListener('submit',remember,true);
 function choices(){
  const rows=get();recent.replaceChildren();recent.hidden=!!q.value.trim()||document.activeElement!==q;
  if(recent.hidden)return;
  recent.append(E('strong',rows.length?'Ricerche recenti':'Prova a cercare'));
  for(const name of (rows.length?rows:['Frieren','Caminandes','One Piece','Hikari'])){
   const b=E('button',name);b.type='button';b.onclick=()=>{q.value=name;recent.hidden=true;$('search').requestSubmit()};recent.append(b);
  }
  if(rows.length){const clear=E('button','Cancella cronologia');clear.type='button';clear.onclick=()=>{try{sessionStorage.removeItem('ga.queries20')}catch{}recent.hidden=true;q.focus()};recent.append(clear)}
 }
 q.addEventListener('focus',choices);q.addEventListener('input',choices);
 document.addEventListener('focusin',e=>{if(!$('search').contains(e.target))recent.hidden=true});
 document.addEventListener('pointerdown',e=>{if(!$('search').contains(e.target))recent.hidden=true});
 $('search').addEventListener('submit',()=>recent.hidden=true);
 $('search').addEventListener('keydown',e=>{if(e.key==='Escape')recent.hidden=true});
})();
