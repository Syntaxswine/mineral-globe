// Offline replay of every Temir route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const temirData=JSON.parse(fs.readFileSync('../../Vugg-Temir.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const {temirView:view,temirLayer:layer}=vm.runInNewContext(fs.readFileSync('temir.js','utf8')+';({temirView,temirLayer})',{temirData,$,esc,link,xyz:([x,y])=>[x,y,1]})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={objects:247,contracts:55,karaganda:8,control:7,emerald:9,bins:52,textures:10}
const rows=[]
layer.add(rows)
assert.equal(rows.length,169)
const selected=k=>rows.filter(r=>layer.passes(r[7],k)).length
for(const [k,n] of Object.entries({kzPoint:31,kzNone:138,kzDiff:30,kzMixed:36,kzContract:14}))assert.equal(selected(k),n,k)
for(const r of rows){
 const k=r[7]
 assert(layer.has(k))
 assert(layer.card(k).includes('temir/objects/'+k))
 assert(layer.words(k).includes(k))
}
let points=0
const ctx={save(){},beginPath(){},moveTo(x,y){assert(Number.isFinite(x+y));points++},lineTo(x,y){this.moveTo(x,y)},stroke(){},restore(){}}
const draw=z=>layer.draw(rows.map((_,i)=>i),rows,ctx,[1,0,0],[0,1,0],[0,0,z],0,0,800)
draw(-1);assert.equal(points,0);draw(1)
assert.equal(points,rows.reduce((n,r)=>n+temirData.paths[r[7]].flat().length,0))
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('kzEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('kzReading').innerHTML,route='temir/'+tab+'/'+key,t=temirData[tab][i]
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const contains=x=>assert(text.includes(esc(x)),route+' · '+x)
  if(tab==='objects'){
   contains(t.name);contains(t.kazakh);contains(t.url)
   assert.equal(layer.has(key),!t.hold)
   assert.equal(text.includes('#map/'+key),!t.hold)
   if(t.hold)contains(t.hold)
   for(const r of temirData.materials.filter(r=>r.key===key)){contains(r.token);contains(r.metal_or_material)}
  }
  if(tab==='contracts'){contains(t.issued);contains(t.term)}
  if(tab==='karaganda'){contains(t.metres);contains(t.nearest);contains(t.second_metres)}
  if(tab==='control'){contains(t.USSR_m);contains(t.Kuzembaev_m);contains(t.October_m)}
  if(tab==='emerald'){
   for(const k of ['salinity','TmIce','ThTotal','H2O','Na','Cl','CO2','CH4','density'])contains(t[k])
   const r=temirData.salinity[i]
   for(const k of ['box_low','box_high','closed_low','closed_high','closed_test'])contains(r[k])
  }
  if(tab==='bins'){contains(t.low_C+' to '+t.high_C+' °C');contains(t.count+' of ')}
  if(tab==='textures'){contains(t.earlier);contains(t.later);contains(t.limit)}
 }
}
for(const k of links){
 if(k.startsWith('map/KZO-'))assert(layer.has(k.slice(4)))
 if(k.startsWith('temir/'))assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,388)
console.log('Temir ·',routes.size,'entries,',points,'vertex projections and all cross-links checked')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({viewport:{width:380,height:840},reducedMotion:'reduce'})
  const err=[]
  p.on('pageerror',e=>err.push(e.message))
  p.setDefaultTimeout(65000)
  const live=process.argv[3]
  if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
  else await p.context().setOffline(true)
  const base=live||pathToFileURL('../../index.html').href
  await p.goto(base+'#registers/temir/karaganda/COM-8',{timeout:165000})
  const sel=p.locator('#kzEntry'),body=p.locator('#kzReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:150000})
  assert.equal(await sel.inputValue(),'COM-8');await read(/1001.948/)
  for(const [tab,n]of Object.entries(sizes)){
   await go('temir/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='karaganda')await read(/36.128/)
   if(tab==='contracts')await read(/21.01.2050/)
   if(tab==='emerald')await read(/9.68797/)
   if(tab==='control')await read(/682.8/)
   if(tab==='objects'){
    await read(/fifteen/)
    await sel.selectOption('KZO-265534313558000000');await read(/Invalid boundary/)
    assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
   }
   assert(await p.locator('#temirPanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  console.log('Mobile entries, holds, map controls, and chemistry passed')
  await p.setViewportSize({width:1280,height:806})
  await go('temir/objects')
  await body.locator('a[href="#kazakhstan"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const check=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await check(169)
  for(const [k,v]of Object.entries({kzPoint:31,kzNone:138,kzDiff:30,kzMixed:36,kzContract:14,'':169})){
   await p.locator('#mineKind').selectOption(k);await check(v)
  }
  const input=p.locator('#mineQuery')
  await input.fill('KZO-265534313558000000');await check(0)
  await input.fill('KZO-270127903432000000');await check(1)
  await p.locator('#mineList button').first().click()
  const card=p.locator('#record')
  await card.locator('[data-sh="temir/objects/KZO-270127903432000000"]').click()
  await go('kzpoint/COM00619.00/8')
  await card.locator('#mineYears').waitFor()
  assert.match(await card.innerText(),/49.79038/)
  await card.locator('[data-sh="temir/karaganda/COM-2"]').click()
  await go('map/GCO-1437')
  await card.locator('[data-sh="temir/karaganda/COM-2"]').click()
  await go('map/GN-11475879')
  await card.locator('[data-sh="temir/karaganda/COM-2"]').click()
  await go('temir/objects/KZO-270127903432000000')
  await go('map/KZO-270127903432000000')
  await card.locator('[data-sh="temir/objects/KZO-270127903432000000"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/KZO-265529991070000000'})
  await card.locator('[data-sh="temir/objects/KZO-265529991070000000"]').waitFor()
  assert.deepEqual(err,[])
  console.log('Public object search, alternate position, three reverse links, outline and hash routes passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
