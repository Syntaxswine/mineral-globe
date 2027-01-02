// The numbered table, the Mahd plan and the UTM drill grid have different precision.
const hijazLayer=(()=>{
 const entries=new Map()
 const tests={'':'All map references',historical:'1972 · survey rows',pits:'Described workings',shared:'Shared coordinates',plan:'Mahd · printed positions',drills:'Exploration holes'}
 function add(rows){
  entries.clear()
  for(const group of ['workings','anchors','drills']){
   for(const t of hijazData[group]){
    if(t.hold)continue
    const type=group==='workings'?t.kind==='Pits'?'Described workings':t.kind:group==='drills'?'Exploration hole':'Plan reference'
    const note=group==='workings'?'Historical survey · whole minutes':group==='drills'?'UTM · assumed datum':'Mahd adh Dhahab · figure 2'
    entries.set(t.key,{t,group,type,note})
    rows.push([+t.lon,+t.lat,t.name,'Saudi Arabia',type,t.area||'',note,t.key])
   }
  }
 }
 function passes(k,v){
  const {t,group}=entries.get(k)
  if(!v)return true
  return v==='pits'?t.kind==='Pits':v==='shared'?!!t.same_minute:group===({historical:'workings',plan:'anchors',drills:'drills'})[v]
 }
 function words(k){
  const {t,type,note}=entries.get(k)
  return [k,t.name,type,note,t.reading,t.source,t.area].join(' ')
 }
 const route=k=>entries.get(k).group+'/'+k
 function card(k){
  const {t,type,note,group}=entries.get(k)
  const desc=group==='workings'?t.reading:group==='drills'?t.area+' · '+t.length_m+' m drilled. The alternative datum shifts this point by '+t.offset_m+' m.':'Printed position on the 1983 plan. The shaft and quarry are shown separately on paper.'
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(k+' · '+type+' · '+note)+'</p><p>'+esc(desc)+'</p>'+
   (t.same_minute?'<p>Also here · '+esc(t.same_minute)+'</p>':'')+
   '<button class="mineAction" data-sh="hijaz/'+route(k)+'">Inspect the survey ↗</button>'
 }
 return {add,words,passes,tests,card,route,has:k=>entries.has(k)}
})()
function hijazView(focus,{go,repo,pick}){
 const d=hijazData,[tab='workings',id]=focus?focus.split('/'):[]
 const jump=(k,s,on=false)=>go('hijaz/'+k,s,on)
 const map=(k,s='Find on Earth')=>go('map/'+k,s+' ↗')
 const file=(k,l)=>link(repo+'Hijaz-'+k+'.csv',l)
 const pdf=(key,n)=>{
  const t=d.sources.find(r=>r.source===key)
  return link(t.url+'#page='+n,t.title+' · PDF '+n)
 }
 const p=s=>'<p>'+s+'</p>',head=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v||'—'))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(title,h,a)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;border-radius:10px;background:#071a26;fill:#d0ddeb;font:11px system-ui">'+a+'</svg>'
 const txt=(x,y,s)=>'<text x="'+x+'" y="'+y+'">'+esc(String(s))+'</text>'
 const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const mint='#60e0cb',gold='#ffc56f'
 const labelled=(a,f)=>a.map((r,i)=>({...r,key:f(r,i)}))
 const dm=s=>s?s.slice(0,2)+'°'+s.slice(2,4)+'′ N '+s.slice(5,7)+'°'+s.slice(7)+'′ E':''
 function residual(t,m){
  // East and north kilometres relative to the printed table position.
  const alt=m.alternative?[35+43/60,27+35/60]:null
  const span=Math.max(2,Math.ceil(+m.gap_km))
  const unit=65/span
  const point=([lon,lat])=>[160+unit*(lon-t.lon)*111.195*Math.cos(t.lat*Math.PI/180),86-unit*(lat-t.lat)*111.195]
  const [x,y]=point([m.map_lon,m.map_lat])
  return svg('Relative location of survey symbol and printed coordinates, north up',182,
   '<path stroke="#34505d" d="M160 17V155 M30 86H290"/>'+
   '<path stroke="#c6dadb" stroke-dasharray="3 3" d="M160 86L'+x+' '+y+'"/>'+
   txt(8,18,'N ↑')+dot(160,86,4,gold)+(alt?dot(...point(alt),4,'#db9bf9'):'')+
   '<circle cx="'+x+'" cy="'+y+'" r="6" fill="none" stroke="'+mint+'" stroke-width="2"/>'+
   '<path stroke="#c6dadb" d="M18 154v5h65v-5"/>'+txt(23,174,span+' km'))+
   p('Amber · table. Mint ring · mapped symbol.'+(alt?' Violet · second printed position.':''))
 }
 function survey(t){
  const m=d.marks.find(v=>v.key===t.key),leads=d.leads.filter(v=>v.key===t.key)
  const near=d.workings.filter(v=>v.key!==t.key&&v.dm&&v.dm===t.dm)
  return head(t.name)+p(esc((t.kind==='Pits'?'Described workings':t.kind)+' · '+t.reading))+
   (t.hold?warn('Off map · '+t.hold):map(t.key))+
   (near.length?p('Same printed minute · '+near.map(r=>jump('workings/'+r.key,r.name)).join(' ')):'')+
   grid([['Table position',dm(t.dm)],['Earlier account',t.source],['Samples',t.samples],['Au · oz/ton',t.Au_oz_ton],['Ag · oz/ton',t.Ag_oz_ton],[t.element+' · %',t.percent]])+
   p('Reported assays may refer to selected samples or groups. Blank cells have no assigned result. '+pdf('hijaz',t.page)+' · strip '+esc(t.strip))+
   (m?head('Where did the cartographer put it?')+residual(t,m)+p('Figure 1 symbol to table position · '+m.gap_km+' km. Whole minutes can hide more than one working.')+
    (m.alternative?warn(dm(m.alternative)+' is also printed. The symbol is '+m.alt_gap_km+' km from this second choice. A map symbol cannot establish the site alone.'):'')+
    p(pdf('plate',1)+' · '+file('marks','Symbols')+' · '+file('controls','Grid checks')):'')+
   (leads.length?head('Other names to investigate')+p('GeoNames · nearest, within 5 km or matching a name. No identities assigned.')+
    leads.map(v=>p(map(v.target,v.label)+' · '+v.km+' km'+(v.exact?' · name match':''))).join('')+p(file('leads','All comparisons')+' · '+link('https://www.geonames.org/','GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')):'')+
   p(jump('workings/HJ-1','Jibba’s two positions')+' '+jump('workings/HJ-17','Names 194 km apart'))
 }
 function plan(t){
  const x=a=>25+(a-500)*.264,y=a=>15+(a-95)*.245
  const marks=d.anchors.map(v=>dot(x(v.x),y(v.y),4,t.key===v.key?gold:mint)+txt(x(v.x)+7,y(v.y)+3,v.name))
  for(const [a,b,name]of [[1009,273,'Main shaft'],[809,323,'Quarry label']])marks.push(dot(x(a),y(b),3,'#9caaba')+txt(x(a)+6,y(b)+4,name))
  return head('Mahd adh Dhahab · '+t.name)+svg('Locations on the printed plan, schematic',276,marks.join(''))+
   p('Amber · selection. Mint · other printed coordinates. Grey · paper only. '+pdf('mahd',7))+
   map(t.key)+grid([['N · DMS',t.N],['E · DMS',t.E],['Two-point fit misses by',t.omitted_m+' m']])+
   warn('Using the other two labels to predict this one tests the plan. Errors are too large to locate the shaft or quarry reliably.')+
   d.distances.filter(r=>r.anchor===t.key).map(r=>p(map(r.id,'MRDS '+r.id)+' · '+r.km+' km from this label')).join('')+
   p(file('fits','Three fits')+' · '+file('distances','Distances')+' · '+jump('thermal/R-1-81A-1','Quartz generations'))
 }
 function drill(t){
  return head(t.name+' · '+t.area)+p(map(t.key))+
   warn('Exploration only. Zone 37N is inferred from the regional map. The working display assumes WGS 84. The datum remains open.')+
   grid([['North / east · printed',t.N+' / '+t.E],['Elevation',t.elev_m+' m'],['Azimuth / dip',t.az_deg+'° / '+t.dip_deg+'°'],['Drilled',t.length_m+' m'],['WGS 84 test',t.lat+' N '+t.lon+' E'],['Ain el Abd test',t.ain_lat+' N '+t.ain_lon+' E'],['Separation',t.offset_m+' m']])+
   p('The 16 lengths sum to 4,492.80 m. The survey narrative gives 4,492 m. '+pdf('jica',41)+' · '+pdf('jica',2)+' · '+pdf('j1',3))+
   p(jump('samples/K9030301','Check UAD-6 no. 17')+' · A shared number cannot tie it to MJSU-6.')
 }

 function facilities(t){
  const a=d.facilities.filter(v=>v.facility===t.facility)
  return head(t.name)+p('USGS Yearbook · '+esc(t.entries))+warn('Name leads only. All 33 Saudi facility IDs remain unplaced in the Yearbook layer.')+
   a.map(v=>p(map(v.candidate,v.label+' · '+v.candidate)+' '+v.lat+' N '+v.lon+' E')).join('')+
   p(link(repo+'Yearbook.csv','Facility records')+' · '+file('coverage','Country gaps'))+
   (t.facility==='SAU0056'?p(jump('anchors/HJM-1','Read the Mahd plan')+' '+jump('samples/K9030308','988 m sample')):'')+
   (t.facility==='SAU0036'?p(jump('samples/K9030307','Stockpile sample')):'')
 }
 function sample(t){
  const a=d.inclusions.filter(v=>v.sample===t.sample)
  const checks=d.checks.filter(v=>v.sample===t.sample)
  const diff=checks.filter(v=>v.status!=='agrees')
  const pairs=a.filter(v=>v.pair==='yes')
  const x=v=>31+(v-75)*.95,y=v=>143-v*6.7
  const plot=svg('Same-inclusion pairs for '+t.sample,180,
   [0,5,10,15,20].map(v=>txt(9,y(v)+4,v)+'<path stroke="#294353" d="M31 '+y(v)+'h266"/>').join('')+
   [100,200,300].map(v=>txt(x(v)-8,158,v)).join('')+txt(110,174,'Th · °C')+
   pairs.map(v=>dot(x(+v.Th_C),y(+v.NaCl_eq_wt_pct),3,mint)).join(''))
  const rows=a.map(r=>'<tr><th scope="row">'+link(d.sources.find(s=>s.source==='p13').url+'#page='+r.page,r.inclusion)+'</th><td>'+esc(r.Th_C||'—')+'</td><td>'+esc(r.ice_below_0_C||'—')+'</td><td>'+esc(r.NaCl_eq_wt_pct||'—')+'</td></tr>')
  return head(t.area+' · '+t.sample)+p(esc(t.matrix)+' · quartz · '+t.readings+' inclusions · '+t.pairs+' numeric pairs')+
   (t.note?warn(t.note):'')+(pairs.length?plot+p('Vertical · wt% NaCl equivalent. Only numerical pairs in a single inclusion. Points can coincide.'):'')+
   p('The authors could not reliably separate primary and secondary inclusions. Temperatures are homogenization readings. No trapping pressure or full fluid composition follows from these pairs. '+pdf('p12',2)+' · '+pdf('p12',3))+
   head('Does the summary reproduce?')+p('Printed count, extremes, mean and sample deviation when available. Row '+t.summary_row+' in '+pdf('p12',5)+' and '+pdf('jica',23)+'.')+
   grid([['Th · °C',t.th],['NaCl eq · wt%',t.salt]])+
   (diff.length?diff.map(r=>warn((r.column==='Th_C'?'Th':'Salinity')+' · '+r.stat+' · '+r.status+'. Printed '+r.summary+', recomputed '+r.appendix+'.')).join(''):p('All reported cells agree within display precision.'))+
   p(file('checks','All recalculations')+' · '+pdf('full2',22))+
   head('Each row is one inclusion')+p('Select an ID to open the scan. Ice is the positive depression below 0 °C. Salt is the reported wt% NaCl equivalent. A dash means no value.')+
   '<table style="width:100%;font-variant-numeric:tabular-nums"><thead><tr><th>ID</th><th>Th °C</th><th>Ice °C</th><th>Salt</th></tr></thead><tbody>'+rows.join('')+'</tbody></table>'+
   p(file('inclusions','Shape, fluid phase & remarks')+' · '+file('strips','Scan fingerprints'))+
   p(jump('samples/K9030307','Jabal Sayid')+' '+jump('samples/K9030103','West Hill')+' '+jump('samples/K9030309','Unpaired Mahd'))
 }
 function editions(t){
  return head('Mahd · sample '+t.sample)+p(esc(t.material)+' · Table 3, row '+t.row)+
   (t.water_D_per_mil?grid([['Inclusion water δD',t.water_D_per_mil+'‰'],['Th · °C',t.Th_C]])+p('Attribution to water · '+pdf('gold78',34)+' · '+pdf('gold79',35)):'')+
   p('Printed columns in order · δ¹⁸O q, δ¹⁸O c, δ¹³C c, δD. Check the material description before using a column.')+
   grid([['1978',t.of78],['1979',t.of79]])+p(pdf('gold78',42)+' · '+pdf('gold79',32))+
   (t.changed?warn('15.66 moved from the carbonate column to quartz. The carbon value stayed in place. These are two editions of one observation.'):p('Both editions agree for this row.'))+
   warn('δD in chlorite is distinct from inclusion water. The study-wide salinity interval cannot be assigned to either named quartz sample.')+
   p(jump('editions/L16','64105')+' '+jump('editions/L17','64120')+' '+jump('editions/L9','Chlorite')+' '+jump('growth','Growth sequence'))
 }
 function sequence(t){
  const x=v=>131+(v-370)*.59
  const tracks=d.bars.map(r=>{
   const y=22+18*r.row
   return (r.segment==='1'?txt(6,y+3,r.row==='10'?'Ag sulfosalt ?':r.name):'')+
    '<path stroke-width="4" stroke-linecap="round" stroke="'+(+r.left<412?mint:gold)+'" d="M'+x(+r.left)+' '+y+'H'+x(+r.right)+'"/>'
  })
  return head('Mahd · mineral growth')+svg('Relative bars in Luce et al. Table 1',291,txt(124,16,'Early')+txt(262,16,'Late')+tracks.join(''))+
   p('Relative graphic positions. Bar length gives no duration. The uncertain silver mineral is pyrargyrite or polybasite. Vein types in this chart have no assumed correspondence to the 1983 stages. '+pdf('gold79',29)+' · '+file('bars','Bar positions'))+
   head(t.locator)+p(esc(t.reading)+' '+pdf(t.source,t.page))+p(jump('thermal/R-2-81','Check the 135 °C reading'))
 }
 function thermal(t){
  const a=d.oxygen.filter(r=>t.ordinals.split(' ').includes(r.ordinal))
  return head(t.sample+' · '+t.relation)+p((t.Th_C==='none'?'No workable inclusions':'Th · '+esc(t.Th_C)+' °C')+' · Table 5 row '+t.row+' · '+pdf('mahd',23))+
   (a.length>1?warn('Both stages are possible. Neither receives this temperature.'):'')+
   a.map(r=>grid([['Stage',r.stage],['Quartz δ¹⁸O · ‰ SMOW',r.quartz_O18_SMOW_per_mil],['Table 4 · reading '+r.ordinal,r.context]])).join('')+
   p('Oxygen was measured in quartz. Even a stage match does not identify an individual inclusion. '+pdf('mahd',21)+' · '+file('oxygen','All 15 readings'))+
   p('Liquid-rich primary inclusions · modified Chaix Meca stage. No measured salinity from these rows. '+pdf('mahd',22)+' · '+pdf('mahd',24))+
   p(jump('thermal/R-1-81A-1','Stage 1')+' '+jump('thermal/R-1-81A-2','Stage 2')+' '+jump('thermal/R-2-81','Unassigned'))
 }
 const tabs={
  workings:['Survey',d.workings,r=>r.name+(r.hold?' · held':''),survey,'HJ-17'],
  anchors:['Mine plan',d.anchors,r=>r.name,plan],
  drills:['Drilling',d.drills,r=>r.name+' · '+r.area,drill],
  facilities:['Mine names',labelled(d.facilities.filter((v,i,a)=>a.findIndex(q=>q.facility===v.facility)===i),v=>v.facility),r=>r.name,facilities,'SAU0056'],
  samples:['Inclusions',labelled(d.samples,r=>r.sample),r=>r.area,sample],
  editions:['Water δD',labelled(d.editions,r=>'L'+r.row),r=>r.sample,editions,'L16'],
  growth:['Growth',labelled(d.growth,(r,i)=>'G'+(i+1)),r=>r.locator,sequence],
  thermal:['Quartz stages',labelled(d.thermal,r=>r.sample+(r.stage==='-'?'':'-'+r.stage)),r=>r.relation,thermal,'R-1-81A-1']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,rows,desc,fn,start]=tabs[tab],chosen=rows.find(t=>t.key===id)||rows.find(t=>t.key===start)||rows[0]
 $('shBody').innerHTML='<section id="hijazPanel" style="overflow-wrap:anywhere"><h3>Saudi Arabia · From workings to trapped water</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  p('<a href="#hijaz">Explore 77 map references ↗</a> · 58 descriptions, three plan labels and 16 exploration holes. 14 descriptions held.')+
  pick('hijazEntry',label,rows.map(t=>[t.key,t.key+' · '+desc(t)]),chosen.key)+'<div id="hijazReading"></div>'+
  p(link(repo+'Hijaz.md','Methods & limits')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('hijazEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('hijazReading').innerHTML=fn(t)+p(file(tab,'Data table')+' · <a href="#registers/hijaz/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
