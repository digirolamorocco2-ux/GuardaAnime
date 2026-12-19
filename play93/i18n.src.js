/* Play93 - single IT/EN/ES interface layer. Read-only: never writes storage or cookies.
   Language is resolved exactly like preferences58 (cookie || localStorage, auto -> browser),
   and the page reloads on change (existing behaviour), so this applies once plus late DOM. */
(()=>{'use strict';
const D=__DICT__;
const langs=['auto','it','en','es'];
const cookie=k=>{try{return document.cookie.split(';').map(s=>s.trim()).find(s=>s.startsWith(k+'='))?.slice(k.length+1)}catch{return undefined}};
const local=k=>{try{return localStorage.getItem(k)}catch{return null}};
const choose=(k,fb)=>{const v=cookie(k)||local(k);return langs.includes(v)?v:fb};
const mode=choose('dr_language_v1',choose('dr-language-mode',choose('play.language.v1','auto')));
const auto=(navigator.language||'en').slice(0,2).toLowerCase();
const lang=mode==='auto'?(['it','en','es'].includes(auto)?auto:'it'):mode;
document.documentElement.lang=lang;
if(lang==='it')return;
const col=lang==='en'?0:1;
const exact=new Map(Object.entries(D.exact).map(([k,v])=>[k,v[col]]));
const attrExact=new Map(Object.entries(D.attr_exact).map(([k,v])=>[k,v[col]]));
const comp=list=>list.map(([re,en,es])=>[new RegExp(re),col?es:en]);
const pats=comp(D.patterns),attrPats=comp(D.attr_patterns);
const norm=s=>s.replace(/\s+/g,' ').trim();
const viaPats=(s,ps)=>{for(const [re,to] of ps)if(re.test(s))return s.replace(re,to);return null};
// segmenti separati da " · ": traduce ogni parte nota, lascia intatti titoli e numeri
const seg=(s,first)=>{if(!s.includes(' · '))return null;let changed=false;const out=s.split(' · ').map(x=>{const y=first(x);if(y!=null&&y!==x){changed=true;return y}return x});return changed?out.join(' · '):null};
const one=s=>exact.get(s)??attrExact.get(s)??viaPats(s,pats);
function tText(raw){
 const s=norm(raw);if(s.length<2)return null;
 const t=one(s)??seg(s,one);
 if(t==null||t===s)return null;
 const lead=raw.match(/^\s*/)[0],trail=raw.match(/\s*$/)[0];
 return lead+t+trail;
}
function tAttr(v){
 const s=norm(v);if(s.length<2)return null;
 const a=x=>attrExact.get(x)??exact.get(x)??viaPats(x,attrPats)??viaPats(x,pats);
 const t=a(s)??seg(s,a);
 return t!=null&&t!==s?t:null;
}
const ATTRS=['aria-label','placeholder','title'];
const SKIP='script,style,noscript,textarea,code,pre,[translate=no],[data-play93-skip]';
function el(e){
 if(e.closest&&e.closest(SKIP))return;
 for(const a of ATTRS){const v=e.getAttribute&&e.getAttribute(a);if(v){const t=tAttr(v);if(t)e.setAttribute(a,t)}}
 if(e.tagName==='INPUT'&&/^(button|submit|reset)$/i.test(e.type)&&e.value){const t=tText(e.value);if(t)e.value=t}
}
function walk(root){
 if(root.nodeType===3){const p=root.parentElement;if(p&&!p.closest(SKIP)){const t=tText(root.nodeValue);if(t)root.nodeValue=t}return}
 if(root.nodeType!==1&&root.nodeType!==11)return;
 if(root.nodeType===1){if(root.closest(SKIP))return;el(root)}
 const tw=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{acceptNode:n=>n.nodeType===1&&n.matches(SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
 let n;while((n=tw.nextNode())){if(n.nodeType===3){const t=tText(n.nodeValue);if(t)n.nodeValue=t}else el(n)}
}
let queue=new Set(),frame=0;
const flush=()=>{frame=0;const q=queue;queue=new Set();for(const n of q)if(n.isConnected)walk(n)};
const schedule=n=>{queue.add(n);if(!frame)frame=requestAnimationFrame(flush)};
new MutationObserver(ms=>{for(const m of ms){
 if(m.type==='childList')for(const n of m.addedNodes)schedule(n);
 else if(m.type==='characterData')schedule(m.target);
 else if(m.type==='attributes')schedule(m.target);
}}).observe(document.documentElement,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:ATTRS});
walk(document.body||document.documentElement);
const t=tText(document.title);if(t)document.title=t;
window.drPlay93={lang,translateText:tText,translateAttr:tAttr};
})();
