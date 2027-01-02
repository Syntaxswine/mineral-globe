// Photographs, trial areas, dated rocks and catalogue positions have different spatial meanings.
function coveView(d,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,repo}){
 const find=(k,id)=>d[k].find(r=>r.key===id)
 const url=f=>find('sources',f).url
 const doc=(id,n,what)=>link(url(id+'.pdf')+'#page='+n,(what||id)+' · PDF '+n)
 const file=(id,what)=>link(repo+'Cove-'+id+'.csv',what)
 const sources=()=>p(link(repo+'Cove.md','Methods and limits')+' · '+file('sources','Files')+' · '+file('pages','Page hashes'))
 const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="#081b2b"/>'
 const band=(y,height,on)=>'<rect x="2" y="'+(y-height/2)+'" width="316" height="'+height+'" rx="4" fill="'+(on?'#233d57':'transparent')+'"/>'
 const jump=(tab,t,body)=>'<a href="#registers/nile/'+tab+'/'+t.key+'" aria-label="'+esc(t.key)+'">'+body+'</a>'
 const quarry=k=>to('quarries',k,k+' · '+find('quarries',k).name)
 const caseLink=()=>to('pelambres','C2','Compare five records')
 const dates=(k,name)=>to('dates',k,name||find('dates',k).name)
 const km=v=>(+v/1000).toFixed(2)+' km'
 const short=k=>k.replace('Zr','Zr ').replace('Mo','Mo ')
 function coverage(k){
  if(k==='GS')return h('King Edward Cove')+p('The project survey records earlier extraction at two sites. Six other areas stay in the reader. Prince Olav Harbour remains unresolved.')+
   p(anchor('covequarries','Show quarry references')+' · '+quarry('Q1')+' · '+quarry('Q2'))
  if(k==='CL')return h('Los Pelambres and Frontera')+p(caseLink()+' · '+anchor('pelambrestime','22 dated sample positions')+' · '+to('fia','F1','Eight trapped fluids'))
  return ''
 }
 function plan(t){
  const xy=v=>[25+(+v.lon+36.516)*11800,35+(-54.279-v.lat)*20200]
  let s=txt(12,18,'KING EDWARD COVE',teal)+txt(306,18,'N ↑','#bfcdde','end')
  for(const r of d.photos.slice(0,17)){
   const [x,y]=xy(r)
   s+=dot(x,y,2.6,r.key==='P11'?gold:'#7594ad')
  }
  const [x,y]=xy(find('photos','V1'))
  s+=dot(x,y,3,'#a1aebe')+txt(x-6,y+3,'Wharf','#b2c9de','end')
  for(const r of d.quarries){
   const [a,b]=xy(r),c=r===t?'#fff':r.site?teal:'#a3b6ca'
   const [dx,dy]=({Q1:[-4,-12],Q2:[-7,-12],Q3:[-14,18],Q4:[-15,-10],Q5:[9,12],Q5b:[-7,20],Q6:[4,-13],Q7:[3,-10]})[r.key]
   s+=jump('quarries',r,'<circle cx="'+a+'" cy="'+b+'" r="11" fill="transparent"/>'+dot(a,b,r===t?6:4,c)+txt(a+dx,b+dy,r.key,c,'middle'))
  }
  s+=line(202,181,292,181,teal,2)+txt(247,172,'~500 m',teal,'middle')
  return svg('Choose a survey area. Turquoise marks prior extraction.',195,s)
 }
 function quarries(t){
  const r=find('trials',t.key)
  return h(t.key+' · '+t.name)+plan(t)+p('White marks the selection. Teal marks earlier extraction. Grey areas were investigated. Small dots are habitat photographs.')+
   grid([['Terrain',t.terrain],['Material',t.commodity],['2018 field ranking',t.visit],['2019 plan',t.plan],['Trial pits',r.pits],['Depths · m',r.depth_m],['Above 30 mm · estimated %',r.over30_estimate_pct]])+
   p(esc(t.note))+(t.note!==r.reading?p(esc(r.reading)):'')+
   (t.site?p(anchor('mine/'+t.site,'View on Earth')+' · '+anchor('covequarries','Both sites')):warn('Investigation area only. No working pinned here.'))+
   (t.anchor?p('Site reference from habitat photograph '+to('photos',t.anchor,t.anchor)+'. This is an observation within the area. No trial pit coordinates are implied.'):
    p('Approximate Figure 2 position. Map labels and route lines cannot locate the excavation edge.'))+
   (t.key==='Q1'?warn('Natural Earth misses all five land observations here. The regional BAS polygon contains all five. No point was shifted.'):
    t.key==='Q2'?warn('The corrected sketch and the 2019 circle agree to about 4 m on the same base. That is no measure of field accuracy.'):
    t.key==='Q5b'?p(to('photos','P11','Inspect the displaced photograph')):'')+
   nav(d.photos.filter(q=>q.group===t.key).map(q=>to('photos',q.key,q.key)))+
   p(doc('app',t.page,'Site visit')+' · '+doc('app',r.page,'Pit notes')+' · '+doc('app',226,'Ranking')+' · '+doc('eia',58,'Revised plan'))+
   h('Did the quantities balance?')+
   grid(d.balance.map(q=>[q.key+' · '+q.unit,[q.first,q.second,q.third].filter(Boolean).join(' + ')+' = '+q.summed+' · printed '+q.printed]))+
   p('The 30 mm screen separates passing and retained masses. The design rows add wharf, slipway and mooring dolphin. All three printed totals are retained.')+
   p(doc('app',212,'Screen')+' · '+doc('eia',57,'Table 7')+' · '+file('balance','Arithmetic'))+
   p('Joe Corner reports about 3,500 tonnes for the wharf and dolphin during construction. His account gives no numbered source site or final total. '+doc('gs',27,'2020 field report'))+
   p(file('quarries','Eight sites')+' · '+file('trials','Trial pits')+' · '+to('countries','GS','Coverage'))
 }
 function photos(t){
  const v=t.group==='View',q=d.coast.filter(r=>r.key===t.key)
  return h((v?'Viewpoint ':'Habitat photograph ')+t.key)+
   grid([['Latitude','54° '+t.s_min+'′ S'],['Longitude','36° '+t.w_min+'′ W'],['Decimal degrees',t.lat+', '+t.lon],...q.map(r=>[r.file==='bas.zip'?'BAS land':'Natural Earth',r.inside==='1'?'Inside':'Outside'])])+
   (v?p('Scene control, separate from extraction. Figure 41 places this mark within '+find('checks',t.key).offset_m+' m of the printed coordinate. Views 5 and 6 share a location.'):
    p('Printed group '+quarry(t.group)+'. Nearest habitat group reference '+quarry(t.nearest)+' at '+t.distance_m+' m.'))+
   (t.key==='P11'?warn('Printed under Q5b but close to Q3. The minutes and original group remain unchanged.'):'')+
   p(doc('eia',t.page,'Photograph')+' · '+doc('eia',109,'Viewpoints')+' · '+file('checks','Grid tests')+' · '+file('coast','Shorelines'))+
   p(link('https://doi.org/10.5285/c1d83502-8799-4e3c-bdca-21db6a4405d4','Gerrish 2020 · BAS / UK Polar Data Centre')+' · '+file('photos','All positions'))
 }
 const links=d.links.map((r,i)=>({...r,id:r.key,key:'C'+(i+1)}))
 function pelambres(t){
  const a=find('distances',t.id),raw=find('latin',t.id)
  let body=txt(12,20,'Distance to Chilean installation',teal)
  links.forEach((r,i)=>{
   const y=43+29*i,n=+find('distances',r.id).to_install_m,c=t===r?'#fff':n>35000?gold:teal
   body+=jump('pelambres',r,band(y,28,t===r)+txt(9,y+4,r.id,c)+line(121,y,121+n/300,y,c,3)+dot(121+n/300,y,4,c)+txt(312,y+4,km(n),c,'end'))
  })
  return h('Los Pelambres · '+t.id)+svg('Five reported mine positions. Select a record.',181,body)+
   p(esc(t.name)+' · '+esc(t.commodity))+grid([['Source point',t.lat+', '+t.lon],['To Chilean point',a.to_install_m+' m'],['To north wall sample',a.to_wall_m+' m'],['Nearest dated position',a.nearest+' · '+a.to_nearest_m+' m']])+
   (raw?warn('Disputed location. Two 2005 commodity rows give the same point, 35.90 km from the Chilean installation. The shapefile agrees with its decimal columns. The pit identity at that point remains unverified.')+p(esc(raw.raw_lat)+' · '+esc(raw.raw_lon)+' · SHP FID '+raw.fid):'')+
   p(go('map/'+t.id,'Inspect original record')+' · '+dates(a.nearest,'Nearest dated rock')+' · '+dates('Mo8','North wall'))+
   p('The Chilean survey gives 360000 E, 6490500 N in PSAD56 / UTM 19S. Its datum operation has a stated 17 m accuracy. Survey points, production references and samples may differ within one deposit.')+
   p(anchor('pelambrestime','Dated rocks')+' · '+to('fia','F1','Quartz fluid pulses')+' · '+file('distances','Separation audit')+' · '+doc('area',8,'Geological map'))
 }
 function chronology(t){
  const subset=d.ages.filter(r=>r.page===t.page).sort((a,b)=>b.age_Ma-a.age_Ma)
  const x=a=>111+46*(14-a)
  let s=txt(8,17,'Age in Ma · reported ±2σ',teal)
  for(const v of [14,13,12,11,10])s+=txt(x(v),38,v,'#a7c5de','middle')+line(x(v),42,x(v),47+subset.length*21)
  subset.forEach((r,i)=>{
   const y=58+21*i,c=t===r?'#fff':r.unit==='Los Pelambres'?teal:gold,a=+r.age_Ma,err=+r.two_sigma_Ma
   s+=jump('dates',r,band(y,20,t===r)+txt(8,y+3,short(r.key),c)+txt(94,y+3,r.age_Ma,c,'end')+line(x(a+err),y,x(a-err),y,c,3)+dot(x(a),y,3.6,c))
  })
  return svg('Dated samples from older to younger. Select a row.',51+subset.length*21,s)
 }
 function ages(t){
  const a=find('ages',t.key),cut=find('cuts',t.key),mo=!!cut
  const lab=(mo?['Arizona','Alberta','AIRIE · Colorado State']:['Arizona','Macquarie'])[a.lab-1]
  return h(t.name+' · '+t.unit)+p(esc(mo?'Re–Os · molybdenite':'U–Pb · zircon')+' · '+esc(lab))+
   chronology(a)+p('White marks the selection. Teal indicates Los Pelambres and amber includes Frontera and its transition zone.')+
   grid([['Age · Ma',a.age_Ma+' ± '+a.two_sigma_Ma],['Locality',a.locality],['PSAD56 · 19S',a.east+' E / '+a.north+' N'],[mo?'Vein':'Suite',a.suite],...(mo?[['Re · ppm',a.Re_ppm],['¹⁸⁷Re · ppm',a.Re187_ppm],['¹⁸⁷Os · ppb',a.Os187_ppb]]:[])])+
   (cut?h('Evidence in this sample')+grid([['Earlier',cut.earlier],['Dated',cut.dated],['Later',cut.later]])+p(esc(cut.note)):'')+
   (['Mo2','Mo3'].includes(t.key)?warn('MAM-17 (714) appears under two laboratories. Their reported ±2σ intervals do not overlap. No pooled age or new growth event inferred.'):'')+
   nav(d.dates.filter(r=>r.anchor===t.anchor&&r!==t).map(r=>dates(r.key,r.key+' · same coordinates')))+
   p(anchor('mine/NIL-'+t.anchor,'Locate shared position')+' · '+doc('area',a.page,'Table '+(mo?'6':'5')+' row '+a.row)+' · '+file('ages','Age table'))+
   p('26 determinations at 22 coordinate pairs. No sample assignment to the separate fluid study.')+
   p(dates(mo?'Zr1':'Mo2',mo?'Zircon dates':'Molybdenite dates')+' · '+caseLink()+' · '+to('fia','F1','Inclusion study'))
 }
 function fia(t){
  const x=v=>51+(v-270)*1.47,y=v=>173-v*3.2
  let body=txt(10,17,'wt% NaCl equivalent',teal)
  for(const n of [10,20,30,40])body+=line(44,y(n),310,y(n))+txt(36,y(n)+3,n,'#b2c9de','end')
  for(const n of [280,320,360,400,440])body+=txt(x(n),189,n,'#b2c9de','middle')
  body+=txt(177,207,'Homogenization temperature · °C',teal,'middle')
  for(const r of d.fia){
   const [a,b=a]=r.Th_C.split('-').map(Number),[l,u=l]=r.salinity_wt_NaCl_eq.split('-').map(Number)
   const c=r.kind==='Brine'?teal:gold
   body+='<rect x="'+(x(a)-1)+'" y="'+(y(u)-1)+'" width="'+(x(b)-x(a)+2)+'" height="'+(y(l)-y(u)+2)+'" stroke="'+c+'" fill="'+c+'" fill-opacity="0.08"/>'
  }
  const [a,b=a]=t.Th_C.split('-').map(Number),[l,u=l]=t.salinity_wt_NaCl_eq.split('-').map(Number)
  body+='<rect x="'+(x(a)-1)+'" y="'+(y(u)-1)+'" width="'+(x(b)-x(a)+2)+'" height="'+(y(l)-y(u)+2)+'" stroke="white" stroke-width="2" fill="#fff" fill-opacity="0.24"/>'
  for(const v of d.marks){
   const a=x(+v.Th_C),b=y(+v.salt_eq)
   body+=line(a-3,b-3,a+3,b+3,'#ff9397',2)+line(a-3,b+3,a+3,b-3,'#ff9397',2)
  }
  return h('Los Pelambres · FIA '+t.number)+
   p('A fluid inclusion assemblage groups cavities interpreted to have formed together. Choose one to highlight the reported limits.')+
   nav(d.fia.map(r=>to('fia',r.key,'FIA '+r.number)))+svg('Brine and vapour ranges with two figure anomalies',218,body)+
   grid([['Fluid',t.kind],['Th · °C',t.Th_C],['NaCl eq · wt%',t.salinity_wt_NaCl_eq]])+
   p('Teal shows brines and amber shows vapour. White marks the selection. Each box spans the two printed ranges. Individual temperature and salinity pairs are unavailable.')+
   warn('Red crosses trace isolated Figure 2 symbols near 300 °C. They fall outside the table ranges. No corrected values or individual inclusion records inferred.')+
   h('One grain, several episodes')+
   p('The optical view suggests boiling. Cathodoluminescence places brines along growth zones and vapour inclusions across them or in overgrowths. The authors interpret the latter as secondary.')+
   p('Proposed growth order · 1 → 2 → 3 → {4, 5}. The text supplies no order within the last pair. It also singles out two of ten inclusions in FIA 4 for halite dissolution.')+
   p('The prose groups brine salinities at 33.5–40.7 and later 35–41. Table 1 spans 34–41. The text gives vapour temperatures of 385–436 °C and Table 1 spans 380–440 °C.')+
   p(doc('fia',2,'Figure 1')+' · '+doc('fia',3,'Table 1')+' · '+doc('fia',4,'Figure 2')+' · '+file('marks','Pixel readings'))+
   p(caseLink()+' · '+to('living','L1','Another quartz and carbonate system'))
 }
 function living(t){
  return h('Livingston Island · Barnard Point')+p(esc(t.stage))+
   grid([['Material',t.material],['Temperature · °C',t.temperature_C],['Equivalent wt%',t.equiv_wt_pct],['Basis',t.basis]])+
   p(esc(t.reading))+warn('Abstract only. The two salinity conventions are distinct. No sample coordinates, individual readings or extraction claims.')+
   nav(d.living.map(r=>to('living',r.key,r.key+' · '+r.stage)))+
   p(link(url('nora.html'),'Armstrong and Willan · 1996')+' · '+link(url('living.html'),'BAS record')+' · '+file('living','Interpretations'))
 }
 function archive(t){
  return h('Al Wajh · Japanese mission')+p(esc(t.reading))+p(doc(t.file,t.page,t.locator))+
   nav(d.archive.map(r=>to('archive',r.key,r.locator)))+
   p('JGM-A-1 and 海外1965-1 are promising catalogue leads. The authors and editions differ. A common subject and page count cannot identify a plate.')+
   warn('The primary plan remains missing. Compare MODS 1243 with HJ-27. Both may repeat a single whole-minute location. No transfer of the 29 samples.')+
   p(to('mods','M59-24','Kwar Ash Shamali')+' · '+go('hijaz/workings/HJ-27','Khor ash Shamali')+' · '+file('archive','Five citations'))
 }
 const tabs={
  quarries:['King Edward Cove',d.quarries,t=>t.name,quarries,'Q1'],
  photos:['Photo positions',d.photos,t=>t.group,photos,'P11'],
  pelambres:['Los Pelambres',links,r=>r.id+' · '+r.commodity,pelambres,'C2'],
  dates:['Dated rocks',d.dates,r=>r.name+' · '+r.commodity,ages,'Mo2'],
  fia:['Quartz pulses',d.fia,t=>t.kind,fia,'F1'],
  living:['Livingston',d.living,t=>t.material,living,'L1'],
  archive:['Al Wajh',d.archive,t=>t.locator,archive,'H4']
 }
 return {tabs,coverage,sources}
}
