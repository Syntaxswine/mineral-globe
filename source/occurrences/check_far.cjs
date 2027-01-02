// node check_far.cjs [--browser [Pages URL]]
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const data=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=data('FarEast'),store={},$=k=>store[k]??={},esc=t=>String(t).replaceAll('<','&lt;')
const link=(url,s)=>'<a href="'+url+'">'+esc(s)+'</a>'
const ctx={$,esc,link,discData:data('Disc'),taimyrData:data('Taimyr'),farData:d}
const api=vm.runInNewContext(['disc.js','far.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n')+';({discLayer,farView})',ctx)
const L=api.discLayer,rows=[],routes=new Set()
const opts={repo:'Vugg-',go(k,s){routes.add(k);return link('#'+k,s)},pick(k,name,o,v){
 const obj=$(k)
 obj.list=o.map(x=>x[0]);obj.selectedIndex=obj.list.indexOf(v)
 assert(obj.selectedIndex>=0,k)
 return ''
}}
L.add(rows)
for(const [kind,count]of Object.entries({'':24759,dN6:10,dFE:1200,dFEP:158,dFEL:1042})){
 assert.equal(rows.filter(t=>L.passes(t[7],kind)).length,count)
}
assert.equal(L.countries(true).length,4)
for(const t of d.survey){
 assert.equal(L.mapped(t.key),!t.hold)
 if(t.hold)continue
 assert(L.card(t.key).includes('far/survey/'+t.key)&&L.words(t.key).includes(t.name))
 assert.equal(L.get(t.key).code,t.interior)
}
for(const t of d.districts){
 assert(L.card(t.key).includes('far/districts/'+t.key))
 assert.equal(L.caution(t.key).includes('Do not use'),+t.km>300)
}
const sizes={districts:13,survey:1240,held:40,groups:10,growth:30,bulk:1,kekura:3}
for(const [tab,n]of Object.entries(sizes)){
 api.farView(tab,opts)
 const sel=$('farPick')
 assert.equal(sel.list.length,n)
 for(let i=0;i<n;i++){
  sel.selectedIndex=i;sel.onchange()
  const k=sel.list[i],html=$('feRead').innerHTML
  assert(!/undefined|NaN|Infinity|\[object Object\]/.test(html),k)
  assert(html.includes('#registers/far/'+tab+'/'+k),k)
  if(tab==='held')assert(!html.includes('#map/'+k)&&html.includes('Off map'))
  if(k==='DM-4520003082')assert(html.includes('538.6 km')&&html.includes('Location conflict'))
  if(k==='FEP-0153')assert(html.includes('165°60')&&html.includes('165 59 39E'))
  if(k==='FEP-0013'){
   assert(html.includes('Tulameen')&&html.includes('Outside the nominal'))
   assert(L.card(k).includes('Shared position'))
  }
  if(k==='FEP-0094')assert(html.includes('NEA-10084'))
  if(k==='K2')assert(html.includes('3006-2')&&html.includes('2,35 wt%')&&html.includes('24 °C → gas'))
  if(k==='G23')assert(html.includes('2 Veins I · 3 Veins II · 4 Zones'))
  if(k==='Kek2')assert(html.includes('0.3 g/kg water')&&html.includes('0.007')&&html.includes('870'))
  if(k==='B1')assert(html.includes('Kekura')&&html.includes('550 mg/kg'))
 }
 assert($('feNext').disabled)
}
for(const v of routes){
 const [k,tab,key]=v.split('/')
 if(k==='map')assert(L.mapped(tab)||/^NEA-/.test(tab),v)
 if(k==='far'){
  assert(sizes[tab])
  if(key)assert(d[tab].some(r=>r.key===key),v)
 }
}
console.log('Verified all survey cards, 13 comparisons, stage and fluid routes, 40 holds and separate filters')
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
   const sel=q('farPick')
   const read=async re=>assert.match(await q('feRead').innerText(),re)
   const fit=async label=>assert(await q('farPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),label)
   const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
   await p.goto(base+'#registers/far/districts/DM-4520003082',{timeout:160000})
   await sel.waitFor({timeout:155000})
   await read(/538\.6 km/);await fit('districts')
   const chart=async title=>{
    const svg=p.locator('#feRead svg')
    assert(await svg.evaluate(x=>{
     const w=x.getBoundingClientRect(),b=x.viewBox.baseVal
     return w.width>250&&w.height>120&&Math.abs(w.height-w.width*b.height/b.width)<1&&getComputedStyle(x).stroke==='none'
    }))
    if(!live){
     await fs.promises.mkdir('atlas36/taimyr38',{recursive:true})
     await svg.screenshot({path:'atlas36/taimyr38/fe-'+title+'.png',timeout:30000})
    }
   }
   await chart('districts')
   await go('disc/sites/DM-4520003082')
   await go('far/districts/DM-4520003082')
   for(const [tab,n]of Object.entries(sizes)){
    await go('far/'+tab)
    assert.equal(await sel.locator('option').count(),n)
    if(tab==='groups'){await read(/2,35 wt%/);await chart(tab);await q('fePrev').click();await read(/4,65 wt%/)}
    if(tab==='growth'){await chart(tab);await sel.selectOption('G9');await read(/Quartz/)}
    if(tab==='survey'){await sel.selectOption('FEP-0013');await read(/Outside the nominal/);await read(/Tulameen/)}
    if(tab==='held')await read(/Off map/)
    if(tab==='bulk')await read(/Kekura/)
    if(tab==='kekura'){await sel.selectOption('Kek2');await read(/0.3 g\/kg water/)}
    await fit(tab)
   }
   console.log('Phone charts and all seven register views passed')
   await p.setViewportSize({width:1300,height:841})
   await hash('northpacific')
   const n=q('mineTotal')
   await n.waitFor()
   const count=async v=>assert.equal(+(await n.innerText()).split(' ')[0].replace(/\D/g,''),v)
   await count(1200)
   await q('mineKind').selectOption('dFEP');await count(158)
   await q('mineRegion').selectOption('@CA');await count(32)
   await q('mineKind').selectOption('dFEL');await count(224)
   await q('mineRegion').selectOption('@US');await count(237)
   await q('mineRegion').selectOption('@RU');await count(581)
   await q('mineKind').selectOption('dFEP');await count(83)
   await q('mineQuery').fill('Taigonoss')
   await count(1)
   await p.locator('#mineList button').first().click()
   const card=q('record')
   await card.locator('[data-sh="far/survey/FEP-0099"]').click()
   await read(/Taigonoss/);await fit('returned map')
   await go('map/FEP-0099');await card.locator('[data-sh="far/survey/FEP-0099"]').waitFor()
   await hash('mine/DM-4520003082')
   await card.locator('[data-sh="far/districts/DM-4520003082"]').click()
   await read(/538\.6 km/)
   await hash('mine/FEL-1057')
   await card.locator('[data-sh="far/survey/FEL-1057"]').click()
   await go('far/groups')
   await read(/3006-2/)
   assert.deepEqual(errors,[])
   console.log('Map, country filters, placers, lodes, archive and fluid routes passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
