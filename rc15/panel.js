(()=>{
let seq=0,controller;
const cache=new Map();
const original=openDetail;
openDetail=async function(item,...args){
 controller?.abort();controller=new AbortController();const signal=controller.signal;
 const token=++seq,id=Number(item?.mal_id);
 const result=await original.call(this,item,...args);
 const host=document.querySelector('#detailPage');
 if(!host||token!==seq||!Number.isSafeInteger(id)||id<1)return result;
 host.querySelector('.rc15-episodes')?.remove();
 function add(parent,tag,text){const el=document.createElement(tag);el.textContent=text;parent.append(el);return el}
 const panel=add(host,'section','');panel.className='rc15-episodes';
 add(panel,'h2','Episodi');
 const status=add(panel,'p','Caricamento…');status.setAttribute('role','status');
 try{
  let data=cache.get(id);
  if(!data){const res=await fetch('/episode-catalog/'+id+'.json',{signal});if(!res.ok)throw Error();data=await res.json();if(!Array.isArray(data.episodes)||data.anime_id!==id)throw Error();if(cache.size>=30)cache.delete(cache.keys().next().value);cache.set(id,data);}
  if(token!==seq||!panel.isConnected)return result;
  if(data.anime_id!=null&&data.anime_id!==id)throw Error();
  const rows=data.episodes.filter(e=>Number.isSafeInteger(e?.mal_id)&&e.mal_id>0);
  if(!rows.length)throw Error();
  status.textContent=rows.length+' episodi censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video';
  const search=add(panel,'input','');search.type='search';search.placeholder='Cerca episodio o titolo';search.setAttribute('aria-label','Cerca episodio');
  const filter=add(panel,'select','');filter.setAttribute('aria-label','Disponibilità');
  for(const [v,t] of [['all','Tutti gli episodi'],['official','Link ufficiali']]){const o=add(filter,'option',t);o.value=v;}
  const official=e=>/^https:\/\/www\.(youtube\.com\/watch\?v=|crunchyroll\.com\/it\/watch\/)/.test(e.url);
  const key='guardaanime.progress.'+id;
  let progress=null;try{progress=JSON.parse(localStorage.getItem(key));}catch{}
  const resume=add(panel,'p',progress?'Ultimo episodio aperto: '+progress.number:'Nessun episodio aperto');
  const list=add(panel,'div','');list.setAttribute('aria-live','polite');const more=add(panel,'button','Mostra altri episodi');
  let visible=rows;
  let i=0;
  function show(){
   for(const e of visible.slice(i,i+20)){
    const row=add(list,'article','');add(row,'strong','Episodio '+e.mal_id);
    const title=add(row,'span',e.title||'Titolo non disponibile');
    if(/^https:\/\/www\.(youtube\.com\/watch\?v=|crunchyroll\.com\/it\/watch\/)/.test(e.url)){
     const a=add(title,'a','Apri su '+e.provider+' ↗');a.href=e.url;a.target='_blank';a.rel='noopener noreferrer';a.addEventListener('click',()=>{try{localStorage.setItem(key,JSON.stringify({number:e.mal_id,at:Date.now()}));}catch{} resume.textContent='Ultimo episodio aperto: '+e.mal_id;});
    }
    i++;
   }
   more.hidden=i>=visible.length;status.textContent=visible.length+' episodi corrispondenti su '+rows.length+' censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video';
  }
  function refresh(){const q=search.value.trim().toLowerCase();visible=rows.filter(e=>(filter.value!=='official'||official(e))&&(!q||String(e.mal_id)===q||String(e.title||'').toLowerCase().includes(q)));i=0;list.replaceChildren();if(!visible.length)add(list,'p','Nessun episodio corrispondente.');show();}
  search.addEventListener('input',refresh);filter.addEventListener('change',refresh);more.onclick=show;refresh();
 }catch{
  if(signal.aborted||token!==seq)return result;
  status.textContent=Number.isInteger(item.episodes)&&item.episodes>0?item.episodes+' episodi indicati nel catalogo. Titoli non disponibili.':'Elenco episodi non disponibile.';
 }
 return result;
};
})();
