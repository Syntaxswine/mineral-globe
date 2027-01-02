// node check_nile.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Nile'),nodes={},$=k=>nodes[k]??={}
const {D,view,L}=vm.runInNewContext(['nile','qadisha','ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({L:nileLayer,D:discLayer,view:nileView})',{nileData:d,qadishaData:load("Qadisha"),ishData:load("Ish"),xyz:p=>[p[0],p[1],1],aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)

for(const [k,n]of Object.entries({'':24759,dISmap:96,dLBzone:58,dLBcave:1,dNIall:48998,dNIoutside:16674,dNIq:1669,dNIab:1269,dNIore:878,dNIu:440,dNIw:19,dNIk:56})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
 if(k.startsWith('dNI')){
  const visible=new Set(rows.filter(r=>D.passes(r[7],k)).map(r=>'@'+D.get(r[7]).code))
  assert.deepEqual(L.countries(k).slice(1).map(v=>v[0]).sort().join(),[...visible].sort().join())
 }
}
for(const t of [...d.names,...d.marks,...d.stations]){
 if(!t.site){assert(!D.mapped('NIL-'+t.key));continue}
 assert.match(D.card(t.site),/nile\//)
 assert(D.words(t.site).includes(t.site))
 assert(!D.passes(t.site,''))
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('niRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/nile/'+k))
 return html
}

let count=0
const route=new RegExp('^#mine'+fs.readFileSync('mines.js','utf8').split('const id=/^#mine')[1].split('/.exec')[0])
for(const t of [...d.names,...d.marks,...d.stations])if(t.site)assert(route.test('#mine/'+t.site),t.site)
for(const k of ['countries','places','samples','fluids','marks','areas','stations','summary','growth','historic','groups','names']){
 const list=k==='names'?d.names.filter((t,i)=>i%307===0||t.hold):d[k]
 for(const t of list){
  const body=path(k+'/'+t.key)
  count++
  for(const [,tab,id]of body.matchAll(/nile\/([a-z]+)\/([A-Za-z0-9_-]+)/g)){
   if(tab==='names'&&id.length===2)assert(d.areasByCode.has(id))
   else if(tab==='names')assert(d.index.has(id))
   else assert(d[tab].some(v=>v.key===id),tab+'/'+id)
  }
 }
}
assert.equal(d.names.length,49285)
assert.equal(d.names.filter(v=>v.hold).length,287)
assert.equal(d.countries.filter(t=>t.hits==='0').length,100)
assert.match(path('countries/SS'),/No matching.*Six gold areas/)
assert.match(path('marks/U098'),/Wolfram.*4.59 km/)
assert.match(path('stations/K45'),/Held.*Conflicting.*B-14/)
assert.match(path('stations/K46'),/334.53 m.*A-11/)
assert.match(path('fluids/V2-18'),/IMb22IC021.*T18.*20.*tiny solid/)
assert.match(path('fluids/V3-11'),/different cores.*ratios/)
assert.match(path('fluids/V2-21'),/threshold cannot/)
assert.match(path('summary/Ca'),/29 quantified/)
assert.match(path('groups/V3C3'),/IMb22IC006.*IMa22IC006.*disagree/)
assert.match(path('growth/P4'),/cuts the porphyroblasts/)
assert.match(path('historic/W1a'),/only Nyakabingo/)
console.log('All 49,494 mapped cards and routes, 291 holds and '+count+' register views checked')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('niRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="nile/'+k+'"]').first().click()
   const fit=async k=>assert(await q('niPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#niPanel svg').first().screenshot({path:'atlas36/nile59/ni-'+k+'.png'})}

   await page.goto(base+'#registers/nile/countries/ZW',{timeout:145000})
   await q('niPick').waitFor({timeout:125000})
   const open=async(k)=>{await hash('registers/nile/'+k);await page.waitForFunction(v=>document.querySelector('#niPick')?.value===v,k.split('/')[1])}
   await read(/Zimbabwe/);await fit('coverage');await snap('coverage')
   await q('niRead').locator('a[href="#registers/nile/names/ZW"]').click()
   await q('niRead').getByText('Zonkosi',{exact:true}).first().waitFor()
   await fit('scoped')
   await go('places');await read(/abandoned settlement/);await fit('places')
   await go('marks');await read(/4.59 km/);await fit('marks');await snap('map')
   await q('niRead').locator('svg a[aria-label="U023"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='U023')
   await go('stations');await read(/A-11/);await fit('station')
   await open('stations/K45');await read(/Conflicting/)
   await go('areas');await read(/Anakanak/)
   await go('fluids');await read(/tiny solid/);await fit('V2')
   await open('fluids/V3-11');await read(/different cores/);await fit('V3')
   await go('samples');await read(/Sondage S3/)
   await go('groups');await read(/disagree/);await fit('groups')
   await go('summary');await read(/29 quantified/);await fit('summary');await snap('summary')
   await go('growth');await read(/porphyroblast/);await fit('growth');await snap('growth')
   await go('historic');await read(/Nyakabingo/);await fit('historic')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('worldmines');await count(48998)
   await q('mineRegion').selectOption('@ZW');await count(1424)
   for(const [k,n,site,target,re] of [
    ['worldgaps',16674,'NIL-N231089','names/N231089',/Kirwa/],
    ['worldores',878,'NIL-N1455772','names/N1455772',/Iron/],
    ['worldquarries',1669,'NIL-N1128281','names/N1128281',/quarry/],
    ['worldabandoned',1269,'NIL-N1141928','names/N1141928',/abandoned/],
    ['ugminerals',440,'NIL-U137','marks/U137',/Copper/],
    ['ugwolfram',19,'NIL-U098','marks/U098',/Wolfram/],
    ['kapoeta',56,'NIL-K46','stations/K46',/A-11/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="nile/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="nile/'+target+'"]').click()
    await read(re)
   }
   await q('niRead').getByText(/Nanakanak/).first().click()
   await q('record').getByText(/Nanakanak/).first().waitFor()
   await hash('vohy');await count(3701)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
