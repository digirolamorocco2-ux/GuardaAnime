(()=>{
 const $=s=>document.querySelector(s),make=(tag,cls,label)=>{const e=document.createElement(tag);e.className=cls||'';if(label)e.textContent=label;return e};
 const read=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
 const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
 const video=$('video[data-slug]');
 if(video){
  const v=video,box=make('div','pro21'),actions=make('div','actions21');
  $('.runtime20').after(box);box.append(actions);
  const sharing=make('div','share21'),feedback=make('output');
  const title=$('h1').textContent,url=location.origin+location.pathname.replace(/(?:index)?\.html$/,'');
  const message=encodeURIComponent(title+' · GuardaAnime\n'+url);
  const copy=make('button','','Copia link');
  copy.onclick=async()=>{try{await navigator.clipboard.writeText(url);feedback.textContent='Link copiato'}catch{feedback.textContent=url}};
  if(navigator.share){
   const send=make('button','','Condividi');
   send.onclick=async()=>{try{await navigator.share({title,url})}catch(e){if(e.name!=='AbortError')feedback.textContent='Usa Copia link'}};
   sharing.append(send)
  }
  sharing.append(copy);
  for(const [name,href] of [['WhatsApp','https://wa.me/?text='+message],['Email','mailto:?subject='+encodeURIComponent(title)+'&body='+message]]){
   const a=make('a','',name);a.href=href;a.rel='noopener noreferrer';if(name==='WhatsApp')a.target='_blank';sharing.append(a)
  }
  sharing.append(feedback);box.after(sharing);
  const tabs=[...v.querySelectorAll('track')];
  if(tabs.length){
   const languages=make('select'),size=make('select'),chapters=make('div','chapters21');
   languages.setAttribute('aria-label','Lingua dei sottotitoli');languages.id='lang21';
   size.setAttribute('aria-label','Dimensione dei sottotitoli');size.id='size21';
   for(const t of tabs)languages.add(new Option(t.label,t.srclang));
   languages.add(new Option('Disattivati','off'));
   for(const [code,label] of [['normal','Normali'],['large','Grandi'],['xl','Molto grandi']])size.add(new Option(label,code));
   for(const [label,control] of [[v.dataset.slug==='fuel'?'Sottotitoli':'Guida alla scena',languages],['Testo',size]]){
    const l=make('label','',label);l.append(control);actions.append(l);
   }
   const stored=read('ga.lang21')||read('ga.profile')?.lang||'it';
   languages.value=[...languages.options].some(o=>o.value===stored)?stored:'it';
   size.value=['normal','large','xl'].includes(read('ga.size21'))?read('ga.size21'):'normal';
   function paint(){
    for(const t of tabs)t.track.mode=t.srclang===languages.value?'showing':'disabled';
    v.dataset.text=size.value;size.disabled=languages.value==='off';
   }
   languages.onchange=()=>{save('ga.lang21',languages.value);paint()};
   size.onchange=()=>{save('ga.size21',size.value);paint()};
   paint();v.addEventListener('loadedmetadata',paint);
   v.textTracks.addEventListener('change',()=>{
    const active=tabs.find(t=>t.track.mode==='showing');
    if(active)languages.value=active.srclang;
    else if(v.readyState)languages.value='off';
    size.disabled=languages.value==='off';
   });
   const notice=make('span','notice21');notice.setAttribute('role','status');box.append(notice);
   for(const t of tabs)t.onerror=()=>{if(languages.value===t.srclang)notice.textContent='Sottotitoli non disponibili. Riprova o scegli un’altra lingua.'};
   for(const t of tabs)t.onload=()=>notice.textContent='';
   box.append(chapters);
   const times=v.dataset.slug==='fuel'?[[0,'Venerdì'],[5,'L’invito'],[18,'Ai magazzini'],[30,'Il via'],[45,'Titoli']] : v.dataset.slug==='namakura-gatana'?[[0,'Inizio'],[48,'La bottega'],[128,'In città'],[208,'Le ombre']]:v.dataset.slug==='kobutori-jiisan'?[[0,'Inizio'],[68,'Il bosco'],[148,'La notte'],[268,'La danza'],[468,'I vicini']]:[[0,'Inizio'],[30,'0:30'],[60,'1:00']];
   for(const [sec,label] of times){
    const b=make('button','',v.dataset.slug==='fuel'?'0:'+String(sec).padStart(2,'0')+'  '+label:label);b.dataset.at=sec;
    b.onclick=()=>{v.dispatchEvent(new CustomEvent('ga-seek',{detail:sec}));v.scrollIntoView({block:'nearest'})};chapters.append(b)
   }
   function refresh(){for(const [i,b] of [...chapters.children].entries())b.setAttribute('aria-current',String(v.currentTime>=times[i][0]&&v.currentTime<(times[i+1]?.[0]??Infinity)))}
   v.addEventListener('timeupdate',refresh);refresh();
  }
  if(document.pictureInPictureEnabled&&v.requestPictureInPicture){
   const pip=make('button','pip21','Mini player');
   pip.onclick=async()=>{try{if(document.pictureInPictureElement)await document.exitPictureInPicture();else await v.requestPictureInPicture()}catch{pip.textContent='Avvia il video e riprova'}};
   v.addEventListener('enterpictureinpicture',()=>pip.textContent='Torna al player');
   v.addEventListener('leavepictureinpicture',()=>pip.textContent='Mini player');
   actions.append(pip)
  }
  const rail=$('.rail19'),cur=rail.querySelector('[aria-current]');
  if(rail.children.length===3){
   const summary=make('p','saga21');
   function saga(){const num=[...rail.children].filter(a=>read('ga.done.'+a.pathname.split('/').pop().split('.')[0])).length;
    summary.textContent='Caminandes · '+([...rail.children].indexOf(cur)+1)+' di 3  /  '+num+' completati'}
   saga();v.addEventListener('ended',saga);$('.mark19').addEventListener('click',saga);
   $('.railTitle20').after(summary)
  }
  return;
 }
 if(!$('#data19'))return;
 const films=JSON.parse($('#data19').textContent);
 const isLocal=document.body.classList.contains('local18');
 if(isLocal){
  const shelf=$('.ga17'),play=make('details','night21'),summary=make('summary','','Crea una serata su misura'),form=make('div','plan21'),time=make('select'),draw=make('button','','Crea programma'),out=make('div','queue21');
  time.setAttribute('aria-label','Tempo per la serata');
  for(const n of [10,20,30,45,60])time.add(new Option(n+' minuti',n));
  time.value='20';out.setAttribute('aria-live','polite');
  const label=make('p','','Scegli una durata. Escludiamo i due corti con avviso sui contenuti, usiamo i filtri attivi e diamo precedenza ai video ancora da vedere.');
  form.append(time,draw);play.append(summary,label,form,out);shelf.querySelector('.films').before(play);
  const clear=()=>out.replaceChildren();shelf.addEventListener('change',clear);$('.ga17 input').addEventListener('input',clear);
  draw.onclick=()=>{
   clear();
   const limit=Number(time.value)*60;
   const pool=films.filter(f=>!['cosmos','sprite-fright'].includes(f.slug)&&!shelf.querySelector('[data-slug="'+f.slug+'"]').hidden);
   for(let i=pool.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]]}
   const states=Array(limit+1);states[0]={items:[],score:0};
   for(const f of pool)for(let i=limit;i>=f.duration;i--){
    const old=states[i-f.duration];if(!old)continue;
    const score=old.score+f.duration*(read('ga.done.'+f.slug)?1:2);
    if(!states[i]||score>states[i].score)states[i]={items:[...old.items,f],score};
   }
   const selected=states.filter(Boolean).sort((a,b)=>b.score-a.score)[0].items;
   const total=selected.reduce((s,f)=>s+f.duration,0);
   if(!total){out.textContent='Nessun video rientra nel tempo scelto. Cambia durata o filtri.';return}
   out.append(make('strong','',selected.length+' video · '+Math.floor(total/60)+' min '+total%60+' s'));
   for(const [i,f] of selected.entries()){
    const a=make('a','',(i+1)+' · '+f.title+'  →');a.href=shelf.querySelector('[data-slug="'+f.slug+'"] a').href;
    a.onclick=()=>{try{sessionStorage.setItem('ga.back19',location.search)}catch{}};out.append(a)
   }
  };
  const promo=make('a','premiere21');promo.href='./fuel.html';
  promo.innerHTML='<img src="./fuel.webp" alt=""><div><small>ORIGINALE · EPISODIO 1</small><strong>FUEL · La partenza</strong><span>0:54 · Stereo · 6 lingue</span></div><b>Guarda →</b>';
  $('.pick19').before(promo);
  return;
 }
 const bar=$('.jump20');
 if(bar){
  const link=make('a','fast21','FUEL 01 ↗');link.href='/local-video/fuel.html';bar.prepend(link);
 }
 const form=$('.settings19 form');
 if(form){
  const opts=make('fieldset','avatars21'),status=make('output');
  opts.append(make('legend','','Avatar'));
  const glyphs=['','★','☾','♞','⚡'];
  const avatar=read('ga.avatar21');
  function paint(icon){for(const x of document.querySelectorAll('.avatar19,.circle19'))x.textContent=icon||form.elements.name.value.trim().split(/\s+/).slice(0,2).map(s=>Array.from(s)[0]||'').join('').toUpperCase()||'GA'}
  for(const [i,g] of glyphs.entries()){
   const l=make('label',''),input=make('input');input.type='radio';input.name='avatar';input.value=g;input.checked=g===(glyphs.includes(avatar)?avatar:'');
   input.onchange=()=>paint(g);l.append(input,make('span','',g||'Iniziali'));opts.append(l)
  }
  const pref=make('label','langpref21','Sottotitoli e guide di scena'),lang=make('select');
  for(const [code,label] of Object.entries({it:'Italiano',en:'English',es:'Español',fr:'Français',de:'Deutsch',pt:'Português',off:'Disattivati'}))lang.add(new Option(label,code));
  lang.value=read('ga.lang21')||read('ga.profile')?.lang||'it';pref.append(lang);
  form.querySelector('button').before(pref,opts);
  form.addEventListener('submit',()=>save('ga.lang21',lang.value));
  form.after(make('p','','Profilo su questo dispositivo. Nessun indirizzo email associato.'));
  form.elements.name.addEventListener('input',()=>paint(form.elements.avatar.value));paint(form.elements.avatar.value);
  form.addEventListener('submit',()=>{if(!save('ga.avatar21',form.elements.avatar.value))status.textContent='Avatar non salvato';paint(form.elements.avatar.value)});
  const exportLink=make('a','export21','Esporta lista e progressi ↓');exportLink.href='#';
  let previous;
  exportLink.onclick=()=>{
   const snapshot={version:1,pages:Object.fromEntries([1,2,3,4,5,6].map(n=>[n,read('ga.page22.'+n)])),subtitles:read("ga.lang21"),profile:read('ga.profile'),avatar:read('ga.avatar21'),cover:read('ga.cover19'),favorites:Object.keys(read('ga-favorites')||{}),films:{},series:{}};
   for(const f of films)snapshot.films[f.slug]={saved:read('ga.watch.'+f.slug),done:read('ga.done.'+f.slug),position:read('ga.video.'+f.slug)};
   for(const s of JSON.parse($('#seriesData20').textContent))snapshot.series[s.id]={follow:read('ga.follow20.'+s.id),seen:read('ga.seen.'+s.id),episode:read('ga.cursor.'+s.id)};
   if(previous)URL.revokeObjectURL(previous);
   previous=URL.createObjectURL(new Blob([JSON.stringify(snapshot,null,2)],{type:'application/json'}));exportLink.href=previous;exportLink.download='GuardaAnime-progressi.json'
  };
  form.after(exportLink,status);
  const importer=make('label','export21','Importa progressi JSON'),file=make('input'),confirm=make('a','export21','Unisci progressi');
  file.type='file';file.accept='.json,application/json';file.style.maxWidth='100%';
  importer.style.display='grid';importer.style.gap='8px';importer.append(file);
  confirm.href='#';confirm.hidden=true;confirm.style.display='none';
  const restore=make('output');restore.style.display='block';restore.setAttribute('aria-live','polite');
  status.after(importer,restore,confirm);
  let changes=[];
  file.onchange=async()=>{
   changes=[];confirm.style.display='none';
   try{
    const f=file.files[0];if(!f||f.size>1500000)throw Error();
    const data=JSON.parse(await f.text());
    if(data?.version!==1||!data.films||!data.series)throw Error();
    const add=(key,value)=>{if(localStorage.getItem(key)===null)changes.push([key,value])};
    for(const film of films){
     const slug=film.slug,value=data.films[slug];if(!value)continue;
     if(value.saved===1)add('ga.watch.'+slug,1);
     if(value.done===true)add('ga.done.'+slug,true);
     const t=value.position?.time;
     if(Number.isFinite(t)&&t>0&&t<film.duration-2&&!value.done&&!read('ga.done.'+slug))add('ga.video.'+slug,{time:t,duration:film.duration,at:Date.now()})
    }
    for(const s of JSON.parse($('#seriesData20').textContent)){
     const value=data.series[s.id];if(!value)continue;
     const valid=n=>Number.isSafeInteger(n)&&n>=1&&n<=s.n;
     if(Number.isSafeInteger(value.follow)&&value.follow>0)add('ga.follow20.'+s.id,Date.now());
     if(valid(value.episode))add('ga.cursor.'+s.id,value.episode);
     if(Array.isArray(value.seen)&&value.seen.some(valid))add('ga.seen.'+s.id,[...new Set(value.seen.filter(valid))])
    }
    for(let i=1;i<=6;i++){
     const n=data.pages?.[i];if(Number.isInteger(n)&&n>0&&n<=9)add('ga.page22.'+i,n)
    }
    restore.textContent=changes.length?'Voci da aggiungere alla lista e ai progressi: '+changes.length+'. Profilo e preferiti anime restano invariati.':'Nessun progresso nuovo da aggiungere.';
    confirm.hidden=!changes.length;confirm.style.display=changes.length?'inline-flex':'none'
   }catch{restore.textContent='File non valido. Scegli un backup GuardaAnime.'}
  };
  confirm.onclick=e=>{
   e.preventDefault();let n=0;
   try{for(const [k,v] of changes)if(localStorage.getItem(k)===null){localStorage.setItem(k,JSON.stringify(v));n++}}
   catch{restore.textContent='Spazio insufficiente. Voci aggiunte: '+n;return}
   location.reload()
  };

 }else if(['★','☾','♞','⚡'].includes(read('ga.avatar21'))&&$('.avatar19'))$('.avatar19').textContent=read('ga.avatar21');
})();
