const assert=require('node:assert/strict')
const {model,questions}=require('../film/guida.js')
const films=require('../film/catalog.json').filter(f=>questions[f.sha256.slice(0,8)])
assert.equal(films.length,16)
for(const f of films)assert.equal(new Set(questions[f.sha256.slice(0,8)]).size,4)
const guide=model(films)
for(const query of ['viaggiare in 2 minuti','90 secondi','famiglia','Voglio divertirmi','40 s','31 secondi','mondo','musica','Melies']){
 for(let i=0;i<80;i++){
  const {result,budget,total}=guide.suggest(query)
  assert.equal(result.length,new Set(result).size)
  assert(total<=budget)
  if(query==='31 secondi')assert.equal(result.length,0)
  if(query.includes('viaggiare'))assert(result.length>0&&result.every(f=>['Città','Viaggi'].includes(f.genre)))
  if(query==='famiglia')assert(result.every(f=>f.genre==='Famiglia'))
 }
}
guide.update(films[0],1)
for(let i=0;i<100;i++)assert.equal(guide.suggest('').result[0],films[0])
console.log('Guida, budget, preferenze e quiz OK')
