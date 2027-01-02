// From source/occurrences use node check_koryak.cjs [--browser [deployed Pages URL]].
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const data=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=data('Koryak'),farData=data('FarEast'),discData=data('Disc'),elements={}
const $=k=>elements[k]??={},esc=s=>String(s).replaceAll('<','&lt;'),link=(url,s)=>'<a href="'+url+'">'+esc(s)+'</a>'
const rad=Math.PI/180,xyz=([x,y])=>[Math.cos(y*rad)*Math.cos(x*rad),Math.cos(y*rad)*Math.sin(x*rad),Math.sin(y*rad)]
const {koryakLayer:C,discLayer:D,koryakView:view}=vm.runInNewContext(['koryak','creeks','far','disc'].map(k=>fs.readFileSync(k+'.js','utf8')).join('\n')+';({koryakLayer,discLayer,koryakView})',{$,esc,link,xyz,creeksData:data('Creeks'),koryakData:d,farData,discData})
const rows=[],routes=new Set(),a={repo:'Vugg-',go(k,s){routes.add(k);return link('#'+k,s)},pick(k,label,o,v){
 const el=$(k);el.keys=o.map(t=>t[0]);el.selectedIndex=el.keys.indexOf(v)
 assert(el.selectedIndex>=0)
 return ''
}}
D.add(rows)
for(const [v,n]of Object.entries({'':24759,dFE:1200,dFEL:1042,dFEP:158,dFEGap:55,dFEShaft:2,dFERos:88,dFERosGap:86})){
 assert.equal(rows.filter(r=>D.passes(r[7],v)).length,n,v)
}
const sizes={rivers:5,orders:111,held:11,fluids:5,peaks:921,growth:8}
const ids=new Set()
for(const [tab,n]of Object.entries(sizes)){
 view(tab,a)
 const sel=$('koPick')
 assert.equal(sel.keys.length,n)
 for(let j=0;j<n;j++){
  sel.selectedIndex=j;sel.onchange()
  const html=$('koRead').innerHTML,key=sel.keys[j],path='koryak/'+tab+'/'+key
  assert(!/undefined|NaN|Infinity|\[object Object\]/.test(html),path)
  assert(html.includes('#registers/'+path))
  ids.add(path)
  if(tab==='held')assert(html.includes('Off map')&&!html.includes('Show parcel'))
  if(key==='S2')assert(html.includes('0.06857')&&html.includes('0.04')&&html.includes('earlier paper'))
  if(key==='S6')assert(html.includes('189 / 191 / 192'))
  if(key==='S2-002')assert(html.includes('&lt;0.001%')&&html.includes('reporting limit'))
 }
 assert($('koNext').disabled)
 $('koPrev').onclick();assert.equal(sel.selectedIndex,n-2)
}
for(const r of routes){
 const [topic,tab,key]=r.split('/')
 if(topic==='map')assert(D.mapped(tab)||d.inside.some(v=>v.site===tab),r)
 if(topic==='koryak'&&key)assert(ids.has(r),r)
}
for(const v of d.map){
 const has=v.marker===v.key
 assert.equal(D.mapped(v.key),has)
 if(has)assert(D.get(v.key).code==='RU'&&D.card(v.key).includes('koryak/orders/'+v.key))
}
assert(D.words('RN-627-18').includes('RN-858-26'))
assert(D.words('RN-606-22').includes('Kichavayam'))
assert.equal(d.districts.find(t=>t.key==='RN-606-22'&&t.district==='P58-06').edge_gap_km,'0.329')
assert.equal(d.controls.find(t=>t.control==='261').inside,'1')
assert.equal(d.controls.find(t=>t.control==='258').inside,'0')
assert.equal(d.peaks.filter(t=>t.area_pct.startsWith('<')).length,53)
const idx=k=>rows.findIndex(r=>r[7]===k)
const painted=[]
const draw=(ids,Y)=>{
 painted.length=0
 C.draw(ids.map(idx),rows,{save(){},restore(){},beginPath(){},stroke(){},moveTo(x,y){painted.push([0,x,y])},lineTo(x,y){painted.push([1,x,y])}},
 [1,0,0],[0,1,0],[0,0,Y],500,500,490)
}
draw(['RN-606-22'],1)
assert.equal(painted.length,5)
assert.deepEqual(painted[0].slice(1),painted.at(-1).slice(1))
draw(['RN-606-22'],-1);assert.equal(painted.length,0)
console.log('Checked 111 order listings, district and tungsten tests, 921 peak links, 53 limits, growth and globe clipping')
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
   const sel=q('koPick')
   const read=async re=>assert.match(await q('koRead').innerText(),re)
   const fit=async label=>{
    const overflow=await q('koPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2?[]:[...t.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>t.getBoundingClientRect().right+2).map(e=>e.tagName).slice(0,8).concat('overflow'))
    assert.deepEqual(overflow,[],label)
   }
   const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
   await p.goto(base+'#registers/koryak/rivers/RN-627-18',{timeout:160000})
   await sel.waitFor({timeout:155000})
   await read(/15\.164 km/);await fit('west')
   for(const [tab,n]of Object.entries(sizes)){
    await go('koryak/'+tab)
    assert.equal(await sel.locator('option').count(),n)
    if(tab==='rivers'){await q('koNext').click();await read(/329 m/)}
    if(tab==='orders')await read(/Buk-4/)
    if(tab==='held')await read(/Six vertices/)
    if(tab==='fluids'){await read(/0\.06857/);await sel.selectOption({index:4});await read(/189 \/ 191 \/ 192/)}
    if(tab==='peaks'){await sel.selectOption({index:1});await read(/<0\.001%/)}
    await fit(tab)
    if(['rivers','orders','fluids'].includes(tab)){
     const svg=q('koRead').locator('svg').first()
     assert(await svg.evaluate(el=>{const z=el.getBoundingClientRect();return z.width>=255&&z.height>135&&getComputedStyle(el).stroke==='none'}))
     if(!live)await svg.screenshot({path:'atlas36/koryak41/'+tab+'.png'})
    }
   }
   console.log('Phone · all six views, count differences, threshold and links passed')
   await p.setViewportSize({width:1330,height:842})
   const n=q('mineTotal')
   const count=async v=>assert.equal(+(await n.innerText()).split(' ')[0].replace(/\D/g,''),v)
   await hash('rosgaps');await n.waitFor();await count(86)
   await hash('rosnedra');await n.waitFor();await count(88)
   await q('mineQuery').fill('Kichavayam');await count(1)
   await p.locator('#mineList button').first().click()
   const card=q('record')
   await card.locator('[data-sh="koryak/orders/RN-606-22"]').click()
   await read(/1\.64/)
   await go('koryak/rivers/RN-606-22');await read(/2017/)
   await go('creeks/areas/FEP-0107')
   await go('koryak/rivers/RN-606-22');await read(/329 m/)
   await hash('mine/RN-627-18')
   await card.locator('[data-sh="koryak/orders/RN-627-18"]').waitFor()
   assert.match(await p.locator('.mineCount').first().textContent(),/^88 map references/)
   assert.equal(await card.locator('svg[aria-label^="Proposed parcel"] path').count(),1)
   if(!live)await p.screenshot({path:'atlas36/koryak41/globe.png'})
   await hash('registers/koryak/peaks/S2-165')
   await sel.waitFor();await read(/6\.598%/)
   await go('koryak/peaks/S6-188');await read(/10\.929%/)
   await go('koryak/fluids/S6');await read(/189 \/ 191 \/ 192/)
   assert.deepEqual(errors,[])
   console.log('Orders, filters, site cards, survey, supplements and round trips passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
