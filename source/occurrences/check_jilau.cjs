// node check_jilau.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Jilau'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['jilau','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:jilauView})',{jilauData:d,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dTJcentre:2,dTJmap:66,dTJmine:15,dTJquarry:51,dTJedit:7}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('tjRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/jilau/'+k))
 return html
}

for(const tab of ['centres','conflicts','areas','rights','yearbook','fluids','evidence']){
 for(const v of tab==='areas'?d.osm.filter(v=>v.change!=='Baseline'):d[tab])path(tab+'/'+v.key)
}
for(const v of rows.filter(r=>/^TJ[AO]-/.test(r[7]))){
 assert(D.words(v[7]).includes(v[7]))
 assert(D.card(v[7]).includes('data-sh="jilau/'))
}
assert.match(path('rights/P23-1'),/Impossible/)
assert.match(path('areas/W1592884434-2027'),/Afghanistan/)
assert.match(path('centres/TJA-1'),/5.661/)
assert.match(path('conflicts/10182194-Taror'),/75.7175/)
assert.match(path('fluids/F3a'),/Minimum/)
assert.match(path('evidence/P4'),/chalcopyrite III/)
assert.match(path('yearbook/TJK0074'),/brine 18/)
console.log('All Tajikistan evidence cards and map filters passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('tjRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="jilau/'+k+'"]').first().click()
   const fit=async k=>assert(await q('tjPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#tjPanel svg').first().screenshot({path:'atlas36/tj47/'+k+'.png'})}
   await page.goto(base+'#registers/jilau/centres/TJA-1',{timeout:145000})
   await q('tjPick').waitFor({timeout:125000})
   await read(/5.661/);await fit('Jilau');await snap('centres')
   await go('centres/TJA-2');await read(/arsenic/);await fit('Taror')
   await go('evidence/T3');await read(/sylvite/);await fit('evidence')
   await go('evidence/P1');await go('evidence/P4');await read(/chalcopyrite III/)
   await go('areas');await fit('areas');await snap('area')
   await q('tjFind').fill('W1592884434');await read(/Afghanistan/)
   await q('tjFind').fill('ZZZZZZ');assert.equal(await q('tjRead').innerText(),'')
   await go('rights');await fit('rights');await read(/0000117/)
   await q('tjFind').fill('P23-1');await read(/Impossible/)
   await go('yearbook');await fit('yearbook');await read(/TJK0033/)
   await q('tjFind').fill('TJK0074');await read(/brine 18/)
   await go('fluids');await fit('fluids');await read(/Minimum/);await snap('fluids')
   await go('fluids/F7');await read(/152.1/);await read(/7.4/)
   await go('conflicts');await fit('conflicts');await read(/79.7202/)
   console.log('Seven phone views passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['tjwork',2],['tjmine',15],['tjquarry',51],['tjedits',7],['tjareas',66]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('717888129');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="jilau/areas/W717888129-2027"]').click()
   await read(/Taror/)
   for(const [id,route,re]of [['TJA-1','centres/TJA-1',/Jilau/],['TJO-W218495148','areas/W218495148-2027',/W218495148/]]){
    await hash('mine/'+id)
    await q('record').locator('[data-sh="jilau/'+route+'"]').click()
    await read(re)
   }
   for(const [id,re]of [['10255568',/79.7202/],['NEU-656',/75.6615/],['NEU-655',/327.4109/],['10182194',/75.7175/]]){
    await hash('mine/'+id);await q('tjRead').filter({hasText:re}).waitFor({timeout:14000});await read(re)
   }
   await hash('phwork');await count(264)
   assert.deepEqual(errors,[])
   console.log('Map filters and redirects passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
