// node check_bellevue.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Bellevue'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['bellevue','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:bellevueView})',{bellevueData:d,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dZAland:44,dZAold:4}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('bvRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/bellevue/'+k))
 return html
}
for(const t of d.tests){
 path('leads/'+t.key)
 assert.equal(D.mapped('BVP-'+t.key),!!t.site)
 if(t.site){
  assert(t.lon>16&&t.lon<33&&t.lat>-35&&t.lat<-22)
  assert.equal(D.get(t.site).code,'ZA')
  assert(D.words(t.site).includes(t.code))
  assert(D.card(t.site).includes('bellevue/land/'+t.key))
  assert(!D.passes(t.site,'dBRall')&&!D.passes(t.site,'dFE'))
  assert.match(path('land/'+t.key),/<svg/)
 }
}
for(const tab of ['growth','thermal','sheet','gas'])for(const t of d[tab])path(tab+'/'+t.key)
for(const k of [...d.depths,'106.20','1045.60','417.70'])path('core/'+k.replace('.','-'))
assert.match(path('land/11879-1-1'),/TW-50077.*78.56683/)
assert.match(path('land/11879-1-2'),/TW-50077.*21.40436/)
assert.match(path('thermal/T8'),/-2.9 °C.*-19 °C/)
assert.match(path('thermal/T117'),/-7 °C.*-14.9 °C/)
assert.match(path('sheet/W16'),/22.91/)
assert.match(path('gas/G14'),/0.82/)
assert.match(path('gas/G97'),/0.9967/)
assert.match(path('core/106-20'),/Unlisted depth/)
assert.match(path('growth/E2'),/Quartz → Amphibole/)
console.log('BV-1, 876 tests, 44 mapped portions and held keys verified')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('bvRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="bellevue/'+k+'"]').first().click()
   const fit=async k=>assert(await q('bvPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#bvPanel svg').first().screenshot({path:'atlas36/bv44/'+k+'.png'})}
   await page.goto(base+'#registers/bellevue/land/11879-1-1',{timeout:145000})
   await q('bvPick').waitFor({timeout:125000})
   await read(/RIETVLEI QUARRY/);await read(/78.56683/);await fit('land');await snap('pair')
   await go('land/11879-1-2');await read(/21.40436/)
   await go('leads');await fit('leads');await read(/0000/)
   await q('bvFind').fill('14098-1-1');await read(/MAJENG/)
   await q('bvFind').fill('ZZZZZZ');assert.equal(await q('bvRead').innerText(),'')
   await go('core');await fit('core');await read(/555.8/);await snap('depth')
   await go('thermal/T8');await fit('thermal');await read(/-2.9 °C/);await snap('salt')
   await go('sheet/W1');await fit('sheet');await read(/598/)
   await go('sheet');await read(/22.91/)
   await go('gas');await fit('gas');await read(/0.82/)
   await go('gas/G97');await read(/0.9967/)
   await go('growth');await fit('growth');await read(/Quartz → Amphibole/)
   console.log('All seven mobile sections and crosslinks passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['zakeys',4],['zaportions',44]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('Rietvlei');await count(4) // two more parcels on a farm of this name
   await q('mineQuery').fill('11879');await count(2)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh^="bellevue/land/"]').click()
   await read(/RIETVLEI QUARRY/)
   await hash('mine/BVP-14098-1-1')
   await q('record').locator('[data-sh="bellevue/land/14098-1-1"]').click()
   await read(/MAJENG/)
   await hash('brfaces');await count(3947)
   assert.deepEqual(errors,[])
   console.log('Globe filters, quarry links and Brazil passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
