// Offline replay of every Marble route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const marbleData=JSON.parse(fs.readFileSync('../../Vugg-Marble.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('marble.js','utf8')+';marbleView',{marbleData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={"quarries":363,"outlines":316,"samples":1036,"forms":47,"fluids":14,"thermal":37,"stages":16,"marks":197,"growth":23}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('maEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('maReading').innerHTML,route='marble/'+tab+'/'+key
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const row=marbleData[tab][i]
  const mapped=tab==='quarries'||tab==='forms'&&row.verdict==='Released'
  assert.equal(text.includes('#map/'),mapped,route)
  if(mapped)assert(text.includes('#map/'+key))
  if(tab==='forms'&&!mapped)assert(text.includes('Held'))
  if(tab==='samples'||tab==='quarries')assert(text.includes(row.map_difference_m+' m'))
  if(tab==='growth')assert(text.includes(row.basis)&&text.includes(row.limit))
  if(tab==='outlines')assert(text.includes('<svg')&&text.includes(row.area_m2))
  if(tab==='marks')assert(text.includes(row.x_ratio)&&text.includes(row.y_ratio)&&text.includes('<svg'))
  if(tab==='thermal')assert(text.includes(esc(row.Th_min)))
  if(tab==='stages')assert(text.includes(row.type_n))
  if(tab==='fluids')for(const c of marbleData.cells.filter(r=>r.sample===key)){
   assert(text.includes(c.element+' / Na')&&text.includes(c.test))
   for(const k of ['ppm','ratio','calc_ppm','sd'])assert(text.includes(esc(c[k])))
  }
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(marbleData.quarries.some(t=>'map/'+t.key===k)||marbleData.forms.some(t=>t.verdict==='Released'&&'map/'+t.key===k))
 else assert(k==='jetty/growth/B18'||routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,2049)
console.log('Marble · all',routes.size,'entries, cells and cross-links checked')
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
  await p.goto(base+'#registers/marble/forms/HAP-145',{timeout:135000})
  const select=p.locator('#maEntry'),body=p.locator('#maReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await select.waitFor()
  assert.equal(await select.inputValue(),'HAP-145')
  await read(/Held/)
  assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
  for(const [tab,n]of Object.entries(sizes)){
   await go('marble/'+tab)
   assert.equal(await select.locator('option').count(),n)
   const area=p.locator('#marblePanel')
   if(tab==='quarries'){await read(/code occurs twice/);await go('marble/quarries/MAQ-21-126');await read(/country polygons/)}
   if(tab==='outlines'){await read(/AL1T/);await go('marble/samples/S49-47');await read(/27.39252 m/)}
   if(tab==='samples'){await read(/Containment changes/);await go('marble/outlines/P50-14');await read(/Service area/)}
   if(tab==='forms')await read(/Operator history/)
   if(tab==='fluids'){await read(/3084.378/);await go('marble/fluids/TK-53');await read(/Host conflict/)}
   if(tab==='stages')await read(/between Q2 and Q4/)
   if(tab==='marks'){await read(/Trapped solids/);await go('marble/marks/M92');await read(/Three plots/)}
   if(tab==='growth'){await read(/Brecciated/);await go('marble/growth/K2');await read(/Replacement/)}
   assert(await area.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  await p.setViewportSize({width:1250,height:820})
  await go('marble')
  for(const [tab,key] of [['quarries','MAQ-21-98'],['forms','HAP-130']]){
   await go('marble/'+tab)
   await select.selectOption(key);await go('map/'+key)
   await p.locator('#record [data-sh="marble/'+tab+'/'+key+'"]').click()
   assert.equal(await select.inputValue(),key)
  }
  assert.deepEqual(err,[])
  console.log('Quarries, survey grids, study cells, mobile layout and both map returns passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
