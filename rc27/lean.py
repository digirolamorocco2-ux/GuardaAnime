import base64,gzip,hashlib,json,re
def generate(root):
 old=root/re.search(r"const release = '(index26-[a-f0-9]{12}\.json\.gz)'",(root/'index.html').read_text())[1]
 before=hashlib.sha256(old.read_bytes()).hexdigest()
 with gzip.open(old,'rt') as stream:
  original=json.load(stream)
 rows=original.pop('data')
 assert len(rows)==41546
 def encode(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
 # Valid JSON, one batch per line. All original metadata, credits and records preserved.
 head=encode(original)[:-1]+(',' if original else '')+'"data":['
 blocks=[encode(rows[i:i+200])[1:-1] for i in range(0,len(rows),200)]
 payload=gzip.compress((head+'\n'+',\n'.join(blocks)+'\n]}').encode(),compresslevel=6,mtime=0)
 after=hashlib.sha256(payload).hexdigest()
 new=root/('index26-'+after[:12]+'.json.gz')
 if not new.exists():new.write_bytes(payload)
 parts=[]
 for pos in range(0,len(payload),384000):
  chunk=payload[pos:pos+384000]
  name='catalog-'+hashlib.sha256(chunk).hexdigest()+'.json'
  (root/name).write_text(json.dumps(base64.b64encode(chunk).decode('ascii')))
  parts.append('/'+name)
 return before,after,parts
def patch(text,pair):
 if 'const release = \'index26-' not in text:return text
 before,after,parts=pair
 text=text.replace(before,after).replace(before[:12],after[:12])
 text=text.replace("bucket.delete('2026-27-rc11');","bucket.delete('2026-27-rc11');bucket.delete('index26-"+before[:12]+".json.gz');")
 # Only decode the generated, checksummed bundle in batches. Manual imports use the original validator.
 old="const raw=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();"
 assert old in text
 text=text.replace(old,r"""step36="lettura delle schede";
  const plain=stream.pipeThrough(new DecompressionStream('gzip'));
  const raw={data:[]};
  if(typeof TextDecoderStream==='undefined')Object.assign(raw,await new Response(plain).json());
  else {
   const reader=plain.pipeThrough(new TextDecoderStream()).getReader();
   let buffer='',header=false;
   for(;;){
    const chunk=await reader.read();
    if(chunk.done)break;
    buffer+=chunk.value;
    let end;
    while((end=buffer.indexOf('\n'))!==-1){
     const line=buffer.slice(0,end);buffer=buffer.slice(end+1);
     if(!header){Object.assign(raw,JSON.parse(line+']}'));header=true;continue}
     raw.data.push(...JSON.parse('['+(line.endsWith(',')?line.slice(0,-1):line)+']'));
    }
   }
   if(buffer!==']}')throw Error('Archivio incompleto');
  }""")
 text=text.replace('const doc = {anime,titleText,aliasesText,genreText,all26,words:new Set()};','const doc={anime,titleText,aliasesText,genreText,all26};const words28=new Set();')
 text=text.replace('!doc.words.has(word)','!words28.has(word)').replace('doc.words.add(word)','words28.add(word)')
 text=text.replace('doc.words.has(term)',"term.length>1&&[doc.titleText,...doc.aliasesText].some(t=>t.split(' ').includes(term))")
 text=text.replace('function importDatabase(raw){','function importDatabase(raw){const tags28=new Map();function genre28(name){if(!tags28.has(name))tags28.set(name,{name});return tags28.get(name)}')
 text=text.replace("r.tags.filter(x=>typeof x==='string'):[]).map(name=>({name}))","r.tags.filter(x=>typeof x==='string'):[]).map(genre28)")
 text=text.replace("if(!valid20(raw)||raw.data.length!==41546)", """step36='verifica delle schede';
  if(!valid20(raw)||raw.data.length!==41546)""")
 text=text.replace("  apply(raw);\n  if(packed26", "  step36='preparazione dei titoli';apply(raw);step36='salvataggio';\n  if(packed26")
 # Rebuild the same gzip file in small transfers, keeping the original integrity check.
 hook='async function bundled(cached26) {'
 fallback="""let step36='';
 async function bundled(cached26){
  const area=document.getElementById('status');
  const hint=document.getElementById('indexHint36');
  if(hint?.remove)hint.remove();
  step36=cached26?'lettura locale':'download';
  try{return await load36(cached26)}
  catch(e){
   if(!cached26&&area&&area.after&&document.createElement){
    const reason=document.createElement('small');
    reason.id='indexHint36';
    reason.style.cssText='display:block;margin:6px 0;line-height:1.55';
    const kind=e.name==='TimeoutError'?'tempo scaduto':e.name==='SyntaxError'?'formato inatteso':e.name==='RangeError'?'limite del browser':e.name==='ReferenceError'?'riferimento mancante':e.name==='TypeError'?'dati o connessione':'controllo non riuscito';
    reason.textContent='Fase interrotta · '+step36+' ('+kind+').';
    area.after(reason)
   }
   throw e
  }
 }
 async function load36(cached26){
  if(cached26)return unpack33(cached26);
  try{return await unpack33()}
  catch(first){
   if(step36==='preparazione dei titoli'||step36==='verifica delle schede')throw first;
   step36='recupero';
   const files=PARTS33;
   let cursor=0,stopped=false,finished=0;
   const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
   async function piece(path,retry){
    const res=await fetch(path,{cache:retry?'reload':'default',signal:AbortSignal.timeout(15000)});
    if(!res.ok)throw first;
    const raw=await res.json();
    if(typeof raw!=='string'||raw.length>512000)throw first;
    const str=atob(raw),out=new Uint8Array(str.length);
    for(let i=0;i<str.length;i++)out[i]=str.charCodeAt(i);
    if(path!=='/catalog-'+await hash(out)+'.json')throw first;
    return out
   }
   const chunks=[];
   async function loadPart(){
    while(!stopped&&cursor<files.length){
     const n=cursor++;
     try{chunks[n]=await piece(files[n],false)}
     catch{
      if(stopped)return;
      try{chunks[n]=await piece(files[n],true)}
      catch(err){if(!stopped)step36='recupero della parte '+(n+1)+' di '+files.length;stopped=true;throw err}
     }
     if(stopped)return;
     const progress=document.getElementById('status');
     if(progress)progress.textContent='Recupero catalogo · '+(++finished)+' / '+files.length
    }
   }
   await Promise.all([loadPart(),loadPart(),loadPart()]);
   const bytes=await new Blob(chunks).arrayBuffer();
   step36="controllo dell’archivio";
   const digest=await hash(bytes);
   if(digest!=='DIGEST33')throw first;
   return unpack33(bytes,true)
  }
 }
 async function unpack33(cached26,recovered35=false) {""".replace('PARTS33',json.dumps(parts)).replace('DIGEST33',after)
 return text.replace(hook,fallback).replace('if(packed26&&!cached26){','if(packed26&&(!cached26||recovered35)){')
