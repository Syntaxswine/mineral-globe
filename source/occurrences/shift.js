// Record histories use publisher IDs only. Only screened November entries become globe positions.
const shiftLayer=(()=>{
 let source
 function prepare(){
  const d=shiftData
  if(source===d)return d
  for(const k of ['entries','land','near','index']){
   const [cols,...rows]=d[k]
   d[k]=rows.map(values=>Object.fromEntries(cols.map((c,i)=>[c,values[i]])))
  }
  d.byID=new Map(d.index.map(t=>[t.key,t]))
  for(const t of d.index)t.history=[]
  d.entries.forEach((r,i)=>{
   const t=d.byID.get(r.key)
   r.land=d.land[i]
   t.history.push(r)
   if(r.edition==='2')t.latest=r
  })
  for(const r of d.moves)d.byID.get(r.key).shift=r
  for(const r of d.near)d.byID.get(r.key).near=r
  for(const t of d.index){
   const last=t.history.at(-1)
   t.commodity=[last.primary,last.secondary,last.other].filter(Boolean).join(' · ')
   t.description=[t.key,last.kind,last.country,last.rating,last.group,t.hold].join(' ')
   t.lat=last.lat;t.lon=last.lon
   t.search=t.history.map(r=>[r.name,r.group,r.primary,r.secondary,r.other,r.country].join(' ')).join(' ')
  }
  source=d
  return d
 }
 const passes=(t,k)=>k==='dNIic'||k==='dNIpit'&&t.mine==='1'||k==='dNIplant'&&t.mine==='0'||
   k==='dNIaway'&&t.mine==='1'&&t.near.within_km==='0'||k==='dNImove'&&t.moved==='1'||k==='dNIplus'&&t.added==='1'
 const card=t=>'<h3>'+esc(t.name)+'</h3><p>'+esc(t.latest.country+' · '+t.key+' · '+t.latest.kind)+'</p><p>'+esc(t.commodity)+'</p>'+
  '<p>ICMM · November 2026 · '+esc(t.latest.rating)+' source confidence. '+(t.mine==='1'?'May group several sites.':'Processing only in this record.')+
  (t.moved==='1'?' Position changed by '+(+t.shift.distance_m/1000).toFixed(2)+' km since July.':'')+' Current activity unverified.</p>'+
  '<button class="mineAction" data-sh="nile/facilities/'+t.key+'">Compare editions ↗</button>'+
  '<p>'+link(shiftData.sources[0].url,'ICMM © 2026 · adapted')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</p>'
 return {prepare,passes,card}
})()

function shiftView({anchor,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}){
 const d=shiftLayer.prepare(),url=k=>d.sources.find(v=>v.key===k).url
 const pdf=(s,i,n)=>link(url(s+'.pdf')+'#page='+i,n||'PDF '+i)
 const paper=i=>pdf('duo',i,'Hao et al. · p. '+(60+i))
 const file=(k,s)=>link(repo+'Shift-'+k+'.csv',s)
 const versions={'1':'Sep 2025','15':'Jul 2026','2':'Nov 2026'}
 const at=(k,id,s)=>to(k,id,esc(s))
 const site=(id,s)=>at('facilities',id,s||d.byID.get(id).name)
 const map=(id,s)=>anchor('mine/'+id,esc(s||id))
 const sources=()=>p(link(repo+'Shift.md','Sources and replay')+' · '+file('sources','File hashes')+' · '+file('pages','Page hashes'))+
  p(link(url('ic.html'),'ICMM Global Mining Dataset')+' · © ICMM 2025–26 · adapted · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+
  '. Land comparisons use '+link('https://doi.org/10.1594/PANGAEA.942325','Maus et al.')+' and '+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner')+
  ' · adapted land layer '+link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')+'.')
 const browse=()=>nav([['icmines','Mines'],['icplants','Processing only'],['icoutside','Beyond 1 km'],['icmoves','Moved'],['icadded','Added since July'],['icall','All 7,200']].map(([k,s])=>anchor(k,s)))
 const km=m=>Number(m)<1000?Number(m).toFixed(1)+' m':(m/1000).toFixed(2)+' km'
 function coverage(code){
  if(code==='VA')return h('Clay workings · historical district')+p(pdf('vat',1,'Vatican Museums')+' describes Roman clay extraction in a wider area that included today’s Castel Sant’Angelo. The cemetery does not identify an excavation in the present state. No point assigned.')
  const r=d.countries.find(t=>t.key===code)
  if(!+r.entries)return p('No public November ICMM row for this area. The inventory excludes quarries and much small-scale work.')
  return h('ICMM · November 2026')+bars([['Published facilities',r.entries,r.entries,teal],['Mapped mine listings',r.mine_mapped,r.entries,teal],['Mines beyond 1 km',r.beyond,r.entries,gold]])+
    (code==='RU'?p(at('barun','B1','Barun-Kholba · Central zone adits')):'')+
    p(r.held+' held · '+r.moved+' moved over 1 km · '+r.added+' absent in July. '+at('facilities',code,'Browse '+r.name)+' · '+file('countries','All areas'))
 }
 function compass(){
  const counts=Array(8).fill(0)
  for(const v of d.moves)if(v.direction!=='')counts[Number(v.direction)/45]++
  let s=''
  for(const radius of [30,60])s+='<circle cx="160" cy="108" r="'+radius+'" fill="none" stroke="#34526a"/>'
  counts.forEach((n,i)=>{
   const a=i*Math.PI/4,x=r=>160+Math.sin(a)*r,y=r=>108-Math.cos(a)*r
   s+=line(x(10),y(10),x(10+n),y(10+n),i%2?gold:teal,7)+txt(x(93),y(93)+4,['N','NE','E','SE','S','SW','W','NW'][i]+' '+n,'#e9f3ff','middle')
  })
  return svg('Number of coordinate changes by initial bearing, July to November 2026',217,s)
 }
 function overview(t){
  const shifted=d.moves.filter(r=>r.over_km==='1')
  const example=k=>site(k)
  return h('How far did the listing move?')+p('July to November 2026 · 6,675 shared IDs. '+file('pairs','Edition totals'))+
    grid([['Over 1 km',448],['Over 10 km',81],['Entered both land surveys',42],['Left both surveys',8],['New to this comparison',595],['Missing in November',429]])+
    p('The land counts describe moves over 1 km. Changes to a catalogue do not date mine openings, closures or physical relocation.')+
    compass()+p('391 of 448 initial bearings fall within 0.01° of an eight-point compass direction. Of those, 386 are also within 1 cm of a multiple of 10 m. This describes coordinate patterns only. The reason is unknown.')+
    p('Distances are screened to the nearest metre. Five additional changes exceed 1 km by less than half a metre. '+file('changes','Distances and bearings'))+
    h('Follow a change')+nav([example('ICMM05062'),example('ICMM06893'),example('ICMM13814'),example('ICMM13353'),example('ICMM01683')])+
    h('Largest displacements')+nav([...shifted].sort((a,b)=>b.distance_m-a.distance_m).slice(0,8).map(v=>site(v.key,d.byID.get(v.key).name+' · '+km(v.distance_m))))+
    browse()+p('Only 7,270 of the 11,672 facilities in the complete November inventory are public. Of those, 70 positions are held for review. '+at('held','ICMM05062','Read the 70 decisions')+' · '+pdf('ed2',14,'Table A1'))
 }
 function history(r){
  const v=r.land,marks=[v.maus,v.tang].filter(Boolean).join(' ').split(' ').filter(Boolean)
  return '<details'+(r.edition==='2'?' open':'')+'><summary>'+versions[r.edition]+' · '+esc(r.rating)+' · '+marks.length+' land hits</summary>'+
   grid([['Name',r.name],['Area',r.country],['Facility',r.kind],['Primary',r.primary],['Secondary',r.secondary],['Other',r.other],['Group',r.group],
    ['Latitude',r.key==='ICMM07721'?r.lat:Number(r.lat)+'°'],['Longitude',Number(r.lon)+'°'],['Map unit',v.interior||'None']])+
   p(link(url('ic'+r.edition+'.xlsx'),'Workbook · row '+r.row)+' · '+(marks.length?marks.map(id=>map(id)).join(' · '):'Outside both mapped land layers'))+'</details>'
 }
 function local(t){
  const k=t.key
  if(k==='ICMM08937'&&typeof wetarData!=='undefined')return h('Wetar · jurisdiction reviewed')+
   p('All editions use the same position. The new review places this listing in Indonesia. '+at('wetar','Wetar','Check the copper permit and both drill campaigns'))
  if(k==='ICMM13353')return h('Barun and Zun are separate deposits')+
   p('The new group name includes Barun Kholba. The coordinate is unchanged across all three editions. '+at('barun','B1','Two adits and two gold generations')+' · '+anchor('registers/sayan','Zun-Kholba inclusion table'))
  if(k==='ICMM05062')return h('A point north of the mine')+
   p('The September point lies 5.93 m from MRDS 10107448. In July the new point lay inside both mining outlines and 736 m from a surveyed collar. November moved 10,700 m north and fell outside both. The nearest of 22 collars is now 10.80 km away.')+
   p(at('collars','EKAV-15-016','Inspect the drill plan')+' · '+pdf('east',63,'Operations ceased in early 1992')+'. The historical closure alone cannot establish current status.')
  if(k==='ICMM06893')return h('A mine and a neighbouring project')+
   p('The earlier point is 9.5 m from MRDS 10304189. November is inside both land maps and within 0.7 km of two other records. The latitude falls south of the sketch in '+paper(2)+'. These checks support a district comparison only.')+
   p(at('duo','D1','Quartz, copper and four fluid stages')+' · '+at('isotope','DBS039','Two Raman spectra, one sample ID'))+
   p(link(url('zijin.html'),'Zijin')+' reports 112,000 t copper, 2,628 t molybdenum, 2.88 t gold and 38.87 t silver for the paired operation in 2025. No individual pit allocation.')+
   h('A separate exploration right')+p(link(url('hlj.html'),'The provincial notice')+' prints 13.83 km². The 16 vertices form a 32.11 km² outer ring. No exclusions are specified in the coordinate list. The right stays off the map. '+file('vertices','Coordinates'))+
   p(link(url('reg.html'),'Rows 3 and 9')+' retain DT and XT prefixes. '+file('rights','Compare registrations'))
  if(k==='ICMM01683')return h('A border warning')+p('All three points are inside both mining surveys, 1.23 km from the Chilean installation. Natural Earth returns AR. The discrepancy needs finer boundary evidence. '+at('pelambres','C2','Compare five other records'))
  return ''
 }

 function record(t){
  const r=t.latest,s=t.shift,n=t.near
  const refs=d.references.filter(v=>v.key===t.key)
  return h(t.name)+p(esc(t.key)+' · '+esc(r?r.country:'Older editions only')+' · '+at('bearings','All','Changes worldwide'))+
   (t.hold?warn('Off map · '+t.hold+'. Source position preserved for review.'):r?p(map(t.site,'Show November reference')+' · '+at('countries',t.code,'Area coverage')):warn('Absent from the November public list. No closure inferred.'))+
   (s?grid([['July → November',km(s.distance_m)],['Initial bearing',(+s.bearing%360).toFixed(2)+'°'],['Land hits',s.land_before+' → '+s.land_after]]):r&&t.added==='1'?p('Absent in July. This ID '+(t.versions==='1 2'?'also appears in September 2025.':'first appears here in November.')):'')+
   local(t)+h('Source history')+t.history.slice().reverse().map(history).join('')+
   (t.key==='ICMM07721'?p('A corrupted minus sign in July is interpreted as − for distance calculations. See the original strings above.'):'')+
   (refs.length?h('Other references')+nav(refs.map(v=>map(v.record,v.record+' · '+v.name)))+p(file('controls','Recalculate separations')):'')+
   (n?h('Nearby core records')+p(n.within_km+' within 1 km · '+n.within_10km+' within 10 km. '+(n.closest?'Nearest '+map(n.closest)+' · '+km(n.metres)+'. ':'')+'This screen uses 781,907 main positions. Proximity does not establish identity.'):'')+
   p('ICMM may average grouped positions. Confidence reflects contributing sources. Grouping, commodity and confidence rules can change. '+pdf('ed2',16,'Method')+' · '+file('entries','Rows'))+
   browse()
 }
 function collars(t){
  const z=d.collars.find(v=>v.key===t.key),checks=d.controls.filter(r=>r.ref===t.key)
  function plot(){
   const x=v=>25+262*(v.east-282500)/3500,y=v=>131-262*(v.north-4886000)/3500
   const points=d.collars.map(v=>'<a aria-label="'+esc(v.key)+'" href="#registers/nile/collars/'+v.key+'"><circle cx="'+x(v)+'" cy="'+y(v)+'" r="3" fill="'+teal+'"/></a>').join('')
   return svg('2015 drill collars. North is up. Coincident positions can be selected from the list.',178,txt(15,21,'N ↑   '+t.key,gold)+points+
    '<circle cx="'+x(z)+'" cy="'+y(z)+'" r="6" stroke="'+gold+'" stroke-width="2" fill="none" pointer-events="none"/>'+line(25,156,25+262/3.5,156)+txt(108,160,'1 km · NAD83 / UTM 20N'))
  }
  return h('East Kemptville · '+t.key)+p(site('ICMM05062','Compare three published positions'))+plot()+
   warn('The printed east and north columns appear reversed. The trial interpretation follows the plan axes. These are drill collars, separate from any pit marker.')+
   grid([['Printed E / N',t.printed_E+' / '+t.printed_N],['Trial E / N',z.east+' / '+z.north],['Latitude',z.lat],['Longitude',z.lon],['Dip in table',t.dip+'°'],['End of hole',t.EOH_m+' m'],...checks.map(v=>[versions[v.edition],km(v.metres)])])+
   p('NAD83, zone 20 · '+pdf('east',80,'Survey')+' · '+pdf('east',85,'Table 10.3')+' · '+pdf('east',86,'Plan')+' · '+file('drills','Printed fields'))
 }
 function duo(t){
  const v=d.stages.find(r=>r.stage===t.stage)
  const rows=d.fluids.map((q,i)=>{
   const y=48+i*25,c=q===t?gold:teal,x=n=>88+(n-100)*.7
   return '<a href="#registers/nile/duo/'+q.key+'" aria-label="'+q.key+'"><rect x="1" y="'+(y-12)+'" width="318" height="24" rx="4" fill="'+(q===t?'#213e59':'transparent')+'"/>'+
    txt(7,y+4,q.stage+' · '+(q.kind==='CO2-H2O'?'CO₂':q.kind),c)+q.Th_C.split(' / ').map(s=>{const [a,b]=s.split('-');return line(x(+a),y,x(+b),y,c,5)}).join('')+'</a>'
  })
  return h('Duobaoshan–Tongshan · quartz')+p(site('ICMM06893','Examine position evidence')+' · '+at('isotope','DBS039','Raman and isotope evidence'))+
    svg('Homogenization intervals by stage. Select a row.',242,[100,200,300,400].map((a,i)=>txt(88+i*70,19,a+'°C',teal,'middle')+line(88+i*70,26,88+i*70,235)).join('')+rows.join(''))+
    h('Stage '+t.stage+' · '+v.assemblage)+p(esc(v.observation)+' '+esc(v.at)+'.')+
    grid([['Inclusion group',t.kind],['Homogenization °C',t.Th_C],['wt% NaCl equiv.',t.salinity_wt_NaCl_eq],['Density g/cm³',t.density_g_cm3],['Estimated formation °C',v.estimated_C],['Stage pressure MPa',v.estimated_MPa]])+
    p(esc(t.note))+
    p('THMS-600 · temperatures in quartz. Salinity is inferred from phase changes. The formation estimates apply to stages. Neither the salinities nor temperatures are paired individual analyses.')+
    warn('About 555 inclusions are mentioned. The cited Table 2 could not be found in the 11-page paper. Intervals come from §4.2 and include some secondary fluids.')+
    p(paper(4)+' · '+paper(5)+' · '+paper(6)+' · '+paper(10)+' · '+file('fluids','Intervals'))
 }
 function isotope(t){
  const q=d.oxygen.find(v=>v.key===t.key)
  return h(t.key+' · stage '+t.stage)+p(at('duo',t.stage==='I'?'D1':'D6','Compare quartz populations'))+
   grid([['Table 1 row',t.row],['Calibration °C',t.T_C],['Quartz δ¹⁸O',t.quartz_O18],['Inclusion water δD',t.water_D],['Derived water δ¹⁸O',t.calc_water_O18],['Linear replay',q.linear],['Ratio replay',q.ratio]])+
   p('‰ VSMOW · MAT-253, Beijing. Oxygen was measured in quartz. The authors calculate water oxygen. Subtracting 3.306 × 10⁶ / T² − 2.71 from quartz at T in kelvin reproduces all ten entries after rounding.')+
   warn('The calculated water range in the prose extends beyond Table 1. The calibration temperatures are assumptions. They do not give individual homogenization measurements.')+
   h('Raman spectra · Fig. 5')+grid(d.raman.map(v=>[v.panel+' · '+v.sample,v.phase+' · '+v.labels+' · '+v.cm_inverse+' cm⁻¹']))+
   p('Renishaw RM-1000 · 514 nm. Figure order follows the caption. DBS039 occurs twice in the figure and once in Table 1. The ID does not tie an isotope value to one inclusion. Raman labels identify components without concentrations.')+
   p(paper(6)+' · '+paper(7)+' · '+file('oxygen','Oxygen replay')+' · '+file('raman','Panel labels'))
 }
 function barun(t){
  return h('Barun-Kholba · Central zone')+
   p('The team sampled inside adit 6 and on the dumps of adit 8. Mineralized gneiss is cut by quartz veins. The authors interpret four stages from textures and mineral chemistry.')+
   nav(d.barun.map(r=>at('barun',r.key,(r===t?'● ':'')+r.stage)))+
   h(t.stage+' · '+t.association)+p(esc(t.evidence)+' '+esc(t.constraint)+'.')+
   warn('The paper pools two sample settings. No portal coordinates or stage-by-adit assignments. The temperature estimates come from solid phases. No fluid measurements are assigned here.')+
   p(pdf('bar',173,'Samples and methods')+' · '+pdf('bar',174,'Figure 1 and text')+' · '+file('barun','Growth sequence'))+
   h('Which Kholba?')+
   p(link(url('mine.html'),'Rosnedra')+' places Barun about 5 km west of Zun. It reports discovery in 1961, mining from April 2001 and suspension in 2003. The ICMM group name includes Barun. Each of these older Zun positions gives a different separation from that reference.')+
   grid(d.sayan.map(r=>[r.reference,km(r.distance_m)+' · '+r.bearing+'°']))+
   p(site('ICMM13353','Buryatzoloto editions')+' · '+anchor('registers/sayan/positions','Review Zun positions')+' · '+file('sayan','Distances'))+
   p('The 15 observations from grey quartz at the 1,490 m level belong to Zun. '+pdf('zun',21,'Damdinov et al. · table 6')+' · '+anchor('registers/sayan','Inclusion evidence'))
 }
 return {coverage,sources,tabs:{
  barun:['Barun',d.barun,t=>t.stage,barun,'B1'],
  facilities:['ICMM',d.index,t=>t.name,record,'ICMM05062'],
  bearings:['Moves',[{key:'All'}],()=> 'July → November',overview,'All'],
  held:['Held',d.index.filter(t=>t.hold),t=>t.name,record,'ICMM05062'],
  collars:['Collars',d.drills,t=>t.start,collars,'EKAV-15-016'],
  duo:['Cu–Mo',d.fluids,t=>t.stage+' · '+t.kind,duo,'D1'],
  isotope:['Raman',d.isotopes,t=>'Stage '+t.stage,isotope,'DBS039']
 }}
}
