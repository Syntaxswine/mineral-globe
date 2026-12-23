// A single in-memory intervention, scoped to gypsum SI. No changes to saved games.
const {snapshot,pinned,digest}=require('./vugg-snapshot.cjs')
const assert=require('node:assert/strict')
const cases={supergene_oxidation:[2,200],naica_geothermal:[4,320],sicily_solfifera:[5,200]}
const seeds=[42,7,289]
const hash=x=>digest(JSON.stringify(x))
const arms=['original','tenfold','frozen','isolated']
function replay({id,seed,field,lookup,steps,initial}){
 const check=(ok,what)=>{if(!ok)throw Error(id+' seed '+seed+' '+what)}
 rng=new SeededRandom(seed)
 const {conditions,events,defaultSteps}=SCENARIOS[id]()
 check(defaultSteps===steps&&conditions.fluid.salinity===initial,'starting value or run length changed, review the fixture')
 if(field!==initial)conditions.fluid.salinity=field
 const original=saturationIndex_selenite,activity=waterActivityAssessment,initiative=computeInitiative
 const debit=applyStoichiometricGrowthBudget,allocation=computeGraduatedAllocations
 const history=[],calls=[],budgets=[],competition=[],hydration=[]
 let inGypsum=false,uses=0
 const fluids=f=>[f.Ca,f.S,f.S_sulfate??null,f.concentration]
 try{
  saturationIndex_selenite=function(f,t,p){
   const prev=inGypsum
   inGypsum=true
   try{return original.apply(this,arguments)}
   finally{inGypsum=prev}
  }
  waterActivityAssessment=function(f,t){
   if(!inGypsum)return activity.apply(this,arguments)
   check(f.salinity===field,'local salinity differs from stored field')
   // Give only this lookup a shadow salinity. All other properties still resolve on the real fluid.
   const scoped=lookup===field?f:Object.create(f,{salinity:{value:lookup,enumerable:true}})
   const result=activity(scoped,t)
   check(result.naclWeightPercentEquivalent===lookup/10&&Number.isFinite(result.value),'unrecognized activity result')
   uses++
   hydration.push(result.value)
   return result
  }
  computeInitiative=function(){
   const r=initiative.apply(this,arguments)
   calls.push([r.mineral,r.sigma,r.baseInitiative,r.finalInitiative])
   return r
  }
  computeGraduatedAllocations=function(runs,fluid){
   const result=allocation.apply(this,arguments)
   for(const r of runs)if(r.mineral==='selenite')
    competition.push([r.crystal_id,r.initiative,r.desired_thickness_um,result.get(r.crystal_id)?.scaling??1,
     runs.map(x=>x.mineral)])
   return result
  }
  applyStoichiometricGrowthBudget=function(crystal,zone,c){
   if(crystal.mineral!=='selenite')return debit.apply(this,arguments)
   const before=fluids(c.fluid),request=zone.thickness_um
   const result=debit.apply(this,arguments)
   budgets.push([crystal.crystal_id,before,request,zone.thickness_um,fluids(c.fluid)])
   return result
  }
  const sim=new VugSimulator(conditions,events)
  for(let step=1;step<=steps;step++){
   sim.run_step()
   const c=sim.conditions
   const crystals=sim.crystals.map(x=>[x.mineral,x.nucleation_step,x.zones.length,x.total_growth_um])
   const selenite=sim.crystals.filter(x=>x.mineral==='selenite').map(x=>
    [x.crystal_id,x.nucleation_step,x.zones.length,x.total_growth_um,x.zones.at(-1)?.thickness_um??null])
   history.push({step,state:[c.temperature,c.pressure,ionicStrength(c.fluid)],calls:calls.splice(0),crystals,selenite,
    inventory:fluids(c.fluid),budgets:budgets.splice(0),competition:competition.splice(0)})
  }
  return {uses,activity:[...new Set(hydration)],history}
 }finally{
  saturationIndex_selenite=original
  waterActivityAssessment=activity
  computeInitiative=initiative
  applyStoichiometricGrowthBudget=debit
  computeGraduatedAllocations=allocation
 }
}
const channels=['selenite','inventory','budgets','competition','calls','crystals','state']
const round=(_,v)=>{
 if(typeof v!=='number')return v
 assert.ok(Number.isFinite(v),'nonfinite value in replay')
 return Number(v.toPrecision(12))
}
function summarize(trace){
 const {history,activity,uses}=trace
 const first=history.find(r=>r.selenite.length)
 const hashOld=rows=>hash(rows.map(({step,state,calls,crystals})=>({step,state,calls,crystals})))
 const sums=Object.fromEntries(channels.map(k=>[k,hash(history.map(r=>r[k]))]))
 return {steps:history.length,uses,activity,firstStep:first?.step,first:first?.selenite,final:history.at(-1).selenite,
  firstCall:first?.calls.find(c=>c[0]==='selenite'),firstBudget:first?.budgets[0],
  budgetCount:history.reduce((n,r)=>n+r.budgets.length,0),allocationCount:history.reduce((n,r)=>n+r.competition.length,0),
  legacyFirst:hashOld(history.slice(0,first?.step)),legacyFull:hashOld(history),sums}
}
function differences(left,right){
 const diff={}
 for(const k of channels){
  const i=left.findIndex((row,j)=>JSON.stringify(row[k])!==JSON.stringify(right[j][k]))
  if(i<0)continue
  const a=left[i][k],b=right[i][k]
  let j=0
  while(j<Math.max(a.length,b.length)&&JSON.stringify(a[j])===JSON.stringify(b[j]))j++
  diff[k]={step:i+1,index:j,before:a[j]??null,after:b[j]??null}
 }
 return diff
}
async function experiment(repo,ref=pinned,selected=seeds){
 const {run,revision,html,recipe}=snapshot(repo,ref)
 const groups=[]
 const meta={revision,game_sha256:digest(html),scenarios_sha256:digest(recipe)}
 console.log('Vugg',revision)
 await run(async(...pages)=>Promise.all(pages.map(async(page,index)=>{
  const seed=selected[index]
  for(const [id,[initial,steps]] of Object.entries(cases)){
   const high=10*initial,rows={},traces=[]
   for(const [field,lookup] of [[initial,initial],[high,high],[high,initial],[initial,high]]){
    const arm=arms[traces.length]
    const raw=await page.evaluate(replay,{id,seed,field,lookup,steps,initial})
    const trace=JSON.parse(JSON.stringify(raw,round))
    const summary=summarize(trace)
    rows[arm]={field,lookup,...summary}
    traces.push(trace.history)
    console.log(id,seed,arm,summary.firstStep,'last step',summary.steps,'selenite crystals',summary.final.length,summary.sums.selenite.slice(0,10))
   }
   const [a,b,f,i]=traces
   const differencesByArm={intervention:differences(a,b),necessity:differences(a,f),sufficiency:differences(b,i)}
   groups.push({seed,id,rows,differencesByArm})

  }
 })),selected.length)
 groups.sort((a,b)=>seeds.indexOf(a.seed)-seeds.indexOf(b.seed)||a.id.localeCompare(b.id))
 return {...meta,groups}
}
module.exports={cases,seeds,channels,arms,experiment,summarize,differences}
