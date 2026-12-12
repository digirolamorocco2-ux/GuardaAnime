(()=>{
 const $=id=>document.getElementById(id),all=JSON.parse($('seriesData').textContent);
 const params=new URLSearchParams(location.search);
 let links=params.get('tipo')==='link',series,rows=[],filtered=[],seen=new Set(),request=0,selected=0,page=0;
 const source=$('series19'),list=$('list19'),featured=$('featured19'),size=20;
 const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
 const available=e=>/^https:\/\/www\.(youtube\.com\/watch\?v=[A-Za-z0-9_-]{11}$|crunchyroll\.com\/it\/watch\/)/.test(e.url);
 function read(k){try{return JSON.parse(localStorage.getItem(k))}catch{}}
 function save(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{$('note19').textContent='Salvataggio non disponibile in questo browser.'}}
 function node(parent,tag,text,cls){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;parent.append(n);return n}
 function sync(){
  if(!series)return;const url=new URL(location.href);
  for(const [k,v] of Object.entries({serie:series.id,tipo:links?'link':'',ep:selected,q:$('episodeQuery').value,stato:$('state19').value}))if(v)url.searchParams.set(k,v);else url.searchParams.delete(k);
  history.replaceState(null,'',url);
 }
 function menu(){
  $('links19').setAttribute('aria-pressed',String(links));$('all19').setAttribute('aria-pressed',String(!links));
  source.replaceChildren();
  for(const s of all.filter(s=>(!links||s.links)&&normalize(s.name).includes(normalize($('seriesQuery').value)))){
   const b=node(source,'button','');b.dataset.id=s.id;b.setAttribute('aria-pressed',String(s===series));
   node(b,'strong',s.name);node(b,'small',links?s.links+' link':s.n+' schede'+(s.links?' · '+s.links+' link':''));
   b.onclick=()=>load(s);
  }
  const current=source.querySelector('[aria-pressed=true]');
  if(current){source.scrollTop=current.offsetTop-source.offsetTop;source.scrollLeft=current.offsetLeft-source.offsetLeft}
  if(!source.children.length)node(source,'p','Nessuna serie trovata.');
 }
 function overview(){
  $('subtitle19').textContent=series.n+' schede · '+series.links+' link ufficiali · '+seen.size+' visti';
 }
 function show(){
  featured.replaceChildren();list.replaceChildren();$('page19').replaceChildren();overview();
  $('count19').textContent=filtered.length+' risultati';
  $('before19').disabled=page===0;$('after19').disabled=(page+1)*size>=filtered.length;
  $('page19').disabled=!filtered.length;
  if(!filtered.length){
   selected=0;node(list,'p','Nessun episodio per questi filtri.');
   node(list,'button','Azzera filtri').onclick=()=>{$('episodeQuery').value=$('state19').value='';filter()};sync();return;
  }
  for(let i=0;i<filtered.length;i+=size)$('page19').add(new Option((i+1)+' – '+Math.min(filtered.length,i+size),i/size));
  $('page19').value=page;
  const pos=filtered.findIndex(e=>e.mal_id===selected),item=filtered[pos];
  node(featured,'small','EPISODIO '+selected+(available(item)?' · LINK UFFICIALE':' · SOLO SCHEDA'));
  node(featured,'h3',item.title||'Titolo non disponibile');
  const controls=node(featured,'div','','controls19');
  function choose(i){selected=filtered[i].mal_id;page=Math.floor(i/size);show()}
  const prev=node(controls,'button','‹ Indietro');prev.disabled=pos<=0;prev.onclick=()=>choose(pos-1);
  if(available(item)){
   const a=node(controls,'a','Apri su '+item.provider+' ↗');a.href=item.url;a.target='_blank';a.rel='noopener noreferrer';
   a.onclick=()=>save('guardaanime.progress.'+series.id,{number:selected,at:Date.now()});
  }
  const next=node(controls,'button','Avanti ›');next.disabled=pos>=filtered.length-1;next.onclick=()=>choose(pos+1);
  const mark=node(controls,'button',seen.has(selected)?'✓ Visto':'Segna come visto');
  mark.setAttribute('aria-pressed',String(seen.has(selected)));
  mark.onclick=()=>{
   if(seen.has(selected))seen.delete(selected);else seen.add(selected);
   save('ga.seen.'+series.id,[...seen]);filter(selected);
  };
  for(const e of filtered.slice(page*size,(page+1)*size)){
   const b=node(list,'button','');b.setAttribute('aria-pressed',String(e.mal_id===selected));
   node(b,'small',String(e.mal_id).padStart(2,'0'));node(b,'span',e.title||'Titolo non disponibile');
   node(b,'small',(seen.has(e.mal_id)?'✓ ':'')+(available(e)?'Link ↗':'Scheda'));
   b.onclick=()=>{selected=e.mal_id;show();if(featured.getBoundingClientRect().top<0)featured.scrollIntoView({block:'start'})};
  }
  save('ga.cursor.'+series.id,selected);sync();
 }
 function filter(prefer){
  const q=normalize($('episodeQuery').value),state=$('state19').value;
  filtered=rows.filter(e=>(!links||available(e))&&(!state||seen.has(e.mal_id)===(state==='seen'))&&(!q||(/^\d+$/.test(q)?Number(q)===e.mal_id:normalize(e.title).includes(q))));
  const i=Math.max(0,filtered.findIndex(e=>e.mal_id===prefer));selected=filtered[i]?.mal_id||0;page=Math.floor(i/size);show();
 }
 async function load(s,initial=false){
  const token=++request;series=s;menu();rows=[];filtered=[];list.replaceChildren();featured.replaceChildren();$('page19').replaceChildren();
  $('subtitle19').textContent='Caricamento…';$('seriesName').textContent=s.name;$('note19').textContent='';$('count19').textContent='';
  $('episodeQuery').value=initial?params.get('q')||'':'';$('state19').value=initial?params.get('stato')||'':'';
  const stored=read('ga.seen.'+s.id);seen=new Set(Array.isArray(stored)?stored.filter(Number.isSafeInteger):[]);
  try{
   const res=await fetch('/episode-catalog/'+s.id+'.json');if(!res.ok)throw Error();
   const data=await res.json();if(token!==request)return;
   if(data.anime_id!==s.id||data.episodes.length!==s.n)throw Error();
   rows=data.episodes;
   $('note19').textContent='Fonte · '+(data.metadata_source?.includes('kitsu.app')?'Kitsu':data.source||data.metadata_source||'Catalogo GuardaAnime');
   filter((initial&&Number(params.get('ep')))||read('ga.cursor.'+s.id)||read('guardaanime.progress.'+s.id)?.number);
  }catch{if(token===request){$('subtitle19').textContent='Elenco non disponibile.';node(list,'button','Riprova').onclick=()=>load(s)}}
 }
 function jump(n){if(!filtered[n*size])return;page=n;selected=filtered[n*size].mal_id;show()}
 $('page19').onchange=e=>jump(Number(e.target.value));$('before19').onclick=()=>jump(page-1);$('after19').onclick=()=>jump(page+1);
 $('episodeQuery').oninput=()=>filter();$('state19').onchange=()=>filter(selected);$('seriesQuery').oninput=menu;
 function mode(value){links=value;$('seriesQuery').value='';load(!links||series.links?series:all[0])}
 $('links19').onclick=()=>mode(true);$('all19').onclick=()=>mode(false);
 load(all.find(s=>s.id===Number(params.get('serie'))&&(!links||s.links))||all[0],true);
})();
