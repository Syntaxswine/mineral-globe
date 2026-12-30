// Named areas are separate from operations. Analytical rows are separate from inclusions.
function reefmapView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['areas']
 const u=reefmapData.urls,cache={}
 function data(k){
  const [fields,values]=reefmapData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={areas:'Reef plans',reserves:'Metals',facilities:'Operations',parcels:'Farm portions',trails:'Growth',laser:'Laser rows',check:'Mass balance',means:'Published means',contrast:'Copper test',archive:'Bukuka'}
 const jump=(k,l,on=false)=>go('reefmap/'+k,l,on)
 const csv=(k,l)=>link(repo+'ReefMap-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('areas/'+id,id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='areas'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="reefmapPanel"><h3>Southern Africa · Reefs & fluids</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 292 mapped and held areas<input type="search" id="rmFilter" placeholder="Mine, reef, country or ID"></label><p id="rmHits" aria-live="polite">Selected record and 99 others</p>':'')+
   '<div class="irSelect">'+pick('rmPick',label,options(list),current[key])+'</div><div id="rmRead"></div>'+p(link(repo+'ReefMap.md','Evidence guide')+' · '+csv('sources','Source files & hashes'))+'</section>'
  const sel=$('rmPick')
  const paint=()=>{
   $('rmRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/reefmap/'+tab+'/'+sel.value,'Direct link'))

  }
  sel.onchange=paint
  if(filter)$('rmFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.project,t.orebody,t.status,t.key,t.reference,t.country,t.province].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('rmHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 const fmt=x=>x===''?'—':Number(Number(x).toPrecision(4)).toString()
 const join=a=>a.filter(Boolean).join(' · ')
 const areas=data('areas')
 const ug=r=>r.key.startsWith('SZU-')
 const laser=(id,label)=>jump('laser/'+id,label||'Row '+id)
 const fmt5=x=>x===''?'—':Number(Number(x).toPrecision(6)).toString()
 const src=r=>pdf('zm',r.page,'PDF '+r.page)
 function plan(r,b){
  const rows=b?[r,b]:[r],parts=rows.map(t=>reefmapData.outlines[t.key])
  const points=parts.flat(2)
  let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity
  for(const [x,y]of points){
   xmin=Math.min(xmin,x);xmax=Math.max(xmax,x);ymin=Math.min(ymin,y);ymax=Math.max(ymax,y)
  }
  const c=Math.cos(r.lat*Math.PI/180),scale=Math.min(302/((xmax-xmin)*c||1),161/(ymax-ymin||1))
  const pos=([x,y])=>[(170+(x-(xmin+xmax)/2)*scale*c).toFixed(2),(111-(y-(ymin+ymax)/2)*scale).toFixed(2)]
  const path=(a,color)=>'<path d="'+a.map(ring=>'M'+ring.map(z=>pos(z).join(',')).join('L')+'Z').join('')+'" fill="'+color+'" fill-opacity=".41" stroke="'+color+'" stroke-width=".85" fill-rule="evenodd"/>'
  const scaleM=1.1132/scale,bar=[1,2,5,10,20,50,100,200,500,1000,2000,5000,10000,20000].filter(k=>k<=79*scaleM).pop()||1
  return svg('North up · '+rows.map(r=>r.name).join(' and '),232,
   rows.map((v,i)=>txt(i?178:9,16,v.orebody||v.basis,i?amber:mint)).join('')+
   parts.map((a,i)=>path(a,i?amber:mint)).join('')+
   rows.map((t,i)=>{const [x,y]=pos([t.lon*1e5,t.lat*1e5]);return '<circle cx="'+x+'" cy="'+y+'" r="3.5" fill="'+(i?amber:mint)+'" stroke="#0a1721" stroke-width="1.8"/>'}).join('')+
   '<path d="M13 211h'+(bar/scaleM).toFixed(1)+'" stroke="#ddd" stroke-width="2"/>'+txt(13,226,'≈ '+(bar<1000?bar+' m':bar/1000+' km'))+txt(302,220,'N ↑'))
 }
 if(tab==='areas')return show(p('Two mined layers can cover the same patch of ground. Explore 41 underground projections and 251 surface outlines in South Africa and Zimbabwe. The points mark interiors.'),'Working or outline',areas,'key',r=>r.key+' · '+r.name,'SZU-37',r=>{
  const other=ug(r)&&areas.find(x=>ug(x)&&x.key!==r.key&&x.project===r.project)
  const common=other&&data('overlap').find(x=>[x.a,x.b].includes(r.key)&&[x.a,x.b].includes(other.key))
  const ls=data('leases').filter(t=>t.key===r.key)
  const metals=data('reserves').filter(t=>t.areas.split(' ').includes(r.key))
  const ops=data('facilities').filter(t=>t.site===r.key)
  return title(r.name+' · '+r.country)+plan(r,other)+
   (other?p(join([file(r.key),file(other.key)])+' · '+(common?'Shared plan area covers '+fmt(common.a===r.key?common.xyA:common.xyB)+'% of the selected layer and '+fmt(common.a===r.key?common.xyB:common.xyA)+'% of the other.':'No positive area in common.')):'')+
   (r.site?p(globe(r.site)):warn('Held · '+r.hold))+
   p(ug(r)?'Surface projection only. Overlap cannot establish the depth or order of extraction.':'A pit outline can include reclaimed ground. Proximity to a lease cannot identify its operator.')+
   table([['Identifier',r.key],['Source',r.file+' · row '+r.ordinal],['Reference',r.reference],['Original area, m²',r.area_m2],['Geodesic check, m²',r.check_m2],['Polygon parts',r.parts],['Source geometry',r.raw],['Class',r.status||r.orebody],['Lease intersections',ls.length]])+
   (r.raw==='Valid Geometry'?'':p('Two repairs of a self-touching ring agree. All checks precede display simplification.'))+
   (ls.length?p('Overlapping lease labels · '+esc(ls.map(t=>t.project).join(' / '))):'')+
   p(join([metals.length&&jump('reserves/'+metals[0].ResourceID,'Compare reserve entries'),ops.length&&jump('facilities/'+ops[0].entry,'Yearbook links'),pdf('us',124,'USGS E5–6'),link(u['pg.zip'],'GIS'),csv('leases','Lease tests'),csv('overlap','Overlaps')]))
 })
 const R=data('reserves')
 if(tab==='reserves')return show(p('USGS Appendix C · grams of contained metal, by property, reef and confidence class. Keep historical reserves separate from production and from metal already mined.'),'Reserve entry',R,'ResourceID',r=>r.ResourceID+' · '+r.PropertyName+' · '+r.Orebody+' · '+r.ConfidenceCategory,'398',r=>
  title(r.PropertyName)+'<p>'+esc(r.Orebody+' · '+r.ReportingCode+' · '+r.ConfidenceCategory)+'</p>'+
  table(['Pt','Pd','Rh','Au'].map(k=>[k+' · g',r[k+'_grams']]).concat([['Source',r.CitationAbbrev],['Sheet1 row',r.row],['Full_refs row',r.full_rows]]))+
  (r.areas?p('Same project and reef · '+file(r.areas)):warn('No specific underground outline assigned.'))+
  p(join([link(u['pgc.zip'],'Appendix C'),csv('reserves','All 96 records')])))
 if(tab==='facilities')return show(p('Twelve new operation links cover 72 yearbook rows. Four other IDs remain open here. Repeated product entries do not represent separate pits.'),'USGS entry',data('facilities'),'entry',r=>r.facility+' · '+r.name+' · '+r.commodity,'FAC_ZAF0130_01',r=>
  title(r.name)+table([['Operator',r.operator],['Place',r.place],['Product',r.commodity],['Note',r.note]])+warn(r.review)+
  p(join([r.site&&file(r.site),link(r.url,'Yearbook row '+r.row),csv('facilities','All reviews')])))
 if(tab==='parcels')return show(p('144 directory rows name a candidate farm portion. Only 32 pass the location and mining footprint tests. A parcel reference locates land. The excavator is unknown.'),'South Africa · D1',data('portions'),'code',r=>r.code+' · '+r.name,'15736',r=>{
  const h=data('intersections').filter(t=>r.code===t.code)
  return title(r.name)+(r.site?p(globe(r.site)):warn('Held · '+r.hold))+table([['Material',r.commodity],['District',r.district],['As printed',r.farms],['Parent ID',r.parent],['Portion',r.number],['Candidate keys',r.candidates],['Parcel',r.parcel_key],['OBJECTID',r.oid],['Area · km²',r.km2],['Inside parent · %',r.within_pct],['Mining overlap · ha',r.ha],...h.map(x=>[x.footprint,x.ha+' ha'])])+
   p(join([link(r.url,'Directory row '+r.row),r.file&&link(u[r.file],'Parcel geometry'),csv('intersections','Footprint IDs')]))
 })
 const L=data('inclusions'),B=data('balance'),g=data('growth')
 const label=r=>r.id+' · '+r.site+' · '+r.sample+' '+r.flinc+' · '+r.type
 const showRows=a=>a.length?p(join(a.map(x=>laser(x)))):''
 if(tab==='trails')return show(p('Copperbelt · follow a texture to the source. Only three figure labels link directly to an appendix row.'),'Observation or interpretation',g,'id',r=>r.site+' · '+r.relation,'6',r=>
  title(r.relation)+p(esc(r.locator))+p(esc(r.observation))+warn(r.limit)+p(join([src(r),r.row&&laser(r.row,'Inspect row '+r.row),csv('growth','Evidence register')])))
 if(tab==='laser')return show(p('Greyling · Zambia · 212 labelled rows. Weight ratios are relative to Na. The appendix scales them to ppm using salinity. A label can recur across panels.'),'Appendix II',L,'id',label,'112',r=>{
  const b=B.find(t=>t.id===r.id),figure=g.find(t=>t.row===r.id)
  const fields=(+r.page<235?'Na Ca Mn Fe Ba':'Na Mg K Co Cu Zn Sr Ag Pb Mn').split(' ')
  return title(r.sample+' '+r.flinc+' · '+r.type)+
   p(join([src(r),jump('check/'+r.id,'Check calculation'),figure&&jump('trails/'+figure.id,figure.locator)]))+
   (figure?warn(figure.limit):'')+(b.duplicates?p('Same printed label elsewhere · '+b.duplicates.split(' ').map(x=>laser(x)).join(' ')):'')+
   (b.state==='unscaled'?warn('No numerical salinity here. Printed zeros cannot quantify concentrations.'):b.state==='no ppm panel'?warn('The source reports no Na concentration for this row.'):'')+
   p('wt% NaCl equivalent · '+esc(r.wt||'—')+' · total cations '+esc(r.cations||'—')+' ppm')+
   table([['Element','Ratio to Na  /  ppm'],...fields.map(k=>[k,(r['r'+k]||'—')+'  /  '+(r[k]||'—')])])+
   p('Dashes show empty cells. A printed 0 with a blank ratio does not establish absence.')+
   p(join([csv('cells','Page coordinates'),csv('inclusions','Full panels'),pdf('zm',231,'Method')]))
 })
 if(tab==='check')return show(p('129 complete rows balance within rounding. Another 74 lack numerical salinity and nine lack the ppm panel. This replays the author’s normalization.'),'Laser calculation',L,'id',label,'189',r=>{
  const b=B.find(t=>t.id===r.id)
  return title(b.state+' · '+r.sample+' '+r.flinc)+
   table([['Salinity · wt% NaCl eq.',r.wt],['Equivalent ppm',r.salt],['Cations · × 0.394',r.cations],['Sum of weight ratios',fmt5(b.weight_sum)],['Na · ppm',r.Na],['Na from rounded ratios',b.na_min?fmt5(b.na_min)+'–'+fmt5(b.na_max):''],['Sum of printed ppm',b.ppm_sum],['Difference · ppm',b.difference_ppm],['Recovered wt%',fmt5(b.back_wt)]])+
   warn('The same salinity sets the scale. Recovering it checks arithmetic only. No independent broth concentration follows.')+
   p(join([laser(r.id),src(r),pdf('zm',231,'Calculation'),csv('ratios','540 ratio tests')]))
 })
 const comparisons=data('compare').map((x,i)=>({...x,k:String(i+1)}))
 if(tab==='means')return show(p('Compare the printed chapter means with simple averages from candidate appendix blocks. Of 395 fields, 243 agree within rounding, 11 differ and 141 cannot be compared here.'),'Summary field',comparisons,'k',r=>r.table+' · '+r.label+' · '+r.field+' · '+r.verdict,comparisons.find(x=>x.band==='V'&&x.field==='wt').k,r=>{
  const chosen=r.used?r.used.split(' '):[]
  return title(r.label+' · '+r.field)+table([['Table '+r.table,r.raw],['Appendix mean',fmt5(r.average)],['Values used',r.n],['Rounding allowance',fmt5(r.allow)]])+warn(r.verdict)+
   (r.band==='V'&&r.field==='wt'?p('Fourteen entries at 24 and one at 40 give 25.0667 wt%. '+laser('189','Inspect the 40 wt% row')):'')+
   (r.band==='S'&&r.field==='rMn'?p('Omitting the line without a Na reference gives 0.5654. Membership remains unresolved.'):'')+
   p('r means weight ratio to Na, wt means equivalent wt%, otherwise ppm. A difference can reflect membership or weighting. Zeros without a scaling basis stay out of concentration means.')+
   p(join([src(r),csv('compare','Recount'),jump('means/'+comparisons.find(x=>x.band==='H'&&x.field==='Na').k,'Check the Chambishi Na difference')]))+showRows(chosen)
 })
 const checks=data('sensitivity')
 const ct=[...new Set(checks.map(x=>x.field))].map(key=>({key}))
 if(tab==='contrast')return show(p('Mufulira · do the hematite-bearing entries differ even before salinity sets the scale? Compare the mean and the range after omitting each reported value once.'),'Element or ratio',ct,'key',r=>r.key.startsWith('r')?r.key.slice(1)+'/Na':r.key+' · ppm','rCu',r=>{
  const groups=checks.filter(x=>x.field===r.key)
  return title(r.key.startsWith('r')?r.key.slice(1)+'/Na · weight ratio':r.key+' · ppm')+
   groups.map(x=>p(esc(x.sample+' · '+x.label+' · n = '+x.n))+table([['Mean',fmt5(x.mean)],['Median',fmt5(x.median)],['Omit one',x.drop_low?fmt5(x.drop_low)+'–'+fmt5(x.drop_high):'']])+p(jump('laser/'+x.ids.split(' ')[0],'First contributing row'))).join('')+
   warn('The he group contains trapped hematite. A laser can sample solids as well as fluid. Group differences alone cannot identify the dissolved fraction or prove a later pulse.')+
   p(join([pdf('zm',152,'Fig. 8.14'),pdf('zm',153,'Table 8.4'),csv('sensitivity','All row IDs')]))
 })
 if(tab==='archive')return show(p('Bukuka · 153 search hits, 100 distinct catalogue IDs. The 1956 Ontoev entry is a lead. Neither a code suffix nor the title ties 3/56 to a specific report or Buk-4 to pit 18.'),'Accession',data('archive'),'id',r=>r.id+' · '+(r.year||'?')+' · '+r.title,'300898',r=>{
  const hits=data('search').filter(t=>t.id===r.id)
  return title(r.id+' · '+r.title)+p(esc(r.author))+
   table([['Catalogue year',r.year],['Location',r.place],['Mineral',r.mineral],['Earlier review',r.previous],['Access',r.status]])+
   (r.note?warn(r.note):'')+p(join(hits.map((t,i)=>link(t.url,r.hits.split(' | ')[i]))))+
   p(join([link(r.url,'Catalogue target'),csv('search','Source rows'),go('map/KUK-1','Bukuka'),link('https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4','Pit 18 · Fig. 2')]))+
   p(join(['300898','126407','146770','146781','146739','454528','147510'].map(v=>jump('archive/'+v,v))))
 })
}
