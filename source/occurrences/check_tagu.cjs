// node check_tagu.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Tagu'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:taguView})',{taguData:d,mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)

for(const [kind,n]of Object.entries({'':24759,dKHmine:1,dKHarea:164,dKHrock:116,dTHsurvey:1,dTGadit:3,dTGindex:428,dTGhot:23,dTGwork:91})){
 assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n,kind)
}
for(const t of [...d.atlas,...d.locations]){
 if(t.site){
  assert.match(D.card(t.site),/tagu\//)
  assert(D.words(t.site).includes('Myanmar'))
  assert(!D.passes(t.site,''))
 }else if(t.heading){
  assert(t.hold&&!t.lon&&!t.lat)
  assert(!D.mapped('TGB-'+t.key))
 }
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('tgRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/tagu/'+k))
 return html
}

for(const k of ['locations','regions','atlas','fluids','growth','agreements'])for(const t of d[k])path(k+'/'+t.key)
assert.match(path('atlas/193-1'),/0.5 W concentrate/)
assert.match(path('atlas/171-9'),/for gold/)
assert.match(path('atlas/172-14'),/quarrying/)
assert.match(path('agreements/41'),/MEAS NARITHY/)
assert.match(path('atlas/192-5'),/159 W/)
assert.match(path('locations/MAS'),/Phetchaburi/)
assert.match(path('locations/1'),/silicification/)
assert.match(path('agreements/41'),/Conditional fit/)
assert.match(path('agreements/31'),/4000/)
assert.match(path('agreements/19'),/Border/)
assert.match(path('fluids/GC'),/5.58927/)
assert.match(path('fluids/TE'),/basis unknown/)
assert.match(path('growth/G08'),/↔/)
assert.match(path('growth/G01'),/→/)
console.log('Tagu · six views, four filters and withheld records passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('tgRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="tagu/'+k+'"]').first().click()
   const fit=async k=>assert(await q('tgPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#tgPanel svg').first().screenshot({path:'atlas36/th49/tg-'+k+'.png'})}

   await page.goto(base+'#registers/tagu/locations/1',{timeout:145000})
   await q('tgPick').waitFor({timeout:125000})
   await read(/silicification/);await fit('adits');await snap('adits')
   await go('atlas/192-5');await read(/159 W/);await fit('atlas')
   await q('tgFind').fill('ZZZmissing');assert.equal(await q('tgRead').innerText(),'')
   await q('tgFind').fill('192-5');await read(/159 W/)
   await go('regions');await fit('areas')
   await go('agreements');await read(/Conditional fit/);await fit('ministry');await snap('khvav')
   await go('agreements/31');await read(/4000/);await fit('Bos');await snap('bos')
   await go('growth');await read(/Wolframite/);await fit('growth')
   await go('fluids');await go('fluids/GC');await read(/5.58927/);await fit('Carbonic');await snap('salt')
   await go('fluids/TE');await read(/basis unknown/);await fit('Cambodia')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}

   for(const [k,n,site,target,re] of [['tagu',3,'TGA-1','locations/1',/silicification/],['mmhot',23,'TGB-177-9','atlas/177-9',/Pai/],['mmwork',91,'TGB-192-5','atlas/192-5',/159 W/],['mmlist',428,'TGB-166-16','atlas/166-16',/Arsenic/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="tagu/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="tagu/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
