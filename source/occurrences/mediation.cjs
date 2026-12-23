// node mediation.cjs --check
// node mediation.cjs /path/to/Vugg-Simulator [--ref COMMIT] [--seed 42] [--output path]
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const {parseArgs}=require('node:util')
const {pinned}=require('./vugg-snapshot.cjs')
const {cases,seeds,channels,arms,experiment}=require('./mediation-run.cjs')
const root=path.resolve(__dirname,'../..')
const saved=name=>JSON.parse(fs.readFileSync(path.join(root,'Vugg-'+name+'.json'),'utf8'))
const sha=/^[a-f0-9]{64}$/
const near=(a,b,why)=>assert.ok(Math.abs(a-b)<1e-8,why+' ('+a+' vs '+b+')')

function verifyGroup({id,seed,rows,differencesByArm}){
 const [initial,steps]=cases[id]
 const [a,b,f,i]=arms.map(k=>rows[k])
 const high=10*initial
 assert.deepEqual(arms.map(k=>[rows[k].field,rows[k].lookup]),
  [[initial,initial],[high,high],[high,initial],[initial,high]],'four distinct arms required')
 for(const name of arms){
  const r=rows[name]
  assert.equal(r.steps,steps,name+' duration')
  assert.ok(r.uses>0&&r.activity.length===1&&r.activity[0]>0&&r.activity[0]<=1,name+' missing or unstable hydration lookup')
  assert.ok(r.budgetCount>0&&r.allocationCount>0&&r.firstBudget&&r.firstCall?.[0]==='selenite',name+' missing budget, allocation or initiative probe')
  assert.ok(r.firstStep>=1&&r.firstStep<=steps&&r.first?.[0]?.[3]>0,name+' missing first selenite growth')
  for(const k of channels)assert.match(r.sums[k],sha)
 }
 // Active treatment and target engagement are required. Four silent runs cannot pass.
 assert.ok(a.activity[0]>b.activity[0],'inactive water-activity intervention')
 assert.notEqual(a.sums.selenite,b.sums.selenite,'no selenite growth response')
 assert.ok(a.first[0][3]>b.first[0][3]&&a.firstStep===b.firstStep,'review first growth response')
 assert.equal(differencesByArm.intervention.selenite?.step,a.firstStep,'first divergence is not the first selenite layer')
 assert.equal(differencesByArm.intervention.calls?.step,a.firstStep,'unexpected first initiative divergence')
 assert.deepEqual(a.firstBudget[1],b.firstBudget[1],'pre-debit inventory differs at first growth')
 near(b.firstCall[1]/a.firstCall[1],(b.activity[0]/a.activity[0])**2,'first σ ratio must follow squared water activity')
 for(const [label,expected,actual] of [['necessity',a,f],['sufficiency',b,i]]){
  const changes=differencesByArm[label]
  if(Object.keys(changes).length){
   const [key,diff]=Object.entries(changes).sort((x,y)=>x[1].step-y[1].step)[0]
   throw Error(label+' failed in '+key+' at step '+diff.step+', index '+diff.index+
    ': '+JSON.stringify(diff.before)+' versus '+JSON.stringify(diff.after))
  }
  for(const k of channels)assert.equal(actual.sums[k],expected.sums[k],label+' failed in '+k)
  for(const k of ['activity','uses','first','firstStep','final','firstCall','firstBudget','budgetCount','allocationCount','legacyFirst','legacyFull'])
   assert.deepEqual(actual[k],expected[k],label+' failed in '+k)
 }
}
function verify(data,selected=seeds){
 assert.match(data.revision,/^[0-9a-f]{40}$/)
 for(const k of ['game_sha256','scenarios_sha256'])assert.match(data[k],sha)
 const keys=data.groups.map(g=>g.id+'#'+g.seed).sort()
 assert.deepEqual(keys,selected.flatMap(seed=>Object.keys(cases).map(id=>id+'#'+seed)).sort(),'missing or duplicate scenario/seed')
 for(const g of data.groups){
  try{verifyGroup(g)}catch(error){throw Error(g.id+' seed '+g.seed+': '+error.message,{cause:error})}
 }
}
// Only the historical release must match existing receipts byte-for-byte.
function checkArchive(data){
 verify(data)
 assert.equal(data.revision,pinned)
 const tsumeb=saved('Tsumeb'),other=saved('Selenite')
 for(const source of [tsumeb,other]){
  for(const key of ['revision','game_sha256','scenarios_sha256'])assert.equal(data[key],source[key])
 }
 for(const {id,seed,rows} of data.groups){
  const old=id==='supergene_oxidation'?tsumeb.rows.filter(x=>x.seed===seed):other.groups.find(g=>g.seed===seed&&g.id===id).rows
  for(const name of arms){
   const r=rows[name],anchor=old.find(x=>x.field===r.field&&x.hydration===r.lookup)
   assert.ok(anchor,id+' missing earlier '+name+' row')
   assert.equal(r.first[0][3],anchor.growth_um)
   assert.equal(r.activity[0],anchor.aw.value)
   assert.equal(r.firstStep,anchor.engine.step)
   assert.equal(r.legacyFirst,anchor.through_70_sha256??anchor.sha256.first)
   if(anchor.sha256)assert.equal(r.legacyFull,anchor.sha256.full)
  }
 }
}
async function main(){
 const {values,positionals}=parseArgs({options:{check:{type:'boolean'},ref:{type:'string'},seed:{type:'string'},output:{type:'string'}},allowPositionals:true})
 if(values.check){
  assert.ok(!positionals.length&&Object.keys(values).length===1,'use --check alone')
  checkArchive(saved('Mediation'))
  console.log('Historical record verified against Tsumeb and Naica/Sicily receipts. No games were run.')
  return
 }
 assert.equal(positionals.length,1,'pass a Vugg Git repository or use --check')
 const selected=values.seed===undefined?seeds:[Number(values.seed)]
 assert.ok(selected.every(seed=>seeds.includes(seed)),'seed must be 42, 7 or 289')
 const result=await experiment(positionals[0],values.ref??pinned,selected)
 if(values.output)fs.writeFileSync(values.output,JSON.stringify(result,null,2)+'\n',{flag:'wx'})
 verify(result,selected)
 for(const g of result.groups)console.log('PASS',g.id,'seed',g.seed,'through step',g.rows.original.steps,'necessity and sufficiency')
}
module.exports={verifyGroup,verify,checkArchive}
if(require.main===module)main().catch(e=>{console.error(e.stack.slice(0,2048));process.exitCode=1})
