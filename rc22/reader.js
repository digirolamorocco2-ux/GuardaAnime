(()=>{
 const $=s=>document.querySelector(s),el=(tag,text)=>{const a=document.createElement(tag);a.textContent=text||'';return a};
 const read=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}},save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
 const books=JSON.parse($('#book22').textContent),params=new URLSearchParams(location.search);
 const link=(text,url)=>{const a=el('a',text);a.href=url;return a};
 const ep=Number(params.get('ep')),item=Number.isInteger(ep)&&books[ep-1];
 const photo=(url)=>{const img=el('img');img.src=url;img.alt='';img.loading='lazy';return img};
 const langs={it:'Italiano',en:'English',fr:'Français',de:'Deutsch',es:'Español',pt:'Português'};
 if(!item){
  for(const [i,b] of books.entries()){
   const n=i+1,pos=read('ga.page22.'+n),a=link('','?ep='+n);
   a.append(photo('it-'+n+'-1.jpg'),el('small','EP. '+String(n).padStart(2,'0')+(pos?' · Pag. '+pos:n>16?' · Nuovo':'')),el('strong',b.title));
   $('.books22').append(a);
   const p=el('p','Ep. '+n+' · '+b.langs.it.credit+' ');p.append(link('Originale ↗',b.langs.it.url));$('#authors22').append(p)
  }
  const last=read('ga.book22');
  if(Number.isInteger(last)&&books[last-1]){const go=$('#continue22');go.href='?ep='+last;go.textContent='Riprendi l’episodio '+last+' →'}
  for(const [title,entries] of [['Caminandes',[['caminandes-1','01 · Llama Drama','jpg'],['caminandes-2','02 · Gran Dillama','jpg'],['caminandes-3','03 · Llamigos','webp']]],['Pepper & Carrot · Motion comic',[['pepper-carrot-6','06 · La gara delle pozioni','webp']]],['Morevna',[['index','03 · Morevna','webp']]]]){
   const group=el('div');group.append(el('h3',title));
   for(const [slug,name,ext] of entries){
    const id=slug==='index'?'morevna-3':slug,seen=read('ga.done.'+id),pos=read('ga.video.'+id);
    const a=link('','/local-video/'+slug+'.html');
    a.append(photo(slug==='index'?'/cinema18/scene519.webp':slug==='pepper-carrot-6'?'/cinema18/pepper.webp':'/local-video/'+slug+'.'+ext),el('strong',name),el('small',seen?'✓ Visto':pos?'Riprendi':'Guarda →'));group.append(a)
   }
   $('#shows22').append(group)
  }
  return
 }
 $('#library22').hidden=true;$('#reader22').hidden=false;
 const [episodes,language]=document.querySelectorAll('.toolbar22 select');
 books.forEach((b,i)=>episodes.add(new Option((i+1)+' · '+b.title,i+1)));
 episodes.value=ep;episodes.onchange=()=>location.assign('?ep='+episodes.value+'&p=1&lang='+language.value);
 for(const code of Object.keys(item.langs))language.add(new Option(langs[code],code));
 const lang=[params.get('lang'),read('ga.comiclang22'),read('ga.lang21'),'it'].find(l=>Object.hasOwn(item.langs,l));
 language.value=lang;
 const entry=item.langs[lang],total=entry.pages.length-2;
 let page=Number(params.get('p')||read('ga.page22.'+ep)||1);
 if(!Number.isInteger(page)||page>total||page<1)page=1;
 const title=ep+' · '+item.title;
 const bar=el('progress');bar.className='progress23';bar.max=total;bar.value=page;bar.setAttribute('aria-label','Pagina corrente');$('.toolbar22').after(bar);
 $('#reader22 h1').textContent=title;document.title=title+' | Pepper & Carrot · GuardaAnime';
 const paper=$('#paper22'),img=el('img');
 img.alt='Pepper & Carrot · '+title+' · '+langs[lang]+' · Pagina '+page;img.lang=lang;
 if(page===1)paper.append(photo(entry.pages[0]));
 paper.append(img);
 if(page===total)paper.append(photo(entry.pages.at(-1)));
 img.onload=()=>{save('ga.page22.'+ep,page);save('ga.book22',ep)};
 img.onerror=()=>paper.append(el('p','Pagina non disponibile. Ricarica per riprovare.'));
 img.src=entry.pages[page];
 const url=(n,i)=>'?ep='+n+'&p='+i+'&lang='+lang;
 language.onchange=()=>{save('ga.comiclang22',language.value);location.replace('?ep='+ep+'&p='+page+'&lang='+language.value)};
 $('#zoom22').onclick=e=>{const on=paper.classList.toggle('zoom22');e.target.setAttribute('aria-pressed',String(on));e.target.textContent=on?'Adatta':'Ingrandisci'};
 $('.pages22 output').textContent=page+' / '+total;
 const prev=$('#prev22'),next=$('#next22');
 prev.href=page>1?url(ep,page-1):ep>1?url(ep-1,(books[ep-2].langs[lang]||books[ep-2].langs.it).pages.length-2):'./';
 next.href=page<total?url(ep,page+1):ep<books.length?url(ep+1,1):'./';
 if(page===total)next.textContent=ep===books.length?'Fine ✓':'Ep. '+(ep+1)+' →';
 $('#credit22').append(el('p',entry.credit),link('Fonte originale ↗',entry.url));
 if(ep===6)$('#credit22').append(el('p'),link('▶ Guarda il motion comic','/local-video/pepper-carrot-6.html'));
 let start;
 paper.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
 paper.addEventListener('touchend',e=>{
  if(!start||paper.classList.contains('zoom22')||window.visualViewport?.scale>1)return;
  const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY;start=null;
  if(Math.abs(dx)>75&&Math.abs(dx)>2*Math.abs(dy))(dx<0?next:prev).click()
 },{passive:true});
 document.addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select,button,input')||paper.classList.contains('zoom22'))return;
  if(e.key==='ArrowRight')next.click();if(e.key==='ArrowLeft')prev.click()});
})();
