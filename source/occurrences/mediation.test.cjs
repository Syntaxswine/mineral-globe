// No simulator checkout or browser required. Mutations are confined to copies.
const test=require('node:test')
const assert=require('node:assert/strict')
const {verifyGroup,verify,checkArchive}=require('./mediation.cjs')
const {differences,channels}=require('./mediation-run.cjs')
const archived=require('../../Vugg-Mediation.json')
const sample=()=>structuredClone(archived.groups.find(g=>g.id==='supergene_oxidation'&&g.seed===289))
test('all three scenarios and seeds agree with the earlier receipts',()=>checkArchive(archived))
test('no dropped or duplicated cases',()=>{
 const copy=structuredClone(archived)
 copy.groups[0]=copy.groups[1]
 assert.throws(()=>verify(copy),/missing or duplicate/)
})
test('an absent hydration hook and an insensitive run both fail',()=>{
 const group=sample()
 group.rows.frozen.uses=0
 assert.throws(()=>verifyGroup(group),/missing or unstable hydration/)
 const next=sample()
 next.rows.tenfold.sums.selenite=next.rows.original.sums.selenite
 assert.throws(()=>verifyGroup(next),/no selenite growth response/)
})
test('the treated first sigma must follow the squared activity ratio',()=>{
 const group=sample()
 group.rows.tenfold.firstCall[1]+=0.001
 assert.throws(()=>verifyGroup(group),/squared water activity/)
})
for(const [arm,claim] of [['frozen','necessity'],['isolated','sufficiency']]){
 for(const k of channels)test(claim+' rejects a hidden change to '+k,()=>{
  const group=sample()
  group.rows[arm].sums[k]='0'.repeat(64)
  assert.throws(()=>verifyGroup(group),new RegExp(claim+' failed in '+k))
 })
}
test('a transient debit appears at its actual step even if final thickness matches',()=>{
 const group=sample()
 const history=Array.from({length:200},(_,j)=>({
  step:j+1,...Object.fromEntries(channels.map(k=>[k,[]]))
 }))
 const coupled=structuredClone(history)
 coupled[117].budgets.push([58,1,0.99])
 coupled[118].competition.push([58,0.99])
 assert.deepEqual(history.at(-1),coupled.at(-1))
 group.differencesByArm.necessity=differences(history,coupled)
 assert.throws(()=>verifyGroup(group),/necessity failed in budgets at step 118, index 0/)
})
test('a change on the second crystal cannot hide behind the first one',()=>{
 const group=sample()
 assert.equal(group.rows.isolated.final.length,2)
 group.rows.isolated.final[1][3]+=0.1
 assert.throws(()=>verifyGroup(group),/sufficiency failed in final/)
})
