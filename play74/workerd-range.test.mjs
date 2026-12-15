import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const mod=process.env.MF_ENTRY?await import(pathToFileURL(resolve(process.env.MF_ENTRY)).href):await import('miniflare');
const {Miniflare}=mod;
const source=readFileSync(new URL('../rc19/range.js',import.meta.url),'utf8')+
`\nexport default {async fetch(request){
  const ASSETS={async fetch(req){
    const headers={'Content-Type':'video/webm','Content-Length':'64','ETag':'"asset"'};
    if(req.method==='HEAD')return new Response(null,{headers});
    let i=0;
    const stream=new ReadableStream({pull(c){
      if(i>=64){c.close();return}
      c.enqueue(Uint8Array.from({length:8},(_,j)=>i+j));i+=8;
    }});
    return new Response(stream,{headers});
  }};
  return serveVideo(request,{ASSETS},64)
}};`;
const opts={modules:[{type:'ESModule',path:'media-test.mjs',contents:source}],compatibilityDate:'2026-12-01'};
const mf=new Miniflare(typeof mod.convertV4MiniflareOptions==='function'?mod.convertV4MiniflareOptions(opts):opts);
try{
 const r=await mf.dispatchFetch('http://localhost/test.webm',{headers:{Range:'bytes=5-19'}});
 assert.equal(r.status,206);assert.equal(r.headers.get('content-range'),'bytes 5-19/64');assert.equal(r.headers.get('content-length'),'15');
 assert.deepEqual([...new Uint8Array(await r.arrayBuffer())],Array.from({length:15},(_,i)=>i+5));
 const h=await mf.dispatchFetch('http://localhost/test.webm',{method:'HEAD'});
 assert.equal(h.headers.get('content-length'),'64');assert.equal(h.headers.get('accept-ranges'),'bytes');
 const invalid=await mf.dispatchFetch('http://localhost/test.webm',{headers:{Range:'bytes=64-'}});
 assert.equal(invalid.status,416);assert.equal(invalid.headers.get('content-range'),'bytes */64');
 console.log('PASS real Workerd FixedLengthStream, exact content length and bytes, HEAD and 416');
}finally{await mf.dispose()}
