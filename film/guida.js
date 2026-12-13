/* Cineteca. Ranking dei contenuti con pesi appresi dal feedback della singola sessione. */
(()=>{
'use strict';
const themes={
 'bbaa55c5':'vita quotidiana varo nave scafo cantiere mare porto folla francia la seyne sur mer breve',
 '47596849':'viaggi città acqua barca ponte reno colonia germania köln rhine girel panorama tranquillo',
 '0853e64f':'famiglia casa bambini pranzo mangiare tavola giardino lione francia relax tranquillo',
 '08daedee':'mare barca ciotat vento onde viaggio viaggiare remi porto francia natura mare aperto',
 'ecd6640d':'lavoro mestieri mestiere ferro artigianato officina forgia vapore incudine fabbro storia',
 "553fcff7":"lione francia lavoro storia citta fabbrica cinema",
 "75a840c8":"viaggio viaggiare animali strada cammelli avventura",
 "f2d5ad81":"lavoro viaggio spagna porto mare barcellona",
 "57e86e82":"scrittura arte teatro gioco spettacolo fantasia",
 "9f1d5924":"viaggio viaggiare strada partenza carrozza amici",
 "20589cdd":"gioco amici relax tavolo",
 "d0427554":"animali campagna natura festa mucche",
 '5e33bde3':'carte gioco amici giardino vita quotidiana divertimento relax',
 '8455ee33':'musica spettacolo ridere divertente magia fantasia allegria',
 fda04b7c:'viaggio viaggiare italia venezia acqua relax rilassante tranquillo panorama',
 d7c658e9:'ballo danza colori arte spettacolo divertente fantasia',
 a09a51ec:'viaggio viaggiare egitto storia mondo piramidi avventura',
 '5960b8f0':'sport gioco ridere divertente movimento gara allegria',
 '87dc4b7f':'viaggio viaggiare mondo america new york citta movimento strada',
 '2d963f3e':'animali pesci famiglia bambini dolce tranquillo natura',
 fad1bef5:'sport mare vacanza gioco estate acqua divertente natura',
 '1bd2ceca':'viaggio viaggiare lione fotografia francia fiume storia',
 '3c1c1812':'famiglia bambini dolce casa giardino relax tranquillo',
 c9e4e171:'viaggio viaggiare francia citta lione storia strada'
};
const questions={
 'bbaa55c5':['Che cosa torna visibile quando passa la nave?', 'Le impalcature del cantiere', 'Un faro', 'Un treno'],
 '47596849':['Che cosa appare verso la fine del panorama?', 'Un lungo ponte', 'Un mulino', 'Una cascata'],
 '0853e64f':['Che cosa copre il tavolo?', 'Una tovaglia chiara', 'Un tappeto scuro', 'Dei giornali'],
 '08daedee':['Da dove si osserva la partenza?', 'Dal molo', 'Da un treno', 'Da un faro'],
 'ecd6640d':['Che cosa si alza dalla tinozza?', 'Vapore', 'Scintille', 'Polvere'],
 "553fcff7":["Da dove escono le persone?", "Dalle officine", "Da una scuola", "Dal teatro"],
 "75a840c8":["Come avanzano gli animali?", "In fila", "In cerchio", "A coppie su una pista"],
 "f2d5ad81":["Dove si svolge la scena?", "Al porto", "In una stazione", "In un cortile"],
 "57e86e82":["Su che cosa scrive l’artista?", "Una lavagna", "Uno specchio", "Un giornale"],
 "9f1d5924":["Dove vengono sistemati i bagagli?", "Sul tetto", "Sotto la carrozza", "Su una panchina"],
 "20589cdd":["Dove si svolge la partita?", "All’aperto", "In un teatro", "In treno"],
 "d0427554":["Quali animali sfilano davanti alla folla?", "Mucche", "Cavalli", "Pecore"],
 '5e33bde3':['Che cosa tengono in mano i due giocatori?','Carte','Ventagli','Fotografie'],
 '8455ee33':['Quante sedie compongono l’orchestra?','Sette','Tre','Nove'],
 fda04b7c:['Da dove viene ripreso il canale?','Da una barca','Da una torre','Da un ponte'],
 d7c658e9:['Che cosa forma le spirali colorate?','Il vestito','Una lanterna','La pioggia'],
 a09a51ec:['Quale Paese hai appena visto?','Egitto','Italia','Grecia'],
 '5960b8f0':['Come si spostano i concorrenti?','A balzi','In bicicletta','Sui pattini'],
 '87dc4b7f':['Quale strada hai attraversato?','Broadway','Via del Corso','Champs-Élysées'],
 '2d963f3e':['Che cosa osserva la bambina?','Pesci','Uccellini','Gatti'],
 fad1bef5:['Da dove si tuffano i bagnanti?','Dal pontile','Dalla nave','Dalla scogliera'],
 '1bd2ceca':['A quale congresso partecipano i viaggiatori?','Fotografia','Musica','Letteratura'],
 '3c1c1812':['Che cosa si muove sullo sfondo?','Le foglie','Un tram','Le onde'],
 c9e4e171:['In quale città si trova questa piazza?','Lione','Venezia','Parigi']
};
const id=f=>f.sha256.slice(0,8);
const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/[^a-z0-9]+/g,' ').trim();
const tokens=f=>new Set(norm([themes[id(f)],f.title,f.genre,f.author,f.year].join(' ')).split(' ').filter(x=>x.length>2));
function model(films){
 const weights=new Map(),seen=new Set();
 const update=(f,delta)=>{
  const features=tokens(f);
  for(const x of features)weights.set(x,Math.max(-2,Math.min(2,(weights.get(x)||0)+delta/Math.sqrt(features.size))))
 };
 function suggest(q,skip=new Set()){
  const text=norm(q).replace(/\b(un|uno|due|tre|quattro|cinque|dieci) (minut[oi])\b/g,(_,n,u)=>({un:1,uno:1,due:2,tre:3,quattro:4,cinque:5,dieci:10}[n])+' '+u);
  const clock=q.match(/\b(\d{1,3}):([0-5]\d)\b/);
  const minutes=text.match(/\b(\d{1,3}) *(?:minuti|minuto|min|m)\b/);
  const seconds=text.match(/\b(\d{1,3}) *(?:secondi|secondo|sec|s)\b/);
  const half=minutes&&/\bminut[oi] e mezzo\b/.test(text);
  const budget=clock?Number(clock[1])*60+Number(clock[2]):
   minutes||seconds?Number(minutes?.[1]||0)*60+Number(seconds?.[1]||(half?30:0)):180;
  const seeds=new Set(text.split(' ').filter(x=>x.length>2&&!['vorrei','vedere','qualcosa','voglio','con','del','della','una','per','che','minuti','minuto','secondi','film','corto','corti'].includes(x)));
  if(/breve|veloce|cortissim/.test(text))seeds.add('breve');
  if(/viagg|mondo|girare/.test(text))seeds.add('viaggio');
  if(/rider|allegr|divert/.test(text))seeds.add('divertente');
  if(/rilass|tranquill/.test(text))seeds.add('relax');
  const pool=films.filter(f=>!skip.has(f)&&f.sec<=budget).map(f=>{
   const t=tokens(f);
   const hits=[...seeds].filter(x=>t.has(x)||x==='breve'&&f.sec<40);
   const learned=[...t].reduce((n,x)=>n+(weights.get(x)||0),0)/Math.sqrt(t.size);
   return {f,hits,score:hits.length*6+learned*2+(seen.has(f)?-1:0)+Math.random()*.15}
  });
  const result=[];let left=budget;
  const matched=pool.some(x=>x.hits.length);
  const candidates=pool.filter(x=>!matched||x.hits.length);
  while(candidates.length&&result.length<3){
   const value=x=>x.score-(result.some(y=>y.genre===x.f.genre)?.45:0);
   candidates.sort((a,b)=>value(b)-value(a));
   const {f}=candidates.shift();
   if(f.sec<=left){result.push(f);left-=f.sec}
  }
  return {result,matched,budget,total:budget-left}
 }
 return {update,suggest,seen}
}
if(typeof module!=='undefined'&&module.exports){module.exports={model,questions};return}
window.cinetecaGuide=({films,open,video,modal,format,nextButton})=>{
 const el=(tag,text='')=>{const x=document.createElement(tag);x.textContent=text;return x};
 const btn=(text,handler)=>{const b=el('button',text);b.type='button';b.onclick=handler;return b};
 const root=document.getElementById('guide');
 if(!root||!films.length)return null;
 root.hidden=false;
 const engine=model(films),answers=new Map();
 let queue=[],active=false,current,resume,position=0,last=-1;
 const slot='ga.cineteca.resume.1';
 const again=document.getElementById('again');
 const continuation=document.getElementById('continueFilm');
 const forget=document.getElementById('forgetFilm');
 const progress=document.getElementById('progressFilm');
 function read(){resume=null;if(!window.session27?.valid()||!window.drFilmChoices?.read())return;try{const data=JSON.parse(window.gaStore27.getItem(slot));const film=films.find(f=>f.sha256===data?.sha);
 if(film&&Number.isFinite(data.time)&&data.time>=0&&data.time<film.sec)resume={film,time:data.time}}catch{}}
 function remember(film,time){
  resume=film&&Number.isFinite(time)&&time>=0&&time<film.sec&&window.session27?.valid()&&window.drFilmChoices?.read()?{film,time}:null;
  try{if(window.session27?.valid()){if(resume)window.gaStore27.setItem(slot,JSON.stringify({sha:film.sha256,time}));else window.gaStore27.removeItem(slot)}}catch{resume=null}
  progress.hidden=!resume;
  if(resume)continuation.textContent='Continua · '+film.title+' · '+format({sec:Math.floor(time)})
 }
 read();remember(resume?.film,resume?.time);
 window.addEventListener('ga-film-choice',()=>remember(resume?.film,resume?.time));
 continuation.onclick=()=>{read();if(resume)launch(resume.film,resume.time);else progress.hidden=true};
 forget.onclick=()=>remember(null);
 const field=document.getElementById('askGuide'),results=document.getElementById('guideResults'),hint=document.getElementById('guideHint');
 const chips=document.getElementById('ideas');
 function propose(different=false){
  let plan=engine.suggest(field.value,different?new Set(queue):new Set());
  if(!plan.result.length&&different)plan=engine.suggest(field.value);
  queue=plan.result;active=false;results.replaceChildren();
  if(!queue.length){hint.textContent='Nessun corto entra nel tempo indicato. Prova con almeno '+Math.min(...films.map(f=>f.sec))+' secondi.';return}
  const msg=plan.matched?'La tua selezione':field.value.trim()?'Ti propongo questi corti':'Un percorso a sorpresa';
  hint.textContent=msg+' · '+format({sec:plan.total})+' in totale';
  queue.forEach((f,i)=>results.append(btn((i+1)+' · '+f.title+'　'+format(f),()=>launch(f))));
  results.append(btn('Altra proposta',()=>propose(true)))
 }
 function launch(f,t=0){active=queue.includes(f);open(f,t,true)}
 for(const text of ['Viaggiare in 2 minuti','Voglio divertirmi','In famiglia','Sorprendimi']){
  chips.append(btn(text,()=>{field.value=text==='Sorprendimi'?'':text;propose()}))
 }
 document.getElementById('askForm').onsubmit=e=>{e.preventDefault();propose()};
const places={
 'bbaa55c5':['La Seyne-sur-Mer','Europe/Paris','Parc de la Navale La Seyne-sur-Mer','La_Seyne-sur-Mer','https://www.la-seyne.fr/decouvrir-la-ville/littoral/ports/port-plaisance-la-seyne-sur-mer/'],
 '47596849':['Colonia','Europe/Berlin','Rhein Köln Deutschland','Colonia_(Germania)','https://www.cologne-tourism.com/'],
 '0853e64f':['Lione','Europe/Paris','Monplaisir Lyon France','Lione','https://www.visiterlyon.com/'],
 '08daedee':['La Ciotat','Europe/Paris','La Ciotat France','La_Ciotat','https://www.destinationlaciotat.com/'],
 '553fcff7':['Lione','Europe/Paris','Rue du Premier Film Lyon','Lione','https://www.visiterlyon.com/'],
 fda04b7c:['Venezia','Europe/Rome','Canal Grande','Canal_Grande','https://www.veneziaunica.it/'],
 a09a51ec:['Giza','Africa/Cairo','Necropoli di Giza','Necropoli_di_Giza','https://egymonuments.gov.eg/'],
 '87dc4b7f':['New York','America/New_York','Broadway Manhattan','Broadway','https://www.nyctourism.com/'],
 '1bd2ceca':['Lione','Europe/Paris','Lyon France','Lione','https://www.visiterlyon.com/'],
 c9e4e171:['Lione','Europe/Paris','Place des Cordeliers Lyon','Lione','https://www.visiterlyon.com/']
};
const world=document.getElementById('world');
const cityRow=document.getElementById('cities');
const zoneTime=tz=>new Intl.DateTimeFormat('it-IT',{timeZone:tz,hour:'2-digit',minute:'2-digit'}).format(new Date());
const clocks=[];
for(const city of new Set(films.map(f=>places[id(f)]?.[0]).filter(Boolean))){
 const group=films.filter(f=>places[id(f)]?.[0]===city);
 const item=btn(city,()=>{queue=group;launch(queue[0])});
 cityRow.append(item);
 clocks.push(()=>{try{item.textContent=city+' · '+zoneTime(places[id(group[0])][1])}catch{item.textContent=city}})
}
world.hidden=!clocks.length;
function tick(){if(!document.hidden)clocks.forEach(fn=>fn())}
tick();setInterval(tick,30000);document.addEventListener('visibilitychange',tick);
const discover=el('details');discover.className='discover';nextButton.after(discover);
function connect(f){
 discover.open=false;discover.replaceChildren();
 const place=f&&places[id(f)];discover.hidden=!place;
 if(!place)return;
 const [city,tz,search,article,tourism]=place;
 discover.append(el('summary','Esplora '+city+' oggi'));
 discover.append(el('p','Apri un sito esterno per scoprire il luogo. Il film si mette in pausa.'));
 for(const [label,url] of [['Apri la mappa','https://www.openstreetmap.org/search?query='+encodeURIComponent(search)],['Guida turistica',tourism],['Wikipedia','https://it.wikipedia.org/wiki/'+article]]){
  const a=el('a',label);a.href=url;a.rel='noopener noreferrer';a.target='_blank';a.onclick=()=>video.pause();discover.append(a)
 }
}
 const quiz=el('section');quiz.className='challenge';quiz.hidden=true;again.before(quiz);
 const feedback=el('div');feedback.className='feedback';nextButton.before(feedback);
 const msg=el('span');msg.setAttribute('role','status');
 const votes=new Map();
 function syncVotes(){
  more.setAttribute('aria-pressed',String(votes.get(current)===1));
  less.setAttribute('aria-pressed',String(votes.get(current)===-1))
 }
 function vote(n){
  if(!current)return;
  const old=votes.get(current)||0;
  if(n===old)n=0;
  engine.update(current,n-old);votes.set(current,n);syncVotes();
  msg.textContent=n?'Preferenza applicata alle prossime proposte.':'Preferenza rimossa.'
 }
 const more=btn('Più così',()=>vote(1)),less=btn('Meno così',()=>vote(-1));
 feedback.append(more,less,msg);
 function ask(f){
  const q=questions[id(f)];if(!q)return;
  quiz.hidden=false;quiz.replaceChildren();
  const score=()=>'Punteggio · '+[...answers.values()].filter(Boolean).length+' su '+answers.size;
  if(answers.has(f)){quiz.append(el('strong',score()));return}
  quiz.append(el('small','QUIZ · FACOLTATIVO'),el('p',q[0]));
  const options=q.slice(1);
  for(let i=options.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[options[i],options[j]]=[options[j],options[i]]}
  const note=el('p');note.setAttribute('role','status');
  for(const option of options)quiz.append(btn(option,()=>{
   if(answers.has(f))return;
   const good=option===q[1];answers.set(f,good);
   for(const b of quiz.querySelectorAll('button'))b.disabled=true;
   note.textContent=(good?'Esatto! ':'Risposta corretta · '+q[1]+'. ')+score()
  }));
  quiz.append(note)
 }
 function next(f){return active?queue[queue.indexOf(f)+1]||null:undefined}
 function capture(){
  if(!current||video.ended||!video.currentSrc||position>0||!video.readyState)return;
  const t=Math.floor(video.currentTime);
  if(t>0&&t!==last&&t<current.sec){last=t;remember(current,t)}
 }
 video.addEventListener('timeupdate',capture);
 video.addEventListener('loadedmetadata',()=>{
  if(current&&position>0){const t=position;position=0;if(!video.currentSrc.startsWith('blob:')&&t<video.duration){if(video.drSeek)video.drSeek(t);else video.currentTime=t}}
 });
 video.addEventListener('playing',()=>{quiz.hidden=true});
 video.addEventListener('ended',()=>{
  if(!current||!video.ended)return;
  engine.seen.add(current);
  const following=next(current);if(following)remember(following,0);else if(resume?.film===current)remember(null);
  ask(current)
 });
 window.addEventListener('pagehide',capture);
 return {
  beforeClose(){capture();current=null;quiz.hidden=true;feedback.hidden=true;position=0;last=-1},
  enter(f,t,route){current=films.includes(f)?f:null;connect(current);syncVotes();active=Boolean(route&&queue.includes(f));position=t;msg.textContent='';feedback.hidden=!current},
  next,
  inRoute:()=>active
 }
};
})();
