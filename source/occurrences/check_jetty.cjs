// Offline replay of every Jetty route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const jettyData=JSON.parse(fs.readFileSync('../../Vugg-Jetty.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('jetty.js','utf8')+';jettyView',{jettyData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={sites:214,areas:297,malta:3,fluids:173,thermal:378,ratios:360,means:744,growth:12}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('jtEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('jtReading').innerHTML,route='jetty/'+tab+'/'+key
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const row=jettyData[tab][i]
  assert.equal(text.includes('#map/'),!!row.site,route)
  if(row.site)assert(text.includes('#map/'+key))
  if(row.hold)assert(text.includes(row.hold))
  if(key==='M5')assert(text.includes('different group')&&text.includes('thermal/T5'))
  if(key==='M83')assert(text.includes('No matching thermal ID'))
  if(key==='RC5')assert(text.includes('M6')&&text.includes('M7')&&text.includes('0.06712959'))
  if(key==='RO16')assert(text.includes('Spread alone'))
  if(key==='RC34')assert(text.includes('alternative'))
  if(tab==='thermal')assert(text.includes(esc(row.Th)))
  if(tab==='means')assert(text.includes(esc(row.mean)))
  if(tab==='fluids')for(const [a,k,v,c,l]of jettyData.cells[key]){
   assert(text.includes(a+' · '+k)&&text.includes(esc(v)))
   if(c)assert(text.includes('DL '+c+' '+l))
  }
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(jettyData.sites.some(t=>t.site&&'map/'+t.site===k))
 else assert(k==='landing/section/14'||routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,2181)
console.log('Jetty · all',routes.size,'entries, cells and cross-links checked')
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
  await p.goto(base+'#registers/jetty/sites/BHQ-6',{timeout:135000})
  const select=p.locator('#jtEntry'),body=p.locator('#jtReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await select.waitFor()
  assert.equal(await select.inputValue(),'BHQ-6')
  await read(/Held/)
  assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
  for(const [tab,n]of Object.entries(sizes)){
   await go('jetty/'+tab)
   assert.equal(await select.locator('option').count(),n)
   const area=p.locator('#jettyPanel')
   if(tab==='sites'){await read(/Clarke 1866/);await select.selectOption('FQY-39');await read(/Geometry absent/)}
   if(tab==='areas'){await go('jetty/areas/JMR-255');await read(/49751.703/)}
   if(tab==='malta')await read(/32.8 m inside/)
   if(tab==='fluids'){await read(/different group/);await go('jetty/thermal/T5');await read(/12.7335/);await go('jetty/fluids/M5')}
   if(tab==='ratios'){await read(/0.06712959/);await go('jetty/ratios/RO16');await read(/Spread alone/)}
   if(tab==='means'){await read(/1213.768/);await go('jetty/fluids/G6');await read(/DL D6/)}
   if(tab==='growth')await read(/eastern landmark/)
   assert(await area.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  await p.setViewportSize({width:1250,height:820})
  await go('jetty')
  for(const key of ['BHQ-3','FQY-54','JOQ-11']){
   await select.selectOption(key);await go('map/'+key)
   await p.locator('#record [data-sh="jetty/sites/'+key+'"]').click()
   assert.equal(await select.inputValue(),key)
  }
  assert.deepEqual(err,[])
  console.log('Quarries, survey grids, study cells, mobile layout and all three map returns passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
