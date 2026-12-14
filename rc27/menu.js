;(function(){
 const nav=document.querySelector('.bar18 nav'),mast=document.querySelector('.mast18');
 if(!nav||!mast||document.getElementById('nav19'))return;
 const toggle=document.createElement('button');toggle.type='button';
 toggle.className='all19';toggle.textContent='Menu';toggle.setAttribute('aria-expanded','false');
 toggle.setAttribute('aria-controls','nav19');nav.append(toggle);
 const panel=document.createElement('nav');panel.id='nav19';panel.hidden=true;
 panel.setAttribute('aria-label','Tutte le sezioni');
 mast.after(panel);
 for(const [label,links] of [
  ['Guarda',[['Film dal vero','/film/'],['Video locali','/local-video/catalogo.html'],['Episodi ufficiali','/guarda/'],['Guida episodi','/local-video/episodi.html'],['Link ai distributori','/local-video/episodi.html?tipo=link']]],
  ['Leggi',[['Fumetti','/serie-locali/#leggi'],['Serie locali','/serie-locali/']]],
  ['Scopri',[['Home','/'],['Catalogo anime','/anime'],['Cinema','/cinema'],['Serie TV','/serie-tv'],['Novità','/novita'],['In arrivo','/prossimamente'],['Calendario','/calendario']]],
  ['La tua area',[['Profilo','/profilo'],['Riprendi','/local-video/catalogo.html?tipo=resume'],['La mia lista','/local-video/catalogo.html?tipo=saved'],['Preferiti','/preferiti']]]
 ]){
  const group=document.createElement('section'),h=document.createElement('h2');
  h.textContent=label;group.append(h);panel.append(group);
  for(const [text,href] of links){
   const a=document.createElement('a');a.textContent=text;a.href=href;group.append(a)
  }
 }
 function closeMenu(focus){
  panel.hidden=true;toggle.setAttribute('aria-expanded','false');toggle.textContent='Menu';
  if(focus)toggle.focus()
 }
 toggle.onclick=()=>{
  if(!panel.hidden)return closeMenu(true);
  for(const a of panel.querySelectorAll('a')){
   if(a.pathname.replace(/\/$/,'')===location.pathname.replace(/\/$/,'')&&a.search===location.search)a.setAttribute('aria-current','page');
   else a.removeAttribute('aria-current')
  }
  panel.hidden=false;toggle.setAttribute('aria-expanded','true');toggle.textContent='Chiudi';
  panel.querySelector('a').focus({preventScroll:true})
 };
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!panel.hidden){e.preventDefault();closeMenu(true)}
 });
 document.addEventListener('click',e=>{
  if(panel.hidden||toggle.contains(e.target)||panel.contains(e.target))return;
  closeMenu(false)
 });
 window.addEventListener('pageshow',e=>{if(e.persisted&&!panel.hidden)closeMenu(true)});
 addEventListener('popstate',()=>closeMenu(false));
 panel.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu(false)});
})();
