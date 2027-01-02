// Optional reference layers, separate from core production and operating status.
const nileLayer=(()=>{
 let prepared
 const visible=[]
 function prepare(){
  const d=nileData
  if(prepared===d)return d
  for(const k of ['names','near']){
   const [cols,...rows]=d[k]
   d[k]=rows.map(a=>{
    const t={}
    for(let j=0;j<cols.length;j++)t[cols[j]]=a[j]
    return t
   })
  }
  d.index=new Map(d.names.map(t=>[t.key,t]))
  d.neighbours=new Map(d.near.map(t=>[t.key,t]))
  d.areasByCode=new Map(d.countries.map(t=>[t.key,t]))
  d.type=new Map(d.types.map(t=>[t.key,t.name]))
  d.markGroups=new Map()
  for(const t of d.names){
   if(t.shared==='1')continue
   const k=t.lat+','+t.lon
   if(!d.markGroups.has(k))d.markGroups.set(k,[])
   d.markGroups.get(k).push(t)
  }
  prepared=d
  return d
 }
 const tab=t=>t.site?.startsWith('NIL-Q')?'quarries':/^NIL-(Zr|Mo)/.test(t.site)?'dates':t.source&&t.code==='SA'?'mods':t.site?.startsWith('NIL-Z')?'gold':t.feature?'names':t.code==='UG'?'marks':'stations'
 function add(dest,rows){
  const d=prepare()
  visible.length=0
  const zw=typeof kweData!=='undefined'?kweData.gold:[]
  const nearCore=new Set(zw.length?kweData.near.filter(r=>r.kind==='Baseline').map(r=>r.gold):[])
  const sa=typeof shieldData!=='undefined'?shieldData.mods:[]
  const wetar=typeof wetarData!=='undefined'?wetarLayer.prepare().mapped:[]
  const facilities=typeof shiftData!=='undefined'?shiftLayer.prepare().index:[]
  const {quarries=[],dates=[]}=typeof coveData!=='undefined'?coveData:{}
  for(const list of [d.names,d.marks,d.stations,zw,sa,quarries,dates,facilities,wetar])for(const t of list){
   if(!t.site)continue
   if(list===zw)t.unmatched=!nearCore.has(t.key)
   if(list===sa){t.commodity=t.field||t.subject;t.description=[t.mods,t.alias,t.status].join(' ')}
   if(list===dates)t.description='Los Pelambres '+t.unit
   if(list===quarries)t.description='King Edward Cove '+t.terrain
   const type=list===wetar?t.type:list===facilities?t.latest.kind:list===quarries?'Prior extraction':list===dates?'Dated sample':list===sa?t.status||'Mineral inventory':list===zw?'Historical gold record':d.type.get(t.feature)|| (t.code==='UG'?'Occurrence symbol':'Rock station')
   const name=d.areasByCode.get(t.code).name
   t.words=[t.site,t.name,t.ascii,t.commodity,t.description,name,t.feature,type].join(' ')
   visible.push(t);dest.set(t.site,t)
   rows.push([+t.lon,+t.lat,t.name,name,t.commodity,'',type,t.site])
  }
 }
 function passes(t,v){
  if(!t?.site?.startsWith('NIL-'))return false
  if(t.site.startsWith('NIL-W'))return wetarLayer.passes(t,v)
  if(t.site.startsWith('NIL-ICMM'))return shiftLayer.passes(t,v)
  if(t.site.startsWith('NIL-Q'))return v==='dNIgs'
  if(/^NIL-(Zr|Mo)/.test(t.site))return v==='dNIage'
  if(tab(t)==='mods')return v==='dNIsa'||v==='dNIwork'&&['Mine','Quarry','Abandoned quarry'].includes(t.status)
  if(t.site.startsWith('NIL-Z'))return v==='dNIz'||v==='dNInew'&&t.unmatched
   if(!t.feature)return t.code==='UG'?(v==='dNIu'||v==='dNIw'&&t.commodity==='Wolfram'):v==='dNIk'
  return v==='dNIall'||v==='dNIoutside'&&!nileData.neighbours.has(t.key)||v==='dNIq'&&t.feature==='S.MNQR'||
   v==='dNIab'&&t.feature==='S.MNQ'||v==='dNIore'&&!!t.commodity
 }
 function countries(k){
  const set=new Set(visible.filter(t=>passes(t,k)).map(t=>t.code))
  return [['','All areas'],...nileData.countries.filter(t=>set.has(t.key)).map(t=>['@'+t.key,t.name])]
 }
 function card(t){
  if(t.site.startsWith('NIL-W'))return wetarLayer.card(t)
  if(t.site.startsWith('NIL-ICMM'))return shiftLayer.card(t)
  const d=prepare()
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(d.areasByCode.get(t.code).name+' · '+t.key)+'</p>'+
   '<p>'+esc(t.feature?'GeoNames · '+d.type.get(t.feature)+' · '+(t.commodity||'Commodity unspecified')+'. Activity and identity unverified.':
     tab(t)==='quarries'?'King Edward Cove · prior extraction. Approximate site.':tab(t)==='dates'?t.commodity+' age · '+t.unit+'. Sample position only.':tab(t)==='mods'?'2016 · '+(t.status||'Inventory row')+' · '+(t.field||t.subject)+'. Current activity unverified.':t.code==='ZW'?'Blenkinsop · JCU. Historical gold record. No printed mine name or shaft.':t.code==='UG'?'Uganda survey symbol. Positions are approximate.':'Kapoeta rock station. Gold extraction is unconfirmed at this point.')+'</p>'+
   (t.feature?'<p>'+link('https://www.geonames.org/'+t.key.slice(1)+'/','GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</p>':'')+
   '<button class="mineAction" data-sh="nile/'+tab(t)+'/'+t.key+'">Inspect evidence ↗</button>'
 }
 return {add,countries,passes,card,prepare}
})()

function nileView(focus,{go,pick,repo}){
 const d=nileLayer.prepare(),find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('nile/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Nile-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="group" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const to=(k,id,s)=>anchor('registers/nile/'+k+'/'+id,s)
 const nav=a=>a.length?'<nav>'+a.join(' · ')+'</nav>':''
 const geo=(id,s)=>link('https://www.geonames.org/'+id+'/',s)
 const by=()=>link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')
 const ug=()=>page('uga0',1,'Uganda · January 2020')
 const kap=n=>page('kapfull',n,'Bali · PDF '+n)
 const im=n=>page('ugent',n,'Cools et al. · PDF '+n)
 const line=(x,y,x2,y2,c='#385067',w=1)=>'<path d="M'+x+' '+y+' L'+x2+' '+y2+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'
 const label=(s,c)=>'<span style="color:'+c+'">'+esc(s)+'</span>'
 function bars(rows){
  return svg('Number of records in each group',rows.length*36+7,rows.map(([s,n,total,c],i)=>{
   const y=36*i+16
   return txt(12,y,s)+txt(307,y,n+' / '+total,c,'end')+line(14,y+10,305,y+10,'#193044',5)+(+n?line(14,y+10,14+291*n/total,y+10,c,5):'')
  }).join(''))
 }
 function map(t){
  const n=d.neighbours.get(t.key)
  return (t.site?p(anchor('mine/'+t.site,'Locate on globe ↗')):warn('Held · '+t.hold))+
   grid([['Latitude',t.lat],['Longitude',t.lon]])+
   (t.site?(n?p('Within 1 km · '+n.count+' core record'+(n.count==='1'?'':'s')+'. Closest '+go('map/'+n.record,n.name+' · '+n.m+' m')+
   (n.ties==='1'?'':' · '+n.ties+' within 5 mm of the minimum')+'. Proximity leaves identity open.'):p('No core position within 1 km.')):'')
 }
 function linkName(t){return to('names',t.key,t.name+' · '+t.key.slice(1))}
 function names(t){
  const a=find('archives',t.code),others=d.markGroups.get(t.lat+','+t.lon)||[]
  return h(t.name)+p(to('countries',t.code,d.areasByCode.get(t.code).name)+' · '+esc(t.feature+' · '+d.type.get(t.feature)))+
   map(t)+grid([['GeoNames ID',t.key.slice(1)],['Material in code',t.commodity||'Unspecified'],['Admin 1',t.admin],['Modified',t.modified],
    ['Country file',t.code+'.txt · line '+t.line],['Same coordinates',t.shared]])+
   warn('A name can refer to several workings or survive closure. The modification date belongs to the record.')+
   (t.prior?p(anchor('mine/'+t.prior,'Earlier catalogue entry')):'')+
   (t.code==='SA'&&sh?sh.byName(t):'')+
   (t.code==='ZW'&&zw?zw.byName(t):'')+
   (t.code==='UG'?p(to('marks',t.key==='N231089'?'U098':'U137','Compare the national map')):'')+
   (t.code==='RU'?p(to('places','13099992','Bukuka namesakes')):'')+
   (others.length?h('Same printed coordinates')+nav(others.filter(v=>v!==t).slice(0,15).map(linkName))+(others.length>16?p('First 15 other labels shown. See all rows below.'):''):'')+
   p(geo(t.key.slice(1),'GeoNames')+' · '+by()+' · '+link(a.url,'Daily extract')+' · '+file('names','Archived decisions')+' · '+file('near','Distances'))
 }
 const world=()=>nav([['worldmines','All names'],['worldquarries','Quarries'],['worldgaps','Beyond 1 km'],['worldores','Coded ores and salts'],['worldabandoned','Abandoned']].map(([k,s])=>anchor(k,s)))
 function countries(t){
  const a=find('archives',t.key),r=d.names.filter(v=>v.code===t.key)
  return h(t.name)+p(esc(t.key)+' · '+link(a.url,'GeoNames extract')+' · '+by())+
   (r.length?bars([['Mapped in this layer',t.mapped,t.hits,teal],['No core point within 1 km',t.outside,t.mapped,gold],['Commodity in code',t.commodity,t.mapped,teal]].filter(v=>+v[2])):warn('No matching mining feature codes here. Workings may still exist.'))+
   grid([['Names checked',a.rows],['Quarries shown',t.quarries],['Held',t.held],['Previously reviewed',t.legacy],['Core rows',t.existing],['Unplaced core IDs',t.unplaced]])+
   p('Ten feature codes checked. Held rows include earlier reviews and area labels. Layers can overlap. A missing commodity stays unknown.')+
   (wt?wt.coverage(t.key):'')+
   (sx?sx.coverage(t.key):'')+
   (cv?cv.coverage(t.key):'')+
   (sh?sh.coverage(t.key):'')+
   (t.key==='ZW'&&zw?zw.coverage():'')+
   (t.key==='UG'?p(anchor('ugminerals','442 survey symbols')+' · '+to('marks','U098','Kirwa comparison')):'')+
   (t.key==='CD'?p(to('fluids','V2-18','Imonga · fluid measurements')):'')+
   (t.key==='SS'?p(to('areas','S3','Six gold areas')+' · '+anchor('kapoeta','Rock stations')):'')+
   (t.key==='RU'?p(to('places','13099992','Bukuka · settlement or mine?')):'')+
   world()+(r.length?h('Browse this extract')+p(to('names',t.key,'Search all '+r.length+' entries in '+t.name))+
    nav(r.filter(v=>v.hold).slice(0,5).map(linkName))+nav(r.filter(v=>v.site).slice(0,5).map(linkName)):'')+
   p(file('countries','Country gaps')+' · '+file('archives','ZIP checksums')+' · '+file('borders','Boundary checks'))
 }
 function places(t){
  const b=t.code==='RU'
  return h(t.name+' · '+t.feature)+p(geo(t.key,'GeoNames '+t.key)+' · '+by())+
   grid([['Country file',t.code+'.txt · row '+t.row],['Latitude',t.lat],['Longitude',t.lon]])+
   (b?warn('Two exact names in the Russian extract. One is a stream, one an abandoned settlement. Neither is coded as a mine.')+
    p('The '+page('kasi',4,'1953 museum label')+' for 56077 gives no pit number. The 1964 figure links 3/56 to pit 18. No field label connects that working to Buk-4.')+
    p(anchor('bukuka','Bukuka archive')+' · '+to('countries','RU','Russian coverage')):p('This is a settlement. The alluvial gold observations are on a stream. '+to('areas','S2','Compare Buno')))+
   p(file('places','Name checks'))
 }
 function marks(t){
  const L=find('legend',t.legend),other=d.marks.filter(v=>v.legend===t.legend)
  const x=v=>21+(v.x_pt-376)*.146,y=v=>29+(v.y_pt-466)*.146
  const dots=()=>svg('Positions of the same symbol on the Uganda map',297,
    d.grid.map(v=>line(x(v)-3,y(v),x(v)+3,y(v))+line(x(v),y(v)-3,x(v),y(v)+3)).join('')+
    d.marks.map(v=>'<circle cx="'+x(v)+'" cy="'+y(v)+'" r="1.35" fill="#365169"/>').join('')+
    other.map(v=>'<a href="#registers/nile/marks/'+v.key+'" aria-label="'+v.key+'"><title>'+v.key+'</title><circle cx="'+x(v)+'" cy="'+y(v)+'" r="4" fill="'+teal+'"/></a>').join('')+
    '<circle cx="'+x(t)+'" cy="'+y(t)+'" r="7" fill="none" stroke="'+gold+'" stroke-width="2" pointer-events="none"/>'+txt(10,15,'N ↑  '+t.commodity+' · '+other.length,teal)+line(238,286,284,286)+txt(310,277,'100 km','#97b4cc','end'))
  return h(t.key+' · '+t.commodity)+dots()+p('Teal shows the same legend entry. The gold ring marks this record. Positions are approximate, with kilometre-scale symbols.')+
   map(t)+grid([['Printed label',L.printed],['Group',L.group],['Drawing sequence',t.first+'–'+t.last],['Page point',t.x_pt+', '+t.y_pt],['UTM 36N · m',t.easting_m+', '+t.northing_m]])+
   p(ug()+' · '+file('legend','Symbol keys')+' · '+file('grid','12 controls'))+
   h('Kirwa · how close is close?')+
   p(to('names','N231089','Kirwa Mine')+' lies 4.59 km from the closest wolfram symbol, '+to('marks','U098','U098')+'. '+page('ug2022',27,'Figure 6')+' shows profiles at Kirwa. A surveyed entrance is still needed.')+
   p(page('pohl',5,'The 1991 study')+' compares Kirwa with Rwanda. '+to('historic','W1a','Table 3')+' gives Nyakabingo values only.')+
   p(file('marks','All 442 marks')+' · '+file('district','Kirwa and Kilembe distances')+' · '+anchor('ugwolfram','All wolfram marks'))
 }
 function areas(t){
  return h(t.area+' · alluvial gold')+p(esc(t.check))+warn('The field study identifies an area. A pit coordinate is still missing.')+
   p(kap(65)+' · '+page('kapfull',66,'Figure 5.24')+' · '+file('areas','Six areas'))+
   nav([to('stations','K46','A-11 marble'),to('places','12558027','Buno village'),to('countries','SS','South Sudan')])
 }
 function stations(t){
  return h(t.name+' · '+(t.description||t.key))+p('Kapoeta · rock station. The appendix gives no datum. WGS84 assumed for display only.')+
   map(t)+grid([['Appendix II','PDF '+t.page+' · row '+t.row],['As printed',t.latitude+' N · '+t.longitude+' E'],['Description',t.description],['Thin section',t.thin],['Geochemistry',t.geochem],['Remarks',t.remarks]])+
   (t.other?p(to('stations',t.other,'Same coordinate · '+t.other)):'')+
   (t.conflict?warn('One gabbro row says B-14. Another says it was not sampled. Both are held.'):'')+
   p(kap(+t.page)+' · '+file('stations','All coordinates')+' · '+to('areas','S3','Gold workings'))
 }
 const sample=k=>to('samples',k,k)
 const assay=v=>to('fluids',v.key,v.key+' · '+v.sample+' · FI '+v.inclusion)
 const combo=t=>to('groups',t.key,t.thermal+' · '+t.fluid)
 function fluids(t){
  const q=t.vein==='V2',cells=d.cells.filter(v=>v.analysis===t.key)
  const code=t.linked?t.linked:t.sample
  const g=d.groups.find(v=>v.vein===t.vein&&v.model===code&&v.fluid===t.fluid)
  const tab=src(q?'imc3.xlsx':'imc2.xlsx',t.sheet+' · row '+t.row)
  const value=v=>v.qualifier==='Blank'?'Blank':v.qualifier==='Number'?String(+Number(v.raw).toPrecision(7)):v.raw
  return h('Imonga · '+t.host+' · '+t.vein)+
   p(tab+' · '+im(6)+' · '+im(13))+
   grid([['Sample',t.sample],['MIX code',t.mix],['Assemblage',t.fia],['Inclusion',t.inclusion],['Fluid type',t.fluid],
      ['Salinity · '+t.salt_cell,t.salinity+' wt% NaCl eq.']])+
   (t.linked?p('Core list · '+sample(t.linked)):t.candidate?warn('This suffix has no exact match in the core list.')+p('Possible parent · '+sample(t.candidate)):
   warn('Two sample codes point to different cores. Table 1 agrees with MIX and Table 2 agrees with Sample. Depth withheld.')+p(sample(t.mix)+' · '+sample(t.sample)))+
   p(q?'LA-ICP-MS · concentrations in ppm. Sodium and estimated salinity enter the calibration.':'LA-ICP-MS · ratios to ²³Na. Calcite contributes divalent ions. The authors set these aside for interpretation.')+
   '<table><thead><tr><th>Signal</th><th>Cell</th><th>Value</th></tr></thead><tbody>'+cells.map(v=>'<tr><th scope="row">'+esc(v.header)+'</th><td>'+esc(v.cell)+'</td><td>'+label(value(v),v.qualifier==='Number'?teal:gold)+'</td></tr>').join('')+'</tbody></table>'+
   p('Gold text flags a limit, LOD or missing entry. Raw values are in '+file('cells','the cell register')+'.')+
   (['V2-18','V2-28'].includes(t.key)?warn('The gold signal could include a tiny solid grain. It cannot establish dissolved Au by itself.'):'')+
   (t.key==='V2-21'?warn('O21 reads <1s9. The arsenic threshold cannot be parsed.'):'')+
   (t.key==='V2-2'?warn('Mn55 is blank. No threshold or zero assumed.'):'')+
   (g?p('Population column · '+combo(g)+'. This gives group context only.'):'')+
   nav([to('summary','Ca','Calcium count'),to('growth','P3','Vein order'),to('fluids','V2-18','Au · T18'),to('fluids','V2-28','Au · T28'),to('fluids','V3-11','Two cores'),to('fluids','V2-21','Arsenic · O21')])
 }
 function samples(t){
  const a=d.fluids.filter(v=>v.linked===t.key),possible=d.fluids.filter(v=>!v.linked&&[v.mix,v.sample,v.candidate].includes(t.key))
  return h(t.key)+p('Imonga · 1953 drill core · Kazmitcheff collection')+
   grid([['RMCA',t.rg],['Core',t.hole],['Depth',t.depth],['Location',t.area]])+
   p(src('imc1.xlsx','SampeList · row '+t.row)+' · '+im(5)+' · '+file('samples','Core list'))+
   h('Analysis rows · '+a.length)+nav(a.map(assay))+
   (possible.length?h('Candidate rows · no depth assigned')+nav(possible.map(assay)):'')+
   nav(d.groups.filter(v=>[v.thermal,v.model].includes(t.key)).map(combo))
 }
 function groups(t){
  const data=d.populations.filter(r=>r.group===t.key),v2=t.vein==='V2'
  return h(t.vein+' · '+t.thermal+' · '+t.fluid)+
   grid([['Table 1',t.thermal],['Table 2',t.model],['Sample column',t.column],['Measured inclusions',t.total]])+
   (t.thermal!==t.model?warn('The printed tables disagree on this core. Both have a matching sample in the catalogue.')+p(sample(t.thermal)+' · '+sample(t.model)):'')+
   p(im(12)+' · '+im(13)+' · '+im(15))+
   data.map(v=>h(v.property+' · '+v.unit)+grid([['Min to max',v.minimum+' to '+v.maximum],['Mean / n',v.average+' / '+v.n],...(v.mode?[['Mode',v.mode]]:[])])).join('')+
   (v2?warn('The salinity and density columns sum to 146 observations. Both printed overall counts are 140. The difference is in type I.'):'')+
   p('A dash is the printed mark. Thermal results describe populations, without a guaranteed match to an ablated cavity.')+
   p(file('populations','Reported values')+' · '+file('groups','Column labels'))+
   nav(d.fluids.filter(v=>v.vein===t.vein&&v.sample===t.model&&v.fluid===t.fluid).map(assay))
 }
 function summary(t){
  return h('V2 · '+t.key+' · '+t.unit)+p('Appendix D and numeric cells, excluding upper limits. Counts and decimals retain source precision in the downloads.')+
   bars([['Published n',t.n,39,teal],['Quantified',t.n_calc,39,t.different?gold:teal]])+
   '<table><thead><tr><th>Measure</th><th>Paper</th><th>Recount</th></tr></thead><tbody>'+
    ['min','max','average','n'].map(k=>'<tr><th scope="row">'+k+'</th><td>'+esc(t[k])+'</td><td>'+esc(t[k+'_calc'])+'</td></tr>').join('')+'</tbody></table>'+
   (t.different?warn('Calcium has ten upper limits. The 29 quantified results reproduce the printed mean. The paper prints n = 39.'):p('The figures agree within the reported rounding.'))+
   p(im(27)+' · '+src('imc3.xlsx','V2 workbook')+' · '+file('summary','Recount'))+
   nav([to('summary','Au','Check gold'),to('summary','Ca','Check calcium'),to('fluids','V2-18','20 ppm Au'),to('fluids','V2-28','30 ppm Au')])
 }
 function growth(t){
  return h(t.earlier+' → '+t.later)+p(esc(t.evidence))+warn(t.limit)+p(page('ugent',t.page,t.locator+' · PDF '+t.page))+
   h('Two local orders')+
   svg('Andalusite grows across V2 in 4C. V2 cuts andalusite in 4D.',106,
    [['P3','V2','Andalusite'],['P4','Andalusite','V2']].map(([id,a,b],i)=>{
     const y=32+i*46,c=t.key===id?gold:teal
     return '<a href="#registers/nile/growth/'+id+'"><rect x="7" y="'+(y-21)+'" width="306" height="34" fill="#112b40" rx="5"/>'+txt(17,y,i?'4D':'4C',c)+txt(69,y,a,c)+txt(168,y,'→',c)+txt(209,y,b,c)+'</a>'
    }).join(''))+
   p('A single district-wide order would lose one observation. The two textures are shown separately.')+
   nav([to('fluids','V2-18','V2 · quartz'),to('fluids','V3-11','V3 · calcite'),file('growth','Growth evidence')])
 }
 function historic(t){
  return h(t.key+' · '+t.locality)+grid([['Host',t.host],['Composition',t.phases],['Method',t.method],['wt% NaCl eq.',t.wt_NaCl_eq],['Salinity n',t.n_salinity],['Th · °C',t.Th_C],['Th n',t.n_th]])+
   p(page('pohl',t.page,'Pohl & Günther · 1991 · Table '+t.table)+' · '+file('historic','Printed series'))+
   warn('Counts belong to separate measurement columns. No paired inclusion is implied.')+
   (t.table==='3'?p('Kirwa and Bugarama are discussed as similar. The table names only Nyakabingo. '+to('marks','U098','Kirwa comparison')):'')
 }
 const zw=typeof kweData!=='undefined'?kwekweView(kweData,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}):null
 const sh=typeof shieldData!=='undefined'?shieldView(shieldData,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,repo}):null
 const wt=typeof wetarData!=='undefined'?wetarView({anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}):null
 const sx=typeof shiftData!=='undefined'?shiftView({anchor,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}):null
 const cv=typeof coveData!=='undefined'?coveView(coveData,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,repo}):null
 const tabs={
  ...wt?.tabs,
  ...sx?.tabs,
  ...cv?.tabs,
  ...sh?.tabs,
  ...zw?.tabs,
  countries:['Coverage',d.countries,t=>t.name,countries,'ZW'],
  names:['Names',d.names,t=>t.name,names,'N231089'],
  marks:['Uganda',d.marks,t=>t.commodity,marks,'U098'],
  areas:['Gold areas',d.areas,t=>t.area,areas,'S3'],
  stations:['Stations',d.stations,t=>t.name,stations,'K46'],
  places:['Namesakes',d.places,t=>t.name,places,'13099992'],
  fluids:['Imonga',d.fluids,t=>t.sample+' · '+t.inclusion,fluids,'V2-18'],
  samples:['Core list',d.samples,t=>t.rg,samples,'IMb22IC021'],
  summary:['Recount',d.summary,t=>t.unit,summary,'Ca'],
  groups:['Populations',d.groups,t=>t.thermal+' · '+t.fluid,groups,'V3C3'],
  growth:['Growth',d.growth,t=>t.later,growth,'P3'],
  historic:['1991 tables',d.historic,t=>t.locality,historic,'W1a']
 }
 const [tab='countries',id]=focus?focus.split('/'):[]
 const [heading,sourceList,name,render,first]=tabs[tab]||tabs.countries
 const scoped=['names','facilities'].includes(tab)&&/^[A-Z]{2}$/.test(id)
 const list=scoped?sourceList.filter(r=>r.code===id):sourceList
 $('shBook').innerHTML='<style>#niPanel{overflow-wrap:anywhere}#niPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#niPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#niPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#niPanel table{table-layout:fixed;width:100%;min-width:0}#niPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#niPanel th{width:39%}#niPanel svg a{cursor:pointer}#niPanel svg a:hover text,#niPanel svg a:focus text{fill:white;text-decoration:underline}#niPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="niPanel"><h3>Mine names & field evidence</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (scoped?p(esc(d.areasByCode.get(id).name)+' · '+to(tab,first,'Clear country filter')):'')+'<label>Find in '+heading+'<input type="search" id="niFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="niChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="niPrev">← Previous</button><button class="inlineButton" id="niNext">Next →</button></nav><div id="niRead"></div>'+
  (wt&&wt.tabs[tab]?wt.sources():sx&&sx.tabs[tab]?sx.sources():cv&&cv.tabs[tab]?cv.sources():sh&&sh.tabs[tab]?sh.sources():zw&&zw.tabs[tab]?zw.sources():p(link(repo+'Nile.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes')))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('niPrev'),next=$('niNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('niChoose').innerHTML='No matching record';$('niRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('niChoose').innerHTML=pick('niPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('niPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('niRead').innerHTML=render(t)+p(anchor('registers/nile/'+tab+'/'+t.key,'Link to this record'))
 }
 $('niFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>t.history?[t.key,t.search,t.hold,t.description].join(' ').toLowerCase().includes(q):[name(t),t.feature?d.areasByCode.get(t.code).name:'',...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
