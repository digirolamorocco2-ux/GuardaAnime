/* Play98 - Social privato (solo su questo dispositivo, nel profilo locale attivo).
   Nessun server, nessun account, nessun dato inviato. Usa window.gaStore27 (spazio del profilo + blocco PIN).
   Raccolte condivisibili: il link contiene solo titoli e percorsi del sito, mai nome, bio, voti o note. */
(()=>{
'use strict';
const KEY='ga.social98',VER=1,MAX_LISTS=20,MAX_ITEMS=200,MAX_SHARE=100;
const L=(()=>{const l=(window.drBrand97&&window.drBrand97.lang)||(document.documentElement.lang||'it').slice(0,2);return ['it','en','es'].includes(l)?l:'it'})();
const T={
 it:{rate:'Valuta',addList:'Aggiungi a lista',stars:'Voto',note:'Nota personale (facoltativa)',hasSpoiler:'Contiene spoiler',chooseList:'Lista',newListOpt:'Nuova lista…',added:'Aggiunto alla lista.',rated:'Valutazione salvata.',yourRating:'Il tuo voto',title:'Il tuo spazio personale',priv:'Privato: questi dati restano solo in questo browser, nel profilo attivo. Nessuno li vede e non vengono inviati.',avatar:'Avatar',bio:'Bio',save:'Salva',saved:'Salvato',lists:'Le tue liste',newList:'Nuova lista',name:'Nome della lista',create:'Crea',del:'Elimina',share:'Copia link della raccolta',copied:'Link copiato: contiene solo titoli e indirizzi, non i tuoi dati.',empty:'Nessuna lista. Creane una per raccogliere film e serie.',items:'titoli',item:'titolo',ratings:'Le tue valutazioni',noRatings:'Nessuna valutazione ancora.',spoiler:'Contiene spoiler: mostra la nota',locked:'Profilo bloccato: sbloccalo per modificare.',shared:'Raccolta condivisa',import:'Salva nelle mie liste',imported:'Raccolta salvata nelle tue liste.',invalid:'Questo link di raccolta non è valido.',chars:'caratteri',open:'Apri'},
 en:{rate:'Rate',addList:'Add to list',stars:'Rating',note:'Personal note (optional)',hasSpoiler:'Contains spoilers',chooseList:'List',newListOpt:'New list…',added:'Added to the list.',rated:'Rating saved.',yourRating:'Your rating',title:'Your personal space',priv:'Private: this data stays only in this browser, in the active profile. Nobody sees it and nothing is sent.',avatar:'Avatar',bio:'Bio',save:'Save',saved:'Saved',lists:'Your lists',newList:'New list',name:'List name',create:'Create',del:'Delete',share:'Copy collection link',copied:'Link copied: it contains only titles and addresses, not your data.',empty:'No lists yet. Create one to collect films and series.',items:'titles',item:'title',ratings:'Your ratings',noRatings:'No ratings yet.',spoiler:'Contains spoilers: show note',locked:'Profile locked: unlock it to edit.',shared:'Shared collection',import:'Save to my lists',imported:'Collection saved to your lists.',invalid:'This collection link is not valid.',chars:'characters',open:'Open'},
 es:{rate:'Valorar',addList:'Añadir a lista',stars:'Valoración',note:'Nota personal (opcional)',hasSpoiler:'Contiene spoilers',chooseList:'Lista',newListOpt:'Nueva lista…',added:'Añadido a la lista.',rated:'Valoración guardada.',yourRating:'Tu valoración',title:'Tu espacio personal',priv:'Privado: estos datos se quedan solo en este navegador, en el perfil activo. Nadie los ve y no se envían.',avatar:'Avatar',bio:'Bio',save:'Guardar',saved:'Guardado',lists:'Tus listas',newList:'Nueva lista',name:'Nombre de la lista',create:'Crear',del:'Eliminar',share:'Copiar enlace de la colección',copied:'Enlace copiado: solo contiene títulos y direcciones, no tus datos.',empty:'Aún no hay listas. Crea una para reunir películas y series.',items:'títulos',item:'título',ratings:'Tus valoraciones',noRatings:'Aún no hay valoraciones.',spoiler:'Contiene spoilers: mostrar la nota',locked:'Perfil bloqueado: desbloquéalo para editar.',shared:'Colección compartida',import:'Guardar en mis listas',imported:'Colección guardada en tus listas.',invalid:'Este enlace de colección no es válido.',chars:'caracteres',open:'Abrir'}
}[L];
const AVATARS=['#173f45','#9b2634','#55524b','#1c5f87','#6b4f1d','#3d5a3a','#5b3a6b','#2f2f2f','#8a4b2a','#2d4b73','#6b6b2a','#4b2d2d'];

/* ---- validazione (pura, testata) ---- */
const clip=(s,n)=>typeof s==='string'?s.replace(/[\u0000-\u001f\u007f]/g,' ').trim().slice(0,n):'';
const okPath=p=>typeof p==='string'&&p.length<=300&&/^\/(?!\/)[A-Za-z0-9\-._~\/%?=&#+]*$/.test(p);
const okId=s=>typeof s==='string'&&/^[a-z0-9]{6,24}$/.test(s);
function clean(raw){
 const d={v:VER,profile:{avatar:0,bio:''},lists:[],ratings:{}};
 if(!raw||typeof raw!=='object')return d;
 const a=raw.profile&&Number.isInteger(raw.profile.avatar)?raw.profile.avatar:0;
 d.profile.avatar=a>=0&&a<AVATARS.length?a:0;d.profile.bio=clip(raw.profile&&raw.profile.bio,280);
 for(const l of Array.isArray(raw.lists)?raw.lists.slice(0,MAX_LISTS):[]){
  if(!l||!okId(l.id))continue;
  const items=[];for(const it of Array.isArray(l.items)?l.items.slice(0,MAX_ITEMS):[])if(it&&okPath(it.path)&&clip(it.title,120))items.push({path:it.path,title:clip(it.title,120)});
  d.lists.push({id:l.id,name:clip(l.name,60)||'Lista',items});
 }
 for(const [p,r] of Object.entries(raw.ratings&&typeof raw.ratings==='object'?raw.ratings:{}).slice(0,2000)){
  if(!okPath(p)||!r||!Number.isInteger(r.stars)||r.stars<1||r.stars>5)continue;
  d.ratings[p]={stars:r.stars,title:clip(r.title,120),note:clip(r.note,1000),spoiler:r.spoiler===true,at:Number.isFinite(r.at)?r.at:0};
 }
 return d;
}
const b64e=s=>btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const b64d=s=>new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)));
function encodeShare(list){return b64e(JSON.stringify({n:clip(list.name,60),i:list.items.slice(0,MAX_SHARE).map(x=>[x.path,x.title])}))}
function decodeShare(s){
 try{
  if(typeof s!=='string'||s.length>24000||!/^[A-Za-z0-9_-]+$/.test(s))return null;
  const x=JSON.parse(b64d(s));const items=[];
  for(const it of Array.isArray(x.i)?x.i.slice(0,MAX_SHARE):[])if(Array.isArray(it)&&okPath(it[0])&&clip(it[1],120))items.push({path:it[0],title:clip(it[1],120)});
  const n=clip(x.n,60);return n&&items.length?{name:n,items}:null;
 }catch{return null}
}

/* ---- archivio nel profilo attivo ---- */
const store=()=>window.gaStore27;
const read=()=>{try{return clean(JSON.parse(store().getItem(KEY)||'null'))}catch{return clean(null)}};
const isLocked=()=>!!(window.session27&&(window.session27.startedLocked||(window.session27.valid&&!window.session27.valid())));
const write=d=>{if(isLocked())throw Error('locked');store().setItem(KEY,JSON.stringify(clean(d)))};
const newId=()=>Array.from(crypto.getRandomValues(new Uint8Array(9)),b=>(b%36).toString(36)).join('');
const api={
 read,
 setProfile(p){const d=read();d.profile={...d.profile,...p};write(d)},
 createList(name){const d=read();if(d.lists.length>=MAX_LISTS)throw Error('max');const l={id:newId(),name:clip(name,60)||'Lista',items:[]};d.lists.push(l);write(d);return l.id},
 deleteList(id){const d=read();d.lists=d.lists.filter(l=>l.id!==id);write(d)},
 addToList(id,path,title){const d=read();const l=d.lists.find(x=>x.id===id);if(!l||!okPath(path))return false;if(!l.items.some(x=>x.path===path))l.items.push({path,title:clip(title,120)});write(d);return true},
 rate(path,title,stars,note,spoiler){const d=read();d.ratings[path]={stars,title,note,spoiler:!!spoiler,at:Date.now()};write(d)},
 encodeShare,decodeShare,clean,okPath
};
window.drSocial98=api;

/* ---- interfaccia ---- */
const el=(tag,attrs={},...kids)=>{const e=document.createElement(tag);for(const [k,v] of Object.entries(attrs))k==='text'?e.textContent=v:e.setAttribute(k,v);e.append(...kids);return e};
const say=(box,msg)=>{box.textContent=msg};
function avatar(i,name){const s=el('span',{class:'s98-av','aria-hidden':'true',text:(clip(name,60)[0]||'·').toUpperCase()});s.style.background=AVATARS[i]||AVATARS[0];return s}
function profileName(){try{return JSON.parse(store().getItem('ga.profile')||'{}').name||''}catch{return ''}}

function panel(){
 const d=read(),root=el('section',{class:'s98',id:'social98','aria-labelledby':'s98-h'}),live=el('p',{class:'s98-live',role:'status','aria-live':'polite'});
 const editable=!isLocked()&&(()=>{try{store().setItem(KEY+'.probe','1');store().removeItem(KEY+'.probe');return true}catch{return false}})();
 root.append(el('h2',{id:'s98-h',text:T.title}),el('p',{class:'s98-priv',text:T.priv}));
 if(!editable){root.append(el('p',{text:T.locked}));return root}
 // profilo
 const head=el('div',{class:'s98-head'}),av=avatar(d.profile.avatar,profileName());head.append(av,el('strong',{text:profileName()}));
 const pick=el('fieldset',{class:'s98-pick'},el('legend',{text:T.avatar}));
 AVATARS.forEach((c,i)=>{const b=el('button',{type:'button','aria-label':T.avatar+' '+(i+1),'aria-pressed':String(i===d.profile.avatar)});b.style.background=c;
  b.addEventListener('click',()=>{api.setProfile({avatar:i});av.style.background=c;for(const x of pick.querySelectorAll('button'))x.setAttribute('aria-pressed',String(x===b));say(live,T.saved)});pick.append(b)});
 const bio=el('textarea',{id:'s98-bio',maxlength:'280',rows:'3'});bio.value=d.profile.bio;
 const count=el('small',{text:`${bio.value.length}/280 ${T.chars}`});bio.addEventListener('input',()=>{count.textContent=`${bio.value.length}/280 ${T.chars}`});
 const saveBio=el('button',{type:'button',class:'s98-btn',text:T.save});saveBio.addEventListener('click',()=>{api.setProfile({bio:bio.value});say(live,T.saved)});
 root.append(head,pick,el('label',{for:'s98-bio',text:T.bio}),bio,count,saveBio);
 // liste
 const lists=el('div',{class:'s98-lists'});
 const draw=()=>{lists.replaceChildren();const cur=read();
  if(!cur.lists.length)lists.append(el('p',{text:T.empty}));
  for(const l of cur.lists){
   const card=el('article',{class:'s98-card'}),h=el('h4',{text:l.name}),meta=el('p',{class:'s98-meta',text:`${l.items.length} ${l.items.length===1?T.item:T.items}`});
   const ul=el('ul');for(const it of l.items.slice(0,8))ul.append(el('li',{},el('a',{href:it.path,text:it.title})));
   const share=el('button',{type:'button',class:'s98-btn',text:T.share});share.disabled=!l.items.length;
   share.addEventListener('click',async()=>{const url=location.origin+'/play98/raccolta/#d='+encodeShare(l);try{await navigator.clipboard.writeText(url)}catch{prompt(T.share,url)}say(live,T.copied)});
   const del=el('button',{type:'button',class:'s98-btn s98-ghost',text:T.del});del.addEventListener('click',()=>{api.deleteList(l.id);draw()});
   card.append(h,meta,ul,el('div',{class:'s98-row'},share,del));lists.append(card)}
 };
 const nm=el('input',{id:'s98-new',maxlength:'60',autocomplete:'off'}),mk=el('button',{type:'button',class:'s98-btn',text:T.create});
 mk.addEventListener('click',()=>{if(!nm.value.trim())return nm.focus();api.createList(nm.value);nm.value='';draw();say(live,T.saved)});
 root.append(el('h3',{text:T.lists}),el('div',{class:'s98-row'},el('label',{for:'s98-new',text:T.name}),nm,mk),lists);draw();
 // valutazioni
 const r=Object.entries(read().ratings).sort((a,b)=>b[1].at-a[1].at);
 root.append(el('h3',{text:T.ratings}));
 if(!r.length)root.append(el('p',{text:T.noRatings}));
 for(const [p,x] of r.slice(0,50)){
  const card=el('article',{class:'s98-card'},el('h4',{},el('a',{href:p,text:x.title||p})),el('p',{class:'s98-stars','aria-label':x.stars+'/5',text:'★'.repeat(x.stars)+'☆'.repeat(5-x.stars)}));
  if(x.note){if(x.spoiler){const det=el('details',{},el('summary',{text:T.spoiler}),el('p',{text:x.note}));card.append(det)}else card.append(el('p',{text:x.note}))}
  root.append(card)}
 root.append(live);return root;
}
function sharedPage(mount){
 const data=decodeShare((location.hash.match(/^#d=([A-Za-z0-9_-]+)$/)||[])[1]);
 const box=el('section',{class:'s98'}),live=el('p',{class:'s98-live',role:'status','aria-live':'polite'});
 if(!data){box.append(el('h1',{text:T.shared}),el('p',{text:T.invalid}));mount.append(box);return}
 const ul=el('ul');for(const it of data.items)ul.append(el('li',{},el('a',{href:it.path,text:it.title})));
 const imp=el('button',{type:'button',class:'s98-btn',text:T.import});
 imp.addEventListener('click',()=>{try{const id=api.createList(data.name);for(const it of data.items)api.addToList(id,it.path,it.title);say(live,T.imported);imp.disabled=true}catch{say(live,T.locked)}});
 box.append(el('p',{class:'s98-kicker',text:T.shared}),el('h1',{text:data.name}),el('p',{class:'s98-meta',text:`${data.items.length} ${data.items.length===1?T.item:T.items}`}),ul,imp,live);mount.append(box);
}

const TITLE_PAGE=/^\/(?:local-video\/[a-z0-9-]+(?:\.html)?|anime\/[^/]+)\/?$/;
function titleBar(){
 const h1=document.querySelector('main h1, h1');if(!h1||document.getElementById('s98-bar'))return;
 const path=location.pathname.replace(/\/$/,''),title=clip(h1.textContent,120);if(!okPath(path)||!title)return;
 const bar=el('div',{class:'s98-bar',id:'s98-bar'}),live=el('span',{class:'s98-live',role:'status','aria-live':'polite'});
 const rateB=el('button',{type:'button',class:'s98-chip','aria-expanded':'false','aria-controls':'s98-rate'}),listB=el('button',{type:'button',class:'s98-chip','aria-expanded':'false','aria-controls':'s98-addlist'});
 const mine=()=>read().ratings[path];
 const label=()=>{const r=mine();rateB.textContent=r?`★ ${T.yourRating}: ${r.stars}/5`:`☆ ${T.rate}`};label();listB.textContent='＋ '+T.addList;
 const locked=isLocked();if(locked){rateB.disabled=listB.disabled=true;live.textContent=T.locked}
 // pannello voto
 const rate=el('form',{class:'s98-pop',id:'s98-rate',hidden:''}),fs=el('fieldset',{class:'s98-stars-in'},el('legend',{text:T.stars}));
 for(let i=1;i<=5;i++){const id='s98-s'+i,inp=el('input',{type:'radio',name:'s98stars',id,value:String(i)});if(mine()?.stars===i)inp.checked=true;fs.append(inp,el('label',{for:id,'aria-label':i+'/5',text:'★'.repeat(i)}))}
 const note=el('textarea',{id:'s98-note',maxlength:'1000',rows:'3'});note.value=mine()?.note||'';
 const sp=el('input',{type:'checkbox',id:'s98-sp'});sp.checked=!!mine()?.spoiler;
 rate.append(fs,el('label',{for:'s98-note',text:T.note}),note,el('label',{class:'s98-check'},sp,document.createTextNode(' '+T.hasSpoiler)),el('button',{type:'submit',class:'s98-btn',text:T.save}));
 rate.addEventListener('submit',e=>{e.preventDefault();const v=Number((rate.querySelector('input[name=s98stars]:checked')||{}).value);if(!(v>=1&&v<=5))return fs.querySelector('input').focus();
  try{api.rate(path,title,v,clip(note.value,1000),sp.checked);label();say(live,T.rated);toggle(rateB,rate,false)}catch{say(live,T.locked)}});
 // pannello lista
 const add=el('form',{class:'s98-pop',id:'s98-addlist',hidden:''}),sel=el('select',{id:'s98-sel'}),nn=el('input',{id:'s98-nn',maxlength:'60',placeholder:T.name,autocomplete:'off'});
 const fill=()=>{sel.replaceChildren();for(const l of read().lists)sel.append(el('option',{value:l.id,text:l.name}));sel.append(el('option',{value:'',text:T.newListOpt}));nn.hidden=!!sel.value};
 sel.addEventListener('change',()=>{nn.hidden=!!sel.value;if(!sel.value)nn.focus()});
 add.append(el('label',{for:'s98-sel',text:T.chooseList}),sel,nn,el('button',{type:'submit',class:'s98-btn',text:T.addList}));
 add.addEventListener('submit',e=>{e.preventDefault();try{let id=sel.value;if(!id){if(!nn.value.trim())return nn.focus();id=api.createList(nn.value)}api.addToList(id,path,title);say(live,T.added);toggle(listB,add,false)}catch{say(live,T.locked)}});
 const paint=(b,on)=>{const v=on?['var(--pe-action,#173f45)','var(--pe-on,#fffaf0)','var(--pe-action,#173f45)']:['var(--pe-control,#fff)','var(--pe-ink,#242424)','var(--pe-line,#78776b)'];b.style.setProperty('background',v[0],'important');b.style.setProperty('color',v[1],'important');b.style.setProperty('border-color',v[2],'important')};
 paint(rateB,false);paint(listB,false);
 const toggle=(b,pop,open)=>{b.setAttribute('aria-expanded',String(open));b.classList.toggle('s98-on',open);paint(b,open);pop.hidden=!open;if(open){if(pop===add)fill();(pop.querySelector('input,select')||pop).focus()}};
 rateB.addEventListener('click',()=>{toggle(listB,add,false);toggle(rateB,rate,rate.hidden)});
 listB.addEventListener('click',()=>{toggle(rateB,rate,false);toggle(listB,add,add.hidden)});
 bar.append(rateB,listB,live);h1.after(bar,rate,add);
}
function init(){
 if(!window.gaStore27)return;
 const shared=document.getElementById('social98-shared');
 if(shared){const draw=()=>{shared.replaceChildren();sharedPage(shared)};draw();addEventListener('hashchange',draw);return}
 if(TITLE_PAGE.test(location.pathname))return titleBar();
 if(!/^\/profilo\/?$/.test(location.pathname)||document.getElementById('social98'))return;
 const main=document.querySelector('main')||document.body;main.append(panel());
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
