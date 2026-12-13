def improve(root):
 assets=root/'local-video'
 js=assets/'controls.js'
 text=js.read_text()
 text=text.replace('let fallback=false,pending=0,objectURL,working=false;',"""let fallback=false,pending=0,objectURL,working=false,controller;
 const progress=document.createElement('progress');
 progress.hidden=true;progress.setAttribute('aria-label','Caricamento del punto scelto');
 panel.append(progress);
 const cancel=document.createElement('button');cancel.type='button';cancel.textContent='Annulla salto';cancel.hidden=true;
 cancel.onclick=()=>controller?.abort();panel.append(cancel);
 async function bufferedFile(){
  controller=new AbortController();
  const res=await fetch(src,{signal:controller.signal});
  if(!res.ok||!res.body)throw Error();
  const total=Number(res.headers.get('Content-Length'));
  if(total>26000000)throw Error();
  const chunks=[],reader=res.body.getReader();
  progress.hidden=cancel.hidden=false;
  progress.removeAttribute('value');
  if(total>0)progress.max=total;
  let received=0;
  try{
   while(true){
    const part=await reader.read();
    if(part.done)break;
    received+=part.value.byteLength;
    if(received>26000000||!session27.valid()){controller.abort();throw Error()}
    chunks.push(part.value);
    if(total>0)progress.value=received
   }
   if(!received||total>0&&received!==total)throw Error();
   return new Blob(chunks,{type:'video/webm'})
  }finally{progress.hidden=cancel.hidden=true;reader.releaseLock()}
 }
 window.addEventListener('pagehide',()=>controller?.abort());""")
 text=text.replace("""const res=await fetch(src);if(!res.ok)throw Error();
   const blob=await res.blob();""","""const blob=await bufferedFile();""")
 text=text.replace("}catch{output.textContent='Salto non disponibile. Riprova tra poco.'}finally{working=false}","""}catch(error){
   output.textContent=error.name==='AbortError'?'Salto annullato.':'Salto non disponibile. Controlla la rete e riprova.';
   if(Number.isFinite(v.duration))displayTime(v.currentTime)
  }finally{working=false;controller=null}""")
 text=text.replace("slider.onchange=()=>{dragging=false;buffer(slider.valueAsNumber)}","""slider.onchange=()=>{
  dragging=false;
  if(playable()&&!working)v.currentTime=slider.valueAsNumber;
  else buffer(slider.valueAsNumber)
 }""")
 text=text.replace("output.textContent='Sposta la barra dorata per scegliere il punto di partenza.'","output.textContent='Scegli il punto di partenza. Per il primo salto potrebbe servire il video completo.'")
 text=text.replace("const trilogy=v.dataset.slug.startsWith('caminandes-');","""const trilogy=v.dataset.slug.startsWith('caminandes-');
  if(document.querySelector('.lineup27'))return;""")
 text=text.replace("const pick=trilogy?next:","const pick=trilogy?(next?.pathname.includes('caminandes-')?next:null):")
 text=text.replace("trilogy?(next?'Prossimo episodio'", "trilogy?(pick?'Prossimo episodio'")
 text=text.replace("Scegli il punto di partenza. Per il primo salto potrebbe servire il video completo.","Usa la barra del video o i pulsanti per saltare di 10 secondi.")
 js.write_text(text)
 for file in assets.glob('*.html'):
  html=file.read_text()
  if '<video data-slug=' in html:
   html=html.replace('cinema21.js?v=27"', 'cinema21.js?v=380"')
   html=html.replace('</head>','<style>.controlsPlayer19 .seek19,.controlsPlayer19 input[type=range][aria-label="Vai al minuto"]{display:none!important}</style></head>')
   html=html.replace('</body>','<script defer src="/spazio27/video.js?v=380"></script></body>')
   html=html.replace('id="player-message" role="status" hidden>Impossibile caricare il video.','id="player-message" role="status" hidden>Problemi di riproduzione.')
   file.write_text(html)
