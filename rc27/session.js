(()=>{
'use strict';
const root='ga27.',current=root+'tab',guest='guest',main='main',access=root+'access.',slot=root+'slot.';
const random=n=>crypto.getRandomValues(new Uint8Array(n));
const hex=bytes=>Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
const bytes=s=>Uint8Array.from(s.match(/../g)||[],v=>parseInt(v,16));
const idOk=id=>id===main||/^[a-f0-9]{24}$/.test(id);
const db=()=>window.localStorage,tab=()=>window.sessionStorage;
const data=(what,key,fallback=null)=>{try{return JSON.parse(what().getItem(key))??fallback}catch{return fallback}};
const profiles=()=>[main,...Object.keys(db()).filter(x=>x.startsWith(slot)&&idOk(x.slice(slot.length))).map(x=>x.slice(slot.length)).filter(x=>x!==main)];
const exists=id=>id===guest||id===main||idOk(id)&&!!db().getItem(slot+id);
let available=true,active=main;
try{
 const choice=tab().getItem(current);
 if(choice&&exists(choice))active=choice;else if(choice)tab().removeItem(current);
 db().getItem('ga.profile')
}catch{available=false}
const prefix=id=>id===main?'':root+'p.'+id+'.';
const rules=id=>id===guest?null:data(db,access+id);
const label=id=>{
 if(id===guest)return 'Ospite';
 const n=data(db,prefix(id)+'ga.profile')?.name;
 return typeof n==='string'&&n.trim()?n.trim().slice(0,60):id===main?'Profilo principale':'Profilo locale'
};
const lease=root+'open',timerKey=root+'hold.';
const locked=id=>{
 const r=rules(id);
 if(!r)return false;
 const a=data(tab,lease);
 return !a||a.id!==id||r.version!==a.version||!(a.at<=Date.now()+5000&&a.at>Date.now()-r.minutes*60000)
};
let closing=false;
const original=rules(active)?.version;
const stale=()=>new Error('Il profilo è cambiato. Riapri la pagina.');

const startedLocked=locked(active);
if(startedLocked){
 document.documentElement.classList.add('locked27');
 addEventListener('play',e=>e.target.pause(),true);
}
function valid(){
 if(closing||startedLocked)return false;
 if(!available)return false;
 try{return (tab().getItem(current)||main)===active&&exists(active)&&!locked(active)&&rules(active)?.version===original}catch{return false}
}
function scope(session){
 const storage=()=>session||active===guest?tab():db();
 const key=k=>prefix(active)+k;
 return Object.freeze({
  getItem(k){return valid()?storage().getItem(key(k)):null},
  setItem(k,v){if(startedLocked||closing)return;if(!valid())throw Error('Profilo bloccato');storage().setItem(key(k),v)},
  removeItem(k){if(startedLocked||closing)return;if(!valid())throw Error('Profilo bloccato');storage().removeItem(key(k))}
 })
}
window.gaStore27=scope(false);
window.gaTemp27=scope(true);
const clearGuest=()=>{for(const k of Object.keys(tab()))if(k.startsWith(prefix(guest)))tab().removeItem(k)};
function leave(){
 closing=true;
 for(const d of document.querySelectorAll('dialog[open]'))d.close();
 document.documentElement.classList.add('leaving27');
 document.documentElement.classList.add('locked27');
 for(const v of document.querySelectorAll('video,audio'))v.pause();
 try{history.replaceState(null,'',location.pathname+location.search)}catch{}
}
function select(id,grant=false,go=false){
 if(!exists(id)||!grant&&locked(id))throw Error('Sblocca prima il profilo.');
 const r=rules(id);
 if(grant&&r)tab().setItem(lease,JSON.stringify({id,version:r.version,at:Date.now()}));
 else if(id!==active||!r)tab().removeItem(lease);
 if(active===guest&&id!==guest)clearGuest();
 tab().setItem(current,id);
 leave();
 if(go&&!/^\/profilo\/?$/.test(location.pathname))location.replace('/profilo/');else location.reload()
}
function lock(){
 const r=rules(active);if(!r||!valid())return;
 // Rotate every lease for this profile on this origin, including other tabs.
 try{db().setItem(access+active,JSON.stringify({...r,version:hex(random(16))}))}catch{}
 tab().removeItem(lease);leave();location.reload()
}
const material=secret=>crypto.subtle.importKey('raw',new TextEncoder().encode(secret),'PBKDF2',false,['deriveBits','deriveKey']);
async function digest(secret,salt){
 const key=await material(secret);
 return hex(new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',salt:bytes(salt),iterations:600000,hash:'SHA-256'},key,256)))
}
async function check(id,pin){
 const r=rules(id);if(!r)return;
 const key=timerKey+id,h=data(db,key,{n:0,until:0});
 if(h.until>Date.now())throw Error('Attendi '+Math.ceil((h.until-Date.now())/1000)+' s prima di riprovare.');
 const d=await digest(pin,r.salt);
 if(rules(id)?.version!==r.version)throw Error('Protezione cambiata. Riapri la pagina.');
 if(d!==r.digest){
  const fresh=data(db,key,{n:0,until:0});
  const n=Math.min(10,fresh.n+1),wait=n>=5?Math.min(300,15*2**(n-5)):0;
  db().setItem(key,JSON.stringify({n,until:Date.now()+1000*wait}));
  throw Error(wait?'Troppi tentativi. Riprova tra '+wait+' s.':'PIN errato. Riprova.')
 }
 db().removeItem(key)
}
async function configure(previous,pin,minutes){
 if(!valid()||active===guest||!available)throw Error('Apri un profilo locale.');
 await check(active,previous);
 if(pin){
  if(!/^[0-9]{6,12}$/.test(pin)||/^(\d)\1+$/.test(pin)||'01234567890123456789'.includes(pin)||'98765432109876543210'.includes(pin))throw Error('Scegli da 6 a 12 cifre, evitando sequenze e ripetizioni.');
  const salt=hex(random(16)),hash=await digest(pin,salt);
  if(!valid())throw Error('Riapri il profilo e riprova.');
  const version=hex(random(16));
  db().setItem(access+active,JSON.stringify({version,salt,digest:hash,minutes:[5,15,30,60].includes(minutes)?minutes:15}));
 }else if(valid())db().removeItem(access+active);else throw Error('Riapri il profilo.');
 select(active,true)
}
function create(name,values={}){
 name=name.trim().slice(0,60);
 if(closing||(!startedLocked&&!valid()))throw stale();
 if(!name||!available)throw Error('Inserisci un nome per il profilo.');
 const list=profiles();
 if(list.length>=6)throw Error('Hai raggiunto il limite di sei profili locali.');
 if(list.some(x=>label(x).toLowerCase()===name.toLowerCase()))throw Error('Questo nome è già in uso.');
 const id=hex(random(12)),base=prefix(id);
 try{
  for(const [k,v] of Object.entries(values))db().setItem(base+k,v);
  const old=data(db,base+'ga.profile');
  db().setItem(base+'ga.profile',JSON.stringify({name,lang:old?.lang==='en'?'en':'it'}));
  db().setItem(slot+id,JSON.stringify({at:Date.now()}))
 }catch{
  for(const k of Object.keys(db()))if(k.startsWith(base))db().removeItem(k);
  throw Error('Spazio insufficiente per il nuovo profilo.')
 }
 select(id,true,true)
}
function resetCatalog(){
 return new Promise((resolve,reject)=>{
  const request=indexedDB.open('GuardaAnimeCatalog',1);
  request.onupgradeneeded=()=>request.result.createObjectStore('datasets');
  request.onerror=request.onblocked=()=>reject(Error('Chiudi le altre schede del sito e riprova.'));
  request.onsuccess=()=>{
   const conn=request.result;
   try{
    if(!valid()){conn.close();reject(stale());return}
    const tx=conn.transaction('datasets','readwrite');
    tx.objectStore('datasets').delete('catalog.'+active);
    tx.oncomplete=()=>{conn.close();resolve()};
    tx.onabort=tx.onerror=()=>{conn.close();reject(Error('Catalogo in uso. Riprova.'))}
   }catch(e){conn.close();reject(e)}
  }
 })
}
async function removeProfile(name,pin){
 if(!valid()||active===guest||active===main)throw stale();
 if(name!==label(active))throw Error('Scrivi il nome esatto del profilo.');
 await check(active,pin);
 if(!valid())throw stale();
 await resetCatalog();
 if(!valid())throw stale();
 const base=prefix(active);
 for(const storage of [db(),tab()]){
  for(const key of Object.keys(storage))if(key.startsWith(base))storage.removeItem(key)
 }
 db().removeItem(slot+active);
 db().removeItem(access+active);
 db().removeItem(timerKey+active);
 select(guest,true,true)
}
function monitor(){
 if(closing||!available)return;
 if(startedLocked){
  if(!exists(active)||!rules(active)){leave();location.reload()}
  return
 }
 if(!valid()){leave();location.reload()}
}
let last=0;
function touch(){
 if(!original||closing||startedLocked)return;
 if(!valid()){monitor();return}
 if(Date.now()-last<10000)return;
 last=Date.now();
 try{tab().setItem(lease,JSON.stringify({id:active,version:original,at:last}))}catch{monitor()}
}
for(const t of ['pointerdown','keydown','wheel','touchstart'])addEventListener(t,e=>{if(e.isTrusted)touch()},{capture:true,passive:true});
addEventListener('storage',e=>{
 if(e.key===null||e.key===access+active||e.key===slot+active)monitor();
 if(e.key?.startsWith(slot)&&!db().getItem(e.key)){
  const id=e.key.slice(slot.length);
  if(idOk(id)&&id!==main)for(const k of Object.keys(tab()))if(k.startsWith(prefix(id)))tab().removeItem(k)
 }
});
addEventListener('pageshow',e=>{
 if(e.persisted&&(closing||startedLocked||!valid())){location.reload();return}
 monitor()
});
addEventListener('pagehide',()=>{if(original||active!==main)document.documentElement.classList.add('leaving27')});
addEventListener('pageshow',()=>{if(valid())document.documentElement.classList.remove('leaving27')});
document.addEventListener('visibilitychange',monitor);
if(original&&!startedLocked)setInterval(()=>{
 if(!document.hidden&&[...document.querySelectorAll('video')].some(v=>!v.paused&&!v.ended))touch();
 monitor()
},5000);
window.session27=Object.freeze({
 active,available,startedLocked,valid,label,profiles,locked,selectGuest:()=>select(guest,true,true),
 switch:async(id,pin)=>{
  if(closing||!exists(id))throw stale();
  const version=rules(id)?.version;
  await check(id,pin);
  if(closing||version!==rules(id)?.version)throw stale();
  select(id,true,id!==active)
 },
 lock,configure,create,removeProfile,protected:id=>!!rules(id),minutes:()=>rules(active)?.minutes||15,
 clearSearch:()=>{window.gaTemp27.removeItem('ga.queries20');window.gaTemp27.removeItem('ga.back19')},
 resetGuest:()=>{if(active===guest){clearGuest();leave();location.reload()}}
});
})();
