function orebodyView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['portals']
 const arg=route
 const u=orebodyData.urls,cache={}
 function data(k){
  const [fields,values]=orebodyData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={portals:"Entrances",titles:"Titles",quarters:"Emerald origins",fees:"Filings",windows:"54 areas",pairs:"Six pairs",events:"Textures",inclusions:"Río Frío",cunas:"Cunas",bukuka:"Bukuka"}
 const jump=(k,l,on=false)=>go('orebody/'+k,l,on)
 const csv=(k,l)=>link(repo+'Orebody-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>=40
  const search=searchable?'<label class="obFind">Find a record<input id="obQuery" type="search" placeholder="'+(tab==='fees'?'Title, town or material':'Name, number or mineral')+'" autocomplete="off"></label><small id="obCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const cap=['titles','fees'].includes(tab)?80:rows.length
  let filtered=rows.slice(0,cap)
  if(!filtered.includes(current))filtered=[current,...filtered.slice(0,cap-1)]
  $('shBody').innerHTML='<section id="orebodyPanel"><h3>Colombia & overprints</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('obPick',label,filtered.map(t=>[t[key],name(t)]),current[key])+'</div><div id="obRead"></div>'+p(link(repo+'Orebody.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('obPick')
  const report=n=>{if(searchable)$('obCount').textContent=n+' of '+rows.length+' records'+(n>cap?' · showing '+cap+' · refine search':'')}
  report(rows.length)
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('obQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(' ')))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    const found=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    report(found.length)
    filtered=found.slice(0,cap)
    sel.parentElement.parentElement.innerHTML=pick('obPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('obPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length){if(sel.selectedIndex<0)sel.selectedIndex=0;paint()}
    else $('obRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('obRead'),permalink=s=>p('<a href="#registers/orebody/'+tab+'/'+esc(sel.value+s)+'">Direct link</a>')
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const nav=(k,s)=>jump(k,s)
 const site=k=>jump('titles/'+k,k)
 const portal=r=>jump('portals/'+r.key,'BM '+r.index+' · '+r.name)
 const inspect=r=>pdf('notice',r.page,'Observation · PDF '+r.page)+' · '+pdf('notice',r.repeat,'Repeat · '+r.repeat)
 function plan(r){
  const x=v=>40+.2*v,y=v=>312-.2*v
  const colors={'122-95M':mint,'EDL-112':blue,'GIF-121':'#d7a9ff','HFN-151':'#a1bcc9'}
  let art=data('shapes').map(s=>'<polygon points="'+JSON.parse(s.offsets).map(([a,b])=>x(a).toFixed(2)+','+y(b).toFixed(2)).join(' ')+'" fill="'+colors[s.process]+'" fill-opacity=".14" stroke="'+colors[s.process]+'" stroke-width="1"/>').join('')
  art+=txt(125,59,'HFN-151',colors['HFN-151'])+txt(230,73,'GIF-121',colors['GIF-121'])+txt(56,172,'122-95M',mint)+txt(200,155,'EDL-112',blue)
  art+=txt(307,30,'N')+line(311,36,311,72,'#e1f4ff')+line(311,36,306,44,'#e1f4ff')+line(311,36,316,44,'#e1f4ff')
  art+=line(40,329,90,329,mint,3)+txt(100,333,'250 m')+txt(202,333,'Grid north')
  const shifts=[[-15,-8],[10,6],[10,7],[10,8],[-17,4],[10,6],[-18,4],[10,6],[-7,-12],[-24,14],[-22,2],[12,6],[12,0]]
  for(const t of data('portals')){
   const a=x(t.east-4871800),b=y(t.north-2179800),[i,j]=shifts[t.index-1],hot=t===r,col=t.hold?amber:'#dcecf5'
   art+='<a href="#registers/orebody/portals/'+t.key+'" aria-label="'+esc(t.name)+'"><circle cx="'+a+'" cy="'+b+'" r="9" fill="#000000" fill-opacity="0"/>'+
    (hot?'<circle cx="'+a+'" cy="'+b+'" r="8" fill="none" stroke="'+mint+'" stroke-width="2"/>':'')+
    '<circle cx="'+a+'" cy="'+b+'" r="3.6" fill="'+col+'" stroke="#091721"/>'+txt(a+i,b+j,t.index,col)+'</a>'
  }
  return svg('Portal '+r.index+' selected. Clipped WebGIS title outlines and all 13 inspection points. Amber marks withheld points.',345,art)
 }
 if(tab==='portals'){
  show(p('San Pablo de Borbur · Boyacá, Colombia. Inspectors recorded 13 entrances on 22–25 October 2024. Select a number to compare it with the title boundaries.'),'Inspection point',data(tab),'key',r=>'BM '+r.index+' · '+r.name+(r.hold?' · held':''),'CEB-10',r=>{
   const comparison=r.entry_m?title('Where does the tunnel cross?')+table([['Reported distance',(r.index==='9'?'About ':'')+r.entry_m+' m'],['Straight line to 122-95M',r.straight_m+' m'],['Starting azimuth',r.azimuth+'°']])+p('A straight, level line from the printed grid position is a sensitivity check. A tunnel can slope or turn. The traverse and the boundary at survey date are still needed.'):''
   return title(r.name+' · '+r.verdict)+p(esc(r.scope))+(r.hold?warn('Off globe · '+r.hold):p(globe(r.key)))+
    plan(r)+p('Ring marks selection. Amber points stay off the globe. Outlines show a later title snapshot. No underground route is inferred.')+p(site('COT-'+r.grid_title)+' · '+inspect(r))+
    comparison+table([['Grid E / N · m',r.east+' / '+r.north],['DMS · latitude / longitude',r.printed_N.split('Origen')[0]+' N / '+r.printed_W.split('Origen')[0]+' W'],['Printed elevation',r.elevation],['Coordinate difference',(+r.residual_m?r.residual_m+' m':'< 1 mm')],['Nearest title edge',r.nearest_m+' m']])+
    p('Agreement after EPSG 9377 conversion measures transcription consistency. Survey accuracy is unknown.')+p(csv('shapes','Clipped outlines')+' · '+csv('portals','All observations'))
  })
 }
 const feeLabel=t=>t.period+' · '+t.process+' · '+t.material+' · '+t.town
 const fee=t=>jump('fees/'+t.key,feeLabel(t))
 if(tab==='titles'){
  show(p('5,317 Colombian title interiors on the globe. Search all 7,081 records, including held cases. A title can cover several workings or none.'),'Mining title',data(tab),'key',r=>r.name+(r.hold?' · held':''),'COT-122-95M',r=>{
   const rs=data('rucom').filter(t=>t.key===r.key),ok=rs.filter(t=>t.decision==='Three fields'),fs=data('fees').filter(t=>t.title===r.key)
   const mouths=data('portals').filter(t=>t.grid_title===r.key)
   const context=r.key==='COT-122-95M'?title('Coscuez · COL0034')+p('The facility link is to the operation. The inspection records a reference to Fura Gems. ANM names Coscuez S.A. as titleholder. In March 2026 ANM required action on rising mine water. Current extraction and water levels are unresolved.')+
    p(pdf('notice',81,'Fura reference')+' · '+pdf('notice2',1,'Titleholder')+' · '+pdf('notice2',15,'Water · §2.2b')+' · '+jump('portals/CEB-10','Boundary test')):
    r.key==='COT-121-95M'?p(pdf('puerto',1,'Puerto Arturo · ANM')+' · A Muzo address alone cannot identify the full extent of the USGS Muzo facility.'):
    r.key==='COT-EDL-112'?p(pdf('notice',87,'Inspection')+' · EDL-112 and the adjacent Coscuez contract are separate titles.'):''
   return title(r.name)+p(esc(r.translated||r.material||'Material unspecified'))+(r.hold?warn('Off globe · '+r.hold):p(globe(r.key)))+context+
    table([['Edition',r.edition],['Earliest comparison · hits',r.first_count],['Hosted stage',r.hosted_stage],['WebGIS stage',r.web_stage],['Stage / status on file',r.stage+' / '+r.state],['Plan (PTO / PTI)',r.plan],['Environmental instrument',r.environment],['Listed municipalities',r.municipalities],['Point · DANE',r.point+' · '+r.dane],['Centroid offset · m',r.offset_m],['Area · reported / calculated ha',r.ha+' / '+r.measured_ha],['Original material',r.material]])+
    p(link(u[r.file],r.file+' · feature '+r.feature)+' · '+csv('history','Earlier versions')+' · '+csv('places','Town checks'))+
    (mouths.length?title('Entrances within the outline')+p(mouths.map(portal).join(' '))+p('Containment alone cannot identify the operator. Held positions are included for review.'):'')+
    title('Authorization and returns')+p(rs.length+' RUCOM rows under this code. '+ok.length+' also match the marker municipality and a listed material. Repetition can reflect multiple entries in the register.')+
    (rs.length?table(rs.slice(0,5).map(t=>['RUCOM '+t.row,t.material+' · '+t.town+' · '+t.decision])):'')+
    p(fs.length+' filings share the exact title code. Pooled returns stay separate. A missing return cannot establish inactivity.')+p(fs.slice(0,8).map(fee).join(' '))+
    p(csv('rucom','All RUCOM rows')+' · '+csv('fees','Filings')+' · '+csv('titles','Title checks'))+p('ANM Colombia · DIVIPOLA and RUCOM adaptations CC BY-SA 4.0 · DANE via geoBoundaries CC BY 4.0.')
  })
 }
 if(tab==='quarters'){
  const q=data(tab)
  show(p('ANM traces emerald origin from October 2016. Earlier filings can describe the place of sale or export. Some already list other towns.'),'Reporting quarter',q,'key',r=>r.period+' · '+r.rows+' filings','2016Q4',r=>{
   let chart='',n=0
   for(const t of q){
    const x=19+n++*5,b=122-1.6*t.rows
    if(t===r)chart+=line(x,15,x,127,amber,5)
    chart+=line(x,122,x,b,blue,3)
    if(+t.bogota)chart+=line(x,122,x,122-1.6*t.bogota,mint,3)
   }
   const files=data('fees').filter(t=>t.period===r.period&&t.material.startsWith('ESMERALDAS'))
   return title(r.period+' · '+r.era)+svg('Emerald filing counts by quarter. Bogotá in mint. Break at October 2016.',151,chart+line(111.5,12,111.5,126,amber,1)+txt(14,142,'2012')+txt(88,142,'Oct 2016',amber)+txt(285,142,'2026')+txt(139,25,'Bogotá',mint)+txt(210,25,'Other towns',blue))+
    p('Bogotá appears on 207 of 280 earlier emerald filings and none of 1,067 later ones. Counts track filings. The latest quarter may be partial.')+
    table([['Selected filings',r.rows],['Bogotá',r.bogota],['Town codes',r.towns],['Pooled',r.pooled],['Positive volume',r.positive]])+
    p(files.map(fee).join(' '))+p(link(u['roy.json'],'ANM notes')+' · '+csv('quarters','Quarterly counts'))
  })
 }
 if(tab==='fees'){
  show(p('All project-specific rows plus every pooled emerald row. Search 4,677 filings from 79,929 provisional returns. Values and payment categories follow the source.'),'Reported period',data(tab),'key',feeLabel,'P1-24650',r=>{
   return title(r.material+' · '+r.period)+table([['Process',r.process],['Municipality',r.town+' · '+r.dane],['Link',r.decision],['Volume as printed',r.printed+' '+r.unit],['Payment category',r.kind],['Payment as printed',r.payment]])+
    (+r.positive?p('A positive return does not locate extraction at an entrance. Cut, mounted and rough stones are distinct categories.'):warn('No positive volume on this row. A payment alone does not quantify output.'))+
    p((r.title?site(r.title):r.decision==='Pooled'?'Pooled · no title assignment':'No exact code in the compared titles')+
    (r.material.startsWith('ESMERALDAS')?' · '+jump('quarters/'+r.period.replace(' ',''),'Quarter context'):''))+
    p(link(u[r.file],r.file+' · row '+r.row)+' · '+csv('fees','Retained filings')+' · '+csv('funnel','All totals'))+p('ANM Colombia · adapted under CC BY-SA 4.0')
  })
 }
 const event=k=>data('events').find(t=>t.key===k)
 const pairLabel=t=>t.both.split(',')[0]+' / '+t.other.split(',')[0]
 const eventLabel=t=>t.a+(t.order==='No order'?' + ':' → ')+t.b
 const viewPair=t=>jump('pairs/'+t.key,pairLabel(t))
 if(tab==='windows'){
  show(p('Would the mineral names alone reveal an overprint? We checked three initial textures, an iron oxide follow-up and two comparisons across all 54 areas.'),'Mineral Layers area',data(tab),'key',r=>r.key+' · '+r.place+' · '+r.focus,'L01',r=>{
   const tests=data('tests').filter(t=>t.area===r.key)
   const leads=data('pairs').filter(t=>t.windows.split('|').includes(r.key))
   return title(r.place+' · '+r.focus)+p(r.sites+' eligible locality lists. '+r.pairs+' close comparisons within the same named parent locality.')+
    p('Read each line as lists containing both minerals / pairs sharing the first mineral / pairs listing the second on only one side.')+
    table(tests.map(t=>[eventLabel(event(t.event)),[t.both,t.same,t.switched].join(' / ')]))+
    (tests.some(t=>+t.uses_focus)?warn('At least one comparison uses the focus mineral itself. The test is not independent.'):'')+
    p(leads.length?leads.map(viewPair).join(' '):'No one-sided replacement signature in these comparisons. Missing reports and a missing starting mineral can both hide real events.')+
    p('Eight carbonate contrasts reduce to three pairs. A follow-up using hematite adds six contrasts at three more pairs. In all six pairs the second mineral appears on the longer list. None establish growth order.')+
    p(jump('pairs','Compare all six')+' · '+jump('events','Reference textures')+' · '+go('manto/windows/'+r.key,'Veins and sulfates')+' · '+go('lavra/windows/'+r.key,'List controls')+' · '+'<a href="#mineral-layers/overprint/'+esc(r.key)+'">View on Mineral Layers</a>')+
    p(csv('tests','All 324 tests')+' · '+csv('hits','Source rows')+' · '+csv('leads','Repeated comparisons'))
  })
 }
 if(tab==='pairs'){
  show(p('Carbonates in Norway and France. Iron oxides in Norway and Maine. Repeated use of a pair adds no independent field observation.'),'Distinct comparison',data(tab),'key',pairLabel,'299409',r=>{
   const a=event(r.event)
   return title((r.event==='oxide'?'Follow-up · ':'')+eventLabel(a)+' · '+r.distance+' m')+
    table([['Both listed',r.both],['MED row / minerals',r.row+' / '+r.n],['Second unlisted',r.other],['MED row / minerals',r.other_row+' / '+r.m],['Shared',r.shared]])+
    p(esc(r.note))+(r.key==='299409'?p(pdf('ivel',22,'Entries 62–64')+' · '+pdf('ivel',92,'Table 18 · column names')):'')+
    title('What would distinguish the alternatives?')+p(esc(r.test))+
    p(jump('events/'+r.event,'See the texture in Colombia')+' · '+go('lavra/pairs/'+r.pair,'Compare lists'))+
    p(r.windows.split('|').map(v=>jump('windows/'+v,v)).join(' '))+
    p(csv('pairs','Six pairs')+' · '+csv('hits','Locality rows'))
  })
 }
 if(tab==='events'){
  show(p('Start with a texture that establishes order. Compare what remains when the evidence is reduced to a list of names.'),'Reference observation',data(tab),'key',r=>r.place.split(' · ')[0]+' · '+eventLabel(r),'cut',r=>{
   const leads=data('pairs').filter(t=>t.event===r.key)
   return title(eventLabel(r)+' · '+r.order)+p(esc(r.observation))+p(pdf(r.file.slice(0,-4),r.page,r.locator))+
    p(esc(r.test))+p(leads.map(viewPair).join(' '))+
    p(r.file==='rj.pdf'?jump('inclusions','Río Frío inclusions'):r.file==='buk.pdf'?jump('bukuka/W','Bukuka · vein samples'):jump('cunas/CU9','Cunas · fluid population'))+
    p('The reference is local. No chemical or age assignment transfers to the six comparisons.')+details(r,'events')
  })
 }
 const host=t=>({gt:'Garnet',qz:'Quartz',calc:'Calcite'})[t.host]
 const type=t=>t.kind==='P'?'primary':'secondary'
 if(tab==='inclusions'){
  const rows=data(tab)
  show(p('Río Frío copper skarn · Payandé, Colombia. The 24 published readings include 18 primary and six secondary inclusions.'),'Table 2 · select a reading',rows,'key',t=>t.key+' · '+host(t)+' · '+type(t)+' · '+t.th+' °C','IF2-3',r=>{
   let plot=txt(9,17,'% NaCl')+txt(103,17,'Garnet',amber)+txt(162,17,'Quartz',mint)+txt(223,17,'Calcite',blue)
   for(let v=12;v<=27;v+=5){
    const y=182-(v-12)*9
    plot+=txt(8,y+4,''+v)+line(33,y,319,y,'#294656',1)
   }
   for(let v=100;v<=600;v+=100)plot+=txt(29+(v-100)*.54,200,''+v)
   for(const t of rows){
    const x=39+(t.th_C-100)*.54,y=182-(t.pct_NaCl-12)*9,c=({gt:amber,qz:mint,calc:blue})[t.host]
    plot+='<circle cx="'+x+'" cy="'+y+'" r="3.8" fill="'+(t.kind==='P'?c:'#112637')+'" stroke="'+c+'"/>'
    if(t.qualifier==='>')plot+=txt(x+6,y+4,'›',c)
    if(t===r)plot+='<circle cx="'+x+'" cy="'+y+'" r="8" fill="none" stroke="#ffffff"/>'
   }
   return title(host(r)+' · '+type(r)+' · '+r.th+' °C')+svg('Salinity against homogenization temperature. Selected row circled. Hollow symbols are secondary.',227,plot+txt(65,221,'Homogenization temperature · °C'))+
    p('Filled points are primary. Open points are secondary. The arrow marks a lower bound. Some readings overlap.')+
    (r.note?warn(r.note):'')+
    table([['Sample / line',r.sample+' / '+r.line],['Te / ice · °C',r.te+' / '+r.ice],['Th · °C',r.th],['Density · g/cm³',r.density],['Salinity · % NaCl',r.salt],['Binary ice check',r.binary],['Printed minus check',r.delta],['Associated · sample',r.association]])+
    p('All 22 quartz and calcite values agree within 0.008 percentage points with the binary ice calculation. This tests the arithmetic only. Garnet lies outside the check.')+
    p(pdf('rj',9,'Table 2 · row '+r.row)+' · '+pdf('rj',3,'Linkam THMS 600')+' · '+pdf('rj',r.host==='gt'?7:8,'Host ranges')+' · '+pdf('uf3',70,'Equation'))+p(jump('events/rim','Copper replacement'))+details(r,tab)
  })
 }
 if(tab==='cunas'){
  show(p('Cunas emerald mine · Maripí, Colombia. Nine summaries of primary inclusions. Each column has its own sample count.'),'Table 4 · variable',data(tab),'key',r=>r.label+' · n = '+r.n,'CU9',r=>{
   return title(r.label+' · '+r.unit)+table([['Source column',r.column+' · '+r.term],['Count',r.n],['Mean',r.mean],['Standard deviation',r.sd],['Range',r.low+' to '+r.high]])+
    p('The table gives a mean salinity of 40.5 wt% NaCl equivalent. The abstract says about 39. Density also differs between the abstract (1.03 g/cm³) and conclusion (1.06859 g/cm³).')+
    title('Which gas was detected?')+p('Raman identified CO₂, N₂ and CH₄ in quartz. Only CO₂ was detected in emerald. Saturation from the beryl host limits the other two determinations. Halite dominates the reported daughter salts.')+
    warn('These are population summaries. No individual salinity can be paired with an individual temperature here.')+
    p(pdf('cunas',12,'Table 4 & Raman')+' · '+pdf('cunas',4,'Chaix-Meca stage')+' · '+pdf('cunas',1,'Abstract')+' · '+pdf('cunas',16,'Conclusion'))+p(jump('events/cut','Read the vein contacts'))+details(r,tab)
  })
 }
 if(tab==='bukuka'){
  show(p('Bukuka · Transbaikalia. Two composite samples of vein material. These are solid assays. Neither sample has a published pit number in this table.'),'Table 1 · component',data(tab),'key',r=>r.key+' · '+r.first+' / '+r.second+' ppm','W',r=>{
   return title(r.key+' · samples 1 and 2')+table([['Sample 1 · ppm',r.first],['Sample 2 · ppm',r.second],['Printed ratio',r.printed],['Recalculated',r.ratio]])+
    (r.matches==='0'?warn('The printed ratio does not round from these two printed values. More precise original assays are unavailable.'):'')+
    p('Sample 1 has 3.65 times the tungsten but less bismuth than sample 2. The Ni ratio alone fails a rounding check on the printed values.')+
    title('Can we identify pit 18?')+p('The author visited in 2014. The map follows Ontoev (1974). The early and late specimens in Figure 6 have their own labels. No key connects those labels or these composites to pit sample 3/56 or to Buk-4.')+
    p(pdf('buk',4,'Map and methods')+' · '+pdf('buk',5,'Table 1 · column '+r.column)+' · '+pdf('buk',7,'Figure 6'))+
    p(jump('events/repeat','Compare generations')+' · '+link(repo+'Bukuka-trace.csv','1964 and 2019 trail'))+details(r,tab)
  })
 }
}
