// node check_parts.cjs [https://syntaxswine.github.io/mineral-globe/]
// Test over HTTPS (intercepted fixture or Pages) and reopen the actual browser download offline.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {chromium}=require('playwright')
const {hash}=require('./atlas_parts.cjs')
const dir=path.resolve(__dirname,'../..'),manifest=JSON.parse(fs.readFileSync(path.join(dir,'provenance.json')))
const live=process.argv[2],base=live||'https://globe.test/'
const names=manifest.mine_parts.map(p=>p.file)
;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const page=await browser.newPage({viewport:{width:1320,height:880}})
  const errors=[],requests=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(90000)
  let damage=false
  if(!live)await page.route('https://globe.test/**',async route=>{
   const name=new URL(route.request().url()).pathname.slice(1)||'index.html'
   if(!['index.html','offline.html','provenance.json',...names].includes(name))return route.abort()
   if(damage&&name===names[1])return route.fulfill({status:200,body:'unexpected stale part'})
   return route.fulfill({path:path.join(dir,name)})
  })
  page.on('request',r=>{
   const f=new URL(r.url()).pathname.split('/').pop()
   if(names.includes(f))requests.push(f)
  })
  await page.goto(base)
  await page.locator('#loading').waitFor({state:'hidden'})
  await page.locator('#offlineGlobe a').waitFor({state:'attached'})
  assert.equal(requests.length,0,'Initial view fetched a mine part')
  const go=fragment=>page.evaluate(f=>location.hash=f,fragment)
  const check=async text=>page.locator('#record').getByText(text).first().waitFor({state:'attached'})
  if(!live){
   damage=true
   await page.locator('#mineBrowse').click()
   await page.locator('#mineNote').filter({hasText:/differs from this edition/}).waitFor({timeout:18000})
   assert.equal(await page.locator('#mineBrowse').isDisabled(),false)
   damage=false
   requests.length=0
  }
  await go('mine/MV-44749')
  await check(/Qarhan · salt ponds/)
  assert.deepEqual(requests.slice().sort(),names)
  const record=page.locator('#record')
  assert.match(await record.innerText(),/67\.29%/)
  const plate=page.locator('#record .wetPlate summary')
  await plate.click()
  assert.equal(await page.locator('#record .wetPlate div img').evaluate(async e=>{await e.decode();return e.naturalWidth}),720)
  await plate.click()
  await page.locator('.waterMore summary').first().click()
  assert.equal(await page.locator('.waterMore table').first().locator('tbody tr').count(),12)
  assert.match(await record.innerText(),/141\.62 g\/L/)
  await go('mine/MV-44818')
  await check(/Allakh-Yun · placer gold/)
  await page.locator('.waterMore summary').first().click()
  assert.match(await record.innerText(),/96\.16%[\s\S]*12\.265285/)
  await go('mine/KUK-1')
  await check(/Bukuka · 2019 study box II/)
  assert.match(await record.innerText(),/28,865/)
  assert.match(await record.innerText(),/305670/)
  await go('mine/GL-4')
  const lab=page.locator('#record [data-arctic-lab]')
  await lab.waitFor({timeout:30000})
  const laser=lab.locator('[data-arctic-column]')
  assert.equal(await laser.locator('option').count(),99)
  const analysis=lab.locator('[data-arctic-assay]')
  assert.match(await analysis.innerText(),/S2-L[\s\S]*7\.69231[\s\S]*5\.79/)
  await laser.selectOption('S2-BX')
  assert.match(await analysis.innerText(),/BX11[\s\S]*Numeric input[\s\S]*No matching CSV/)
  await laser.selectOption('S3-E')
  assert.match(await analysis.innerText(),/Au197[\s\S]*<0\.00003[\s\S]*Censored/)
  await lab.locator('[data-arctic-heat] summary').click()
  const thermal=lab.locator('[data-arctic-thermal] tbody tr')
  assert.equal(await thermal.count(),11)
  await lab.locator('[data-arctic-sample]').selectOption({label:'Sample 3'})
  assert.equal(await thermal.count(),39)
  await record.locator('[data-arctic-history] summary').click()
  await record.locator('[data-arctic-history] [data-arctic-mine="GL-5"]').click()
  await check(/18 lichen stations/)
  await go('mine/GL-6')
  await check(/85\.05 km from GL-6/)
  await record.locator('[data-arctic-mine="10073071"]').click()
  await check(/Compare GL-6/)
  console.log('Archive, Nalunaq, original fields, exceptions and history verified')
  await go('maus')
  await page.locator('#mineKind').waitFor()
  for(const [name,total]of [['waterPilot','11,184'],['waterHalf','12'],['waterNone','2,759'],['waterUnknown','15,738']]){
   await page.selectOption('#mineKind',name)
   assert.ok((await page.locator('#mineTotal').innerText()).startsWith(total+' land footprints'),name)
  }
  assert.deepEqual(requests.slice().sort(),names)
  console.log('Lazy loading, study links and water filters verified')
  await page.goto(base+'offline.html')
  if(!live){
   damage=true
   await page.click('#save')
   await page.locator('#message').filter({hasText:'differs from this edition'}).waitFor()
   assert.equal(await page.locator('#save').isDisabled(),false)
   damage=false
  }
  const [grab]=await Promise.all([page.waitForEvent('download',{timeout:150000}),page.click('#save')])
  const copy=path.resolve('tmp/offline-'+process.pid+'.html')
  try{
   assert.equal(grab.suggestedFilename(),'Lithos.html')
   await grab.saveAs(copy)
   assert.equal(hash(fs.readFileSync(copy)),manifest.offline_sha256)
   console.log('Standalone browser download verified',manifest.offline_sha256)
   requests.length=0
   await page.context().setOffline(true)
   await page.setViewportSize({width:390,height:845})
   await page.goto(pathToFileURL(copy).href+'#mine/MV-44749')
   await check(/Qarhan · salt ponds/)
   await page.locator('.waterMore summary').first().click()
   assert.equal(await page.locator('#offlineGlobe').isVisible(),false)
   assert.ok(await page.locator('#record').evaluate(e=>e.scrollWidth<=e.clientWidth+1))
   await go('mine/GL-4')
   await lab.waitFor({timeout:30000})
   await laser.selectOption('S2-BX')
   await lab.locator('[data-arctic-heat] summary').click()
   assert.ok(await record.evaluate(e=>e.scrollWidth<=e.clientWidth+1))
   assert.equal(requests.length,0)
  }finally{await grab.delete();fs.rmSync(copy,{force:true})}
  assert.deepEqual(errors,[])
  console.log('Offline phone route passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
