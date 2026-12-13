(()=>{
'use strict';
const S=window.session27,$=s=>document.querySelector(s),el=(tag,text,cls)=>{
 const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n
};
if(!S)return;
const me=S.active,guest=me==='guest',pinOn=S.protected(me);
const read=k=>{try{return JSON.parse(gaStore27.getItem(k))}catch{return null}};
function button(label,fn,cls=''){
 const b=el('button',label,'b27 '+cls);b.type='button';b.onclick=fn;return b
}
function link(text,url,cls=''){
 const a=el('a',text,'b27 '+cls);a.href=url;return a
}
const desc=text=>el('p',text,'note27');
function pane(title,gate=false){
 const wrap=el(gate?'main':'dialog',null,gate?'gate27':'modal27');
 const panel=el('section',null,'box27'),caption=el('div','GUARDAANIME   /   SPAZIO PERSONALE','cap27');
 panel.append(caption,el('h2',title));
 wrap.append(panel);document.body.append(wrap);
 if(!gate){
  const close=button('×',()=>wrap.close(),'close27');close.setAttribute('aria-label','Chiudi');
  panel.append(close);wrap.setAttribute('aria-label',title);wrap.onclose=()=>wrap.remove();wrap.showModal()
 }
 const error=el('output',null,'error27');error.setAttribute('role','alert');panel.append(error);
 const add=(...nodes)=>error.before(...nodes);
 function form(text,action){
  const f=el('form',null,'form27'),send=el('button',text,'b27 primary27');
  f.autocomplete='off';f.append(send);add(f);
  f.onsubmit=async e=>{
   e.preventDefault();if(send.disabled)return;
   send.disabled=true;error.textContent='';
   try{await action(f)}catch(err){error.textContent=err instanceof DOMException?'Operazione non riuscita. Controlla lo spazio disponibile e i permessi del browser.':err.message}
   finally{send.disabled=false;if(error.textContent)error.scrollIntoView({block:'nearest'})}
  };
  return (...nodes)=>send.before(...nodes)
 }
 return {wrap,add,form,error}
}
function field(name,type='text',pin=false){
 const label=el('label',name,'label27'),i=el('input');i.type=type;i.required=true;i.autocomplete='off';
 if(pin){i.inputMode='numeric';i.maxLength=12;i.pattern='[0-9]{6,12}';i.title='Da 6 a 12 cifre'}
 else if(type==='text')i.maxLength=60;
 const line=el('span',null,'input27');line.append(i);label.append(line);
 if(type==='password'){
  const toggle=button('Mostra',()=>{i.type=i.type==='password'?'text':'password';toggle.textContent=i.type==='password'?'Mostra':'Nascondi'});
  line.append(toggle)
 }
 return [label,i]
}
function newProfile(){
 const d=pane('Crea un profilo'),[l,i]=field('Nome del profilo');
 d.add(desc('Lista, progressi e preferenze separati su questo browser. Puoi attivare il PIN dal nuovo profilo.'));
 d.form('Crea e apri',()=>S.create(i.value))(l);i.focus()
}
function recoveryPane(title){
 const d=pane(title),wrap=d.wrap;
 const open=()=>wrap.open&&wrap.isConnected;
 const close=()=>{if(open())wrap.close()};
 const timer=setTimeout(close,300000);
 const hide=()=>{if(document.hidden)close()};
 addEventListener('pagehide',close);
 document.addEventListener('visibilitychange',hide);
 wrap.addEventListener('close',()=>{
  clearTimeout(timer);
  removeEventListener('pagehide',close);
  document.removeEventListener('visibilitychange',hide);
  wrap.replaceChildren()
 },{once:true});
 return {...d,open}
}
function manageCode(revoke=false){
 const active=S.canRecover(me);
 const d=recoveryPane(revoke?'Disattiva il codice':active?'Sostituisci il codice':'Codice di recupero');
 const [l,pin]=field('PIN attuale','password',true);
 d.add(desc(revoke?'Dopo la conferma il codice non funzionerà più. Il PIN resterà attivo.':
  'Il codice ti permetterà di scegliere un nuovo PIN in questo browser. Chi lo possiede può accedere al profilo. Tienilo al sicuro, separato dal dispositivo.'));
 d.form(revoke?'Conferma disattivazione':'Genera codice',async f=>{
  const value=pin.value;pin.value='';
  if(revoke)return S.revokeRecovery(value,d.open);
  const draft=await S.prepareRecovery(value,d.open);
  if(!d.open())return;
  f.remove();
  const code=el('code',draft.code,'recoveryCode41');
  code.setAttribute('translate','no');
  const [lastL,last]=field('Ultimi 4 caratteri del codice');
  last.maxLength=4;last.minLength=4;last.autocapitalize='characters';last.spellcheck=false;
  d.add(code,desc('Annotalo ora. Questa finestra si chiude dopo 5 minuti o se cambi scheda. '+(active?'Il vecchio codice resta valido fino alla conferma.':'Conferma per attivarlo.')));
  d.form('Ho salvato il codice · Attiva',()=>draft.confirm(last.value))(lastL);
  d.wrap.scrollTop=0
 })(l);pin.focus()
}
function forgot(id,done){
 const d=recoveryPane('PIN dimenticato?');
 d.add(desc('Profilo · '+S.label(id)));
 if(S.canRecover(id)){
  const [cl,code]=field('Codice di recupero','password');
  code.maxLength=64;code.spellcheck=false;code.autocapitalize='off';
  const [nl,next]=field('Nuovo PIN · da 6 a 12 cifre','password',true),[rl,repeat]=field('Ripeti il nuovo PIN','password',true);
  d.add(desc('Puoi inserire il codice con o senza trattini. Il cambio del PIN consuma il codice e blocca le altre schede del profilo.'));
  d.form('Reimposta PIN',async()=>{
   if(next.value!==repeat.value)throw Error('I PIN non coincidono.');
   await S.resetPin(id,code.value,next.value,d.open);
   d.wrap.close();done()
  })(cl,nl,rl);
 }else d.add(desc('Per questo profilo non è stato attivato un codice. Il profilo è locale e non ha un indirizzo email associato.'));
 d.add(desc('Hai una copia .ga27 e la sua frase segreta? In modalità Ospite apri Backup e ripristino per creare un profilo separato. Senza codice o copia non è possibile recuperare i dati da qui.'));
 if(!guest)d.add(button('Vai a Ospite',S.selectGuest,'alt27'))
}
function choose(gate=false){
 const d=pane(gate?'Profilo bloccato':'Chi guarda?',gate);
 d.add(desc('I nomi dei profili sono visibili su questo browser. Il PIN si applica al singolo profilo.'));
 const list=el('div',null,'list27');d.add(list);
 const [l,i]=field('PIN del profilo','password',true);
 let target=me;
 const send=d.form('Apri profilo',async()=>{
  try{await S.switch(target,i.value)}catch(e){i.value='';i.focus();throw e}
 });
 send(l);
 const f=l.closest('form');f.hidden=!gate;i.autofocus=gate;
 const note=desc('');note.setAttribute('role','status');
 const help=/^\/profilo\/?$/.test(location.pathname)?button('PIN dimenticato?',()=>forgot(target,()=>{
  i.value='';d.error.textContent='';
  note.textContent='PIN aggiornato. Inseriscilo per accedere, poi attiva un nuovo codice in Accesso e privacy.';
  i.focus()
 })):link('PIN dimenticato?','/profilo/#recupero');
 help.hidden=!gate;d.add(help,note);
 for(const id of S.profiles()){
  const b=button('',async()=>{
   if(id===me&&!gate){d.wrap.close();return}
   if(!S.protected(id)){try{await S.switch(id)}catch(e){d.error.textContent=e.message}return}
   target=id;f.hidden=help.hidden=false;note.textContent='';i.value='';d.error.textContent='';
   for(const node of list.children)node.setAttribute('aria-pressed',String(node===b));i.focus()
  });
  b.append(el('strong',S.label(id)),el('small',id===me&&!gate?'Attivo':S.protected(id)?'PIN':'Apri'));
  b.setAttribute('aria-pressed',String(id===me));list.append(b)
 }
 if(!guest)d.add(button('Entra come ospite',S.selectGuest,'alt27'));
 if(guest)d.add(desc('Passando a un altro profilo elimini i dati di questa sessione ospite.'));
 if(!gate&&S.profiles().length<6)d.add(button('＋ Crea profilo',newProfile));
 if(gate&&location.hash==='#recupero'&&help.tagName==='BUTTON')help.click()
}
if(S.startedLocked){
 document.title='GuardaAnime · Profilo bloccato';
 document.querySelectorAll('dialog[open]').forEach(x=>x.close());
 document.querySelectorAll('body>*').forEach(x=>x.inert=true);
 choose(true);return
}
function security(remove=false){
 const d=pane(remove?'Rimuovi il PIN':pinOn?'Modifica il PIN':'Proteggi il profilo');
 d.add(desc('Il PIN blocca la schermata dopo l’inattività. I dati restano leggibili da chi controlla il browser. Per una copia protetta usa il backup cifrato.'));
 const [oldL,old]=field('PIN attuale','password',true),[newL,next]=field('Nuovo PIN · da 6 a 12 cifre','password',true),[againL,again]=field('Ripeti il PIN','password',true);
 const time=el('label','Blocca dopo','label27'),select=el('select');
 for(const n of [5,15,30,60])select.add(new Option(n+' minuti',n));select.value=S.minutes();time.append(select);
 const insert=d.form(remove?'Conferma rimozione':'Salva PIN',async()=>{
  if(!remove&&next.value!==again.value)throw Error('I PIN non coincidono.');
  await S.configure(old.value,remove?'':next.value,Number(select.value))
 });
 if(pinOn)insert(oldL);
 if(!remove)insert(newL,againL,time,desc('Dopo il salvataggio attiva un codice di recupero. Cambiare o rimuovere il PIN annulla il codice precedente.'));
 if(pinOn&&!remove)d.add(button('Rimuovi PIN',()=>{d.wrap.close();security(true)},'danger27'));
 (pinOn?old:next).focus()
}
const profile=$('.profile19'),quick=$('.avatar19');
if(quick){
 quick.title=S.label(me);if(guest)quick.textContent='O';
 if(pinOn)quick.after(button('Blocca',S.lock,'lock27'))
}
if(pinOn){
 const action=$('.lock27')||button('Blocca',S.lock,'lock27');
 action.title='Blocca il profilo in tutte le schede';
 if(!quick)($('header nav')||$('header')||document.body).append(action)
}
if(guest){
 const upload=$('#dbImport');
 if(upload)upload.closest('label').hidden=true;
 if($('#dbClear'))$('#dbClear').hidden=true
}
if(!profile)return;
if($('#dbStatus'))$('#dbStatus').closest('section').hidden=true;
if($('#dbClear'))$('#dbClear').parentElement.hidden=true;
if(!S.available){
 profile.prepend(desc('Archiviazione disattivata. Per usare i profili, consenti a questo sito di salvare dati nel browser.'));return
}
const films=JSON.parse($('#data19').textContent),series=JSON.parse($('#seriesData20').textContent);
const intro=profile.querySelector('.intro19'),settings=profile.querySelector('.settings19');
const row=(...nodes)=>{const a=el('div',null,'row27');a.append(...nodes);return a};
const caption=intro.querySelector('span');
caption.textContent=guest?'SESSIONE OSPITE':pinOn?'PROFILO LOCALE  ·  PIN ATTIVO':'PROFILO LOCALE';
if(guest)intro.querySelector('h1').textContent='Ospite';
const tools=row(button(guest?'Esci da Ospite':'Cambia profilo',()=>choose(),'primary27'));
if(pinOn)tools.append(button('Blocca profilo',S.lock,'introLock41'));
if(guest)tools.append(button('Azzera sessione',S.resetGuest));
else {
 if(S.profiles().length<6)tools.append(button('＋ Crea profilo',newProfile));
 tools.append(button('Ospite',S.selectGuest));
}
intro.append(tools);
const shortcuts=el('nav',null,'quick27');
shortcuts.setAttribute('aria-label','Sezioni del profilo');
for(const [title,selector] of [['Privacy','.private27'],['Aspetto','.settings19'],['Backup','.backup27']]){
 const a=el('a',title);a.href='#'+selector.slice(1);
 a.onclick=e=>{e.preventDefault();const node=profile.querySelector(selector);if(!node)return;node.tabIndex=-1;node.focus({preventScroll:true});node.scrollIntoView({block:'start'})};
 shortcuts.append(a)
}
intro.after(shortcuts);
const privatePanel=el('section',null,'private27');
privatePanel.append(el('div',guest?'SOLO IN QUESTA SCHEDA':'SU QUESTO BROWSER','cap27'),el('h2',guest?'Visita temporanea':'Accesso e privacy'));
if(guest)privatePanel.append(desc('Quando esci da Ospite, lista, ricerche e progressi della sessione vengono eliminati. La cronologia del browser rimane.'));
else {
 privatePanel.append(desc(pinOn?'Blocco attivo dopo '+S.minutes()+' minuti di inattività.':'Aggiungi un PIN per tenere riservate le tue scelte su un dispositivo condiviso.'),row(button(pinOn?'Modifica PIN':'Attiva PIN',()=>security(),'alt27'),...(pinOn?[button('Blocca ora',S.lock)]:[])));
}
const clear=button('Cancella ricerche',()=>{S.clearSearch();clear.textContent='Ricerche cancellate';clear.disabled=true});
const spoiler=el('label',null,'check27'),hide=el('input');hide.type='checkbox';hide.checked=!!read('ga.hideTitles20');
hide.onchange=()=>{try{gaStore27.setItem('ga.hideTitles20',JSON.stringify(hide.checked))}catch{hide.checked=!hide.checked;clear.textContent='Spazio insufficiente'}};
spoiler.append(hide,'Nascondi i titoli degli episodi nelle guide');
privatePanel.append(desc('I profili sono locali: il PIN non cifra i dati del browser. Usa il backup cifrato per trasferire i tuoi dati.'),spoiler,clear,desc('Rimuove le ricerche recenti di questa scheda. La cronologia del browser resta invariata.'));
if(pinOn){
 const active=S.canRecover(me);
 const block=el('section',null,'recovery41');
 block.append(el('h3','Recupero del profilo'),el('strong',active?'Codice monouso attivo':'Codice non attivato'),
  desc('Serve per cambiare un PIN dimenticato sullo stesso browser. Se cancelli i dati del sito o cambi dispositivo, serve un backup cifrato.'),
  row(button(active?'Sostituisci codice':'Crea codice di recupero',()=>manageCode(),'alt27'),...(active?[button('Disattiva codice',()=>manageCode(true),'danger27')]:[])));
 privatePanel.append(block)
}
if(pinOn)privatePanel.append(desc('“Blocca” protegge questo profilo in tutte le schede aperte del browser. Il timer automatico vale per la singola scheda.'));
if(me!=='main'&&!guest){
 const manage=el('details',null,'manage27');
 manage.append(el('summary','Gestisci profilo'),desc('Prima di eliminare questo profilo puoi salvare una copia cifrata.'),button('Elimina profilo',()=>{
  const d=pane('Elimina questo profilo?');
  d.add(desc('Perderai i preferiti, le impostazioni, i progressi e il catalogo importato di '+S.label(me)+'. Gli altri profili resteranno intatti. Dopo la conferma entrerai come ospite.'));
  const [nameL,name]=field('Riscrivi il nome esatto · '+S.label(me)),[pinL,pin]=field('PIN del profilo','password',true);
  const fields=d.form('Elimina definitivamente',()=>S.removeProfile(name.value,pin.value));fields(nameL);if(pinOn)fields(pinL);
  d.wrap.querySelector('form button[type=submit],form>.primary27').className='b27 danger27';name.focus()
 },'danger27'));
 privatePanel.append(manage)
}
settings.before(privatePanel);
settings.querySelectorAll(':scope>p').forEach(x=>x.remove());
settings.querySelector('h2').textContent='Personalizza';
const form=settings.querySelector('form');
form.elements.name.setAttribute('autocomplete','off');
form.elements.name.addEventListener('input',()=>form.elements.name.setCustomValidity(''));
form.addEventListener('submit',e=>{
 const name=form.elements.name.value.trim();
 if(S.profiles().some(id=>id!==me&&S.label(id).toLowerCase()===name.toLowerCase())){
  e.preventDefault();e.stopImmediatePropagation();form.elements.name.setCustomValidity('Nome già in uso su questo browser.');form.reportValidity()
 }else form.elements.name.value=name
},true);
if(guest){
 form.elements.name.closest('label').hidden=true;
 form.elements.name.value='Ospite'
}
const backups=el('section',null,'backup27');
backups.append(el('div','TRASFERISCI I TUOI DATI','cap27'),el('h2','Backup e ripristino'));
if(!guest){
 backups.append(desc('Proteggi lista, preferenze e progressi con una frase segreta. Per ripristinarli verrà creato un profilo separato. PIN, codice di recupero, ricerche e cataloghi importati sono esclusi.'),row(button('Backup cifrato',()=>backup(false),'primary27'),button('Ripristina copia',()=>backup(true))));
}
if(guest)backups.append(desc('Ripristina una copia .ga27 in un nuovo profilo. I profili esistenti restano invariati. Passando al nuovo profilo perderai i dati temporanei di Ospite.'),button('Ripristina copia',()=>backup(true),'alt27'));
backups.append(desc('Formato JSON in chiaro · Chi ha il file può leggerlo. L’importazione unisce soltanto i progressi mancanti.'));
while(form.nextElementSibling)backups.append(form.nextElementSibling);
profile.append(backups);
const languages=['it','en','de','fr','es','pt'];
const pages=BOOKS27;
function portable(get){
 const values={},put=(key,v)=>{values[key]=JSON.stringify(v)},num=(n,max)=>Number.isInteger(n)&&n>=1&&n<=max;
 const p=get('ga.profile');
 put('ga.profile',{name:typeof p?.name==='string'?p.name.trim().slice(0,60):'',lang:p?.lang==='en'?'en':'it'});
 for(const [k,allowed] of Object.entries({'ga.lang21':[...languages,'off'],'ga.size21':['normal','large','xl'],'ga.mood27':['Tutto','Azione','Incanto','Risate'],'ga.limit27':[0,3,5,10,15],'ga.comiclang22':languages,'ga.avatar21':['','★','☾','♞','⚡'],'ga.cover19':['scene504','pepper','llama'],'ga.hideTitles20':[true,false],'ga-dark':[true,false]})){
  const v=get(k);if(allowed.includes(v))put(k,v)
 }
 if(num(get('ga.book22'),pages.length))put('ga.book22',get('ga.book22'));
 pages.forEach((max,i)=>{if(get('ga.pin27.'+(i+1))===true)put('ga.pin27.'+(i+1),true);const k='ga.page22.'+(i+1),n=get(k);if(num(n,max))put(k,n)});
 for(const f of films){
  const k=f.slug,v=get('ga.video.'+k);
  if(get('ga.watch.'+k)===1)put('ga.watch.'+k,1);
  if(get('ga.done.'+k)===true)put('ga.done.'+k,true);
  else if(Number.isFinite(v?.time)&&v.time>=0&&v.time<f.duration)put('ga.video.'+k,{time:v.time,duration:f.duration,at:num(v.at,Date.now())?v.at:Date.now()})
 }
 for(const s of series){
  const id=s.id,valid=n=>num(n,s.n),follow=get('ga.follow20.'+id),cursor=get('ga.cursor.'+id),seen=get('ga.seen.'+id),progress=get('guardaanime.progress.'+id);
  if(num(follow,Date.now()+86400000))put('ga.follow20.'+id,follow);
  if(valid(cursor))put('ga.cursor.'+id,cursor);
  if(Array.isArray(seen))put('ga.seen.'+id,[...new Set(seen.filter(valid))]);
  if(valid(progress?.number))put('guardaanime.progress.'+id,{number:progress.number,at:num(progress.at,Date.now())?progress.at:Date.now()})
 }
 return values
}
const enc=new TextEncoder(),format='GuardaAnime-27';
function encode(a){
 let str='';for(let i=0;i<a.length;i+=8192)str+=String.fromCharCode(...a.subarray(i,i+8192));return btoa(str)
}
const decode=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
async function crypt(secret,salt,iv,bytes,mode){
 const key=await crypto.subtle.importKey('raw',enc.encode(secret),'PBKDF2',false,['deriveKey']);
 const aes=await crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:600000,hash:'SHA-256'},key,{name:'AES-GCM',length:256},false,[mode]);
 return new Uint8Array(await crypto.subtle[mode]({name:'AES-GCM',iv,additionalData:enc.encode(format)},aes,bytes))
}
async function recover(file,secret,open){
 if(!file||file.size>8388608)throw Error('Seleziona un backup .ga27 fino a 8 MB.');
 let data;
 try{
  const a=JSON.parse(await file.text());
  if(a.format!==format)throw Error();
  const salt=decode(a.salt),iv=decode(a.iv);
  if(salt.length!==16||iv.length!==12)throw Error();
  data=JSON.parse(new TextDecoder().decode(await crypt(secret,salt,iv,decode(a.content),'decrypt')));
  if(!Array.isArray(data.favorites)||!data.values||typeof data.values!=='object')throw Error()
 }catch{throw Error('Frase errata oppure copia danneggiata. Nessun dato modificato.')}
 if(!open()||!S.valid())throw Error('Ripristino annullato.');
 const values=portable(k=>{try{return JSON.parse(data.values[k])}catch{return null}});
 const ids=new Set(data.favorites.filter(x=>typeof x==='string'));
 // Small restores use the same local catalog shards as the individual anime pages.
 const existing=new Set(localCatalog.map(a=>String(a.mal_id)));
 const needed=[...ids].filter(id=>!existing.has(id));
 if(needed.length&&needed.length<=6){
  const shards=new Map(),rows=[];
  for(const id of needed){
   const key=animeKey(/^[1-9]\d{0,8}$/.test(id)?Number(id):id);
   if(!/^(?:[1-9]\d{0,8}|x[0-9a-f]{8})$/.test(key))continue;
   const index=(key.startsWith('x')?parseInt(key.slice(1),16):Number(key))%128;
   try{
    if(!shards.has(index)){
     const res=await fetch('/data/anime-'+index+'.json',{signal:AbortSignal.timeout(8000)});
     if(res.ok)shards.set(index,await res.json())
    }
    const row=shards.get(index)?.[key];
    if(row)rows.push(row)
   }catch{}
  }
  if(rows.length&&open()&&S.valid())importDatabase({data:rows})
 }
 if(!open()||!S.valid())throw Error('Ripristino annullato.');
 if(needed.length&&needed.some(id=>!localCatalog.some(a=>String(a.mal_id)===id)))await window.catalog27?.();
 const favorites=Object.fromEntries(localCatalog.filter(a=>ids.has(String(a.mal_id))).map(a=>[a.mal_id,a]));
 values['ga-favorites']=JSON.stringify(favorites);
 return {values,missing:ids.size-Object.keys(favorites).length}
}
function backup(restore){
 const d=pane(restore?'Ripristina una copia':'Backup cifrato');
 const open=()=>d.wrap.open&&d.wrap.isConnected;
 const close=()=>{if(open())d.wrap.close()};
 addEventListener('pagehide',close);
 d.wrap.addEventListener('close',()=>{removeEventListener('pagehide',close);d.wrap.replaceChildren()},{once:true});
 const [fileL,file]=field('Copia cifrata','file');file.accept='.ga27';
 const [secretL,secret]=field('Frase segreta','password'),[confirmL,confirm]=field('Ripeti la frase','password');
 secret.maxLength=confirm.maxLength=256;
 d.add(desc(restore?'Scegli un file .ga27 e inserisci la frase usata al momento del salvataggio.':'Usa almeno 12 caratteri. Conserva la frase separatamente dal file. Se la perdi, la copia non si può aprire.'));
 const insert=d.form(restore?'Verifica copia':'Scarica copia',async f=>{
  if(!crypto.subtle)throw Error('La cifratura richiede una connessione HTTPS.');
  if(restore){
   const {values,missing}=await recover(file.files[0],secret.value,open);
   if(!S.valid()||!d.wrap.open)return;
   f.remove();const [l,i]=field('Nome del nuovo profilo');i.value=((JSON.parse(values['ga.profile']).name||'Profilo').slice(0,50)+' · copia');
   d.add(desc('Copia verificata. I profili esistenti restano separati. Puoi proteggere la copia con un nuovo PIN prima di aprirla.'),desc(Object.keys(JSON.parse(values['ga-favorites'])).length+' preferiti disponibili'+(missing?' · '+missing+' assenti dal catalogo caricato. Puoi riprovare al termine del caricamento.':'')));
   const [nl,next]=field('Nuovo PIN facoltativo · da 6 a 12 cifre','password',true);
   const [rl,repeat]=field('Ripeti il nuovo PIN','password',true);
   next.required=repeat.required=false;
   d.form('Crea dal backup',async()=>{
    if(next.value!==repeat.value)throw Error('I PIN non coincidono.');
    await S.restoreProfile(i.value,values,next.value,open)
   })(l,nl,rl,desc('Lasciando vuoti i due campi il nuovo profilo sarà senza blocco.'));i.focus();return
  }
  if(secret.value.trim().length<12)throw Error('Scegli una frase di almeno 12 caratteri.');
  if(secret.value!==confirm.value)throw Error('Le frasi non coincidono.');
  const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
  const bytes=enc.encode(JSON.stringify({values:portable(read),favorites:Object.keys(read('ga-favorites')||{})}));
  const content=await crypt(secret.value,salt,iv,bytes,'encrypt');
  if(!S.valid()||!d.wrap.open)return;
  const blob=new Blob([JSON.stringify({format,salt:encode(salt),iv:encode(iv),content:encode(content)})],{type:'application/octet-stream'});
  if(blob.size>8388608)throw Error('Profilo troppo grande. Usa l’esportazione JSON.');
  const a=el('a');a.href=URL.createObjectURL(blob);a.download='GuardaAnime-'+new Date().toISOString().slice(0,10)+'.ga27';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);d.wrap.close()
 });
 if(restore)insert(fileL);insert(secretL);if(!restore)insert(confirmL);
}
function night(){
 const panel=el('section',null,'night27'),moods=row(),result=el('div',null,'result27');
 result.setAttribute('aria-live','polite');
 const all=['Tutto','Risate','Azione','Incanto'];
 let last='',mood=all.includes(read('ga.mood27'))?read('ga.mood27'):'Tutto';
 const limit=el('select');limit.setAttribute('aria-label','Durata massima');
 for(const n of [0,3,5,10,15])limit.add(new Option(n?'Entro '+n+' min':'Ogni durata',n));
 limit.value=[3,5,10,15].includes(read('ga.limit27'))?read('ga.limit27'):0;
 const chooseLength=el('div',null,'pick27');chooseLength.append(moods,limit);
 const remember=()=>{try{gaStore27.setItem('ga.mood27',JSON.stringify(mood));gaStore27.setItem('ga.limit27',limit.value)}catch{}};
 limit.onchange=()=>{remember();pick()};
 const done=films.filter(f=>read('ga.done.'+f.slug)),books=pages.filter((v,i)=>read('ga.page22.'+(i+1))===v);
 const badge=el('div',null,'badge27');
 const stamp=(n,max,txt,url)=>{
  const a=el('a');a.href=url;
  const bar=el('progress');bar.max=max;bar.value=n;bar.setAttribute('aria-label',txt);
  a.append(el('strong',n+' / '+max),el('span',txt),bar);badge.append(a)
 };
 stamp(done.length,films.length,'Corti visti','/local-video/catalogo.html');stamp(books.length,pages.length,'Capitoli finiti','/serie-locali/');
 function pick(){
  const pool=films.filter(f=>(!Number(limit.value)||f.duration<=Number(limit.value)*60)&&!['cosmos','sprite-fright'].includes(f.slug)&&(mood==='Tutto'||f.mood===mood));
  if(!pool.length){
   last='';result.replaceChildren(desc('Nessun corto per questo abbinamento. Scegli un altro genere oppure allunga la durata.'),button('Tutte le durate',()=>{limit.value=0;remember();pick()}));return
  }
  const unseen=pool.filter(f=>!done.includes(f));
  const choices=(unseen.length?unseen:pool),others=choices.filter(f=>f.slug!==last);
  const items=others.length?others:choices,f=items[Math.floor(Math.random()*items.length)];
  last=f.slug;
  const img=el('img');img.alt='';img.src='/local-video/'+f.poster;
  const copy=el('div'),target='/local-video/'+(f.slug==='morevna-3'?'index':f.slug)+'.html';
  copy.append(el('small',f.info),el('h3',f.title),desc(f.story),row(link(read('ga.video.'+f.slug)?.time?'Riprendi':'Guarda',target,'primary27'),...(choices.length>1?[button('Un altro',pick)]:[])));
  result.replaceChildren(img,copy)
 }
 for(const m of all){
  const b=button(m,()=>{mood=m;remember();for(const x of moods.children)x.setAttribute('aria-pressed',String(x===b));pick()});
  b.setAttribute('aria-pressed',String(m===mood));moods.append(b)
 }
 panel.append(el('div','IL TUO CINEMA','cap27'),el('h2','Che serata ti va?'),chooseLength,result,badge);pick();
 const goals=el('details',null,'goals27'),items=el('div',null,'goalList27');
 const challenges=[
  ['Primo ciak',done.length,1,'Completa il primo corto','/local-video/catalogo.html'],
  ['Giro del mondo',new Set(done.map(f=>f.mood)).size,3,'Guarda un corto per ciascun genere','/local-video/catalogo.html'],
  ['A spasso con Koro',done.filter(f=>f.slug.startsWith('caminandes-')).length,3,'Finisci i tre corti di Caminandes','/serie-locali/'],
  ['Apprendista di magia',books.length,5,'Leggi cinque capitoli di Pepper & Carrot','/serie-locali/'],
  ['Prima fila',series.filter(s=>read('ga.follow20.'+s.id)).length,3,'Segui tre serie dalle guide','/local-video/episodi.html']
 ];
 goals.append(el('summary','Traguardi · '+challenges.filter(([,n,t])=>n>=t).length+' di '+challenges.length),items);
 for(const [name,n,t,detail,url] of challenges){
  const card=el('a',null,n>=t?'earned27':'');card.href=url;
  card.append(el('small',n>=t?'★ Raggiunto':n+' di '+t),el('strong',name),el('span',detail));items.append(card)
 }
 panel.append(goals);
 profile.querySelector('.stats19').after(panel)
}
night();
})();
