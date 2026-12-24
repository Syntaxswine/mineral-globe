// Preview a coordinate hypothesis without adding it to the mine inventory.
const spainView=(()=>{
 const verdicts={
  'survey match':['14 · Survey matches','The survey supports a mapped position. Five original points retain their coordinates and nine use the printed metres. Check the station link and any conflicting labels below.'],
  'reprojected':['47 · UTM matches','The printed pair matches the reconstructed metres. Reprojecting the station in zone 31N puts it inside the province, municipality and sheet. Only the reconstructed location enters mine counts.'],
  'UTM conflict':['2 · UTM conflicts','The report and the inverse calculation disagree. The working stays out of the inventory. Compare the printed station with the six-degree estimate.'],
  'restored':['2 · Restored unchanged','The original point falls inside the named municipality, province and expected sheet. The coarse outline missed this location. This verifies geographic consistency only.'],
  'sheet only':['17 · Sheet only','The sheet fits. The published province does not. Check the locality assignment against the field card.'],
  'conflict':['53 · Other conflicts','The original misses the named province and expected sheet. No tested longitude change satisfies all three checks. Recover the field coordinates and sheet reference.']
 }
 const docs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const status=a=>({'survey match':'Mapped · survey match','restored':'Original restored','reprojected':'Mapped · reconstructed','UTM conflict':'UTM conflict · held','sheet only':'Sheet matches only','conflict':'Unresolved'})[a.decision]
 const coord=(a,east)=>a.latitude+'°, '+(east?a.candidate_lon:a.longitude)+'°'
 let data,all=[],stations={},current,filter='',query=''
 function proof(u){
  if(!u)return ''
  const source=u.report_url.split('#')[0]+'#page='
  return '<div class="esProof"><strong>Station '+u.station+' · '+esc(u.report)+' · 1996</strong>'+
   '<small>'+esc(u.place+' · '+u.material+' · '+u.status)+' · sheet '+u.sheet+'</small>'+
   '<table><thead><tr><th>UTM metres</th><th>East</th><th>North</th></tr></thead><tbody>'+
   '<tr><td>Printed</td><td>'+u.easting+'</td><td>'+u.northing+'</td></tr>'+
   '<tr><td>Reconstructed</td><td>'+u.reconstructed_e+'</td><td>'+u.reconstructed_n+'</td></tr></tbody></table>'+
   (u.note?'<p class="gold">'+esc(u.note)+'</p>':'')+
   (u.site_id==='ES-0414004'?'<small>Nine neighbouring stations place the map symbol about 0.2 km from the reconstruction and 29.8 km from the printed pair. Typical check error is 0.62 km (RMS). The map supports the area only.</small>'+link(docs+'Vugg-methods.md#penalba-map-check','Inspect map calculation'):'')+
   '<small>Maps specify UTM on the International ellipsoid. ED50 and zones are inferred. The BDMIN point converted back to zone 30N lands '+u.inverse_residual_m+' m from the rounded pair. Compare the rounded pair with the printed values.</small>'+
   '<small>Printed pair in 31N via IGN PENR2009 · '+u.printed_lat+'°, '+u.printed_lon+'° · '+esc(u.printed_at||'No municipality')+' · '+u.distance_from_plus6_m+' m from the +6° estimate. Calculation precision does not measure survey accuracy.</small>'+
   '<div class="mineActions">'+link(u.report_url,'Station table · p. '+u.page)+(u.also_page?link(source+u.also_page,'Also p. '+u.also_page):'')+link(source+u.map_page,'Map · p. '+u.map_page)+link(docs+'Vugg-Spain-UTM.csv','All 49 calculations')+'</div>'+
   (u.pair_match==='no'?'<button class="inlineButton" id="esPrinted">Preview printed pair in 31N ↗</button>':'')+'</div>'
 }
 function nearby(a){
  const n=data.cvc.reviews[a.site_id]
  if(!n)return ''
  return '<div class="esProof"><strong>Station '+n.station+' · identity unresolved</strong>'+
   '<small>Basque-Cantabrian survey · '+esc(n.verdict)+' · '+n.distance_m+' m from the BDMIN point</small>'+
   '<table><thead><tr><th>Metres</th><th>East</th><th>North</th></tr></thead><tbody>'+
   '<tr><td>BDMIN</td><td>'+n.original_e+'</td><td>'+n.original_n+'</td></tr>'+
   '<tr><td>Survey</td><td>'+(n.original_e+n.delta_e)+'</td><td>'+(n.original_n+n.delta_n)+'</td></tr></tbody></table>'+
   '<small>Inverse ED50 / 30N assumed · '+esc([n.substance||'No material listed',n.state,n.uses].join(' · '))+'</small>'+
   '<small>Annex 1 · '+esc(n.station_line)+'</small><p class="gold">'+esc(n.assessment)+'</p>'+
   '<small>Other BDMIN working records within 500 m of the station · '+esc(n.others_500m||'none found')+'</small>'+
   '<div class="mineActions">'+link(n.annex_url,'Annex · station '+n.station)+link(n.report_url,'Report · p. '+n.main_page)+link(docs+'Vugg-Spain-leads.csv','All 15 leads')+'</div>'+
   (a.site_id==='ES-0086016'?'<button class="mineAction" id="esHistory">Historical maps &amp; water ↗</button>':'')+
   (n.station_decision==='mapped'?'<button class="mineAction" id="esStation">Visit separate survey station ↗</button>':'')+'</div>'
 }
 function evidence(s){
  if(!s)return ''
  return '<div class="esProof"><strong>'+esc(s.municipality)+' · station '+s.station+'</strong>'+
   '<small>'+esc([s.linkage,s.material,s.state,'sheet '+s.printed_sheet].join(' · '))+'</small>'+
   '<table><thead><tr><th>UTM zone</th><th>East (m)</th><th>North (m)</th></tr></thead><tbody>'+
   '<tr><td>Survey '+s.zone+'N</td><td>'+s.easting+'</td><td>'+s.northing+'</td></tr>'+
   '<tr><td>Inverse '+s.inverse_zone+'N</td><td>'+s.recovered_e+'</td><td>'+s.recovered_n+'</td></tr></tbody></table>'+
   '<small>'+esc(s.basis+' · PENR2009 · '+s.station_lat+'°, '+s.station_lon+'° · '+(s.station_at||'No matching municipality')+' · sheet '+(s.station_sheets||'unknown'))+'</small>'+
   '<p class="gold">'+esc(s.note)+'</p><small>Decision · '+esc(s.action)+'. Inverse metres are rounded from the published point. The checks below use the original BDMIN labels.</small>'+
   '<div class="mineActions">'+link(s.report_url,esc(s.report)+' · PDF p. '+s.page)+link(docs+'Vugg-Spain-surveys.csv','All 86 follow-ups')+'</div></div>'
 }
 function open(payload,id,reset=false){
  data=payload
  const rows=data.spain
  stations=data.utm
  all=rows
  if(reset){filter='';query=''}
  display('Spanish coordinate review',
   '<div id="esAudit"><div class="mineActions"><button class="inlineButton" id="esMines">← Mine search</button><span>135 reviewed · 63 mapped · 72 held</span></div>'+
   '<div class="esSelectors"><select id="esFilter" aria-label="Coordinate outcome"></select><input id="esQuery" type="search" placeholder="Town, code or material" aria-label="Search Spanish positions"></div>'+
   '<div class="esSelectors"><select id="esPick" aria-label="Spanish working"></select><div class="mineActions"><button id="esPrev" class="inlineButton">← Previous</button><span id="esCount"></span><button id="esNext" class="inlineButton">Next →</button></div></div>'+
   '<div id="esDetail" aria-live="polite"></div></div>')
  const f=$('esFilter'),q=$('esQuery'),pick=$('esPick')
  f.add(new Option('All 135 positions',''))
  f.add(new Option('15 · Survey leads','leads'))
  for(const [key,[title]] of Object.entries(verdicts))f.add(new Option(title,key))
  f.value=filter;q.value=query
  $('esMines').onclick=()=>{$('mineBrowse').click()}
  let matches=[]
  const norm=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
  function update(){
   filter=f.value;query=q.value
   const parts=norm(query).trim().split(/\s+/)
   matches=rows.filter(a=>(!filter||a.decision===filter||filter==='leads'&&data.cvc.reviews[a.site_id])&&parts.every(t=>norm([a.site_id,a.town,a.province,a.substance,a.raw_at,data.cvc.reviews[a.site_id]?.verdict,data.cvc.reviews[a.site_id]?.station_line,data.survey86[a.site_id]?.municipality,data.survey86[a.site_id]?.station].join(' ')).includes(t)))
   pick.replaceChildren()
   for(const a of matches)pick.add(new Option(a.site_id+' · '+a.town,a.site_id))
   pick.disabled=!matches.length
   if(matches.some(a=>a.site_id===id))pick.value=id
   draw()
  }
  function draw(){
   const i=pick.selectedIndex,a=matches[i]
   $('esPrev').disabled=i<=0;$('esNext').disabled=i<0||i===matches.length-1
   $('esCount').textContent=(i+1)+' / '+matches.length
   const body=$('esDetail')
   if(!a){body.innerHTML='<p>No positions match these filters.</p>';return}
   id=a.site_id;current=a
   const u=stations[id],s=data.survey86[id],kept=s?.action==='retain coordinates'
   const row=(title,bits)=>'<tr><td>'+title+'</td>'+[...bits].map(t=>'<td class="'+(t==='1'?'mineRegional':'')+'">'+({'1':'Inside','0':'Outside','?':'Unknown'})[t]+'</td>').join('')+'</tr>'
   body.innerHTML='<div class="esPlace"><strong>'+esc(a.town)+'</strong> · '+esc(a.province)+' · '+esc(a.substance||'Material unlisted')+' <span class="'+(a.decision==='restored'?'mineRegional':'gold')+'">'+esc(status(a))+'</span></div>'+
    '<div class="esPositions"><section><small>Original · '+esc(a.raw_at||'No municipality at point')+'</small><strong>'+coord(a,false)+'</strong><button class="mineAction" id="esOriginal">'+(a.decision==='restored'||kept?'Visit working':'Inspect source position')+' ↗</button></section>'+
    (s?.action==='use station metres'?'<section><small>Mapped · '+esc(s.municipality)+'</small><strong>'+s.station_lat+'°, '+s.station_lon+'°</strong><button class="mineAction" id="esVisit">Visit working ↗</button></section>':a.decision==='reprojected'?'<section><small>Mapped · station '+u.station+'</small><strong>'+u.printed_lat+'°, '+u.printed_lon+'°</strong><button class="mineAction" id="esVisit">Visit working ↗</button></section>':a.candidate_lon!==''?'<section><small>+6° hypothesis · excluded from inventory</small><strong>'+coord(a,true)+'</strong><button class="mineAction" id="esCandidate">Preview candidate ↗</button></section>':'')+'</div>'+
    '<p>'+verdicts[a.decision][1]+'</p>'+proof(u)+evidence(s)+nearby(a)+'<table><thead><tr><th>Longitude</th><th>Province</th><th>Town</th><th>Sheet</th></tr></thead><tbody>'+
    row('Original',a.original)+row('6° east',a.plus6)+row('6° west',a.minus6)+row('Sign reversed',a.reverse_sign)+(u?row('UTM 31N',u.printed_checks):'')+'</tbody></table>'+
    '<small>IGN · '+esc(a.town_name?a.town_name+' '+a.town_code:'Municipal name unresolved')+' · IGME sheet '+a.sheet+' · FID '+esc(a.sheet_features)+'</small>'+
    '<small>Sheet number inferred from the first four digits. This worked for 15,979 of 16,726 previously mapped positions. Only the four longitude tests keep latitude fixed.</small>'+
    '<small>'+esc(a.input)+' · row '+a.data_row+' · original boundary gap '+a.original_gap_deg+'°</small>'+
    '<small>Obra derivada de Unidades administrativas 2026 CC BY 4.0 ign.es · Hojas 50 ©CN Instituto Geológico y Minero de España (IGME) · AngelPrieto</small>'+
    '<div class="mineActions">'+link(a.source_url,'BDMIN row')+link(docs+'Vugg-Spain-review.csv','Review table')+link(docs+'Vugg-methods.md#spanish-coordinate-review','Methods')+link('https://syntaxswine.github.io/mineral-globe/#spain-review/'+a.site_id,'This review')+'</div>'
   $('esOriginal').onclick=()=>a.decision==='restored'||kept?mineLayer.jump(id):preview(false)
   if($('esHistory'))$('esHistory').onclick=()=>overlapView(data)
   if($('esStation'))$('esStation').onclick=()=>mineLayer.jump('CVC-'+data.cvc.reviews[id].station)
   if($('esVisit'))$('esVisit').onclick=()=>mineLayer.jump(id)
   if($('esPrinted'))$('esPrinted').onclick=()=>preview('printed')
   if($('esCandidate'))$('esCandidate').onclick=()=>preview(true)
  }
  f.onchange=q.oninput=update;pick.onchange=draw
  $('esPrev').onclick=()=>{pick.selectedIndex--;draw()}
  $('esNext').onclick=()=>{pick.selectedIndex++;draw()}
  update()
 }
 function preview(east){
  const a=current
  modal.close()
  associations.change('')
  $('mineOn').checked=$('occ').checked=$('water').checked=false
  filters()
  const u=stations[a.site_id]
  stack=[make(east==='printed'?[u.printed_lon,u.printed_lat,a.town]:[east?a.candidate_lon:a.longitude,a.latitude,a.town],2,{review:a,east})]
  zoom=11
  show(0,true)
 }
 function card({review:a,east}){
  const u=stations[a.site_id]
  if(east==='printed')return '<h3 class="gold">PRINTED UTM · HELD</h3>'+esc(u.printed_lat+'°, '+u.printed_lon+'° · '+u.printed_at)+'<p>'+esc(u.note)+'</p><button id="esReturn" class="inlineButton">← Coordinate review</button>'
  return '<h3 class="gold">'+(east?'HYPOTHETICAL · 6° EAST':'WITHHELD SOURCE POINT')+'</h3><strong>'+esc(a.site_id+' · '+a.town)+'</strong><p>'+coord(a,east)+'</p>'+
   '<small>This position is excluded from mine counts.</small><p>'+esc(east?verdicts[a.decision][1]:'Source point falls in '+(a.raw_at||'an unresolved area')+'.')+'</p>'+
   (a.decision==='UTM conflict'?'<button id="esSwitch" class="mineAction">'+(east?'See original':'Test 6° east')+'</button>':'')+
   '<button id="esReturn" class="inlineButton">← Coordinate review</button>'
 }
 $('record').addEventListener('click',e=>{
  if(e.target.id==='esSwitch')preview(!inspected.info.east)
  if(e.target.id==='esReturn')open(data,current.site_id)
 })
 function terrainPanel(a){
  const samples=a.south_profile_m.split(' ').map(Number)
  const level=a.normal_max_m,y=z=>18+(327-z)*8
  const line=samples.map((z,i)=>(28+32*i)+','+y(z)).join(' ')
  return '<strong>From B toward the reservoir</strong>'+
   '<svg role="img" aria-label="Ground falls from 323 metres at B toward the reservoir. The normal maximum reservoir elevation is 316.25 metres." viewBox="0 0 382 176" style="width:100%;display:block;margin:7px 0;background:#0a1c29;border-radius:6px">'+
   '<polygon points="28,142 '+line+' 348,142" fill="#295450"/><polyline points="'+line+'" stroke="#83e1c3" stroke-width="2" fill="none"/>'+
   '<path d="M28 '+y(level)+' H348" stroke="#78c9ff" stroke-width="2" stroke-dasharray="5 4"/>'+
   '<g font-size="13" fill="#c7e9f6"><text x="22" y="33">B · 323 m</text><text x="362" text-anchor="end" y="'+(y(level)-7)+'" fill="#b4e1ff">Normal max · 316.25 m</text>'+
   [0,10,20,30,40,50].map(m=>'<text x="'+(28+6.4*m)+'" y="161" text-anchor="middle">'+m+' m</text>').join('')+'</g>'+
   samples.map((z,i)=>'<circle cx="'+(28+32*i)+'" cy="'+y(z)+'" r="3" fill="#a4f5d2"><title>'+5*i+' m south · terrain '+z+' m</title></circle>').join('')+'</svg>'+
   '<small>IGN · 5 m terrain cells due south from B’s cell centre. Vertical scale exaggerated. Dashed line is a reference elevation, independent of groundwater or today’s water level.</small>'+
   '<p>Ground at A is about 340 m and at B about 323 m. Both are above normal reservoir levels. Water could reach a deeper cut through connected limestone fractures. Neither the floor height nor that connection is known.</p>'+
   '<div class="mineActions">'+link(a.terrain_url,'IGN terrain · GeoTIFF')+link(a.level_url,'Reservoir level · p. 19')+link('https://pubs.usgs.gov/ha/ha730/ch_m/M-text4.html','USGS · carbonate flow')+'</div>'
 }
 function mapCase(a){
  const [north,south]=a.points
  return '<div class="esProof"><strong>Ayala/Aiara · Did the working flood?</strong>'+
   '<p>Maroño Dam dates to 1990. Water covers part of the former valley by 1995. Both points appear on land in 1995, 2009 and 2025. A working could have extended beyond its recorded point.</p>'+
   '<div class="ayKeys"><span>A · BDMIN held</span><span>B · Survey 1115</span></div>'+
   '<select id="ayLayer" aria-label="Historical map or aerial photograph">'+
   '<option value="map">1970 · 1∶5,000 map from 1968 flight</option><option value="land">Rural parcels &amp; mapped water</option>'+
   '<option value="pair">1989 and 1995 · before &amp; after dam ↗</option>'+
   Object.keys(a.photos).sort((x,y)=>x.replace("INTERMINISTERIAL_","").localeCompare(y.replace("INTERMINISTERIAL_",""))).map(x=>
    '<option value="'+x+'">'+x.replace('INTERMINISTERIAL_1977_78','1977–78').replace('_ARABA','')+' · aerial photograph ↗</option>').join('')+'</select>'+
   '<div id="ayMaps"></div><div id="ayCredit"></div>'+
   '<small>North up · Aerial photographs load from geoEuskadi on selection. Marker centres use the original coordinates. The map and photographs have different scales.</small>'+
   terrainPanel(south)+
   '<p>Point A lies in rural parcel '+north.nearest_rural+'. Point B falls outside the 26 returned rural parcels, '+south.boundary_m+' m from the nearest one ('+south.nearest_rural+'). Today’s parcel lines cannot establish the historic pit boundary.</p>'+
   '<small>Distance to the IGN water polygon · A '+north.distance_to_water_polygon_m+' m · B '+south.distance_to_water_polygon_m+' m. The polygon spans about 8.7 ha. The water plan gives a maximum of 27 ha. These distances apply to one outline only.</small>'+
   '<p class="gold">Unresolved · No unambiguous quarry perimeter on the historical map. A pre-dam excavation plan or field sketch tied to either record could establish how far the working extended.</p>'+
   '<div class="mineActions">'+link(north.plan_url,'Water plan · p. 145')+link(north.water_url,'IGN · reservoir')+link(north.rural_url,'GeoAraba · parcels')+link(docs+'Vugg-Ayala.csv','Coordinates and pixels')+'</div></div>'
 }
 function showMaps(a){
  const layer=$('ayLayer').value,box=$('ayMaps'),credit=$('ayCredit')
  const pins=map=>a.points.map((pt,i)=>{
   const x=map?pt.map_x:pt.photo_x,y=map?pt.map_y:pt.photo_y,r=map?10:16
   return '<g transform="translate('+x+' '+y+')" fill="'+(i?'#62fff1':'#ffca63')+'">'+
    '<circle r="'+r+'" fill="none" stroke="#081625" stroke-width="'+r*.65+'"/><circle r="'+r+'" fill="none" stroke="currentColor" style="color:'+(i?'#62fff1':'#ffca63')+'" stroke-width="'+r*.31+'"/>'+
    '<circle r="'+r*.27+'"/><text x="'+r*1.6+'" y="'+r*.85+'" font-size="'+r*2.6+'" stroke="#081625" stroke-width="'+r*.52+'" paint-order="stroke" font-weight="bold">'+pt.label+'</text></g>'
  }).join('')
  const path=rings=>rings.map(r=>'M'+r.map(p=>p.join(',')).join('L')+'Z').join('')
  function frame(images,geometry,title,map=false){
   return '<div><small>'+title+'</small><div class="ayFrame">'+images+
    '<svg role="img" aria-label="'+title+' with positions A and B" viewBox="0 0 '+(map?'512 512':'800 800')+'">'+geometry+pins(map)+'</svg></div></div>'
  }
  const source='Arabako Foru Aldundia / Diputación Foral de Álava · '+link('https://geo.araba.eus/es/','GeoAraba · CC BY 4.0')
  box.classList.toggle('ayPair',layer==='pair')
  if(layer==='map'){
   box.innerHTML=frame(a.images.map(v=>'<img alt="" src="data:image/jpeg;base64,'+v+'">').join(''),'','1970 · Contours & road bend',true)
   credit.innerHTML='<small>'+source+' · markers added</small><div class="mineActions">'+link('https://web.araba.eus/es/-/cartografia-1-500-del-ano-1970-una-imagen-con-subtitulos','Survey history')+a.tiles.map((u,j)=>link(u,['NW','NE','SW','SE'][j])).join(' ')+'</div>'
  }else if(layer==='land'){
   const geom=a.parcels.map(([ref,rings])=>'<path stroke="#90b4a0" stroke-width="2" fill-rule="evenodd" fill="'+(ref==='01000051100'?'#645334':ref?'#225c56':'#23413c')+'" d="'+path(rings)+'"/>').join('')+
    '<path d="'+path(a.water)+'" fill="#227cb8" stroke="#68c5ff" stroke-width="3"/>'
   box.innerHTML=frame('',geom,'400 m square · blue shows one mapped water extent')
   credit.innerHTML='<small>'+source+' · Obra derivada de IGR Hidrografía CC BY 4.0 ign.es · clipped outlines. Unshaded ground is outside returned rural parcels.</small>'
  }else{
   const years=layer==='pair'?['1989','1995']:[layer]
   box.innerHTML=years.map(y=>frame('<img alt="Aerial view" referrerpolicy="no-referrer" src="'+esc(a.photos[y])+'">','',y.replace('INTERMINISTERIAL_1977_78','1977–78').replace('_ARABA','')+' · 400 m square')).join('')
   credit.innerHTML='<small>GeoEuskadi · Gobierno Vasco · WMS ORTOARGAZKIAK · original images with markers overlaid</small><div class="mineActions">'+years.map(y=>link(a.photos[y],'Open '+y)).join('')+'</div>'
   for(const img of box.querySelectorAll('img')){
    const failed=()=>{img.parentNode.textContent='Photograph unavailable. Try the source link below.'}
    img.onerror=failed
    if(img.complete&&!img.naturalWidth)failed()
   }
  }
 }
 function overlapView(payload,id='CVC-1115'){
  data=payload
  const groups=Object.values(data.cvc.overlaps)
  const labels={'multiple neighbours':'Several BDMIN candidates','competing station':'Competing survey station','material labels':'Material labels differ','location labels':'Town or sheet differs','state differs':'Operating state differs','concordant labels':'Labels agree'}
  display('Spain · possible overlaps','<div id="esAudit"><div class="mineActions"><button class="inlineButton" id="ovBack">← Mine search</button><span>'+groups.length+' stations · '+groups.flat().length+' pairs</span></div>'+
   '<p>Search within 250 m of each survey station. Each source keeps its own identity. Even matching names can refer to several workings.</p>'+
   '<div class="esSelectors"><select id="ovFilter" aria-label="Review group"></select><input type="search" id="ovSearch" placeholder="Name, station, code, material" aria-label="Find a comparison"></div>'+
   '<div class="esSelectors"><select id="ovPick" aria-label="Station"></select><div class="mineActions"><button class="inlineButton" id="ovPrev">← Previous</button><span id="ovCount"></span><button class="inlineButton" id="ovNext">Next →</button></div></div>'+
   '<div id="ovBody"></div></div>')
  const f=$('ovFilter'),q=$('ovSearch'),pick=$('ovPick'),body=$('ovBody')
  const has=(g,k)=>!k||(k==='cards'?g.some(r=>r.card_url):k==='names'?g.some(r=>r.card_name_test==='same line name'):g[0].review===k)
  f.add(new Option('All comparisons',''))
  for(const [key,title] of Object.entries({...labels,cards:'With field cards',names:'Name repeated in report'}))
   f.add(new Option(groups.filter(g=>has(g,key)).length+' · '+title,key))
  const norm=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
  function update(){
   const term=norm(q.value.trim())
   pick.replaceChildren()
   for(const g of groups){
    if(!has(g,f.value)||!g.some(r=>norm([r.site_id,r.bdmin,r.annex_line,r.main_line,r.card_name,r.bdmin_material,r.bdmin_town].join(' ')).includes(term)))continue
    const r=g[0]
    pick.add(new Option(r.site_id+' · '+r.cvc_at.slice(0,-6)+' · '+r.distance_m+' m',r.site_id))
   }
   if([...pick.options].some(o=>o.value===id))pick.value=id
   draw()
  }
  function draw(){
   const i=pick.selectedIndex,n=pick.options.length
   $('ovCount').textContent=(i+1)+' / '+n
   $('ovNext').disabled=i<0||i>=n-1
   $('ovPrev').disabled=i<=0
   if(i<0){body.innerHTML='<p>No matching stations.</p>';return}
   id=pick.value
   const group=data.cvc.overlaps[id],a=group[0]
   body.innerHTML='<div class="esPlace"><strong>'+esc(a.cvc_at)+'</strong> · '+esc(labels[a.review])+'</div>'+
    '<div class="mineActions"><button class="mineAction" data-visit="'+id+'">Visit '+id+' ↗</button>'+link('https://syntaxswine.github.io/mineral-globe/#overlaps/'+id,'Share this comparison')+'</div>'+
    (id==='CVC-1115'?mapCase(data.cvc.ayala):'')+
    '<small>Survey · '+esc(a.annex_line)+'</small><small>Report · '+esc(a.main_line)+'</small>'+
    '<div class="mineActions">'+link(a.annex_url,'Survey annex')+link(a.main_url,'Main report · p. '+a.main_page)+'</div>'+
    (id==='CVC-1453'?'<p class="gold">El Picón · Two cards give the same name and metres. Their activity labels conflict. Neither card alone identifies this survey entry.</p>':'')+
    group.map(r=>{
     const mapped=Object.hasOwn(data.regional,r.bdmin)
     return '<div class="esProof"><strong>'+r.bdmin+' · '+r.distance_m+' m</strong><small>'+(r.unique_mutual?'Unique mutual nearest':'Nearest survey station(s) to this BDMIN record · '+esc(r.reverse_nearest))+'</small>'+
      '<table><thead><tr><th>Field</th><th>Survey</th><th>BDMIN</th></tr></thead><tbody>'+
      [['Material',r.cvc_material,r.bdmin_material,r.material_test==='same'],['Town',r.cvc_at.slice(0,-6),r.bdmin_town,r.town_agrees],['Sheet',r.sheet,Number(r.bdmin.slice(3,7)),r.sheet_agrees],['State',r.cvc_state,r.bdmin_state,r.state_agrees],['East',r.cvc_e,r.bdmin_inverse_e,true],['North',r.cvc_n,r.bdmin_inverse_n,true]].map(([field,x,y,ok])=>'<tr><td>'+field+'</td><td>'+esc(String(x||'—'))+'</td><td class="'+(ok?'':'gold')+'">'+esc(String(y||'—'))+'</td></tr>').join('')+'</tbody></table>'+
      '<small>ED50 / 30N assumed · BDMIN metres reconstructed. Material comparison · '+r.material_test+'. Sheet inferred from code.</small>'+
      (r.card_url?'<p>'+link(r.card_url,'Field card '+r.card_station)+' · '+esc(r.card_name||'Unnamed')+'</p><small>Printed ED50 / 30N metres agree with BDMIN. '+(r.card_name_test==='same line name'?'Name also appears on the survey coordinate line.':'Check the scan for spelling, missing or wrapped names.')+'</small>':'')+
      '<div class="mineActions">'+link(r.bdmin_url,'BDMIN row '+r.bdmin_row)+'<button class="inlineButton" data-visit="'+r.bdmin+'">'+(mapped?'Visit record':'Review held record')+' ↗</button></div></div>'
    }).join('')+'<small>Orange marks label differences. Status may change between surveys. The reverse search includes 265 stations omitted at exactly shared metres.</small><div class="mineActions">'+link(docs+'Vugg-Spain-overlaps.csv','All pairs')+link(docs+'Vugg-methods.md#overlap-review','Method')+'</div>'
   if($('ayLayer')){
    $('ayLayer').onchange=()=>showMaps(data.cvc.ayala)
    showMaps(data.cvc.ayala)
   }
  }
  body.onclick=e=>{
   const code=e.target.dataset.visit
   if(code)Object.hasOwn(data.regional,code)?mineLayer.jump(code):open(data,code,true)
  }
  $('ovBack').onclick=()=>$('mineBrowse').click()
  $('ovNext').onclick=()=>{pick.selectedIndex++;draw()}
  $('ovPrev').onclick=()=>{pick.selectedIndex--;draw()}
  f.onchange=q.oninput=update
  pick.onchange=draw
  update()
 }
 return {open,card,overlapView}
})()
