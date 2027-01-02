// node check_ish.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Ish'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:ishView})',{ishData:d,aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)



for(const [k,n]of Object.entries({'':24759,dTGindex:428,dAYfield:4,dISmap:96,dISadit:7,dISgaz:10,dISgem:1})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
}
for(const t of [...d.openings,...d.gazetteer,...d.kamar])if(t.site){
 assert.match(D.card(t.site),/ish\//)
 assert(D.words(t.site).includes('Afghanistan'))
 assert(!D.passes(t.site,''))
}
assert(!rows.find(r=>r[7]==='ISH-GL32'))
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('isRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/ish/'+k))
 return html
}



for(const k of ['openings','sections','positions','gazetteer','kamar','observations','host'])for(const t of d[k])path(k+'/'+t.key)
assert.match(path('openings/KP03'),/133.48 m/)
assert.match(path('openings/KP13'),/No mapped polygon/)
assert.match(path('openings/GP02'),/production adits/)
assert.match(path('openings/GP04'),/Do not assign/)
assert.match(path('sections/53-02'),/126–128/)
assert.match(path('sections/47-07'),/9.51/)
assert.match(path('sections/46-10'),/2.25/)
assert.match(path('positions/test'),/1876.7 m/)
assert.match(path('host/Ca-5'),/1544–208/)
assert.match(path('observations/F4'),/No diagnostic/)
console.log('Afghanistan · survey and laboratory views passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('isRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="ish/'+k+'"]').first().click()
   const fit=async k=>assert(await q('isPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#isPanel svg').first().screenshot({path:'atlas36/north54/is-'+k+'.png'})}



   await page.goto(base+'#registers/ish/openings/KP03',{timeout:145000})
   await q('isPick').waitFor({timeout:125000})
   await read(/133.48 m/);await fit('plan');await snap('plan')
   await q('isFind').fill('KP02');await read(/Western pit/);await fit('pit')
   await q('isFind').fill('ZZZmissing');assert.equal(await q('isRead').innerText(),'')
   await go('sections');await read(/23 m/);await fit('sections')
   await go('sections/53-02');await read(/126–128/);await snap('column')
   await go('positions');await read(/112197.7/);await fit('latitude')
   await go('gazetteer');await read(/Eshposhteh/);await fit('mine')
   await go('kamar');await read(/Kamar Safid/);await fit('study')
   await go('observations/F4');await read(/No diagnostic/);await fit('halite')
   await go('host');await read(/1544–208/);await fit('chemistry')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}



   await hash('mine/AFG-248')
   await q('record').getByText(/112 km offset/).waitFor()
   for(const [k,n,site,target,re] of [
    ['afcoal',96,'ISH-KP03','openings/KP03',/133.48/],
    ['afadits',7,'ISH-GP02','openings/GP02',/production adits/],
    ['afnames',10,'ISH-N1142450','gazetteer/1142450',/Eshposhteh/],
    ['afemerald',1,'ISH-KS','kamar/KS',/Kamar Safid/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="ish/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="ish/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
