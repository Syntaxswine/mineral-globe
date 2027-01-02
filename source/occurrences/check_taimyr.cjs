// Run from source/occurrences. --browser optionally accepts a deployed Pages URL.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const data=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=data('Taimyr'),store={},$=k=>store[k]??={},esc=t=>String(t).replaceAll('<','&lt;')
const link=(url,s)=>'<a href="'+url+'">'+esc(s)+'</a>'
const ctx={$,esc,link,discData:data('Disc'),taimyrData:d}
const api=vm.runInNewContext(['disc.js','taimyr.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n')+';({discLayer,taimyrView})',ctx)
const L=api.discLayer,rows=[],routes=new Set()
const opts={repo:'Vugg-',go(k,s){routes.add(k);return link('#'+k,s)},pick(k,name,o,v){
 const obj=$(k)
 obj.list=o.map(x=>x[0]);obj.selectedIndex=obj.list.indexOf(v)
 assert(obj.selectedIndex>=0,k)
 return ''
}}
L.add(rows)
assert.equal(rows.length,24769)
assert.equal(rows.filter(t=>L.passes(t[7],'')).length,24759)
assert.equal(rows.filter(t=>L.passes(t[7],'dN6')).length,10)
for(const t of d.symbols){
 assert.equal(L.get(t.key).code,'RU')
 assert(L.mapped(t.key)&&L.words(t.key).includes(t.label))
 assert(L.card(t.key).includes('taimyr/map/'+t.key))
 assert(+t.lat>69&&+t.lat<70&&+t.lon>88&&+t.lon<89)
 for(const v of Object.keys(L.tests))assert.equal(L.passes(t.key,v),v==='dN6')
}
const sizes={map:10,history:39,core:121,growth:10,fluids:10,groups:7,extracts:4}
const seen=new Set()
for(const [tab,n]of Object.entries(sizes)){
 const call=k=>api.taimyrView(tab+(k?'/'+k:''),opts)
 call()
 const sel=$('taimyrPick')
 assert.equal(sel.list.length,n)
 for(const k of sel.list){
  call(k)
  const panel=$('tyRead').innerHTML
  assert(!/undefined|NaN|Infinity|\[object Object\]/.test(panel),k)
  assert(panel.includes('#registers/taimyr/'+tab+'/'+k),k)
  assert(!seen.has(k));seen.add(k)
  if(k==='SL3')assert(panel.includes('2.73×')&&panel.includes('5.12226')&&panel.includes('not detected'))
  if(k==='SL2')assert(panel.includes('not determined')&&panel.includes('Table 11'))
  if(k==='P2')assert(panel.includes('6.90909')&&panel.includes('limits conflict'))
  if(k==='G7')assert(panel.includes('0.010075'))
  if(k==='NP-29-W')assert(panel.includes('2500 / 47000'))
  if(k==='N6-9')assert(panel.includes('0.56 km')&&panel.includes('44.29 km'))
  if(k==='DM-4520000150')assert(panel.includes('DM-4520000107')&&panel.includes('DM-4520000153'))
 }
 assert($('tyNext').disabled)
 $('tyPrev').onclick()
 assert.equal(sel.selectedIndex,n-2)
}
for(const key of routes){
 const [scope,...rest]=key.split('/')
 const k=rest.at(-1)
 if(scope==='taimyr')assert(rest.length===1?Object.hasOwn(sizes,k):seen.has(k),key)
 else if(scope==='map')assert(L.mapped(k),k)
 else assert(scope==='disc'&&L.get(k),key)
}
console.log('Taimyr ·',seen.size,'entries,',routes.size,'links, separate map limits, analytical comparisons and previous/next passed')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
  const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
  try{
   const p=await browser.newPage({viewport:{width:380,height:844},reducedMotion:'reduce'})
   const errors=[]
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
   const live=process.argv[3]
   if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
   else await p.context().setOffline(true)
   const base=live||pathToFileURL('../../index.html').href
   p.setDefaultTimeout(55000)
   const hash=k=>p.evaluate(v=>location.hash=v,k)
   const q=k=>p.locator('#'+k)
   const sel=q('taimyrPick')
   const read=async re=>assert.match(await q('tyRead').innerText(),re)
   const fit=async label=>assert(await q('taimyrPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),label)
   const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
   await p.goto(base+'#registers/taimyr/map/N6-9',{timeout:160000})
   await sel.waitFor({timeout:155000})
   await read(/44\.29 km/);await fit('map')
   const charts=async (css,n)=>{
    const svg=p.locator(css+' svg')
    assert.equal(await svg.count(),n)
    for(const v of await svg.all())assert(await v.evaluate(x=>{
     const w=x.getBoundingClientRect(),b=x.viewBox.baseVal
     return w.width>250&&w.height>120&&Math.abs(w.height-w.width*b.height/b.width)<1&&getComputedStyle(x).stroke==='none'
    }),'Check chart height, viewBox and icon styles for '+css)
   }
   await charts('#tyRead',1)
   if(!live){
    await fs.promises.mkdir('atlas36/taimyr38',{recursive:true})
    await p.locator('#tyRead svg').screenshot({path:'atlas36/taimyr38/phone.png',timeout:30000})
   }
   await go('taimyr/history/DM-4520000150');await read(/DM-4520000153/)
   await go('disc/sites/DM-4520000150');await go('taimyr/history/DM-4520000150')
   for(const [tab,n]of Object.entries(sizes)){
    await go('taimyr/'+tab)
    assert.equal(await sel.locator('option').count(),n)
    if(tab==='core'){await read(/47000/);await q('tyPrev').click();await read(/684\.4/)}
    if(tab==='growth'){await sel.selectOption('G7');await read(/0\.010075/)}
    if(tab==='groups')await read(/6\.90909/)
    if(tab==='extracts'){await read(/2\.73×/);await sel.selectOption('SL2');await read(/Table 11/)}
    await fit(tab)
   }
   console.log('Phone layout, paired methods and archive return passed')
   await p.setViewportSize({width:1300,height:841})
   await hash('norilsk')
   const n=q('mineTotal')
   await n.waitFor()
   const count=async v=>assert.equal(+(await n.innerText()).split(' ')[0].replace(/\D/g,''),v)
   await count(10)
   await q('mineQuery').fill('Zapolyarny')
   await count(1)
   await p.locator('#mineList button').first().click()
   const card=q('record')
   await card.locator('[data-sh="taimyr/map/N6-8"]').click()
   await read(/Zapolyarny/);await fit('returned map')
   await go('map/N6-8');await card.locator('[data-sh="taimyr/map/N6-8"]').waitFor()
   await hash('mine/N6-9')
   await card.locator('[data-sh="taimyr/map/N6-9"]').click()
   await read(/44\.29 km/)
   await go('taimyr/core')
   await charts('#tyRead',1)
   if(!live)await p.locator('#tyRead svg').screenshot({path:'atlas36/taimyr38/cores.png',timeout:30000})
   await hash('registers/disc/cases/Bukuka')
   await q('discReading').waitFor()
   await charts('#discReading',1)
   await go('disc/pasto')
   await charts('#discReading',2)
   await hash('registers/disc/sites/DU-131-20')
   await go('taimyr/extracts/SL3')
   await read(/5\.12226/)
   assert.deepEqual(errors,[])
   console.log('Norilsk layers, marker routes and Sukhoi Log link passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
