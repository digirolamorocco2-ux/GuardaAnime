/* Presentation only; preserve legacy storage, route names, URLs and legal credits. */
(()=>{
 'use strict';
 const old=/\bguarda\s*anime\b(?![.-][\w])/gi;
 const rename=v=>v.replace(old,'Play');
 const selector='.brand18,.brand24,.logo28,.mast18 nav>:first-child,.arrival27 b,.cap27,header,footer';
 const notText=/^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|INPUT)$/;
 function syncText(root){
   const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){
    return notText.test(n.parentElement?.tagName||'')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT
   }});
   while(walk.nextNode()){const n=walk.currentNode,v=rename(n.data);if(v!==n.data)n.data=v}
 }
 function wordmark(el){
  const txt=el.textContent.replace(/\s+/g,'').trim();
  if(!/^(?:◀|←)?(?:guarda(?:anime)|play)\.?$/i.test(txt))return;
  // Do not replace anchors/buttons themselves or their listeners.
  const strong=el.querySelector('strong');
  if(strong&&strong.textContent!=='Play')strong.textContent='Play';
  else if(!strong&&el.textContent.trim()!=='Play')el.textContent='Play';
  for(const img of el.querySelectorAll('img[src*="sign.svg"],img[src*="mark.svg"]'))img.remove();
  el.classList.add('drPlayWordmark');
  el.setAttribute('aria-label','Play');
 }
 function refresh(){
  const title=rename(document.title);if(title!==document.title)document.title=title;
  for(const el of document.querySelectorAll('.brand18,.brand24,.logo28,.mast18 nav>:first-child,header>a:first-child,header nav>a:first-child')){
   wordmark(el);
  }
  for(const el of document.querySelectorAll(selector)){syncText(el);
   for(const a of ['aria-label','title','alt']){const v=el.getAttribute(a);if(v&&v!==rename(v))el.setAttribute(a,rename(v))}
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
