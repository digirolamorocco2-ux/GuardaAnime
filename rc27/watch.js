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
 const group=$('#shows28'),title=$('h1'),summary=$('#summary28');
 const menu=[...new Set(data.map(x=>x.series))];
 for(const slug of menu){
  const entries=data.filter(x=>x.series===slug),item=entries[0];
  const a=link('',url(item),'tile28');
  a.append(create('small',item.tag),create('strong',item.name),create('span',entries.length===1?'Stagione '+item.season+' · Episodio '+item.number:entries.length+' episodi'));
  if(slug===name)a.setAttribute('aria-current','page');
  group.append(a)
 }
 if(!chosen){$('#stage28').hidden=true;return}
 const {number,series,season,id}=chosen;
 title.textContent=chosen.name;
 document.title=chosen.name+' · Episodio '+number+' | GuardaAnime';
 summary.textContent='Stagione '+season+'  ·  Episodio '+number+'  ·  '+chosen.tag;
 const stage=$('#screen28'),episodes=$('#episodes28');
 $('#subtitle28').textContent=chosen.subtitle||chosen.name+' · Ep. '+number;
 $('#host28').textContent='Yamato Animation  /  YouTube';
 $('#open28').href='https://www.youtube.com/watch?v='+id;
 const button=$('#play28');
 let frame;
 function load(){
  if(frame||!S.valid())return;
  frame=create('iframe');frame.title=chosen.name+' · Episodio '+number;
  frame.src='https://www.youtube-nocookie.com/embed/'+id+'?playsinline=1&rel=0';
  frame.allow='encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;
  frame.referrerPolicy='strict-origin-when-cross-origin';
  stage.replaceChildren(frame);frame.focus();
 }
 button.onclick=load;
 const navigation=$('#steps28');
 const pos=items.indexOf(chosen);
 for(const [text,x] of [['← Precedente',items[pos-1]],['Successivo →',items[pos+1]]])if(x)navigation.append(link(text,url(x),'chip28'));
 if(chosen.guide)navigation.append(link('Guida episodi','/local-video/episodi.html?serie='+chosen.guide+'&ep='+number,'chip28'));
 navigation.append(link('Fonti ufficiali','/local-video/episodi.html?tipo=link','chip28'));
 if(series==='fire-force')navigation.append(out('Stagione 1 ↗','https://www.youtube.com/playlist?list=PL8jk9jEnr_71x9Y4BPC2zZr0nPxxWFqJF','chip28'));
 for(const item of items){
  const a=link('',url(item),'entry28');
  a.append(create('b',String(item.number).padStart(2,'0')),create('span',item.subtitle||'Episodio '+item.number));
  if(item===chosen)a.setAttribute('aria-current','page');
  episodes.append(a)
 }
 if(items.length===1){
  $('#more28').textContent='Altre serie';
  for(const slug of menu.filter(k=>k!==series)){
   const x=data.find(item=>item.series===slug);
   episodes.append(link(x.name+' →',url(x),'entry28'))
  }
 }
 if(page.get('player')==='1'&&document.referrer.startsWith(location.origin+'/'))load();
 addEventListener('pagehide',()=>{if(frame){stage.replaceChildren(button);frame=null}});
})();
