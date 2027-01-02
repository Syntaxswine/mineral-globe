// Offline replay of every Hijaz route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const hijazData=JSON.parse(fs.readFileSync('../../Vugg-Hijaz.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const context={$,esc,link,xyz:([x,y])=>[x,y,1]}
const {hijazView:view,hijazLayer:layer}=vm.runInNewContext(fs.readFileSync('hijaz.js','utf8')+';({hijazView,hijazLayer})',context)
// Match the public loader, which assigns the tables after defining the layer.
context.hijazData=hijazData
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={workings:72,anchors:3,drills:16,facilities:7,samples:14,editions:17,growth:10,thermal:8}
const counts={historical:58,pits:42,shared:11,plan:3,drills:16,'':77}
const rows=[]
layer.add(rows)
assert.equal(rows.length,77)
for(const [k,n]of Object.entries(counts))assert.equal(rows.filter(r=>layer.passes(r[7],k)).length,n,k)
for(const r of rows){
 const k=r[7]
 assert(layer.has(k))
 assert(layer.card(k).includes('hijaz/'+layer.route(k)))
 assert(layer.words(k).includes(k))
}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('hijazEntry')
 assert.equal(sel.values.length,n,tab)
 for(const [i,id]of sel.values.entries()){
  const path=tab+'/'+id
  routes.add('hijaz/'+path)
  view(path,opts)
  assert.equal($('hijazEntry').selectedIndex,i)
  const v=$('hijazReading').innerHTML
  assert(!/undefined|NaN|\[object Object\]/.test(v),path)
  assert(v.includes('#registers/hijaz/'+path))
  if(tab==='workings'){
   const r=hijazData.workings[i]
   assert.equal(v.includes('#map/'+id),!r.hold)
   assert.equal(layer.has(id),!r.hold)
   assert(v.includes(r.reading))
  }
  if(tab==='samples'){
   const a=hijazData.inclusions.filter(r=>r.sample===id)
   assert.equal((v.match(/<circle /g)||[]).length,a.filter(r=>r.pair==='yes').length)
   for(const r of a){
    assert(v.includes('#page='+r.page+'">'+r.inclusion+'</a></th><td>'+esc(r.Th_C||'—')+'</td><td>'+(r.ice_below_0_C||'—')+'</td><td>'+(r.NaCl_eq_wt_pct||'—')+'</td>'))
   }
  }
  if(tab==='growth')assert.equal((v.match(/<path /g)||[]).length,21)
  if(tab==='thermal')assert(v.includes(hijazData.thermal[i].relation))
  if(tab==='drills')assert(v.includes(hijazData.drills[i].length_m))
  if(tab==='editions')assert(v.includes(hijazData.editions[i].of79))
 }
}
for(const k of links){
 if(k.startsWith('map/HJ'))assert(layer.has(k.slice(4)))
 if(k.startsWith('hijaz/'))assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,Object.values(sizes).reduce((a,b)=>a+b))
console.log('Hijaz ·',routes.size,'entries, all cross-links and 154 inclusion readings checked')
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
  await p.goto(base+'#registers/hijaz/samples/K9030307',{timeout:165000})
  const sel=p.locator('#hijazEntry'),body=p.locator('#hijazReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:150000})
  assert.equal(await sel.inputValue(),'K9030307');await read(/307-13/)
  for(const [tab,n]of Object.entries(sizes)){
   await go('hijaz/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='samples'){
    await sel.selectOption('K9030103');await read(/139/)
    await sel.selectOption('K9030309');await read(/No pair/)
   }
   if(tab==='thermal'){
    await go('hijaz/thermal/R-2-81')
    await read(/Both stages/)
   }
   if(tab==='workings'){
    await sel.selectOption('HJ-1')
    await read(/Off map/)
    assert.equal(await body.locator('[data-shelf="map/HJ-1"]').count(),0)
    await sel.selectOption('HJ-19a');await read(/Same printed minute/)
   }
   assert(await p.locator('#hijazPanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  console.log('Phone · works, samples, stages and limits passed')
  await p.setViewportSize({width:1280,height:806})
  await p.locator('#hijazPanel a[href="#hijaz"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const check=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await check(77)
  for(const [k,n]of Object.entries(counts)){
   await p.locator('#mineKind').selectOption(k);await check(n)
  }
  const input=p.locator('#mineQuery')
  await input.fill('Jibba');await check(0)
  await input.fill('HJ-19a');await check(1)
  await p.locator('#mineList button').first().click()
  const card=p.locator('#record')
  await card.locator('[data-sh="hijaz/workings/HJ-19a"]').click()
  await read(/Same printed minute/)
  await go('map/HJ-19a')
  await card.locator('[data-sh="hijaz/workings/HJ-19a"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/HJ-17a'})
  await card.locator('[data-sh="hijaz/workings/HJ-17a"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/HJD-2'})
  await card.locator('[data-sh="hijaz/drills/HJD-2"]').click()
  await go('map/HJD-2')
  await card.locator('[data-sh="hijaz/drills/HJD-2"]').waitFor()
  assert.deepEqual(err,[])
  console.log('Saudi Arabia · filters, returns and hash routes passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
