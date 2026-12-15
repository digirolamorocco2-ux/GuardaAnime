(()=>{
 const $=s=>document.querySelector(s);
 const read=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
 const text=(tag,str,cls)=>{const a=document.createElement(tag);a.textContent=str;a.className=cls||'';return a};
 function organize(sheet){
  if(sheet.dataset.organized)return;
  sheet.dataset.organized='1';
  const find=s=>sheet.querySelector(s),watch=find('.watch24');
  const button=(label,fn)=>{const b=text('button',label);b.type='button';b.onclick=fn;return b};
  const facts=find('.facts24'),related=find('.related24');
  const line=text('div','','plan31'),secs=Number(sheet.dataset.seconds),episodes=Number(sheet.dataset.episodes);
  if(secs>0){
   const label=text('label','Tempo a disposizione ');
   const select=document.createElement('select');
   for(const n of [15,30,45,60,90,120,150,180])select.add(new Option(n+' min',n,false,n===60));
   const output=text('output','');output.setAttribute('aria-live','polite');
   const refresh=()=>{
    const available=Number(select.value)*60;
    const count=Math.min(Math.floor(available/secs),episodes||1);
    output.textContent=count?(episodes>1?count+(count===1?' episodio':' episodi'):'Ci sta')+' · circa '+Math.ceil(count*secs/60)+' min':'Servono altri '+Math.ceil((secs-available)/60)+' min';
   };
   select.onchange=refresh;label.append(select);line.append(label,output);refresh();
  }
  if(!watch.querySelector('.main24,.provider24,a[target="_blank"]'))watch.prepend(text('span','Solo scheda · nessun video indicato','notice31'));
  if(line.children.length)watch.after(line);
  const links=text('nav','','jump31');links.setAttribute('aria-label','In questa scheda');
  for(const [label,target] of [['Dati',facts],['Personaggi',find('.people24')],['Collegati',related],['Fonti',find('details:last-child')]]){
   if(!target||!target.children.length)continue;
   links.append(button(label,()=>{if(target.tagName==='DETAILS')target.open=true;target.tabIndex=-1;target.focus({preventScroll:true});target.scrollIntoView({block:'start'})}))
  }
  const title=text('h3','Informazioni');facts.before(links,title);
  const order=['Durata','Episodi','Uscita','Formato','Studio','Stato','Voto medio','Fascia'];
  const rank=item=>{const i=order.findIndex(k=>item.querySelector('dt').textContent.startsWith(k));return i===-1?99:i};
  facts.append(...Array.from(facts.children).sort((a,b)=>rank(a)-rank(b)));
  if(related){
   const list=related.querySelector('div'),items=Array.from(list.children);
   if(items.length>1){
    const year=a=>Number(a.querySelector('small')?.textContent.match(/\b\d{4}\b/)?.[0]||9999);
    const sort=text('select','');sort.setAttribute('aria-label','Ordina titoli collegati');
    for(const name of ['Ordine originale','Anno di uscita','Titolo A–Z'])sort.add(new Option(name));
    sort.onchange=()=>list.append(...[...items].sort((a,b)=>sort.selectedIndex===1?year(a)-year(b):sort.selectedIndex===2?a.textContent.localeCompare(b.textContent,'it'):0));
    list.before(sort)
   }
  }
 }
 const progress=()=>{
  const sheet=$('.sheet24');if(!sheet)return;organize(sheet);
  const id=sheet.dataset.key,img=sheet.querySelector('.cover24 img');
  if(img){const fail=()=>img.remove();img.onerror=fail;if(img.complete&&img.naturalWidth<16)fail()}
  const next=sheet.querySelector('.seen24'),guide=sheet.querySelector('.main24');
  if(guide&&next){
   const seen=read('ga.seen.'+id),cursor=read('ga.cursor.'+id),last=read('guardaanime.progress.'+id)?.number;
   const n=Array.isArray(seen)?new Set(seen.filter(Number.isSafeInteger)).size:0;
   const at=Number.isSafeInteger(last)?last:cursor;
   next.replaceChildren();next.hidden=true;
   if(n){next.hidden=false;next.append(text('span',n===1?'1 episodio visto':n+' episodi visti'))}
   if(Number.isSafeInteger(at)&&at>0&&at<100000){
    const a=text('a','Riprendi la guida · Ep. '+at+' →');a.href=guide.href+'&ep='+at;next.append(a);next.hidden=false
   }
  }
  const b=sheet.querySelector('.copy24');
  if(b)b.onclick=async()=>{try{await navigator.clipboard.writeText(location.origin+location.pathname);b.textContent='Link copiato'}catch{const t=text('input','');t.value=location.origin+location.pathname;t.readOnly=true;t.setAttribute('aria-label','Indirizzo della scheda');b.replaceWith(t);t.select()}};
 };
 progress();window.addEventListener('pageshow',progress);
 if(!$('#data19'))return;
 const view24=window.sheetTools24,db=window.catalog24;
 if(!view24||!db)return;
 const cache=new Map();
 window.show24=(a,root,active)=>{
  const key=animeKey(a.mal_id);
  const model={...a,display24:title(a),synonyms:(a.titles||[]).map(t=>t.title),tags:(a.genres||[]).map(t=>t.name||t)};
  function paint(entry){
   root.innerHTML=view24.render(entry,key);
   progress();
   const h=root.querySelector('h2');
   if(h){h.tabIndex=-1;h.focus({preventScroll:true})}
  }
  paint(model);
  if(a.hasRelations26===false||!/^(?:[0-9]+|x[a-f0-9]{8})$/.test(key)||!(a.relatedSources?.length||a.sources?.length))return;
  const num=key.startsWith('x')?parseInt(key.slice(1),16):Number(key),bucket=num%128;
  if(!cache.has(bucket)){
   if(cache.size>=4)cache.delete(cache.keys().next().value);
   cache.set(bucket,fetch('/data/anime-'+bucket+'.json').then(r=>{if(!r.ok)throw Error();return r.json()}).catch(()=>{cache.delete(bucket);return {}}))
  }
  cache.get(bucket).then(records=>{
   const full=records?.[key];
   if(!full||!active()||!root.querySelector('.sheet24'))return;
   const page=root.querySelector('.sheet24');
   if(page.dataset.key!==key)return;
   const tpl=document.createElement('template');tpl.innerHTML=view24.render({...full,display24:model.display24},key);
   const other=tpl.content.querySelector('.related24');
   if(other&&!page.querySelector('.related24'))page.querySelector('details').before(other);
  })
 };
 const input=$('#q'),provider=$('#provider24'),length=$('#length24');
 const prompt24=()=>input.placeholder=innerWidth<600&&document.activeElement!==input?(window.playSearch75?.t('search')||'Cerca anime'):(window.playSearch75?.t('prompt')||'Titolo, studio o personaggio');
 input.addEventListener('focus',prompt24);input.addEventListener('blur',prompt24);prompt24();
 input.setAttribute('aria-label',window.playSearch75?.t('input')||'Cerca un anime per titolo, studio, genere o personaggio');
 const source=$('#searchSource');
 function sync(){
  const online=source.value!=='local';
  for(const field of [provider,length]){
   field.disabled=online;field.closest('label').hidden=online;
   if(online)field.value=''
  }
 }
 source.addEventListener('change',sync,true);sync();
 for(const field of [length,provider])field.addEventListener('change',()=>go('search'));
 const fields24=['genre','type','year','state','minimum','provider24','length24','sort'];
 // Preserve search state on this history entry only. No search terms sent to the server.
 const remember24=()=>{
  if(view!=='search'||source.value!=='local')return;
  const filters=Object.fromEntries(fields24.map(k=>[k,document.getElementById(k).value]));
  history.replaceState({...history.state,search24:{q:input.value.slice(0,160),filters}},'',location.pathname==='/anime'?'/anime/'+location.search+location.hash:location.href);
 };
 const restore24=()=>{
  const params=new URLSearchParams(location.search);
  const saved=history.state?.search24;
  const direct=params.has('catalogo')&&params.has('q');
  if(!direct&&(!saved||!/^\/anime\/?$/.test(location.pathname)))return;
  if(saved?.filters)for(const id of fields24){
   const el=document.getElementById(id);
   if([...el.options].some(o=>o.value===saved.filters[id]))el.value=saved.filters[id];
  }
  input.value=String(direct?params.get('q'):saved.q||'').slice(0,160);
  if(view!=='search')go('search');else load();
  remember24()
 };
 restore24();
 window.addEventListener('popstate',restore24);
 document.addEventListener('click',event=>{
  if(event.target.closest('a[href],.detailNav20 button,.card .open,.card .art19'))remember24()
 },true);
 window.addEventListener('pagehide',remember24);
 const detail=$('#detailPage');

 const old=window.searchUI19;
 window.searchUI19=()=>{sync();old?.()};
 const shelf=$('#home-collections');
 function patch(){
  const bar=$('.official19 .collection-action');
  if(bar){bar.onclick=()=>location.assign('/local-video/episodi.html?tipo=link');bar.textContent='Tutti i link →'}
 }
 if(shelf){new MutationObserver(patch).observe(shelf,{childList:true});patch()}
 const dialog=$('#nav19');
 if(dialog){const first=dialog.querySelector('div+ h3+ div');if(first){const a=text('a','Serie locali');a.href='/serie-locali/';first.append(a)}}
 const back=$('#detailBack');if(back)back.textContent='‹ Indietro';
 const nav=$('.detailNav20');
 if(nav){
  const buttons=nav.querySelectorAll('button');
  buttons[1]?.setAttribute('aria-label','Scheda precedente');buttons[2]?.setAttribute('aria-label','Scheda successiva');
  detail.addEventListener('keydown',event=>{
   if(event.target.matches('input,textarea,select,button,a')||event.altKey||event.metaKey||event.ctrlKey)return;
   const b=buttons[event.key==='ArrowRight'?2:event.key==='ArrowLeft'?1:-1];
   if(b&&!b.disabled&&!b.hidden){event.preventDefault();b.click()}
  })
 }
})();
