(()=>{
 const $=s=>document.querySelector(s);
 const read=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
 const text=(tag,str,cls)=>{const a=document.createElement(tag);a.textContent=str;a.className=cls||'';return a};
 const progress=()=>{
  const sheet=$('.sheet24');if(!sheet)return;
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
  if(!/^(?:[0-9]+|x[a-f0-9]{8})$/.test(key)||!(a.relatedSources?.length||a.sources?.length))return;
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
 const prompt24=()=>input.placeholder=innerWidth<600&&document.activeElement!==input?'Cerca anime':'Titolo, studio o personaggio';
 input.addEventListener('focus',prompt24);input.addEventListener('blur',prompt24);prompt24();
 input.setAttribute('aria-label','Cerca un anime per titolo, studio, genere o personaggio');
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
 const params=new URLSearchParams(location.search);
 if(params.has('catalogo')&&params.has('q')){
  input.value=params.get('q').slice(0,100);input.dispatchEvent(new Event('input'));
  if(view!=='search')go('search')
 }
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
