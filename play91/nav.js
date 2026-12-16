/* Progressive enhancement: no account, media, storage or route changes. */
(()=>{'use strict';
const labels={it:{anime:'Cerca anime',menu:'Altre sezioni',home:'Home',sections:'Sezioni catalogo',search:'Cerca per titolo o parola chiave'},en:{anime:'Search anime',menu:'More sections',home:'Home',sections:'Catalogue sections',search:'Search by title or keyword'},es:{anime:'Buscar anime',menu:'Más secciones',home:'Inicio',sections:'Secciones del catálogo',search:'Buscar por título o palabra clave'}};
const lang=()=>window.drPreferences58?.actualLanguage(window.drPreferences58.state().language)||document.documentElement.lang||'it';
function init(){
 const t=labels[lang()]||labels.it;
 const nav=document.querySelector('body>header nav');
 if(nav){
  nav.classList.add('play91-nav');
  const brand=nav.querySelector('.brand18,.brand24,.logo28,.drPlayWordmark');
  if(brand)brand.classList.add('play91-brand');
  const list=nav.querySelector('.links18');
  if(list){
   list.classList.add('play91-primary');
   // The existing expanded menu provides direct routes for every secondary item.
   // Preserve the actual legacy controls and listeners (including the legal player action).
   const menu=document.querySelector('#nav19');
   if(menu){
    list.classList.add('play91-condensed');
    for(const a of list.children){
     if(a.matches('.play87-discover,.play89-favourites,a[href="/serie-locali/"]')){a.classList.add('play91-key');continue}
     a.classList.add('play91-secondary')
    }
    // Put the expanded menu immediately below its trigger, before the large feature artwork.
    document.querySelector('.bar18')?.after(menu);
    const refresh=()=>{for(const a of list.children){if(a.matches('.play87-discover,.play89-favourites,a[href="/serie-locali/"]')){a.classList.add('play91-key');a.classList.remove('play91-secondary')}}const q=document.querySelector('#search #q');if(q)q.placeholder=t.anime};
    window.addEventListener('load',refresh,{once:true});refresh();
    const toggle=nav.querySelector('.all19');if(toggle)toggle.setAttribute('aria-label',t.menu);
    const q=document.querySelector('#search #q');if(q)q.placeholder=t.anime;
    // The old arrow shortcut focused the now redundant Home button.
    brand?.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();e.stopImmediatePropagation();list.querySelector('.play87-discover')?.focus()}},true);
   }
  }else{
   // Avoid an ambiguous current link: only the catalog's discovery link is active.
   const path=location.pathname.replace(/\.html$/,'').replace(/\/$/,'');
   // Use the existing settings button and dialog, mounted in the non-home header.
   // Preserve its accessible name, click handler and focus restoration.
   const tidy=()=>{const slot=document.querySelector('.drPrefs58Slot');if(slot&&!nav.contains(slot)){slot.classList.add('play91-prefs');nav.append(slot)}const credit=document.querySelector('.drCredit');if(credit){const dst=document.querySelector('#crediti-play')||document.querySelector('footer')||document.querySelector('main');if(dst&&credit.parentElement!==dst)dst.append(credit)}};
   tidy();window.addEventListener('load',tidy,{once:true});
   if(path==='/local-video/catalogo'){
    const update=()=>{const s=new URLSearchParams(location.search).get('collection')==='saved';for(const [el,active] of [[nav.querySelector('.play87-discover'),!s],[nav.querySelector('.play89-favourites'),s]])if(el){el.toggleAttribute('data-play91-current',active);if(active)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current')}};
    update();
   }
  }
 }
 const sections=document.querySelector('.play91-sections');if(sections)sections.setAttribute('aria-label',t.sections);
 const q=document.querySelector('#play87-q');if(q)q.placeholder=t.search;
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
