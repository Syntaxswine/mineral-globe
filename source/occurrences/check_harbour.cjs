// Check each entry and link, then optionally exercise the actual bundle with networking disabled or on Pages.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const harbourData=JSON.parse(fs.readFileSync('../../Vugg-Harbour.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('harbour.js','utf8')+';harbourView',{harbourData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={quarries:480,pairs:56,survey:974,resources:121,yearbook:7,fluids:183,thermal:199,leaches:3,growth:10}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('hbEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('hbReading').innerHTML,route='harbour/'+tab+'/'+key
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const row=harbourData[tab][i]
  assert.equal(text.includes('#map/'),!!row.site,route)
  if(row.site)assert(text.includes('#map/'+key))
  if(row.hold)assert(text.includes(row.hold))
  if(key==='JMQ-121')assert.match(text,/9175.15 m²/)
  if(key==='JMQ-229')assert.match(text,/58840.46 m/)
  if(key==='M8')assert(!text.includes('Nearest added'))
  if(key==='C21'||key==='C30')assert(text.includes('Repeated ID'))
  if(key==='P10')assert(text.includes('Blank')&&text.includes('&lt;81.4373'))
  if(key==='S54')assert(text.includes('median 406')&&text.includes('median 2029'))
  if(tab==='leaches')assert(text.includes('&lt;10')&&!text.includes('µg/g'))
  if(harbourData.cells[key])for(const [a,k,v]of harbourData.cells[key])assert(text.includes(a+' · '+k)&&text.includes(esc(v||'—')))
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(harbourData.quarries.some(t=>t.site&&'map/'+t.site===k))
 else assert(k==='landing/section/14'||routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,2033)
console.log('Harbour · all',routes.size,'entries, cells and cross-links checked')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({viewport:{width:380,height:840},reducedMotion:'reduce'})
  const err=[]
  p.on('pageerror',e=>err.push(e.message))
  p.setDefaultTimeout(75000)
  const live=process.argv[3]
  if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
  else await p.context().setOffline(true)
  const base=live||pathToFileURL('../../index.html').href
  await p.goto(base+'#registers/harbour/quarries/JMQ-121',{timeout:135000})
  const select=p.locator('#hbEntry'),body=p.locator('#hbReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await select.waitFor()
  assert.equal(await select.inputValue(),'JMQ-121')
  await read(/9175.15/)
  assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
  for(const [tab,n]of Object.entries(sizes)){
   await go('harbour/'+tab)
   assert.equal(await select.locator('option').count(),n)
   const area=p.locator('#harbourPanel')
   assert(await area.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
   if(tab==='pairs'){await read(/36.0 m/);await go('harbour/quarries/JMQ-190');await read(/Spains Valley/)}
   if(tab==='resources'){await read(/74.4 g/);await select.selectOption('M8');await read(/Geometry absent/)}
   if(tab==='yearbook'){await read(/9523.66/);await select.selectOption('JAM0007');await read(/shared C1/)}
   if(tab==='fluids'){
    await read(/median 2029/);await select.selectOption('P10');await read(/Zn66 entries/)
    await select.selectOption('C21');await go('harbour/fluids/C30');await read(/Repeated ID/)
   }
   if(tab==='thermal'){await go('harbour/fluids/S20');await read(/Check thermal row T96/)}
   if(tab==='leaches')await read(/Bulk crush-leach/)
   if(tab==='growth'){await go('landing/section/14');await p.locator('#bbEntry').waitFor()}
  }
  await p.setViewportSize({width:1250,height:820})
  await go('harbour')
  for(const key of ['JML-0','JMQ-190']){
   await select.selectOption(key);await go('map/'+key)
   await p.locator('#record [data-sh="harbour/quarries/'+key+'"]').click()
   assert.equal(await select.inputValue(),key)
  }
  assert.deepEqual(err,[])
  console.log('Quarry holds, intersections, chemistry qualifiers, Bukuka, small screen and both map returns passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
