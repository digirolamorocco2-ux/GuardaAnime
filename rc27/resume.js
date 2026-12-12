 const status=E('p',null,'notice281');status.setAttribute('role','status');recent.after(status);
 const position=f=>get('ga.video.'+f.slug);
 const hidden=f=>position(f)?.at&&position(f).at===get('ga.hide28.'+f.slug);
 const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
 let expanded=false;
 function refresh(){
  recent.replaceChildren();
  const saved=films.filter(f=>get('ga.watch.'+f.slug)===1);
  const started=films.filter(f=>{const p=position(f);return p?.time>=2&&p.time<p.duration-3}).sort((a,b)=>position(b).at-position(a).at);
  const active=started.filter(f=>!hidden(f)),other=started.filter(hidden);
  function card(f,parent,control=false){
   const row=E('div',null,'row281'),a=E('a'),img=E('img'),t=E('div'),p=position(f);
   a.href='/local-video/'+(f.slug==='morevna-3'?'index':f.slug)+'.html';img.src='/local-video/'+f.poster;img.alt='';img.loading='lazy';
   t.append(E('strong',f.title));
   if(p?.time>=2&&p.time<p.duration-3){
    const bar=E('progress');bar.max=p.duration;bar.value=p.time;bar.setAttribute('aria-label','Progresso di '+f.title);
    t.append(E('small',clock(p.time)+' di '+clock(p.duration)),bar)
   }else t.append(E('small',f.info));
   a.append(img,t);row.append(a);parent.append(row);
   if(!control||!p?.at)return;
   const restore=hidden(f);
   const button=E('button',restore?'Mostra':'Nascondi','toggle281');
   button.type='button';button.setAttribute('aria-label',button.textContent+' '+f.title+' in Riprendi');
   button.onclick=()=>{
    try{
     if(restore)window.gaStore27.removeItem('ga.hide28.'+f.slug);
     else window.gaStore27.setItem('ga.hide28.'+f.slug,JSON.stringify(p.at))
    }catch{status.textContent='Impossibile salvare la modifica.';return}
    expanded=restore;
    refresh();window.dispatchEvent(new Event('resume281'));
    status.textContent=f.title+(restore?' è di nuovo in Riprendi.':' nascosto. Il punto di ripresa resta salvato.');
    const focus=recent.querySelector('.toggle281')||recent.querySelector('summary')||recent.querySelector('a');
    focus?.focus({preventScroll:true})
   };
   row.append(button)
  }
  function section(title,list,key){
   const heading=E('div',null,'head281'),all=E('a','Tutti ('+list.length+') →');
   all.href='/local-video/catalogo.html?tipo='+key;all.setAttribute('aria-label',title+' · Vedi tutti');
   heading.append(E('h2',title),all);recent.append(heading);
   for(const f of list.slice(0,3))card(f,recent,key==='resume')
  }
  if(active.length)section('Riprendi la visione',active,'resume');
  if(other.length){
   const more=E('details',null,'hidden281');more.open=expanded;
   more.append(E('summary','Nascosti da Riprendi ('+other.length+')'));
   for(const f of other)card(f,more,true);
   recent.append(more)
  }
  if(saved.length)section('La mia lista',saved,'saved');
  if(!active.length&&!saved.length){
   recent.append(E('h2','Da scoprire'));
   const available=films.filter(f=>!get('ga.done.'+f.slug)&&!hidden(f)).slice(0,3);
   for(const f of available)card(f,recent);
   if(!available.length)recent.append(E('p','Hai esplorato tutta la raccolta.'))
  }
 }
 refresh();window.addEventListener('pageshow',refresh);window.addEventListener('popstate',refresh);
 window.addEventListener('storage',e=>{if(/ga\.(video|watch|hide28)\./.test(e.key||''))refresh()});
