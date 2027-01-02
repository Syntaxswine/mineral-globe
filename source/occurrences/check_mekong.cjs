// node check_mekong.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Mekong'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:mekongView})',{mekongData:d,ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dKHmine:1,dKHarea:164,dKHrock:116,dTHsurvey:1,dTHplan:3}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
for(const t of [...d.areas,...d.deposits]){
 if(t.site){
  assert.equal(t.hold,'')
  assert.match(D.card(t.site),/mekong\//)
  assert(D.words(t.site).includes('Cambodia'))
 }else assert(t.hold&&!t.lon&&!t.lat)
}
assert(!D.mapped('KHC-426')&&!D.mapped('KHD-125'))
assert(D.words('KHM-0009').includes('Renaissance'))
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('khRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/mekong/'+k))
 return html
}
for(const k of ['facilities','areas','windows','deposits','provinces','inclusions','growth','zircon'])for(const t of d[k])path(k+'/'+t.key)
assert.match(path('windows/104-15'),/18886/)
assert.match(path('windows/090-19'),/54.85/)
assert.match(path('windows/090-19'),/201 m outside/)
assert.match(path('areas/22'),/Phnom Bak/)
assert.match(path('areas/15'),/All 6 corners/)
assert.match(path('areas/425'),/Probable locality/)
assert.match(path('deposits/051'),/E14 58/)
assert.match(path('inclusions/H11'),/Hole unresolved/)
assert.match(path('inclusions/H17'),/256–>500/)
assert.match(path('growth/G1'),/Table 4\.6/)
assert.match(path('inclusions/H04'),/8–13/)
assert.match(path('growth/G6'),/Hold order/)
assert.match(path('facilities/0009'),/100,405/)
console.log('Cambodia · eight views, three filters and withheld records passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('khRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="mekong/'+k+'"]').first().click()
   const fit=async k=>assert(await q('khPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#khPanel svg').first().screenshot({path:'atlas36/th49/kh-'+k+'.png'})}
   await page.goto(base+'#registers/mekong/windows/090-19',{timeout:145000})
   await q('khPick').waitFor({timeout:125000})
   await read(/54.85/);await read(/201 m outside/);await fit('window');await snap('bos')
   await go('windows/104-15');await read(/18886/);await fit('Phnom Loang');await snap('loang')
   await go('areas/15');await read(/Limestone/);await fit('area')
   await q('khFind').fill('Okvau');await read(/ODC 265/)
   await q('khFind').fill('ZZZmissing');assert.equal(await q('khRead').innerText(),'')
   await go('facilities');await read(/100,405/);await fit('Okvau');await snap('okvau')
   await go('provinces');await fit('Gaps')
   await go('deposits');await fit('Localities');await read(/station 11/)
   await go('growth');await read(/D3-94/);await fit('Growth')
   await go('inclusions');await read(/425–485/);await fit('Halo');await snap('halo')
   await q('khFind').fill('D2-53');await read(/Hole unresolved/)
   await go('zircon');await read(/1285/);await fit('Zircon')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n,site,target,re] of [['khmine',1,'KHM-0009','facilities/0009',/100,405/],['khrock',116,'KHD-040','deposits/040',/station 11/],['khareas',164,'KHC-265','areas/265',/ODC 265/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="mekong/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="mekong/'+target+'"]').click()
    await read(re)
   }
   await hash('thsurvey');await count(1)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
