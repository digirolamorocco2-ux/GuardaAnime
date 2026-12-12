(()=>{
'use strict';
const S=window.session27;
if(!S?.valid())return;
const $=s=>document.querySelector(s),v=$('video[data-slug]'),home=$('#ga17home .pick19'),profile=$('.profile19'),catalog=$('.night21');
if(!v&&!profile&&!catalog&&!home)return;
const list=FILMS27,key='ga.lineup27';
const films=new Map(list.map(f=>[f.slug,f]));
const read=k=>{try{return JSON.parse(gaStore27.getItem(k))}catch{return null}};
const el=(tag,text,cls)=>{const a=document.createElement(tag);if(text)a.textContent=text;if(cls)a.className=cls;return a};
const url=f=>'/local-video/'+(f.slug==='morevna-3'?'index':f.slug)+'.html';
const a=(title,f,cls='')=>{const x=el('a',title,'b27 '+cls);x.href=url(f);return x};
const button=(text,action)=>{const b=el('button',text,'b27');b.type='button';b.onclick=action;return b};
const time=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
function get(){
 try{
  const ids=JSON.parse(gaTemp27.getItem(key));
  return Array.isArray(ids)?[...new Set(ids)].map(id=>films.get(id)).filter(Boolean):[]
 }catch{return []}
}
function save(items){
 if(items.length)gaTemp27.setItem(key,JSON.stringify(items.map(f=>f.slug)));
 else gaTemp27.removeItem(key)
}
function show(){
 document.querySelectorAll('.lineup27').forEach(n=>n.remove());
 const items=get(),index=v?items.findIndex(f=>f.slug===v.dataset.slug):-1;
 if(!items.length||v&&index<0)return;
 const panel=el('section',null,'lineup27'),bar=el('div',null,'head27');
 const done=f=>!!read('ga.done.'+f.slug),count=items.filter(done).length;
 const active=v?items[index]:items.find(f=>!done(f))||items[0];
 const next=v?items.slice(index+1).find(f=>!done(f))||items.find(f=>!done(f)&&f!==active):active;
 const duration=items.reduce((n,f)=>n+f.duration,0);
 const caption=el('div',null,'lineTitle27');
 caption.append(el('div',v?'IN PROGRAMMA  /  '+(index+1)+' DI '+items.length:'IL TUO PROGRAMMA  /  '+time(duration),'cap27'));
 caption.append(el('strong',v?active.title:count===items.length?'Serata completata':active.title));
 bar.append(caption);
 if(next)bar.append(a(v?'Prossimo →':count===items.length?'Rivedi':'Continua',next,'primary27'));
 else if(v&&count===items.length){const back=el('a','Torna al profilo','b27 primary27');back.href='/profilo/';bar.append(back)}
 const details=el('details'),summary=el('summary','Scaletta · '+count+' di '+items.length+' visti');
 details.append(summary);
 for(const [i,f] of items.entries()){
  const line=el('div',null,'step27'),name=a((i+1)+'  ·  '+f.title,f);
  if(i===index)name.setAttribute('aria-current','page');
  name.append(el('small',(done(f)?'✓  ':'')+time(f.duration)));line.append(name);
  if(i>0){
   const up=button('↑',()=>{[items[i-1],items[i]]=[items[i],items[i-1]];save(items);show();const box=$('.lineup27 details');if(box){box.open=true;box.querySelectorAll('a')[i-1]?.focus()}});
   up.setAttribute('aria-label','Sposta prima '+f.title);line.append(up)
  }
  details.append(line)
 }
 const leave=button('Chiudi la serata',()=>{save([]);show()});
 details.append(leave);panel.append(bar,details);
 if(v){
  const slot=$('.controlsPlayer19')||v;slot.after(panel);
  if(next)panel.querySelector('summary').textContent+=' · Poi '+next.title;
  if(v.ended)panel.setAttribute('role','status')
 }else if(profile)profile.querySelector('.quick27').after(panel);
 else if(catalog)catalog.before(panel);
 else if(home)home.before(panel)
}
if(catalog){
 const queue=$('.queue21');
 const sync=()=>{
  const selected=[...queue.querySelectorAll('a')].map(x=>{
   const name=x.pathname.split('/').pop().replace(/\.html$/,'')||'index';
   return films.get(name==='index'?'morevna-3':name)
  }).filter(Boolean);
  if(!selected.length||queue.querySelector('.start27'))return;
  const start=a('Inizia la serata',selected[0],'primary27 start27');
  start.onclick=()=>save(selected);
  for(const entry of queue.querySelectorAll('a'))entry.addEventListener('click',()=>save(selected));
  queue.prepend(start)
 };
 new MutationObserver(sync).observe(queue,{childList:true})
}
if(v){
 v.addEventListener('ended',show);
 $('.mark19')?.addEventListener('click',show)
}
if(profile){
 const night=$('.night27');
 const make=button('Crea un programma',()=>location.assign('/local-video/catalogo.html?serata=1'));
 const txt=el('div',null,'create27');txt.append(el('span','Più corti in 10, 20, 30, 45 o 60 minuti'),make);
 night.append(txt)
}
if(catalog&&new URLSearchParams(location.search).get('serata')==='1'){
 catalog.open=true;
 requestAnimationFrame(()=>{catalog.scrollIntoView({block:'center'});catalog.querySelector('select')?.focus({preventScroll:true})})
}
show();addEventListener('pageshow',e=>{if(e.persisted&&S.valid())show()});
})();
