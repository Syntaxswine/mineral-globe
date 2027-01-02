// Evidence for a map symbol, an operation and a sample can come from different editions.
function taimyrView(focus,{go,repo,pick}){
 const d=taimyrData,[tab='map',id]=focus?focus.split('/'):[],orange='#ffbc66',blue='#67d8eb',mint='#6ff1bd'
 const jump=(k,s,on=false)=>go('taimyr/'+k,s,on),point=(k,s)=>go('map/'+k,s+' ↗')
 const file=(k,s)=>link(repo+'Taimyr-'+k+'.csv',s)
 const src=(f,n,s)=>link(d.sources.find(r=>r.file===f).url+(n?'#page='+n:''),s)
 const pdf=(f,n,s)=>src(f+'.pdf',n,s)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>',head=s=>'<h4>'+esc(s)+'</h4>'
 const grid=(a)=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v||'—'))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,h,s)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;height:auto;max-width:420px;margin:12px auto;stroke:none;stroke-width:1;background:#071b26;color:#dceef3;border-radius:12px;font:11px system-ui;fill:currentColor">'+s+'</svg>'
 const text=(x,y,s,c='#c0d6df')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const line=(x,y,X,Y,c='#284658')=>'<path d="M'+x+' '+y+'L'+X+' '+Y+'" stroke="'+c+'" fill="none"/>'
 const dot=(x,y,r,c,b='none')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="'+b+'" stroke-width="1.5"/>'
 const lookup=k=>d.symbols.find(t=>t.key===k)||d.catalogue.find(t=>t.key===k)||d.editions.find(t=>t.key===k)
 const name=t=>t.label||t.name
 const route=k=>k.startsWith('N6-')?'map/'+k:'history/'+k
 const rows=k=>{
  const a=d.offsets.filter(v=>[v.origin,v.target].includes(k))
  return a.length?head('Compare positions')+p('Distance between reference points. A matching name or nearby position alone cannot establish identity.')+
   a.map(v=>{
    const key=v.origin===k?v.target:v.origin,r=lookup(key)
    return p((r?jump(route(key),name(r)+' · '+key):pdf('soviet',65,'1969 estimate · 69° N, 89° E'))+' · '+Number(v.km).toFixed(2)+' km')
   }).join(''):''
 }
 function intro(){
  return p('Three records share a town coordinate and list 1935 as first production. The maps separate two intrusions, and only one has a clear working-to-deposit link in the 2024 operating report.')+
   p(jump('map/N6-8','Norilsk I')+' · '+jump('map/N6-9','Norilsk II')+' · '+jump('history/DM-4520000107','District'))
 }
 function map(t){
  const x=r=>31+(+r.lon-88)*501,y=r=>14+(69.6-r.lat)*685
  const targets=d.offsets.filter(v=>v.origin===t.key).map(v=>lookup(v.target)).filter(v=>v&&!v.label)
  const towns=d.editions.filter(r=>r.key==='DM-4520000107')
  const russia=d.catalogue.filter(r=>r.key!=='RG-36105')
  const diagram=svg('Norilsk map symbols in relation to the older records, north up',358,
   [88,88.25,88.5].map(lon=>line(x({lon}),10,x({lon}),319)+text(x({lon})-11,334,lon+'° E')).join('')+
   [69.5,69.4,69.3,69.2].map(lat=>line(30,y({lat}),300,y({lat}))+text(1,y({lat})-3,lat)).join('')+
   targets.map(r=>line(x(t),y(t),x(r),y(r),'#76939e')+dot(x(r),y(r),3,'#162c35','#fff')).join('')+
   russia.map(r=>dot(x(r),y(r),4,mint)).join('')+
   towns.map(r=>dot(x(r),y(r),7,'none',orange)+line(x(r)-25,y(r)-11,x(r)-7,y(r)-3,orange)+text(x(r)-78,y(r)-10,'Town × 3',orange)).join('')+
   d.symbols.map((r,i)=>{
    const X=x(r),Y=y(r),c=r===t?'#fff':blue
    const [dx,dy]=[[-21,2],[-30,7],[0,-13],[13,6],[-5,19],[6,18],[-11,18],[-18,-4],[14,4],[14,4]][i]
    return (r===t?dot(X,Y,9,'none',orange):'')+
     '<rect x="'+(X-3)+'" y="'+(Y-3)+'" width="6" height="6" fill="'+c+'"/>'+text(X+dx,Y+dy,String(i+1),c)
   }).join('')+text(31,350,'N ↑   Latitude °N · approximate positions'))
  let note=''
  if(t.key==='N6-9')note=warn('Deposit symbol. The 1983 catalogue places it 7 km southeast of town. MAS calls it a producer. MRDS gives PROD N. Extraction here remains unresolved.')+
   p('The MRDS location note names Mertie. His printed position differs by 44.29 km from that database point. '+jump('history/DR0-M045645','Check the citation')+' · '+pdf('miro',22,'Discovery history')+' · '+pdf('likh',3,'Russian intrusion map'))
  if(t.key==='N6-8')note=p('N6 prints Zopolyarny. The 2024 operator links Zapolyarny to Norilsk‑1 and describes surface and underground mining. Two editions of federal passport А-1220 record Norilsk I.')+
   p(jump('history/RG-1443','1984')+' · '+jump('history/RG-53955','2018')+' · '+src('op.html',0,'Operator · northern portion')+' · '+jump('core/NP-29-W','Norilsk I core'))
  if(t.key==='N6-6')note=p('A 2007 mineral study places Medvezhy Ruchei at Norilsk I. Do not assume this symbol denotes a separately reported 2024 operation. '+pdf('spi',1,'Study area'))
  if(t.key==='N6-10')note=warn('The Gora Chernaya producer reference is a town point nearly 32 km away. The other archive entry gives Chernogorsk as a synonym. Keep both separate.')
  if(t.key==='N6-4'||t.key==='N6-3')note=warn('Names and locations diverge across the mine, deposit and town entries. None of the nearby records is silently relocated.')
  if(t.key==='N6-2')note=p(jump('growth/G2','Step through three generations of arsenides')+' · '+jump('fluids/F1','Calcite inclusions across the field'))
  if(t.evidence.includes('northern'))note+=p('The operator lists this mine among five working the Talnakhskoye and Oktyabrskoye deposits. Keep the group attribution. '+pdf('mines',25,'Mine boundaries and ore zoning'))
  return intro()+head(t.key+' · '+name(t))+diagram+
   p('Cyan squares · 2017 symbols. Amber ring · selection or town. Mint dots · selected catalogue entries. Lines connect archive comparisons.')+
   p(point(t.key,'Open this symbol')+' · <a href="#norilsk">All ten on Earth ↗</a>')+note+
   grid([['Map reading',t.kind],['Grid estimate',(+t.lat).toFixed(3)+'° N, '+(+t.lon).toFixed(3)+'° E'],['Printed grid',t.grid],['Symbol diagonal',(+t.symbol_diagonal_km).toFixed(2)+' km'],['8 km bar at grid scale',(+t.bar_as_grid_km).toFixed(2)+' km']])+
   warn('Approximate symbols. The printed scale and coordinate grid differ. Four northern symbols extend beyond the upper latitude line. Markers do not locate surveyed entrances.')+
   p(pdf('mines',23,'2017 · Fig. N6')+' · '+pdf('maps',59,'1995 · Fig. 3')+' · '+pdf('polar',2,'2003 · north')+' · '+src('ops.html',0,'2024 operations'))+
   rows(t.key)+p(file('offsets','Distances')+' · '+file('boxes','Source squares')+' · '+file('grid','Grid'))
 }
 function history(t){
  const k=t.key
  if(k.startsWith('RG-'))return head(t.name+' · '+t.edition)+
   grid([['Federal / local',t.federal+' / '+t.local],['Catalogue status',t.state],['Primary',t.main],['Additional',t.additional],['Approximate position',t.lat+' N, '+t.lon+' E']])+
   warn('The catalogue flags ±60 minutes. Its status concerns the document, not mine activity.')+
   p(src('p'+k.slice(3)+'.html',0,'Deposit passport entry')+' · '+file('catalogue','Five entries'))+rows(k)
  const repeated=d.editions.filter(v=>v!==t&&v.lon===t.lon&&v.lat===t.lat)
  const m=d.memos.filter(v=>v.key===k&&v.text)
  return head(t.name)+grid([['Edition',t.series.toUpperCase()+' · row '+t.row],['Coordinates',t.lat+', '+t.lon],['Reference or accuracy',t.reference],['Precision code',t.precision],['Materials',t.commodity],['Status / PROD',[t.status,t.prod].filter(Boolean).join(' / ')],['First production',t.first]])+
   (t.hold?warn(t.hold):p(point(k,'Open archive position')))+p(go('disc/sites/'+k,'Full archive entry and later IDs'))+
   (repeated.length?head('Same printed position')+repeated.map(v=>p(jump(route(v.key),v.key+' · '+name(v)))).join(''):'')+
   m.map(v=>p(esc(v.field+' · block '+v.block+' · '+v.text))).join('')+
   (k==='DR0-M045645'?warn('Mertie gives an approximate 69° N, 89° E. The database warns about seconds, but the discrepancy is much larger. The reason remains unresolved.'):'')+
   rows(k)+p(file('editions','All 34 records')+' · '+file('memos','Memo blocks')+' · '+file('repeated','Repeated positions'))
 }
 const holes={'NP-29':'Norilsk I','KZ-1713':'Talnakh','KZ-1799':'Talnakh','KZ-1879':'Kharaelakh','SG-28':'Lower Talnakh'}
 function core(t){
  const group=d.cores.filter(r=>r.hole===t.hole),x=v=>62+Math.log10(v)*46,y=h=>239-1.27*h
  const plot=(k,c)=>group.map(v=>{
   const s=v[k],limit=s.startsWith('<'),n=Number(s.replace('<','').trim())
   const X=x(n),Y=y(+v.height_m)
   return dot(X,Y,v===t?5:2.9,limit?'#071b26':c,v===t?'white':limit?c:'none')
  }).join('')
  return head(holes[t.hole]+' · '+t.hole+' · '+group.length+' samples')+
   svg('Platinum and palladium by height above the base of the intrusion. Horizontal logarithmic scale.',284,
    text(12,14,'Height above base · m')+text(222,14,'Pt',blue)+text(259,14,'Pd',orange)+
    [0,40,80,120,160].map(n=>line(34,y(n),300,y(n))+text(6,y(n)+4,n)).join('')+
    [1,10,100,1000,10000].map(n=>line(x(n),26,x(n),239)+text(x(n)-5,254,n)).join('')+
    line(34,y(t.height_m),300,y(t.height_m),'#acc5ca')+plot('Pd',orange)+plot('Pt',blue)+text(75,276,'Rock assay · ppb · log scale'))+
   p('White outline · selected height. Hollow points mark upper limits. Points can coincide. Rock chemistry cannot be used as an inclusion concentration.')+
   grid([['Sample',t.sample],['Column',t.column],['Height',t.height_m+' m'],['Rock code',t.rock],['MgO / S · wt %',t.MgO+' / '+t.S],['Cu / Ni · ppm',t.Cu+' / '+t.Ni],['Pt / Pd · ppb',t.Pt+' / '+t.Pd]])+
   p('First worksheet. Sample number, height and lithology use rows 2–4. MgO and sulfur use rows 9 and 19. Cu and Ni use rows 36–37, Pt and Pd rows 40–41.')+
   p(src(t.hole+'.xls',0,'Workbook')+' · '+src(t.hole+'.txt',0,'Text export')+' · '+file('assays','Every assay')+' · '+pdf('maps',59,'Hole diagram'))+
   p(Object.keys(holes).map(k=>jump('core/'+(k==='NP-29'?'NP-29-W':k+'-B'),k)).join(' '))
 }
 function growth(t){
  let body=head(t.place)+grid([['Earlier',t.earlier],['Texture or interpretation',t.relation],['Later',t.later]])+
   warn(t.limit)+p(src(t.source,t.page,t.locator)+' · '+file('growth','All readings'))
  if(t.place==='Komsomolsky'){
   body+=p(jump('map/N6-2','Mine symbol')+' · '+jump('fluids/F1','Calcite study limits'))
   if(t.key==='G7'){
    const a=d.iron.find(v=>v.analysis==='48')
    body+=head('Is the printed iron count consistent?')+
     grid([['Analysis',a.analysis],['Fe / Ni · wt %',a.fe_wt+' / '+a.ni_wt],['Fe / Ni · printed atoms',a.fe_atoms+' / '+a.ni_atoms],['Implied Fe from Ni',a.fe_from_ratio]])+
     p('Scale the nickel count by (Fe wt % ÷ 55.845) ÷ (Ni wt % ÷ 58.6934). The printed iron count is '+a.factor+' times this estimate. No value is overwritten.')+
     p(pdf('spi',9,'Table 3')+' · '+file('iron','Six checks'))
   }
  }
  if(t.place==='Sukhoi Log')body+=p(jump('extracts/SL3','Check the quartz extracts'))
  return body
 }
 function fluids(t){
  const k=t.source==='spi.pdf',ar=t.source==='apl.pdf'
  return head(k?'Norilsk · arsenide veins':ar?'Norilsk · abstract only':'Sukhoi Log · vapor phase')+
   grid([['Material',t.host],[t.variable,t.lo+'–'+t.hi+' '+t.unit]])+warn(t.scope)+
   (k?p('The study credits V. Yu. Prokof’ev and Yu. D. Gritsenko for work on calcite inclusions. The same paper describes arsenide textures from Komsomolsky. The inclusion range is reported at field scale.')+
      p(pdf('spi',4,'Analysts and mine')+' · '+jump('growth/G3','Local textures')):
    ar?p('Aplonov and Moskalyuk (1978), pp. 119–122, via Chemical Abstracts 91, 77039f and the COFFI digest. The summary describes chloride and bicarbonate with lesser sulfate. The original extraction records remain unavailable here.'):
    p(jump('groups/P2','Compare inclusion groups')))+p(src(t.source,t.page,'Read source')+' · '+file('fluids','Ranges'))
 }
 const deposit=()=>p(go('disc/sites/DU-131-20','Sukhoi Log · deposit reference')+' · '+jump('growth/G10','Monazite overgrowth'))
 function groups(t){
  const r=d.ratios.find(v=>v.key===t.key)
  return head('Sukhoi Log · '+t.setting)+
   p('Seven groups cover 969 reported inclusions. Ranges belong to a population. A dash means the table gives no value.')+
   grid([['Host and types',t.host_types],['Reported count',t.n],['Temperature · °C',t.temperature_C],['Pressure · bar',t.pressure_bar],['Total / water pressure',t.total_over_water],['Salinity · wt % NaCl eq.',t.salinity_wt_NaCl_eq],['Vapor',t.vapour],['CO₂ · m',t.CO2_m],['CH₄ · m',t.CH4_m],['CO₂ / CH₄',t.CO2_over_CH4]])+
   (r?head('Can these ranges go together?')+p('If these are the same paired data, the highest CO₂ reading requires a ratio of at least '+r.max_CO2+' ÷ '+r.max_CH4+' = '+r.min_at_peak_CO2+'. The printed maximum is '+r.max_ratio+'.')+
    (r.peak_excluded==='1'?warn('These limits conflict under that assumption. Different subsets or a printing error could explain it. Individual measurements are missing.'):p('This check detects no conflict. It cannot recover the individual pairings.')):'')+
   p('Heating and freezing on a THMSG-600 stage. The authors estimated salinity from ice melting with an additional correction for type 1. Gas concentration units follow the results text.')+
   p(pdf('sukhoi',30,'Table 12 and types')+' · '+pdf('sukhoi',32,'Units')+' · '+file('ratios','Ratio tests')+' · '+jump('fluids/F7','Gas phase'))+deposit()
 }
 function extracts(t){
  const a=d.chemistry.filter(v=>v.key===t.key),m=d.methods.filter(v=>v.key===t.key)
  return head('Sukhoi Log · quartz '+t.sample)+
   p('Thermal extraction at 450 °C released fluid from many inclusions. The authors measured the background and collected water separately. This is a laboratory temperature.')+
   grid([['Table 13 column',t.column],['Quartz · g',t.quartz_g],['Extract · ml',t.extract_ml],['Water · g',t.water_g],['Numerical results',a.filter(v=>v.state==='numeric').length+' of 39']])+
   (t.key==='SL2'?warn('Table 11 lists 6/237 twice beside siderite–quartz–sulfide veinlets. The shared label is a lead. It cannot identify a particular inclusion group.')+p(pdf('sukhoi',29,'Table 11')):'')+
   (m.length?head('Titration compared with ICP-MS')+grid(m.map(r=>[r.element+' · g/kg water',r.titration+' vs '+r.ICP_MS+' · '+Number(r.titration_over_ICP).toFixed(2)+'×']))+
     p('The printed results stay separate. The study gives no basis for selecting a preferred method here.'):'')+
   p(pdf('sukhoi',32,'Method and Table 13')+' · '+file('chemistry','All 156 cells')+' · '+file('methods','Method ratios'))+
   head('Element · g/kg of inclusion water')+p('ICP-MS unless marked titration. A blank means not detected. The authors use n.d. for not determined.')+
   grid(a.map(v=>[v.element+(v.method==='titration'?' · titration':''),v.state==='numeric'?v.value:v.state]))+
   p(jump('groups/P2','Population ranges · no sample pairing'))+deposit()
 }
 const tabs={
  map:['Map',d.symbols,name,map,'N6-9'],history:['Archives',[...d.editions,...d.catalogue],name,history,'DM-4520000150'],
  core:['Cores',d.cores,t=>t.sample+' · '+t.height_m+' m',core,'NP-29-W'],
  growth:['Growth',d.growth,t=>t.earlier+' → '+t.later,growth,'G4'],
  fluids:['Fluids',d.fluids,t=>t.variable,fluids],
  groups:['Populations',d.populations,t=>t.setting+' · '+t.host_types,groups,'P2'],
  extracts:['Extracts',d.extracts,t=>t.sample,extracts,'SL3']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [title,a,label,fn,first]=tabs[tab],chosen=a.find(r=>r.key===id)||a.find(r=>r.key===first)||a[0]
 $('shBody').innerHTML='<section id="taimyrPanel" style="overflow-wrap:anywhere"><h3>Norilsk and Sukhoi Log</h3><nav style="display:flex;flex-wrap:wrap;gap:12px;margin:12px 0">'+
  Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  pick('taimyrPick',title,a.map(t=>[t.key,t.key+' · '+label(t)]),chosen.key)+
  '<nav style="display:flex;justify-content:space-between;margin:12px 0"><button class="inlineButton" id="tyPrev">← Previous</button> <button class="inlineButton" id="tyNext">Next →</button></nav><div id="tyRead"></div>'+
  p(link(repo+'Taimyr.md','Methods and limits')+' · '+file('sources','Sources')+' · '+file('pages','Pages'))+'</section>'
 const sel=$('taimyrPick')
 sel.onchange=()=>{
  const t=a[sel.selectedIndex]
  $('tyPrev').disabled=sel.selectedIndex===0
  $('tyNext').disabled=sel.selectedIndex===a.length-1
  $('tyRead').innerHTML=fn(t)+p('<a href="#registers/taimyr/'+tab+'/'+t.key+'">Link to this reading</a>')
 }
 for(const [k,m]of [['tyPrev',-1],['tyNext',1]])$(k).onclick=()=>{sel.selectedIndex+=m;sel.onchange()}
 sel.onchange()
}
