// Replay the archive filters, all mapped cards, study selectors and representative source trails.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const discData=JSON.parse(fs.readFileSync('../../Vugg-Disc.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const context={$,esc,link,xyz:([x,y])=>[x,y,1]}
const {discView:view,discLayer:layer}=vm.runInNewContext(fs.readFileSync('disc.js','utf8')+';({discView,discLayer})',context)
// Match the public loader, which assigns the tables after defining the layer.
context.discData=discData
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const counts={dProd:2554,dPlant:272,dLost:122,dPit:70,dMas:4612,dMr:19386,dMany:306,dFar:156,dReport:761,dW:667,'':24759}
const rows=[]
layer.add(rows)
assert.equal(layer.all.size,28049);assert.equal(rows.length,24759)
assert.equal(layer.countries().length,140)
for(const [k,n]of Object.entries(counts))assert.equal(rows.filter(r=>layer.passes(r[7],k)).length,n,k)
for(const r of rows){
 const k=r[7],t=layer.get(k)
 assert(t&&!t.hold&&layer.mapped(k))
 assert(layer.card(k).includes('disc/sites/'+k))
 assert(layer.words(k).includes(k))
 assert(r[0]===+t.lon&&r[1]===+t.lat&&r[0]>=-180&&r[0]<=180&&Math.abs(r[1])<=90)
}
assert.equal(discData.unmatched.length,122)
assert.equal(discData.near.length,605)
for(const t of discData.unmatched){
 assert(layer.passes(t.key,'dLost'))
 const hits=discData.near.filter(r=>r.key===t.key)
 assert.equal(hits.length,+t.positions)
 assert.equal(new Set(hits.map(r=>r.target)).size,+t.ids)
 assert.equal(hits[0]?.target||'',t.closest)
}
assert.deepEqual(discData.pasto.filter(v=>v.CO2_number).map(v=>[v.key,v.H2O_mg_g,v.CO2_number]),[
 ['PB1','0.0475','0.101'],['PB3','0.1580','0.290'],['PB6','0.0357','0.126'],['PB7','0.3540','0.352']])
const sizes={cases:7,countries:251,pasto:8,growth:8}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('discEntry')
 assert.equal(sel.values.length,n)
 for(const k of sel.values){
  view(tab+'/'+k,opts)
  const html=$('discReading').innerHTML
  assert(!/undefined|NaN|\[object Object\]/.test(html),k)
  assert(html.includes('#registers/disc/'+tab+'/'+k))
  if(tab==='pasto'){
   const v=discData.pasto.find(r=>r.key===k)
   assert(html.includes(v.CO2_number?(+v.CO2_number*44.01).toFixed(6).replace(/0+$/,'')+' µg/g':'Density only'))
  }
  if(tab==='countries'){
   const t=discData.countries.find(v=>(v.code||'other')===k)
   assert.equal(html.includes('#disc/'+k+'"'),!!layer.count(t))
  }
 }
}
$('discSearch').value='';$('discScope').value=''
for(const k of ['DM-3350250022','DR0-TC35640','DR0-SP00018','DR0-SP00021','DM-4810330003','DR0-W002026','DR0-W701741','DU-124-9','DU-124-21','DU-113-1','DU-121-25','DM-4520000183']){
 view('sites/'+k,opts)
 const html=$('discReading').innerHTML
 assert(html.includes('#registers/disc/sites/'+k),k)
 assert.equal(html.includes('#map/'+k),layer.mapped(k))
 const r=layer.get(k)
 for(const t of r.links)assert(html.includes(t.dep_id))
 if(k==='DM-3350250022')assert(html.includes('#map/60000172')&&html.includes('4.1177 km · same normalized name'))
 if(k==='DR0-TC35640')assert(html.includes('Prior review')&&!html.includes('#map/10062303'))
 if(k==='DR0-SP00018')assert(html.includes('170524')&&html.includes('50-30-00N'))
}
for(const k of links)if(k.startsWith('disc/sites/')&&k.split('/')[2].length>5)assert(layer.get(k.split('/')[2]),k)
console.log('Checked 28,049 references, all mapped cards, filters, countries, paired gas values and case routes')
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
  await p.goto(base+'#registers/disc/cases/Bukuka',{timeout:160000})
  const sel=p.locator('#discEntry'),body=p.locator('#discReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:145000})
  const width=async t=>assert(await p.locator('#discPanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),t)
  await read(/Pit 18/);await width('Bukuka')
  await go('disc/sites/DR0-SP00018')
  await read(/170524/);await width('held record')
  assert.equal(await body.locator('[data-shelf="map/DR0-SP00018"]').count(),0)
  const q=p.locator('#discSearch')
  await q.fill('3350250022');await read(/4\.1177 km · same normalized name/);await width('district lead')
  await q.fill('W002026')
  await read(/60001592/);await read(/10207040/)
  await q.fill('');await p.locator('#discScope').selectOption('change')
  await read(/later|plant/i)
  await q.fill('4810330003');await read(/SUBLEVEL/);await read(/SMELTR/);await width('Reps')
  for(const [tab,n]of Object.entries(sizes)){
   await go('disc/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='pasto')await read(/44\.01/)
   if(tab==='growth'){await sel.selectOption('G5');await read(/Greisen/)}
   await width(tab)
  }
  console.log('Phone · ranges, plant fields, several later IDs and unit caveat passed')
  await p.setViewportSize({width:1280,height:806})
  await go('disc/countries')
  await p.locator('#discPanel a[href="#disc/RU"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const check=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await check(1145)
  await p.locator('#mineRegion').selectOption('')
  for(const [k,n]of Object.entries(counts)){
   await p.locator('#mineKind').selectOption(k);await check(n)
  }
  const input=p.locator('#mineQuery')
  await input.fill('DR0-SP00018');await check(0)
  await input.fill('DR0-W701741');await check(1)
  await p.locator('#mineList button').first().click()
  const card=p.locator('#record')
  await card.locator('[data-sh="disc/sites/DR0-W701741"]').click()
  await read(/10085902/)
  await go('map/DR0-W701741')
  await card.locator('[data-sh="disc/sites/DR0-W701741"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/DM-4810330003'})
  await card.locator('[data-sh="disc/sites/DM-4810330003"]').click()
  await read(/SUBLEVEL/)
  await p.evaluate(()=>{location.hash='mine/DU-113-1'})
  await card.locator('[data-sh="disc/sites/DU-113-1"]').waitFor()
  assert.deepEqual(err,[])
  console.log('World reference layer, selected country, three series, route and return tests passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
