// node check_ranong.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Ranong'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['ranong','lampang','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:ranongView})',{ranongData:d,lampangData:load("Lampang"),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dTHplan:3,dTHmap:360,dTHmine:2,dTHquarry:358,dTHgoods:15,dTHedge:5}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('rnRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/ranong/'+k))
 return html
}

const lp=load('Lampang')
for(const tab of ['plans','provinces','rights','history','inclusions','growth']){
 for(const v of tab==='provinces'?lp.ledger:d[tab])path(tab+'/'+v.key)
}
for(const v of rows.filter(r=>/^RAN-/.test(r[7]))){
 assert(D.words(v[7]).includes(v[7]))
 assert(D.card(v[7]).includes('data-sh="ranong/'))
}
assert.equal(d.rights.length,3578)
assert.equal(new Set(d.history.map(t=>t.group)).size,1364)
assert.notEqual(d.history[738].group,d.history[739].group)
assert(!d.history.some(t=>t.permit==='20147/13813'))
assert.equal(d.history.filter(t=>t.review).length,14)
assert.match(path('plans/25361'),/104,348/)
assert.match(path('plans/25352'),/No map point/)
assert.match(path('history/H696'),/Printed once/)
assert.match(path('rights/F2875'),/renewal/)
assert.match(path('rights/F1936'),/230/)
assert.match(path('inclusions/T12-51'),/solid-bearing/i)
assert.match(path('inclusions/T9-4'),/Blank Tm/)
assert.match(path('growth/A4'),/barite/i)
console.log('All Thai plan, right, history, growth and inclusion records passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('rnRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="ranong/'+k+'"]').first().click()
   const fit=async k=>assert(await q('rnPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#rnPanel svg').first().screenshot({path:'atlas36/th49/'+k+'.png'})}
   await page.goto(base+'#registers/ranong/plans/25361',{timeout:145000})
   await q('rnPick').waitFor({timeout:125000})
   await read(/104,348/);await fit('Application');await snap('application')
   await go('plans/25352');await read(/No map point/)
   await go('rights/F1933');await read(/25352\/16599/);await fit('Grant')
   await q('rnFind').fill('30160/16062');await read(/Silachai/)
   await q('rnFind').fill('ZZZ');assert.equal(await q('rnRead').innerText(),'')
   await go('provinces');await fit('Province');await read(/55 rights/)
   await go('history');await fit('Old listing');await read(/Thai Dong/)
   await go('rights/F2228');await read(/Akara Resources/)
   await go('inclusions/T9-1');await read(/secondary/i);await fit('Inclusion');await snap('gold')
   await go('growth/Q4');await read(/comb texture/);await fit('Growth')
   await go('inclusions');await go('inclusions/T12-1');await fit('N');await snap('copper')
   await q('rnFind').fill('T12-51');await read(/43.9/);await read(/No ice conversion/)
   console.log('All six phone views passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('thplans');await count(3)
   await q('mineQuery').fill('25359');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="ranong/plans/25359"]').click()
   await read(/25359\/16602/)
   await hash('mine/RAN-25342')
   await q('record').locator('[data-sh="ranong/plans/25342"]').click()
   await read(/25342\/16601/)
   await hash('thareas');await count(360)
   await hash('mine/ASI-1408');await q('thRead').filter({hasText:/379.5/}).waitFor()
   await go('inclusions/T9-1');await read(/Hbx-2IV/)
   await hash('phwork');await count(264)
   assert.deepEqual(errors,[])
   console.log('Map filters and redirects passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
