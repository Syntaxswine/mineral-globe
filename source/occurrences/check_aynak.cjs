// node check_aynak.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Aynak'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:aynakView})',{aynakData:d,taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)


for(const [k,n]of Object.entries({'':24759,dTGindex:428,dAYfield:4,dKHarea:164,dTGadit:3})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
}
for(const t of d.positions)if(t.site){
 assert.match(D.card(t.site),/aynak\//)
 assert(D.words(t.site).includes('Afghanistan'))
 assert(!D.passes(t.site,''))
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('ayRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/aynak/'+k))
 return html
}


for(const k of ['positions','provinces','districts','facilities','growth','fluids','assays','cores'])for(const t of d[k])path(k+'/'+t.key)
assert.match(path('positions/J1'),/620 m/)
assert.match(path('positions/R137'),/30252 m/)
assert.match(path('facilities/11-17'),/disagree/)
assert.match(path('facilities/5-28'),/shared capacity/)
assert.match(path('facilities/5-07'),/gross weight/)
assert.match(path('fluids/F05'),/17.34498/)
assert.match(path('fluids/F12'),/threshold/i)
assert.match(path('fluids/F16'),/undetermined/i)
assert.match(path('growth/G08'),/↔/)
assert.match(path('growth/G09'),/→/)
assert.match(path('assays/M30'),/281-2-S1/)
assert.match(path('assays/M30'),/281-2-S2/)
assert.match(path('assays/M05'),/D-104-5/)
assert.match(path('assays/M02'),/0.001/)
console.log('Afghanistan · eight views, four field markers, no duplicate inventory points')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('ayRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="aynak/'+k+'"]').first().click()
   const fit=async k=>assert(await q('ayPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#ayPanel svg').first().screenshot({path:'atlas36/af53/ay-'+k+'.png'})}


   await page.goto(base+'#registers/aynak/facilities/5-25',{timeout:145000})
   await q('ayPick').waitFor({timeout:125000})
   await read(/Bakhud/);await fit('facility');await snap('bakhud')
   await q('ayFind').fill('11-17');await read(/disagree/);await fit('district clash');await snap('clash')
   await q('ayFind').fill('ZZZmissing');assert.equal(await q('ayRead').innerText(),'')
   await go('positions');await read(/30252 m/);await fit('Buzmal')
   await go('positions/B2');await read(/Pul-e-Hesar/);await fit('Baghlan')
   await go('provinces');await fit('province')
   await go('districts');await read(/Hesa-e-Awal/);await fit('district')
   await go('cores');await read(/282/);await fit('core')
   await go('fluids');await read(/17.34498/);await fit('salinity');await snap('salt')
   await go('fluids/F12');await read(/threshold/i)
   await go('assays');await read(/D-104-5/);await fit('digest')
   await go('assays/M30');await read(/281-2-S2/)
   await go('growth');await fit('growth')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}


   for(const [k,n,site,target,re] of [['ayfield',4,'AYF-J1','positions/J1',/620 m/],['ayfield',4,'AYF-S2','positions/S2',/Bagrami/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="aynak/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="aynak/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
