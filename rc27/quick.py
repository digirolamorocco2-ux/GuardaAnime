"""Generate the small home selection from the same licensed index used for search."""
import json,re,gzip
def home(root,html):
 shelf=html.split('const collections=[')[1].split('for(const [name,anime,type]')[0]
 wanted={2224,37345,40956}
 for ids in re.findall(r'\[([0-9,]+)\]',shelf):
  wanted.update(map(int,ids.split(',')))
 assert len(wanted)>=38
 with gzip.open(root/re.search(r"const release = '(index26-[a-f0-9]{12}\.json\.gz)'",html)[1],'rt') as stream:
  raw=json.load(stream)
 selected=[];dragon=[]
 targets={str(x) for x in wanted}
 for record in raw['data']:
  if any(url.rsplit('/',1)[-1] in targets for url in record['sources'] if url.startswith('https://myanimelist.net/anime/')):
   selected.append(record)
  elif re.search(r'dragon\s*ball',' '.join([record['title'],*record.get('synonyms',[])]),re.I):
   dragon.append(record)
 selected.extend(sorted(dragon,key=lambda a:a['animeSeason'].get('year') or 9999)[:12])
 assert 45<=len(selected)<=55,len(selected)
 raw['data']=selected
 packed=json.dumps(raw,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 start=html.index(' let loading27;window.catalog27')
 end=html.index('})();',start)
 script=""" let loading27,full28=false;
 const personal28=store('readonly',bucket=>session27.active==='guest'||!session27.valid()?undefined:bucket.get(session27.active==='main'?'catalog':'catalog.'+session27.active)).catch(()=>undefined);
 window.catalog27=()=>{
  if(full28||(session27.available&&!session27.valid()))return;
  return loading27??=run(async()=>{
   const personal=await personal28;
   if(!full28&&(!session27.available||session27.valid())){
    if(valid20(personal))apply(personal);
    else await restoreBundle()
   }
  }).finally(()=>{loading27=null})
 };
 if(!session27.startedLocked){
  if(location.pathname==='/'&&!new URLSearchParams(location.search).has('catalogo')&&view==='top'){
   importDatabase(HOME_SELECTION);
   renderHome();
   status.textContent='Selezione della home pronta. Apri la ricerca per consultare il catalogo completo.';
   personal28.then(personal=>{if(valid20(personal)&&!full28&&!loading27&&session27.valid())apply(personal)});
   for(const event of ['focus','input'])$('q').addEventListener(event,window.catalog27);
   window.addEventListener('popstate',()=>{if(location.pathname.startsWith('/anime'))window.catalog27()})
  }else window.catalog27()
 }
"""
 html=html[:start]+script.replace('HOME_SELECTION',packed)+html[end:]
 html=html.replace('  localCatalog.length = 0;', '  full28=true;localCatalog.length = 0;')
 html=html.replace("async function load(){if(view==='search'", "async function load(){if(view==='search'&&$('searchSource').value==='local')window.catalog27?.();if(view==='search'")
 return html
