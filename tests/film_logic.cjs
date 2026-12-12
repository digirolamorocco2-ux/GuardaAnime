// Node 22+. Simulates UI and media bytes. Run for n in 3 4 5 19 with node tests/film_logic.cjs $n.
global.location={hash:""};
const assert=require('assert'),films=require('../film/catalog.json');
let saved,els={};
class E{
 children=[];style={setProperty(){}};lastChild={};value='';
 querySelector(s){return get(s)} append(e){this.children.push(e)} after(x){if(x.id==="again")global.again=x;else global.btn=x} before(){} replaceChildren(){this.children=[]} setAttribute(){} removeAttribute(){} showModal(){} close(){this.onclose()} pause(){} load(){} click(){saved=this.href}
}
function get(s){return els[s]??=new E()}
get('source').parentElement=new E()
get('div').children=[new E(),new E()]
global.document={createElement:()=>new E(),getElementById:get};global.window={addEventListener(){}};global.Image=E;global.fetch=async()=>({json:()=>films});global.setTimeout=()=>{};
const crypto=require('node:crypto')
const clip=Buffer.from('test')
const count=Number(process.argv[2]??4)
const approved=films.filter((f,i)=>i!==2)
approved.slice(0,count).forEach(f=>f.local='/film/'+f.sha256.slice(0,20)+'.webm')
const remote=approved.at(-1)
if(count<19)remote.sha256=crypto.createHash('sha256').update(clip).digest('hex')
E.prototype.showModal=function(){this.open=true}
E.prototype.close=function(){this.open=false;this.onclose()}
E.prototype.focus=function(){}
E.prototype.play=function(){return Promise.resolve()}
E.prototype.removeAttribute=function(s){delete this[s]}
global.fetch=async url=>{
 if(url.startsWith('/film'))return Response.json(films)
 if(url.startsWith('https://commons'))return Response.json({query:{pages:films.map(f=>({title:'File:'+f.file,imageinfo:[{timestamp:f.stamp,size:f.bytes,mime:'video/webm',url:'https://upload.wikimedia.org/wikipedia/commons/a/ab/'+encodeURIComponent(f.file.replaceAll(' ','_'))}]}))}})
 return new Response(clip)
}
require('../film/film.js')
setImmediate(async()=>{
 const cards=()=>get('grid').children
 assert.equal(cards().length,20)
 get('ready').onclick();assert.equal(cards().length,count);get('reset').onclick()
 get('query').value='melies';get('query').oninput();assert.equal(cards().length,1);get('reset').onclick()
 get('sort').onchange({target:{value:'sec'}});cards()[0].onclick();assert.equal(get('name').textContent,'Un bagno in mare')
 get('close').onclick();get('reset').onclick()
 cards()[2].onclick();assert(get('verify').hidden&&get('screen').hidden&&get('outside').hidden);get('close').onclick()
 cards()[0].onclick();assert.equal(get('outside').hidden,count<5);assert.equal(get('commonsPlay').hidden,count<5)
 get('screen').onplaying();assert(again.hidden);get('screen').onended();assert(!again.hidden&&again.textContent==='Rivedi');again.onclick();assert.equal(get('screen').currentTime,0)
 get('drSequence').children[0].onclick();assert.equal(get('name').textContent,films[1].title);get('close').onclick()
 if(count<19){
  cards().at(-1).onclick();await get('verify').onclick()
  assert(!get('screen').hidden);assert.equal(get('outside').hidden,count<4);get('close').onclick()
  cards()[9].onclick();await get('verify').onclick();assert(get('screen').hidden&&get('outside').hidden&&get('status').textContent.includes('bloccata'));get('close').onclick()
 }
 console.log('passed',count)
})
