// Render all small tabs and the first page of each large register and verify links within the Orebody register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const orebodyData=JSON.parse(fs.readFileSync('../../Vugg-Orebody.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a target="_blank" href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('orebody.js','utf8')+';orebodyView',{orebodyData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"portals":13,"titles":80,"quarters":60,"fees":80,"windows":54,"pairs":6,"events":6,"inclusions":24,"cunas":9,"bukuka":18}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('obPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('orebody/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('obRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  if(tab==='windows')assert.ok(html.includes('<a href="#mineral-layers/overprint/'+key+'">'))
  assert.ok(html.includes('<a href="#registers/orebody/'+tab+'/'+key+'">'))
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)
  if(html.includes('<svg'))assert.ok(html.includes('#ffc57e'))
  assert.ok(html.includes('#registers/orebody/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('orebody/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('orebody/')&&!/^orebody\/(titles|fees)\//.test(k))assert.ok(seen.has(k),k)

function rows(k){
 const [keys,values]=orebodyData[k]
 return values.map(r=>Object.fromEntries(keys.map((k,j)=>[k,r[j]])))
}


const leads=rows('leads'),cases=rows('pairs'),titles=rows('titles'),portal=rows('portals')
assert.equal(leads.length,14)
assert.equal(new Set(leads.map(t=>[t.both,t.other].join('/'))).size,6)
assert.ok(cases.every(t=>+t.n>+t.m))
assert.equal(titles.filter(t=>t.site).length,5317)
assert.equal(portal.filter(t=>t.site).length,9)
assert.deepEqual(portal.filter(t=>t.hold).map(t=>t.key),['CEB-01','CEB-07','CEB-09','CEB-11'])
assert.ok(portal.every(t=>t.dms_title===t.grid_title))
assert.equal(rows('fees').filter(t=>t.title==='COT-122-95M'&&t.positive==='0').length,4)
assert.ok(rows('fees').every(t=>t.decision!=='Pooled'||!t.title))
assert.equal(rows('quarters').filter(t=>t.period>='2016 Q4'&&+t.bogota).length,0)
for(const [k,id,pat]of [['titles','COT-122-95M',/Coscuez/],['titles','COT-GIF-121',/Off globe/],['fees','P1-24650',/334,375,514/],['portals','CEB-11',/Different polygon/]]){
 show(k+'/'+id,opts)
 assert.equal($('obPick').value,id)
 assert.match($('obRead').innerHTML,pat)
}
assert.deepEqual(rows('inclusions').filter(t=>t.host==='gt').map(t=>[t.th,t.binary]),[['589',''],['>600','']])
assert.equal(rows('cunas').find(t=>t.key==='CU9').n,'57')
assert.deepEqual(rows('bukuka').filter(t=>t.matches==='0').map(t=>t.key),['Ni'])
console.log('Orebody · all 10 readers, routes, holds, contrasts, payment and source exceptions passed')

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
 await page.goto(base+'#mine/CEB-10',{timeout:130000})
 await el('#record [data-sh="orebody/portals/CEB-10"]').click()
 const out=el('#obRead')
 await out.waitFor()
 const tabSh=async v=>{console.log(v);await el('#shBook [data-shelf="'+v+'"]').first().click()}
 const id=k=>el('#'+k),pick=v=>id('obPick').selectOption(v)
 const follow=k=>out.locator('[data-shelf="'+k+'"]').first().click()
 assert.match(await out.innerText(),/16.56/)
 await el('#obRead svg a[href$="CEB-11"]').click()
 await el('#obRead .irWarn').waitFor({timeout:10000})
 assert.match(await out.innerText(),/Different polygon/)
 assert.equal(await out.locator('[data-shelf^="map/"]').count(),0)
 await follow('orebody/titles/COT-122-95M')
 assert.match(await out.innerText(),/4 filings/)
 await follow('orebody/fees/P1-24650')
 assert.match(await out.innerText(),/334,375,514/)
 for(const [tab,n]of Object.entries({"portals":13,"titles":80,"quarters":60,"fees":80,"windows":54,"pairs":6,"events":6,"inclusions":24,"cunas":9,"bukuka":18})){
  await tabSh('orebody/'+tab)
  assert.equal(await el('#obPick option').count(),n,tab)
  if(tab==='titles'){
   await id('obQuery').fill('GIF-121')
   await pick('COT-GIF-121')
   assert.match(await out.innerText(),/Off globe/)
   await id('obQuery').fill('Coscuez 122-95M')
   await pick('COT-122-95M')
   assert.match(await out.innerText(),/4 filings/)
  }
  if(tab==='inclusions'){
   await pick('IF4-1');assert.match(await out.innerText(),/589 in Table/)
  }
  assert.ok(await out.evaluate(e=>e.scrollWidth<=e.clientWidth+2),tab+' overflow')
 }
 await page.setViewportSize({width:1440,height:871})
 await tabSh('orebody/portals')
 await tabSh('orebody/windows')
 await pick('L06')
 await el('#obRead a[href="#mineral-layers/overprint/L06"]').click()
 const back=el('#mineralLayersPanel a[href="#registers/orebody/windows/L06"]')
 await back.waitFor({timeout:65000})
 await back.click()
 await el('#mineralLayersPanel').waitFor({state:'hidden'})
 await el('#obRead a[href="#registers/orebody/windows/L06"]').waitFor({timeout:30000})
 await follow('orebody/pairs/299409')
 await follow('orebody/events/cut')
 await follow('orebody/cunas/CU9')
 assert.match(await out.innerText(),/40.5/)
 await tabSh('orebody/titles')
 await follow('map/COT-122-95M')
 await el('#record [data-sh="orebody/titles/COT-122-95M"]').click()
 assert.match(await out.innerText(),/Coscuez/)
 assert.deepEqual(errs,[]);console.log('Mobile entrance, holds, title, fluid, profile and Mineral Layers round trip OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
}
