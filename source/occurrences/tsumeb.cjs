// node tsumeb.cjs /path/to/Vugg-Simulator [--check | --write]
// Offline copies from Git only. In-memory probes restore every instrumented function.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {run,revision,recipe,html,read,digest}=require('./salinity.cjs')
const root=path.resolve(__dirname,'../..')
const eventStep=70
function probe({seed,field,hydration,stop,id='supergene_oxidation',complete=false}){
 const factory=SCENARIOS[id]
 rng=new SeededRandom(seed)
 const {conditions,events,defaultSteps}=factory()
 const parsed=conditions.fluid.salinity
 if(field!==parsed)conditions.fluid.salinity=field
 const snap=c=>{
  const f=c.fluid
  return {temperature_C:c.temperature,pressure_kbar:c.pressure,pH:f.pH,salinity_per_mille:f.salinity,
   concentration:f.concentration,Ca:f.Ca,S_total:f.S,sulfate_S:sulfateAvailablePpm(f,c.temperature),
   explicitPools:!!f.sulfurPoolsExplicit,Pb:f.Pb,Na:f.Na,Cl:f.Cl,O2:f.O2}
 }
 const obs={seed,field,hydration,parsed,opening:snap(conditions),scale:timeScale}
 const history=[],calls=[],draws=[]
 const trigger=events.find(e=>e.step===stop)
 if(trigger){
  const event=trigger.apply_fn
  trigger.apply_fn=function(c){
   obs.beforeEvent=snap(c)
   const result=event.apply(this,arguments)
   obs.afterEvent=snap(c)
   return result
  }
 }
 if(complete)Object.assign(obs,{id,stop,defaultSteps,event:trigger?.type||null})
 const aw=waterActivityAssessment,si=saturationIndex_selenite,engine=MINERAL_ENGINES.selenite
 const score=computeInitiative,allocate=computeGraduatedAllocations,budget=applyStoichiometricGrowthBudget
 const evalSystem=evaluateCaSO4System,uniform=rng.uniform
 let probing=false,inside=false,inEngine=false,lookups=0,seen=new Set(),at=0
 function species(f,T,P){
  const sulfate=sulfateAvailablePpm(f,T)
  const a=Object.assign(Object.create(Object.getPrototypeOf(f)),f,{S:sulfate})
  const I=ionicStrength(a)
  const ion=k=>({molal:ppmToMolality(a[k],SPECIES_PROPERTIES[k].molarMass),
   gamma:10**daviesLogGamma(SPECIES_PROPERTIES[k].charge,I),activity:speciesActivity(a,k,I)})
  return {I,Ca:ion('Ca'),sulfate:ion('S'),logKsp:getSulfateLogKspAtPressure('selenite',T,P)}
 }
 // Capacity controls use only a disposable copy of the local allocation at the final debit.
 // The engine request, supersaturation, RNG and initiative have already been fixed.
 function capacity(c,z){
  const request=z.thickness_um
  const perUm={Ca:stoichiometricBudgetDebitPpmPerUm('Ca',1),S:stoichiometricBudgetDebitPpmPerUm('S',1)}
  const pool=stoichiometricReservoirSpecies('selenite','S',c.fluid)
  const controls={}
  for(const [name,Ca,S,multiplier=1] of [
   ['unchanged',c.fluid.Ca,c.fluid[pool]],
   ['tenfoldConcentration',c.fluid.Ca,c.fluid[pool],10],
   ['tenfoldBoth',10*c.fluid.Ca,10*c.fluid[pool]],
   ['halfCaDemand',request*perUm.Ca/2,c.fluid[pool]],
   ['halfSulfateDemand',c.fluid.Ca,request*perUm.S/2]]){
   const fluid=Object.assign(Object.create(Object.getPrototypeOf(c.fluid)),c.fluid,{Ca,[pool]:S,concentration:c.fluid.concentration*multiplier})
   if(fluid.sulfurPoolsExplicit)syncExplicitSulfurTotal(fluid)
   const trial={thickness_um:request,growth_rate:z.growth_rate}
   budget({mineral:'selenite',zones:[]},trial,{fluid,temperature:c.temperature,pressure:c.pressure})
   controls[name]={Ca,S,concentration:fluid.concentration,accepted_um:trial.thickness_um,limit:trial._stoichiometric_budget_cap?.limiting_species||null}
  }
  return {pool,perUm,controls}
 }
 try{
  // Intervene on the hydration factor inside gypsum SI only. Leave phase assessment
  // and all other readers of the stored salinity field on their own path.
  saturationIndex_selenite=function(){
   const prev=inside;inside=true
   try{return si.apply(this,arguments)}finally{inside=prev}
  }
  waterActivityAssessment=function(f,T){
   if(!inside)return aw(f,T)
   if(!probing){lookups++;seen.add(f.salinity)}
   const result=aw(field===hydration?f:{salinity:hydration},T)
   if(inEngine)obs.aw={value:result.value,wt:result.naclWeightPercentEquivalent,status:result.status,temperatureExact_C:String(T),uncertainty:result.uncertainty}
   return result
  }
  evaluateCaSO4System=function(f,T,P){
   const result=evalSystem(f,T,P)
   if(!obs.firstEvaluation&&Number.isFinite(result.gypsumSI)){
    obs.firstEvaluation={step:at,SI:result.gypsumSI,admissible:result.gypsumPrimaryAdmissible}
   }
   if(!obs.firstAdmissible&&result.gypsumPrimaryAdmissible)obs.firstAdmissible=at
   if(inEngine){
    probing=true
    inEngine=false
    try{
     const altered=Object.assign(Object.create(Object.getPrototypeOf(f)),f,{concentration:10*f.concentration})
     obs.concentrationProbe={value:altered.concentration,SI:evalSystem(altered,T,P).gypsumSI}
    }finally{probing=false;inEngine=true}
   }
   if(complete&&inEngine)obs.phaseAssessment={nominal:result.phase.nominalPhase,
    aw:result.phase.waterActivity.value,uncertainty_C:result.phase.uncertaintyC}
   if(inEngine)obs.system={local:snap({fluid:f,temperature:T,pressure:P}),...species(f,T,P),
    SI:result.gypsumSI,anhydriteSI:result.anhydriteSI,omega:result.gypsumOmega,
    admissible:result.gypsumPrimaryAdmissible,phase:result.phase.phase,boundary_C:result.phase.boundaryC}
   return result
  }
  rng.uniform=function(lo,hi){
   const v=uniform.apply(this,arguments)
   if(inEngine)draws.push([lo,hi,v])
   return v
  }
  MINERAL_ENGINES.selenite=function(cr,c,step){
   if(at>stop)return engine(cr,c,step)
   inEngine=true
   try{
    const result=engine(cr,c,step)
    obs.engine={step,id:cr.crystal_id,raw_um:result?.thickness_um,draws}
    return result
   }finally{inEngine=false}
  }
  computeInitiative=function(mineral,sigma,f,active){
   const result=score.apply(this,arguments)
   calls.push([result.mineral,result.sigma,result.baseInitiative,result.finalInitiative])
   if(complete&&at===stop&&mineral==='selenite')obs.modifiers=result.modifiers.map(m=>[m.source,m.value])
   if(at<=stop&&mineral==='selenite')obs.initiative={sigma,base:result.baseInitiative,final:result.finalInitiative,active:[...active]}
   return result
  }
  computeGraduatedAllocations=function(runs,f){
   const result=allocate.apply(this,arguments)
   const r=runs.find(r=>r.mineral==='selenite')
   if(r&&at<=stop)obs.competition={scaling:result.get(r.crystal_id)?.scaling??1,requested_um:r.desired_thickness_um,
    demand:r.debit_per_species,group:runs.map(x=>x.mineral)}
   return result
  }
  applyStoichiometricGrowthBudget=function(cr,z,c){
   if(cr.mineral!=='selenite'||at>stop)return budget.apply(this,arguments)
   obs.capacity=capacity(c,z)
   const altered=Object.assign(Object.create(Object.getPrototypeOf(c.fluid)),c.fluid,{concentration:10*c.fluid.concentration})
   probing=true
   obs.preDebitProbe={I:ionicStrength(c.fluid),SI:evalSystem(c.fluid,c.temperature,c.pressure).gypsumSI,
    alteredSI:evalSystem(altered,c.temperature,c.pressure).gypsumSI}
   probing=false
   const before=snap(c),requested=z.thickness_um
   const result=budget.apply(this,arguments)
   obs.booking={before,requested_um:requested,accepted_um:z.thickness_um,after:snap(c),cap:z._stoichiometric_budget_cap||null}
   return result
  }
  const sim=new VugSimulator(conditions,events)
  const oldNuc=sim.nucleate
  sim.nucleate=function(m,pos,sigma){
   const result=oldNuc.apply(this,arguments)
   if(m==='selenite'&&at<=stop){
    const addr=this.wall_state.chemistryAddressForCrystal(result)
    obs.nucleation={step:this.step,id:result.crystal_id,sigma,threshold:MINERAL_GATES_selenite.sigma_crit,
     vertex:addr?.vertexIndex,ring:addr?.ringIdx,bulk:snap(this.conditions)}
   }
   return result
  }
  for(let i=1;i<=(complete?defaultSteps:stop);i++){
   at=i
   sim.run_step()
   const c=sim.conditions
   if(i===stop)obs.growth_um=sim.crystals.find(x=>x.mineral==='selenite')?.total_growth_um
   history.push({step:i,state:[c.temperature,c.pressure,ionicStrength(c.fluid)],calls:calls.splice(0),
    crystals:sim.crystals.map(x=>[x.mineral,x.nucleation_step,x.zones.length,x.total_growth_um])})
  }
  if(complete)obs.finalSelenite=sim.crystals.filter(x=>x.mineral==='selenite').map(x=>[x.nucleation_step,x.zones.length,x.total_growth_um])
  obs.hydrationLookups=lookups
  obs.observedPpt=[...seen]
  return {obs,history}
 }finally{
  saturationIndex_selenite=si;waterActivityAssessment=aw;evaluateCaSO4System=evalSystem
  rng.uniform=uniform;MINERAL_ENGINES.selenite=engine;computeInitiative=score
  computeGraduatedAllocations=allocate;applyStoichiometricGrowthBudget=budget
 }
}
const rounded=obj=>JSON.parse(JSON.stringify(obj,(k,v)=>typeof v==='number'?Number(v.toPrecision(12)):v))
async function series(page){
 const out=[]
 for(const seed of [42,7,289])for(const [field,hydration]of [[2,2],[20,20],[20,2],[2,20]]){
  const result=rounded(await page.evaluate(probe,{seed,field,hydration,stop:eventStep}))
  const {obs,history}=result
  const row={...obs,prior_sha256:digest(JSON.stringify(history.slice(0,-1))),through_70_sha256:digest(JSON.stringify(history))}
  console.log(seed,field,hydration,obs.growth_um)
  out.push(row)

 }
 return out
}

const sourcePaths={
 note:['data/locality_chemistry.json','934','934'],input:['data/scenarios.json5','1878','1892'],
 event:['data/scenarios.json5','1929','1929'],handler:['js/70i-supergene.ts','94','143'],
 loading:['js/70-events.ts','910','953'],assignment:['js/20-chemistry-fluid.ts','123','123'],
 water:['js/20a-chemistry-activity.ts','231','268'],ions:['js/20a-chemistry-activity.ts','144','201'],
 reservoirs:['js/20c-chemistry-redox.ts','535','539'],mass:['js/20a-chemistry-activity.ts','109','112'],
 saturation:['js/40b-supersat-sulfate-Ksp.ts','54','91'],gate:['js/40b-supersat-sulfate-Ksp.ts','148','171'],
 phase:['js/24-pressure-science.ts','264','292'],sigma:['js/40-supersat-sulfate.ts','454','458'],
 birth:['js/90-nucleation-sulfate.ts','184','201'],local:['js/85b-simulator-nucleate.ts','1520','1545'],
 growth:['js/60-engines-sulfate.ts','489','509'],initiative:['js/43-initiative.ts','220','241'],
 allocation:['js/85b-simulator-nucleate.ts','1762','1831'],scale:['js/85b-simulator-nucleate.ts','1378','1395'],
 demand:['js/19-mineral-stoichiometry.ts','682','690'],formula:['js/19-mineral-stoichiometry.ts','223','223'],
 pool:['js/19-mineral-stoichiometry.ts','771','775'],budget:['js/19-mineral-stoichiometry.ts','1065','1153'],
 commit:['js/85-simulator.ts','1005','1022']
}
function sources(){
 const files={},links={}
 for(const [k,[file,lo,hi]] of Object.entries(sourcePaths)){
  if(!files[file])files[file]=read(file)
  const lines=files[file].toString().split(/\r?\n/)
  assert.ok(lines[hi-1]&&+lo<=+hi,k)
  links[k]='https://github.com/Syntaxswine/Vugg-Simulator/blob/'+revision+'/'+file+'#L'+lo+(hi===lo?'':'-L'+hi)
 }
 assert.match(files['data/locality_chemistry.json'].toString().split(/\r?\n/)[933],/salinity stays at 2 wt%/)
 return {links,file_sha256:Object.fromEntries(Object.entries(files).map(([f,b])=>[f,digest(b)]))}
}
const near=(a,b,tol=1e-8)=>assert.ok(Math.abs(a-b)<tol,JSON.stringify([a,b,tol]))
function verify(rows){
 const anchors=['replays','followup'].flatMap(name=>{
  const data=JSON.parse(fs.readFileSync(path.join(root,'Vugg-salinity-'+name+'.json'),'utf8'))
  assert.equal(data.revision,revision)
  assert.equal(data.scenarios_sha256,digest(recipe))
  assert.equal(data.game_sha256,digest(html))
  return data.rows.filter(r=>r.id==='supergene_oxidation')
 })
 assert.equal(rows.length,12)
 for(const seed of [42,7,289]){
  const group=rows.filter(r=>r.seed===seed)
  const [base,full,fixed,only]=group
  assert.deepEqual(group.map(r=>[r.field,r.hydration]),[[2,2],[20,20],[20,2],[2,20]])
  const anchor=anchors.find(r=>r.seed===seed)
  assert.equal(anchor.crystals.step,eventStep)
  assert.equal(anchor.calls.step,eventStep)
  assert.equal(base.through_70_sha256,fixed.through_70_sha256)
  assert.equal(full.through_70_sha256,only.through_70_sha256)
  assert.notEqual(base.through_70_sha256,full.through_70_sha256)
  near(full.system.SI-base.system.SI,2*Math.log10(full.aw.value/base.aw.value))
  assert.ok(full.growth_um<base.growth_um)
  for(const r of group){
   const {engine,booking,capacity,system:s,competition,initiative,aw}=r
   const side=r.hydration===2?'before':'after'
   assert.equal(r.parsed,2)
   assert.equal(r.prior_sha256,base.prior_sha256)
   assert.deepEqual(r.observedPpt,[r.field])
   assert.ok(r.hydrationLookups>0)
   near(r.afterEvent.Ca-r.beforeEvent.Ca,350)
   near(r.afterEvent.sulfate_S-r.beforeEvent.sulfate_S,350)
   assert.equal(aw.wt,r.hydration/10)
   assert.equal(s.local.salinity_per_mille,r.field)
   for(const k of ['Ca','sulfate_S','Na','Cl','concentration','temperature_C','pH'])assert.equal(s.local[k],base.system.local[k])
   for(const k of ['I','Ca','sulfate','anhydriteSI','logKsp','phase'])assert.deepEqual(s[k],base.system[k])
   near(s.Ca.molal,s.local.Ca/40080)
   near(s.sulfate.molal,s.local.sulfate_S/32070)
   for(const ion of [s.Ca,s.sulfate])near(ion.activity,ion.gamma*ion.molal)
   near(s.SI,Math.log10(s.Ca.activity*s.sulfate.activity*aw.value**2)-s.logKsp)
   near(s.omega,10**s.SI)
   assert.equal(s.admissible,true)
   assert.equal(r.firstEvaluation.step,1)
   assert.ok(r.firstEvaluation.SI<0&&!r.firstEvaluation.admissible)
   near(r.firstEvaluation.SI-base.firstEvaluation.SI,2*Math.log10(aw.value/base.aw.value))
   assert.equal(r.firstAdmissible,eventStep)
   const exactT=Number(aw.temperatureExact_C)
   assert.ok(exactT>50&&exactT-50<1e-10)
   assert.equal(aw.status,'temperature-extrapolation')
   assert.equal(r.nucleation.step,eventStep)
   assert.equal(r.nucleation.vertex,base.nucleation.vertex)
   assert.ok(r.nucleation.sigma>r.nucleation.threshold)
   assert.equal(engine.step,eventStep)
   assert.equal(engine.id,r.nucleation.id)
   assert.deepEqual(engine.draws,base.engine.draws)
   assert.equal(engine.draws.length,1)
   near(engine.raw_um,6*(s.omega-1)*engine.draws[0][2])
   near(initiative.sigma,s.omega)
   near(initiative.base,10*Math.log10(100*s.omega+1))
   near(initiative.final,anchor.calls[side][3])
   near(initiative.sigma,anchor.calls[side][1])
   assert.equal(competition.scaling,1)
   near(engine.raw_um*r.scale,competition.requested_um)
   near(competition.requested_um,booking.requested_um)
   assert.equal(booking.cap,null)
   near(booking.requested_um,booking.accepted_um)
   near(booking.accepted_um,r.growth_um)
   near(r.growth_um,anchor.crystals[side][3])
   near(booking.before.Ca-booking.after.Ca,competition.demand.Ca)
   near(booking.before.sulfate_S-booking.after.sulfate_S,competition.demand.S_sulfate)
   near(r.concentrationProbe.SI,s.SI)
   near(r.preDebitProbe.SI,r.preDebitProbe.alteredSI)
   for(const [k,t] of Object.entries(capacity.controls)){
    const scarce=k.startsWith('half')
    near(t.accepted_um,r.growth_um*(scarce ? 0.5 : 1))
    assert.equal(t.limit,scarce?(k==='halfCaDemand'?'Ca':'S_sulfate'):null)
   }
  }
 }
}
async function main(){
 const refs=sources()
 const file=path.join(root,'Vugg-Tsumeb.json')
 const saved=process.argv.includes('--check')
 assert.ok(!(saved&&process.argv.includes('--write')))
 const rows=saved?JSON.parse(fs.readFileSync(file,'utf8')).rows:await run(series)
 verify(rows)
 const report={revision,game_sha256:digest(html),scenarios_sha256:digest(recipe),scenario:'supergene_oxidation',
  end_step:eventStep,units:'Salinity in mass per mille. Ca and sulfate-S in model ppm, sulfur by mass of S. Thickness in micrometres.',
  history:'SHA-256 of ordered step-end T, P, ionic strength, initiative tuples and crystal tuples at 12 significant digits. Prefix through 69 and full through 70.',
  ...refs,rows}
 if(process.argv.includes('--write'))fs.writeFileSync(file,JSON.stringify(report,null,2)+'\n')
 else assert.deepEqual(report,JSON.parse(fs.readFileSync(file,'utf8')))
 console.log('Verified the step-70 causal chain, 12 replays and 60 fixed-request budget tests.')
}
module.exports={probe,rounded,sourcePaths,near}
if(require.main===module)main().catch(e=>{console.error(e.stack.slice(0,1000));process.exitCode=1})
