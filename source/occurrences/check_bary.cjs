// node check_bary.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Bary'),nodes={},$=k=>nodes[k]??={}
const view=vm.runInNewContext(fs.readFileSync('bary.js','utf8')+'\n;baryView',{baryData:d,$,esc:String,link:(u,l)=>l+' '+u})
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('byRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/bary/'+k))
 return html
}

let count=0
for(const k of ['mines','samples','spectra','optical','profiles','fluids','pairs','growth','checks'])for(const t of d[k]){
 const body=path(k+'/'+t.key)
 count++
 for(const [,tab,id]of body.matchAll(/bary\/([a-z]+)\/([A-Za-z0-9-]+)/g))assert(d[tab].some(v=>v.key===id),tab+'/'+id)
}
assert.equal(count,102)
assert.match(path('mines/B1'),/216.19 km.*MA015GEM.*MA021GEM/)
assert(d.aliases.every(t=>t.position==='populated place'))
assert.equal(d.mines.filter(t=>t.drawing).length,9)
assert(!d.mines.some(t=>t.lat||t.lon||t.site))
assert(d.checks.every(t=>+t.ratio>=2.43&&+t.ratio<=3.25))
assert.equal(d.pairs.filter(t=>!t.CH4_percent_estimate).length,4)
assert.equal(d.profiles.filter(t=>t.separation!=='Overlap').length,8)
assert.match(path('spectra/F14'),/A23a.*Ambodibakoly/)
assert.match(path('fluids/MS1-L'),/7 to 10.*6.3 to 8.8/)
assert.match(path('fluids/Akly2-L'),/Single phase/)
assert.match(path('fluids/MABe-L'),/Analogy/)
assert.match(path('fluids/MGBe-L'),/77 to 311/)
assert.match(path('fluids/MAC5-LC'),/0.02 to 0.44.*0.01 to 0.45/)
assert.match(path('fluids/Akly2-P'),/-56.9 to -56.2/)
assert.match(path('pairs/T8'),/-65.4.*-2.8.*Incompatible/)
assert.match(path('samples/B14'),/No matching number/)
console.log('Passed '+count+' district views, links, map holds, phase and chemistry checks')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('byRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="bary/'+k+'"]').first().click()
   const fit=async k=>assert(await q('byPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#byPanel svg').first().screenshot({path:'atlas36/bary57/by-'+k+'.png'})}

   await page.goto(base+'#registers/bary/mines/A2',{timeout:145000})
   await q('byPick').waitFor({timeout:125000})
   const open=async(k)=>{await hash('registers/bary/'+k);await page.waitForFunction(v=>document.querySelector('#byPick')?.value===v,k.split('/')[1])}
   await read(/Ambodibonary/);await fit('plan');await snap('plan')
   await page.locator('#byRead svg a[aria-label="Ambodibakoly"] text').first().click()
   await q('byRead').getByText(/The large star/).waitFor()
   await fit('conflict')
   await go('samples');await read(/A21/);await fit('plan A');await snap('sketch')
   await q('byFind').fill('B14');await read(/high lens/);await snap('face')
   await q('byFind').fill('emptyMarker');assert.equal(await q('byRead').innerText(),'')
   await go('spectra');await read(/A23a/);await fit('slide')
   await go('fluids');await read(/77 to 311/);await fit('fluid');await snap('fluid')
   await open('fluids/MS1-L');await read(/6.3 to 8.8/)
   await go('pairs');await read(/7%/);await fit('pair');await snap('pair')
   await go('profiles');await read(/Emerald crystal/);await fit('emerald');await snap('emerald')
   await go('growth');await read(/Pegmatite/);await fit('growth')
   await go('optical');await read(/Negative crystal/);await fit('plate')
   await go('checks');await read(/Great-circle/i);await fit('scale');await snap('scale')
   await page.setViewportSize({width:1350,height:845})
   await hash('mine/KIG-KIAN')
   await q('record').locator('[data-sh="bary/mines/A2"]').click()
   await read(/Ambodibonary/);await fit('district')
   await open('pairs/T8');await read(/Incompatible/)
   await open('mines/B1');await read(/216.19 km/)
   await page.locator('#byRead a[href="#registers/kian/sites/MA015GEM"]').click()
   await q('kiRead').getByText(/216.19 km/).waitFor()
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
