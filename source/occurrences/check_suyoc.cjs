// node check_suyoc.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Suyoc'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['suyoc','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:suyocView})',{suyocData:d,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dPHall:264,dPHrights:53,dPHmet:94,dPHop:49,dPHpast:45,dPHvii:114,dPHout:98,dPHname:3}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('suRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/suyoc/'+k))
 return html
}

for(const [tab,values]of Object.entries({towns:d.localities,directory:d.directory,survey:d.resources,projects:d.projects,
 yearbook:d.yearbook,thermal:d.thermal,growth:d.growth,isotopes:d.contrast}))for(const v of values)path(tab+'/'+v.key)
for(const t of [...d.working,...d.localities,...d.projects]){
 const id=t.site??t.key
 if(id){
  assert(D.mapped(id)&&D.passes(id,'dPHall')&&!D.passes(id,'dZAland'))
  assert(t.lon>115&&t.lon<129&&t.lat>3&&t.lat<22)
  assert.equal(D.get(id).code,'PH')
  assert(D.words(id).includes(id)&&D.card(id).includes('suyoc/'))
 }
}
for(const id of ['PHS-479','PHS-1'])assert(!D.mapped(id))
assert.match(path('towns/0702251004'),/R13.*R14.*R198.*Don Andreas/)
assert.match(path('directory/R198'),/not Producing/)
assert.match(path('directory/R28'),/Processing permit/)
assert.match(path('directory/R214'),/ends at N/)
assert.match(path('survey/M459'),/Maasin/)
assert.match(path('survey/M42'),/RA 6430.*RA 11297/)
assert.match(path('survey/M155'),/RA 9355/)
assert.match(path('projects/PHX-3'),/4862.1581/)
assert.match(path('thermal/Q7'),/0.43567/)
assert.match(path('growth/E2'),/Quartz–sulfide vein → Quartz–carbonate vein/)
assert.match(path('isotopes/C'),/-63/)
assert.match(path('yearbook/PHL0033'),/Agreement only/)
assert.match(path('yearbook/PHL0028'),/HPAL/)
assert.equal(d.yearbook.filter(r=>r.scope==='Open').length,51)
const h=d.district
for(const [tab,values]of Object.entries({trials:h.operations,rights:h.titles,profiles:h.profiles,editions:h.editions,
 catalogue:h.catalogue,balatoc:h.balatoc,events:h.events}))for(const r of values)path(tab+'/'+r.key)
for(const t of h.paths){
 const id='PHH-'+t.key
 assert.equal(!!D.mapped(id),!!t.site,id)
 if(t.site)assert(D.card(id).includes('suyoc/rights/'+t.number)&&D.passes(id,'dPHrights')&&D.passes(id,'dPHall'))
}
for(const t of h.operations){
 assert.equal(h.plans[t.key].rings.length>0,true)
 if(t.number==='246')assert(+t.M621>0&&+t.ASI>0&&+t.COM>0&&+t.talavera_pct===0)
 if(t.number==='266'){
  const a=h.residuals.filter(q=>q.model===t.model).map(v=>+v.residual_m)
  assert.equal(a.length,42)
  assert(Math.abs(Math.max(...a)-t.max_m)<.00001&&+t.M622<0)
 }
 if(t.number==='264'||t.number==='210')assert(+t.biga_pct>0&&+t.soriano_pct>0)
}
assert.match(path('trials/266-Luzon1'),/0.06953.*excludes Mindanao/)
assert.match(path('trials/246-WGS84'),/0.036 km inside/)
assert.match(path('profiles/THPAL'),/78,143.70.*processing permit/i)
assert.match(path('profiles/OVMPC'),/No production figure.*423,547/)
assert.match(path('yearbook/PHL0079'),/suyoc\/trials\/246/)
assert.match(path('events/B1'),/GW4\/7-sp2.*-1.57/)
assert.match(path('balatoc/F5'),/230–240 and 280–290.*1.1–6.0/)
// Second implementation. No GIS libraries. Decode DMS, check containment, and
// compare translations in the tangent plane, independently of the UTM pipeline.
function verifyCorners(h){
 const {abs,sin,cos,hypot,sqrt,atan2,PI}=Math, rad=PI/180
 const decode=(deg,s)=>+deg+(60*Number(s.slice(0,2))+Number(s.slice(2))/10**(s.length-4))/3600
 for(const c of h.corners){
  assert(abs(decode(c.N_deg,c.N_mmss)-c.lat)<1e-10)
  assert(abs(decode(c.E_deg,c.E_mmss)-c.lon)<1e-10)
 }
 const first=h.corners.filter(c=>c.number==='246'&&c.parcel==='I')
 assert.equal(first.length,46)
 function inside(x,y){
  let hit=false
  first.forEach((p,i)=>{
   const q=first[(i+1)%first.length],lat=+p.lat,lon=+p.lon
   if((lat>y)!=(q.lat>y)&&x<lon+(q.lon-lon)*(y-lat)/(q.lat-lat))hit=!hit
  })
  return hit
 }
 const symbol=d.working.find(r=>r.key==='M621')
 assert(inside(+symbol.lon,+symbol.lat))
 for(const c of [['COM00541.00',125.71540571679,9.7768953370481],['ASI-1275',125.71,9.77]]){
  assert(inside(c[1],c[2]),c[0])
 }
 const a=6378137,f=1/298.257223563,e=f*(2-f)
 const b=6378206.4,e0=1-(6356583.8/b)**2
 const tag=h.corners.filter(c=>c.number==='266')
 assert.equal(tag.length,42)
 for(const [method,dy,dz]of [['Luzon1',-77,-51],['Luzon2',-79,-72]]){
  for(const t of tag){
   const lon=t.lon*rad,lat=t.lat*rad,n=b/sqrt(1-e0*sin(lat)**2)
   const x=n*cos(lat)*cos(lon)-133,y=n*cos(lat)*sin(lon)+dy,z=n*(1-e0)*sin(lat)+dz
   const horizontal=hypot(x,y)
   let theta=atan2(z,horizontal*(1-e))
   for(let j=0;j<8;j++)theta=atan2(z+e*a*sin(theta)/sqrt(1-e*sin(theta)**2),horizontal)
   const u=1-e*sin(theta)**2
   const north=(theta-t.map_lat*rad)*a*(1-e)/(u**1.5)
   const east=(atan2(y,x)-t.map_lon*rad)*a*cos(theta)/sqrt(u)
   const estimate=hypot(north,east)
   const check=h.residuals.find(r=>r.model===method&&r.ordinal===t.ordinal)
   // Small allowance for grid scale, since we deliberately omit the map projection.
   assert(abs(estimate-check.residual_m)<(method==='Luzon1'?.001:.025),method+' '+t.corner)
  }
 }
}
verifyCorners(h)
for(const a of d.contrast){
 const v=d.thermal.filter(t=>t.key.startsWith(a.key)),vals=v.map(u=>+path('thermal/'+u.key).split('Without '+u.key+'</th><td>')[1].split('<')[0])
 assert.equal(Math.min(...vals),+a.drop_min)
 assert.equal(Math.max(...vals),+a.drop_max)
 for(const t of v){
  const z=-t.ice
  assert.equal(+(z*(1.78+z*(-.0442+z*.000557))).toFixed(1),+t.salt)
 }
}
console.log('Philippines · survey, directory, location filters, 56 measurements and sensitivity checks passed')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('suRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="suyoc/'+k+'"]').first().click()
   const fit=async k=>assert(await q('suPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#suPanel svg').first().screenshot({path:'atlas36/ph45/'+k+'.png'})}
   await page.goto(base+'#registers/suyoc/towns/0702251004',{timeout:145000})
   await q('suPick').waitFor({timeout:125000})
   await read(/Biga/);await read(/R198/);await fit('town');await snap('biga')
   await go('directory/R13');await read(/210-2005/);await fit('directory')
   await q('suFind').fill('000025VII');await read(/not Producing/)
   await q('suFind').fill('ZZZZZZ');assert.equal(await q('suRead').innerText(),'')
   await go('survey');await fit('survey');await read(/Guinaoang/)
   await q('suFind').fill('M459');await read(/Maasim/)
   await go('yearbook');await read(/Lepanto/);await fit('yearbook')
   await go('projects/PHX-1');await read(/227.8/)
   await go('projects');await fit('projects');await read(/4862.1581/);await snap('tag')
   await go('thermal');await read(/0.47459/);await fit('thermal');await snap('scatter')
   await go('thermal/Q7');await read(/Without Q7\s+0.43567/)
   await go('thermal/C1');await read(/-0.05022/)
   await go('isotopes/C');await fit('isotopes');await read(/-63/)
   await go('growth');await fit('growth');await read(/Elizabeth/)
   await go('trials');await read(/0.036 km inside/);await fit('Hinatuan');await snap('hill')
   await go('trials/266-WGS84');await go('trials/266-Luzon1');await read(/0.06953/);await snap('limits')
   await go('trials/210-Luzon1');await read(/Biga/);await fit('Biga agreement');await snap('carmen')
   await go('rights');await read(/Hinatuan/);await fit('title')
   await go('editions');await read(/HINATUAN/);await fit('edition')
   await go('profiles/h23');await read(/760,448/);await fit('profile')
   await go('catalogue');await read(/ResourceContracts/);await fit('catalogue')
   await go('balatoc');await read(/GW 4/);await fit('fluids');await snap('balatoc')
   await go('events');await read(/GW4/);await fit('events')
   console.log('All fifteen phone views passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['phwork',264],['phrights',53],['phmet',94],['phop',49],['phstopped',45],['phoutput',98],['phprojects',3],['phvii',114]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('210-2005VII');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="suyoc/towns/0702251004"]').click()
   await read(/Biga/)
   for(const [id,link,re] of [['PHH-5692','rights/246',/Hinatuan/],['PHS-390','survey/M390',/Mankayan/],['PHX-3','projects/PHX-3',/Hayanggabon/]]){
    await hash('mine/'+id)
    await q('record').locator('[data-sh="suyoc/'+link+'"]').click()
    await read(re)
   }
   for(const [id,re]of [['COM00541.00',/Hinatuan/],['ASI-1275',/Tagana-an/],['IPP-PHL068',/Acupan/i]]){
    await hash('mine/'+id);await q('record').filter({hasText:re}).waitFor({state:'visible',timeout:18000})
   }
   await hash('zaportions');await count(44)
   assert.deepEqual(errors,[])
   console.log('Philippine filters, evidence navigation and South Africa passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
