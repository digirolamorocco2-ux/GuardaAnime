"""Simulate an archive with no optional metadata, a malformed schema and a rendering error."""
import gzip,json,tempfile,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rc27.lean import generate,patch

with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 file='index26-0123456789ab.json.gz'
 (root/file).write_bytes(gzip.compress(json.dumps({'data':[{'title':'Vento','sources':[]}]*41546}).encode()))
 script="""const release = 'index26-0123456789ab.json.gz';
async function bundled(cached26) {
  const packed26=cached26||require('fs').readFileSync(release);
  const stream=new Blob([packed26]).stream();
  const raw=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();
  if(!valid20(raw)||raw.data.length!==41546)throw Error('Archivio incompleto');
  apply(raw);
  if(packed26&&!cached26){saved=true}
}
"""
 (root/'index.html').write_text(script)
 parts=generate(root)
 script=script.replace('0123456789ab',parts[0][:12])
 script=patch(script,parts)+"""
const assert=require('node:assert/strict');
let saved=false,tries=0,mode='',hint;
const status={after(node){hint=node}};
global.document={createElement:()=>({style:{},remove(){hint=null}}),getElementById:id=>id==='status'?status:hint};
global.fetch=async()=>{tries++;throw Error('unexpected network')};
function valid20(data){return mode!=='schema'&&data.data[0].title==='Vento'}
function apply(data){if(mode==='render')throw new TypeError('internal-only')}
(async()=>{
 mode='schema';
 await assert.rejects(bundled());
 assert.match(hint.textContent,/verifica delle schede/);
 mode='render';
 await assert.rejects(bundled());
 assert.match(hint.textContent,/preparazione dei titoli/);
 assert(!hint.textContent.includes('internal-only'));
 assert.equal(tries,0);
 assert.equal(saved,false);
 mode='';
 await bundled();
 assert.equal(saved,true);
 assert.equal(hint,null);
 console.log('schema, rendering, privacy, recovery OK')
})()
"""
 subprocess.run(['node','-e',script],cwd=root,check=True)
