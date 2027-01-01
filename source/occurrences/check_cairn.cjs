// Offline replay of every Cairn route and published analytical value.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const cairnData=JSON.parse(fs.readFileSync('../../Vugg-Cairn.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('cairn.js','utf8')+';cairnView',{cairnData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={coverage:250,held:145,distances:7,chemistry:54,thermal:15,growth:7,ratios:6}
for(const [tab,n] of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('gnEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,k]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('gnReading').innerHTML,route='cairn/'+tab+'/'+k,row=cairnData[tab][i]
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!/undefined|\bNaN\b|javascript:/i.test(text),route)
  const contains=x=>assert(text.includes(esc(x)),route+' · '+x)
  if(tab==='held'){contains(row.hold);assert(!text.includes('#map/'))}
  if(tab==='chemistry'){contains(row.percent?row.percent+'%':'Dash + note 1');contains(row.salinity_wt_pct_CaCl2_NaCl+' wt%')}
  if(tab==='ratios'){contains(row.li_of_seven_pct);contains(row.print_low);contains(row.print_high)}
  if(tab==='distances'){contains(row.metres);contains(row.label)}
  if(tab==='thermal'){contains(row.Te_C);contains(row.ThTOT_or_ThDECREP_C);contains(row.salinity_wt_pct_NaCl_CaCl2_eq)}
  if(tab==='coverage'){contains(row.public_records);assert.equal(text.includes('#named/'),!!+row.mapped)}
  if(tab==='growth'){contains(row.earlier);contains(row.later);contains(row.limit)}
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(!cairnData.held.some(t=>'map/'+t.key===k))
 else assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,484)
console.log('Cairn · all',routes.size,'entries and cross-links checked')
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
  await p.goto(base+'#registers/cairn/ratios/BQ12-Pol',{timeout:165000})
  const sel=p.locator('#gnEntry'),body=p.locator('#gnReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await sel.waitFor({timeout:155000})
  assert.equal(await sel.inputValue(),'BQ12-Pol')
  await read(/14.1975/)
  for(const [tab,n]of Object.entries(sizes)){
   await go('cairn/'+tab)
   assert.equal(await sel.locator('option').count(),n)
   if(tab==='held')await read(/Missing country/)
   if(tab==='chemistry')await read(/Dash/)
   if(tab==='coverage')await read(/1427/)
   if(tab==='distances')await read(/66791/)
   if(tab==='ratios')await read(/20.8333/)
   assert(await p.locator('#cairnPanel').evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
  }
  console.log('Mobile story checks OK')
  await p.setViewportSize({width:1260,height:820})
  await go('cairn/coverage')
  await body.locator('a[href="#named/ZW"]').click()
  const hit=p.locator('#mineTotal')
  await hit.waitFor()
  const count=async n=>assert.equal(+(await hit.innerText()).split(' ')[0].replace(/\D/g,''),n)
  await count(1424)
  await p.locator('#mineKind').selectOption('land');await count(19)
  await p.locator('#mineKind').selectOption('')
  await p.locator('#mineRegion').selectOption('outside');await count(14745)
  await p.locator('#mineRegion').selectOption('');await count(49027)
  await p.locator('#mineKind').selectOption('both');await count(1728)
  await p.locator('#mineKind').selectOption('MNQR');await count(1695)
  await p.locator('#mineKind').selectOption('')
  await p.locator('#mineQuery').fill('GN-11612646');await count(0)
  await p.locator('#mineQuery').fill('GN-895084');await count(1)
  await p.locator('#mineList button').first().click()
  await p.locator('#record [data-sh="cairn/ratios/BQ12-Qtz"]').click()
  await read(/20.8333/)
  console.log('Name counts, held exclusion and gallery return OK')
  await go('cairn/coverage');await go('cairn/coverage/RU');await go('map/GN-6313121')
  await p.locator('#record [data-gn-jump="MV-17359"]').click()
  await p.locator('#record [data-gn-jump="GN-6313121"]').click()
  await p.locator('#record [data-gn-jump="TW-15950"]').waitFor()
  await p.evaluate(()=>{location.hash='mine/GN-11475879'})
  await p.locator('#record [data-gn-jump="COM00619.00"][data-gn-pos="2"]').click()
  await p.locator('#record #mineYears').waitFor()
  const card=await p.locator('#record').innerText()
  assert.match(card,/COM00619\.00/)
  assert.match(card,/mapped points share one facility history/)
  console.log(card.slice(0,115),card.slice(-170))
  assert.deepEqual(err,[])
  console.log('Outline, reverse, secondary position and hash routes OK',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
