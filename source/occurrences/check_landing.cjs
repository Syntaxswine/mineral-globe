// Exercise every register entry and the transitions at which identities or timing could leak.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const landingData=JSON.parse(fs.readFileSync('../../Vugg-Landing.json'))
const ids={},$=k=>ids[k]??={},esc=v=>String(v).replaceAll('<','&lt;')
const link=(url,text)=>'<a href="'+url+'">'+text+'</a>'
const view=vm.runInNewContext(fs.readFileSync('landing.js','utf8')+';landingView',{landingData,$,esc,link})
const routes=new Set(),links=new Set()
const opts={repo:'Vugg-',go(key,l){links.add(key);return link('#'+key,l)},pick(id,label,options,val){
 const s=$(id);s.values=options.map(t=>t[0]);s.selectedIndex=s.values.indexOf(val);assert(s.selectedIndex>=0)
 return ''
}}
const sizes={sites:32,checks:5,section:3,quartz:49,factors:20,fluids:9,growth:9}
for(const [tab,n]of Object.entries(sizes)){
 view(tab,opts)
 const sel=$('bbEntry')
 assert.equal(sel.values.length,n)
 assert.equal(new Set(sel.values).size,n)
 for(const [i,key]of sel.values.entries()){
  sel.selectedIndex=i;sel.onchange()
  const text=$('bbReading').innerHTML,route='landing/'+tab+'/'+key
  routes.add(route)
  assert(text.includes('#registers/'+route))
  assert(!text.includes('undefined'))
  if(tab==='sites'){
   assert.equal(text.includes('#map/'+key),key!=='BBQ-14')
   if(key==='BBQ-14')assert(!text.includes('#map/'))
  }
  if(tab==='checks')assert(!text.includes('#map/'))
  if(tab==='fluids'&&['Ib','IIb','IIId'].includes(key))assert.match(text,/No measured barite Th/)
  if(tab==='quartz'){
   assert.equal(text.includes('Cl, Na, Ca, K'),key.startsWith('LC129-10-'))
   assert(text.includes('0 of 98 cells'))
  }
  if(tab==='factors'){
   const rows=landingData.controls.filter(t=>t.key===key)
   assert.equal(text.match(/<th scope="row">/g).length,rows.length)
   assert.equal(text.includes('requires 0.933'),key==='51919-Te')
   if(key==='51919-Tmi')assert.match(text,/also fits no change/)
  }
  if(tab==='section'&&key==='14')assert.match(text,/Undetermined/)
  if(tab==='growth'&&key.startsWith('CU'))assert(!text.includes('landing/fluids/'))
  view(tab+'/'+key,opts)
  assert.equal(sel.selectedIndex,i)
 }
}
for(const k of links){
 if(k.startsWith('map/'))assert(k==='map/KUK-1'||landingData.sites.some(t=>t.site&&'map/'+t.site===k))
 else assert(routes.has(k)||Object.hasOwn(sizes,k.split('/')[1])&&k.split('/').length===2,k)
}
assert.equal(routes.size,127)
console.log('Landing · all 127 entries and cross-links checked')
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
  await p.goto(base+'#registers/landing/section/14',{timeout:135000})
  const select=p.locator('#bbEntry'),body=p.locator('#bbReading')
  const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
  const read=async re=>assert.match(await body.innerText(),re)
  await read(/Undetermined/)
  assert.equal(await select.inputValue(),'14')
  for(const [tab,n]of Object.entries(sizes)){
   await go('landing/'+tab)
   assert.equal(await select.locator('option').count(),n)
   const area=p.locator('#landingPanel')
   assert(await area.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab)
   if(tab==='sites'){
    await select.selectOption('BBQ-14');await read(/Five-pixel/)
    assert.equal(await body.locator('[data-shelf^="map/"]').count(),0)
   }
   if(tab==='checks'){
    await read(/Saint Michael/)
    await go('landing/checks/Checker');await read(/Saint Lucy/)
   }
   if(tab==='quartz'){
    await read(/Cl, Na, Ca, K/)
    await select.selectOption('LC129-31-02')
    await read(/Faint digit/)
    assert.doesNotMatch(await body.innerText(),/Cl, Na, Ca, K/)
   }
   if(tab==='factors'){
    await read(/requires 0.933/)
    await go('landing/factors/51919-Tmi');await read(/also fits no change/)
    await select.selectOption('53918-Tmi');await read(/3\.3/)
   }
   if(tab==='fluids'){
    await read(/No measured barite Th/)
    await go('landing/fluids/IIIc');await read(/Calcite/)
   }
  }
  await p.setViewportSize({width:1250,height:820})
  await go('landing/sites')
  await go('map/BBQ-11')
  await p.locator('#record [data-sh="landing/sites/BBQ-11"]').click()
  await read(/Chapel/)
  await go('landing/section')
  await go('map/KUK-1')
  await p.locator('#record [data-sh="landing/section/13"]').click()
  await read(/340–350/)
  assert.deepEqual(err,[])
  console.log('Direct section, held mark, island and Bukuka globe links, phone layout and salinity checks passed',live?'live':'offline')
 }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
