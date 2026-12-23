// The pinned scenario, locality and handler texts are separate evidence. Never infer units from magnitude.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..')
const replay=JSON.parse(fs.readFileSync(path.join(root,'Vugg-salinity-replays.json')))
const followup=JSON.parse(fs.readFileSync(path.join(root,'Vugg-salinity-followup.json')))
for(const key of ['revision','game_sha256','scenarios_sha256'])assert.equal(replay[key],followup[key])
const base='https://github.com/Syntaxswine/Vugg-Simulator/blob/'+replay.revision+'/'
const paths={d:'js/85g-strip-recorder.ts',m:'pilots/mvt-prehistory/receipt.json',h:'research/scenarios/grimsel_alpine_cleft/research-grimsel-alpine-cleft.md',
 u:'data/locality_chemistry.json',s:'data/scenarios.json5',l:'data/locality_chemistry.json',v:'js/15-version.ts',f:'js/20-chemistry-fluid.ts',
 k:'js/70k-evaporite.ts',t:'js/70t-reactivated-vein.ts',q:'js/70q-roughten-gill.ts',p:'js/70p-sunnyside.ts',
 r:'js/70r-jeffrey-mine.ts',g:'js/70u-grimsel.ts',a:'js/20a-chemistry-activity.ts'}
const source=ref=>{
 const [,code,first,last]=ref.match(/^([a-z])(\d+)(?:-(\d+))?$/)
 return base+paths[code]+'#L'+first+(last?'-L'+last:'')
}
// Exact field labels, analogues, context and unlabelled numbers have different evidential weight.
const exact='Value labelled wt%',range='Range to review',context='Context only',unknown='Unit unstated'
const notes={
 cooling:[exact,'18 wt%','s140-143 l84-86 u5-9','The Herkimer comment and the locality field both give the bulk salinity in weight percent.'],
 mvt:[exact,'15 wt%','l306 l339 s243 m1880-1901 m1945','The Tri-State note calls 15 wt% the bulk indicator. The MVT pilot treats the same 15 as per mille for water activity. The 18–24 wt% ore brines are separate context.'],
 porphyry:[exact,'10 wt%','l169 l206 s739-741','The Bingham chloride note names 10 wt%. The 7 and 45 wt% fluid endmembers describe different settings.'],
 reactive_wall:[exact,'18 wt%','l462 l490','The Sweetwater / Viburnum chloride note names 18 wt% as the bulk indicator.'],
 bisbee:[exact,'30 wt%','l602-604 s1704-1705','The Warren District note gives 30 wt% as a proxy for 35–55 wt% primary brine. Even 30 wt% exceeds the activity table.'],
 supergene_oxidation:[exact,'2 wt%','l934 l968','The Tsumeb sodium note explicitly ties the dilute fluid to 2 wt%.'],
 ouro_preto:[exact,'3 wt%','l716-719','The Ouro Preto salinity note assigns 3 wt% to the metamorphic fluid.'],
 roughten_gill:[exact,'8 wt% scaled','s4673 q88','The notes distinguish a scaled 8 wt% setting from the 15–30 wt% basinal range. Step 60 replaces the starting brine.'],
 sunnyside_american_tunnel:[exact,'5 wt%','v3962-3973 p37-41 p74','The version history labels the initial stage 5 wt%. The handler describes 4–6 wt%. Later proportional updates have fixed floors.'],
 shigar_pegmatite:[exact,'8 wt% analogue','s2183 s2231-2232','The notes tie the initial 8 to a Luumäki analogue of 8.0 ± 2.7 wt%. No direct Shigar determination is claimed.'],
 grimsel_alpine_cleft:[range,'~1–3 wt%','s3123 g12 h42','The opening is described as dilute. A tenfold test would enter this range. The text gives no exact target.'],
 tormiq_alpine_cleft:[range,'~1–3 wt%','s3056','An inferred design range from other Alpine clefts. No direct Tormiq assay is implied.'],
 jeffrey_mine:[range,'1–3 wt%','r54 s4796','The event file describes a low-salinity metamorphic fluid. Scenario notes give 1.5 without a unit.'],
 elmwood:[context,'~20–23 wt% ore fluid','s438','The sphalerite inclusion range is locality context. It does not explicitly define the initial value of 21.'],
 wittichen:[context,'20–26 wt% brine','s2915 s2919-2920','The numerical range describes basement brines. Tuning notes use 24 without a unit.'],
 tn457_barite_pulses:[context,'~20 wt% analogue','s4876-4878 s5063','An annotated reference describes a Cumbrian brine. Neither 0.45 nor 4.5 wt% reproduces that example.'],
 great_salt_plains:[context,'150,000–250,000 ppm NaCl','s1517 s1531 k189 k206','Source salt concentrations are distinct from bulk salinity. The model cycles between wet and dry settings. No tenfold test above 300‰.'],
 sabkha_dolomitization:['Conflicting labels','120‰ vs 120 wt%','s1224-1226 l1131 l1148-1150 l1207 k110','The scenario says per mille. The locality note gives an impossible weight percentage and elsewhere uses a per-mille threshold. Retain 120‰.'],
 searles_lake:['Volume basis','180 g/L','s1415','A mass per litre needs the solution density to convert to a mass fraction. No density is assumed.'],
 pulse:['Inherited default','No field','s171-172 s192-208 f123','The generic test scaffold omits salinity. FluidChemistry supplies 5‰.'],
 reactivated_fluorite_vein:[unknown,'No opening unit','s603-604 t95-113 t120-139','The 0.05 molal NaCl analogue belongs to the step-118 wash. It does not describe the opening or the step-119 recharge.'],
 naica_geothermal:[unknown,'No opening unit','s1359-1367','The sodium comment is qualitative. The globe’s regional inclusion comparison does not supply a recipe unit.'],
 marble_contact_metamorphism:[unknown,'Generic ppm header','s896 l1234 u5-9','Mogok repeats 2 under fluid.salinity. The broad fluid.* ppm header also spans pH. Only salinity_wt_pct_NaCleq has an explicit bulk unit, and this row lacks that key. The intended unit is uncertain.'],
 deccan_zeolite:[unknown,'No opening unit','l1065','The Deccan locality entry repeats the number without a unit.'],
 gem_pegmatite:[unknown,'No opening unit','l815','The Cruzeiro locality entry repeats the number without a unit.'],
 tutorial_travertine:[unknown,'Spring water','s3684-3685','The recipe describes limestone spring water. Its reported ions cannot substitute for a bulk salinity declaration.'],
 amethyst_geode:[unknown,'Low salinity','s5081 s5163-5165','Qualitative salinity wording and an ice-melting reference do not specify a weight percentage.'],
 sulphur_bank:[unknown,'Qualitative only','s4260','A chloride comment describes low to moderate salinity without assigning a unit.'],
 sicily_solfifera:[unknown,'Residual brine','s4443','The sodium and chloride note describes the source of the salts, with no bulk unit.']
}
const rules={
 sabkha_flood:['k68','35'],sabkha_evap:['k97','250'],gsp_wet:['k189','35'],gsp_dry:['k206','200'],
 gsp_crust_seal:['k220','200'],gsp_flood:['k239','200'],
 sunnyside_cooling_transition:['p74','max(3, previous × 0.7)'],
 sunnyside_stage_v_mn_carbonate:['p110','max(2.5, previous × 0.85)'],
 sunnyside_stage_vi_fluoride_pulse:['p134','max(1.5, previous × 0.85)'],
 roughten_gill_primary_lockup:['q88','3'],reactivated_vein_breach:['t107','2.9'],reactivated_vein_recharge:['t136','15']
}

const fields={
 cooling:143,
 pulse:192,
 mvt:315,
 elmwood:465,
 reactivated_fluorite_vein:636,
 porphyry:807,
 marble_contact_metamorphism:896,
 chiastolite_hornfels:974,
 reactive_wall:1071,
 sabkha_dolomitization:1176,
 naica_geothermal:1367,
 searles_lake:1447,
 great_salt_plains:1541,
 bisbee:1746,
 supergene_oxidation:1892,
 gem_pegmatite:2119,
 shigar_pegmatite:2232,
 ouro_preto:2404,
 deccan_zeolite:2538,
 radioactive_pegmatite:2640,
 schneeberg:2849,
 wittichen:3007,
 tormiq_alpine_cleft:3087,
 grimsel_alpine_cleft:3188,
 colorado_plateau:3291,
 tutorial_first_crystal:3370,
 tutorial_mn_calcite:3561,
 tutorial_travertine:3685,
 epithermal_telluride:3840,
 ultramafic_supergene:3949,
 stalactite_demo:4026,
 zoned_dripstone_cave:4138,
 sulphur_bank:4318,
 sicily_solfifera:4453,
 sunnyside_american_tunnel:4574,
 roughten_gill:4722,
 jeffrey_mine:4830,
 tn457_barite_pulses:4910,
 amethyst_geode:5165,
 asbestos_hills_crack_seal:5227,
 asbestos_hills_surficial_alteration:5282
}

const schedules={
 sabkha_dolomitization:Array.from({length:24},(_,i)=>[10*(i+1),1236+i,i%2?'sabkha_evap':'sabkha_flood']),
 great_salt_plains:[...Array.from({length:10},(_,i)=>[[25,45,75,95,125,145,175,195,215,235][i],1567+i,i%2?'gsp_dry':'gsp_wet']),
  [245,1577,'gsp_crust_seal'],[265,1584,'gsp_flood']],
 sunnyside_american_tunnel:[[30,4594,'sunnyside_cooling_transition'],[70,4595,'sunnyside_stage_v_mn_carbonate'],[110,4596,'sunnyside_stage_vi_fluoride_pulse']],
 roughten_gill:[[60,4741,'roughten_gill_primary_lockup']],
 reactivated_fluorite_vein:[[118,669,'reactivated_vein_breach'],[119,672,'reactivated_vein_recharge']]
}
function after(r,step){
 return r.changes.filter(([i])=>i<=step).at(-1)?.[1]??r.ppt
}
function outcome(r){
 if(!r.test)return 'Outside test range'
 if(r.countsChanged.length)return 'Mineral counts'
 if(r.crystals)return 'Growth history'
 if(r.calls)return 'Initiative only'
 if(r.state)return 'Fluid state only'
 return 'No detected change'
}
function review(r){
 const [finding,label,refs='',reason]=notes[r.id]||[unknown,'No opening unit','','A bare scalar. No explicit initial salinity unit was located in the reviewed material.']
 const events=(schedules[r.id]||[]).map(([step,line,name])=>{
  const [handler,operation]=rules[name],executed=step<=r.steps
  return {step,line,name,handler,operation,executed,before:executed?after(r.baseline,step-1):null,
   after:executed?after(r.baseline,step):null,test:executed&&r.test?after(r.test,step):null}
 })
 return {finding,label,reason,refs:refs.split(' ').filter(Boolean),events,outcome:outcome(r),
  field:r.id==='pulse'?'s192-208':'s'+fields[r.id]}
}
const rows=replay.rows.map(r=>({...r,...review(r),followup:followup.rows.filter(t=>t.id===r.id).map(t=>({...t,outcome:outcome(t)}))}))
assert.equal(rows.length,41)
assert.equal(followup.rows.length,8)
for(const r of rows){
 assert.equal(r.seed,42)
 assert.deepEqual(r.followup.map(t=>t.seed),(r.calls||r.id==='grimsel_alpine_cleft')?[7,289]:[],r.id)
 for(const t of r.followup){
  assert.ok(t.controlRepeat)
  for(const key of ['specHash','temperature','steps','explicit'])assert.equal(t[key],r[key])
  for(const key of ['ppt','wt','aw','status'])for(const trial of ['baseline','test'])assert.equal(t[trial][key],r[trial][key])
 }
}
assert.equal(rows.length,41)
assert.deepEqual(rows.map(r=>r.id).sort(),Object.keys(fields).sort())
const links=Object.fromEntries([...new Set([...rows.flatMap(r=>[r.field,...r.refs]),...Object.values(rules).map(v=>v[0]),'a231-268','f123','d260'])].map(k=>[k,source(k)]))
module.exports={rows,links,revision:replay.revision}
if(require.main===module){
 const {revision,recipe,digest,read,html}=require('./salinity.cjs')
 assert.equal(revision,replay.revision)
 assert.equal(digest(html),replay.game_sha256)
 assert.equal(digest(recipe),replay.scenarios_sha256)
 const files=Object.fromEntries(Object.entries(paths).map(([code,name])=>[code,read(name)]))
 const contents=Object.fromEntries(Object.entries(files).map(([code,b])=>[code,b.toString().split(/\r?\n/)]))
 const lines=contents.s
 const loc=JSON.parse(files.l).localities
 const settings=[],events=[]
 for(const r of rows){
  const {id,baseline:b,test:t}=r
  const line=fields[id]
  const keys=lines.slice(0,line).filter(l=>/^    "[^"]+": \{/.test(l))
  assert.ok(keys.at(-1).includes('"'+id+'"'),id)
  if(r.explicit)assert.equal(Number(lines[line-1].match(/"salinity":\s*([\d.]+)/)[1]),b.ppt,id)
  else assert.equal(id,'pulse')
  assert.ok(r.controlRepeat)
  assert.equal(b.ppt/10,b.wt)
  assert.equal(Boolean(t),b.ppt*10<=300)
  if(t)assert.equal(t.ppt,b.ppt*10)
  const owner=Object.entries(loc).find(([,v])=>v.scenario_id===id)?.[0]
  for(const key of r.refs){
   const n=Number(key.slice(1).split('-')[0])
   assert.ok(contents[key[0]][n-1]?.trim(),key)
   if(key.startsWith('l')){
    assert.ok(owner)
    assert.ok(contents.l.slice(0,n).filter(l=>/^    "[^"]+": \{/.test(l)).at(-1).includes('"'+owner+'"'))
   }
  }
  for(const trial of [b,t].filter(Boolean)){
   const expected=[]
   let prev=trial.ppt
   for(const e of r.events.filter(e=>e.executed)){
    const scale=e.operation.match(/^max\(([\d.]+), previous × ([\d.]+)\)$/)
    const value=scale?Math.max(+scale[1],prev*+scale[2]):Number(e.operation)
    if(value!==prev)expected.push([e.step,Number(value.toPrecision(12))])
    prev=value
   }
   assert.deepEqual(trial.changes,expected,id)
  }
  for(const e of r.events){
   const declaration=lines[e.line-1]
   assert.ok(declaration.includes('"'+e.name+'"')&&Number(declaration.match(/"step":\s*(\d+)/)[1])===e.step,JSON.stringify(e))
   const handler=contents[e.handler[0]][Number(e.handler.slice(1))-1]
   const scale=handler.match(/salinity = Math.max\(([\d.]+), c.fluid.salinity \* ([\d.]+)\)/)
   const actual=scale?'max('+Number(scale[1])+', previous × '+scale[2]+')':handler.match(/salinity\s*[:=]\s*([\d.]+)/)[1]
   assert.equal(actual,e.operation,e.name)
   events.push([id,revision,e.step,e.name,e.operation,e.executed?'scheduled within run':'beyond duration',e.before,e.after,e.test,source('s'+e.line),source(e.handler)])
  }
  settings.push([id,revision,r.specHash,r.field,source(r.field),r.explicit?'explicit':'inherited',b.ppt,b.wt,b.aw,r.temperature,b.status,
   r.finding,r.label,r.reason,r.refs.map(source).join(' | '),r.seed,r.steps,b.changes.length,b.activityCalls,t?.activityCalls,t?.ppt,t?.wt,t?.aw,t?.status,r.outcome,
   r.state?.step,r.calls?.step,r.crystals?.step,r.finalGrowthChanged,r.countsChanged?.join(' | '),
   source('f123'),source('a231-268'),replay.scenarios_sha256,replay.game_sha256])
 }
 assert.equal(events.length,42)
 assert.deepEqual(rows.flatMap(r=>r.events.map(e=>e.line)).sort((a,b)=>a-b),
  lines.flatMap((l,i)=>Object.keys(rules).some(k=>l.includes('"'+k+'"'))?[i+1]:[]))
 function checkCSV(file,header,records){
  const cols=header.split(' ')
  for(const r of records)assert.equal(r.length,cols.length)
  const text=[cols,...records].map(r=>r.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\n')+'\n'
  const name=path.join(root,'Vugg-salinity-'+file+'.csv')
  if(process.argv.includes('--write'))fs.writeFileSync(name,text)
  else assert.equal(fs.readFileSync(name,'utf8'),text)
 }
 checkCSV('audit','scenario revision spec_hash field_ref field_source input_type engine_per_mille activity_proxy_wt_pct water_activity temperature_C activity_status unit_finding documented_basis interpretation evidence_links seed steps salinity_changes baseline_step_activity_calls trial_step_activity_calls trial_per_mille trial_wt_pct trial_water_activity trial_status measured_effect first_state_step first_initiative_step first_crystal_step final_crystal_records_differ changed_counts constructor activity_lookup scenarios_sha256 game_sha256',settings)
 checkCSV('events','scenario revision step event rule_per_mille scope prior_per_mille after_per_mille trial_after_per_mille schedule handler',events)
 console.log(settings.length,'scenarios and',events.length,'scheduled salinity writes verified against',revision)
}
