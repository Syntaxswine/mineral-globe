// node check_kian.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Kian'),nodes={},$=k=>nodes[k]??={}
const {D,view,L}=vm.runInNewContext(['kian','qadisha','ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({L:kianLayer,D:discLayer,view:kianView})',{kianData:d,qadishaData:load("Qadisha"),ishData:load("Ish"),xyz:p=>[p[0],p[1],1],aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)

for(const [k,n]of Object.entries({'':24759,dISmap:96,dLBzone:58,dLBcave:1,dKIall:943,dKIprod:480,dKIout:444,dKIruby:160,dKIsapp:171,dKIemer:74,dKIplace:1})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
 if(k.startsWith('dKI')){
  const visible=new Set(rows.filter(r=>D.passes(r[7],k)).map(r=>'@'+D.get(r[7]).code))
  assert.deepEqual(L.countries(k).slice(1).map(v=>v[0]).sort().join(),[...visible].sort().join())
 }
}
for(const t of d.sites){
 if(!t.site){assert(!D.mapped('KIG-'+t.key));continue}
 assert.match(D.card(t.site),/kian\//)
 assert(D.words(t.site).includes(t.country))
 assert(!D.passes(t.site,''))
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('kiRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/kian/'+k))
 return html
}

let countAll=0
for(const k of ['countries','sites','groups','deposits','facilities','growth','marks','bins','thermal','raman'])for(const t of d[k]){
 const body=path(k+'/'+t.key)
 countAll++
 for(const [,tab,id]of body.matchAll(/kian\/([a-z]+)\/([A-Za-z0-9-]+)/g))assert(d[tab].some(v=>v.key===id),tab+'/'+id)
}
assert.equal(countAll,2161)
assert.match(path('sites/MA010GEM'),/310.71 km/)
assert.match(path('sites/E187'),/missing in codebook/)
assert.match(path('sites/BR104GEM'),/without a confirmed/)
assert.match(path('groups/262'),/33 missing keys/)
assert.match(path('sites/BR069GEM'),/inferred tail/)
assert.match(path('groups/210'),/PP001GEM/)
assert.match(path('deposits/M05'),/62.48 km/)
assert.match(path('marks/B36'),/overlap/i)
assert.match(path('bins/10'),/totals 52/)
assert.match(path('raman/R2914'),/1284 cm/)
console.log('GEMDATA · '+countAll+' views, filters, holds and Kianjavato checks passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('kiRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="kian/'+k+'"]').first().click()
   const fit=async k=>assert(await q('kiPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#kiPanel svg').first().screenshot({path:'atlas36/strata56/ki-'+k+'.png'})}

   await page.goto(base+'#registers/kian/countries/MG',{timeout:145000})
   await q('kiPick').waitFor({timeout:125000})
   await read(/Madagascar/);await fit('country');await snap('country')
   await go('sites');await read(/310.71 km/);await fit('row')
   await q('kiFind').fill('CE052GEM');await read(/inferred tail/)
   await q('kiFind').fill('ZZZmissing');assert.equal(await q('kiRead').innerText(),'')
   await go('groups');await read(/Cameroon/);await fit('compact')
   await go('deposits');await read(/Andilamena/);await fit('deposit')
   await go('facilities');await read(/9 tonnes/);await fit('capacity')
   await go('growth');await read(/quartz/);await fit('growth')
   await go('marks');await read(/9.5 °C/);await fit('marks');await snap('marks')
   await go('bins');await read(/totals 52/);await fit('bars');await snap('bars')
   await go('thermal');await read(/ice melting/);await fit('thermal')
   await go('raman');await read(/2914/);await fit('gas')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('gems');await count(943)
   await q('mineRegion').selectOption('@MG')
   await count(56)
   for(const [k,n,site,target,re] of [
    ['gemmines',480,'KIG-MA001GEM','sites/MA001GEM',/Production reported/],
    ['gemgaps',444,'KIG-MA001GEM','sites/MA001GEM',/No core point/],
    ['gemruby',160,'KIG-AF001GEM','sites/AF001GEM',/Jagdalek/],
    ['gemsapphire',171,'KIG-AF001GEM','sites/AF001GEM',/Jagdalek/],
    ['gememerald',74,'KIG-AF003GEM','sites/AF003GEM',/Panjshir/],
    ['kian',1,'KIG-KIAN','marks/B32',/9.5 °C/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="kian/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="kian/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
