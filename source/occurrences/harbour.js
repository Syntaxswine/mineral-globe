// Comparisons retain their observation unit. Only an accepted Jamaican guide point opens the map.
function harbourView(focus,{go,repo,pick}){
 const d=harbourData, [tab='quarries',arg]=focus?focus.split('/'):[]
 const jump=(k,l,on=false)=>go('harbour/'+k,l,on)
 const file=(k,l)=>link(repo+'Harbour-'+k+'.csv',l)
 const src=(f,l,n)=>link(d.urls[f]+(n?'#page='+n:''),l)
 const p=s=>'<p>'+s+'</p>', title=t=>'<article><b>'+esc(t)+'</b></article>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const table=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const get=(tab,k)=>d[tab].find(t=>t.key===k)
 const q=k=>jump('quarries/'+k,k+' · '+get('quarries',k).location)
 const s=k=>jump('survey/'+k,k+' · '+get('survey',k).title)
 const join=(...v)=>v.filter(Boolean).join(' · ')
 const comparison=(t,reverse=false)=>p((reverse?q(t.record):s(t.survey))+' '+esc(join(t.kind,t.kind==='missing'?'No geometry':t.kind==='area'?(t.inside==='1'?'Inside':'Outside or on edge')+' · '+t.edge_m+' m to edge':t.distance_m+' m away')))
 function quarry(t){
  const pairs=d.pairs.filter(r=>[r.a,r.b].includes(t.key))
  const matches=d.matches.filter(r=>r.record===t.key)
  const areas=d.intersections.filter(r=>r.ql===t.ql)
  return title(t.name)+(t.site?p(go('map/'+t.site,'Locate '+t.key+' ↗')):warn('Held · '+t.hold))+
   table([['Material',t.material],['Parish fields',join(t.parish,t.second!==t.parish?t.second:'')],['Inside',t.inside],
    ['Named parish gap',t.parish_m+' m'],['Guide position',t.lat+', '+t.lon],['Ground check',t.elevation_m+' m · '+t.positive_cells+' of 9 cells positive'],
    ['Map edition',t.edition],['Licence label',t.licence],['Application',t.application]])+
   p(esc(t.caution))+p(link(t.url,t.locator)+' · '+src(t.file,'Source data'))+
   pairs.map(r=>p(jump('pairs/'+r.key,'Compare '+(r.a===t.key?r.b:r.a)+' · '+r.separation_m+' m'))).join('')+
   title('Same number in the test service')+warn('Test geometries can disagree with each other. A shared number or a point inside a polygon cannot identify a quarry by itself.')+
   (matches.length?matches.map(r=>comparison(r)).join(''):p('No same-number feature in the tested layers.'))+
   areas.map(v=>p(esc(v.a+' and '+v.b+' share '+v.overlap_m2+' m².'))).join('')+
   p(file('matches','All comparisons')+' · '+file('intersections','Overlapping areas'))
 }
 function pair(r){
  const a=get('quarries',r.a),b=get('quarries',r.b)
  return title(join(r.separation_m+' m apart',r.same_number==='1'?'Shared number':'Different numbers',r.same_grid==='1'?'Identical grid position':''))+
   [a,b].map(t=>p(q(t.key))+table([['Edition',t.edition],['Reported',join(t.material,t.parish)],['Licence',join(t.ql,t.licence)],['Decision',t.hold||'Mapped guide record']])).join('')+
   warn('Comparison only. A shared number or reused coordinate does not establish continuity.')
 }
 function survey(t){
  const near=get('subsets',t.key)
  return title(join(t.title,t.kind))+table([['OBJECTID',t.oid],['Reported ID',t.reported],['Place',t.place],['Parish',t.parish],['Material',t.material],['Status',t.status]])+
   warn('JAMMIA test service. No current licence or map position inferred.')+
   (near?p('Nearest in comparison set · '+(near.pool==='JML'?q(near.nearest):s(near.nearest))+' · '+esc(near.distance_m)+' m'):'')+
   p(link(t.url,'Layer')+' · '+src(t.file,'Returned fields')+' · '+file('subsets','Subset checks'))+
   d.matches.filter(r=>r.survey===t.key).map(r=>comparison(r,true)).join('')
 }
 function resource(t){
  return title(join(t.commodity,t.place))+table([['Layer',t.layer],['FID',t.fid],['Identifier',t.identifier],['Description',t.description],['Type',t.type],['Status',t.state],['Parish',t.parish],
   ['Guide',t.lon?t.lat+', '+t.lon:'Geometry absent'],['Field difference',t.delta_m?t.delta_m+' m':'']])+
   (t.NaCl_g_L?warn(t.NaCl_g_L+' g/L sodium chloride in a pond. No conversion to inclusion salinity or wt%.'):'')+
   (t.nearest?p('Nearest added guide point · '+q(t.nearest)+' · '+esc(t.distance_m)+' m. No identity or production inferred.'):warn('No nearest point calculated.'))+
   p(src('jm-view.json','MGD layer data'))
 }
 function facility(t){
  const b=d.bounds[0]
  return title(join(t.key,t.name))+table([['Parish',t.parish],['Material',join(t.commodity,t.form,t.descriptor)],['Source status',t.status],
   ['Estimated capacity',t.estimate_t?join(t.estimate_t+' t',t.shared?'shared '+t.shared:''):'Unavailable']])+warn(t.note)+
   p(link(t.url,'USGS · PDF 5')+' · '+link(repo+'Yearbook.csv',t.entry))+
   (t.key==='JAM0011'?p(s('14-1')+' '+s('14-51')):t.key==='JAM0012'?p(q('JMQ-222')):'')+
   title('Bauxite lease area check')+table(d.leases.map(a=>[a.key,join(a.source_ha+' ha listed',a.computed_ha+' ha measured')]))+
   p('The 172 and 173 outlines share '+esc(b.overlap_ha)+' ha. Their union is '+esc(b.union_ha)+' ha. The assessment describes '+esc(b.proposal_ha)+' ha. Scope and dates need reconciliation before a facility can be placed.')+
   p(src(b.file,'Project description',b.page)+' · '+file('leases','MGD areas')+' · '+file('bounds','Union check'))
 }
 function piesberg(selected){
  const series=['group A','group B'].map(g=>d.fluids.filter(t=>t.location==='Piesberg'&&t.group===g).map(t=>({k:t.key,z:Number(d.cells[t.key].find(a=>a[1]==='Zn66')[2])})).sort((a,b)=>a.z-b.z))
  const x=z=>12+294*z/3500
  const txt=(x,y,t)=>'<text x="'+x+'" y="'+y+'" fill="#dcecf5" font-size="11">'+esc(t)+'</text>'
  return '<svg role="img" aria-label="Piesberg zinc by quartz generation, individual values with median bars" viewBox="0 0 320 155" style="display:block;width:100%;background:#091a27;border-radius:8px">'+
   txt(12,16,'PIESBERG   /   Zn66 in fluid inclusions · µg/g')+series.map((a,i)=>{
    const y=58+54*i,mid=a[Math.floor(a.length/2)].z,c=i?'#ffcb79':'#66e5c9'
    return txt(12,y-16,(i?'II · B':'I · A')+'     '+a.length+' readings     median '+Math.round(mid))+
     '<path stroke="#365167" d="M12 '+y+'h294"/>'+a.map(({k,z},j)=>'<circle cx="'+x(z)+'" cy="'+(y+(j%3-1)*4)+'" r="'+(selected===k?5:3)+'" fill="'+c+'" stroke="'+(selected===k?'white':'#091a27')+'"><title>'+esc(k+' · '+z)+'</title></circle>').join('')+
     '<path stroke="white" d="M'+x(mid)+' '+(y-10)+'v20"/>'
   }).join('')+txt(12,142,'0')+txt(133,142,'1,500')+txt(275,142,'3,500')+'</svg>'+
   p('The ranges overlap. A higher median in younger quartz cannot date an individual inclusion.')+
   p(jump('fluids/S21','Quartz I')+' '+jump('fluids/S54','Quartz II')+' '+jump('growth/DE1','Read the interpretation'))
 }
 const heat=t=>table([['Host',t.host],['Unit',t.unit],['Group',t.group],['Homogenization',t.Th_C?t.Th_C+' °C':'Blank'],['NaCl equivalent',t.salinity_wt?t.salinity_wt+' wt%':'Blank']])
 const cells=(t,u)=>title('Reported concentrations · '+u)+p('“&lt;” is an upper limit. A dash marks an empty cell. Column labels follow the workbook.')+
  table(d.cells[t.key].map(([address,analyte,value])=>[address+' · '+analyte,value]))+p(file('cells','Cell register'))
 function fluid(t){
  return title(join(t.inclusion,t.sample,t.location))+p(esc(join(t.region,t.sheet+' · row '+t.row)))+
   (t.repeat?warn('Repeated ID with different chemistry. Independence unresolved.')+p(jump('fluids/'+t.repeat,'Compare '+t.repeat)):'')+
   (t.location==='Piesberg'?piesberg(t.key):'')+heat(t)+
   p(src('g3.xlsx','ESM 3 · workbook')+' · '+src('germany.pdf','LA-ICP-MS method',6))+
   (t.match?p(jump('thermal/'+t.match,'Check thermal row '+t.match)):p('No exact thermal counterpart in ESM 2.'))+
   warn(t.host==='sphalerite'?'Salinity sets the internal standard. All 53 Zn66 entries in this host are limits. A blank temperature stays blank.':'The authors used salinity from an individual inclusion or an assemblage average. Concentrations depend on that calibration.')+
   cells(t,'µg/g')
 }
 function thermal(t){
  return title(join(t.inclusion,t.area))+p(esc(t.sheet+' · row '+t.row))+heat(t)+
   table([['Shape',t.shape],['Size · µm',t.size_um],['Mode',t.mode],['First melt · °C',t.Tfm_C],['Ice · °C',t.ice_C],['hh · °C',t.hh_C],['cla · °C',t.cla_C],['FIA',t.FIA],['Origin',t.origin]])+
   p(src('g2.xlsx','ESM 2 · workbook'))+(t.match?p(jump('fluids/'+t.match,'Read chemistry '+t.match)):p('No exact chemistry match.'))
 }
 function leach(t){
  return title(join(t.sample,t.location))+p(esc(join(t.host,t.unit,t.sheet+' · row '+t.row)))+
   warn('Bulk crush-leach. Multiple inclusions can contribute to the same extract.')+
   p(src('g4.xlsx','ESM 4 · workbook')+' · '+src('germany.pdf','Method',6))+cells(t,'ppm')
 }
 function growth(t){
  return title(t.place)+p(esc(t.relation+' · '+t.evidence))+warn(t.limit)+p(link(t.url,t.locator))+
   (t.key.startsWith('BK')?p(go('landing/section/14','Inspect pit 18')+' '+src('oz.pdf','English summary',24)):
    t.key==='DE1'?piesberg(''):p(src('germany.pdf','Read the study',1)))
 }
 const tabs={
  quarries:['Jamaica','360 mapped guide points · 120 held. The 2019 and 2020 labels describe historical editions.',t=>join(t.location,t.ql,t.material,t.site?'mapped':'held'),quarry,'JMQ-121'],
  pairs:['Shared IDs','56 pairs share a number or position. Distances use Jamaica’s national grid.',t=>join(t.a,t.b,t.separation_m+' m'),pair,'JMQ-121_JMQ-190'],
  survey:['Test outlines','974 test features include points, lines, polygons and three missing geometries.',t=>join(t.reported,t.place,t.kind),survey,'34-4'],
  resources:['Resources','121 context records. Mineral showings and ponds stay outside the mine count.',t=>join(t.family,t.place),resource,'M73'],
  yearbook:['Unplaced mines','Seven USGS facilities still need working-level locations.',t=>t.name,facility,'JAM0006'],
  fluids:['Single inclusions','Lower Saxony Basin · 183 analyses in quartz and sphalerite. Concentrations alone cannot verify an initial fluid.',t=>join(t.inclusion,t.host,t.group),fluid,'S54'],
  thermal:['Temperatures','199 quartz microthermometry rows. Only 31 have a matching analysis.',t=>join(t.inclusion,t.origin),thermal,'T96'],
  leaches:['Bulk extracts','Three quartz separates. Concentrations are in ppm.',t=>join(t.sample,t.location),leach],
  growth:['Growth','Local evidence from Bukuka and Germany. Pit 18 has no demonstrated link to the 2019 samples.',t=>join(t.place,t.relation),growth,'BK3']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,name,fn,start]=tabs[tab],rows=d[tab]
 const chosen=get(tab,arg)||get(tab,start)||rows[0]
 $('shBody').innerHTML='<section id="harbourPanel" style="overflow-wrap:anywhere"><h3>Quarry outlines & trapped brines</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('hbEntry',label,rows.map(t=>[t.key,t.key+' · '+name(t)]),chosen.key)+'<div id="hbReading"></div>'+
  p(link(repo+'Harbour.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('hbEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('hbReading').innerHTML=fn(t)+p(file(tab,'All rows')+' · <a href="#registers/harbour/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
