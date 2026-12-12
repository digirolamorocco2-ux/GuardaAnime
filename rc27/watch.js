(()=>{
 const $=s=>document.querySelector(s),S=window.session27;
 if(!S||S.startedLocked)return;
 const data=OFFICIAL28;
 const page=new URLSearchParams(location.search);
 const name=page.get('serie'),ep=Math.max(1,Number(page.get('ep'))||1);
 const items=data.filter(x=>x.series===name);
 const chosen=items.find(x=>x.number===ep)||items[0];
 const create=(tag,text,cls)=>{const a=document.createElement(tag);if(text)a.textContent=text;if(cls)a.className=cls;return a};
 const link=(text,url,cls)=>{const a=create('a',text,cls);a.href=url;return a};
 const url=x=>'/guarda/?serie='+x.series+'&ep='+x.number;
 const out=(text,target,cls)=>{const a=link(text,target,cls);a.rel='noopener noreferrer';a.target='_blank';return a};
 const back=$('#return28');
 try{
  const path=JSON.parse(gaTemp27.getItem('ga.return28'));
  if(path&&path.at>Date.now()-3600000&&typeof path.url==='string'&&/^\/(?![\/\\])/.test(path.url)&&new URL(path.url,location.origin).origin===location.origin){
   back.href=path.url;back.textContent='← Torna alla selezione';
   back.onclick=e=>{if(document.referrer.startsWith(location.origin+'/')&&!document.referrer.includes('/guarda/')&&history.length>1){e.preventDefault();history.back()}}
  }
 }catch{}
 if(chosen&&back.getAttribute('href')==='/'){
  back.href='/guarda/';back.textContent='← Episodi ufficiali'
 }
 const group=$('#shows28'),title=$('h1'),summary=$('#summary28');
 const menu=[...new Set(data.map(x=>x.series))];
 for(const slug of menu){
  const entries=data.filter(x=>x.series===slug),item=entries[0];
  const a=link('',url(item),'tile28');
  a.append(create('small',item.tag),create('strong',item.name),create('span',entries.length===1?'Stagione '+item.season+' · Episodio '+item.number:entries.length+' episodi'));
  if(slug===name)a.setAttribute('aria-current','page');
  if(!chosen)a.addEventListener('click',()=>{
   try{gaTemp27.setItem('ga.return28',JSON.stringify({url:location.pathname+location.search,at:Date.now(),scroll:scrollY}))}catch{}
  });
  group.append(a)
 }
 const guides=GUIDES283;
 const others=$('#guides283'),find=$('#find283'),service=$('#service283'),info=$('#result283');
 for(const item of guides){
  const a=link('','/local-video/episodi.html?tipo=link&serie='+item.id+'&ep='+item.start,'guide283');
  a.append(create('small','CRUNCHYROLL'),create('strong',item.name),create('span',item.links+(item.links===1?' episodio con link':' episodi con link')),create('b','Scegli episodio →'));
  others.append(a)
 }
 const norm283=v=>v.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
 function filter283(){
  let count=0;
  const terms=norm283(find.value).split(' ');
  for(const [container,label] of [[group,'YouTube'],[others,'Crunchyroll']]){
   let visible=0;
   for(const a of container.children){
    const text=norm283(a.querySelector('strong').textContent);
    a.hidden=!!(service.value&&service.value!==label)||!terms.every(t=>text.includes(t));
    if(!a.hidden)visible++
   }
   count+=visible;container.parentElement.hidden=visible===0
  }
  info.textContent=count?count+' serie'+(count===1?' trovata':' trovate'):'Nessuna serie trovata. Prova un altro titolo o azzera i filtri.';
  $('#clear283').disabled=!(service.value||find.value);
  if(!chosen){
   const u=new URL(location.href);
   for(const [key,val] of [['q',find.value.trim().slice(0,100)],['fonte',service.value]])if(val)u.searchParams.set(key,val);else u.searchParams.delete(key);
   history.replaceState(history.state,'',u)
  }
 }
 if(!chosen){
  if(!find.value)find.value=(page.get('q')||'').slice(0,100);
  if(['YouTube','Crunchyroll'].includes(page.get('fonte')))service.value=page.get('fonte')
 }
 service.disabled=false;find.maxLength=100;find.oninput=service.onchange=filter283;
 $('#clear283').onclick=()=>{find.value='';service.value='';filter283();find.focus()};
 filter283();
 if(!chosen){
  $('#stage28').hidden=true;
  try{
   const info=JSON.parse(gaTemp27.getItem('ga.return28'));
   if(info?.url===location.pathname+location.search&&Date.now()-info.at<3600000){
    gaTemp27.removeItem('ga.return28');
    back.href='/';back.textContent='← Home';back.onclick=null;
    requestAnimationFrame(()=>scrollTo({top:info.scroll,behavior:'instant'}))
   }
  }catch{}
  return
 }
 $('#stage28').hidden=false;
 const {number,series,season,id}=chosen;
 const saved=k=>{try{return JSON.parse(gaStore27.getItem(k))}catch{}};
 const hideTitles=saved('ga.hideTitles20')===true;
 const visibleTitle=item=>{
  const seen=item.guide?saved('ga.seen.'+item.guide):null;
  return hideTitles&&item.guide&&!(Array.isArray(seen)&&seen.includes(item.number))?'':item.subtitle
 };
 const language=saved('ga.lang21')||saved('ga.profile')?.lang;
 const cc=['it','en','es','fr','de','pt'].includes(language)?'&cc_load_policy=1&cc_lang_pref='+language:'';

 title.textContent=chosen.name;
 document.title=chosen.name+' · Episodio '+number+' | GuardaAnime';
 summary.textContent='Stagione '+season+'  ·  Episodio '+number+'  ·  '+chosen.tag;
 const stage=$('#screen28'),episodes=$('#episodes28');
 $('#subtitle28').textContent=visibleTitle(chosen)||chosen.name+' · Ep. '+number;
 $('#host28').textContent='Yamato Animation  /  YouTube';
 $('#open28').hidden=false;
 $('#open28').href='https://www.youtube.com/watch?v='+id;
 const button=$('#play28');
 const stop=$('#stop284'),notice=$('#notice283');
 let frame,timer;
 function unload(){
  if(!frame)return;
  clearTimeout(timer);
  frame.onload=frame.onerror=null;
  stage.replaceChildren(button);frame=null;stop.hidden=true;notice.textContent=''
 }
 stop.onclick=()=>{unload();button.focus()};

 function load(){
  if(frame||(S.available&&!S.valid()))return;
  frame=create('iframe');frame.title=chosen.name+' · Episodio '+number;
  frame.src='https://www.youtube-nocookie.com/embed/'+id+'?playsinline=1&rel=0'+cc;
  frame.allow='encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;
  frame.referrerPolicy='strict-origin-when-cross-origin';
  stop.hidden=false;
  notice.textContent='Collegamento a YouTube…';
  timer=setTimeout(()=>{if(frame&&!notice.hidden)notice.textContent='Se il player non risponde, usa Apri su YouTube.'},8500);
  frame.onload=()=>{clearTimeout(timer);notice.textContent=''};
  frame.onerror=()=>{clearTimeout(timer);notice.textContent='Collegamento non riuscito. Prova Apri su YouTube.'};
  stage.replaceChildren(frame);frame.focus({preventScroll:true});
  if(stage.getBoundingClientRect().bottom>innerHeight-8)stage.scrollIntoView({block:'center',behavior:'instant'});
  if(chosen.guide)try{gaStore27.setItem('guardaanime.progress.'+chosen.guide,JSON.stringify({number,at:Date.now()}))}catch{}

 }
 button.onclick=load;
 const navigation=$('#steps28');
 const pos=items.indexOf(chosen);
 const copy=create('button','Copia link','chip28');copy.type='button';
 const copied=create('p','','copy283');copied.setAttribute('role','status');
 navigation.after(copied);
 copy.onclick=async()=>{
  const permalink=location.origin+url(chosen);
  try{await navigator.clipboard.writeText(permalink);copied.textContent='Link all’episodio copiato.'}
  catch{copied.textContent=permalink}
 };

 for(const [text,x] of [['← Precedente',items[pos-1]],['Successivo →',items[pos+1]]])if(x)navigation.append(link(text,url(x),'chip28'));
 if(chosen.guide)navigation.append(link('Guida episodi','/local-video/episodi.html?serie='+chosen.guide+'&ep='+number,'chip28'));
 navigation.append(link('Fonti ufficiali','/local-video/episodi.html?tipo=link','chip28'));
 navigation.append(copy);
 if(series==='fire-force')navigation.append(out('Stagione 1 ↗','https://www.youtube.com/playlist?list=PL8jk9jEnr_71x9Y4BPC2zZr0nPxxWFqJF','chip28'));
 for(const item of items){
  const a=link('',url(item),'entry28');
  a.append(create('b',String(item.number).padStart(2,'0')),create('span',visibleTitle(item)||'Episodio '+item.number));
  if(item===chosen)a.setAttribute('aria-current','page');
  episodes.append(a)
 }
 if(items.length===1){
  $('#more28').textContent='In visione e altre serie';
  for(const slug of menu.filter(k=>k!==series)){
   const x=data.find(item=>item.series===slug);
   episodes.append(link(x.name+' →',url(x),'entry28'))
  }
 }
 let requested=false;
 try{
  const consent=JSON.parse(gaTemp27.getItem('ga.intent283'));gaTemp27.removeItem('ga.intent283');
  requested=consent&&consent.url===location.pathname+location.search&&Date.now()-consent.at<60000
 }catch{}
 if(requested&&page.get('player')==='1'&&document.referrer.startsWith(location.origin+'/'))load();
 addEventListener('pagehide',unload);
})();
