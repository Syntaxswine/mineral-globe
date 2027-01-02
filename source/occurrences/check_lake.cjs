// Offline replay of every Lake route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const lakeData=JSON.parse(fs.readFileSync('../../Vugg-Lake.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const context={$,esc,link,xyz:([x,y])=>[x,y,1]}
const {lakeView:view,lakeLayer:layer}=vm.runInNewContext(fs.readFileSync('lake.js','utf8')+';({lakeView,lakeLayer})',context)
// Match the public loader, which assigns the tables after defining the layer.
context.lakeData=lakeData
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={fields:6,statements:10,bins:66,sample:8,growth:9,assays:14,pits:12,annual:26,areas:123,survey:12}
const counts={tzPits:12,tzAreas:121,tzGold:95,tzLime:16,tzDiamond:2,tzSalt:2,tzOther:6,tzSensitive:20,tzAssess:10,'':133}
const rows=[]
layer.add(rows)
assert.equal(rows.length,133)
for(const [k,n] of Object.entries(counts))assert.equal(rows.filter(r=>layer.passes(r[7],k)).length,n,k)
for(const r of rows){
 const k=r[7]
 assert(layer.has(k))
 assert(layer.card(k).includes('lake/'+(r[6].startsWith('IPIS')?'areas':'pits')+'/'+k))
 assert(layer.words(k).includes(k))
}
let points=0
const ctx={setLineDash(){},save(){},beginPath(){},moveTo(x,y){assert(Number.isFinite(x+y));points++},lineTo(x,y){this.moveTo(x,y)},stroke(){},restore(){}}
const draw=z=>layer.draw(rows.map((_,i)=>i),rows,ctx,[1,0,0],[0,1,0],[0,0,z],0,0,800)
draw(-1);assert.equal(points,0);draw(1)
assert.equal(points,121*5)
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('lakeEntry')
 assert.equal(sel.values.length,n,tab)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('lakeReading').innerHTML,route='lake/'+tab+'/'+key,t=lakeData[tab][i]
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const contains=x=>assert(text.includes(esc(x)),route+' · '+x)
  if(tab==='areas'){
   assert.equal(layer.has(key),!t.hold)
   assert.equal(text.includes('#map/'+key),!t.hold)
   if(t.hold)contains(t.hold)
   for(const r of lakeData.near.filter(r=>r.key===key)){
    contains(r.record)
    assert(layer.back(r.record).includes(route))
   }
  }
  if(tab==='pits'){
   for(const k of ['name','history','lat','lon','alt_lat','alt_lon','shift_m'])contains(t[k])
   const a=lakeData.assessment[i]
   assert.equal(a.key,key)
   contains(a.arc_m);contains(a.alternative_m);contains(a.record)
  }
  if(tab==='fields')for(const k of ['salt_min','salt_max','f_min','f_max','local_low','local_high'])contains(t[k])
  if(tab==='statements')contains(t.printed)
  if(tab==='annual'){contains(t.tonnes);contains(t.ounces)}
  if(tab==='survey'){contains(t.sites);contains(t.rainy);contains(t.dry)}
  if(tab==='sample'){contains(t.evidence);contains(t.limit)}
  if(tab==='assays'){
   const values=lakeData.assays.filter(r=>r.key===key)
   assert.equal(values.length,18)
   for(const r of values)assert(text.includes('<th scope="row">'+r.element+'</th><td>'+r.ppm+'</td>'))
  }
  if(tab==='bins'){contains(t.low_C+' to '+t.high_C+' °C');contains(t.count+' of ')}
  if(tab==='growth'){contains(t.earlier);contains(t.later);contains(t.limit)}
 }
}
for(const k of links){
 if(k.startsWith('map/TZM-'))assert(layer.has(k.slice(4)))
 if(k.startsWith('lake/'))assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,286)
console.log('Lake ·',routes.size,'entries,',points,'vertex projections and all cross-links checked')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({viewport:{width:380,height:840},reducedMotion:'reduce'})
  const err=[]
  p.on('pageerror',e=>{console.error(e.message);err.push(e.message)})
  p.setDefaultTimeout(65000)
  const live=process.argv[3]
  if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
  else await p.context().setOffline(true)
  const base=live||pathToFileURL('../../index.html').href
  await p.goto(base+'#registers/lake/fields/3b-High',{timeout:165000})
  const sel=p.locator('#lakeEntry'),body=p.locator('#lakeReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:150000})
  assert.equal(await sel.inputValue(),'3b-High');await read(/0.41965/)
  for(const [tab,n]of Object.entries(sizes)){
   await go('lake/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='fields')await read(/0.46953/)
   if(tab==='annual')await read(/12,568,908/)
   if(tab==='assays')await read(/3\.3/)
   if(tab==='areas'){
    assert.equal(await body.locator('[data-shelf^="map/TSP-"]').count(),8)
    await sel.selectOption('TZM-012');await read(/Shoreline/)
    assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
    await sel.selectOption('TZM-057');await read(/Rounding/)
   }
   assert(await p.locator('#lakePanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  console.log('Phone · fields, histograms, pit plans, held symbols and assessment links passed')
  await p.setViewportSize({width:1280,height:806})
  await go('lake/pits')
  await p.locator('#lakePanel a[href="#lake"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const check=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await check(133)
  for(const [k,n]of Object.entries(counts)){
   await p.locator('#mineKind').selectOption(k);await check(n)
  }
  const input=p.locator('#mineQuery')
  await input.fill('TZM-012');await check(0)
  await input.fill('TZM-201');await check(1)
  await p.locator('#mineList button').first().click()
  const card=p.locator('#record')
  await card.locator('[data-sh="lake/pits/TZM-201"]').click()
  await read(/155 m/)
  await go('map/TSP-7038')
  await card.locator('[data-sh="lake/pits/TZM-201"]').click()
  await go('map/TZM-201')
  await card.locator('[data-sh="lake/pits/TZM-201"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/TZM-052'})
  await card.locator('[data-sh="lake/areas/TZM-052"]').click()
  await go('map/TZM-052')
  await card.locator('[data-sh="lake/areas/TZM-052"]').waitFor()
  assert.deepEqual(err,[])
  console.log('Tanzania · search, filters, return links and hash routes passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
