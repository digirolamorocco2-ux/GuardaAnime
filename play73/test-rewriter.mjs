import {Miniflare,convertV4MiniflareOptions} from 'miniflare';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const skin=await fs.readFile(new URL('./entry.mjs',import.meta.url),'utf8');
const fake=`export class FilmRoom{}; export default {async fetch(req){let p=new URL(req.url).pathname;if(p==='/api')return new Response('GuardaAnime',{headers:{'Content-Type':'application/json','ETag':'api'}});if(p==='/media')return new Response(new Uint8Array([0,1,2]),{status:206,headers:{'Content-Type':'video/webm'}});return new Response('<!doctype html><html><head><title>Catalogo · GuardaAnime</title><meta property="og:site_name" content="GuardaAnime"><link rel="icon" href="/studio20/sign.svg"></head><body><header><a class="brand24" href="/"><img src="/studio20/sign.svg">Guarda<span>Anime</span></a></header><a href="https://guardaanime.digirolamorocco.workers.dev">Fonte</a><script>const k="guardaanime.progress.21";</script></body></html>',{headers:{'Content-Type':'text/html','ETag':'old'}})}};`;
const opts={modules:[{type:'ESModule',path:'play73-entry.mjs',contents:skin},{type:'ESModule',path:'rooms.mjs',contents:fake}],compatibilityDate:'2026-12-01'};const mf=new Miniflare(typeof convertV4MiniflareOptions==='function'?convertV4MiniflareOptions(opts):opts);
try{
 const r=await mf.dispatchFetch('http://localhost/anime/21');
 const h=await r.text();
 assert.match(h,/data-dr-play="true"/);assert.match(h,/<title>Catalogo · Play<\/title>/);
 assert.match(h,/og:site_name" content="Play"/);assert.match(h,/class="brand24 drPlayWordmark"[^>]*>Play<\/a>/);
 assert.match(h,/play73\/editorial\.css/);assert.match(h,/guardaanime\.digirolamorocco\.workers\.dev/);
 assert.match(h,/guardaanime\.progress\.21/);
 assert.doesNotMatch(h,/studio20\/sign\.svg/);assert.equal(r.headers.get('etag'),null);
 const api=await mf.dispatchFetch('http://localhost/api');assert.equal(await api.text(),'GuardaAnime');assert.equal(api.headers.get('etag'),'api');
 const media=await mf.dispatchFetch('http://localhost/media');assert.equal(media.status,206);assert.deepEqual([...new Uint8Array(await media.arrayBuffer())],[0,1,2]);
 console.log('PASS workerd HTML rewriter: dynamic branding, old URLs/keys, media range and API preservation');
} finally {await mf.dispose()}
