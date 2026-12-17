/* Play97 - nome pubblico "Film e Serie TV" (IT) / "Movies & TV Series" (EN) / "Películas y Series" (ES).
   Solo presentazione: storage, chiavi, route, URL, crediti legali e identificativi tecnici restano invariati.
   La lingua si legge con la stessa regola dello strato i18n (cookie > localStorage > browser), quindi non
   dipende dall'ordine dei defer. */
(()=>{
 'use strict';
 const L=['auto','it','en','es'];
 const ck=k=>{try{return decodeURIComponent((document.cookie.match('(?:^|; )'+k+'=([^;]*)')||[])[1]||'')}catch{return ''}};
 const ls=k=>{try{return localStorage.getItem(k)||''}catch{return ''}};
 const pick=(k,fb)=>{const v=ck(k)||ls(k);return L.includes(v)?v:fb};
 const mode=pick('dr_language_v1',pick('dr-language-mode',pick('play.language.v1','auto')));
 const nav=(navigator.language||'en').slice(0,2).toLowerCase();
 const lang=mode==='auto'?(['it','en','es'].includes(nav)?nav:'en'):mode;
 const NAMES={it:'Film e Serie TV',en:'Movies & TV Series',es:'Películas y Series'};
 const NAME=NAMES[lang]||NAMES.it;
 const HOME={it:'Home',en:'Home',es:'Inicio'}[lang]||'Home';
 window.drBrand97={lang,name:NAME,names:NAMES};
 const old=/\bguarda\s*anime\b(?![.-][\w])/gi;
 const others=Object.values(NAMES).filter(n=>n!==NAME).map(n=>n.replace(/[.*+?^${}()|[\]\\&]/g,'\\$&'));
 const otherRe=others.length?new RegExp(others.join('|'),'g'):null;
 // titolo: "X | Play", "X · Play", "Play · X" (marchio precedente) e il nome IT -> nome nella lingua attiva
 const rename=v=>{
  let s=v.replace(old,NAME).replace(/(\s[|·]\s)Play$/,'$1'+NAME).replace(/^Play(\s·\s)/,NAME+'$1');
  if(otherRe)s=s.replace(otherRe,NAME);
  return s;
 };
 const selector='.brand18,.brand24,.logo28,.mast18 nav>:first-child,.arrival27 b,.cap27,header,footer';
 const notText=/^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|INPUT)$/;
 function syncText(root){
  const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){
   return notText.test(n.parentElement?.tagName||'')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT
  }});
  while(walk.nextNode()){const n=walk.currentNode,v=n.data.replace(old,NAME).replace(otherRe||/$^/,NAME);if(v!==n.data)n.data=v}
 }
 const mark=/^(?:◀|←)?(?:guardaanime|play|filmeserietv|films&tvseries|películasyseriesdetv|movies&tvseries|películasyseries)\.?$/i;
 function wordmark(el){
  const txt=el.textContent.replace(/\s+/g,'').trim();
  if(!mark.test(txt))return;
  const back=/^[◀←]/.test(txt);
  const strong=el.querySelector('strong');
  if(strong){if(strong.textContent!==NAME)strong.textContent=NAME}
  else{const want=(back?'◀ ':'')+NAME;if(el.textContent.trim()!==want)el.textContent=want}
  for(const img of el.querySelectorAll('img[src*="sign.svg"],img[src*="mark.svg"]'))img.remove();
  el.classList.add('drPlayWordmark');
  if(!back){const a=NAME+' · '+HOME;if(el.getAttribute('aria-label')!==a)el.setAttribute('aria-label',a)}
 }
 const tr=x=>{try{return (window.drPlay93&&window.drPlay93.translateText(x))||x}catch{return x}};
 // parte prima del marchio tradotta dallo strato i18n, se nota (es. "Catalogo anime" -> "Anime catalogue")
 const localTitle=v=>{const p=v.split(' | ');return p.length>1&&lang!=='it'?p.map((x,i)=>i<p.length-1?tr(x):x).join(' | '):v};
 function refresh(){
  const title=localTitle(rename(document.title));if(title!==document.title)document.title=title;
  for(const el of document.querySelectorAll('.brand18,.brand24,.logo28,.mast18 nav>:first-child,header>a:first-child,header nav>a:first-child'))wordmark(el);
  for(const el of document.querySelectorAll(selector)){syncText(el);
   for(const a of ['aria-label','title','alt']){const v=el.getAttribute(a);if(v){const r=rename(v);if(r!==v)el.setAttribute(a,r)}}
  }
 }
 let queued=false;
 const schedule=()=>{if(!queued){queued=true;queueMicrotask(()=>{queued=false;refresh()})}};
 function init(){
  refresh();
  new MutationObserver(records=>{
   if(records.some(r=>{
    const e=r.target.nodeType===1?r.target:r.target.parentElement;
    if(e?.closest('title,'+selector))return true;
    return Array.from(r.addedNodes).some(n=>n.nodeType===1&&(n.matches(selector)||n.querySelector(selector)));
   }))schedule();
  }).observe(document.documentElement,{subtree:true,childList:true,characterData:true});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
