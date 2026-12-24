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
 return {open,card}
})()
