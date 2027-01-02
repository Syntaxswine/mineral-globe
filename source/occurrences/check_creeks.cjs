// From source/occurrences use node check_creeks.cjs [--browser [deployed Pages URL]].
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const data=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=data('Creeks'),farData=data('FarEast'),discData=data('Disc'),elements={}
const $=k=>elements[k]??={},esc=s=>String(s).replaceAll('<','&lt;'),link=(url,s)=>'<a href="'+url+'">'+esc(s)+'</a>'
const rad=Math.PI/180,xyz=([x,y])=>[Math.cos(y*rad)*Math.cos(x*rad),Math.cos(y*rad)*Math.sin(x*rad),Math.sin(y*rad)]
const {creekLayer:C,discLayer:D,creeksView:view}=vm.runInNewContext(['creeks','far','disc'].map(k=>fs.readFileSync(k+'.js','utf8')).join('\n')+';({creekLayer,discLayer,creeksView})',{$,esc,link,xyz,creeksData:d,farData,discData})
const rows=[],routes=new Set(),a={repo:'Vugg-',go(k,s){routes.add(k);return link('#'+k,s)},pick(k,label,o,v){
 const el=$(k);el.keys=o.map(t=>t[0]);el.selectedIndex=el.keys.indexOf(v)
 assert(el.selectedIndex>=0)
 return ''
}}
D.add(rows)
for(const [v,n]of Object.entries({'':24759,dFE:1200,dFEL:1042,dFEP:158,dFEGap:55,dFEShaft:2})){
 assert.equal(rows.filter(r=>D.passes(r[7],v)).length,n,v)
}
assert.equal(d.rings.length,215)
assert.equal(d.rings.reduce((n,r)=>n+r[2].length,0),39751)
for(const r of d.districts){
 const t=farData.survey.find(t=>t.key===r.key)
 if(!t.hold){
  const card=D.card(t.key)
  assert(card.includes('creeks/areas/'+t.key))
  assert.equal(card.includes('outside the 1998'),r.covers==='0')
 }
}
for(const t of d.shafts){
 assert(D.get(t.key).code==='US'&&D.words(t.key).includes(t.shaft))
 assert(D.card(t.key).includes('creeks/shafts/'+t.key))
}
const sizes={areas:161,empty:57,cycles:7,shafts:2,fluids:3,growth:5}
for(const [tab,n] of Object.entries(sizes)){
 view(tab,a)
 const sel=$('creekPick')
 assert.equal(sel.keys.length,n)
 for(let j=0;j<n;j++){
  sel.selectedIndex=j;sel.onchange()
  const h=$('ckRead').innerHTML,k=sel.keys[j]
  assert(!/undefined|NaN|Infinity|\[object Object\]/.test(h),tab+' '+k)
  assert(h.includes('#registers/creeks/'+tab+'/'+k))
  if(k==='FEP-0016')assert(h.includes('917.05 km')&&h.includes('Fort Steele'))
  if(k==='FEP-0105')assert(h.includes('reverse is also true'))
  if(k==='FEL-1019')assert(h.includes('73.43 km')&&h.includes('3.58 km'))
  if(k==='BAR-2')assert(h.includes('−49 °C')&&h.includes('13 analyses')&&h.includes('31'))
 }
 assert($('ckNext').disabled)
 $('ckPrev').onclick();assert.equal(sel.selectedIndex,n-2)
}
for(const r of routes){
 const [topic,tab,key]=r.split('/')
 if(topic==='map')assert(D.mapped(tab)||tab==='NEA-1643',r)
 if(topic==='creeks'&&key){view(tab+'/'+key,a);assert($('ckRead').innerHTML.includes('#registers/'+r),r)}
}
const idx=k=>rows.findIndex(r=>r[7]===k)
const painted=[]
const draw=(ids,Y)=>{
 painted.length=0
 C.draw(ids.map(idx),rows,{save(){},restore(){},beginPath(){},stroke(){},moveTo(x,y){painted.push([0,x,y])},lineTo(x,y){painted.push([1,x,y])}},
 [1,0,0],[0,1,0],[0,0,Y],500,500,490)
}
draw(['FEP-0077'],1)
assert.equal(painted.filter(p=>!p[0]).length,4)
const first=d.rings.find(r=>r[0]==='P06-02')[2][0],v=xyz(first)
assert(Math.abs(500+490*v[0]-painted[0][1])<1e-7&&Math.abs(500-490*v[1]-painted[0][2])<1e-7)
draw(['TAM-1','TAM-2'],1);assert.equal(painted.filter(p=>!p[0]).length,4)
draw(['FEP-0077'], -1);assert.equal(painted.length,0)
draw(['FEL-1019'],1);assert.equal(painted.length,0)
console.log('Verified district references, links, seven shifts, held rows, gap filter, shafts, projection and far side clipping')
if(process.argv[2]==='--browser'){
 const {chromium}=require('playwright'),{pathToFileURL}=require('url')
 ;(async()=>{
  const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
  try{
   const p=await browser.newPage({viewport:{width:380,height:844},reducedMotion:'reduce'})
   const errors=[]
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
   const live=process.argv[3]
   if(live)assert(live.startsWith('https://syntaxswine.github.io/mineral-globe/'))
   else await p.context().setOffline(true)
   const base=live||pathToFileURL('../../index.html').href
   p.setDefaultTimeout(55000)
   const hash=k=>p.evaluate(v=>location.hash=v,k)
   const q=k=>p.locator('#'+k)
   const sel=q('creekPick')
   const read=async re=>assert.match(await q('ckRead').innerText(),re)
   const fit=async label=>assert(await q('creekPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),label)
   const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
   await p.goto(base+'#registers/creeks/areas/FEP-0016',{timeout:160000})
   await sel.waitFor({timeout:155000})
   await read(/917\.05 km/);await fit('area')
   for(const [tab,n]of Object.entries(sizes)){
    await go('creeks/'+tab)
    assert.equal(await sel.locator('option').count(),n)
    if(tab!=='growth'){
     const svg=p.locator('#ckRead svg').first()
     assert(await svg.evaluate(x=>{
      const w=x.getBoundingClientRect(),b=x.viewBox.baseVal
      return w.width>250&&w.height>120&&Math.abs(w.height-w.width*b.height/b.width)<1&&getComputedStyle(x).stroke==='none'
     }))
     if(!live){
      await fs.promises.mkdir('atlas36/creeks40',{recursive:true})
      await svg.screenshot({path:'atlas36/creeks40/chart-'+tab+'.png',timeout:30000})
     }
    }
    if(tab==='cycles'){await read(/73.43 km/);await q('ckPrev').click();await read(/Solur/)}
    if(tab==='empty')await read(/Taigonoss/)
    if(tab==='areas'){await sel.selectOption('FEP-0107');await read(/reverse is also true/)}
    if(tab==='fluids')await read(/−49 °C/)
    await fit(tab)
   }
   console.log('Six mobile views, reciprocal shifts and the histogram passed')
   await p.setViewportSize({width:1300,height:841})
   const n=q('mineTotal')
   const count=async v=>assert.equal(+(await n.innerText()).split(' ')[0].replace(/\D/g,''),v)
   await hash('gaps98');await n.waitFor();await count(55)
   await q('mineRegion').selectOption('@RU');await count(50)
   await q('mineRegion').selectOption('@CA');await count(1)
   await p.locator('#mineList button').first().click()
   const card=q('record')
   await card.locator('[data-sh="creeks/areas/FEP-0026"]').click()
   await read(/Hixon Creek/)
   await go('far/survey/FEP-0026');await go('creeks/areas/FEP-0026')
   await hash('placers');await n.waitFor();await count(158)
   await hash('mine/FEL-1019')
   await card.locator('[data-sh="creeks/cycles/FEL-1019"]').click()
   await read(/73.43 km/)
   await hash('tammany');await n.waitFor();await count(2)
   await q('mineQuery').fill('Upper');await count(1)
   await p.locator('#mineList button').first().click()
   await card.locator('[data-sh="creeks/shafts/TAM-1"]').click()
   await read(/Upper shaft/)
   await hash('mine/TAM-2')
   await card.locator('[data-sh="creeks/shafts/TAM-2"]').waitFor()
   assert.match(await p.locator('.mineCount').first().textContent(),/^2 map references/)
   if(!live)await p.screenshot({path:'atlas36/creeks40/shafts-map.png'})
   await hash('mine/FEP-0016')
   await card.locator('[data-sh="creeks/areas/FEP-0016"]').waitFor()
   assert.match(await p.locator('.mineCount').first().textContent(),/^158 map references/)
   await hash('mine/FEL-0300')
   await card.locator('[data-sh="creeks/fluids/BAR-2"]').click()
   await read(/13 analyses/)
   assert.deepEqual(errors,[])
   console.log('Map filters, site cards, coastal outline links, ore stages and return paths passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
