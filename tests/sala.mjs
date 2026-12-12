import {validRoom,cleanSignal} from '../rc30/signals.mjs'
import assert from 'node:assert/strict'
const t=Date.now(),id='1'.repeat(32)
assert(validRoom((t+3600000)+'-'+id,t))
assert(!validRoom((t-1)+'-'+id,t))
assert(!validRoom((t+4000000)+'-'+id,t))
for(const v of ['{}','null','free text','{"emoji":4}','{"film":"hello","at":1}','{"emoji":-1}',new Uint8Array(8)])assert(!cleanSignal(v))
assert.deepEqual(cleanSignal('{"emoji":1,"private":"ignored"}'),{emoji:1})
const f={film:'1'.repeat(20),at:45}
assert.deepEqual(cleanSignal(JSON.stringify(f)),f)
console.log('Sala · inviti, scadenze e segnali OK')
