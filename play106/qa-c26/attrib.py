import sys,json
from playwright.sync_api import sync_playwright
W=int(sys.argv[1]);H=int(sys.argv[2]) if len(sys.argv)>2 else 1024
INIT=r"""(()=>{window.__rm=[];window.__s=[];
const rectOf=n=>{try{if(n.nodeType===1)return n.getBoundingClientRect();const r=document.createRange();r.selectNodeContents(n);return r.getBoundingClientRect()}catch(e){return null}};
const desc=n=>n.nodeType===1?n.tagName+'#'+n.id+'.'+[...n.classList].slice(0,3).join('.'):('#'+n.nodeName+':'+(n.textContent||'').trim().slice(0,40)+' in '+(n.parentElement?n.parentElement.tagName+'.'+[...n.parentElement.classList].slice(0,2).join('.')+'#'+n.parentElement.id:'?'));
const log=(how,nodes)=>{const t=Math.round(performance.now());for(const n of nodes){if(!n)continue;const r=rectOf(n);if(!r)continue;if(r.width>=380&&r.width<=800&&r.height>=300&&r.height<=520)window.__rm.push({t,how,node:desc(n),rect:[r.x,r.y,r.width,r.height].map(Math.round),stack:(new Error().stack||'').split('\n').slice(2,6).map(s=>s.trim()).join(' | ')})}};
const wrap=(proto,name,pick)=>{const o=proto[name];proto[name]=function(...a){try{log(name,pick(this,a))}catch(e){}return o.apply(this,a)}};
wrap(Node.prototype,'removeChild',(t,a)=>[a[0]]);wrap(Node.prototype,'replaceChild',(t,a)=>[a[1]]);
wrap(Element.prototype,'remove',(t)=>[t]);wrap(CharacterData.prototype,'remove',(t)=>[t]);
wrap(Element.prototype,'replaceWith',(t)=>[t]);wrap(Element.prototype,'replaceChildren',(t)=>[...t.childNodes]);
for(const [P,prop] of [[Element.prototype,'innerHTML'],[Node.prototype,'textContent']]){const d=Object.getOwnPropertyDescriptor(P,prop);Object.defineProperty(P,prop,{configurable:true,get:d.get,set(v){try{log(prop,[this,...this.childNodes])}catch(e){}return d.set.call(this,v)}})}
new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput&&e.value>0.01)window.__s.push({t:Math.round(e.startTime),v:+e.value.toFixed(3),src:(e.sources||[]).map(s=>[s.node?(s.node.nodeType===1?s.node.tagName:'#'+s.node.nodeName):null,[s.previousRect.x,s.previousRect.y,s.previousRect.width,s.previousRect.height].map(Math.round),[s.currentRect.x,s.currentRect.y,s.currentRect.width,s.currentRect.height].map(Math.round)])})}).observe({type:'layout-shift',buffered:true})})();"""
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':W,'height':H});pg.add_init_script(INIT)
  pg.goto('http://127.0.0.1:8787/',wait_until='load');pg.wait_for_timeout(2600)
  print('SHIFT',json.dumps(pg.evaluate('window.__s')))
  for r in pg.evaluate('window.__rm'):print('RM',json.dumps(r,ensure_ascii=False)[:600])
  b.close()
