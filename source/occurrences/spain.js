// Preview a coordinate hypothesis without adding it to the mine inventory.
const spainView=(()=>{
 const verdicts={
  'east candidate':['49 · Eastward candidates','A shift of 6° east puts this point inside the named municipality and the expected sheet. Check the original UTM zone, datum and eastings before accepting a correction.'],
  'restored':['2 · Restored unchanged','The original point falls inside the named municipality, province and expected sheet. The coarse outline missed this location. This verifies geographic consistency only.'],
  'sheet only':['21 · Sheet only','The sheet fits. The published province does not. Check the locality assignment against the field card.'],
  'conflict':['63 · Other conflicts','The original misses the named province and expected sheet. No tested longitude change satisfies all three checks. Recover the field coordinates and sheet reference.']
 }
 const docs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const status=a=>({'restored':'Original restored','east candidate':'Candidate only','sheet only':'Sheet matches only','conflict':'Unresolved'})[a.decision]
 const coord=(a,east)=>a.latitude+'°, '+(east?a.candidate_lon:a.longitude)+'°'
 let all=[],current,filter='',query=''
 function open(rows,id,reset=false){
  all=rows
  if(reset){filter='';query=''}
  display('Spanish coordinate review',
   '<div id="esAudit"><div class="mineActions"><button class="inlineButton" id="esMines">← Mine search</button><span>135 reviewed · 2 restored · 133 held</span></div>'+
   '<div class="esSelectors"><select id="esFilter" aria-label="Coordinate outcome"></select><input id="esQuery" type="search" placeholder="Town, code or material" aria-label="Search Spanish positions"></div>'+
   '<div class="esSelectors"><select id="esPick" aria-label="Spanish working"></select><div class="mineActions"><button id="esPrev" class="inlineButton">← Previous</button><span id="esCount"></span><button id="esNext" class="inlineButton">Next →</button></div></div>'+
   '<div id="esDetail" aria-live="polite"></div></div>')
  const f=$('esFilter'),q=$('esQuery'),pick=$('esPick')
  f.add(new Option('All 135 positions',''))
  for(const [key,[title]] of Object.entries(verdicts))f.add(new Option(title,key))
  f.value=filter;q.value=query
  $('esMines').onclick=()=>{$('mineBrowse').click()}
  let matches=[]
  const norm=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
  function update(){
   filter=f.value;query=q.value
   const parts=norm(query).trim().split(/\s+/)
   matches=rows.filter(a=>(!filter||a.decision===filter)&&parts.every(t=>norm([a.site_id,a.town,a.province,a.substance,a.raw_at].join(' ')).includes(t)))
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
   const row=(title,bits)=>'<tr><td>'+title+'</td>'+[...bits].map(t=>'<td class="'+(t==='1'?'mineRegional':'')+'">'+({'1':'Inside','0':'Outside','?':'Unknown'})[t]+'</td>').join('')+'</tr>'
   body.innerHTML='<div class="esPlace"><strong>'+esc(a.town)+'</strong> · '+esc(a.province)+' · '+esc(a.substance||'Material unlisted')+' <span class="'+(a.decision==='restored'?'mineRegional':'gold')+'">'+esc(status(a))+'</span></div>'+
    '<div class="esPositions"><section><small>Original · '+esc(a.raw_at||'No municipality at point')+'</small><strong>'+coord(a,false)+'</strong><button class="mineAction" id="esOriginal">'+(a.decision==='restored'?'Visit working':'Inspect source position')+' ↗</button></section>'+
    (a.candidate_lon!==''?'<section><small>+6° hypothesis · excluded from inventory</small><strong>'+coord(a,true)+'</strong><button class="mineAction" id="esCandidate">Preview candidate ↗</button></section>':'')+'</div>'+
    '<p>'+verdicts[a.decision][1]+'</p><table><thead><tr><th>Longitude</th><th>Province</th><th>Town</th><th>Sheet</th></tr></thead><tbody>'+
    row('Original',a.original)+row('6° east',a.plus6)+row('6° west',a.minus6)+row('Sign reversed',a.reverse_sign)+'</tbody></table>'+
    '<small>IGN · '+esc(a.town_name?a.town_name+' '+a.town_code:'Municipal name unresolved')+' · IGME sheet '+a.sheet+' · FID '+esc(a.sheet_features)+'</small>'+
    '<small>Sheet number inferred from the first four digits. This worked for 15,979 of 16,726 previously mapped positions. The tests keep latitude fixed.</small>'+
    '<small>'+esc(a.input)+' · row '+a.data_row+' · original boundary gap '+a.original_gap_deg+'°</small>'+
    '<small>Obra derivada de Unidades administrativas 2026 CC BY 4.0 ign.es · Hojas 50 ©CN Instituto Geológico y Minero de España (IGME) · AngelPrieto</small>'+
    '<div class="mineActions">'+link(a.source_url,'BDMIN row')+link(docs+'Vugg-Spain-review.csv','Review table')+link(docs+'Vugg-methods.md#spanish-coordinate-review','Methods')+link('https://syntaxswine.github.io/mineral-globe/#spain-review/'+a.site_id,'This review')+'</div>'
   $('esOriginal').onclick=()=>a.decision==='restored'?mineLayer.jump(id):preview(false)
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
  stack=[make([east?a.candidate_lon:a.longitude,a.latitude,a.town],2,{review:a,east})]
  zoom=11
  show(0,true)
 }
 function card({review:a,east}){
  return '<h3 class="gold">'+(east?'HYPOTHETICAL · 6° EAST':'WITHHELD SOURCE POINT')+'</h3><strong>'+esc(a.site_id+' · '+a.town)+'</strong><p>'+coord(a,east)+'</p>'+
   '<small>This position is excluded from mine counts.</small><p>'+esc(east?verdicts[a.decision][1]:'Source point falls in '+(a.raw_at||'an unresolved area')+'.')+'</p>'+
   (a.candidate_lon!==''?'<button id="esSwitch" class="mineAction">'+(east?'See original':'Test 6° east')+'</button>':'')+
   '<button id="esReturn" class="inlineButton">← Coordinate review</button>'
 }
 $('record').addEventListener('click',e=>{
  if(e.target.id==='esSwitch')preview(!inspected.info.east)
  if(e.target.id==='esReturn')open(all,current.site_id)
 })
 return {open,card}
})()
