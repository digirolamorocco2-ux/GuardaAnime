/* Play124 — rifinitura dei suggerimenti, filtro lingua delle fonti e
   raccomandazioni locali. Non sostituisce Play123: si aggiunge dopo di lui. */
(()=>{
'use strict';
const by=id=>document.getElementById(id);
const lang=document.documentElement.lang||'it';
const hints=by('p123hints'), q=by('p120q'), sources=by('p123sources');
const KEY='play124.lang';
const T={it:{audio:/Audio IT|Italian audio/i,sub:/Sottotitoli IT|Sub IT/i,action:t=>'Cerca «'+t+'» nel catalogo',all:'Tutte'},
         en:{audio:/Italian audio|Audio IT/i,sub:/English subtitles|Sottotitoli EN|Sub EN/i,action:t=>'Search “'+t+'” in the catalogue',all:'All'},
         es:{audio:/Audio IT/i,sub:/Subtítulos EN|Sottotitoli EN|Sub ES/i,action:t=>'Buscar «'+t+'» en el catálogo',all:'Todas'}}[lang]||null;
if(!T)return;

/* --- 1. Suggerimenti: tipo, lingua e ordine per la lingua del visitatore --- */
function metaOf(a){
  const href=a.getAttribute('href')||'';
  const id=(href.match(/#p123-(.+)$/)||[])[1];
  if(id&&sources){
    const art=[...sources.querySelectorAll('article')].find(x=>x.querySelector('[data-p123-id="'+id+'"]'));
    if(art){const m=art.querySelector('.p123meta');if(m)return {kind:'official',text:m.textContent.replace(/\s+/g,' ').trim()}}
  }
  const card=[...document.querySelectorAll('#ga17home .film17 a[href]')].find(x=>x.getAttribute('href')===href);
  if(card){const s=card.querySelector('small');return {kind:'catalog',text:s?s.textContent.trim():''}}
  return {kind:'catalog',text:''};
}
const score=(kind,text)=>{
  let s=kind==='official'?2:0;
  if(T.audio.test(text))s+=4;
  else if(T.sub.test(text))s+=1;
  return s;
};
let quiet=false;
function decorate(){
  if(quiet||!hints||hints.hidden)return;
  const rows=[...hints.children].filter(a=>a.tagName==='A'&&a.dataset.p124Kind!=='action');
  if(!rows.length)return;
  rows.forEach(a=>{
    if(a.dataset.p124Done)return;
    const m=metaOf(a);
    a.dataset.p124Kind=m.kind;a.dataset.p124Score=String(score(m.kind,m.text));
    if(m.text)a.dataset.p124Meta=m.text;
    a.dataset.p124Done='1';
  });
  const sorted=[...rows].sort((a,b)=>Number(b.dataset.p124Score)-Number(a.dataset.p124Score));
  const current=[...hints.children].filter(a=>a.tagName==='A'&&a.dataset.p124Kind!=='action');
  if(!sorted.every((a,i)=>current[i]===a)){
    quiet=true;sorted.forEach(a=>hints.append(a));quiet=false;
  }
  if(!hints.querySelector('[data-p124-kind=action]')){
    const term=q.value.trim();
    if(term.length>1){
      const go=document.createElement('a');
      go.dataset.p124Kind='action';
      go.href='/local-video/catalogo.html?q='+encodeURIComponent(term);
      go.textContent=T.action(term);
      go.id='p124go';
      quiet=true;hints.append(go);quiet=false;
    }
  }
}
if(hints&&q){
  let scheduled=false;
  new MutationObserver(()=>{if(scheduled)return;scheduled=true;requestAnimationFrame(()=>{scheduled=false;decorate()})})
    .observe(hints,{childList:true});
  q.addEventListener('input',()=>{hints.querySelectorAll('[data-p124-kind=action]').forEach(x=>x.remove())});
}

/* --- 2. Filtro lingua delle fonti ufficiali, con memoria locale --- */
const arts=sources?[...sources.querySelectorAll('article')]:[];
const filter=sources?sources.querySelector('.p124filter'):null;
function mark(code){
  if(!filter)return;
  filter.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lang===code)));
}
function apply(code){
  document.documentElement.dataset.p124lang=code;
  mark(code);
}
if(filter){
  let stored=null;try{stored=localStorage.getItem(KEY)}catch{}
  mark(stored||lang);
  filter.addEventListener('click',e=>{
    const b=e.target.closest('button[data-lang]');if(!b)return;
    apply(b.dataset.lang);
    try{localStorage.setItem(KEY,b.dataset.lang)}catch{}
  });
}

/* --- 3. Raccomandazioni locali: generi preferiti dalle schede viste --- */
const rail=by('p124picks');
if(rail){
  let seen=[];try{seen=JSON.parse(localStorage.getItem('play124.seen')||'[]')}catch{}
  const cards=[...document.querySelectorAll('#ga17home .film17')];
  if(seen.length&&cards.length){
    const key=d=>(d.dataset.kind||'')+'|'+(d.querySelector('h3')||{}).textContent;
    const liked=new Set(seen);
    const picks=cards.filter(c=>liked.has(key(c))).slice(0,4);
    if(picks.length>=2){
      const list=rail.querySelector('.p124picksList');
      if(list){list.replaceChildren(...picks.map(c=>c.cloneNode(true)));rail.hidden=false}
    }
  }
  document.addEventListener('click',e=>{
    const card=e.target.closest('#ga17home .film17');if(!card)return;
    const key=(card.dataset.kind||'')+'|'+(card.querySelector('h3')||{}).textContent;
    try{
      const cur=JSON.parse(localStorage.getItem('play124.seen')||'[]').filter(x=>x!==key);
      cur.unshift(key);localStorage.setItem('play124.seen',JSON.stringify(cur.slice(0,20)));
    }catch{}
  },true);
}
})();
