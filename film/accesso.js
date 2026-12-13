(()=>{
'use strict';
if(document.getElementById('drChoices'))return;
const store=()=>window.gaTemp27||window.sessionStorage;
const consent='ga.film.preference.1',resume='ga.cineteca.resume.1';
const read=()=>{try{return store().getItem(consent)==='yes'}catch{return false}};
const area=document.createElement('div');area.id='drChoices';
area.innerHTML=`<button type="button" class="drOpen">Cookie e privacy</button> <button type="button" class="drTerms">Termini e diritti</button>
<dialog aria-labelledby="drTitle">
<button class="drDismiss" aria-label="Chiudi preferenze">Chiudi</button>
<h2 id="drTitle">Cookie e privacy</h2>
<p>GuardaAnime usa il browser per le funzioni che richiedi, tra cui accesso ai profili locali, preferiti, stato della lettura e catalogo offline. Le impostazioni del profilo si gestiscono anche da <a href="/profilo">Profilo</a>.</p>
<h3>Film dal vero</h3>
<p>Puoi vedere i corti senza attivare il salvataggio facoltativo. La guida elabora richieste e voti nella pagina. Senza salvataggio, «Continua» funziona finché questa pagina resta aperta.</p>
<label><input type="checkbox" id="drResume"> Ricorda il film e il secondo di ripresa dopo il ricaricamento, in questa scheda del browser.</label>
<p>Il browser conserva la scelta per la sessione. Puoi cambiarla qui. Disattivandola cancelli il punto di ripresa salvato. «Dimentica» elimina anche il punto in memoria.</p>
<div class="drRow"><button class="drOff">Solo necessari</button><button class="drSave">Salva scelta</button></div>
<p role="status"></p>
<h3>Sala con amici</h3><p>La sala su Cloudflare è facoltativa. Il server gestisce un codice casuale, dati di connessione, numero di collegamenti, reazioni predefinite ed eventuali proposte con titolo e tempo. Gli altri partecipanti ricevono reazioni e proposte. La sala non conserva una cronologia dei messaggi. Il link dura un’ora. Non pubblicarlo. Puoi disconnetterti con «Esci dalla sala». Cloudflare può trattare dati tecnici e registri di sicurezza.</p>
<h3>Rete e servizi esterni</h3>
<p>Cloudflare distribuisce le pagine e riceve dati tecnici di connessione. Alcune copertine e fonti del catalogo anime possono provenire da altri siti. Player esterni, collegamenti a mappe e guide e richieste di verifica su Wikimedia possono comunicare il tuo indirizzo IP ai rispettivi fornitori. Le preferenze di questa pagina riguardano il salvataggio dei film, non le impostazioni dei siti esterni.</p>
<p><a href="https://www.cloudflare.com/it-it/privacypolicy/" rel="noreferrer" target="_blank">Cloudflare</a> · <a href="https://foundation.wikimedia.org/wiki/Policy:Privacy_policy/it" rel="noreferrer" target="_blank">Wikimedia</a> · <a href="https://policies.google.com/privacy?hl=it" rel="noreferrer" target="_blank">Google e YouTube</a></p>
<h3 id="drRights" tabindex="-1">Termini e diritti</h3>
<p>GuardaAnime · Direzione artistica di Digirolamo Rocco. Le opere mantengono i rispettivi crediti. Verifica nella singola scheda fonte, licenza e condizioni prima di riutilizzare i materiali. La disponibilità per la visione non concede di per sé autorizzazioni per altre forme di utilizzo.</p>
<p>I film storici sono selezionati in base alle indicazioni di Wikimedia Commons sulla specifica copia. In caso di dubbi la proiezione può essere sospesa. I documenti personali sono accessibili tramite la chiave del proprietario. Chi conserva la chiave può aprirli. I download non sono cifrati.</p>
<p>Nei collegamenti esterni valgono le condizioni dei rispettivi gestori. Per segnalare un problema indica il titolo, il link alla scheda e la motivazione. Per la protezione dei dati puoi rivolgerti al <a href="https://www.garanteprivacy.it/" rel="noreferrer" target="_blank">Garante</a>.</p>
<button class="drEnd">Chiudi</button></dialog>`;
document.body.append(area);
const get=s=>area.querySelector(s),d=get('dialog'),check=get('input'),status=get('[role=status]');
function open(terms=false){check.checked=read();status.textContent='';d.showModal();d.scrollTop=0;if(terms)get('#drRights').focus()}
get('.drOpen').onclick=()=>open();get('.drTerms').onclick=()=>open(true);
get('.drDismiss').onclick=get('.drEnd').onclick=()=>d.close();
function choose(value){
 check.checked=value;
 try{
  store().setItem(consent,value?'yes':'no');
  if(!value)store().removeItem(resume);
  window.dispatchEvent(new CustomEvent('ga-film-choice',{detail:value}));
  status.textContent=value?'Ripresa salvata per questa sessione.':'Solo funzioni necessarie. Punto salvato eliminato.'
 }catch{status.textContent='Salvataggio non disponibile in questo browser.'}
}
get('.drOff').onclick=()=>choose(false);
get('.drSave').onclick=()=>choose(check.checked);
window.drFilmChoices={read,open};
const shortcut=document.getElementById('drPrivacy');if(shortcut)shortcut.onclick=()=>open();
const first=['spring','wing-it','caminandes-3','pepper-carrot-6','dweebs','coffee-run','glass-half'];
function rankShelves(){
for(const row of document.querySelectorAll('.films')){
 const cards=[...row.querySelectorAll(':scope > .film17')];
 if(cards.length<10)continue;
 const rank=c=>first.includes(c.dataset.slug)?first.indexOf(c.dataset.slug):100;
 const sorted=cards.slice().sort((a,b)=>rank(a)-rank(b));
 if(sorted.some((c,i)=>c!==cards[i]))row.append(...sorted);
}
for(const select of document.querySelectorAll('select')){
 const options=[...select.options];
 if(options.some(x=>x.value==='japan22'))options.find(x=>x.value==='classic'&&x.textContent==='Classici giapponesi')?.remove()
}
}
rankShelves();
const collectionRoot=document.querySelector('#ga17home');
if(collectionRoot)new MutationObserver(rankShelves).observe(collectionRoot,{childList:true,subtree:true});
window.addEventListener('load',rankShelves,{once:true});
if(location.pathname.startsWith('/local-video/')&&document.querySelector('main video')){
 const title=document.querySelector('main h1');
 if(title&&!document.querySelector('.drCredit')){
  const credit=document.createElement('small');credit.className='drCredit';
  credit.textContent='Direzione artistica del player · Digirolamo Rocco';
  title.after(credit)
 }
}
if(document.querySelector('main video[data-slug]')){
 const video=document.querySelector('main video[data-slug]');video.controls=true;
}
if(!document.querySelector('#ga17home')&&!location.pathname.startsWith('/scopri')){
 const nav=document.createElement('nav');nav.className='short33';nav.setAttribute('aria-label','Altre raccolte');
 nav.innerHTML='<a href="/scopri/">Scopri tutto</a><a href="/scopri/#anime">Anime su altri servizi ↗</a><a href="/scopri/#calcio">Calcio ↗</a><a href="/film/">Cinema storico</a>';
 area.before(nav)
}
const indexStatus=document.querySelector('#status'),query=document.querySelector('#q');
if(indexStatus&&query){
 const bridge=document.createElement('a'),all=document.createElement('a');
 const db=document.getElementById('dbStatus');
 all.textContent='Sfoglia il catalogo completo →';
 all.href='/anime';
 all.className='drSearch';
 bridge.textContent='Cerca anche in Scopri →';
 bridge.className='drSearch';
 const original=new WeakMap();
 function updateBridge(){
  const q=Array.from(query.value.trim()).slice(0,100).join('');
  bridge.href='/scopri/'+(q?'#cerca='+encodeURIComponent(q):'');
  const line=indexStatus.firstChild;
  const text=line?.nodeType===3?line.data:'';
  const previous=original.get(line);
  const partial=/indice locale parziale|catalogo online non raggiungibile/i.test(text);
  const fallback=partial||!!(previous&&previous.shown===text);
  const empty=!!q&&/nessuna scheda trovata|nessun risultato|^0 schede trovate/i.test(text);
  bridge.hidden=!fallback&&!empty;
  const label=Array.from(q);
  bridge.textContent=q?'Cerca «'+label.slice(0,35).join('')+(label.length>35?'…':'')+'» in Scopri →':'Cerca anche in Scopri →';
  all.hidden=!fallback||!db||location.pathname.startsWith('/anime');
  if(!fallback)return;
  const initial=partial?text:previous.initial;
  const state=db?.textContent||'';
  const ready=state.match(/([0-9][0-9.,\s]*?)\s+schede ricercabili/i);
  let shown=initial;
  if(ready)shown='Fonte online non raggiungibile. '+ready[1]+' schede ricercabili nel catalogo locale.';
  else if(/selezione della home pronta/i.test(state))
   shown='Fonte online non raggiungibile. Apri la ricerca per caricare il catalogo locale.';
  else if(/caricamento catalogo/i.test(state))
   shown='Fonte online non raggiungibile. Caricamento del catalogo locale…';
  original.set(line,{initial,shown});
  if(text!==shown)line.data=shown
 }
 indexStatus.after(all,bridge);
 query.addEventListener('input',updateBridge);
 bridge.addEventListener('click',updateBridge);
 const changes=new MutationObserver(updateBridge);
 for(const target of [indexStatus,db])if(target)changes.observe(target,{childList:true,subtree:true,characterData:true});
 updateBridge()
}
const film=document.getElementById('drHome');
if(film){
 const hero=document.querySelector('.mast18 .spot18');
 const collection=document.getElementById('ga17home');
 if(collection)collection.after(film);
 else if(hero)hero.after(film);
 if(collection){
  const shortcuts=document.createElement('nav');shortcuts.className='short33';shortcuts.setAttribute('aria-label','Scopri le raccolte');
  shortcuts.innerHTML='<a href="/scopri/">Scopri tutto →</a><a href="/scopri/#locali">Video locali</a><a href="/scopri/#anime">Anime su altri servizi ↗</a><a href="/scopri/#calcio">Calcio ↗</a><a href="/film/">Cinema storico</a>';
  collection.prepend(shortcuts)
 }
 const show=()=>{film.hidden=!['/','/index.html','/cinema','/cinema/'].includes(location.pathname)};
 show();window.addEventListener('popstate',show);document.addEventListener('click',()=>setTimeout(show,50))
}
})();
