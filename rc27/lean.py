import gzip,hashlib,json,re
def generate(root):
 old=root/re.search(r"const release = '(index26-[a-f0-9]{12}\.json\.gz)'",(root/'index.html').read_text())[1]
 before=hashlib.sha256(old.read_bytes()).hexdigest()
 with gzip.open(old,'rt') as stream:
  original=json.load(stream)
 rows=original.pop('data')
 assert len(rows)==41546
 def encode(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
 # Valid JSON, one batch per line. All original metadata, credits and records preserved.
 head=encode(original)[:-1]+',"data":['
 blocks=[encode(rows[i:i+200])[1:-1] for i in range(0,len(rows),200)]
 payload=gzip.compress((head+'\n'+',\n'.join(blocks)+'\n]}').encode(),compresslevel=6,mtime=0)
 after=hashlib.sha256(payload).hexdigest()
 new=root/('index26-'+after[:12]+'.json.gz')
 if not new.exists():new.write_bytes(payload)
 return before,after
def patch(text,pair):
 if 'const release = \'index26-' not in text:return text
 before,after=pair
 text=text.replace(before,after).replace(before[:12],after[:12])
 text=text.replace("bucket.delete('2026-27-rc11');","bucket.delete('2026-27-rc11');bucket.delete('index26-"+before[:12]+".json.gz');")
 # Only decode the generated, checksummed bundle in batches. Manual imports use the original validator.
 old="const raw=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();"
 assert old in text
 text=text.replace(old,r"""const plain=stream.pipeThrough(new DecompressionStream('gzip'));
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
     if(!header){header=true;continue}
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
 return text
