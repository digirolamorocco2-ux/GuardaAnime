(()=>{
let seq=0;
const original=openDetail;
openDetail=async function(item,...args){
 const token=++seq,id=Number(item?.mal_id),host=document.querySelector('#detailPage');
 host.querySelector('.rc15-episodes')?.remove();
 const result=await original.call(this,item,...args);
 if(token!==seq||!Number.isSafeInteger(id)||id<1)return result;
 function add(parent,tag,text){const el=document.createElement(tag);el.textContent=text;parent.append(el);return el}
 const panel=add(host,'section','');panel.className='rc15-episodes';
 add(panel,'h2','Episodi');
 const status=add(panel,'p','Caricamento…');
 try{
  const res=await fetch('/episode-catalog/'+id+'.json');
  if(!res.ok)throw Error();
  const data=await res.json();
  if(token!==seq||!panel.isConnected)return result;
  if(data.anime_id!=null&&data.anime_id!==id)throw Error();
  const rows=data.episodes.filter(e=>Number.isSafeInteger(e?.mal_id)&&e.mal_id>0);
  if(!rows.length)throw Error();
  status.textContent=rows.length+' episodi censiti'+(data.complete?'':' · elenco parziale')+' · Metadati, non video';
  const list=add(panel,'div',''),more=add(panel,'button','Mostra altri episodi');
  let i=0;
  function show(){
   for(const e of rows.slice(i,i+20)){
    const row=add(list,'article','');add(row,'strong','Episodio '+e.mal_id);
    const title=add(row,'span',e.title||'Titolo non disponibile');
    if(/^https:\/\/www\.(youtube\.com\/watch\?v=|crunchyroll\.com\/it\/watch\/)/.test(e.url)){
     const a=add(title,'a','Apri su '+e.provider+' ↗');a.href=e.url;a.target='_blank';a.rel='noopener noreferrer';
    }
    i++;
   }
   more.hidden=i>=rows.length;
  }
  more.onclick=show;show();
 }catch{
  status.textContent=Number.isInteger(item.episodes)&&item.episodes>0?item.episodes+' episodi indicati nel catalogo. Titoli non disponibili.':'Elenco episodi non disponibile.';
 }
 return result;
};
})();
