// node selenite.cjs /path/to/Vugg-Simulator [--check | --write]
// Tsumeb's first-crystal diagnostics plus full-duration comparison for two scenarios.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {run,revision,recipe,html,read,digest}=require('./salinity.cjs')
const {probe,rounded,sourcePaths,near}=require('./tsumeb.cjs')
const root=path.resolve(__dirname,'../..')
const cases={naica_geothermal:{base:4,stop:1,steps:320},sicily_solfifera:{base:5,stop:15,steps:200}}
const seeds=[42,7,289]
const hash=v=>digest(JSON.stringify(v))
function compare(a,b){
 const result={}
 for(const key of ['calls','crystals','state']){
  const i=a.findIndex((r,j)=>JSON.stringify(r[key])!==JSON.stringify(b[j][key]))
  if(i<0)continue
  const x=a[i][key],y=b[i][key]
  let j=0
  while(j<Math.max(x.length,y.length)&&JSON.stringify(x[j])===JSON.stringify(y[j]))j++
  result[key]={step:i+1,index:j,before:x[j]??null,after:y[j]??null}
 }
 return result
}
async function series(page){
 const groups=[]
 for(const seed of seeds)for(const [id,{base,stop}] of Object.entries(cases)){
  const high=10*base,rows=[],traces=[]
  for(const [field,hydration]of [[base,base],[high,high],[high,base],[base,high]]){
   const {obs,history}=rounded(await page.evaluate(probe,{id,seed,field,hydration,stop,complete:true}))
   const last=history.at(-1)
   const counts={}
   for(const [k] of last.crystals)counts[k]=(counts[k]||0)+1
   const sums={prior:hash(history.slice(0,stop-1)),first:hash(history.slice(0,stop)),full:hash(history),
    state:hash(history.map(r=>r.state)),calls:hash(history.map(r=>r.calls)),crystals:hash(history.map(r=>r.crystals))}
   rows.push({...obs,counts,sha256:sums,initiativeCalls:history.reduce((n,r)=>r.calls.length+n,0)})
   traces.push(history)
   console.log(id,seed,field,hydration,obs.growth_um,obs.finalSelenite[0]?.[2],sums.full.slice(0,10))
  }
  const [original,tenfold,held,isolated]=traces
  groups.push({id,seed,rows,changes:{tenfold:compare(original,tenfold),heldVsOriginal:compare(original,held),isolatedVsTenfold:compare(tenfold,isolated)}})
  if(process.env.SELENITE_CHECKPOINT)fs.writeFileSync(process.env.SELENITE_CHECKPOINT,JSON.stringify(groups))
 }
 return groups
}

function sources(){
 const {note,input,event,handler,...common}=sourcePaths
 const refs={...common,
  naica:['data/scenarios.json5',1336,1367],naicaPulses:['data/scenarios.json5',1386,1393],
  naicaCooling:['js/70k-evaporite.ts',121,142],
  sicily:['data/scenarios.json5',4402,4453],sicilyPulses:['data/scenarios.json5',4499,4508],
  sicilyDissolution:['js/70n-sicily.ts',34,46],reduction:['js/70n-sicily.ts',49,70],
  partition:['js/20c-chemistry-redox.ts',508,539],edge:['js/43-initiative.ts',135,145]}
 const files={},links={}
 for(const [k,[file,lo,hi]] of Object.entries(refs)){
  files[file]??=read(file)
  const lines=files[file].toString().split(/\r?\n/)
  assert.ok(lines[lo-1]&&lines[hi-1]&&+lo<=+hi,k)
  links[k]='https://github.com/Syntaxswine/Vugg-Simulator/blob/'+revision+'/'+file+'#L'+lo+(hi===lo?'':'-L'+hi)
 }
 return {links,file_sha256:Object.fromEntries(Object.entries(files).map(([f,b])=>[f,digest(b)]))}
}
function verify(groups){
 const anchors=['replays','followup'].flatMap(name=>{
  const data=JSON.parse(fs.readFileSync(path.join(root,'Vugg-salinity-'+name+'.json'),'utf8'))
  assert.equal(data.revision,revision)
  assert.equal(data.scenarios_sha256,digest(recipe))
  assert.equal(data.game_sha256,digest(html))
  return data.rows
 })
 assert.deepEqual(groups.map(g=>[g.seed,g.id]),seeds.flatMap(seed=>Object.keys(cases).map(id=>[seed,id])))
 for(const {id,seed,rows,changes} of groups){
  const {base,stop,steps}=cases[id],high=10*base,naica=id==='naica_geothermal'
  const anchor=anchors.find(r=>r.id===id&&r.seed===seed)
  const [a,b,held,isolated]=rows
  assert.deepEqual(rows.map(r=>[r.field,r.hydration]),[[base,base],[high,high],[high,base],[base,high]])
  assert.deepEqual(changes.heldVsOriginal,{})
  assert.deepEqual(changes.isolatedVsTenfold,{})
  assert.deepEqual(changes.tenfold,{calls:anchor.calls,crystals:anchor.crystals})
  assert.deepEqual(a.sha256,held.sha256)
  assert.deepEqual(b.sha256,isolated.sha256)
  assert.notEqual(a.sha256.crystals,b.sha256.crystals)
  assert.equal(a.sha256.state,b.sha256.state)
  assert.ok(a.growth_um>b.growth_um)
  assert.ok(a.finalSelenite[0][2]>b.finalSelenite[0][2])
  for(const r of rows){
   const {system:s,booking,engine,capacity,competition,aw,initiative,nucleation}=r
   const byField=r.field===base?a:b,byLookup=r.hydration===base?a:b
   const prev=r.hydration===base?anchor.baseline:anchor.test
   assert.deepEqual([r.id,r.seed,r.stop,r.defaultSteps,r.parsed],[id,seed,stop,steps,base])
   assert.equal(r.sha256.prior,a.sha256.prior)
   assert.deepEqual(r.observedPpt,[r.field])
   assert.ok(r.hydrationLookups>=steps)
   assert.equal(r.firstEvaluation.step,1)
   assert.equal(r.firstEvaluation.admissible,naica)
   assert.equal(r.firstAdmissible,stop)
   assert.equal(aw.wt,r.hydration/10)
   assert.equal(aw.status,naica?'temperature-extrapolation':'calibrated-proxy')
   assert.equal(s.local.salinity_per_mille,r.field)
   assert.equal(s.phase,naica&&r.field===high?'uncertain':'gypsum')
   assert.equal(r.phaseAssessment.nominal,'gypsum')
   assert.equal(r.phaseAssessment.aw,byField.aw.value)
   assert.equal(s.boundary_C,byField.system.boundary_C)
   assert.equal(aw.value,byLookup.aw.value)
   assert.equal(s.local.explicitPools,!naica)
   assert.equal(capacity.pool,naica?'S':'S_sulfate')
   assert.equal(r.event,naica?null:'sicily_gypsum_dissolution')
   if(naica){
    assert.equal(s.local.S_total,500)
    near(s.local.sulfate_S,351.297525705)
   }else{
    near(r.afterEvent.Ca-r.beforeEvent.Ca,200)
    near(r.afterEvent.sulfate_S-r.beforeEvent.sulfate_S,100)
    near(r.afterEvent.pH-r.beforeEvent.pH,0.3)
    assert.equal(s.local.sulfate_S,400)
   }
   for(const k of ['Ca','sulfate_S','Na','Cl','concentration','temperature_C','pressure_kbar','pH'])
    assert.equal(s.local[k],a.system.local[k])
   for(const k of ['I','Ca','sulfate','anhydriteSI','logKsp'])assert.deepEqual(s[k],a.system[k])
   near(s.Ca.molal,s.local.Ca/40080)
   near(s.sulfate.molal,s.local.sulfate_S/32070)
   for(const ion of [s.Ca,s.sulfate])near(ion.activity,ion.gamma*ion.molal)
   near(s.SI,Math.log10(s.Ca.activity*s.sulfate.activity*aw.value**2)-s.logKsp)
   near(s.SI-a.system.SI,2*Math.log10(aw.value/a.aw.value))
   near(s.omega,10**s.SI)
   assert.ok(s.admissible&&nucleation.sigma>nucleation.threshold)
   assert.deepEqual([nucleation.step,nucleation.vertex,engine.step,engine.id],[stop,a.nucleation.vertex,stop,nucleation.id])
   assert.deepEqual(engine.draws,a.engine.draws)
   assert.equal(engine.draws.length,1)
   near(engine.raw_um,6*(s.omega-1)*engine.draws[0][2])
   near(initiative.sigma,s.omega)
   near(initiative.base,10*Math.log10(100*s.omega+1))
   near(initiative.final,initiative.base+r.modifiers.reduce((sum,[,v])=>sum+v,0))
   assert.equal(Object.fromEntries(r.modifiers)['edge-of-gate'],naica&&r.hydration===high?-1:0)
   assert.equal(competition.scaling,1)
   near(engine.raw_um*r.scale,competition.requested_um)
   near(competition.requested_um,booking.requested_um)
   assert.equal(booking.cap,null)
   near(booking.requested_um,booking.accepted_um)
   near(booking.accepted_um,r.growth_um)
   near(r.growth_um,anchor.crystals[r.hydration===base?'before':'after'][3])
   near(booking.before.Ca-booking.after.Ca,competition.demand.Ca)
   const sulfur=naica?'S_total':'sulfate_S'
   near(booking.before[sulfur]-booking.after[sulfur],competition.demand[capacity.pool])
   near(r.concentrationProbe.SI,s.SI)
   near(r.preDebitProbe.SI,r.preDebitProbe.alteredSI)
   assert.equal(Object.keys(capacity.controls).length,5)
   for(const [k,t] of Object.entries(capacity.controls)){
    const scarce=k.startsWith('half')
    near(t.accepted_um,r.growth_um*(scarce ? 0.5 : 1))
    assert.equal(t.limit,scarce?(k==='halfCaDemand'?'Ca':capacity.pool):null)
   }
   assert.deepEqual(r.counts,prev.counts)
   assert.deepEqual(r.counts,a.counts)
   assert.equal(r.initiativeCalls,prev.initiativeCalls)
   assert.equal(r.finalSelenite.length,1)
   assert.deepEqual(r.finalSelenite,byLookup.finalSelenite)
  }
 }
}
function report(groups){
 verify(groups)
 return {revision,game_sha256:digest(html),scenarios_sha256:digest(recipe),
  units:'Field and hydration lookup in mass per mille. Model ppm for Ca and S by elemental mass. Growth in micrometres.',
  scope:'Diagnostics at the first selenite layer. Crossed hydration inputs remain active through the full default run. Final selenite tuples are birth step, zone count, cumulative growth.',
  history:'SHA-256 of JSON step records rounded to 12 significant digits. Prior excludes first layer, first includes it, full covers all steps. State = temperature, pressure, ionic strength. Ordered calls and crystals use the Tsumeb probe. Phase diagnostics and salinity are outside these hashes.',
  ...sources(),groups}
}
async function main(){
 const file=path.join(root,'Vugg-Selenite.json')
 const check=process.argv.includes('--check'),write=process.argv.includes('--write')
 assert.ok(!(check&&write))
 const saved=write?null:JSON.parse(fs.readFileSync(file,'utf8'))
 const groups=check?saved.groups:await run(series)
 const result=report(groups)
 if(write)fs.writeFileSync(file,JSON.stringify(result,null,2)+'\n')
 else assert.deepEqual(result,saved)
 console.log('Verified 24 full runs, 6,240 steps, 120 budget controls and both crossed histories for each seed and site.')
}
if(require.main===module)main().catch(e=>{console.error(e.stack.slice(0,900));process.exitCode=1})
module.exports={report}
