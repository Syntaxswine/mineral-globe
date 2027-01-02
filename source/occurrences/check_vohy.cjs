// node check_vohy.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Vohy'),nodes={},$=k=>nodes[k]??={}
const {D,view,L}=vm.runInNewContext(['vohy','qadisha','ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({L:vohyLayer,D:discLayer,view:vohyView})',{vohyData:d,qadishaData:load("Qadisha"),ishData:load("Ish"),xyz:p=>[p[0],p[1],1],aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)

for(const [k,n]of Object.entries({'':24759,dISmap:96,dLBzone:58,dLBcave:1,dVOall:3701,dVOd:1161,dVOx:1078,dVOp:2,dVOe:1023,dVOc:439})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
 if(k.startsWith('dVO')){
  const visible=new Set(rows.filter(r=>D.passes(r[7],k)).map(r=>'@'+D.get(r[7]).code))
  assert.deepEqual(L.countries(k).slice(1).map(v=>v[0]).sort().join(),[...visible].sort().join())
 }
}
for(const t of d.sites){
 if(!t.site){assert(!D.mapped('VOH-'+t.key));continue}
 assert.match(D.card(t.site),/vohy\//)
 assert(D.words(t.site).includes(t.source_country))
 assert(!D.passes(t.site,''))
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('voRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/vohy/'+k))
 return html
}

let count=0
for(const k of ['sites','countries','pairs','gas','census','growth'])for(const t of d[k]){
 const body=path(k+'/'+t.key)
 count++
 for(const [,tab,id]of body.matchAll(/vohy\/([a-z]+)\/([A-Za-z0-9-]+)/g))assert(d[tab].some(v=>v.key===id),tab+'/'+id)
}
assert.equal(count,4912)
const route=new RegExp('^#mine'+fs.readFileSync('mines.js','utf8').split('const id=/^#mine')[1].split('/.exec')[0])
for(const v of d.near)assert(route.test('#mine/'+v.record),v.record)
assert.match(path('sites/E0571'),/lacks a matching country code.*Somaliland/)
assert.equal(d.sites.filter(t=>t.hold).length,133)
assert.equal(d.pairs.filter(t=>+t.m>1000).length,38)
assert.equal(d.pairs.filter(t=>+t.longitude_reversal).length,3)
assert.equal(d.gas.filter(t=>t.spectrum).length,22)
assert.equal(d.cells.filter(t=>t.comparison==='Agree').length,83)
assert.equal(d.cells.filter(t=>!t.thesis&&t.paper==='nd').length,5)
assert.match(path('sites/CIx018'),/Held off.*ML.*Production/)
assert.match(path('sites/DZd034'),/Manono-Kitolo.*prefix disagrees/)
assert.match(path('sites/E0399'),/154 row 21/)
assert.match(path('pairs/MRd003'),/3057.95.*Reversing/)
assert.match(path('census/P5'),/Tete.*155.*61 \/ 94/)
assert.match(path('gas/EQ9-13'),/Quartz in 2009.*0,06.*se1531/)
assert.match(path('gas/S2-4'),/Blank.*nd.*se1540/)
assert.match(path('growth/G5'),/Green emerald rim.*Benato/)
console.log('Passed '+count+' survey and thesis views, links, layer filters and holds')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('voRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="vohy/'+k+'"]').first().click()
   const fit=async k=>assert(await q('voPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#voPanel svg').first().screenshot({path:'atlas36/vohy58/vo-'+k+'.png'})}

   await page.goto(base+'#registers/vohy/sites/MGd039',{timeout:145000})
   await q('voPick').waitFor({timeout:125000})
   const open=async(k)=>{await hash('registers/vohy/'+k);await page.waitForFunction(v=>document.querySelector('#voPick')?.value===v,k.split('/')[1])}
   await read(/Held off/);await fit('site')
   await go('pairs');await read(/3057.95/);await fit('pair')
   await open('pairs/MGd039');await read(/Quichanga/)
   await go('countries');await read(/Mozambique/);await fit('gaps');await snap('gaps')
   await go('census');await read(/Tete/);await fit('census')
   await go('gas');await read(/se1531/);await fit('gas');await snap('gas')
   await page.locator('#voRead svg a[aria-label="EQ9-14"]').click()
   await page.waitForFunction(()=>document.querySelector('#voPick')?.value==='EQ9-14')
   await open('gas/S2-4');await read(/Blank/);await fit('s2')
   await go('growth');await read(/Benato/);await fit('growth');await snap('growth')
   await go('sites');await q('voFind').fill('Sissingué');await read(/Production/)
   await q('voFind').fill('emptyMarker');assert.equal(await q('voRead').innerText(),'')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('vohy');await count(3701)
   await q('mineRegion').selectOption('@MZ')
   await count(65)
   for(const [k,n,site,target,re] of [
    ['afdeposits',1161,'VOH-DZd034','sites/DZd034',/prefix disagrees/],
    ['afprojects',1078,'VOH-CIx019','sites/CIx019',/Tongon/],
    ['afproduction',2,'VOH-ZAx074','sites/ZAx074',/Kroondal/],
    ['ofre',1023,'VOH-E0001','sites/E0001',/Affensou/],
    ['ofrc',439,'VOH-C010','sites/C010',/Kulam/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="vohy/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="vohy/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   for(const [k,id,n]of [['E0917','MEA-1394','Guleman'],['C029','WA-S0223658','Dalek'],['C026','TAS-3448','Guilfoyle'],['C044','GA-0-615','Greenbushes'],['C035','QLD-40320','PALMER RIVER']]){
    await open('sites/'+k)
    await page.locator('#voRead a[href="#mine/'+id+'"]').first().click()
    await q('record').getByText(n,{exact:false}).first().waitFor()
   }
   await q('library').evaluate(b=>b.click())
   await q('find').fill('Ianapera')
   const back=q('studyList').locator('a[href^="#registers/vohy/gas/"]')
   await back.first().waitFor()
   assert.equal(await back.count(),22)
   await q('studyList').locator('a[href="#registers/vohy/gas/EQ9-13"]').click()
   await q('voRead').getByText(/se1531/).waitFor()
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
