// node scenario-salinity.cjs /path/to/Vugg-Simulator [--confirm] [--write]
// A/A/B, seed 42. Only the initial scalar changes. The game's events are left intact.
const {run,revision,html,recipe,digest}=require('./salinity.cjs')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
function measure({id,seed}){
 const factory=SCENARIOS[id],spec=factory._json5_spec
 const field=spec.initial.fluid.salinity
 const pp=field??5
 const round=v=>Number(v.toPrecision(12))
 const tuple=c=>[c.mineral,c.nucleation_step,c.zones.length,round(c.total_growth_um)]
 function trial(value){
  rng=new SeededRandom(seed)
  const {conditions:c,events,defaultSteps:n}=factory()
  if(c.fluid.salinity!==pp)throw Error('Unexpected initial value '+id)
  if(value!==null)c.fluid.salinity=value
  const start=waterActivityAssessment(c.fluid,c.temperature)
  const sim=new VugSimulator(c,events),steps=[],changes=[]
  let prev=c.fluid.salinity,calls=[],activityCalls=0
  const score=computeInitiative,activity=waterActivityAssessment
  try{
   computeInitiative=(...args)=>{
    const r=score(...args)
    calls.push([r.mineral,round(r.sigma),round(r.baseInitiative),round(r.finalInitiative)])
    return r
   }
   waterActivityAssessment=(...args)=>{activityCalls++;return activity(...args)}
   for(let i=1;i<=n;i++){
    sim.run_step()
    const v=sim.conditions,f=v.fluid
    if(prev!==f.salinity){
     changes.push([i,round(f.salinity)])
     prev=f.salinity
    }
    steps.push({calls,crystals:sim.crystals.map(tuple),state:[v.temperature,v.pressure,ionicStrength(f)].map(round)})
    calls=[]
   }
  }finally{
   computeInitiative=score
   waterActivityAssessment=activity
  }
  const final=steps.at(-1).crystals
  const counts={}
  for(const [k]of final)counts[k]=(counts[k]??0)+1
  return {steps,summary:{ppt:start.salinityPpt,wt:start.naclWeightPercentEquivalent,aw:round(start.value),
    status:start.status,changes,activityCalls,initiativeCalls:steps.reduce((n,r)=>n+r.calls.length,0),counts}}
 }
 const a=trial(null),aa=trial(null)
 if(JSON.stringify(a)!==JSON.stringify(aa))throw Error('Non-repeatable baseline '+id)
 const row={id,seed,steps:a.steps.length,specHash:factory._scenario_spec_hash,explicit:field!==undefined,
  temperature:spec.initial.temperature_C,baseline:a.summary,controlRepeat:true}
 if(pp*10>300)return row
 const b=trial(pp*10)
 row.test=b.summary
 for(const key of ['calls','crystals','state']){
  const i=a.steps.findIndex((r,j)=>JSON.stringify(r[key])!==JSON.stringify(b.steps[j][key]))
  if(i<0)continue
  const left=a.steps[i][key],right=b.steps[i][key]
  const j=Array.from({length:Math.max(left.length,right.length)},(_,k)=>k).find(k=>JSON.stringify(left[k])!==JSON.stringify(right[k]))
  row[key]={step:i+1,index:j,before:left[j]??null,after:right[j]??null}
 }
 const finalA=a.steps.at(-1).crystals,finalB=b.steps.at(-1).crystals
 row.finalGrowthChanged=JSON.stringify(finalA)!==JSON.stringify(finalB)
 row.countsChanged=[...new Set([...Object.keys(a.summary.counts),...Object.keys(b.summary.counts)])]
  .filter(k=>a.summary.counts[k]!==b.summary.counts[k])
 return row
}
const confirm=process.argv.includes('--confirm')
const followup=['naica_geothermal','sicily_solfifera','supergene_oxidation','grimsel_alpine_cleft']
async function audit(page){
 const ids=await page.evaluate(()=>Object.keys(SCENARIOS).filter(id=>SCENARIOS[id]._json5_spec))
 assert.equal(ids.length,41)
 const rows=[]
 for(const seed of (confirm?[7,289]:[42]))for(const id of (confirm?followup:ids)){
  assert.ok(ids.includes(id))
  const row=await page.evaluate(measure,{id,seed})
  rows.push(row)
  console.log(rows.length,id,row.baseline.ppt,row.baseline.changes.length,row.calls?.step,row.crystals?.step,row.countsChanged?.join(','))
 }
 return {revision,game_sha256:digest(html),scenarios_sha256:digest(recipe),rows}
}
run(audit).then(report=>{
 const file=path.resolve(__dirname,confirm?'../../Vugg-salinity-followup.json':'../../Vugg-salinity-replays.json')
 if(process.argv.includes('--write'))fs.writeFileSync(file,JSON.stringify(report,null,2)+'\n')
 else assert.deepEqual(report,JSON.parse(fs.readFileSync(file,'utf8')))
}).catch(e=>{console.error(e.stack.slice(0,800));process.exitCode=1})
