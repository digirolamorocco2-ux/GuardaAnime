import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const {default:worker}=await import(pathToFileURL(resolve(process.argv[2],'worker.mjs')));
const bytes=new Uint8Array(100).map((_,i)=>i);
const env={ASSETS:{async fetch(req){return new Response(bytes,{headers:{'Content-Length':String(bytes.length),'Content-Type':'video/webm'}})}}};
for(const [range,start,end] of [['0-0',0,0],['0-',0,99],['8-37',8,37],['-12',88,99],['78-130',78,99],['100-',null,null],['9-2',null,null]]){
 const res=await worker.fetch(new Request('https://guardaanime.test/local-video/spring.webm',{headers:{Range:'bytes='+range}}),env);
 assert.equal(res.status,start===null?416:206);
 if(start!==null){assert.equal(res.headers.get('Content-Range'),'bytes '+start+'-'+end+'/100');assert.deepEqual(new Uint8Array(await res.arrayBuffer()),bytes.slice(start,end+1))}
}
console.log('7 range tests passed');
