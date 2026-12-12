"""Generate a lean search bundle. Full relations remain in the per-title shards."""
from pathlib import Path
import gzip,sys,json,hashlib
root=Path(sys.argv[1])
raw=json.loads(gzip.decompress((root/'catalog-2026-27.json.gz').read_bytes()))
for a in raw['data']:
 a['hasRelations26']=bool(a.pop('relatedAnime',None))
 if type(a.get('score')) is dict:a['score']={'arithmeticMean':a['score'].get('arithmeticMean')}
payload=gzip.compress(json.dumps(raw,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=8,mtime=0)
digest=hashlib.sha256(payload).hexdigest()
dest='index26-'+digest[:12]+'.json.gz'
(root/dest).write_bytes(payload)
print('Index bytes',len(payload),flush=True)
for path in [root/'index.html',*root.glob('*/index.html')]:
 s=path.read_text()
 if 'id="ga17home"' not in s:continue
 def patch(before,after):
  global s
  assert before in s,before
  s=s.replace(before,after)
 patch("const release = '2026-27-rc11';","const release = '"+dest+"';")
 patch('catalog-2026-27.json.gz?v=rc11',dest)
 patch('f443ec438c30ed7e67434682caaf64010309cd9ca2474a2cb58500f82f3fa1ef',digest)
 patch('const fullRecord={duplicate24','const fullRecord={hasRelations26:r.hasRelations26,duplicate24')
 patch('const aliasesText = [...(anime.titles||[]).map(t=>t.title),...(aliases[anime.mal_id]||[]),anime.title_english,anime.title_japanese,anime.title].map(norm).filter(Boolean);',"""const aliasesText = [...new Set([...(anime.titles||[]).map(t=>t.title),...(aliases[anime.mal_id]||[]),anime.title_english,anime.title_japanese,anime.title].filter(Boolean))].map(x=>x===title(anime)?titleText:norm(x)).filter(Boolean);""")
 patch('extraMeta[anime.mal_id]?.genreIT].map(norm).filter(Boolean);','extraMeta[anime.mal_id]?.genreIT].map(tag26).filter(Boolean);')
 patch('searchWordBuckets = new Map();',"""searchWordBuckets = new Map();
 const known26=new Map();
 function tag26(value){
  if(!value)return '';
  if(!known26.has(value))known26.set(value,norm(value));
  return known26.get(value)
 }""")
 patch('const doc = {anime,titleText,aliasesText,genreText,synopsisText,words:new Set()};',r"""const all26=titleText+'\n'+aliasesText.join('\n')+'\n'+genreText.join('\n')+'\n'+synopsisText;
  const doc = {anime,titleText,aliasesText,genreText,all26,words:new Set()};""")
 patch('if (word.length > 1) { doc.words.add(word); addWord(word,doc); }','if (word.length > 1 && !doc.words.has(word)) { doc.words.add(word); addWord(word,doc); }')
 patch('if (!bucket.has(word)) bucket.set(word, new Set());','if (!bucket.has(word)) bucket.set(word, []);')
 patch('bucket.get(word).add(doc);','bucket.get(word).push(doc);')
 patch('let score = 0, titleHit = false, aliasHit = false;',"""if(!doc.all26.includes(terms[0])||!terms.every(term=>doc.all26.includes(term)))continue;
  let score = 0, titleHit = false, aliasHit = false;""")
 patch('if (terms.every(term=>[t,...doc.aliasesText,...doc.genreText,doc.synopsisText].some(f=>f.includes(term)))) score=Math.max(score,180);','score=Math.max(score,180);')
 patch('const inOrder=ids=>ids.map(id=>localCatalog.find(anime=>anime.mal_id===id)).filter(Boolean);',"""const byId26=new Map(localCatalog.map(a=>[a.mal_id,a]));
 const inOrder=ids=>ids.map(id=>byId26.get(id)).filter(Boolean);""")
 patch("e.referrerPolicy='no-referrer';e.fetchPriority='low';","e.referrerPolicy='no-referrer';e.fetchPriority='auto';")
 patch("function render(list) {\n $('grid').replaceChildren(...list.map(animeCard));","""function render(list) {
 const cards=list.map(animeCard);
 if(view==='search')for(const card of cards.slice(0,innerWidth<600?2:5)){
  const poster=card.querySelector('img.poster');
  if(poster){poster.fetchPriority='high';poster.loading='eager'}
 }
 $('grid').replaceChildren(...cards);""")
 patch("const tags=(a.genres||[]).map(x=>norm(x.name||x));", "const tags=f.genre?(a.genres||[]).map(x=>norm(x.name||x)):[];")
 patch("const norm=t=>String(t||'').normalize('NFD')",r"""const norm=t=>typeof t==='string'&&/^[a-z0-9]+(?: [a-z0-9]+)*$/.test(t)?t:String(t||'').normalize('NFD')""")
 patch("const titleText = norm(title(anime));", "const display26=title(anime),titleText = norm(display26);")
 patch("x===title(anime)?titleText:norm(x)","x===display26?titleText:norm(x)")
 patch("for (const field of [titleText,...aliasesText]) {","for (const field of [titleText,...aliasesText]) {if (!field)continue;")
 # Keep the compressed bytes in IndexedDB. A custom import keeps its own storage key.
 patch('async function bundled() {','async function bundled(cached26) {\n  let packed26;')
 patch("const response = await fetch('/"+dest+"', {signal:AbortSignal.timeout(45000)});","const response=cached26?null:await fetch('/"+dest+"',{signal:AbortSignal.timeout(45000)});")
 patch("if (!response.ok) throw Error('HTTP '+response.status);\n   const payload=await response.arrayBuffer();","if(response&&!response.ok)throw Error('HTTP '+response.status);\n   const payload=packed26=cached26||await response.arrayBuffer();")
 patch("return new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();","""const raw=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();
  if(!valid20(raw)||raw.data.length!==41546)throw Error('Archivio incompleto');
  apply(raw);
  if(packed26&&!cached26){
   try{await store('readwrite', bucket=>{bucket.delete('2026-27-rc11');return bucket.put(packed26,release)});status.textContent+=' · salvato nel browser'}
   catch{status.textContent+=' · salvataggio locale indisponibile'}
  }
 """)
 patch(".then(raw => valid20(raw)&&raw.data.length===41546 ? apply(raw) : bundled().then(data => saveCatalog(data, release)));",".then(bytes=>bytes instanceof ArrayBuffer?bundled(bytes).catch(()=>bundled()):bundled());")
 path.write_text(s)

# Prepare the index in short idle slices on catalog pages. On an immediate search,
# finish the same iterator synchronously so that results are always complete.
for path in [root/'index.html',*root.glob('*/index.html')]:
 s=path.read_text()
 if 'id="ga17home"' not in s:continue
 patch("function buildSearchIndex() {\n if (searchIndex) return;", """let work26=null,scheduled26=false;
 function buildSearchIndex(){
  if(searchIndex&&!work26)return;
  work26??=steps26();
  while(!work26.next().done){}
  work26=null
 }
 function prepare26(){
  if(!window.requestIdleCallback||scheduled26||searchIndex&&!work26)return;
  scheduled26=true;
  requestIdleCallback(deadline=>{
   scheduled26=false;
   if(document.hidden||view!=='search'||searchIndex&&!work26)return;
   const until=performance.now()+6;
   work26??=steps26();
   do{if(work26.next().done){work26=null;return}}
   while(performance.now()<until&&deadline.timeRemaining()>1);
   prepare26()
  })
 }
 function* steps26(){
 let batch26=0;""")
 patch("searchIndex.push(doc);","searchIndex.push(doc);if(++batch26%48===0)yield;")
 patch("memo20.clear();searchIndex=null;","memo20.clear();work26=null;searchIndex=null;")
 patch("async function load(){window.searchUI19?.();","async function load(){if(view==='search'&&$('searchSource').value==='local')prepare26();window.searchUI19?.();")
 patch('if (doc.genreText.includes(query))score=Math.max(score,610);',"""if(doc.genreText.includes(query)){
   const people=window.catalog24.notes[doc.anime.mal_id]?.people;
   score=Math.max(score,people?.some(p=>norm(p)===query)?1980:610)
  }""")
 path.write_text(s)
