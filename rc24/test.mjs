import {readFileSync as read,existsSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=resolve(process.env.GA_PUBLIC);
const {animePage}=await import(pathToFileURL(resolve(root,'../anime-pages.mjs')));
const files={fetch:async r=>new Response(read(root+new URL(r.url).pathname))};
const get=id=>animePage(new Request('https://example.test/anime/'+id),files,id);
let num=0,relations=0;
const keys=new Set(),refs=new Set();
for(let i=0;i<128;i++){
 const data=JSON.parse(read(root+'/data/anime-'+i+'.json'));
 for(const [key,a] of Object.entries(data)){
  assert.equal((key.startsWith('x')?parseInt(key.slice(1),16):+key)%128,i);
  keys.add(key);num++;
  if(a.near24?.length){relations++;for(const r of a.near24){assert.notEqual(r.id,key);refs.add(r.id)}}
 }
}
assert.equal(num,41546);assert.equal(keys.size,num);assert.equal(relations,23361);
for(const key of refs)assert(keys.has(key));
const db=JSON.parse(read(root+'/schede24/catalog.json'));
assert.equal(Object.keys(db.notes).length,74);
assert.equal(Object.keys(db.providers).length,53);
assert.equal(Object.values(db.guides).reduce((n,g)=>n+g.links,0),127);
for(const [id,note] of Object.entries(db.notes)){
 const response=await get(id);
 const body=await response.text();
 assert.equal(response.status,200);
 assert(body.includes('class="sheet24"')&&body.includes('class="people24"')&&body.includes('class="facts24"')&&body.includes('class="copy24"'),id);
 assert(!body.includes('[object Object]')&&!body.includes('>undefined<'));
 for(const link of Object.values(db.providers[id]||{}))assert(body.includes(link));
 if(id==='52991')assert(body.includes('Madhouse')&&body.includes('11 h 12 min')&&body.includes('28 episodi con link'));
 if(id==='21')assert(body.includes('id="episodi"'));
}
assert.equal((await get('999999999')).status,404);
assert(!existsSync(root+'/local-video/fuel.webm'));
console.log('PASS',num,'records,',relations,'with internal links, 74 full pages, episode and platform counts, 404');
