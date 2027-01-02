// node check_suyoc.cjs [--browser [https://syntaxswine.github.io/mineral-globe/]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Suyoc'),nodes={},$=k=>nodes[k]??={}
const {D,view}=vm.runInNewContext(['suyoc','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({D:discLayer,view:suyocView})',{suyocData:d,discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)
for(const [kind,n]of Object.entries({'':24759,dPHall:211,dPHmet:94,dPHop:49,dPHpast:45,dPHvii:114,dPHout:98,dPHname:3}))assert.equal(rows.filter(r=>D.passes(r[7],kind)).length,n)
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
assert.equal(d.yearbook.filter(r=>r.scope==='Open').length,64)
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
   console.log('All eight phone views passed')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   for(const [k,n]of [['phwork',211],['phmet',94],['phop',49],['phstopped',45],['phoutput',98],['phprojects',3],['phvii',114]]){
    await hash(k);await count(n)
   }
   await q('mineQuery').fill('210-2005VII');await count(1)
   await page.locator('#mineList button').first().click()
   await q('record').locator('[data-sh="suyoc/towns/0702251004"]').click()
   await read(/Biga/)
   for(const [id,link,re] of [['PHS-390','survey/M390',/Mankayan/],['PHX-3','projects/PHX-3',/Hayanggabon/]]){
    await hash('mine/'+id)
    await q('record').locator('[data-sh="suyoc/'+link+'"]').click()
    await read(re)
   }
   await hash('zaportions');await count(44)
   assert.deepEqual(errors,[])
   console.log('Philippine filters, evidence navigation and South Africa passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
