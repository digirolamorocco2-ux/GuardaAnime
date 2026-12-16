/* Play94 - Castle House icon system. Original monoline SVG icons on a 24 px grid (1.75 stroke,
   round caps). Replaces text glyphs (⚙ ↗ → ‹ › ▶ ☆ ＋ ✦ ◉ ↓) and the bottom-dock icons.
   Read-only: no storage/cookies; language-agnostic; aria labels untouched (icons are aria-hidden). */
(()=>{'use strict';
const P={
 home:'<path d="M4 10.5 12 4l8 6.5V19a1.5 1.5 0 0 1-1.5 1.5H15v-6H9v6H5.5A1.5 1.5 0 0 1 4 19z"/>',
 search:'<circle cx="10.75" cy="10.75" r="6.25"/><path d="m15.5 15.5 5 5"/>',
 video:'<rect x="3" y="5" width="18" height="14" rx="3"/><path class="f" d="M10 9.4v5.2l4.4-2.6z"/>',
 read:'<path d="M12 6.5c-1.8-1.3-4.3-2-7.5-2v13c3.2 0 5.7.7 7.5 2 1.8-1.3 4.3-2 7.5-2v-13c-3.2 0-5.7.7-7.5 2zM12 6.5v13"/>',
 list:'<path d="M9.5 6.5H20M9.5 12H20M9.5 17.5H20"/><circle class="f" cx="5" cy="6.5" r="1.1"/><circle class="f" cx="5" cy="12" r="1.1"/><circle class="f" cx="5" cy="17.5" r="1.1"/>',
 profile:'<circle cx="12" cy="8.5" r="3.75"/><path d="M4.75 20a7.25 7.25 0 0 1 14.5 0"/>',
 settings:'<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
 menu:'<path d="M4 7h16M4 12h16M4 17h16"/>',
 left:'<path d="m14.5 6-6 6 6 6"/>',
 right:'<path d="m9.5 6 6 6-6 6"/>',
 arrow:'<path d="M5 12h14M13.5 6.5 19 12l-5.5 5.5"/>',
 down:'<path d="M12 5v14M6.5 13.5 12 19l5.5-5.5"/>',
 external:'<path d="M14 4.5h5.5V10M19.5 4.5 11 13M18 14v4.5a1 1 0 0 1-1 1H5.5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1H10"/>',
 play:'<path class="f" d="M8 5.6v12.8a.6.6 0 0 0 .9.5l10.3-6.4a.6.6 0 0 0 0-1L8.9 5.1a.6.6 0 0 0-.9.5z"/>',
 star:'<path d="m12 4.5 2.3 4.7 5.2.75-3.75 3.65.9 5.15L12 16.35l-4.65 2.4.9-5.15L4.5 9.95l5.2-.75z"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',
 spark:'<path d="M12 3.5 13.7 9 19 10.5 13.7 12 12 17.5 10.3 12 5 10.5 10.3 9zM18.5 16l.6 1.9 1.9.6-1.9.6-.6 1.9-.6-1.9-1.9-.6 1.9-.6z"/>',
 cast:'<path d="M3.5 17.5a3 3 0 0 1 3 3M3.5 13.5a7 7 0 0 1 7 7M3.5 9.5V7A2 2 0 0 1 5.5 5h13A2 2 0 0 1 20.5 7v10a2 2 0 0 1-2 2H14"/>'
};
const svg=(n,cls)=>'<svg class="ch94i'+(cls?' '+cls:'')+'" data-i="'+n+'" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'+P[n]+'</svg>';
// glifi testuali -> icone (solo dentro controlli)
const G=[['⚙','settings'],['↗','external'],['→','arrow'],['↓','down'],['‹','left'],['›','right'],['▶︎','play'],['▶','play'],['☆','star'],['＋','plus'],['✦','spark'],['◉','cast']];
const RE=new RegExp('('+G.map(g=>g[0].replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','u');
const MAP=new Map(G);
const CTRL='a,button,summary,label,[role=button],[role=tab],option';
const SKIP='script,style,noscript,textarea,input,select,svg,.slides18,[data-play94-skip]';
function glyphs(root){
 const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentElement;if(!p||p.closest(SKIP)||!p.closest(CTRL))return NodeFilter.FILTER_REJECT;return RE.test(n.nodeValue)?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});
 const todo=[];let n;while((n=tw.nextNode()))todo.push(n);
 for(const t of todo){
  const parts=t.nodeValue.split(RE);if(parts.length<2)continue;
  const frag=document.createDocumentFragment();
  for(const part of parts){
   if(!part)continue;
   if(MAP.has(part)){const s=document.createElement('span');s.className='ch94g';s.innerHTML=svg(MAP.get(part));frag.append(s)}
   else frag.append(document.createTextNode(part.replace(/^\s+|\s+$/g,m=>m?' ':'')));
  }
  t.replaceWith(frag);
 }
}
// barra in basso e ricerca: stesso elemento <svg>, contenuto nuovo (nessun cambio di dimensione)
const DOCK=[[/^\/$/,'home'],[/^\/anime/,'search'],[/catalogo/,'video'],[/serie-locali|leggi/,'read'],[/episodi/,'list'],[/profilo/,'profile']];
function icons(root){
 for(const a of root.querySelectorAll?root.querySelectorAll('nav.dock22 a'):[]){
  const href=a.getAttribute('href')||'',hit=DOCK.find(([re])=>re.test(href));const s=a.querySelector('svg');
  if(hit&&s&&s.getAttribute('data-i')!==hit[1]){s.setAttribute('viewBox','0 0 24 24');s.setAttribute('data-i',hit[1]);s.classList.add('ch94i','ch94dock');s.innerHTML=P[hit[1]]}
 }
 for(const s of root.querySelectorAll?root.querySelectorAll('form#search button:not(#clear19) svg'):[]){
  if(s.getAttribute('data-i')!=='search'){s.setAttribute('viewBox','0 0 24 24');s.setAttribute('data-i','search');s.classList.add('ch94i');s.innerHTML=P.search}
 }
 for(const b of document.querySelectorAll('button.next18'))if(!b.querySelector('.ch94next'))b.insertAdjacentHTML('afterbegin','<span class="ch94next" aria-hidden="true"></span>');
 const menu=document.querySelector('button.all19');
 if(menu&&!menu.querySelector('.ch94i')){menu.insertAdjacentHTML('afterbegin',svg('menu'))}
}

// ---- Correttore di contrasto (WCAG AA). Cambia solo il colore del testo: nessun effetto sul layout.
const parse=c=>{const m=/rgba?\(([^)]+)\)/.exec(c);if(!m)return null;const v=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]};
const lum=c=>{const f=x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
const mix=(a,b)=>[a[0]*a[3]+b[0]*(1-a[3]),a[1]*a[3]+b[1]*(1-a[3]),a[2]*a[3]+b[2]*(1-a[3]),1];
const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const MEDIA='img,video,picture,canvas,iframe';
const mediaCache=new WeakMap();
function overMedia(el){const r=el.getBoundingClientRect();const box=el.closest('a,article,li,figure,section,div');if(!box)return false;
 let list=mediaCache.get(box);if(!list){list=[...box.querySelectorAll(MEDIA+',[style*="background-image"]')];mediaCache.set(box,list)}
 for(const m of list){if(m.contains(el))continue;const q=m.getBoundingClientRect();if(q.width&&q.right>r.left&&q.left<r.right&&q.bottom>r.top&&q.top<r.bottom)return true}return false}
function backdrop(el){const layers=[];for(let e=el;e;e=e.parentElement){const s=getComputedStyle(e);if(s.backgroundImage!=='none'||e.matches(MEDIA))return null;const c=parse(s.backgroundColor);if(c&&c[3]>0){layers.push(c);if(c[3]>=1)break}}
 let base=[255,255,255,1];for(const l of layers.reverse())base=mix(l,base);return base}
let ink=null,paper=null;
const tokens=()=>{const s=getComputedStyle(document.documentElement);const t=document.createElement('i');document.body.append(t);
 t.style.color='var(--pe-ink)';ink=parse(getComputedStyle(t).color);t.style.color='var(--pe-page)';paper=parse(getComputedStyle(t).color);t.remove()};
function decide(el){
 if(el.getAnimations&&el.getAnimations().length){pending.add(el);return null}
 if(el.dataset.ch94c||el.closest('[hidden],[aria-hidden=true],script,style,svg,.slides18,video')||el.closest(':disabled'))return null;
 const s=getComputedStyle(el);if(s.display==='none'||s.visibility==='hidden')return null;
 const r=el.getBoundingClientRect();if(r.width<2||r.height<2)return null;
 const bg=backdrop(el);if(!bg||overMedia(el))return null;
 let fg=parse(s.color);if(!fg)return null;const op=+s.opacity;fg=mix([fg[0],fg[1],fg[2],fg[3]*op],bg);
 const px=parseFloat(s.fontSize),need=(px>=24||(+s.fontWeight>=700&&px>=18.66))?3:4.5;
 if(ratio(fg,bg)>=need)return null;
 return [el,ratio(ink,bg)>=ratio(paper,bg)?'var(--pe-ink)':'var(--pe-page)',op<1];
}
const apply=([el,best,op])=>{el.style.setProperty('color',best,'important');if(op)el.style.setProperty('opacity','1','important');el.dataset.ch94c='1'};
const pending=new Set();let idle=0;
const work=deadline=>{idle=0;if(!ink)tokens();const t0=performance.now(),writes=[];for(const el of [...pending]){pending.delete(el);if(el.isConnected){const d=decide(el);if(d)writes.push(d)}if(performance.now()-t0>6||(deadline&&deadline.timeRemaining&&deadline.timeRemaining()<1))break}writes.forEach(apply);if(pending.size)plan()};
let ready=document.readyState==='complete';
const plan=()=>{if(!ready)return;if(!idle)idle=(window.requestIdleCallback||(f=>setTimeout(()=>f(null),32)))(work,{timeout:600})};
function collect(root){if(!root||root.nodeType!==1)return;const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while((n=tw.nextNode())){if(n.nodeValue.trim().length>1&&n.parentElement)pending.add(n.parentElement)}plan()}
function run(root){glyphs(root);icons(document);collect(root.nodeType===1?root:root.parentElement)}
let q=new Set(),f=0;
const flush=()=>{f=0;const s=q;q=new Set();for(const n of s)if(n.isConnected)run(n.nodeType===1?n:n.parentElement||document.body)};
new MutationObserver(ms=>{for(const m of ms){if(m.type==='childList')for(const n of m.addedNodes){if(n.nodeType===1&&n.classList&&(n.classList.contains('ch94g')||n.classList.contains('ch94i')))continue;q.add(n)}else q.add(m.target)}if(q.size&&!f)f=requestAnimationFrame(flush)})
 .observe(document.documentElement,{childList:true,subtree:true,characterData:true});
run(document.body);
// transizioni e correttore solo dopo il caricamento completo (il tema e gia applicato)
const go=()=>setTimeout(()=>{document.documentElement.classList.add('ch94-ready');setTimeout(()=>{ready=true;plan()},300)},50);
if(document.readyState==='complete')go();else addEventListener('load',go,{once:true});
})();
