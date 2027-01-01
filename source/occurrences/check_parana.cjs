// Offline replay of every Parana route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const paranaData=JSON.parse(fs.readFileSync('../../Vugg-Parana.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('parana.js','utf8')+';paranaView',{paranaData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={sites:252,links:56,orders:373,veins:13,thermal:34,cells:65,marks:195,growth:13,controls:14}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('pyEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('pyReading').innerHTML,route='parana/'+tab+'/'+key
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const row=paranaData[tab][i]
  const mapped=tab==='sites'&&!row.hold
  assert.equal(text.includes('#map/'),mapped,route)
  if(mapped)assert(text.includes('#map/'+key))
  if(tab==='sites'){
   if(!mapped)assert(text.includes('Held'))
   assert(text.includes(row.url)&&text.includes(row.print_e)&&text.includes(row.print_n),key)
  }
  if(tab==='orders')assert(text.includes(row.caption_sha))
  if(tab==='links')assert(text.includes(row.first)&&text.includes(row.second)&&text.includes(String(+row.separation_m)))
  if(tab==='growth')assert(text.includes(row.basis)&&text.includes(row.locator))
  if(tab==='marks')assert(text.includes(row.x_over_Na)&&text.includes(row.y_over_Na)&&text.includes('<svg'))
  if(tab==='thermal')for(const z of Object.keys(row).slice(8,16))assert(text.includes(esc(row[z])))
  if(tab==='cells')for(const k of ['mass_ratio_Na','RSD','calculated_mean_ppm','sd_ppm','n'])assert(text.includes(esc(row[k])))
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(paranaData.sites.some(t=>!t.hold&&'map/'+t.key===k))
 else assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,1015)
console.log('Parana · all',routes.size,'entries, cells and cross-links checked')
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
  await p.goto(base+'#registers/parana/sites/PYC-2020-056',{timeout:135000})
  const select=p.locator('#pyEntry'),body=p.locator('#pyReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await select.waitFor()
  assert.equal(await select.inputValue(),'PYC-2020-056')
  await read(/Held/)
  assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
  for(const [tab,n]of Object.entries(sizes)){
   await go('parana/'+tab)
   assert.equal(await select.locator('option').count(),n)
   const area=p.locator('#paranaPanel')
   if(tab==='controls'){await read(/3\/56/);await go('parana/controls/C1');await read(/Identical marks/)}
   if(tab==='sites'){await read(/90000 m/);await go('parana/sites/PYC-2025-032');await read(/Brazil/)}
   if(tab==='links'){await read(/1183.184/);await go('parana/links/018-22_005-25');await read(/526.308/)}
   if(tab==='orders')await read(/CANCELA/)
   if(tab==='veins')await read(/necked/)
   if(tab==='thermal'){await read(/different rows/);await go('parana/thermal/FIA-13');await read(/373/)}
   if(tab==='cells'){await read(/12136/);await go('parana/cells/Vp2-Li');await read(/Below detection/)}
   if(tab==='marks'){await read(/2.238445/);await go('parana/marks/21-K-Ca-001');await read(/Figure 21/)}
   if(tab==='growth'){await read(/folds with banding/);await go('parana/thermal/FIA-1');await read(/Vp2/)}
   assert(await area.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  await p.setViewportSize({width:1250,height:820})
  await go('parana')
  for(const [tab,key] of [['sites','PYC-2026-062'],['sites','PYC-2023-055']]){
   await go('parana/'+tab)
   await select.selectOption(key);await go('map/'+key)
   await p.locator('#record [data-sh="parana/'+tab+'/'+key+'"]').click()
   assert.equal(await select.inputValue(),key)
  }
  assert.deepEqual(err,[])
  console.log('Permits, survey comparisons, study cells, mobile layout and both map returns passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
