// DINAMIGE survey geometry, analytical samples, and Brazilian mine citations remain separate.
const artigasLayer=(()=>{
 const working=t=>['Working described','Extraction described'].includes(t.evidence)
 const hosts={Agatas:'agate',Amatistas:'amethyst',Cuarzo:'quartz',Balasto:'ballast',Caliza:'limestone',Arena:'sand',Granito:'granite',Oro:'gold',Fluorita:'fluorite',Mármol:'marble',Tosca:'road material'}
 const title=t=>t.name||t.sample||[t.place&&t.place!=='?'?t.place:t.dept,'Ficha '+t.number].join(' · ')
 const siteKey=t=>({'LC-09':'LC-05','LC-10':'LC-03','LC-11':'LC-03'})[t.key]||t.key
 function add(index,rows){
  const d=artigasData
  function insert(t,code,name,materials,status,kind,page){
   const words=[t.key,title(t),t.dept,t.group,t.note,t.evidence,t.sheet,t.samples,t.rights,materials,status,code,name,
    ...Object.entries(hosts).filter(([s])=>materials.includes(s)).map(([,s])=>s)].join(' ')
   index.set(t.key,{...t,code,words,kind,page,heading:title(t),status,materials})
   rows.push([+t.lon,+t.lat,title(t),name,materials,'',status,t.key])
  }
  for(const t of d.cards)if(!t.hold)
   insert(t,'UY','Uruguay',t.minerals,'DINAMIGE · '+t.evidence,working(t)?'dUYwork':'dUYall','cards')
  for(const t of d.brazil)if(!t.hold)
   insert(t,'BR','Brazil','Amethyst geode district','Gilg et al. · mine reference','dUYgeo','brazil')
  for(const t of d.samples)if(t.key===siteKey(t)&&t.key!=='LC-14'){
   const siblings=d.samples.filter(v=>siteKey(v)===t.key)
   insert({...t,sample:siblings.map(v=>v.sample).filter((s,i,a)=>a.indexOf(s)===i).join(' · ')},'UY','Uruguay',t.material,
    'Los Catalanes · '+(siblings.length>1?'minerals and water':t.type),'dUYgeo','samples')
  }
 }
 const passes=(r,k)=>r?.kind===k||k==='dUYall'&&r?.kind==='dUYwork'
 const card=t=>'<h3>'+esc(t.heading)+'</h3><p>'+esc(t.status)+'<br>'+esc(t.materials)+'</p><p>'+
  esc(t.note||(t.page==='samples'?'Published sample location. The specific working is unconfirmed.':t.page==='brazil'?'Published mine-level reference. No entrance or operating status inferred.':'Survey card only. Extraction is unconfirmed.'))+
  '</p><button class="mineAction" data-sh="artigas/'+t.page+'/'+t.key+'">Inspect the evidence ↗</button>'
 return {add,title,working,siteKey,passes,card}
})()

function artigasView(focus,{go,repo,pick}){
 const d=artigasData,{title,working,siteKey}=artigasLayer
 const [tab='samples',id]=focus?focus.split('/'):[]
 const jump=(k,s,on=false)=>go('artigas/'+k,s,on)
 const source=(k,s,page)=>link(d.sources.find(r=>r.file===k).url+(page?'#page='+page:''),s)
 const file=(k,s)=>link(repo+'Artigas-'+k+'.csv',s)
 const paper=(page,label)=>source('paper.pdf',label,page)
 const supp=source('geodes.docx','Author supplement')
 const h=s=>'<h4>'+esc(s)+'</h4>',p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table class="ag-grid"><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v??'—'))+'</td></tr>').join('')+'</tbody></table>'
 const map=(k,s)=>'<a href="#'+k+'">'+esc(s)+'</a>'
 const point=(key,s='Open on the globe')=>map('mine/'+key,s+' ↗')
 const find=k=>d.cards.find(t=>t.key===k)
 const related=k=>d.compare.filter(r=>r.key===k)
 const evidence=t=>d.core.filter(v=>v.key===t.key&&v.core)
 function core(t){
  const hits=evidence(t)
  return h('Existing inventory within 1 km')+(hits.length?hits.map(v=>p(point(v.core,v.core)+' · '+esc(v.name)+' · '+v.km+' km')).join('')+
   p('Proximity alone cannot establish identity.'):p('No public core position within this screen. This does not establish a new mine.'))
 }
 function parcels(t){
  const rows=d.overlaps.filter(v=>v.key===t.key)
  return rows.length?h('Overlapping records')+grid(rows.map(v=>[v.basis+' · '+v.case,v.topic+' · '+(v.file.startsWith('Ped')?'granted file':'public works')+' row '+v.dbf_row+' · '+v.edge_m+' m from boundary']))+
   p(file('overlaps','Source rows')+' · '+file('cadastre','Case register')+' · An overlap does not prove extraction or ownership at sampling.'):p('No overlap recorded in the screened files.')
 }
 function survey(t){
  const close=d.compare.filter(v=>v.candidate===t.key)
  const shift=t.dept==='ARTIGAS'&&t.hold&&t.note
  return h(title(t))+
   (t.hold?warn('Withheld · '+t.hold):p(point(t.key)+' · '+map('uycards','346 mapped survey cards')))+
   p(esc(t.evidence+' · '+(t.note||'No extraction claim based on this entry.')))+
   grid([['Survey substances',t.minerals],['Category',t.category+' · '+t.group],['Setting',t.genesis],['Department',t.dept],['Sheet',t.sheet||'Missing'],['DBF rows',t.rows]])+
   p('Substances belong to a survey card. A card may cover several workings, commodities and land parcels. No present status inferred.')+
   h('Which position?')+grid([['Shape · UTM 21S',t.lon?(+t.easting).toFixed(2)+' E · '+(+t.northing).toFixed(2)+' N':'Empty geometry'],
   ['WGS 84 · shape',t.lon?t.lat+', '+t.lon:'—'],['Department test',t.polygon||'No match'],['Written lon / lat',(t.raw_long||'—')+' / '+(t.raw_lat||'—')],
   ['Separation',t.gap_m?t.gap_m+' m':'No usable pair'],['Written location',t.other_dept||(t.written_lon&&t.written_lat?'Outside covered polygons':'Not tested')]])+
   (shift?warn('One of nine Catalán cards displaced by about 75 km. Only the shape falls inside Artigas and an exploitation concession. The two fields remain in conflict.')+p(jump('grid/'+t.key,'Replay the Yacaré grid')):'')+
   (close.length?h('Compare nearby study rows')+p(close.map(r=>jump('samples/'+r.key,r.key+' · '+r.grid_m+' m')).join(' ')):'')+
   parcels(t)+(t.hold?'':core(t))+p(source('GeoMinera.zip','DINAMIGE · Canteras')+' · '+file('rows','Raw row index')+' · '+file('cards','Coordinate tests'))
 }
 const mint='#75ecd2',amber='#ffc277',ink='#102536'
 function section(t){
  const bg=d.detail[siteKey(t)]
  if(!bg)return ''
  const candidates=related(t.key).slice(0,2)
  const R=siteKey(t)==='LC-08'?155:900, f=146/R
  const xy=([a,b])=>[160+a*f,160-b*f]
  const xyPath=ring=>ring.map(v=>xy(v).map(n=>n.toFixed(2)).join(',')).join(' ')
  const paths=bg.map(v=>'<path d="'+v.paths.map(r=>'M'+xyPath(r)+'Z').join(' ')+'" fill-rule="evenodd" fill="'+(t.rights.split(', ').includes(v.case)?'#22675e':'#193f54')+'" stroke="#76a6b6" stroke-width="1"/>').join('')
  const sym=(x,y,letter,c,disputed=false)=>'<circle cx="'+x+'" cy="'+y+'" r="8.5" stroke="'+c+'" stroke-width="1.3" '+(disputed?'stroke-dasharray="3 2" fill="'+ink+'"':'fill="'+c+'"')+'/><text text-anchor="middle" x="'+x+'" y="'+(y+3.7)+'" fill="'+(disputed?c:ink)+'" font-weight="700">'+letter+'</text>'
  const marks=candidates.map((r,i)=>{
   const b=find(r.candidate),[x,y]=xy([+b.easting-t.easting,+b.northing-t.northing])
   if(x<12||x>308||y<12||y>308)return ''
   const c=i?amber:'#b2d9ff'
   // Offset the label, not the point. Very short separations still show the true center.
   const angle=Math.atan2(y-160,x-160),offset=Math.hypot(y-160,x-160)<25?25:0
   const X=x+offset*Math.cos(angle),Y=y+offset*Math.sin(angle)
   return '<path d="M160 160L'+x+' '+y+'" stroke="'+c+'" stroke-dasharray="3 3"/>'+
    (offset?'<path d="M'+x+' '+y+'L'+X+' '+Y+'" stroke="'+c+'"/><circle cx="'+x+'" cy="'+y+'" r="2.5" fill="'+c+'"/>':'')+sym(X,Y,'AB'[i],c,!!b.hold)
  }).join('')
  const scale=R===155?50:250
  return '<svg viewBox="0 0 320 339" role="img" aria-label="Sample S and candidate survey cards with current parcel outlines" class="ag-plot"><defs><clipPath id="agFrame"><rect x="14" y="14" width="292" height="292" rx="6"/></clipPath></defs><g clip-path="url(#agFrame)">'+paths+'</g>'+marks+
   sym(160,160,'S',mint)+'<path d="M16 318v5h'+(f*scale)+'v-5" stroke="#dff5ff" fill="none"/><text x="'+(22+f*scale)+'" y="327">'+scale+' m</text><text x="229" y="327">Grid N ↑</text></svg>'+
   p('S · sample. Green shows its parcel record. Blue shows other areas. Dashed markers flag disputed positions. Only candidates in frame are drawn.')+
   p('UTM 21S · clipped for display. Distances use the full source geometry.')
 }

 function sample(t){
  const matches=related(t.key)
  const commentary={
   'LC-07':'A and B differ by only 2.29 m in distance from the sample. The farther shape shares its concession. The nearer one lies across the boundary. B also has conflicting coordinates.',
   'LC-08':'Card 10 changes parcels within 12.19 m. Only its written position shares the sample’s case number. Two polygons carry that same number.',
   'LC-12':'The nearest shape shares the well’s concession but its written longitude is disputed. A well is not a working.',
   'LC-14':'The printed coordinate plots in Tacuarembó, over 90 km from the nearest mapped survey card. Check the borehole log before using it as local groundwater.',
   'LC-03':'Table 1 lists stages I–III here but only I–II on the UYFAR-11 water row. The separate 11–2 water row also has this position.',
   'LC-10':'This closed geode has a triple oxygen entry in supplement Table 2. Tables 7–8 have 11-2 instead. No ion values carried over.',
   'LC-11':'A separate closed geode water identifier. Its position is the same as the UYFAR-11 mineral and water entries.'
  }
  const siblings=d.samples.filter(v=>v!==t&&siteKey(t)===siteKey(v))
  return h(t.sample+' · '+t.type)+(commentary[t.key]?warn(commentary[t.key]):'')+
   section(t)+(t.key==='LC-07'?p(jump('grid/UY-308','Test the 75 km shift and parcel 1746')):'')+matches.map((r,i)=>p(jump('cards/'+r.candidate,('AB'[i]||'Also')+' · '+r.candidate)+' '+r.grid_m+' m · '+esc(find(r.candidate).place)+' · '+
    (r.shared?'shared case '+esc(r.shared):r.alternate?'only written coordinates share '+esc(r.alternate):'no shared case')+(r.status==='Disputed'?' · disputed shape':''))).join('')+
   p('Distances compare the published point to survey shapes. The mineral study includes both mines and natural exposures. None of these cards identifies the exact sampling face.')+
   grid([['Reported',t.material],['Flow',t.flow||'—'],['Stages',t.stages||'—'],['UTM 21S',t.easting+' E · '+t.northing+' N'],['Department',t.dept]])+
   (siblings.length?p('Same coordinates · '+siblings.map(v=>jump('samples/'+v.key,v.sample+' · '+v.type)).join(' ')):'')+
   (t.key==='LC-14'?'':p(point(siteKey(t),'Open sample position')))+
   p(t.type==='Minerals'?jump('growth/AG-8','Growth evidence')+' '+jump('inclusions/FI-4','Inclusion populations'):
    t.key==='LC-10'?file('cells','Table 2 cells'):jump('water/'+t.key,'Inspect water chemistry'))+
   parcels(t)+p(paper(7,'Arduin-Rode et al. · Table 1, row '+t.row)+' · '+file('compare','Both candidates')+' · '+file('nearest','Mapped cards only'))
 }
 function fluid(t){
  return h(t.host+' · '+t.kind)+grid([['Population',t.fluid],['Ice melting · °C',t.ice],['Salt · wt% NaCl eq.',t.salt],['Homogenization · °C',t.th],['Retrograde · °C',t.retro||'Blank'],['Texture',t.texture||'Blank']])+
   (t.key==='FI-4'?warn('Table 1 of the supplement gives 16–60 °C and 0–2.9 wt%. The results on p. 708 give 15–55 °C and up to 3.0 wt%. Both are retained.'):'')+
   (t.key==='FI-9'?warn('This joint amethyst and quartz population is associated with deformation. It cannot set the primary growth temperature.'):'')+
   p('Uruguay · grouped results. No individual sample key. Ice melting and the temperature of maximum density are separate salinity estimates. The paper discusses stretching and leakage.')+
   p('The authors estimate primary growth mostly at 15–60 °C across stages. Raw homogenization ranges can be wider.')+
   p(supp+' · Table 1, row '+t.row+' · type from row '+t.type_row+' · '+file('cells','Cell index'))+
   p(paper(12,'Results p. 708')+' · '+paper(17,'Interpretation p. 713'))+
   p(jump('water/LC-11','Compare cavity water')+' '+jump('stages/IIa','Brazilian salinities'))
 }
 const waters=d.samples.filter(t=>d.water.some(v=>v.key===t.key))
 function water(t){
  const rows=d.water.filter(v=>v.key===t.key)
  const at=(i,k)=>rows.find(v=>v.table===String(i)&&v.label===k).value
  return h(t.sample+' · '+rows[0].source)+
   warn('Bulk water, not a microscopic fluid inclusion. Collection water may differ from the solution that grew the crystals.')+
   (t.key==='LC-09'?warn('This geode was already open. The authors flag possible contamination at 48.49 mg/L nitrate.'):'')+
   (t.key==='LC-14'?warn('PÑang, PNang and Pnang are treated as candidate spellings. The printed location requires review.'):'')+
   p('K is '+at(7,'K')+' in Table 7 and '+at(8,'K')+' mg/L in Table 8. Both entries survive. The methods list both ICP-OES and ion chromatography for K without assigning these cells.')+
   p('The printed HBr heading is retained. The methods describe bromide. Si is elemental silicon, not silica. Printed zeros have no detection limit assigned here.')+
   [6,7,8].map(i=>h('Table '+i+' · row '+rows[0].row)+grid(rows.filter(v=>+v.table===i).map(v=>['c'+v.col+' · '+v.label,v.value+' '+v.units]))).join('')+
   p(jump('samples/'+t.key,'Check the sample location'))+
   p(supp+' · '+file('water','Readings and sample spellings')+' · '+paper(9,'Analytical methods')+' · '+paper(16,'Water interpretation'))
 }
 const brcopy=(n,l)=>link(d.brazil[0].copy.split('#')[0]+'#page='+n,l)
 function brazil(t){
  const matches=d.hydrogen.filter(r=>r.location===t.key)
  return h(t.name+' · Ametista do Sul')+(t.hold?warn(t.hold+'. The other seven references are near 27° S. No correction applied.'):p(point(t.key)))+
   grid([['Mine samples',t.samples],['West · DMS',t.west],['South · DMS',t.south],['Decimal',t.lat+', '+t.lon]])+
   p('Mine-level location from Gilg et al. The authors give no datum in this list. Coordinates use the published hemispheres without a datum shift.')+
   (matches.length?p(matches.map(v=>jump('hydrogen/'+v.key,v.sample+' · δD '+v.delta_D_permil_VSMOW+'‰')).join(' ')):p('No extracted amethyst δD linked here.'))+
   (t.hold?'':core(t))+p(jump('stages/IIa','Compare the district with Vugg'))+
   p(brcopy(4,'University copy · p. 864')+' · '+file('brazil','DMS and sample IDs'))
 }
 function isotope(t){
  return h(t.site+' · '+(t.code==='BR'?'Brazil':'Uruguay'))+
   grid([['Sample',t.sample],['Host',t.host],['δD · V-SMOW',t.delta_D_permil_VSMOW+' ‰'],['Method',t.method]])+
   p(esc(t.scale)+'. The authors discuss mixing between inclusion types. This is not the oxygen isotope value of the crystal.')+
   (t.location?p(jump('brazil/'+t.location,'Check the mine reference')):p('No sample coordinate assigned from a name or a nearby survey card.'))+
   p(brcopy(11,'Gilg et al. · Table 1, δD')+' · '+brcopy(4,'Method p. 864')+' · '+file('hydrogen','Isotope register'))
 }
 function growth(t){
  return h((t.code==='BR'?'Ametista do Sul':'Los Catalanes')+' · '+t.stage)+
   '<div class="ag-path">'+esc(t.earlier)+'<br>↓<br>'+esc(t.later)+'</div>'+p(esc(t.limit))+
   p(link(t.doi,t.locator)+' · '+file('growth','Growth observations'))+
   p('Each study has its own staging. Stage III in Uruguay is late calcite. The Brazilian authors distinguish two post-amethyst stages.')+
   p(t.code==='BR'?jump('stages/III','Compare the two calcite stages'):jump('inclusions/FI-5','Compare late calcite inclusions'))
 }
 function stages(t){
  const x=v=>64+v*39.5
  const bars=d.stages.map((v,i)=>{
   const y=36+26*i
   const color=v===t?amber:mint
   return '<text x="9" y="'+(y+4)+'" fill="'+color+'">'+v.key+'</text>'+
    (v.salt_low?'<rect x="'+x(+v.salt_low)+'" y="'+(y-5)+'" width="'+((v.salt_high-v.salt_low)*39.5)+'" height="10" rx="3" fill="'+color+'"/>':
     '<text x="91" y="'+(y+4)+'">No inclusions reported</text>')
  }).join('')
  return h('Can one fluid explain the geode?')+
   p('Vugg · amethyst_geode at '+t.revision.slice(0,9)+' · Ametista do Sul, Brazil')+
   grid([['Opening',t.model_C+' °C'],['Salt input','4 per mille'],['Activity proxy',t.proxy_wt_pct+' wt%']])+
   '<svg class="ag-plot" viewBox="0 0 320 201" role="img" aria-label="Brazilian stage salinities and the Vugg opening proxy"><text x="9" y="16">wt% NaCl equivalent</text><text x="195" y="16" fill="#d5b3ff">Model · 0.4</text>'+
   bars+'<path d="M'+x(.4)+' 22v152" stroke="#d5b3ff" stroke-width="2" stroke-dasharray="3 2"/>'+
   Array.from({length:7},(_,i)=>'<text x="'+(x(i)-3)+'" y="192">'+i+'</text>').join('')+'</svg>'+
   h(t.key+' · '+t.host)+grid([['Salt · wt% NaCl eq.',t.salt_low?t.salt_low+'–'+t.salt_high:'Unknown'],['Temperature',t.temperature_C?t.temperature_C+' °C':'Unknown'],['0.4 wt% screen',t.salt_test],['160 °C screen',t.temp_test]])+
   p(esc(t.remark))+
   warn('The opening temperature overlaps Triz. The salinity proxy overlaps stage IV in a different study. Neither comparison tests a complete starting fluid.')+
   p('Gilg et al. stimulated bubbles in liquid inclusions and used density maxima. Raman evidence for sulfate at 981 cm⁻¹ does not give a concentration. Triz uses two-phase observations and a different interpretation.')+
   p('The next test needs a primary inclusion population tied to the earliest rim, with both temperature and solute measurements.')+
   p(link(t.doi,t.locator)+' · '+link(t.copy,'Gilg et al.')+' · '+file('stages','Calculations'))+
   p(link(repo+'broths.csv','Recipe snapshot')+' · '+link(repo+'salinity-audit.csv','Salinity audit')+' · '+jump('growth/AG-4','See the growth order'))
 }

 function gridCheck(t){
  const r=find(t.key),q=d.plan,all=[...q.adjacent,...q.request,...q.current]
  const left=Math.min(...all.map(v=>v[0])),top=Math.max(...all.map(v=>v[1]))
  const f=290/(Math.max(...all.map(v=>v[0]))-left)
  const points=ring=>ring.map(([x,y])=>[15+(x-left)*f,39+(top-y)*f].join(',')).join(' ')
  const chart='<svg viewBox="0 0 320 214" class="ag-plot" role="img" aria-label="Conditional overlay of request 494/11 and two current concession polygons">'+
   '<text x="14" y="21">Padrón 1746 · boundary check</text>'+
   '<polygon points="'+points(q.adjacent)+'" stroke="#a5caff" fill="#264262"/>'+
   '<polygon points="'+points(q.current)+'" stroke="'+mint+'" fill="#1f5a56"/>'+
   '<polygon points="'+points(q.request)+'" stroke="'+amber+'" fill="none" stroke-width="1.8" stroke-dasharray="5 3"/>'+
   '<text x="48" y="123">307/92</text><text x="123" y="90">494/11</text>'+
   '<path d="M15 175v5h'+(500*f)+'v-5" stroke="#d9f5ff" fill="none"/><text x="76" y="183">500 m</text><text x="228" y="183">Grid N ↑</text>'+
   '<text x="14" y="203" fill="'+amber+'">Dashed · 2016 list, trial projection</text></svg>'
  return h(t.key+' · '+r.place)+p(esc(r.note))+
   grid([['Legacy grid · X / Y',r.x_yacare+' / '+r.y_yacare],['Map to text',t.written_shape_gap_m+' m'],
    ['Test shift',t.loo_west_deg+'° west'],['Remaining distance',t.residual_1234_m+' m']])+
   p('The Phase II legend and EPSG operation 5386 reproduce all 412 usable survey shapes to within 1 cm. These are two representations of one location. Numerical agreement is not survey accuracy.')+
   p('Under older operation 1234, learn a common shift from the other eight longitudes. All nine held-out tests leave less than 1.34 m. The cause of the shift remains open.')+
   warn('Diagnostic only. No longitude was changed on the globe.')+
   p(jump('held/'+t.key,'Check this card')+' · '+file('grid','All conversions')+' · '+source('phase2.pdf','Grid legend p. 59',59))+
   h('Eight cards share one land number')+
   p('Padrón 1746 includes both candidates for UYFAR-07. The 2016 plan shows several permits. A land number cannot choose the sampling face.')+
   p(q.parcel.map(k=>jump('cards/'+k,k)).join(' '))+
   p(jump('samples/LC-07','Revisit the candidates'))+chart+
   p('Separate control on that land. The 2016 plan draws case 494/11 beside 307/92. Today’s file shows a '+q.shared_m.toFixed(2)+' m shared edge. The application’s six corners give '+(q.matched*100).toFixed(2)+'% intersection over union under the Yacaré assumption. They do not fix either candidate.')+
   p(source('1746.pdf','2016 · corners',34)+' · '+source('1746.pdf','Boundary',94)+' · '+source('1746.pdf','Permits',96)+' · '+file('plan','Trial points'))
 }
 function coverage(t){
  const uy=t.code==='UY'
  return h(uy?'Uruguay · field survey':'Brazil · published mine locations')+
   grid([['Core records',t.inventory],['Unplaced yearbook IDs',t.unplaced],['Separate references',t.survey],['On globe',t.mapped],['Held back',t.held],['Working references',t.working],['Near a core point',t.core_within_1km]])+
   p('The proximity count includes every released survey reference with at least one public core position within 1 km. Counts overlap and must not be added.')+
   (uy?p('973 rows reduce to 417 cards across 13 of 19 departments. Only 49 mapped cards explicitly describe extraction or a working. Of those, 44 lack a core point within 1 km.')+
   p(map('artigas','49 workings')+' · '+map('uycards','346 survey cards')+' · '+jump('held/UY-305','Test a disputed position'))+
   p('The separate cadastral screen includes public works, concessions and exploration. Four invalid geometries are excluded. These polygons are administrative records, not production reports.'):
   p('Seven underground mine citations plot near the study district. Angico remains withheld. Triz is a separate citation without a point here.')+p(jump('brazil/BRG-1','Inspect Angico')))+
   p(map('geodes','Explore geode sites')+' · '+file('countries','Country counts')+' · '+jump('stages/I','Test the opening fluid'))
 }
 const tabs={
  samples:['Study sites',d.samples,t=>t.sample+' · '+t.type,sample,'LC-07'],
  cards:['Survey cards',d.cards,t=>title(t)+' · '+t.minerals,survey,'UY-6'],
  held:['Held',d.cards.filter(t=>t.hold),title,survey,'UY-308'],
  grid:['Legacy grid',d.grid,t=>find(t.key).place,gridCheck,'UY-308'],
  brazil:['Brazil',d.brazil,title,brazil,'BRG-6'],
  stages:['Vugg',d.stages,t=>t.host,stages,'IIa'],
  inclusions:['Inclusions',d.inclusions,t=>t.host+' · '+t.kind,fluid,'FI-4'],
  water:['Waters',waters,title,water,'LC-11'],
  hydrogen:['Hydrogen',d.hydrogen,t=>t.site+' · '+t.sample,isotope],
  growth:['Growth',d.growth,t=>t.code+' · '+t.earlier+' → '+t.later,growth],
  countries:['Coverage',d.countries.map(r=>({...r,key:r.code})),t=>t.code==='UY'?'Uruguay':'Brazil',coverage]
 }
 const [label,list,name,render,first]=tabs[tab]||tabs.samples
 const current=list.find(t=>t.key===(id||first))||list[0]
 $('shBook').innerHTML='<style>#agPanel{overflow-wrap:anywhere}#agPanel .inlineButton{white-space:normal;text-align:left;max-width:100%;height:auto}#agPanel nav{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}#agPanel select{max-width:100%;box-sizing:border-box}#agPanel .ag-grid{width:100%;min-width:0;table-layout:fixed}#agPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#agPanel th{width:38%}#agPanel .ag-plot{display:block;width:100%;max-width:420px;height:auto;margin:10px auto;background:#081d2a;border-radius:10px;font:12px system-ui;fill:#deedf7;stroke:none}#agPanel .ag-path{text-align:center;line-height:1.6;border-left:2px solid #74efc9;background:#102936;padding:12px;color:#b7ffed}</style>'+
  '<section id="agPanel"><h3>Uruguay &amp; Brazil · Inside the geode</h3><nav>'+Object.entries(tabs).map(([k,[s]])=>jump(k,s,tab===k)).join(' ')+'</nav>'+
  pick('agPick',label,list.map(t=>[t.key,t.key+' · '+name(t)]),current.key)+
  '<nav style="justify-content:space-between"><button class="inlineButton" id="agPrev">← Previous</button><button class="inlineButton" id="agNext">Next →</button></nav><div id="agRead"></div>'+
  p('MIEM / DINAMIGE · Canteras and mining cadastre. MVOT / IGM · departments. '+source('license.html','Licencia de Datos Abiertos – Uruguay')+'. Grouped, projected and compared here.')+
  p(link(repo+'Artigas.md','Methods and caveats')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 const sel=$('agPick')
 sel.onchange=()=>{
  const t=list[sel.selectedIndex]
  $('agPrev').disabled=sel.selectedIndex===0
  $('agNext').disabled=sel.selectedIndex===list.length-1
  $('agRead').innerHTML=render(t)+p(map('registers/artigas/'+tab+'/'+t.key,'Link to this reading'))
 }
 for(const [k,delta]of [['agPrev',-1],['agNext',1]])$(k).onclick=()=>{sel.selectedIndex+=delta;sel.onchange()}
 sel.onchange()
}
