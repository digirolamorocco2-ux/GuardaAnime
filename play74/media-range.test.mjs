import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('../rc19/range.js',import.meta.url),'utf8');
const serve=new Function(source+'\nreturn serveVideo;')();
const bytes=Uint8Array.from({length:64},(_,i)=>i);
function mock({status=200,type='video/webm',length=64,encoding,chunk=8}={}){
 let reads=0,cancels=0;
 const env={ASSETS:{async fetch(req){
  const headers={'Content-Type':type,'ETag':'"test"'};
  if(length!==null)headers['Content-Length']=String(length);
  if(encoding)headers['Content-Encoding']=encoding;
  if(req.method==='HEAD')return new Response(null,{status,headers});
  const body=new ReadableStream({pull(c){
   if(reads*chunk>=bytes.length){c.close();return}
   c.enqueue(bytes.slice(reads*chunk,++reads*chunk));
  },cancel(){cancels++}},{highWaterMark:0});
  const result=new Response(body,{status,headers});
  result.arrayBuffer=()=>{throw new Error('full asset buffering is forbidden')};
  return result
 }}};
 return {env,get reads(){return reads},get cancels(){return cancels}}
}
const req=(range,method='GET',extra={})=>new Request('https://play.invalid/local-video/test.webm',{method,headers:{...(range?{'Range':range}:{}),...extra}});
async function read(r){const rd=r.body.getReader(),out=[];try{for(;;){const {done,value}=await rd.read();if(done)return out;out.push(...value)}}finally{rd.releaseLock()}}
test('native 206 passthrough',async()=>{const r=new Response(bytes.slice(0,4),{status:206,headers:{'Content-Range':'bytes 0-3/64'}});assert.equal(await serve(req('bytes=0-3'),{ASSETS:{fetch:async()=>r}}),r)});
test('native 404/416/304 passthrough',async()=>{for(const status of [404,416,304]){const r=new Response(null,{status});assert.equal(await serve(req('bytes=0-3'),{ASSETS:{fetch:async()=>r}}),r)}});
test('HEAD full metadata without body',async()=>{const m=mock();const r=await serve(req(null,'HEAD'),m.env);assert.equal(r.status,200);assert.equal(r.headers.get('Accept-Ranges'),'bytes');assert.equal(r.headers.get('Content-Length'),'64');assert.equal(r.body,null);assert.equal(m.reads,0)});
test('streamed first range stops after requested bytes',async()=>{const m=mock();const r=await serve(req('bytes=0-3'),m.env);assert.equal(r.status,206);assert.equal(r.headers.get('Content-Range'),'bytes 0-3/64');assert.equal(r.headers.get('Content-Length'),'4');assert.deepEqual(await read(r),[0,1,2,3]);assert.equal(m.reads,1);assert.equal(m.cancels,1)});
test('cross-chunk range skips then streams exact bytes',async()=>{const m=mock();const r=await serve(req('bytes=6-19'),m.env);assert.equal(r.headers.get('Content-Range'),'bytes 6-19/64');assert.deepEqual(await read(r),[...bytes.slice(6,20)]);assert.equal(m.reads,3);assert.equal(m.cancels,1)});
test('suffix and open-ended range',async()=>{for(const [range,start] of [['bytes=-5',59],['bytes=56-',56],['bytes=62-999999',62]]){const m=mock();const r=await serve(req(range),m.env);assert.equal(r.status,206);assert.equal(r.headers.get('Content-Range'),'bytes '+start+'-63/64');assert.deepEqual(await read(r),[...bytes.slice(start)])}});
test('full open-ended range avoids allocation',async()=>{const m=mock();const r=await serve(req('bytes=0-'),m.env);assert.equal(r.status,206);assert.equal(r.headers.get('Content-Range'),'bytes 0-63/64');assert.deepEqual(await read(r),[...bytes])});
test('unsatisfiable ranges cancel asset',async()=>{for(const range of ['bytes=64-','bytes=30-10','bytes=-0','bytes=999999999999999999999999-']){const m=mock();const r=await serve(req(range),m.env);assert.equal(r.status,416,range);assert.equal(r.headers.get('Content-Range'),'bytes */64');assert.equal(m.reads,0);assert.equal(m.cancels,1)}});
test('malformed, multi-range and If-Range preserve full semantics',async()=>{for(const range of ['bytes=-','items=0-4','bytes=1-2,4-5']){const m=mock();const r=await serve(req(range),m.env);assert.equal(r.status,200);assert.deepEqual(await read(r),[...bytes])}const m=mock();const r=await serve(req('bytes=0-3','GET',{'If-Range':'"different"'}),m.env);assert.equal(r.status,200);assert.deepEqual(await read(r),[...bytes])});
test('HTML asset fallback does not masquerade as a valid video',async()=>{const m=mock({type:'text/html'});const r=await serve(req('bytes=0-3'),m.env);assert.equal(r.status,502);assert.equal(m.cancels,1)});
test('encoded or unknown length response is not sliced',async()=>{const m=mock({encoding:'gzip'});const r=await serve(req('bytes=0-3'),m.env);assert.equal(r.status,200);assert.deepEqual(await read(r),[...bytes])});
test('client cancellation cancels upstream',async()=>{const m=mock();const r=await serve(req('bytes=0-31'),m.env);const rd=r.body.getReader();await rd.read();await rd.cancel('test');assert.equal(m.cancels,1)});

test('verified manifest length repairs a missing header',async()=>{const m=mock({length:null});const r=await serve(req('bytes=3-9'),m.env,64);assert.equal(r.status,206);assert.equal(r.headers.get('Content-Range'),'bytes 3-9/64');assert.equal(r.headers.get('Content-Length'),'7');assert.deepEqual(await read(r),[...bytes.slice(3,10)])});
test('unexpected asset size cannot be served as the verified film',async()=>{const m=mock();const r=await serve(req('bytes=3-9'),m.env,63);assert.equal(r.status,502);assert.equal(m.cancels,1)});
