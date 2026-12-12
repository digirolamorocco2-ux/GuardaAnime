(()=>{
'use strict';
window.createFilmRoom=({films,open,video,modal})=>{
 const el=(tag,label='')=>{const e=document.createElement(tag);e.textContent=label;return e};
 const button=(label,fn)=>{const b=el('button',label);b.onclick=fn;return b};
 const root=document.getElementById('room'),tools=el('div'),detail=el('div'),status=el('p'),alert=el('p');
 const invitation=location.hash.slice(1).match(/^sala=(\d{13}-[a-f0-9]{32})$/)?.[1];
 let socket,token,clock,active,cooldown=0;
 const emojis=['Applausi','Che sorpresa!','Da rivedere','Bellissimo'];
 const invitationUrl=()=>location.origin+'/film/#sala='+token;
 const say=text=>{status.textContent=alert.textContent=text};
 const people=el('strong'),others=el('strong');
 const copy=button('Copia invito',async()=>{
  try{await navigator.clipboard.writeText(invitationUrl());say('Invito copiato. Condividilo solo con chi vuoi invitare.')}
  catch{const box=el('input');box.value=invitationUrl();box.readOnly=true;box.setAttribute('aria-label','Invito da copiare');tools.append(box);box.select()}
 });
 const shutdown=(s='Sei fuori dalla sala.')=>{
  const prev=socket;socket=null;clearTimeout(clock);
  if(prev)prev.close();
  tools.hidden=detail.hidden=true;join.hidden=false;
  for(const i of tools.querySelectorAll('input'))i.remove();
  for(const i of [respond,reply])i.hidden=true;
  people.textContent=others.textContent='';say(s)
 };
 const send=data=>{
  if(socket?.readyState!==1)return;
  if(Date.now()<cooldown){say('Attendi un momento prima della prossima reazione.');return}
  cooldown=Date.now()+1300;socket.send(JSON.stringify(data))
 };
 const propose=()=>{if(active&&films.includes(active))send({film:active.sha256.slice(0,20),at:video.ended?0:Math.floor(video.currentTime||0)})};
 const reply=el('button'),respond=el('button');
 respond.hidden=reply.hidden=true;
 function connect(){
  if(socket)return;
  token=invitation||((Date.now()+3600000)+'-'+crypto.randomUUID().replaceAll('-',''));
  const ms=Number(token.split('-')[0])-Date.now();
  if(ms<=0||ms>3660000){say('Invito scaduto. Apri Film dal vero senza invito per creare un’altra sala.');return}
  join.hidden=true;say('Connessione alla sala…');
  let ws;
  try{ws=socket=new WebSocket('wss://'+location.host+'/api/sala-film/'+token)}
  catch{return shutdown('Sala non disponibile. Riprova più tardi.')}
  clock=setTimeout(()=>shutdown('Invito scaduto.'),ms);
  ws.onopen=()=>{if(socket!==ws)return;tools.hidden=false;detail.hidden=!active;say('Sala connessa. Nessun film viene condiviso automaticamente.')};
  ws.onclose=()=>{if(socket===ws)shutdown('Sala chiusa, piena o non disponibile. Puoi riprovare.')};
  ws.onmessage=e=>{
   if(socket!==ws)return;
   let x;try{x=JSON.parse(e.data)}catch{return}
   if(Number.isInteger(x.count)){people.textContent=others.textContent='In sala · '+x.count;return}
   if(x.sent){say('Inviato alla sala.');return}
   if(Number.isInteger(x.emoji)&&emojis[x.emoji]){say('Dalla sala · '+emojis[x.emoji]);return}
   const f=films.find(f=>f.sha256.slice(0,20)===x.film);
   if(!f||!Number.isInteger(x.at)||x.at<0||x.at>=f.sec)return;
   for(const b of [reply,respond]){
    b.hidden=false;b.textContent='Guarda '+f.title+' da '+x.at+' s';
    b.onclick=()=>{reply.hidden=respond.hidden=true;open(f,x.at,false)}
   }
   say('Qualcuno ha proposto un film.')
  }
 }
 const join=button(invitation?'Entra nella sala':'Crea sala',connect);
 const leave=()=>shutdown();
 function controls(box,label){
  box.append(label);
  emojis.forEach((s,i)=>box.append(button(s,()=>send({emoji:i}))));
  box.append(button('Esci dalla sala',leave));box.hidden=true
 }
 controls(tools,people);controls(detail,others);
 tools.prepend(copy);tools.append(respond);
 detail.prepend(button('Proponi da qui',propose));detail.append(reply,alert);
 status.setAttribute('role','status');alert.setAttribute('role','status');
 root.append(join,status,tools);(document.getElementById('drSocial')||modal).append(detail);detail.className='roomBar';
 root.hidden=false;
 if(invitation){root.open=true;requestAnimationFrame(()=>root.scrollIntoView({block:'center'}))}
 window.addEventListener('pagehide',leave);
 return {set(f){active=films.includes(f)?f:null;detail.hidden=!active||socket?.readyState!==1}}
}
})();
