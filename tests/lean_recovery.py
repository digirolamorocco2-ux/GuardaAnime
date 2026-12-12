"""Test the production fallback using generated data, no network or private files."""
import gzip,hashlib,json,tempfile,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rc27.lean import generate,patch
with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 data={'license':'sample','data':[{'title':hashlib.sha256(str(i).encode()).hexdigest()} for i in range(41546)]}
 file='index26-0123456789ab.json.gz'
 (root/file).write_bytes(gzip.compress(json.dumps(data).encode()))
 script="""const release = 'index26-0123456789ab.json.gz';
async function bundled(cached26) {
 if(!cached26)throw Error('offline');
 const packed26=cached26;
 const stream=new Blob([cached26]).stream();
 const raw=await new Response(stream.pipeThrough(new DecompressionStream('gzip'))).json();
 if(packed26&&!cached26){saved=true}
 return raw
}
"""
 (root/'index.html').write_text(script)
 parts=generate(root)
 assert len(parts[2])>2
 script=patch(script,parts)+"""
const fs=require('fs'),assert=require('node:assert/strict');
let saved=false,tries=0;
const progress={};
global.document={getElementById:()=>progress};
global.fetch=async p=>new Response(++tries===1?'"YmFk"':fs.readFileSync('.'+p));
(async()=>{
 const obj=await bundled();
 assert.equal(obj.data.length,41546);
 assert.equal(obj.license,'sample');
 assert.equal(saved,true);
 assert.equal(tries,PARTCOUNT+1);
 console.log(progress.textContent,'OK');
 saved=false;global.fetch=async p=>new Response('"YmFk"');
 await assert.rejects(bundled());
 assert.equal(saved,false);
 console.log('Corrupt response rejected')
})()
""".replace('PARTCOUNT',str(len(parts[2])))
 subprocess.run(['node','-e',script],cwd=root,check=True)
