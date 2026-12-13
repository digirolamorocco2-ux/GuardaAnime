(()=>{
'use strict';
const by=id=>document.getElementById(id);
const v=by('screen'),panel=by('detail'),tools=by('drControls'),note=by('drNotice');
if(!v||!tools)return;
const show=s=>note.textContent=s;
let sub,cc=false,rate=1;
function captions(){
 if(!sub)return;
 sub.mode=cc?'showing':'disabled';
 by('drCC').setAttribute('aria-pressed',String(cc))
}
function toggle(){cc=!cc;captions()}
function seek(n){if(v.readyState&&Number.isFinite(v.duration))v.drSeek?.(Math.max(0,Math.min(v.duration,v.currentTime+n)))}
function togglePlay(){if(v.paused)v.play().catch(()=>show('Premi Play nel video.'));else v.pause()}
by('drCC').onclick=toggle;
by('drBack').onclick=()=>seek(-10);
by('drForward').onclick=()=>seek(10);
by('drSpeed').onchange=e=>{rate=Number(e.target.value);v.playbackRate=rate};
v.addEventListener('ratechange',()=>{
 if(![.5,.75,1,1.25,1.5,2].includes(v.playbackRate)||!v.readyState)return;
 rate=v.playbackRate;by('drSpeed').value=String(rate)
});
const pip=by('drPip'),cast=by('drCast'),full=by('drFull');
pip.hidden=!document.pictureInPictureEnabled||!v.requestPictureInPicture;
pip.onclick=async()=>{try{if(document.pictureInPictureElement===v)await document.exitPictureInPicture();else await v.requestPictureInPicture()}catch{show('Finestra mobile non disponibile su questo dispositivo.')}};
v.addEventListener('enterpictureinpicture',()=>pip.textContent='Rientra');
v.addEventListener('leavepictureinpicture',()=>pip.textContent='Finestra');
full.hidden=!v.requestFullscreen&&!v.webkitEnterFullscreen;
full.onclick=async()=>{try{if(v.requestFullscreen)await v.requestFullscreen();else v.webkitEnterFullscreen()}catch{show('Usa il pulsante schermo intero del video.')}};
cast.onclick=async()=>{
 if(!v.currentSrc.startsWith(location.origin+'/film/')){show('Trasmissione disponibile per le copie sul sito.');return}
 try{
  if(v.webkitShowPlaybackTargetPicker)v.webkitShowPlaybackTargetPicker();
  else if(v.remote?.prompt)await v.remote.prompt();
  else show('Per trasmettere, scegli Trasmetti nel menu di Chrome oppure AirPlay su un dispositivo compatibile.')
 }catch(e){show(e.name==='NotAllowedError'?'Scelta del dispositivo annullata.':'Nessun ricevitore disponibile. Prova il comando Trasmetti del browser.')}
};
if(v.remote){
 for(const [event,label] of [['connect','TV connessa'],['disconnect','Trasmetti'],['connecting','Connessione…']])v.remote.addEventListener(event,()=>cast.textContent=label)
}
function refresh(){
 tools.hidden=!panel.open||v.hidden||!v.getAttribute('src');
 if(tools.hidden)show('')
}
new MutationObserver(refresh).observe(v,{attributes:true,attributeFilter:['src','hidden']});
panel.addEventListener('close',refresh);
v.addEventListener('loadedmetadata',()=>{
 refresh();show('');v.playbackRate=rate;
 try{
  if(!sub){
   sub=v.addTextTrack('subtitles','Italiano · Descrizione della scena','it');
   v.textTracks.addEventListener('change',()=>{cc=sub.mode==='showing';by('drCC').setAttribute('aria-pressed',String(cc))})
  }
  sub.mode='hidden';
  for(const cue of Array.from(sub.cues||[]))sub.removeCue(cue);
  const title=by('name').textContent,description=by('desc').textContent;
  // Keep the text above native controls when paused.
  const describe=(start,end,text)=>{
   const cue=new VTTCue(start,end,text);
   cue.snapToLines=false;cue.line=14;
   sub.addCue(cue)
  };
  describe(0,3.8,title+' · Film muto');
  if(v.drScenes){for(const [start,end,text] of v.drScenes)describe(start,end,text)}else if(title==='Una partita a carte'){
   const scenes=[
    [4,10,'Due uomini giocano a carte in giardino.'],
    [11,16,'Alle loro spalle, un uomo in grembiule osserva la partita.'],
    [16.9,22,'Le carte si alzano davanti ai volti dei giocatori.'],
    [29,34,'L’uomo al centro riempie i bicchieri.'],
    [35,41,'I tre uomini seduti bevono insieme.']
   ];
   for(const [start,end,text] of scenes)describe(start,end,text)
  }else describe(4,Math.min(14,v.duration),description);
  captions()
 }catch{by('drCC').hidden=true}
});
panel.addEventListener('keydown',e=>{
 if(e.defaultPrevented||tools.hidden||e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,textarea,select,[contenteditable]'))return;
 const fn={j:()=>seek(-10),l:()=>seek(10),k:togglePlay,f:()=>full.click(),c:toggle}[e.key.toLowerCase()];
 if(fn){e.preventDefault();if(!e.repeat||/^[jl]$/i.test(e.key))fn()}
});
refresh()
})();
