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
// A damaged lock record is not an unprotected profile.
const damaged=Object.freeze({damaged:true});
function rules(id){
 if(id===guest||!available)return null;
 try{
  const raw=db().getItem(access+id);
  if(raw===null)return null;
  const r=JSON.parse(raw);
  if(!r||!/^([a-f0-9]{32})$/.test(r.version)||!/^[a-f0-9]{32}$/.test(r.salt)||
     !/^[a-f0-9]{64}$/.test(r.digest)||![5,15,30,60].includes(r.minutes))return damaged;
  return r
 }catch{return damaged}
}
const canRecover=id=>{
 const r=rules(id)?.recovery;
 return !!r&&/^[a-f0-9]{32}$/.test(r.salt)&&/^[a-f0-9]{64}$/.test(r.digest)
};
const label=id=>{
 if(id===guest)return 'Ospite';
 const n=data(db,prefix(id)+'ga.profile')?.name;
 return typeof n==='string'&&n.trim()?n.trim().slice(0,60):id===main?'Profilo principale':'Profilo locale'
};
const lease=root+'open',timerKey=root+'hold.';
const locked=id=>{
 const r=rules(id);
 if(!r)return false;
 if(r.damaged)return true;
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
function ensureWait(h){
 if(h.until>Date.now())throw Error('Attendi '+Math.ceil((h.until-Date.now())/1000)+' s prima di riprovare.')
}
function cleanCode(code){return code.replace(/[\s-]/g,'').toLowerCase()}
async function check(id,pin,recovering=false){
 const r=rules(id);
 if(!r&&!recovering)return;
 if(typeof pin!=='string'||pin.length>128)throw Error('Credenziale non valida.');
 if(r?.damaged)throw Error('Protezione illeggibile. Puoi ripristinare una copia cifrata in un altro profilo.');
 if(recovering&&!canRecover(id))throw Error('Nessun codice attivo per questo profilo.');
 const source=recovering?r.recovery:r,key=timerKey+id;
 ensureWait(data(db,key,{n:0,until:0}));
 const d=await digest(recovering?'recovery:'+cleanCode(pin):pin,source.salt);
 if(rules(id)?.version!==r.version||!exists(id))throw stale();
 const stored=data(db,key,{n:0,until:0});
 const fresh={n:Number.isInteger(stored.n)&&stored.n>=0?Math.min(10,stored.n):0,until:Number.isFinite(stored.until)?stored.until:0};
 ensureWait(fresh);
 if(d!==source.digest){
  const n=Math.min(10,fresh.n+1),wait=n>=5?Math.min(300,15*2**(n-5)):0;
  db().setItem(key,JSON.stringify({n,until:Date.now()+1000*wait}));
  if(wait)throw Error('Troppi tentativi. Riprova tra '+wait+' s.');
  throw Error(recovering?'Codice non valido per questo profilo.':'PIN errato. Riprova.')
 }
 db().removeItem(key)
}
function validatePin(pin){
 if(!/^[0-9]{6,12}$/.test(pin)||/^(\d)\1+$/.test(pin)||'01234567890123456789'.includes(pin)||'98765432109876543210'.includes(pin))throw Error('Scegli da 6 a 12 cifre, evitando sequenze e ripetizioni.')
}
async function pinRecord(pin,minutes){
 validatePin(pin);
 const salt=hex(random(16)),hash=await digest(pin,salt);
 return {version:hex(random(16)),salt,digest:hash,minutes:[5,15,30,60].includes(minutes)?minutes:15}
}
async function configure(previous,pin,minutes){
 if(!valid()||active===guest||!available)throw Error('Apri un profilo locale.');
 await check(active,previous);
 const record=pin?await pinRecord(pin,minutes):null;
 if(!valid())throw stale();
 if(record)db().setItem(access+active,JSON.stringify(record));
 else db().removeItem(access+active);
 select(active,true)
}
function guardRecovery(){
 if(!valid()||active===guest||!original)throw stale()
}
function rotateRecovery(recovery){
 guardRecovery();
 const record={...rules(active),version:hex(random(16))};
 if(recovery)record.recovery=recovery;
 else delete record.recovery;
 db().setItem(access+active,JSON.stringify(record));
 select(active,true)
}
async function prepareRecovery(pin,open){
 guardRecovery();
 await check(active,pin);
 guardRecovery();
 if(!open())throw stale();
 const code=hex(random(16)),salt=hex(random(16));
 const hash=await digest('recovery:'+code,salt);
 guardRecovery();
 if(!open())throw stale();
 const expires=Date.now()+300000;
 return {code:code.toUpperCase().match(/.{4}/g).join('-'),confirm(last){
  if(!open()||Date.now()>expires)throw Error('Tempo scaduto. Genera un altro codice.');
  if(cleanCode(last)!==code.slice(-4))throw Error('Controlla gli ultimi quattro caratteri.');
  rotateRecovery({salt,digest:hash})
 }}
}
async function revokeRecovery(pin,open){
 guardRecovery();
 await check(active,pin);
 if(!open())throw stale();
 rotateRecovery(null)
}
async function resetPin(id,code,pin,open){
 if(closing||!available||!idOk(id)||!exists(id)||!canRecover(id))throw stale();
 validatePin(pin);
 const prior=rules(id);
 await check(id,code,true);
 const next=await pinRecord(pin,prior.minutes);
 if(closing||!open()||!exists(id)||rules(id)?.version!==prior.version)throw stale();
 // One replacement consumes the recovery record and revokes existing sessions.
 db().setItem(access+id,JSON.stringify(next));
 if(id===active)tab().removeItem(lease)
}
async function restoreProfile(name,values,pin,open){
 if(!valid()||!open())throw stale();
 const record=pin?await pinRecord(pin,15):null;
 if(!valid()||!open())throw stale();
 create(name,values,record)
}
function create(name,values={},record=null){
 name=name.trim().slice(0,60);
 if(closing||startedLocked||!valid())throw stale();
 if(!name||!available)throw Error('Inserisci un nome per il profilo.');
 const list=profiles();
 if(list.length>=6)throw Error('Hai raggiunto il limite di sei profili locali.');
 if(list.some(x=>label(x).toLowerCase()===name.toLowerCase()))throw Error('Questo nome è già in uso.');
 const id=hex(random(12)),base=prefix(id);
 try{
  for(const [k,v] of Object.entries(values))db().setItem(base+k,v);
  const old=data(db,base+'ga.profile');
  db().setItem(base+'ga.profile',JSON.stringify({name,lang:old?.lang==='en'?'en':'it'}));
  if(record)db().setItem(access+id,JSON.stringify(record));
  db().setItem(slot+id,JSON.stringify({at:Date.now()}))
 }catch{
  db().removeItem(access+id);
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
 canRecover,prepareRecovery,revokeRecovery,resetPin,restoreProfile,
 lock,configure,create,removeProfile,protected:id=>!!rules(id),minutes:()=>rules(active)?.minutes||15,
 clearSearch:()=>{window.gaTemp27.removeItem('ga.queries20');window.gaTemp27.removeItem('ga.back19')},
 resetGuest:()=>{if(active===guest){clearGuest();leave();location.reload()}}
});
})();
