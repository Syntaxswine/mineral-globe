// node check_lampang.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Lampang'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['lampang','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:lampangView})',{lampangData:d,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dTHmap:360,dTHmine:2,dTHquarry:358,dTHgoods:15,dTHedge:5}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('thRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/lampang/'+k))
 return html
}

for(const tab of ['areas','positions','ledger','directory','facilities','fluids','growth','isotopes']){
 for(const v of tab==='areas'?d.osm:d[tab])path(tab+'/'+v.key)
}
for(const v of rows.filter(r=>/^LPT-/.test(r[7]))){
 assert(D.words(v[7]).includes(v[7]))
 assert(D.card(v[7]).includes('data-sh="lampang/'))
}
assert.equal(d.ledger.filter(t=>t.reported&&+t.interiors===0).length,11)
assert.equal(d.positions.filter(t=>t.decision==='Disputed').length,5)
assert.equal(d.osm.filter(t=>!t.site).length,8)
assert.match(path('positions/ASI-1408'),/379.5/)
assert.match(path('areas/W475846688'),/30160\/16062/)
assert.match(path('areas/W413654028'),/Myanmar/)
assert.match(path('growth/IV'),/precede/)
assert.match(path('fluids/IA'),/One fewer salinity/)
assert.match(path('fluids/IA'),/n = 34/)
assert.match(path('fluids/IA'),/n = 33/)
assert.match(path('directory/D068-12'),/2\/2559/)
assert.match(path('fluids/IB'),/3.064/)
assert.match(path('isotopes/D3'),/-8.3/)
assert.match(path('directory/C068-2'),/1\/2537/)
assert.match(path('facilities/THA0043'),/Silver/)
console.log('All eight Thai registers and map filters passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('thRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="lampang/'+k+'"]').first().click()
   const fit=async k=>assert(await q('thPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#thPanel svg').first().screenshot({path:'atlas36/th48/'+k+'.png'})}
   await page.goto(base+'#registers/lampang/areas/W1525860894',{timeout:145000})
   await q('thPick').waitFor({timeout:125000})
   await read(/379.5/);await fit('Chatree');await snap('chat')
   await go('ledger/THA-054');await read(/Gypsum/i);await fit('Phichit')
   await go('positions');await read(/Chon Buri/);await fit('Audit')
   await go('directory');await read(/30160/);await fit('Silachai')
   await go('areas/W475846688');await read(/W991120876/);await fit('Areas');await snap('ban')
   await q('thFind').fill('W413654028');await read(/Myanmar/)
   await q('thFind').fill('ZZZZZZ');assert.equal(await q('thRead').innerText(),'')
   await go('facilities');await fit('USGS');await read(/THA0175/)
   await go('fluids');await fit('Fluids');await read(/9.340/);await snap('fluids')
   if(!live)await page.locator('#thPanel svg').last().screenshot({path:'atlas36/th48/bins.png'})
   await go('fluids/II');await read(/clathrate/);await read(/58.3/)
   await go('growth/III');await read(/electrum/);await fit('Growth')
   await go('isotopes/D1');await read(/-7.5/);await fit('Isotopes')
   console.log('All eight phone views passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['thmine',2],['thquarry',358],['thgoods',15],['thedge',5],['thareas',360]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('W475846688');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="lampang/areas/W475846688"]').click()
   await read(/30160/)
   await hash('mine/LPT-W1525860894')
   await q('record').locator('[data-sh="lampang/areas/W1525860894"]').click()
   await read(/11.85/)
   for(const t of d.positions.filter(t=>t.decision==='Disputed')){
    await hash('mine/'+t.key)
    await q('thRead').filter({hasText:t.key}).waitFor({timeout:14000})
    await read(/Position disputed/)
   }
   await hash('mine/NEU-655');await q('tjRead').filter({hasText:/327.4109/}).waitFor({timeout:14000})
   await hash('tjareas');await count(66)
   await hash('phwork');await count(264)
   assert.deepEqual(errors,[])
   console.log('Map filters and redirects passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
