(()=>{
 const S=window.session27;
 if(!S||S.startedLocked)return;
 const $=s=>document.querySelector(s),books=READ27;
 const read=k=>{try{return JSON.parse(gaStore27.getItem(k))}catch{return null}};
 const save=(k,v)=>{try{gaStore27.setItem(k,JSON.stringify(v));return true}catch{return false}};
 const node=(name,txt,c)=>{const a=document.createElement(name);if(txt)a.textContent=txt;if(c)a.className=c;return a};
 const link=(name,url,c)=>{const a=node('a',name,c);a.href=url;return a};
 const btn=(name,fn)=>{const a=node('button',name,'b27');a.type='button';a.onclick=fn;return a};
 const position=n=>{const p=read('ga.page22.'+n);return Number.isInteger(p)&&p>0&&p<=books[n-1]?.length?p:0};
 const bookmark=n=>read('ga.pin27.'+n)===true;
 const last=read('ga.book22'),current=Number.isInteger(last)&&books[last-1]?last:1;
 const bookURL=n=>'/serie-locali/?ep='+n;
 const resume=()=>{
  const page=position(current),end=page===books[current-1].length;
  const n=end&&current<books.length?current+1:current;
  const entry=books[n-1];
  const a=link('',bookURL(n),'resumeBook27');
  const img=node('img');img.src='/cinema18/pepper.webp';img.alt='';img.loading='lazy';img.fetchPriority='low';
  const text=node('div');text.append(node('small','PEPPER & CARROT  /  '+n+' DI '+books.length),node('strong',entry.title),node('span',end&&n!==current?'Capitolo successivo →':page?'Riprendi da pagina '+page+' →':'Inizia a leggere →'));
  a.append(img,text);return a
 };
 const profile=$('.profile19'),home=$('#ga17home'),jump=$('.jump20');
 if(profile){
  const area=node('section',null,'reading27');
  area.append(node('div','IL TUO SCAFFALE','cap27'),node('h2','Fumetti'),resume());
  const links=node('div',null,'row27');
  links.append(link('Tutti i capitoli','/serie-locali/#leggi','b27'),link('Segnalibri','/serie-locali/?filtro=salvati#leggi','b27'));
  area.append(links);
  profile.querySelector('.night27')?.after(area)
 }
 if(jump&&!jump.querySelector('.comic27')){
  const label=position(current)?'Riprendi lettura':'Fumetti';
  const a=link(label,position(current)?bookURL(current):'/serie-locali/#leggi','fast21 comic27');
  jump.querySelector('.seriesBtn22')?.after(a)
 }
 if(home&&!profile){
  const section=home.querySelector('.ga17');
  if(section)section.after(resume())
 }
 const video=$('video[data-slug="pepper-carrot-6"]');
 if(video){
  const t=link('Leggi il capitolo 6 · La gara delle pozioni →',bookURL(6),'b27 alt27 chapter27');
  ($('.share21')||video).after(t)
 }
 const library=$('#library22'),query=new URLSearchParams(location.search);
 if(!library)return;
 const ep=Number(query.get('ep'));
 function pin(n,refresh){
  const b=btn('',()=>{const v=!bookmark(n);if(save('ga.pin27.'+n,v)){paint();refresh?.()}else b.textContent='Salvataggio non disponibile'});
  const paint=()=>{b.textContent=bookmark(n)?'★ Salvato':'☆ Salva';b.setAttribute('aria-label',(bookmark(n)?'Rimuovi dai segnalibri il capitolo ':'Salva il capitolo ')+n);b.setAttribute('aria-pressed',String(bookmark(n)))};
  paint();return b
 }
 if(!library.hidden){
  try{gaTemp27.removeItem('ga.focus27')}catch{}
  const grid=$('.books22'),cards=[...grid.children],filters=node('div',null,'filters27');
  const find=node('input');find.type='search';find.placeholder='Titolo o numero del capitolo';find.setAttribute('aria-label','Cerca un capitolo');
  const filter=node('select');filter.setAttribute('aria-label','Filtra i capitoli');
  for(const [id,title] of [['tutti','Tutti i capitoli'],['nuovi','Novità'],['salvati','Segnalibri'],['attivi','In lettura'],['letti','Completati'],['inediti','Da iniziare']])filter.add(new Option(title,id));
  const order=btn('Dal più recente',()=>{reverse=!reverse;order.setAttribute('aria-pressed',String(reverse));order.textContent=reverse?'Dal primo':'Dal più recente';render()});
  const count=node('output');count.setAttribute('aria-live','polite');
  const reset=btn('Azzera filtri',()=>{find.value='';filter.value='tutti';render();find.focus()});
  const no=node('p','Nessun capitolo trovato. Prova a cambiare titolo o filtro.','note27');
  filters.append(find,filter,order,count,reset);grid.before(filters,no);
  find.value=(query.get('cerca')||'').slice(0,100);filter.value=query.get('filtro')||'tutti';if(!filter.value)filter.value='tutti';
  let reverse=query.get('ordine')==='recenti';if(reverse)order.textContent='Dal primo';
  const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9 ]/g,'');
  const entries=cards.map((a,i)=>{
   const n=i+1,total=books[i].length,p=position(n),box=node('article',null,'book27');
   const img=a.querySelector('img');img.alt='';img.decoding='async';
   a.querySelector('small').textContent='CAP. '+String(n).padStart(2,'0')+(p===total?' · Letto':p?' · Pagina '+p:n>23?' · Nuovo':'');
   const progress=node('progress');progress.value=p;progress.max=total;progress.setAttribute('aria-label','Capitolo '+n+' · '+p+' di '+total);
   const actions=node('div',null,'bookActions27');
   actions.append(node('span',total+' pag.'),pin(n,render));
   box.append(a,progress,actions);return {box,n,p,total,title:normalize(books[i].title)}
  });
  const reader=$('#continue22');
  if(query.get('filtro')||query.get('cerca'))document.querySelector('#leggi').scrollIntoView({block:'start'});
  if(position(current))reader.textContent='Riprendi · Cap. '+current+' · Pag. '+position(current);
  function render(){
   const value=normalize(find.value.trim()),mode=filter.value;
   let hits=0;
   for(const {box,n,p,total,title} of entries){
    const show=(!value||(/^\d+$/.test(value)?n===Number(value):title.includes(value)))&&({tutti:true,nuovi:n>23,salvati:bookmark(n),attivi:p>0&&p<total,letti:p===total,inediti:!p})[mode];
    box.hidden=!show;if(show)hits++;
   }
   const orderCards=reverse?[...entries].reverse():entries;
   if(grid.firstChild!==orderCards[0].box)grid.replaceChildren(...orderCards.map(e=>e.box));
   count.textContent=hits+' di '+entries.length;no.hidden=!!hits;
   reset.hidden=!value&&mode==='tutti';
   const u=new URL(location.href);
   for(const [k,v] of [['cerca',find.value.trim().slice(0,100)],['filtro',mode==='tutti'?'':mode],['ordine',reverse?'recenti':'']])v?u.searchParams.set(k,v):u.searchParams.delete(k);
   history.replaceState(history.state,'',u.href);
   try{gaTemp27.setItem('ga.shelf27',u.search)}catch{}
  }
  find.oninput=filter.onchange=render;render();
  return
 }
 const paper=$('#paper22'),img=paper.querySelector('img[lang]'),page=Number($('.pages22 output').textContent.split('/')[0]),total=books[ep-1].length;
 const back=$('#reader22>a');
 back.textContent='‹ Indice capitoli';
 try{
  const prev=new URLSearchParams(gaTemp27.getItem('ga.shelf27')||'');
  back.href='/serie-locali/?'+prev.toString()+'#leggi'
 }catch{}
 const tools=node('div',null,'readTools27'),choose=node('select');choose.setAttribute('aria-label','Vai a pagina');
 for(let i=1;i<=total;i++)choose.add(new Option('Pag. '+i+' / '+total,i));
 choose.value=page;choose.onchange=()=>location.assign('?ep='+ep+'&p='+choose.value+'&lang='+img.lang);
 const focus=btn('Solo tavola',()=>{
  const on=document.body.classList.toggle('focus27');focus.textContent=on?'Mostra menu':'Solo tavola';focus.setAttribute('aria-pressed',String(on));
  try{gaTemp27.setItem('ga.focus27',on?'1':'0')}catch{}
  paper.scrollIntoView({block:'start'})
 });
 const strip=node('div',null,'strip27');
 strip.append(choose,pin(ep),focus);
 tools.append(strip);$('.toolbar22').after(tools);
 try{if(gaTemp27.getItem('ga.focus27')==='1')focus.click()}catch{}
 if(ep===6)tools.append(link('Guarda la versione animata →','/local-video/pepper-carrot-6.html','b27 alt27'));
 const bottom=$('.pages22');
 bottom.querySelector('output').setAttribute('aria-live','polite');
 const next=$('#next22');
 if(page===total&&ep<books.length)next.title=books[ep].title;
 if(ep===books.length&&page===total)next.href='/serie-locali/#leggi';
 const retry=()=>{
  if(paper.querySelector('.retry27'))return;
  const button=btn('Riprova a caricare la pagina',()=>{
   button.remove();paper.querySelectorAll('p').forEach(n=>n.remove());img.src=img.src.split('?')[0]+'?r='+Date.now()
  });button.classList.add('retry27');paper.append(button)
 };
 const ready=()=>{
  if(!img.naturalWidth)return retry();
  if(navigator.connection?.saveData||/2g/.test(navigator.connection?.effectiveType||'')||page>=total)return;
  const hint=node('link');hint.rel='prefetch';hint.as='image';hint.href=img.lang+'-'+ep+'-'+(page+1)+'.jpg';document.head.append(hint)
 };
 img.addEventListener('load',ready);img.addEventListener('error',retry);if(img.complete)ready();
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('focus27'))focus.click()});
})();
