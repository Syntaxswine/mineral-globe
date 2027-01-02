// Survey points, map groups, operation links and a thin section have different spatial support.
const tanzaniaView=(()=>{
 const s=Object.fromEntries(Object.entries(tanzaniaData).map(([name,[head,...rows]])=>
  [name,rows.map(r=>Object.fromEntries(head.map((k,j)=>[k,r[j]])))]))
 const titles={sites:'Mining assessments',diamonds:'Five diamond sites',geita:'Geita Hill fluids',links:'Operation links'}
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Tanzania'
 const csv=(k,t)=>link(repo+'-'+k+'.csv',t)
 const btn=(k,t)=>'<button class="inlineButton" data-tanzania-view="'+esc(k)+'">'+esc(t||titles[k])+' ↗</button>'
 const jump=k=>'<button class="inlineButton" data-arctic-mine="'+esc(k)+'">'+esc(k)+' on Earth ↗</button>'
 const start=btn('sites','Tanzania · field surveys and Geita Hill')+'<a href="#lake">Tanzania · Pit plans & survey map ↗</a>'
 const table=(head,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+head.map(t=>'<th>'+esc(t)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+esc(String(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 function entry(r){
  return '<p><b>'+esc(r.key+' · '+r.name)+'</b><br>'+esc(r.latitude+'°, '+r.longitude+'° · '+(r.district||'No district hit'))+
   '<br>'+esc(r.decision)+' · '+(r.gold?'Gold named':'Product unspecified')+'<br>'+link(r.source,'Appendix I · PDF p. '+r.page)+
   (r.repeat?' · '+link(r.source.split('#')[0]+'#page='+r.repeat,'Repeated p. '+r.repeat):'')+(r.site?' · '+jump(r.site):' · Held off map')+'</p>'
 }
 function filter(){
  const q=document.querySelector('[data-tz-query]'),v=document.querySelector('[data-tz-subset]').value
  const rows=s.sites.filter(r=>(v==='all'||(v==='map')===!!r.site)&&Object.values(r).join(' ').toLowerCase().includes(q.value.trim().toLowerCase()))
  document.querySelector('[data-tz-results]').innerHTML='<small>'+rows.length+' assessments</small>'+rows.map(entry).join('')
 }
 function sites(f){
  return '<p>Pure Earth screened 187 locations in Tanzania. Of 135 with a mining industry label, 88 have usable mining references. Each point marks an assessment. Pit, present activity and precise datum remain unknown.</p>'+
   '<p>Gold appears in 72 mapped names. The other 16 have no named product. A pollutant cannot tell us what was mined. Compare the original place text with the 2021 district at the published position. '+csv('sites','All 135 decisions')+'</p>'+
   '<select aria-label="Assessment subset" data-tz-subset><option value="all">All assessments</option><option value="off">47 off map</option><option value="map">88 on map</option></select> '+
   '<input style="max-width:100%" aria-label="Search Tanzania" data-tz-query placeholder="Site, district or decision" value="'+(f?'TZ-'+esc(f):'')+'"><div data-tz-results></div>'
 }
 function diamonds(){
  return '<p>Source: IPIS – International Peace Information Service vzw. The January 2019 map and field report locate five alluvial workings in two areas. The report counts 174 active pits in total. The survey database is unavailable here.</p>'+
   s.areas.map(r=>'<p><b>'+esc(r.name)+'</b> · '+r.survey_sites+' surveyed<br>'+r.latitude+'°, '+r.longitude+'° · '+esc(r.district)+
    '<br>Approximate symbol midpoint at pixel '+r.left_px+', '+r.top_px+' · '+jump(r.site)+'<br>'+link(r.report,'§3.3.2')+' · '+link(r.source,'Original map · 144 MB')+'</p>').join('')+
   '<p>Four overlapping symbols near Maganzo share one area reference. No link to Williamson, historical field records or a particular pit is established by distance.</p>'+csv('areas','Area calculations')
 }
 function geita(){
  const page=n=>link(s.spectra[0].source.split('#')[0]+'#page='+n,'PDF '+n)
  return '<p><b>GHDD0302-13A · quartz in altered diorite</b><br>Van Ryt (2019) selected one section for detailed work. '+page(125)+' · '+jump('AFR-TZA007')+' (operation context only)</p>'+
   '<h3>What came first?</h3>'+s.stages.map(v=>'<p><b>'+v.order+' · '+esc(v.stage)+'</b> '+esc(v.evidence)+' '+(v.types?'Types '+esc(v.types)+' · ':'')+page(v.page)+'</p>').join('')+
   '<h3>Four individual inclusions</h3><p>Fig. 5.4 · 532 nm Raman shifts in cm⁻¹. Blank cells indicate no peak transcribed here. The source reports 122 spectra measurements at the inclusion level. These four examples give no solute concentrations. '+page(127)+' · '+page(130)+'</p>'+
   s.spectra.map(r=>'<p><b>'+esc(r.panel+' · '+r.inclusion)+'</b><br>Trace type '+r.plot+' · caption '+r.caption+'<br>'+
    esc([r.CO2&&'CO₂ '+r.CO2,r.N2&&'N₂ '+r.N2,r.water&&'H₂O '+r.water].filter(Boolean).join(' · '))+'<br>'+esc(r.note)+'</p>').join('')+
   '<h3>Population ranges</h3><p>'+page(134)+' · Table 5.1 and chapter text. Salinity in wt% NaCl equivalent, gas ratio CO₂/(CO₂ + N₂), final ice melting and phase homogenisation in °C. Endpoints belong to populations. '+page(126)+'</p>'+
   table(['Type','Gas ratio','Salinity','Final ice','Th'],s.fluids.map(r=>[r.type,...['CO2_ratio','NaCl_eq','final_ice','Th'].map(k=>r[k+'_low']===''?'—':r[k+'_low']+' to '+r[k+'_high'])]))+
   '<p><b>Check the salt basis.</b> The table reports NaCl mass fractions of 0.55–1 and 0.45–1 for 2b and 3b. The text describes values below 0.45 at high salinity. CaCl₂ is inferred. Appendix 7.1 is missing from this copy. No recipe follows from these ranges. '+page(136)+' · '+page(140)+'</p>'+
   csv('spectra','Peak labels')+' · '+csv('fluids','Phase limits')+' · '+csv('stages','Sequence')
 }
 function links(){
  return '<p>Four Yearbook IDs resolve to three existing USGS references. The two Bulyanhulu IDs retain separate product rows. The older Minjingu assessment records care and maintenance. Status belongs to each edition.</p>'+
   s.links.map(r=>'<p><b>'+esc(r.entry+' · '+r.product)+'</b><br>'+esc(r.name+' · '+r.place)+'<br>'+link(r.source,'Source line '+r.line)+' · '+link(r.earlier_source,'2018 inventory')+' · '+jump(r.site)+'</p>').join('')+csv('links','Six evidence paths')
 }
 function earlierCard(id){
  if(id.startsWith('TSP-'))return btn('sites/'+id.slice(4),'Check survey position')
  if(id.startsWith('TDF-')||id==='AFR-TZA029')return btn('diamonds')
  if(id==='AFR-TZA007'||id==='COM00446.00')return btn('geita')
  return s.links.some(v=>v.site===id)?btn('links'):''
 }
 function card(id){return earlierCard(id)+lakeLayer.back(id)}
 function open(k,f){
  display('Tanzania · '+titles[k],'<div class="mineDirectory atlasAudit" data-tanzania="'+k+'" style="overflow-wrap:anywhere"><nav>'+
   Object.keys(titles).filter(v=>v!==k).map(v=>btn(v)).join(' ')+'</nav><p><a href="#lake">Survey map & pit plans</a> · <a href="#registers/lake/fields">Test the salt ratios</a></p>'+({sites,diamonds,geita,links})[k](f)+
   '<p>'+csv('sources','Source fingerprints')+' · '+link(repo+'.md','Methods and limits')+'</p></div>')
  if(k==='sites')filter()
 }
 document.addEventListener('input',e=>{if(e.target.matches('[data-tz-query],[data-tz-subset]'))filter()})
 document.addEventListener('click',e=>{
  const t=e.target.closest('[data-tanzania-view]')
  if(!t)return
  const route='#tanzania/'+t.dataset.tanzaniaView
  if(location.hash===route)open(...t.dataset.tanzaniaView.split('/'))
  else location.hash=route
 })
 return {start,card,open,btn}
})()
