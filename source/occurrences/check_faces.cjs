// node check_faces.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const facesData=load('Faces'),nodes={},$=k=>nodes[k]??={}
const {D,F,view}=vm.runInNewContext(['faces','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,F:facesLayer,view:facesView})',{facesData,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const by=F.prepare(),rows=[]
D.add(rows)
assert.equal(by.size,10128)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dBRall:3947,dBRtitle:96,dBRopen:2402,dBRgap:2498,dBRreview:513,dBRsheet:17})){
 const found=rows.filter(r=>D.passes(r[7],kind))
 assert.equal(found.length,n)
}
for(const [id,t]of by){
 assert.equal(D.mapped(id),!t.hold)
 assert.equal(t.photos.length,+t.photo_count)
 if(!t.hold){
  assert(t.lon<-33&&t.lon>-75&&t.lat>-34&&t.lat<6)
  assert(D.card(id).includes('faces/stations/'+id))
  assert(D.words(id).includes(id))
  assert.equal(!t.near,D.passes(id,'dBRgap'))
  assert.equal(t.code,'BR')
  assert(!D.passes(id,'dUYall')&&!D.passes(id,'dFE'))
 }
}
assert.equal(by.get('AFB-459495').occurrence,'70382 70383')
assert.equal(by.get('AFB-507107').core,'SGB-74952')
assert.equal(by.get('AFB-305603').hold,'Municipality check')
assert.equal(by.get('AFB-313895').photos.length,2)
assert.equal(facesData.fractions.filter(t=>+t.half_rounding).length,3)
assert.equal(facesData.fractions.filter(t=>+t.formula_rounding).length,17)
for(const t of facesData.fractions){
 const f=q=>100*58.44*t.salt/(18.01528*t.water*q+58.44*t.salt)
 assert(Math.abs(f(1)-t.formula)<.000006&&Math.abs(f(2)-t.half)<.000006)
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('fbRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/faces/'+k))
 return html
}
for(const tab of ['growth','coverage','sheet'])for(const r of facesData[tab])path(tab+'/'+r.key)
for(const t of facesData.rocks)if(t.row==='1')path('rocks/'+t.lab)
for(const v of [...facesData.capao,...facesData.AP50])for(const tab of ['fluids','test'])path(tab+'/'+v.key)
for(const k of ['AFB-313895','AFB-507107','AFB-459495','AFB-305603'])path('stations/'+k)
assert.match(path('boundary/MM-0127'),/26 m.*28 m/)
assert.match(path('boundary/MM-0122'),/69.8/)
assert.match(path('sheet/MM-0127'),/Billig.*Conflict/)
assert.match(path('rocks/JCC-805'),/32 · Ni.*33 · Ni/)
assert.match(path('test/CL-2c'),/Impossible fraction/)
assert.match(path('test/AP50-1'),/14.867.*8.030/)
assert.match(path('review/70383'),/459495/)
console.log('Brazil · positions, field links, tables, 27 salt checks and exclusions passed')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
  const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
  try{
   const page=await browser.newPage({viewport:{width:380,height:844},reducedMotion:'reduce'})
   const errors=[],live=process.argv[3]
   page.on('pageerror',e=>{console.error(e.message);errors.push(e.message)})
   if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
   else await page.context().setOffline(true)
   const base=live||pathToFileURL('../../index.html').href
   page.setDefaultTimeout(55000)
   const hash=k=>page.evaluate(v=>location.hash=v,k)
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('fbRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="faces/'+k+'"]').first().click()
   const fit=async k=>assert(await q('fbPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#fbPanel svg').first().screenshot({path:'atlas36/face43/'+k+'.png'})}
   await page.goto(base+'#registers/faces/sheet/MM-0127',{timeout:145000})
   await q('fbPick').waitFor({timeout:125000})
   await read(/Billig/);await read(/Conflict/);await fit('sheet');await snap('map')
   await go('boundary/MM-0127');await fit('boundary');await read(/26 m.*28 m/);await snap('titles')
   await go('stations/AFB-313895')
   await read(/25485, 25486/);await fit('station')
   await q('fbFind').fill('AFB-459495')
   await read(/Xaraés/);await read(/70383/)
   await q('fbFind').fill('AFB-305603');await read(/Municipality check/)
   await q('fbFind').fill('ZZZZZZ');assert.equal(await q('fbRead').innerText(),'')
   await go('review');await fit('review');await q('fbFind').fill('57160');await read(/Redentora|Municipality/)
   await go('coverage');await fit('coverage');await q('fbPick').selectOption('AC');await read(/On this layer\s+4/)
   await go('rocks');await fit('rocks');await read(/32 · Ni[\s\S]*33 · Ni/)
   await go('sheet/MM-0100');await read(/MM-0100/)
   await go('fluids');await fit('fluids');await read(/185 m/)
   await go('test/AP50-1');await fit('test');await read(/14.867/);await snap('test')
   await q('fbPick').selectOption('CL-2c');await read(/Impossible fraction/)
   await go('growth');await fit('growth');await read(/Billig/)
   console.log('All nine mobile sections and crosslinks passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['brfaces',3947],['brgaps',2498],['brtitles',96],['bropen',2402],['brreview',513],['brsheet',17]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('Billig');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="faces/sheet/MM-0127"]').click()
   await read(/Billig/)
   await hash('mine/AFB-308844')
   await q('record').locator('[data-sh="faces/stations/AFB-308844"]').click()
   await read(/Clay extraction/);await read(/Rio Branco/)
   await hash('geodes');await count(17)
   assert.deepEqual(errors,[])
   console.log('Globe filters, Billig, Acre and geodes passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
