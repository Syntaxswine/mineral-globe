// Offline replay of every Drin route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const drinData=JSON.parse(fs.readFileSync('../../Vugg-Drin.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const context={$,esc,link,xyz:([x,y])=>[x,y,1]}
const {drinView:view,drinLayer:layer}=vm.runInNewContext(fs.readFileSync('drin.js','utf8')+';({drinView,drinLayer})',context)
// Match the public loader, which assigns the tables after defining the layer.
context.drinData=drinData
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={kcira:4,history:65,permits:580,register:520,deposits:911,quarries:7,field:10,zones:131,yearbook:16,samples:41,populations:10,epma:108,growth:14}
const counts={drActive:505,drStatus:68,drMine:63,drPoint:861,drPermit:573,drQ:7,drField:10,drFi:7,drCr:435,drCo:164,'':1514}
const sites=new Map(drinData.sites.map(t=>[t.key,t]))
const rows=[]
layer.add(rows)
assert.equal(rows.length,1514)
for(const [k,n] of Object.entries(counts))assert.equal(rows.filter(r=>layer.passes(r[7],k)).length,n,k)
for(const r of rows){
 const k=r[7]
 assert(layer.has(k))
 assert(layer.card(k).includes('drin/'+layer.route(k)))
 assert(layer.words(k).includes(k))
}
let points=0
const ctx={setLineDash(){},save(){},beginPath(){},moveTo(x,y){assert(Number.isFinite(x+y));points++},lineTo(x,y){this.moveTo(x,y)},stroke(){},restore(){}}
const draw=z=>layer.draw(rows.map((_,i)=>i),rows,ctx,[1,0,0],[0,1,0],[0,0,z],0,0,800)
draw(-1);assert.equal(points,0);draw(1)
assert.equal(points,5778)
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('drinEntry')
 assert.equal(sel.values.length,n,tab)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('drinReading').innerHTML,route='drin/'+tab+'/'+key,t=drinData[tab]?.[i]
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const contains=x=>assert(text.includes(esc(x)),route+' · '+x)
  assert(/^[\w.-]+$/.test(key))
  if(sites.has(key)&&tab!=='kcira'){
   const s=sites.get(key)
   assert.equal(layer.has(key),!s.hold)
   assert.equal(text.includes('#map/'+key+'"'),!s.hold)
   for(const k of ['name','hold','original_lon','original_lat','material'])contains(s[k])
   if(tab==='permits')contains(t.permit)
   if(tab==='deposits')contains(drinData.grid.find(v=>v.key===key).gap_m)
  }
  if(tab==='register'){contains(t.permit);contains(t.place_box)}
  if(tab==='populations'){contains(t.O_median);contains(t.H_median);for(const s of t.samples.split(' '))contains('samples/'+s)}
  if(tab==='epma')for(const k of 'Fe S Cu Zn Pb Bi As Se Co Ni Te Ag Au Tl Total'.split(' '))assert(text.includes('<th scope="row">'+k+'</th><td>'+t[k]+'</td>'))
  if(tab==='samples')for(const r of drinData.cells.filter(v=>v.key===key)){contains(r.box_pt);contains(r.printed)}
  if(tab==='kcira'){contains(t.relation);contains(t.mine_edge_m);contains(t.deposit_gap_m)}
  if(tab==='growth'){contains(t.earlier);contains(t.later);contains(t.limit)}
 }
}
for(const k of links){
 if(k.startsWith('map/DR'))assert(layer.has(k.slice(4)))
 if(k.startsWith('drin/'))assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,Object.values(sizes).reduce((a,b)=>a+b))
console.log('Drin ·',routes.size,'entries,',points,'vertex projections and all cross-links checked')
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
  await p.goto(base+'#registers/drin/kcira/DRF-KM',{timeout:165000})
  const sel=p.locator('#drinEntry'),body=p.locator('#drinReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:150000})
  assert.equal(await sel.inputValue(),'DRF-KM');await read(/54\.239/)
  for(const [tab,n]of Object.entries(sizes)){
   await go('drin/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='samples')await read(/FR3\.1/)
   if(tab==='populations')await read(/−47\.9/)
   if(tab==='epma')await read(/100\.771/)
   if(tab==='deposits'){
    await read(/Grid conflict/)
    assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
    await sel.selectOption('DRD-113');await read(/Find on Earth/)
   }
   assert(await p.locator('#drinPanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  console.log('Phone · permits, outcrops, lab tables and conflicts passed')
  await p.setViewportSize({width:1280,height:806})
  await go('drin/history')
  await p.locator('#drinPanel a[href="#drin"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const check=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await check(1514)
  for(const [k,n]of Object.entries(counts)){
   await p.locator('#mineKind').selectOption(k);await check(n)
  }
  const input=p.locator('#mineQuery')
  await input.fill('DRD-494');await check(0)
  await input.fill('DRM-23');await check(1)
  await p.locator('#mineList button').first().click()
  const card=p.locator('#record')
  await card.locator('[data-sh="drin/history/DRM-23"]').click()
  await read(/Historical area/)
  await go('map/DRM-23')
  await card.locator('[data-sh="drin/history/DRM-23"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/DRQ-2'})
  await card.locator('[data-sh="drin/quarries/DRQ-2"]').click()
  await go('map/DRQ-2')
  await card.locator('[data-sh="drin/quarries/DRQ-2"]').waitFor()
  assert.deepEqual(err,[])
  console.log('Albania and Lebanon · search, filters, return links and hash routes passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
