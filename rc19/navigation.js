(()=>{
 const nav=document.querySelector('.bar18 nav'),toggle=document.createElement('button');
 toggle.className='all19';toggle.textContent='Menu';toggle.setAttribute('aria-expanded','false');
 toggle.setAttribute('aria-controls','nav19');toggle.setAttribute('aria-haspopup','dialog');
 nav.append(toggle);
 const dialog=document.createElement('dialog');dialog.id='nav19';dialog.setAttribute('aria-labelledby','navTitle19');
 dialog.innerHTML='<div><h2 id="navTitle19">Esplora</h2><button aria-label="Chiudi menu" autofocus>×</button></div>';
 document.body.append(dialog);
 for(const [label,links] of [
  ['Guarda',[['Video locali','/local-video/catalogo.html'],['Episodi','/local-video/episodi.html'],['Link ufficiali','/local-video/episodi.html?tipo=link']]],
  ['Scopri',[['Home','/'],['Catalogo','/anime'],['Cinema','/cinema'],['Serie TV','/serie-tv'],['Novità','/novita'],['In arrivo','/prossimamente'],['Calendario','/calendario']]],
  ['La tua area',[['La mia lista','/local-video/catalogo.html?tipo=saved'],['Preferiti','/preferiti'],['Profilo','/profilo'],['Continua a guardare','/local-video/catalogo.html?tipo=resume']]]
 ]){
  const h=document.createElement('h3');h.textContent=label;dialog.append(h);
  const items=document.createElement('div');dialog.append(items);
  for(const [text,href] of links){
   const a=document.createElement('a');a.textContent=text;a.href=href;items.append(a);
  }
 }
 toggle.onclick=()=>{
  for(const a of dialog.querySelectorAll('a'))a.setAttribute('aria-current',a.pathname===location.pathname?'page':'false');
  dialog.showModal();toggle.setAttribute('aria-expanded','true');
 };
 dialog.querySelector('button').onclick=()=>dialog.close();
 dialog.addEventListener('click',e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close()}});
 dialog.addEventListener('close',()=>{toggle.setAttribute('aria-expanded','false');toggle.focus()});
 const form=document.querySelector('.rc14-section form');
 if(form){
  const stats=document.createElement('div');stats.className='stats19';form.parentNode.append(stats);
  function refresh(){
   const films=JSON.parse(document.querySelector('#data19').textContent);
   const get=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
   const progress=films.filter(f=>get('ga.video.'+f.slug)?.time>=2).sort((a,b)=>get('ga.video.'+b.slug).at-get('ga.video.'+a.slug).at);
   const seen=films.filter(f=>get('ga.done.'+f.slug)).length;
   stats.replaceChildren();
   
   for(const [label,path] of [[Object.keys(favorites).length+' preferiti','/preferiti'],[seen+' di '+films.length+' video visti','/local-video/catalogo.html'],[progress.length+' da riprendere','/local-video/catalogo.html?tipo=resume']]){
    const a=document.createElement('a');a.href=path;a.textContent=label;stats.append(a)
   }
  }
  refresh();window.addEventListener('pageshow',refresh);window.addEventListener('popstate',refresh);
 }
 const browse=document.querySelector('#browseView'),extras=document.querySelector('.rc14-section');
 if(extras)new MutationObserver(()=>{extras.hidden=!['/cinema','/serie-tv','/profilo'].includes(location.pathname)||!$('detailPage').hidden}).observe(browse,{attributes:true,attributeFilter:['hidden']});
})();
