// Feature names are an optional research overlay, never a new inventory.
function cairnView(focus,{go,repo,pick}){
 const d=cairnData,[tab='coverage',id]=focus?focus.split('/'):[]
 const jump=(k,l,on=false)=>go('cairn/'+k,l,on)
 const file=(k,l)=>link(repo+'Cairn-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const join=(...a)=>a.filter(Boolean).join(' · ')
 const lead=s=>'<h4>'+esc(s)+'</h4>'
 const table=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v??'—')+'</td></tr>').join('')+'</tbody></table>'
 const src=()=>p(link(d.urls.richter,'Richter et al. 2015 · author copy')+' · ECROFI XXIII · text transcription. Original page layout and individual inclusion data unverified.')
 const credit=()=>p(link('https://www.geonames.org/','© GeoNames')+' · '+link(d.urls['licence.html'],'CC BY 4.0')+' · translated feature labels and spatial comparisons · 1 Jan 2027 extract.')
 const map=(k,hold='')=>hold?jump('held/'+k,k+' · held'):go('map/'+k,k+' ↗')
 const stops=code=>code==='ZW'?jump('distances/GN-895084_AFR-ZWE004','Bikita distances')+jump('ratios/BQ12-Qtz','Bikita lithium'):code==='RU'?jump('distances/KUK-1_GN-13098179','Bukuka check')+map('GN-6313121'):''
 function coverage(t){
  const n=+t.mapped
  const series=[['Both',+t.both,'#8cd9c1'],['Outline',+t.land,'#d8b17a'],['Point',+t.near,'#83b5ea'],['Neither',+t.alone,'#908fa8']]
  return lead(t.name+' · '+t.names+' listed')+
   (n?'<div aria-hidden="true" style="display:flex;height:12px;border-radius:4px;overflow:hidden">'+series.map(([,v,c])=>'<i style="background:'+c+';width:'+(100*v/n)+'%"></i>').join('')+'</div>'+
   p(series.map(([k,v,c])=>'<span style="color:'+c+'">■</span> '+k+' '+v).join(' · '))+
   p('<a href="#named/'+t.code+'">Explore '+t.mapped+' names ↗</a>'):'<p>No screened name to show. Coverage is incomplete.</p>')+
   table([['Separate core inventory',t.public_records+' · '+t.inventory_gap],['Previously mapped IDs',t.earlier],['Held here',t.held],['Mapped quarry labels',t.quarry],['Abandoned mine labels',t.abandoned],['Commodity-specific codes',t.typed],['Previously empty outlines','Tang '+t.empty_TW+' · Maus '+t.empty_MV]])+
   p('Strict outline interior and a public position within 250 m are independent tests. An empty outline has no prior public point inside. Different surveys can cover the same ground.')+
   '<nav>'+stops(t.code)+jump('coverage/RU','Russia')+jump('coverage/ZW','Zimbabwe')+'</nav>'+credit()+p(file('archives','National files')+' · '+file('replay','Line checks')+' · '+file('comparison','Full comparison'))
 }
 function held(t){
  return lead(t.name)+warn(t.hold+' · no marker in this layer')+
   table([['Feature','S.'+t.feature],['Listed country',t.code||'Missing'],['Map unit',t.interior||'Unresolved'],['Latitude, longitude',t.lat+', '+t.lon],['Global line',t.line],['Existing ID',t.prior||'None']])+
   p(link('https://www.geonames.org/'+t.key.slice(3)+'/',t.key)+' · '+file('names','Names and hashes'))+
   (t.key==='GN-11612646'?jump('distances/GN-11612646_COM00708.00','Compare unedited coordinates'):'')+credit()
 }
 function distances(t){
  const ru=t.origin==='KUK-1',zw=t.origin==='GN-895084'
  return lead(t.name+' → '+t.label)+table([[t.origin,t.latitude+', '+t.longitude],[t.target,t.lat+', '+t.lon],['WGS84 inverse',t.metres+' m']])+
   warn(ru?'Three closest Russian mine or quarry names to the atlas reference. None establishes a pit 18 address or links a 2019 sample.':zw?'Three selected Bikita records all lie outside 250 m. No marker locates a sampled inclusion.':'A similar name in Peru does not justify reversing two coordinate signs.')+
   '<nav>'+map(t.origin,t.origin_hold)+map(t.target,t.target_hold)+(zw?jump('ratios','Fluid comparison'):'')+'</nav>'+
   '<nav>'+d.distances.filter(r=>r.origin===t.origin&&r!==t).map(r=>jump('distances/'+r.key,r.label+' · '+r.metres+' m')).join('')+'</nav>'+credit()
 }
 function chemistry(t){
  const k=t.key.split('-').slice(0,2).join('-')
  return lead(t.location+' · '+t.host+' · '+t.element)+
   table([['Table 2 · LA-ICP-MS',t.sample+' · column '+t.column],['Printed cell',t.percent?t.percent+'%':'Dash + note 1 · excluded'],['Salinity · separate',t.salinity_wt_pct_CaCl2_NaCl+' wt% CaCl₂ / NaCl'],['Excluded by note 1',t.excluded_by_note_1||'—']])+
   warn('Relative share only. A dash with note 1 is neither negative nor zero.')+
   '<nav>'+d.chemistry.filter(r=>r.column===t.column).map(r=>jump('chemistry/'+r.key,r.element,r.key===t.key)).join('')+'</nav>'+jump('ratios/'+k,'Check denominator')+src()
 }
 function ratios(t){
  const code=t.key.split('-')[0],a=d.ratios.filter(r=>r.key.startsWith(code+'-'))
  return lead(code+' · lithium share')+a.map(r=>'<article><b>'+esc(r.key===code+'-Qtz'?'Quartz':'Pollucite')+'</b>'+
   table([['Table 2 · Li',r.printed_li+'%'],['Shown sum',r.shown_sum+'%'],['Seven-element sum',r.seven_sum+'%'],['Li ÷ seven',r.li_of_seven_pct+'%'],['Rounding bounds',r.print_low+'–'+r.print_high+'%']])+
   jump('chemistry/'+r.key+'-Li','Open column')+'</article>').join('')+
   p('100 × Li / (Li + K + Ca + Be + Mn + Fe + Cu). Pollucite excludes Na and Cs. The bounds vary every printed entry by half its last digit in opposing directions. They omit analytical uncertainty.')+
   warn(a.length===2?'Lithium ranks higher in quartz on the common denominator, lower as printed. Shared codes do not prove a paired inclusion, event or absolute enrichment.':'No second host with this code in Table 2.')+
   '<nav>'+jump('ratios/BQ12-Qtz','BQ12')+jump('ratios/DS01-Qtz','DS01')+jump('coverage/ZW','Zimbabwe')+'</nav>'+src()
 }
 function thermal(t){
  return lead(t.location+' · '+t.host)+table([['Table 1 · row',String(+t.key.slice(3))],['Gas',t.gas],['Te · °C',t.Te_C],['Salinity · wt% NaCl / CaCl₂ eq',t.salinity_wt_pct_NaCl_CaCl2_eq],['Th total / decrepitation · °C',t.ThTOT_or_ThDECREP_C],['Into',t.into],['Note',t.note||'—']])+
   p('L and V refer to liquid and vapour. The trailing 2 marks inferred immiscibility. Gas “-3” means no Raman. Brackets and unsplit temperatures follow the text layer.')+
   warn('Table 1 covers several assemblages. No individual match to a Table 2 analysis.')+src()
 }
 function growth(t){
  return lead('Bikita · pollucite textures')+table([['Earlier',t.earlier],['Later',t.later],['Observation',t.limit]])+
   p(link(d.urls['poll.pdf']+'#page='+t.page,'Teertstra 1991 · PDF '+t.page)+' · '+esc(t.locator))+
   warn('Solid textures in a separate thesis. No specimen or fluid generation assigned to the 2015 samples.')
 }
 const tabs={
  coverage:['Countries','49,027 mapped names, including 29 earlier markers. 145 held. No increase to the 781,907 core records.',t=>t.name,coverage,'ZW'],
  held:['Held','The general map screen can exclude individually reviewed sites. Previous decisions are preserved.',t=>t.name,held,'GN-11612646'],
  distances:['Distances','Selected records for follow-up. Coordinates are latitude then longitude.',t=>t.label,distances],
  ratios:['Lithium','Bikita · only seven elements appear in every host column.',t=>t.printed_li+'% printed',ratios,'BQ12-Qtz'],
  chemistry:['Elements','50 reported shares and four exclusions. Six sample and host columns.',t=>t.location,chemistry,'BQ12-Pol-Na'],
  thermal:['Heating','15 microthermometry rows across five locations.',t=>join(t.location,t.host),thermal],
  growth:['Growth','Seven local relations. Read each in its own texture.',t=>t.later,growth]
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,desc,fn,start]=tabs[tab],rows=d[tab],chosen=rows.find(t=>t.key===id)||rows.find(t=>t.key===start)||rows[0]
 $('shBody').innerHTML='<section id="cairnPanel" style="overflow-wrap:anywhere"><h3>Names & Bikita fluids</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('gnEntry',label,rows.map(t=>[t.key,t.key+' · '+desc(t)]),chosen.key)+'<div id="gnReading"></div>'+
  p(link(repo+'Cairn.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('gnEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('gnReading').innerHTML=fn(t)+p(file(tab,'All rows')+' · <a href="#registers/cairn/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
