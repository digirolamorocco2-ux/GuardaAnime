import re,json
def prepare(src,root):
 s=(root/'index.html').read_text()
 entries,_=json.JSONDecoder().raw_decode(s.split('const entries=')[1])
 rows=[]
 for series in entries:
  for item in series.get('episodes') or ([series] if series.get('id') else []):
   key={'Plunderer':'plunderer','Fire Force':'fire-force'}.get(item.get('series'),'hikari')
   name=item.get('series') or series['title']
   assert re.fullmatch('[a-zA-Z0-9_-]{11}',item['id'])
   rows.append(dict(name=name,series=key,id=item['id'],number=item['episode'],season=item.get('season') or 1,subtitle=item.get('title','') if key=='hikari' else '',tag=series['lang'],guide=2224 if key=='hikari' else None))
 assert len(rows)==21
 dest=root/'guarda';dest.mkdir(exist_ok=True)
 (dest/'index.html').write_text((src/'watch.html').read_text())
 return rows
def replace(s):
 if '<dialog id="legalStream">' not in s:return s
 start=s.index('<dialog id="legalStream">')
 end=s.index('</script>',s.index('const entries=',start))+9
 s=s[:start]+"""<script>(()=>{
 function navigate(url){
  try{gaTemp27.setItem('ga.return28',JSON.stringify({url:location.pathname+location.search+location.hash,at:Date.now(),scroll:scrollY}))}catch{}
  if(url.includes('player=1'))try{gaTemp27.setItem('ga.intent283',JSON.stringify({url,at:Date.now()}))}catch{}
  location.assign(url)
 }
 document.getElementById('legalOpen').onclick=()=>navigate('/guarda/');
 const first=document.getElementById('feature-stream');
 if(first)first.onclick=()=>navigate('/local-video/episodi.html?serie=2224&tipo=link');
 document.addEventListener('startOfficial19',e=>navigate('/guarda/?serie='+(e.detail==='Plunderer'?'plunderer':'fire-force')+'&ep=1&player=1'));
 addEventListener('pageshow',()=>{
  try{
   const info=JSON.parse(gaTemp27.getItem('ga.return28'));
   if(!info||info.url!==location.pathname+location.search+location.hash||Date.now()-info.at>3600000)return;
   gaTemp27.removeItem('ga.return28');
   let moved=false;const cancel=()=>{moved=true};
   for(const event of ['wheel','touchstart','keydown','pointerdown'])addEventListener(event,cancel,{once:true,passive:true});
   const restore=()=>{if(!moved&&Number.isFinite(info.scroll))scrollTo({top:info.scroll,behavior:'instant'})};
   requestAnimationFrame(restore);setTimeout(restore,450);setTimeout(restore,1200)
  }catch{}
 })
})();</script>"""+s[end:]
 s=s.replace("watch.onclick=()=>{$('legalOpen').click();};","""watch.onclick=()=>{
  if(a.mal_id===2224)location.assign('/local-video/episodi.html?serie=2224');
  else document.dispatchEvent(new CustomEvent('startOfficial19',{detail:a.mal_id===37345?'Plunderer':'Fire Force'}))
 };""")
 return s

def guides(root):
 s=(root/'index.html').read_text()
 series=json.loads(re.search('id="seriesData20">(.*?)</script>',s,re.S)[1])
 out=[]
 for entry in series:
  if not entry['links'] or entry['id']==2224:continue
  rows=json.loads((root/'episode-catalog'/f"{entry['id']}.json").read_text())['episodes']
  links=[x for x in rows if re.fullmatch(r'https://www\.crunchyroll\.com/(?:(?:it|es|id)/)?watch/[A-Z0-9]+/[a-z0-9-]+',x.get('url') or '')]
  assert len(links)==entry['links']
  out.append({**entry,'start':links[0]['mal_id']})
 assert len(out)==8 and sum(x['links'] for x in out)==108
 return out
