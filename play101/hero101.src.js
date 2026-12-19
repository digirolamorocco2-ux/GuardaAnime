/* Play101 - Banner Home dinamico: solo film locali autorizzati (featured101Data, generato al build).
   Novita prima, poi rotazione casuale senza ripetizioni; pausa, frecce, swipe, tastiera, movimento ridotto. */
(()=>{
'use strict';
const spot=document.querySelector('[data-play76-featured]'),raw=document.getElementById('featured101Data');
if(!spot||!raw)return;
let items;try{items=JSON.parse(raw.textContent).filter(x=>x&&/^\/local-video\/[a-z0-9-]+\.html$/.test(x.href)&&/^\/local-video\/[a-z0-9-]+\.(webp|jpg)$/.test(x.poster))}catch{return}
if(items.length<2)return;
const lang=(()=>{const l=(window.drBrand97&&window.drBrand97.lang)||(document.documentElement.lang||'it').slice(0,2);return ['it','en','es'].includes(l)?l:'it'})();
const T={it:{news:'Novit\u00e0',feat:'In evidenza',prev:'Titolo precedente',next:'Titolo successivo',pause:'Metti in pausa la rotazione',play:'Avvia la rotazione',src:'Fonte',meta:'Film sul sito \u00b7 licenza e crediti nella scheda',of:'di',region:'In evidenza'},
 en:{news:'New',feat:'Featured',prev:'Previous title',next:'Next title',pause:'Pause rotation',play:'Start rotation',src:'Source',meta:'On-site film \u00b7 licence and credits on its page',of:'of',region:'Featured'},
 es:{news:'Novedad',feat:'Destacado',prev:'T\u00edtulo anterior',next:'T\u00edtulo siguiente',pause:'Pausar la rotaci\u00f3n',play:'Iniciar la rotaci\u00f3n',src:'Fuente',meta:'Pel\u00edcula en el sitio \u00b7 licencia y cr\u00e9ditos en su ficha',of:'de',region:'Destacado'}}[lang];
const newest=items[0].cycle,isNew=x=>x.cycle>0&&x.cycle>=newest-1;
// ordine: le novit\u00e0 (al massimo 3) e poi un mazzo mescolato; mai lo stesso titolo due volte di fila
const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=crypto.getRandomValues(new Uint32Array(1))[0]%(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};
const head=items.filter(isNew).slice(0,3),rest=shuffle(items.filter(x=>!head.includes(x)));
let order=[...head,...rest],pos=0;
let last='';try{last=sessionStorage.getItem('ga.hero101.last')||''}catch{}
// la scheda scritta nell'HTML resta la prima: al caricamento non cambia titolo né copertina
const watch0=spot.querySelector('#watch18'),m0=watch0&&/^\/local-video\/([a-z0-9-]+)\.html$/.exec(watch0.getAttribute('href')||'');
const start=m0?order.findIndex(x=>x.slug===m0[1]):-1;
if(start>=0)pos=start;else if(order[0].slug===last)pos=1; // senza scheda statica: al ricaricamento non si riparte dallo stesso titolo
const q=s=>spot.querySelector(s),cover=q('#cover18'),copy=q('.copy18');
const motion=matchMedia('(prefers-reduced-motion: reduce)');
function render(i,announce){
 pos=(i+order.length)%order.length;const x=order[pos];
 if(cover&&cover.getAttribute('src')!==x.poster){spot.dataset.coverError='false';spot.classList.remove('arrived27');cover.setAttribute('src',x.poster)}
 const set=(s,v)=>{const e=q(s);if(e)e.textContent=v};
 set('#name18',x.title);set('#meta18',T.meta);set('#story18',x.story[lang]||x.story.it);set('.stamp18',isNew(x)?T.news:T.feat);
 const w=q('#watch18');if(w)w.setAttribute('href',x.href);const c=q('#credits76');if(c)c.setAttribute('href',x.creditHref);
 counter.textContent=`${pos+1} ${T.of} ${order.length}`;
 if(copy)copy.setAttribute('aria-live',announce?'polite':'off');
 try{sessionStorage.setItem('ga.hero101.last',x.slug)}catch{}
 const n=order[(pos+1)%order.length];if(n){const im=new Image();im.decoding='async';im.src=n.poster}
 if(!motion.matches&&copy?.animate){copy.getAnimations?.().forEach(a=>a.cancel());copy.animate([{opacity:.6},{opacity:1}],{duration:220})}
}
const el=(t,a={},txt)=>{const e=document.createElement(t);for(const[k,v]of Object.entries(a))e.setAttribute(k,v);if(txt!=null)e.textContent=txt;return e};
const bar=el('div',{class:'hero101-ctrl',role:'group','aria-label':T.region,'data-play94-skip':''});
const prev=el('button',{type:'button',class:'hero101-btn','aria-label':T.prev},'\u2039'),next=el('button',{type:'button',class:'hero101-btn','aria-label':T.next},'\u203a');
const toggle=el('button',{type:'button',class:'hero101-btn hero101-toggle'}),counter=el('span',{class:'hero101-count','aria-hidden':'true'});
bar.append(prev,toggle,next,counter);spot.append(bar);
for(const e of [prev,toggle,next,counter]){e.style.setProperty('color','#ffffff','important');e.style.setProperty('opacity','1','important')}
spot.setAttribute('aria-roledescription',lang==='it'?'carosello':lang==='es'?'carrusel':'carousel');
// rotazione: 8 s; ferma con movimento ridotto, scheda nascosta, puntatore o focus sul banner; pausa esplicita vince
let userPaused=true,hover=false,focus=false,timer=0;
const running=()=>!userPaused&&!hover&&!focus&&!document.hidden;
const paint=()=>{toggle.textContent=userPaused?'\u25b6':'\u275a\u275a';toggle.setAttribute('aria-label',userPaused?T.play:T.pause);toggle.setAttribute('aria-pressed',String(!userPaused))};
const schedule=()=>{clearTimeout(timer);if(running())timer=setTimeout(()=>{render(pos+1,false);schedule()},8000)};
const go=d=>{render(pos+d,true);schedule()};
prev.addEventListener('click',()=>go(-1));next.addEventListener('click',()=>go(1));
toggle.addEventListener('click',()=>{userPaused=!userPaused;paint();schedule()});
spot.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;schedule()}});
spot.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){hover=false;schedule()}});
spot.addEventListener('focusin',()=>{focus=true;schedule()});
spot.addEventListener('focusout',e=>{if(!spot.contains(e.relatedTarget)){focus=false;schedule()}});
document.addEventListener('visibilitychange',schedule);
motion.addEventListener?.('change',()=>{if(motion.matches){userPaused=true;paint()}schedule()});
bar.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'){e.preventDefault();go(-1)}else if(e.key==='ArrowRight'){e.preventDefault();go(1)}});
// swipe orizzontale (touch e penna), ignorato se il gesto \u00e8 soprattutto verticale
let sx=0,sy=0,tracking=false;
spot.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||e.target.closest('a,button'))return;tracking=true;sx=e.clientX;sy=e.clientY});
spot.addEventListener('pointerup',e=>{if(!tracking)return;tracking=false;const dx=e.clientX-sx,dy=e.clientY-sy;if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy)*1.5)go(dx<0?1:-1)});
spot.addEventListener('pointercancel',()=>{tracking=false});
spot.classList.add('hero101');paint();render(pos,false);schedule();
window.drHero101={order:()=>order.map(x=>x.slug),pos:()=>pos,running,next:()=>go(1),prev:()=>go(-1)};
})();
