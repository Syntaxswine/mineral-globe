// node check_qadisha.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Qadisha'),nodes={},$=k=>nodes[k]??={}
const {D,view,L}=vm.runInNewContext(['qadisha','ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({L:qadishaLayer,D:discLayer,view:qadishaView})',{qadishaData:d,ishData:load("Ish"),xyz:p=>[p[0],p[1],1],aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)




for(const [k,n]of Object.entries({'':24759,dISmap:96,dLBzone:58,dLBcave:1})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
}
for(const t of [...d.zones,...d.cave]){
 assert.match(D.card(t.site),/qadisha\//)
 assert(D.words(t.site).includes('Lebanon'))
 assert(!D.passes(t.site,''))
}
let lines=0
const pen={save(){},restore(){},beginPath(){},moveTo(){},lineTo(x,y){assert(Number.isFinite(x+y));lines++},stroke(){}}
L.draw(rows.map((_,i)=>i),rows,pen,[1,0,0],[0,1,0],[0,0,1],0,0,1)
assert.equal(lines,d.zones.flatMap(t=>JSON.parse(t.shape)).reduce((s,r)=>s+r.length-1,0))
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('qdRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/qadisha/'+k))
 return html
}




let checked=0
for(const k of ['groups','parcels','zones','matches','facilities','fluids','means','calcite','breaks','dates'])for(const t of d[k]){
 checked++
 const s=path(k+'/'+t.key)
 for(const [,tab,id]of s.matchAll(/qadisha\/([a-z]+)\/([A-Za-z0-9-]+)/g))assert(d[tab].some(v=>v.key===id),tab+'/'+id)
}
assert.match(path('groups/414'),/398,386 m³ is counted once/)
assert.match(path('groups/903'),/Four parcel rows/)
assert.match(path('groups/1649'),/disagree/)
assert.match(path('matches/DRQ-5'),/1.64%/)
assert.match(path('fluids/BQ-2-d'),/cutoff/)
assert.match(path('means/unstarred'),/-42.57333/)
assert.equal(path('calcite/Q2-281').split('<polyline').length,4)
assert.match(path('dates/T16'),/different sample ID/)
assert.equal(checked,1119)
console.log('Lebanon ·',checked,'records · locality outlines, evidence views, links and gap checks passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('qdRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="qadisha/'+k+'"]').first().click()
   const fit=async k=>assert(await q('qdPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#qdPanel svg').first().screenshot({path:'atlas36/cross55/qd-'+k+'.png'})}




   await page.goto(base+'#registers/qadisha/groups/1450',{timeout:145000})
   await q('qdPick').waitFor({timeout:125000})
   await read(/Basfour/);await fit('survey')
   await q('qdFind').fill('Chekka');await read(/Chekka/)
   await q('qdFind').fill('ZZZmissing');assert.equal(await q('qdRead').innerText(),'')
   await go('parcels');await read(/Basfour/);await fit('lot')
   await go('zones');await read(/Bsaffour/);await fit('zone');await snap('zone')
   await go('matches');await read(/1.64%/);await fit('overlap')
   await go('facilities');await read(/Baabda/);await fit('facility')
   await go('fluids');await read(/cutoff/);await fit('extract');await snap('water')
   await go('means');await read(/-42.57333/);await fit('means')
   await go('calcite');await read(/VPDB/);await fit('carbonate');await snap('calcite')
   await go('breaks');await read(/7016/);await fit('gap')
   await go('dates');await read(/9431/);await fit('dates')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('mine/DRQ-5')
   await q('record').locator('[data-sh="qadisha/matches/DRQ-5"]').click()
   await read(/1.64%/)
   for(const [k,n,site,target,re] of [
    ['lbzones',58,'QDZ-004004048','zones/LBN-004-004-048',/Bsaffour/],
    ['qadisha',1,'QDZ-CAVE','fluids/BQ-2-d',/cutoff/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="qadisha/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="qadisha/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
