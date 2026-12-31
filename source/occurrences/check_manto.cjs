// Render all small tabs and the first page of each large register and verify links within the Manto register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const mantoData=JSON.parse(fs.readFileSync('../../Vugg-Manto.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a target="_blank" href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('manto.js','utf8')+';mantoView',{mantoData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"windows":54,"pairs":17,"plaka":3,"quarries":5,"events":7,"contrasts":42,"fluids":27,"workings":80,"earlier":80,"units":80,"links":78}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('mxPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('manto/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('mxRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  if(tab==='windows')assert.ok(html.includes('<a href="#mineral-layers/overprint/'+key+'">'))
  assert.ok(html.includes('<a href="#registers/manto/'+tab+'/'+key+'">'))
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)

  assert.ok(html.includes('#registers/manto/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('manto/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('manto/')&&!/^manto\/(units|workings|earlier)\//.test(k))assert.ok(seen.has(k),k)

function rows(k){
 const [keys,values]=mantoData[k]
 return values.map(r=>Object.fromEntries(keys.map((k,j)=>[k,r[j]])))
}


const rules=rows('pairs'),mat=rows('cells'),areas=rows('windows')
assert.equal(new Set(rules.map(t=>[t.positive,t.other].sort().join('/'))).size,10)
assert.equal(rules.filter(t=>+t.matched).length,0)
assert.equal(areas.reduce((n,r)=>n+Number(r.pairs),0),446)
assert.equal(rows('hits').find(t=>t.site==='1936').salt,'1')
assert.equal(rows('plaka')[0].shared,'49')
assert.equal(new Set(rows('links').filter(t=>t.site).map(t=>t.site)).size,15)
assert.equal(rows('fluids').filter(t=>t.assay).length,18)
assert.equal(mat.filter(t=>t.kind==='Blank with n').length,4)
assert.equal(mat.find(t=>t.key==='241a_2-B-3-Cu').value,'0.00')
assert.equal(mat.find(t=>t.key==='241_1_5-B-2-Na').n,'8')
assert.equal(mat.find(t=>t.key==='241_2_7-C-1-vapour').value,'25')
assert.equal(mat.filter(t=>t.table==='2'&&t.kind==='Printed').length,156)
assert.equal(mat.filter(t=>t.table==='3'&&t.kind==='Printed').length,140)
assert.equal(rows('contrasts').find(t=>t.key==='Cu-2-Quartz').L2,'50')
for(const [k,id,pat]of [['units','PEU-16',/Toromocho/],['quarries','Sketch',/107 N/],['workings','PEL-2194',/Off globe/],['earlier','PEH-7',/map\/PEH-7/],['contrasts','Cu-3-Quartz',/0.01/],['fluids','241a_7',/Blank with n/]]){
 show(k+'/'+id,opts)
 assert.equal($('mxPick').value,id)
 assert.match($('mxRead').innerHTML,pat)
}
console.log('Manto readers, sites, host comparison, repeated contrasts and printed exceptions OK')
// Optional Playwright round trip. Keep the local edition disconnected.
if(process.argv[2]==='--browser'){
const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined,headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const page=await browser.newPage({viewport:{width:382,height:835}}),errs=[]
 const file=pathToFileURL(path.resolve('../../index.html')).href
 const base=process.argv[3]?.startsWith('https:')?process.argv[3]:file
 page.on('pageerror',e=>{console.log(String(e).slice(0,160));errs.push(e)})
 if(base===file)await page.context().setOffline(true)
 page.setDefaultTimeout(60000)
 const el=s=>page.locator(s),hash=k=>page.evaluate(k=>location.hash=k,k)
 await page.goto(base+'#mine/PEU-16',{timeout:130000})
 await el('#record [data-sh="manto/units/PEU-16"]').click()
 const out=el('#mxRead')
 await out.waitFor()
 const tabSh=async v=>{console.log(v);await el('#shBook [data-shelf="'+v+'"]').first().click()}
 const id=k=>el('#'+k),pick=v=>id('mxPick').selectOption(v)
 const follow=k=>out.locator('[data-shelf="'+k+'"]').first().click()
 assert.match(await out.innerText(),/Toromocho/)
 await follow('manto/events/crack')
 await follow('manto/fluids/241a_16')
 assert.match(await out.innerText(),/200 ± 160/)
 await follow('manto/contrasts')
 assert.match(await out.innerText(),/235/)
 for(const [tab,n]of Object.entries(counts)){
  await tabSh('manto/'+tab)
  assert.equal(await el('#mxPick option').count(),n,tab)
  if(tab==='workings'){
   await id('mxQuery').fill('APARRE 2194')
   await pick('PEL-2194')
   assert.match(await out.innerText(),/BOCAMINA/)
   assert.match(await out.innerText(),/TAJEO COMUNICADO/)
   assert.equal(await out.locator('[data-shelf^="map/"]').count(),0)
  }
  if(tab==='plaka')assert.match(await out.innerText(),/Ferricopiapite/)
  assert.ok(await out.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab+' overflow')
 }
 await page.setViewportSize({width:1440,height:871})
 await tabSh('manto/windows')
 await pick('L22')
 await el('#mxRead a[href="#mineral-layers/overprint/L22"]').click()
 const back=el('#mineralLayersPanel a[href="#registers/manto/windows/L22"]')
 await back.waitFor({timeout:65000})
 await back.click()
 await el('#mineralLayersPanel').waitFor({state:'hidden'})
 await el('#mxRead a[href="#registers/manto/windows/L22"]').waitFor({timeout:30000})
 await follow('manto/events/salt')
 assert.match(await out.innerText(),/Hilarion/)
 await tabSh('manto/links')
 await follow('map/PEU-64')
 await el('#record [data-sh="manto/units/PEU-64"]').click()
 assert.match(await out.innerText(),/ANTAMINA/)
 assert.deepEqual(errs,[]);console.log('Peru mobile, chemistry, held site, area replay and facility round trip OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
}
