// node salinity.cjs /path/to/Vugg-Simulator [--write]
// Uses the pinned, shipped browser bundle from Git. No checkout changes or remote fetch.
const assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process')
const { createHash } = require('node:crypto')
const fs = require('node:fs')
const path = require('node:path')
const { tmpdir } = require('node:os')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')
const revision = 'da1d0b9e0f2845a2d16e503883e3e7144be84174'
const read = name => execFileSync('git', ['-C', process.argv[2], 'show', revision+':'+name], {maxBuffer:32*1024*1024})
const digest = data => createHash('sha256').update(data).digest('hex')
const html = read('index.html')
const recipe = read('data/scenarios.json5')
async function run(task=page=>page.evaluate(probe)) {
 const dir=fs.mkdtempSync(path.join(tmpdir(),'grimsel-audit-'))
 const file=path.join(dir,'index.html')
 let browser
 try {
  fs.writeFileSync(file,html)
  browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
  const context=await browser.newContext({offline:true,serviceWorkers:'block'})
  const page=await context.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message.slice(0,150)))
  await page.goto(pathToFileURL(file).href,{timeout:30000})
  await page.waitForFunction(()=>typeof SCENARIOS!=='undefined' && SCENARIOS.grimsel_alpine_cleft &&
    Number.isFinite(sulfateSaturationIndex('selenite',{Ca:1000,S:1000},25)),null,{timeout:15000})
  const embedded=await page.evaluate(async()=> (await (await fetch('./data/scenarios.json5')).text()))
  assert.equal(digest(embedded),digest(recipe),'bundled scenario asset differs from Git')
  const results=await task(page)
  assert.deepEqual(errors,[])
  return results
 } finally {
  try { if(browser)await browser.close() }
  finally { fs.rmSync(file,{force:true});fs.rmdirSync(dir) }
 }
}

// Executed inside the shipped game. All fluids and both runs live only in this browser context.
function probe(){
 const blank=Object.fromEntries(Object.keys(SPECIES_PROPERTIES).map(k=>[k,0]))
 const {Na,Cl}=SPECIES_PROPERTIES, M=Na.molarMass+Cl.molarMass
 const {conditions:c}=SCENARIOS.grimsel_alpine_cleft()
 const initial={ppt:c.fluid.salinity,Na:c.fluid.Na,Cl:c.fluid.Cl,I:ionicStrength(c.fluid),
   T:c.temperature,kbar:c.pressure,activity:waterActivityAssessment(c.fluid,c.temperature),
   quartzRatio:c.quartz_equilibrium_ratio(),quartzSigma:c.supersaturation_quartz()}
 function control(salinity){
  // Fixed ion inventory isolates a_w. A separate halite probe holds Na, Cl and concentration fixed.
  const f=new FluidChemistry({...blank,Ca:1000,S_sulfate:1000,sulfurPoolsExplicit:true,salinity,pH:7})
  const p=new VugConditions({temperature:25,pressure:0.001,fluid:f})
  const e=evaluateCaSO4System(f,p.temperature,p.pressure)
  const sigma=p.supersaturation_selenite()
  const score=computeInitiative('selenite',sigma,{temperature:25},['selenite'])
  const halite=new VugConditions({temperature:25,pressure:0.001,
   fluid:new FluidChemistry({...blank,Na:20000,Cl:20000,pH:7,salinity,concentration:1})})
  return {gypsumSI:e.gypsumSI,anhydriteSI:e.anhydriteSI,gypsumSigma:sigma,
   base:score.baseInitiative,initiative:score.finalInitiative,boundaryC:e.phase.boundaryC,
   haliteSigma:halite.supersaturation_halite()}
 }
 const rows=[]
 for(const wt of [1,2,3]){
  // 1 kg of solution. Concentrations in Vugg are mg per kg of solvent.
  const salt=10*wt, water=1000-salt, n=salt/M, m=n/(water/1000)
  for(const ppt of [wt*10,wt]){
   const fluid=new FluidChemistry({...blank,Na:m*Na.molarMass*1000,Cl:m*Cl.molarMass*1000,pH:7,salinity:ppt})
   const cold=waterActivityAssessment(fluid,25),hot=waterActivityAssessment(fluid,450)
   rows.push({wt,ppt:fluid.salinity,Na:fluid.Na,Cl:fluid.Cl,mNa:ppmToMolality(fluid.Na,Na.molarMass),
    mCl:ppmToMolality(fluid.Cl,Cl.molarMass),I:ionicStrength(fluid),xNaCl:n/(n+water/18.0153),
    aw:cold.value,aw450:hot.value,status:cold.status,status450:hot.status,...control(ppt)})
  }
 }
 function trial(raw){
  rng=new SeededRandom(42)
  const {conditions,events,defaultSteps}=SCENARIOS.grimsel_alpine_cleft()
  if(raw!==undefined)conditions.fluid.salinity=raw
  const sim=new VugSimulator(conditions,events),states=[],calls=[]
  const original=computeInitiative
  try{
   // Observe the actual calls, forwarding all arguments and the unchanged result.
   computeInitiative=(...args)=>{
    const r=original(...args)
    calls.push([states.length+1,r.mineral,r.sigma,r.baseInitiative,r.finalInitiative])
    return r
   }
   for(let i=0;i<defaultSteps;i++){
    sim.run_step()
    const v=sim.conditions
    if(v.fluid.salinity!==(raw??initial.ppt))throw Error('salinity changed during run')
    states.push([v.temperature,v.pressure,v.supersaturation_quartz(),ionicStrength(v.fluid)])
   }
  }finally{computeInitiative=original}
  return {states,calls,minerals:sim.crystals.map(c=>c.mineral)}
 }
 return {initial,rows,baseline:control(0),authored:trial(),comparison:trial(20)}
}

// Independent inverse from Chirife & Resnik (1984) Table 3, with the pure-water anchor.
// Only the dilute segment is needed. Never recover wt% from the simulator's unit metadata.
const anchors=[1,.997,.994,.991,.989,.986,.983]
function inverse(aw){
 assert.ok(aw>=anchors.at(-1)&&aw<=1)
 const i=anchors.findIndex((v,j)=>j>0&&v<=aw)
 return (i-1+(anchors[i-1]-aw)/(anchors[i-1]-anchors[i]))/2
}
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-10,a+' vs '+b)
function verify({initial,rows,baseline,authored,comparison}){
 assert.ok(recipe.includes('~1-3 wt% NaCl eq'))
 assert.deepEqual([initial.ppt,initial.Na,initial.Cl,initial.T,initial.kbar],[2,25,25,450,4.4])
 near(inverse(initial.activity.value),.2)
 assert.equal(initial.activity.status,'temperature-extrapolation')
 near(initial.activity.value,rows.find(r=>r.ppt===initial.ppt).aw450)
 assert.equal(rows.length,6)
 for(const r of rows){
  const m=10*r.wt/58.44/(1-r.wt/100)
  for(const x of [r.mNa,r.mCl,r.I])near(x,m)
  near((r.Na+r.Cl)*(1-r.wt/100)/1000,10*r.wt)
  near(r.xNaCl/(1-r.xNaCl)*1000/18.0153,m)
  near(r.aw450,r.aw)
  assert.equal(r.status,'calibrated-proxy')
  assert.equal(r.status450,'temperature-extrapolation')
  r.recovered=inverse(r.aw)
  const encoded=r.ppt===10*r.wt
  near(r.recovered,encoded?r.wt:r.wt/10)
  near(r.aw,encoded?anchors[2*r.wt]:1-.0006*r.wt)
  near(r.gypsumSI-baseline.gypsumSI,2*Math.log10(r.aw))
  near(r.anhydriteSI,baseline.anhydriteSI)
  near(r.gypsumSigma,10**r.gypsumSI)
  near(r.base,10*Math.log10(100*r.gypsumSigma+1))
  assert.ok(r.initiative<baseline.initiative&&r.haliteSigma>0)
 }
 for(let j=0;j<rows.length;j+=2)near(rows[j].haliteSigma/rows[j+1].haliteSigma,100)
 assert.equal(authored.states.length,200)
 assert.ok(authored.calls.some(c=>c[1]==='quartz'&&c[2]>0))
 assert.deepEqual(comparison,authored,'seed 42 salinity-only comparison changed')
 const run={seed:42,ppt:[initial.ppt,20],steps:authored.states.length,initiativeCalls:authored.calls.length,
  quartzCalls:authored.calls.filter(c=>c[1]==='quartz').length,crystals:authored.minerals.length,
  identical:['step T, P, quartz sigma, ionic strength','initiative calls by step, mineral, sigma, base and final score','final mineral list'],
  quartzSigma:Object.fromEntries([15,65,135].map(j=>[j,authored.states[j-1][2]]))}
 return {revision,game_sha256:digest(html),scenarios_sha256:digest(recipe),
  reference:'https://doi.org/10.1111/j.1365-2621.1984.tb12827.x',table:3,
  basis:'1 kg binary solution, NaCl formula units before dissociation. Na and Cl in mg/kg solvent. Activities at 25 and 450 C.',
  controls:'Separate 25 C, 0.001 kbar probes. Gypsum with Ca and sulfate-S each 1000 mg/kg. Halite with Na and Cl each 20000 mg/kg. pH 7.',
  initial,baseline,rows,run}
}
module.exports={run,revision,html,recipe,digest,read}
if(require.main===module)run().then(data=>{
 const report=verify(data)
 const file=path.resolve(__dirname,'../../Vugg-Grimsel-salinity.json')
 const output=JSON.stringify(report,(k,v)=>typeof v==='number'?Number(v.toPrecision(11)):v,2)+'\n'
 if(process.argv.includes('--write'))fs.writeFileSync(file,output)
 else assert.deepEqual(JSON.parse(output),JSON.parse(fs.readFileSync(file,'utf8')))
 console.table(JSON.parse(output).rows.map(({wt,ppt,aw,recovered,gypsumSI,initiative})=>({wt,ppt,aw,recovered,gypsumSI,initiative})))
 console.log('Seed 42 matched across',report.run.steps,'steps and',report.run.initiativeCalls,'initiative calls.')
}).catch(e=>{console.error(e.stack.slice(0,900));process.exitCode=1})
