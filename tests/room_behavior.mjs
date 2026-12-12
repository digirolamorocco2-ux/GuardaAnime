import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {cleanSignal,validRoom} from '../rc30/signals.mjs'
const source=readFileSync(new URL('../rc30/rooms.mjs',import.meta.url),'utf8')
const Room=new Function('DurableObject','cleanSignal','validRoom',source.slice(source.indexOf('export class')).replace('export class','return class'))(class{},cleanSignal,validRoom)
class Socket{
 readyState=1
 state={until:Date.now()+1000,last:0}
 packets=[]
 serializeAttachment(s){this.state=s}
 deserializeAttachment(){return this.state}
 send(x){this.packets.push(JSON.parse(x))}
 close(){this.readyState=3}
}
const a=new Socket(),b=new Socket(),room=new Room()
room.ctx={getWebSockets:()=>[a,b]}
room.count()
assert.equal(a.packets.pop().count,2)
room.webSocketMessage(a,'{"emoji":2}')
assert.deepEqual(b.packets.pop(),{emoji:2})
assert.deepEqual(a.packets.pop(),{sent:true})
room.webSocketMessage(a,'{"emoji":1}')
assert.equal(b.packets.length,1)
a.state.last=0
room.webSocketMessage(a,'{"film":"1234567890abcdef1234","at":4}')
assert.equal(b.packets.pop().at,4)
a.state.last=0
room.webSocketMessage(a,'{"text":"ignore"}')
assert.equal(a.readyState,3)
room.webSocketClose(a)
assert.equal(b.packets.pop().count,1)
b.state.until=Date.now()-1
room.webSocketMessage(b,'{"emoji":2}')
assert.equal(b.readyState,3)
console.log('Reazioni, presenze, inviti, limiti e uscita OK')
