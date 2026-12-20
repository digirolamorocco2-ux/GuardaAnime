import {readFileSync as file} from 'node:fs';
import {test} from 'node:test';
import {strict as assert} from 'node:assert';
import {createHash} from 'node:crypto';
import {runInNewContext} from 'node:vm';
const read=n=>file(new URL(n,import.meta.url),'utf8');
const old=read('../play119.mjs'), patch=read('suffix.mjs'),js=read('search.js');
const sha=s=>createHash('sha256').update(s).digest('hex');
const paths=Object.keys(JSON.parse(patch.match(/const staticFiles = (.*);/)[1]));
const call=[];
globalThis.HTMLRewriter=class {
  on(selector,handler){call.push([selector,handler]);return this}
  transform(r){return r}
};
const mod=async src=>import('data:text/javascript;base64,'+Buffer.from(src.replace('import { DurableObject } from "cloudflare:workers";','class DurableObject{}')).toString('base64'));
const before=await mod(old),after=await mod(old+patch);
const host='https://play.digirolamorocco.com';
const get=(w,path,method='GET',origin=host,code=200,type='text/html')=>w.default.fetch(new Request(origin+path,{method}),{ASSETS:{fetch:async()=>new Response('previous',{status:code,headers:{'Content-Type':type,'Content-Security-Policy':"default-src 'self'"}})}},{});
test('Worker autentico, stessi export e classe Durable Object',()=>{
  assert.equal(sha(old),'eae16fd5431103768eaf7b7933c8462bb13152dec01c927e633b9af440d19c36');
  assert.deepEqual(Object.keys(after),Object.keys(before));
  assert.equal(String(before.FilmRoom),String(after.FilmRoom));
});
test('Solo Home, due risorse esterne e grafica a dimensioni invariate',async()=>{
  for(const path of ['/','/index.html','/?q=spring']){
    call.length=0;
    const r=await get(after,path);assert.equal(r.headers.get('x-castle-play'),'C8');
    assert.equal(r.headers.get('content-security-policy'),"default-src 'self'");
    assert.equal(call.length,3); const [head,img,body]=call;assert.equal(head[0],'head');assert.equal(body[0],'body');assert.match(img[0],/rocco-sol-67216dc7a1d95a/);
    const res=[],attrs={};
    const node={append:(s,opt)=>{assert(opt.html);res.push(s)},setAttribute:(k,v)=>attrs[k]=v};
    for(const [,h] of [head,img,body])h.element(node);
    assert.deepEqual(Object.keys(attrs),['src','data-ch8-castle']);
    assert.equal(attrs.src,paths[0]);assert.ok(res[0].includes(paths[1])&&res[1].includes(paths[2]));
    assert.doesNotMatch(res.join(''),/<style|<script[^>]*>[^<]|rel="icon"/i);
  }
});
test('SVG originale, foglio e script identici e immutabili',async()=>{
  assert.equal(paths.length,3);
  for(const [i,p] of paths.entries()){
    const src=read(['castle-mark.svg','home.css','search.js'][i]);
    assert.ok(p.includes(sha(src).slice(0,14)));
    const r=await get(after,p);assert.equal(await r.text(),src);assert.match(r.headers.get('cache-control'),/immutable/);
    assert.equal((await get(after,p,'POST')).status,405);assert.equal(await (await get(after,p,'HEAD')).text(),'');
  }
  assert.equal(sha(read('castle-mark.svg')),'d1a9a35c554a4f63d7157e6b3528630034d6874618b7483f8d635109772f77a4');
});
test('Altre rotte, host, stati, API, HEAD e file invariati',async()=>{
  for(const args of [['/film/'],['/profilo/'],['/api/inexistant'],['/anime/'],['/local-video/catalogo.html'],['/','HEAD'],['/','POST'],['/','GET',host,500],['/','GET',host,200,'text/plain'],['/','GET','https://example.test'],[paths[0],'GET','https://example.test']]){
    const a=await get(before,...args),b=await get(after,...args);
    assert.equal(a.status,b.status);assert.deepEqual([...a.headers],[...b.headers]);assert.equal(await a.text(),await b.text());
  }
});
function setup(){
  const hooks={},results=[],names=['Gundam SEED','Gundam SEED Destiny','Gundam SEED ECLIPSE','Méliès 12','L’Avventura'];
  const list={hidden:true,id:'p123hints',get childElementCount(){return results.length},append(x){results.push(x)}};
  const form={contains:n=>n===q,hidden:false};
  const q={value:'',attrs:{'aria-expanded':'false','aria-controls':'p123hints'},getAttribute(k){return this.attrs[k]},setAttribute(k,v){this.attrs[k]=v},addEventListener:(k,f)=>hooks[k]=f,getClientRects:()=>[1],focus(){doc.activeElement=this}};
  const doc={getElementById:k=>({p120q:q,p123catalog:form,p123hints:list})[k],querySelector:()=>null,querySelectorAll:()=>[...names,'Gundam esterno'].map((innerText,i)=>({innerText,querySelector:()=>null,closest:()=>false,getAttribute:()=>i<names.length?'/local-video/catalogo.html#p123-'+i:'https://example.org/'})),createElement:()=>({setAttribute(k,v){this[k]=v}}),addEventListener:(k,f)=>hooks[k]=f};
  runInNewContext(js,{document:doc});
  const search=(term,opts={})=>{q.value=term;hooks.input(opts);assert.equal(q.value,term);return results.map(a=>a.textContent)};
  return {hooks,search,list,form,q,doc,results};
}
test('Nessun doppione o sostituzione dei suggerimenti nativi, durante la composizione e in modalità anime',()=>{
  const t=setup();t.results.push({textContent:'Native'});assert.deepEqual(t.search('gundam'),['Native']);
  assert.deepEqual(setup().search('gundma',{isComposing:true}),[]);const a=setup();a.form.hidden=true;assert.deepEqual(a.search('gundma'),[]);
  runInNewContext(js,{document:{getElementById:()=>null}});
});
test('Refuso controllato, parole, accenti, apostrofi, cifre e soli URL locali',()=>{
  const t=setup();assert.deepEqual(t.search('gundma'),['Gundam SEED','Gundam SEED Destiny','Gundam SEED ECLIPSE']);
  assert.ok(t.results.every(x=>x.role==='option'&&x.tabIndex===-1&&x.href.startsWith('/local-video/')));
  assert.equal(t.q.attrs['aria-expanded'],'true');assert.equal(t.list.hidden,false);
  assert.deepEqual(setup().search('seed gundam destiny'),['Gundam SEED Destiny']);
  assert.deepEqual(setup().search('melies 12'),['Méliès 12']);assert.deepEqual(setup().search('melies 13'),[]);
  assert.deepEqual(setup().search("l'avventura"),['L’Avventura']);assert.deepEqual(setup().search('gunmaa'),[]);
  assert.deepEqual(setup().search('gundma sedx'),[]);
});
test('Il tasto / rispetta i campi attivi e i modificatori',()=>{
  const t=setup();let n=0;const ev={key:'/',preventDefault(){n++}};
  t.hooks.keydown({...ev,target:{closest:()=>true}});t.hooks.keydown({...ev,ctrlKey:true});assert.equal(n,0);
  t.hooks.keydown(ev);assert.equal(t.doc.activeElement,t.q);assert.equal(n,1);
});
