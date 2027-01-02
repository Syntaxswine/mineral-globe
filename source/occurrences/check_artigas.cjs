// From source/occurrences use node check_artigas.cjs [--browser [deployed Pages URL]].
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const data=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=data('Artigas'),farData=data('FarEast'),discData=data('Disc'),elements={}
const $=k=>elements[k]??={},esc=s=>String(s).replaceAll('<','&lt;'),link=(url,s)=>'<a href="'+url+'">'+esc(s)+'</a>'
const rad=Math.PI/180,xyz=([x,y])=>[Math.cos(y*rad)*Math.cos(x*rad),Math.cos(y*rad)*Math.sin(x*rad),Math.sin(y*rad)]
const {artigasLayer:C,discLayer:D,artigasView:view}=vm.runInNewContext(['artigas','koryak','creeks','far','disc'].map(k=>fs.readFileSync(k+'.js','utf8')).join('\n')+';({artigasLayer,discLayer,artigasView})',{$,esc,link,xyz,creeksData:data('Creeks'),koryakData:data("Koryak"),artigasData:d,farData,discData})
const rows=[],routes=new Set(),a={repo:'Vugg-',go(k,s){routes.add(k);return link('#'+k,s)},pick(k,label,o,v){
 const el=$(k);el.keys=o.map(t=>t[0]);el.selectedIndex=el.keys.indexOf(v)
 assert(el.selectedIndex>=0)
 return ''
}}
D.add(rows)
for(const [v,n]of Object.entries({'':24759,dFE:1200,dFERos:88,dUYall:346,dUYwork:49,dUYgeo:17})){
 const selected=rows.filter(r=>D.passes(r[7],v))
 assert.equal(selected.length,n,v)
 assert.equal(new Set(selected.map(r=>r[7])).size,n)
 if(v.startsWith('dUY'))for(const r of selected){
  assert(r[0]>-59&&r[0]<-51&&r[1]>-36&&r[1]<-26)
  assert(D.mapped(r[7])&&D.card(r[7]).includes('artigas/'))
  assert(D.words(r[7]).includes(r[7]))
 }
}
for(const r of d.cards)assert.equal(D.mapped(r.key),!r.hold)
assert(!D.mapped('BRG-1')&&!D.mapped('LC-14')&&!D.mapped('LC-10'))
assert(D.words('UY-6').includes('amethyst'))
const sizes={samples:14,cards:417,held:71,grid:9,brazil:8,stages:6,inclusions:8,water:5,hydrogen:6,growth:12,countries:2}
const refs=new Set()
for(const [tab,n]of Object.entries(sizes)){
 view(tab,a)
 const sel=$('agPick')
 assert.equal(sel.keys.length,n)
 for(let j=0;j<n;j++){
  sel.selectedIndex=j;sel.onchange()
  const h=$('agRead').innerHTML
  assert(!/\b(?:undefined|NaN|Infinity)\b/.test(h),[tab,j])
  const path='artigas/'+tab+'/'+sel.keys[j]
  assert(h.includes('#registers/'+path))
  refs.add(path)
 }
}
for(const path of routes)assert(refs.has(path)||Object.hasOwn(sizes,path.split('/')[1])&&path.split('/').length===2,path)
const body=k=>{view(k,a);return $('agRead').innerHTML}
assert.match(body('samples/LC-07'),/581.02.*583.31/)
assert.match(body('samples/LC-08'),/12.19 m/)
assert.match(body('held/UY-305'),/75 km/)
assert.match(body('water/LC-11'),/0.63.*0.53/)
assert.match(body('water/LC-09'),/48.49/)
assert.match(body('inclusions/FI-4'),/16–60.*15–55/)
assert.match(body('stages/I'),/Unknown/)
assert.deepEqual(d.stages.filter(t=>t.salt_test==='Within').map(t=>t.key),['IV'])
assert.deepEqual(d.stages.filter(t=>t.temp_test==='Within').map(t=>t.key),['Triz'])
assert.equal(d.overlaps.filter(t=>t.key==='LC-08').length,2)
const within=new Set(d.core.filter(t=>t.core).map(t=>t.key))
assert.equal(d.cards.filter(t=>C.working(t)&&!t.hold&&!within.has(t.key)).length,44)
const raw=fs.readFileSync('../../Vugg-Artigas-cells.csv','utf8').trim().split(/\r?\n/).slice(1)
for(const r of d.water)assert(raw.some(s=>s===[r.table,r.row,r.col,r.label,r.value].join(',')),JSON.stringify(r))
console.log('Checked',refs.size,'readings, 120 water cells, country gaps, candidate distances and map exclusions')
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
   const sel=q('agPick')
   const read=async re=>assert.match(await q('agRead').innerText(),re)
   const fit=async label=>{
    const overflow=await q('agPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2?[]:[...t.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>t.getBoundingClientRect().right+2).map(e=>e.tagName).slice(0,8).concat('overflow'))
    assert.deepEqual(overflow,[],label)
   }
   const go=k=>p.locator('#shBook [data-shelf="'+k+'"]').first().click()
   await p.goto(base+'#registers/artigas/samples/LC-07',{timeout:160000})
   await sel.waitFor({timeout:155000})
   await read(/581.02[\s\S]+583.31/)
   const plot=p.locator('#agPanel svg')
   await plot.waitFor()
   if(!live)await plot.screenshot({path:'atlas36/artigas42/candidates.png'})
   await go('artigas/cards/UY-308');await read(/75 km/)
   for(const [tab,n]of Object.entries(sizes)){
    await go('artigas/'+tab)
    assert.equal(await sel.locator('option').count(),n)
    if(tab==='samples'){await q('agNext').click();await read(/12.19 m/)}
    if(tab==='cards')await read(/68 gallery/)
    if(tab==='held')await read(/75 km/)
    if(tab==='grid'){
     await read(/0.505 m/);await read(/64.16%/)
     if(!live)await plot.screenshot({path:'atlas36/artigas42/plan.png'})
    }
    if(tab==='brazil'){await sel.selectOption('BRG-1');await read(/outlier/)}
    if(tab==='stages'){
     await plot.waitFor()
     if(!live)await plot.screenshot({path:'atlas36/artigas42/salts.png'})
     await read(/160/)
    }
    if(tab==='water')await read(/0.63.*0.53/)
    if(tab==='inclusions')await read(/16–60/)
    if(tab==='countries')await read(/44 lack/)
    await fit(tab)
   }
   console.log('All eleven views fit on phone')
   await p.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('geodes');await count(17)
   await q('mineRegion').selectOption('@BR');await count(7)
   await hash('uycards');await count(346)
   await hash('artigas');await count(49)
   await q('mineQuery').fill('UY-44');await count(1)
   await p.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="artigas/cards/UY-44"]').click()
   await read(/32 gallery/)
   await hash('mine/LC-03')
   await q('record').locator('[data-sh="artigas/samples/LC-03"]').click()
   await read(/34.60/)
   await go('artigas/samples/LC-11')
   await go('artigas/water/LC-11');await read(/59.98/)
   await hash('mine/BRG-6')
   await q('record').locator('[data-sh="artigas/brazil/BRG-6"]').click()
   await go('artigas/hydrogen/H-15276');await read(/-51/)
   assert.deepEqual(errors,[])
   console.log('Passed globe, sample-to-water links and Brazilian mine-to-isotope links',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
