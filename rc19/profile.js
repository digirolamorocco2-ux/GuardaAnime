(()=>{
 const root=document.querySelector('.rc14-section'),form=root?.querySelector('form');
 const get=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
 const initials=name=>(name||'').trim().split(/\s+/).slice(0,2).map(s=>Array.from(s)[0]||'').join('').toUpperCase()||'GA';
 const quick=E('a',initials(get('ga.profile')?.name),'avatar19');
 quick.href='/profilo';quick.setAttribute('aria-label','Apri il profilo');document.querySelector('.bar18').append(quick);
 if(!form)return;
 root.classList.add('profile19');
 const films=JSON.parse($('data19').textContent);
 const panel=E('div',null,'intro19'),circle=E('div',null,'circle19'),bio=E('div'),name=E('h1'),caption=E('span','Profilo su questo dispositivo');
 bio.append(caption,name);panel.append(circle,bio);root.prepend(panel);
 const choices=E('fieldset');choices.append(E('legend','Copertina del profilo'));
 const themes=[['Notte','scene504'],['Nuvole','pepper'],['Montagna','llama']];
 let chosen=themes.findIndex(t=>t[1]===get('ga.cover19'));if(chosen<0)chosen=0;
 function preview(){
  panel.style.backgroundImage='linear-gradient(90deg,#141023 0%,#18112dda 36%,#21153035 95%),url(/cinema18/'+themes[chosen][1]+'.webp)';
  const label=form.elements.name.value.trim();name.textContent=label||'Il mio spazio';circle.textContent=initials(label);
 }
 themes.forEach(([text,id],i)=>{
  const label=E('label'),radio=E('input');radio.type='radio';radio.value=id;radio.name='cover';radio.checked=i===chosen;
  radio.onchange=()=>{chosen=i;preview()};label.append(radio,document.createTextNode(text));choices.append(label)
 });
 form.querySelector('button').before(choices);
 form.elements.name.oninput=preview;preview();
 form.addEventListener('submit',()=>{try{localStorage.setItem('ga.cover19',JSON.stringify(themes[chosen][1]));quick.textContent=initials(form.elements.name.value)}catch{}});
 const settings=E('div',null,'settings19');form.before(settings);settings.append(settings.previousElementSibling,form);
 const privacy=settings.nextElementSibling;if(privacy?.tagName==='P')settings.append(privacy);
 const stats=root.querySelector('.stats19');panel.after(stats);
 const recent=E('div',null,'recent19');stats.after(recent);
 function refresh(){
  recent.replaceChildren();
  const saved=films.filter(f=>get("ga.watch."+f.slug)===1);
  const active=films.filter(f=>get('ga.video.'+f.slug)?.time>=2).sort((a,b)=>get('ga.video.'+b.slug).at-get('ga.video.'+a.slug).at);
  recent.append(E('h2',active.length?'Riprendi la visione':saved.length?'La mia lista':'Da scoprire'));
  for(const f of (active.length?active:saved.length?saved:films.filter(f=>!get('ga.done.'+f.slug))).slice(0,3)){
   const a=E('a'),img=E('img'),t=E('div'),p=get('ga.video.'+f.slug);
   a.href='/local-video/'+(f.slug==='morevna-3'?'index':f.slug)+'.html';img.src='/local-video/'+f.poster;img.alt='';
   t.append(E('strong',f.title),E('small',f.info));
   if(p?.time>=2){const bar=E('progress');bar.max=f.duration;bar.value=p.time;t.append(bar)}
   a.append(img,t);recent.append(a)
  }
  if(recent.children.length===1)recent.append(E('p','Hai visto tutti i corti della raccolta.'));
 }
 refresh();window.addEventListener('pageshow',refresh);window.addEventListener('popstate',refresh);
})();
(()=>{
 const data=document.getElementById('seriesData20');
 if(!data)return;
 const all=JSON.parse(data.textContent);
 const get=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{}};
 const node=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n};
 const targets=[];
 for(const spot of [document.querySelector('#ga17home .pick19'),document.querySelector('.profile19 .recent19')]){
  if(!spot)continue;
  const section=node('section');section.className='series20';section.hidden=true;
  const header=node('header'),browse=node('a','Guida episodi →');
  browse.href='/local-video/episodi.html';
  header.append(node('h2','Serie che segui'),browse);
  const items=node('div');items.className='items20';section.append(header,items);
  spot.before(section);targets.push([section,items])
 }
 function render(){
  const followed=all.filter(s=>get('ga.follow20.'+s.id)).sort((a,b)=>get('ga.follow20.'+b.id)-get('ga.follow20.'+a.id));
  for(const [section,items] of targets){
   section.hidden=!followed.length;items.replaceChildren();
   for(const s of followed){
    const raw=get('ga.seen.'+s.id),n=Math.min(s.n,new Set(Array.isArray(raw)?raw.filter(Number.isSafeInteger):[]).size);
    const card=node('a'),bar=node('progress');bar.max=s.n;bar.value=n;
    bar.setAttribute('aria-label','Progresso '+s.name);
    card.href='/local-video/episodi.html?serie='+s.id+(n<s.n?'&prossimo=1':'');
    card.append(node('strong',s.name),node('small',n+' di '+s.n+' visti'+(s.links?' · '+s.links+' link':' · Solo schede')),bar,node('span',n===s.n?'Rivedi la guida →':n?'Primo da vedere →':'Inizia la guida →'));
    items.append(card)
   }
  }
 }
 render();window.addEventListener('pageshow',render);
 window.addEventListener('storage',e=>{if(!e.key||/^ga\.(seen\.|follow20\.)/.test(e.key))render()});
})();
