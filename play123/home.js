/* Play123. The original form#search retains anime search and all its filters.
   Video mode remains a true GET request, including when scripts are unavailable. */
(()=>{
'use strict';
const by=id=>document.getElementById(id), menu=by('p123more'), lang=document.documentElement.lang;
const video=by('p123catalog'), anime=by('p123anime'), mode=by('p123mode'), q=by('p120q'), hints=by('p123hints');
const tr=(it,en,es)=>({it,en,es}[lang]||it);
function closeMenu(focus=false){
  if(!menu.open)return;
  menu.open=false;
  if(focus)menu.querySelector('summary').focus();
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&menu.open){e.preventDefault();closeMenu(true);}
});
document.addEventListener('click',e=>{if(!menu.contains(e.target))closeMenu();});
menu.addEventListener('focusout',e=>{if(e.relatedTarget&&!menu.contains(e.relatedTarget))closeMenu()});
window.addEventListener('pageshow',e=>{if(e.persisted)closeMenu()});
by('p123home').addEventListener('keydown',e=>{
  if(e.key==='ArrowRight'){e.preventDefault();by('p123nav').querySelector('li a').focus()}
});
document.addEventListener('DOMContentLoaded',()=>{
  const dialog=by('drPrefs58');
  const toggle=by('theme');
  toggle.addEventListener('click',e=>{
    const pick=by('drPrefs58')?.querySelector('[name=theme]');
    if(!pick)return;
    e.preventDefault();e.stopImmediatePropagation();
    const dark=document.documentElement.style.colorScheme==='dark';
    pick.value=dark?'classic':'dark';
    pick.dispatchEvent(new Event('change',{bubbles:true}));
    document.body.classList.toggle('dark',!dark);
  },true);
  by('clear19').setAttribute('aria-label',tr('Cancella ricerca','Clear search','Borrar búsqueda'));
  dialog?.addEventListener('close',()=>by('playPrefsOpen').focus({preventScroll:true}));
});
const marked=by('name18'), hero=by('p123hero');
const fitTitle=()=>hero.toggleAttribute('data-long',marked.textContent.length>15);
new MutationObserver(fitTitle).observe(marked,{childList:true,characterData:true,subtree:true});
fitTitle();
const titles=[...document.querySelectorAll('#p123sources [data-p123-id]')].map(a=>({
  title:a.textContent.includes('Raccolta 2')?'Holly e Benji · '+a.innerText.trim():a.innerText.trim(), href:a.getAttribute('href')
}));
const videos=[...document.querySelectorAll('#ga17home .film17 a[href]')].map(a=>({
  title:a.querySelector('h3')?.textContent.trim(),href:a.getAttribute('href')
})).filter(d=>d.title&&/^\/local-video\//.test(d.href));
const rows=[...titles,...videos];
const norm=v=>v.normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase();
let active=-1;
const reset=()=>{
  hints.hidden=true;active=-1;q.setAttribute('aria-expanded','false');
  q.removeAttribute('aria-activedescendant');
};
function suggest(){
  reset();hints.replaceChildren();
  const term=norm(q.value);
  if(term.length<2)return;
  for(const d of rows.filter(d=>norm(d.title).includes(term)).slice(0,6)){
    const a=document.createElement('a');
    a.id='p123suggest'+hints.childElementCount;a.href=d.href;
    a.setAttribute('role','option');a.tabIndex=-1;a.setAttribute('aria-selected','false');
    a.textContent=d.title;hints.append(a);
  }
  if(hints.childElementCount){hints.hidden=false;q.setAttribute('aria-expanded','true')}
}
q.addEventListener('input',suggest);
q.addEventListener('focus',suggest);
q.addEventListener('keydown',e=>{
  if(e.isComposing)return;
  if(e.key==='Escape'||e.key==='Tab'){if(!hints.hidden&&e.key==='Escape')e.preventDefault();reset();return}
  if(hints.hidden)return;
  const list=Array.from(hints.children);
  if(e.key==='Enter'&&active>=0){e.preventDefault();list[active].click();return}
  if(['ArrowDown','ArrowUp'].includes(e.key)){
    e.preventDefault();e.stopPropagation();
    active=active===-1?(e.key==='ArrowUp'?list.length-1:0):(active+(e.key==='ArrowDown'?1:-1)+list.length)%list.length;
    list.forEach((v,i)=>v.setAttribute('aria-selected',String(i===active)));
    q.setAttribute('aria-activedescendant',list[active].id);
    list[active].scrollIntoView({block:'nearest'});
  }
});
document.addEventListener('click',e=>{if(!video.contains(e.target))reset()});
video.addEventListener('focusout',e=>{if(e.relatedTarget&&!video.contains(e.relatedTarget))reset()});
video.addEventListener('submit',e=>{
  const term=norm(q.value);
  const title=titles.find(t=>norm(t.title)===term);
  if(title){e.preventDefault();location.assign(title.href)}
});
function choose(useAnime,focus){
  reset();video.hidden=useAnime;anime.hidden=!useAnime;
  mode.setAttribute('aria-pressed',String(useAnime));
  by('p123opt').textContent=useAnime?'Anime':tr('Video','Videos','Vídeos');
  if(focus)(useAnime?by('q'):q).focus();
}
mode.addEventListener('click',()=>choose(anime.hidden,true));
function route(){
  const home=location.pathname==='/'||location.pathname==='/index.html';
  by('p123home').toggleAttribute('data-home',home);
  if(home)by('p123home').setAttribute('aria-current','page');
  else by('p123home').removeAttribute('aria-current');
  if(/^\/anime\/?$/.test(location.pathname))choose(true,false);
}
window.addEventListener('popstate',route);
document.addEventListener('submit',e=>{if(e.target.id==='search')queueMicrotask(route)});
route();
})();
