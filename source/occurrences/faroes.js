// GEUS symbols are plotting marks. Surface appendices and wells remain different populations.
const faroeView=(()=>{
 const csv=(file,label)=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'+file+'.csv',label)
 const btn=(k,label)=>'<button class="inlineButton" data-fo="'+esc(k)+'">'+esc(label)+' ↗</button>'
 const credit=d=>'<small>'+esc(d.credit)+' · '+link(d.terms,'Terms')+'</small>'
 const osm=()=>link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL')
 const areaBtn=k=>btn('point/'+k,k)
 const list=(t,fn)=>t.map(fn).join('')
 const method='<p>Jørgensen combined crystal form, optics, X-ray diffraction and SEM analysis. Individual method assignments are unavailable. Each dash follows the table. Only the growth view asserts an order where the text gives one.</p>'
 function overlap(d,t,official){
  if(!t)return '<small>No polygon overlap in the January 2026 community extract. Other workings may be absent.</small>'
  return '<p>'+(t.coarse==='miss'?'Natural Earth misses this community point. ':'')+
    'The agency coastline places it on '+esc(t.interior)+'. '+
    (t.overlap?fmt(t.m2)+' m² shared · '+t.agency_pct+'% of the official area and '+t.osm_pct+'% of the community outline. Identity unresolved. '+areaBtn(official?t.osm:t.overlap):'No overlap with a mapped agency quarry.')+'</p><small>'+osm()+' · '+csv('Faroes-OSM','Compare boundaries')+'</small>'
 }
 function land(data,p){
  const d=data.faroes,t=data.osm.faroes.find(a=>a.overlap===p.site)
  return '<p class="gold">'+esc(p.island)+' · '+fmt(p.m2)+' m² of mapped quarry land</p><small>Agency land-use class Grotbrot · feature '+p.feature_id+' · '+esc(p.municipality)+' municipality</small>'+
   '<p>Terrain '+p.low_m+'–'+p.high_m+' m · median '+p.median_m+' m. '+p.cells+' grid centres inside. The 10 m model can miss a steep face.</p>'+
   (p.coarse==='miss'?'<small>Outside the generalized world coastline. The agency island polygon contains the display point.</small>':'')+
   overlap(d,t,true)+list(d.tests.filter(a=>a.site===p.site).slice(0,1),a=>'<p>'+esc(a.review)+'</p>'+btn('sites/'+a.row,'Compare quarry samples'))+
   '<p>'+btn('areas','All Faroese quarries')+' · '+btn('fluids','Lopra well · regional context')+'</p>'+credit(d)
 }
 function community(data,p){
  if(p.extract!=='FO')return ''
  return overlap(data.faroes,data.osm.faroes.find(t=>t.osm===p.id),false)+credit(data.faroes)
 }
 function test(d,row){
  const cases=d.tests.filter(t=>t.row===row.row)
  if(!cases.length)return row.quarry?'<small>No candidate tested. Original site plan needed.</small>':''
  return list(cases,t=>'<div class="foTest">'+areaBtn(t.site)+' · '+esc(t.label)+' to centroid · '+t.centroid_m+' m'+
    '<small>Δ east '+t.east_m+' m · Δ north '+t.north_m+' m · closest edge '+t.nearest_m+' m</small><p>Terrain '+t.low_m+'–'+t.high_m+' m. '+esc(t.review)+'</p></div>')
 }
 function population(d){
  const x=t=>54+(t-50)*3.2,y=s=>268-s*80
  const xGrid=list([50,75,100,125,150,175,200],t=>'<path d="M'+x(t)+' 28V268"/><text x="'+x(t)+'" y="287">'+t+'</text>')
  const yGrid=list([0,0.5,1,1.5,2,2.5,3],s=>'<path d="M54 '+y(s)+'H534"/><text x="32" y="'+(y(s)+4)+'">'+s+'</text>')
  const dots=list(d.symbols,p=>'<g role="button" tabindex="0" data-symbol="'+p.symbol+'" aria-label="Quartz '+p.symbol+' · group '+p.box+' · '+p.Th_C+' degrees, '+p.NaCl_eq_wt_pct+' percent" transform="translate('+x(p.Th_C)+' '+y(p.NaCl_eq_wt_pct)+')"><circle r="7" fill="'+(p.box==='A'?'#76dcca':'#ffbb80')+'"/><title>'+p.box+' · '+p.Th_C+' °C · '+p.NaCl_eq_wt_pct+' wt%</title></g>')
  const avg=d.symbols.reduce((a,p)=>a+p.NaCl_eq_wt_pct,0)/d.symbols.length
  return '<h3>Lopra-1/1A · two quartz populations</h3>'+
   '<p>Liquid homogenisation and salinity in fracture fillings. Quartz marks pool the 2,380 m core and 3,543 m sidewall core. A and B are proposed groups. No mark identifies a depth.</p>'+
   '<div class="foLegend"><span>● A · 12 marks</span><span>● B · 8 marks</span><span>▧ Calcite field</span></div>'+
   '<svg id="foPlot" role="group" aria-label="Select a quartz symbol" viewBox="0 0 560 322"><g class="foGrid">'+xGrid+yGrid+
   '<text x="123" y="17">wt% NaCl equivalent</text><text x="295" y="313">Homogenisation · °C</text></g>'+
   '<rect x="'+x(101)+'" y="'+y(1.16)+'" width="'+(x(186)-x(101))+'" height="'+(y(.33)-y(1.16))+'" stroke="#b197e8" fill="#b197e819" stroke-dasharray="5 4"/>'+dots+'</svg>'+
   '<div class="foRead"><select aria-label="Figure 2 stroke" id="foPick">'+list(d.symbols,p=>'<option value="'+p.symbol+'">'+p.box+' · '+p.symbol+'</option>')+'</select><div id="foValue" aria-live="polite"></div></div>'+
   '<p class="gold">Reported quartz mean 0.62 wt% · equal-weight symbol mean ≈ '+avg.toFixed(2)+' wt%</p>'+
   '<p>Each point is a vector centre from Figure 2. The symbol radius spans about 2.2 °C and 0.07 wt%. Overplotting or weighting is unresolved. Quartz group means from the paper are 108 and 141 °C. Calcite shows the text range only. No invented calcite points.</p>'+
   '<p>'+link(d.symbols[0].url,'Konnerup-Madsen · Fig. 2')+' · '+csv('Lopra-figure','All vector centres')+' · '+csv('Lopra-fluids','Reported ranges')+'</p>'+
   '<p>Microscopy, fluorescence and a Chaixmeca heating and freezing stage. Ice melting gives NaCl equivalent. Specific dissolved salts and amounts remain unknown. These readings cannot verify a starting broth.</p>'+
   list(d.fluids,r=>'<article><small>'+esc(r.host+' · '+r.population)+'</small><strong>'+esc(r.property+' · '+r.value+' '+r.unit)+'</strong> '+link(r.url,'p. '+r.page)+'<p>'+esc(r.review)+'</p></article>')+
   '<details><summary>Location and depth checks</summary><p>The '+link(d.well,'original well report, §1.1')+' gives 61°26.6′ N, 6°46.5′ W and System 69 X 381253.83, Y 439996.84. '+link(d.east,'Bulletin p. 92')+' prints E. Use west for Suðuroy. This is a research well, outside mine counts.</p><p>The original completion stopped at 2,178 m. The later article gives 3,543 m for the sidewall core. Jørgensen p. 131 prints 3,534 m at bottom while Appendix B uses 3,543 m.</p></details>'
 }
 function plotEvents(d){
  const choose=k=>{
   const p=d.symbols[k-1]
   $('foPick').value=k
   $('foPlot').querySelectorAll('[data-symbol]').forEach(a=>a.setAttribute('aria-pressed',String(a.dataset.symbol===String(k))))
   $('foValue').textContent='≈ '+p.Th_C+' °C · '+p.NaCl_eq_wt_pct+' wt% NaCl eq. · stroke '+p.symbol
  }
  $('foPlot').onclick=e=>{const a=e.target.closest('[data-symbol]');if(a)choose(+a.dataset.symbol)}
  $('foPlot').onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();choose(+e.target.dataset.symbol)}}
  $('foPick').onchange=e=>choose(+e.target.value)
  choose(1)
 }
 function open(data,route,jump,back){
  const d=data.faroes,[view,query]=route.split('/')
  const frame='<div class="mineDirectory atlasAudit" id="foPanel"><div class="mineActions"><button class="inlineButton" data-fo="back">← Mines</button>'+
   Object.entries({areas:'31 mapped areas',sites:'Surface samples',cores:'Boreholes',growth:'Growth order',fluids:'Fluid inclusions'}).map(([v,label])=>'<button class="inlineButton" aria-pressed="'+(view===v)+'" data-fo="'+v+'">'+label+'</button>').join('')+'</div>'
  const all=Object.values(data.regional).filter(a=>a.fo).map(a=>a.fo)
  let section=''
  if(view==='fluids')section=population(d)
  if(view==='growth')section='<h3>What grew first?</h3><p>The two Lopra branches are alternatives. A change with depth does not date a mineral generation. The text gives no relative timing for aqueous versus hydrocarbon fluids.</p>'+
    csv('Faroes-growth','Growth observations')+list(d.growth,g=>'<article><small>'+esc(g.locality+' · '+g.relation)+'</small><strong>'+esc(g.minerals)+'</strong><p>'+esc(g.limit)+'</p>'+link(g.url,g.study+' · p. '+g.page)+'</article>')
  const listing=['sites','cores','areas'].includes(view)
  if(listing){
   section+=view==='areas'?'<h3>Mapped quarry land</h3><p>31 agency polygons across '+new Set(all.map(a=>a.island)).size+' islands. Terrain ranges use the centres of 10 m cells. They can differ from the elevation of a historical quarry face. No production inferred.</p>'+
    csv('Faroes','Source IDs and terrain')+' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Faroes.geojson','Agency polygons')+' · '+csv('Faroes-OSM','Overlap checks')+' · '+osm()+credit(d):
   (view==='sites'?'<h3>Vesicles and fractures · 348 rows</h3><p>14 rows mention quarries. Distances and terrain test possible matches. None establishes the identity of a sample site.</p>'+csv('Faroes-sites','Appendix A observations')+' · '+csv('Faroes-tests','Location tests')+credit(d):
    '<h3>Two boreholes · 42 depth intervals</h3><p>Vesicle minerals from Appendix B. Depth is shown as positive metres below the reference. Lopra has no data at 2,600–2,800 m. The 2,380 m fluid sample describes veins, a different setting.</p>'+csv('Faroes-depths','Appendix B observations'))+
    '<details><summary>Mineral key and limits</summary>'+method+'<p>Table 1 defines most of the codes. The index provisionally expands St and Th from context. Uncertain tokens carry (?). A blank stays blank. Ditto entries keep the original wording. Check typography in the PDF for emphasis and groupings.</p>'+link(d.surface[0].url.replace(/#page=.*/,"#page=125"),'Table 1 · p. 125')+'</details>'
   section+='<div class="mineActions"><input type="search" aria-label="Search Faroese records" placeholder="Site, profile, row or mineral" id="foSearch">'+
    (view==='sites'?'<button class="inlineButton" id="foMode" aria-pressed="true">Quarry rows</button>':'')+'<output id="foCount"></output></div><div id="foRows"></div>'
  }
  display('Faroe Islands · quarries and mineral growth',frame+section+'</div>')
  $('foPanel').onclick=e=>{
   const r=e.target.closest('[data-fo]')?.dataset.fo
   if(!r)return
   if(r==='back')return back()
   if(r.startsWith('point/'))return jump(r.slice(6))
   open(data,r,jump,back)
  }
  if(view==='fluids')plotEvents(d)
  if(!listing)return
  const entries=view==='areas'?all:view==='sites'?d.surface:d.cores
  const clean=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
  $('foSearch').value=query||''
  function render(){
   const q=clean($('foSearch').value.trim())
   const hits=entries.filter(r=>(!$('foMode')||$('foMode').getAttribute('aria-pressed')==='false'||r.quarry)&&clean([r.island,r.city,r.site,r.quarry,r.profile,r.row,r.height_m,r.well,r.vesicles,r.fractures,r.codes].join(' ')).includes(q))
   $('foCount').value=hits.length+' / '+entries.length
   $('foRows').innerHTML=list(hits,r=>{
    if(view==='areas'){
     const ox=data.osm.faroes.find(a=>a.overlap===r.site)
     return '<article><strong>'+esc(r.city+' · '+r.island)+'</strong>'+areaBtn(r.site)+'<p>'+fmt(r.m2)+' m² · '+r.low_m+'–'+r.high_m+' m terrain</p>'+
     (ox?'<small>'+ox.agency_pct+'% shared with '+areaBtn(ox.osm)+' · identity open</small>':'')+list([...new Set(d.tests.filter(t=>t.site===r.site).map(t=>t.row))],a=>btn('sites/'+a,'Test '+a))+'</article>'
    }
    const surface=view==='sites'
    return '<article><small>'+esc((surface?r.profile:r.well)+' · '+r.row+' · zone '+(r.zone||'unlisted'))+'</small><strong>'+
     esc(surface?[r.quarry,r.height_m+' m'].filter(Boolean).join(' · '):r.top_m+'–'+r.base_m+' m')+'</strong> '+link(r.url,'p. '+r.page)+
     '<p>Vesicles · '+esc(r.vesicles||'—')+(surface?'<br>Fractures · '+esc(r.fractures||'—'):'')+'</p><small>'+esc(r.codes)+'</small>'+test(d,r)+'</article>'
   })||'<p>No matching rows in this selection.</p>'
  }
  $('foSearch').oninput=render
  if($('foMode'))$('foMode').onclick=e=>{const a=e.target;a.setAttribute('aria-pressed',String(a.getAttribute('aria-pressed')!=='true'));render()}
  render()
 }
 return {land,community,open}
})()
