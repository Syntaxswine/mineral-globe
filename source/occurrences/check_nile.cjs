// node check_nile.cjs [--browser [URL]]
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const load=k=>JSON.parse(fs.readFileSync('../../Vugg-'+k+'.json'))
const d=load('Nile'),z=load('Kwekwe'),s=load('Shield'),c=load('Cove'),x=load('Shift'),w=load('Wetar'),nodes={},$=k=>nodes[k]??={}
const {D,view,L}=vm.runInNewContext(['nile','kwekwe','shield','cove','shift','wetar','qadisha','ish','aynak','tagu','mekong','ranong','disc'].map(s=>fs.readFileSync(s+'.js','utf8')).join('\n')+
 '\n;({L:nileLayer,D:discLayer,view:nileView})',{nileData:d,kweData:z,shieldData:s,coveData:c,shiftData:x,wetarData:w,qadishaData:load("Qadisha"),ishData:load("Ish"),xyz:p=>[p[0],p[1],1],aynakData:load('Aynak'),taguData:load('Tagu'),mekongData:load('Mekong'),ranongData:load('Ranong'),discData:load('Disc'),$,esc:String,link:(u,l)=>l+' '+u})
const rows=[]
D.add(rows)
assert.equal(new Set(rows.map(r=>r[7])).size,rows.length)

for(const [k,n]of Object.entries({'':24759,dISmap:96,dLBzone:58,dLBcave:1,dNIall:48998,dNIoutside:16674,dNIq:1669,dNIab:1269,dNIore:878,dNIu:440,dNIw:19,dNIk:56,dNIz:647,dNInew:566,dNIsa:1946,dNIwork:9,dNIgs:2,dNIage:22,dNIic:7200,dNIpit:6703,dNIplant:497,dNImove:437,dNIaway:1273,dNIplus:576,dNIwet:1,dNIhole:184,dNIid:4608,dNIlead:293,dNIhalf:37,dNIquarry:89})){
 assert.equal(rows.filter(r=>D.passes(r[7],k)).length,n,k)
 if(k.startsWith('dNI')){
  const visible=new Set(rows.filter(r=>D.passes(r[7],k)).map(r=>'@'+D.get(r[7]).code))
  assert.deepEqual(L.countries(k).slice(1).map(v=>v[0]).sort().join(),[...visible].sort().join())
 }
}
const all=[...d.names,...d.marks,...d.stations,...z.gold,...s.mods,...c.quarries,...c.dates,...x.index,...w.mapped]
for(const t of all){
 if(!t.site){assert(!D.mapped('NIL-'+t.key));continue}
 assert.match(D.card(t.site),/nile\//)
 assert(D.words(t.site).includes(t.site))
 assert(!D.passes(t.site,''))
}
const path=k=>{
 view(k,{repo:'Vugg-',pick(id,s,values,v){$(id).selectedIndex=values.findIndex(r=>r[0]===v);assert($(id).selectedIndex>=0);return ''},go:(ref,s)=>ref+' '+s})
 const html=$('niRead').innerHTML
 assert(!/\b(NaN|undefined|Infinity)\b/.test(html),k)
 assert(html.includes('registers/nile/'+k))
 return html
}

let count=0
const route=new RegExp('^#mine'+fs.readFileSync('mines.js','utf8').split('const id=/^#mine')[1].split('/.exec')[0])
for(const t of all)if(t.site)assert(route.test('#mine/'+t.site),t.site)
for(const t of c.links)assert.equal(route.exec('#mine/'+t.key)?.[1],t.key)
for(const bad of ['','../LAC-481','LAC-481?x','LAC-481/','EUR 5','A'.repeat(49)])assert(!route.test('#mine/'+bad),bad)
const lists={wetar:w.wetar,permits:w.permits,regions:w.regions,drilling:w.collars,barite:w.barite,barun:x.barun,facilities:x.index,held:x.index.filter(t=>t.hold),bearings:[{key:'All'}],isotope:x.isotopes,duo:x.fluids,collars:x.drills,...c,...s,...d,pelambres:c.links.map((t,i)=>({...t,key:'C'+(i+1)})),bulk:s.bulk.filter(v=>v.gas==='H2O'),district:z.mines,reefs:z.events,gold:z.gold,gas:z.fluids,assays:z.assays}
for(const k of ['wetar','permits','regions','drilling','barite','barun','held','bearings','isotope','duo','collars','quarries','photos','pelambres','dates','fia','living','archive','mods','missing','rights','thermal','bulk','peaks','events','district','reefs','gold','gas','assays','countries','places','samples','fluids','marks','areas','stations','summary','growth','historic','groups','names']){
 const list=k==='names'?d.names.filter((t,i)=>i%307===0||t.hold||['SA','TW','ZW'].includes(t.code)):lists[k]
 for(const t of list){
  const body=path(k+'/'+t.key)
  count++
  for(const [,tab,id]of body.matchAll(/nile\/([a-z]+)\/([A-Za-z0-9_-]+)/g)){
   if(['facilities','names'].includes(tab)&&id.length===2)assert(d.areasByCode.has(id))
   else if(tab==='names')assert(d.index.has(id))
   else assert(lists[tab].some(v=>v.key===id),tab+'/'+id)
  }
 }
}
assert.equal(d.names.length,49285)
assert.equal(d.names.filter(v=>v.hold).length,287)
assert.equal(d.countries.filter(t=>t.hits==='0').length,100)
assert.match(path('countries/SS'),/No matching.*Six gold areas/)
assert.match(path('marks/U098'),/Wolfram.*4.59 km/)
assert.match(path('stations/K45'),/Held.*Conflicting.*B-14/)
assert.match(path('stations/K46'),/334.53 m.*A-11/)
assert.match(path('fluids/V2-18'),/IMb22IC021.*T18.*20.*tiny solid/)
assert.match(path('fluids/V3-11'),/different cores.*ratios/)
assert.match(path('fluids/V2-21'),/threshold cannot/)
assert.match(path('summary/Ca'),/29 quantified/)
assert.match(path('groups/V3C3'),/IMb22IC006.*IMa22IC006.*disagree/)
assert.match(path('growth/P4'),/cuts the porphyroblasts/)
assert.match(path('historic/W1a'),/only Nyakabingo/)
assert.equal(all.filter(t=>t.site).length,64104)
assert.equal(all.filter(t=>!t.site).length,2243)
assert.match(path('countries/ZW'),/462.*205.*317 visited/)
assert.match(path('names/N882797'),/Z367.*0.37 m/)
assert.match(path('gold/Z547'),/Off map.*MZ/)
assert.match(path('gold/Z211'),/Unknown/)
assert.match(path('district/P'),/Production disagrees/)
assert.match(path('district/G'),/123.9 t.*27.6 g.*Z393.*804.32 m/)
assert.match(path('district/I'),/5145|5.145 t/)
assert.match(path('gas/F5'),/Laser Raman.*70.*30/)
assert.doesNotMatch(path('gas/F6'),/70<|30</)
assert.match(path('assays/Q7'),/Below detection/)
assert.match(path('reefs/H9'),/Host A.*No directional edge/)
assert.equal(z.cells.filter(c=>c.value==='-'&&!c.element_over_Na).length,18)
for(const c of z.cells.filter(c=>c.value!=='-')){
 const local=z.assays.find(a=>a.key===c.analysis)
 assert.equal(local[c.column],c.value)
 assert(Math.abs(+c.element_over_Na-Number(c.value)/Number(local.Na))<5.01e-10)
}
assert.equal(new Set(s.mods.filter(t=>t.site).map(t=>[+t.lon,+t.lat].join())).size,1812)
assert.match(path('countries/SA'),/1,812.*I109-10/)
assert.match(path('countries/TW'),/112 districts/)
assert.match(path('names/N103050'),/I288-10.*876.58/)
assert.match(path('mods/M59-21'),/hijaz\/workings\/HJ-27.*532.70 m/)
assert.match(path('mods/I109-64'),/Quarry.*beyond the PDF page/)
assert.match(path('mods/I442-8'),/Off map.*Shared cells/)
assert.match(path('mods/I207-10'),/Off map.*no interior match/)
assert.match(path('missing/U6'),/Al Khuraybah.*33°08′12/)
assert.match(path('rights/R27'),/鴻鳴礦場.*2017-04-15.*Ends before/)
assert.match(path('rights/R74'),/宜蘭縣.* \/ 花蓮縣.*CSV line 80–81/)
assert.match(path('rights/R98'),/Spelling unresolved/)
assert.match(path('thermal/T21'),/range held.*12–4.3.*Reversed in print/)
assert.match(path('thermal/T29'),/43.9–51.1.*47.5.*halite.*pseudosecondary/)
assert.match(path('bulk/B209-H2O'),/99.66.*Below detection.*Detected only.*T12.*T13/)
assert.match(path('peaks/F8'),/387,072.*N₂O.*unresolved/)
assert.match(path('events/E6'),/No directional edge/)
assert.equal(s.thermal.reduce((a,b)=>a+Number(b.th_n),0),706)
assert.equal(s.thermal.reduce((a,b)=>a+Number(b.salt_n),0),672)
assert.equal(s.bulk.filter(v=>v.mol_pct).length,24)
assert.equal(s.bulk.filter(v=>v.mode==='Detected only').length,3)
assert.match(path('barun/B4'),/adit 6.*adit 8.*400 µm.*200 ± 25.*15 observations/)
assert.match(path('facilities/ICMM13353'),/Barun and Zun/)
assert.equal(w.permits.length,4608)
assert.equal(w.permits.filter(r=>r.lead).length,293)
assert.equal(w.permits.every(t=>t.land.key===t.key),true)
assert.equal(w.collars.length,184)
assert.equal(w.assays.length,120)
assert.equal(w.assays.filter(t=>!t.S_sulphide_pct).length,7)
assert.equal(w.collars.filter(t=>t.result==='unavailable').length,28)
assert.equal(w.barite.filter(t=>t.salt_check==='1').length,2)
assert.match(path('countries/ID'),/4,608 permit areas/)
assert.match(path('countries/TL'),/independent coverage/)
assert.match(path('facilities/ICMM08937'),/jurisdiction reviewed/)
assert.match(path('wetar/Wetar'),/Timor-Leste.*708.13 m.*P709/)
assert.match(path('permits/P3970'),/BANYUMAS.*P4022/)
assert.equal(w.holders.length,101)
assert.match(path('permits/P3161'),/PT BATU SHI CAI.*1870\/1\/IUP\/PMDN\/2021.*PROMINING/)
assert.match(path('permits/P637'),/separate ground/)
assert.match(path('permits/P3161'),/Follow-up lead.*38.75%.*MV-34226.*TW-53653/)
assert.match(path('drilling/LKDR0228'),/Blank in table/)
assert.match(path('drilling/KWDE0010'),/72.90.*Hole ID spans/)
assert.match(path('barite/097024'),/239 → 247 → 251 → 288/)
assert.match(path('barite/097106'),/3.06–5.11.*disagree beyond rounding/)
assert.match(path('barite/111943'),/Site 63 versus 215/)
assert.equal(x.index.length,9135)
assert.equal(x.entries.length,22882)
for(const t of x.index){
 for(const r of t.history)assert(r.key===r.land.key&&r.edition===r.land.edition)
 assert.equal(!!t.site,!!t.latest&&!t.hold)
}
assert.equal(x.index.filter(t=>t.shift?.direction).length,391)
assert.equal(x.index.filter(t=>t.shift?.direction&&t.shift.ten_m==='1').length,386)
assert.match(path('facilities/ICMM05062'),/Off map.*10,700.*MV-24808.*TW-7296/)
assert.match(path('facilities/ICMM06893'),/9.5 m.*13.83.*32.11.*TW-40659/)
assert.match(path('facilities/ICMM07721'),/Absent from.*minus sign/)
assert.match(path('facilities/ICMM01369'),/also appears in September/)
assert.match(path('countries/VA'),/Clay workings.*No point/)
assert.match(path('collars/EKAV-15-029'),/4886924.*285790.*60°/)
assert.match(path('duo/D5'),/35-39.*Rare daughter/)
assert.match(path('isotope/DBS039'),/− 2.71.*1386, 1282/)
assert.match(path('countries/GS'),/King Edward Cove.*Prince Olav/)
assert.match(path('quarries/Q1'),/Natural Earth misses.*938.*2703.*3,500/)
assert.match(path('quarries/Q2'),/Excluded.*Backup.*bedrock/)
assert.doesNotMatch(path('quarries/Q5b'),/mine\/NIL-Q/)
assert.match(path('photos/P11'),/54° 17.007.*Printed under Q5b/)
assert.match(path('photos/V7'),/BAS land.*Outside/)
assert.match(path('pelambres/C2'),/Disputed location.*35.90 km.*SHP FID 480/)
assert.match(path('dates/Mo2'),/Alberta|Arizona/)
assert.match(path('dates/Mo3'),/Alberta.*do not overlap.*NIL-Mo1/)
assert.match(path('dates/Mo8'),/north wall.*B and D/)
for(const k of ['Mo8','Zr7']){
 const xs=[...path('dates/'+k).matchAll(/[ML]([-.0-9]+) [-.0-9]+/g)].map(m=>Number(m[1]))
 assert(xs.length>10&&xs.every(n=>n>=0&&n<=320),k+' chart bounds')
}
assert.match(path('fia/F8'),/Vapour.*410.*halite dissolution/)
assert.match(path('living/L1'),/NaCl . CaCl₂.*Abstract only/)
assert.match(path('archive/H4'),/JGM-A-1.*151 illustrations.*HJ-27/)
for(const t of c.dates)assert(D.mapped('NIL-'+t.anchor))
assert.equal(c.trials.reduce((a,b)=>a+Number(b.pits),0),16)
assert.equal(c.coast.filter(t=>t.file==='bas.zip'&&t.inside==='0').length,1)
console.log('All 64,104 mapped cards and routes, 2,243 non-map rows and '+count+' register views checked')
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
   const q=k=>page.locator('#'+k), read=async re=>assert.match(await q('niRead').innerText(),re)
   const go=k=>page.locator('#shBook [data-shelf="nile/'+k+'"]').first().click()
   const fit=async k=>assert(await q('niPanel').evaluate(t=>t.scrollWidth<=t.clientWidth+2),k)
   const snap=async k=>{if(!live)await page.locator('#niPanel svg').first().screenshot({path:'atlas36/nile59/ni-'+k+'.png'})}

   await page.goto(base+'#registers/nile/countries/ZW',{timeout:145000})
   await q('niPick').waitFor({timeout:125000})
   const open=async(k)=>{await hash('registers/nile/'+k);await page.waitForFunction(v=>document.querySelector('#niPick')?.value===v,k.split('/')[1])}
   await read(/Zimbabwe/);await fit('coverage');await snap('coverage')
   await q('niRead').locator('a[href="#registers/nile/names/ZW"]').click()
   await q('niRead').getByText('Zonkosi',{exact:true}).first().waitFor()
   await fit('scoped')
   await open('countries/SA');await read(/1,812/);await fit('Saudi')
   await open('countries/ID');await read(/4,608 permit areas/)
   await go('wetar');await fit('Wetar');await read(/708.13 m/)
   await go('regions');await fit('Indonesia');await read(/293 leads/)
   await go('permits');await read(/184 reported/);await fit('Rights');await snap('shares')
   await q('niFind').fill('Batu Shi Cai');await read(/1870\/1\/IUP/)
   await q('niFind').fill('1233025192021001');await read(/BANYUMAS/)
   await q('niNext').click();await read(/BOYOLALI/)
   await go('drilling');await read(/10.57%/);await fit('Drills');await snap('wetar')
   await go('barite');await read(/239 → 247 → 251 → 288/);await fit('Barite');await snap('barite')
   await q('niRead').locator('svg a[aria-label="099938"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='099938')
   await read(/post-ore event/)
   await open('countries/CA')
   await q('niRead').locator('a[href="#registers/nile/facilities/CA"]').click()
   await q('niChoose').getByText(/169/).first().waitFor()
   await q('niFind').fill('ICMM05062');await read(/10,700/);await fit('Canada')
   await go('barun');await read(/adit 6/);await fit('Barun')
   await go('bearings');await read(/391 of 448/);await fit('Compass');await snap('compass')
   await go('collars');await read(/columns appear reversed/);await fit('Collars');await snap('collars')
   await go('duo');await read(/About 555/);await fit('Duobaoshan');await snap('duo')
   await q('niRead').locator('svg a[aria-label="D5"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='D5')
   await read(/35-39/);await go('isotope');await fit('Isotopes');await read(/MAT-253/)
   await open('countries/GS');await read(/Prince Olav/)
   await go('quarries');await read(/Natural Earth misses/);await fit('Cove');await snap('cove')
   await q('niRead').locator('svg a[aria-label="Q2"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='Q2')
   await read(/bedrock/);await fit('track')
   await go('photos');await read(/Printed under Q5b/);await fit('habitat')
   await go('pelambres');await read(/Disputed location/);await fit('position check');await snap('pelambres')
   await go('dates');await read(/do not overlap/);await fit('Re-Os');await snap('ages')
   await q('niRead').locator('svg a[aria-label="Mo8"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='Mo8')
   await read(/north wall/)
   await open('dates/Zr1');await read(/U–Pb/);await fit('zircon');await snap('zircon')
   await go('fia');await read(/halite dissolution/);await fit('FIA');await snap('pulses')
   await go('living');await read(/Abstract only/);await fit('abstract')
   await go('archive');await read(/JGM-A-1/);await fit('Japanese citations')
   await go('mods');await read(/Jal Umm Huwayd/);await fit('survey')
   await open('mods/I442-7');await read(/Shared cells/)
   await go('missing');await read(/Al Khuraybah/)
   await go('rights');await read(/2017-04-15/);await fit('Taiwan')
   await q('niFind').fill('信?礦場');await read(/Spelling unresolved/)
   await go('thermal');await read(/Buffalo/);await fit('thermal');await snap('buffer')
   await q('niRead').locator('svg a[aria-label="164 IIIc P"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='T29')
   await read(/47.5/)
   await open('thermal/T21');await read(/Reversed in print/);await snap('water')
   await go('bulk');await read(/99.66/);await fit('volatiles')
   await go('events');await read(/Quartz cement/);await fit('stages')
   await go('peaks');await read(/387,072/);await fit('spectra')
   await go('district');await read(/12257.00 m/);await fit('Kwekwe');await snap('district')
   await q('niRead').locator('a[href="#registers/nile/gold/Z397"]').first().click()
   await read(/5,145 kg/);await fit('gold')
   await open('district/P');await read(/Production disagrees/);await fit('position');await snap('primrose')
   await open('district/J');await snap('jojo');await fit('Jojo')
   await open('district/G');await read(/804.32 m/);await snap('globe')
   await q('niRead').locator('svg a[aria-label="N891037"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='N891037')
   await read(/Globe and Phoenix/)
   await open('gold/Z547');await read(/Mozambique boundary/)
   await go('assays');await read(/GP48/);await fit('bulk')
   await open('assays/Q7');await read(/Below detection/)
   await go('gas');await read(/Laser Raman/);await fit('gas')
   await open('reefs/H9');await read(/No directional edge/);await fit('same event')
   await go('places');await read(/abandoned settlement/);await fit('places')
   await go('marks');await read(/4.59 km/);await fit('marks');await snap('map')
   await q('niRead').locator('svg a[aria-label="U023"]').click()
   await page.waitForFunction(()=>document.querySelector('#niPick')?.value==='U023')
   await go('stations');await read(/A-11/);await fit('station')
   await open('stations/K45');await read(/Conflicting/)
   await go('areas');await read(/Anakanak/)
   await go('fluids');await read(/tiny solid/);await fit('V2')
   await open('fluids/V3-11');await read(/different cores/);await fit('V3')
   await go('samples');await read(/Sondage S3/)
   await go('groups');await read(/disagree/);await fit('groups')
   await go('summary');await read(/29 quantified/);await fit('summary');await snap('summary')
   await go('growth');await read(/porphyroblast/);await fit('growth');await snap('growth')
   await go('historic');await read(/Nyakabingo/);await fit('historic')
   await page.setViewportSize({width:1350,height:845})
   const count=async n=>{const t=q('mineTotal');await t.waitFor();assert.equal(+(await t.innerText()).split(' ')[0].replace(/\D/g,''),n)}
   await hash('mine/EUR-5')
   await q('record').getByText(/Mine at Bater/).first().waitFor()
   await hash('mine/LAC-481')
   await q('record').getByText(/Disputed mine position/).first().waitFor()
   await q('record').locator('[data-sh="nile/pelambres"]').click()
   await read(/35.90 km/)
   await hash('worldmines');await count(48998)
   await q('mineRegion').selectOption('@ZW');await count(1424)
   for(const [k,n,site,target,re] of [
    ['worldgaps',16674,'NIL-N231089','names/N231089',/Kirwa/],
    ['worldores',878,'NIL-N1455772','names/N1455772',/Iron/],
    ['worldquarries',1669,'NIL-N1128281','names/N1128281',/quarry/],
    ['worldabandoned',1269,'NIL-N1141928','names/N1141928',/abandoned/],
    ['ugminerals',440,'NIL-U137','marks/U137',/Copper/],
    ['ugwolfram',19,'NIL-U098','marks/U098',/Wolfram/],
    ['zimgold',647,'NIL-Z393','gold/Z393',/123,931/],
    ['zimgaps',566,'NIL-Z401','gold/Z401',/Gold/],
    ['wetarmine',1,'NIL-WETAR','wetar/Wetar',/708.13 m/],
    ['wetardrills',184,'NIL-WDLKDR0222','drilling/LKDR0222',/10.57%/],
    ['idpermits',4608,'NIL-WP709','permits/P709',/Wetar review/],
    ['idhalf',37,'NIL-WP3533','permits/P3533',/97.52%/],
    ['idleads',293,'NIL-WP3954','permits/P3954',/Follow-up lead/],
    ['idquarries',89,'NIL-WP3161','permits/P3161',/MV-34226/],
    ['icall',7200,'NIL-ICMM06893','facilities/ICMM06893',/neighbouring project/],
    ['icplants',497,'NIL-ICMM08908','facilities/ICMM08908',/Oman/],
    ['icoutside',1273,'NIL-ICMM05647','facilities/ICMM05647',/Uchali/],
    ['icmoves',437,'NIL-ICMM06893','facilities/ICMM06893',/32.11/],
    ['icadded',576,'NIL-ICMM01369','facilities/ICMM01369',/Radomiro/],
    ['icmines',6703,'NIL-ICMM06188','facilities/ICMM06188',/Fiji/],
    ['covequarries',2,'NIL-Q1','quarries/Q1',/Natural Earth misses/],
    ['pelambrestime',22,'NIL-Mo8','dates/Mo8',/north wall/],
    ['saudimods',1946,'NIL-M59-21','mods/M59-21',/532.70 m/],
    ['saudiwork',9,'NIL-I109-64','mods/I109-64',/Quarry/],
    ['kapoeta',56,'NIL-K46','stations/K46',/A-11/]]){
    await hash(k);await count(n)
    await q('mineQuery').fill(site);await count(1)
    await page.locator('#mineList button').first().click()
    await q('record').locator('[data-sh="nile/'+target+'"]').click()
    await read(re)
    await hash('mine/'+site)
    await q('record').locator('[data-sh="nile/'+target+'"]').click()
    await read(re)
   }
   await q('niRead').getByText(/Nanakanak/).first().click()
   await q('record').getByText(/Nanakanak/).first().waitFor()
   await hash('vohy');await count(3701)
   assert.deepEqual(errors,[])
   console.log('Mobile and desktop passed',live?'live':'offline')
  }finally{await browser.close()}
 })().catch(e=>{console.error(e);process.exitCode=1})
}
