// Each link crosses one evidence boundary. Report and sample identities stay independent.
function anasView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['licences'],d=data.anas
 const tabs={licences:'Licences',reports:'Impact reports',pairs:'Code matches',timeline:'Three editions',land:'Footprints',facilities:'Yearbook',cases:'Archive trail',quarry:'Hövbulag',labs:'Lab checks',fluids:'Published ranges',marks:'Read the plot',growth:'Growth order',isotopes:'Isotopes'}
 const nav=(t,k,l)=>go('anas/'+t+(k?'/'+k:''),l||tabs[t],!k&&t===tab)
 const get=(t,k)=>d[t].find(r=>r.id===k)
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const markers=k=>k?go('map/'+k,'Map · '+k):''
 const codes=v=>v?v.split(' | ').map(code=>get('licences',code)?nav('licences',code,code):get('timeline',code)?nav('timeline',code,code):esc(code)).join(' '):''
 const related=(t,key,name)=>d[t].filter(key).map(v=>nav(t,v.id,name(v))).join('')
 const by=k=>r=>r[k]||'Unclassified'
 const report=r=>r.source?link(r.source.startsWith('Vugg-')?repo+r.source.slice(5):r.source,r.locator||'Open report'):''
 const is=(k,v)=>r=>r[k]===v
 function show(initial,intro,group,label,details){
  const rows=d[tab],menu=Object.keys(tabs)
  const band=(s,a,b)=>'<h3>'+s+'</h3>'+join(...menu.slice(a,b).map(t=>nav(t)))
  $('shBody').innerHTML=band('Mongolia · which working?',0,6)+band('From a fund number to the field',6,9)+band('Veins and trapped fluids',9)+
   '<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('mnGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+link(repo+'Anas-'+tab+'.csv','Download register')+' · '+link(repo+'Anas-sources.csv','Files and hashes')+' · '+link(repo+'Anas.md','Methods')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('mnGroup').value||$('mnGroup').value===group(r))&&index.get(r).includes(q),label,
    r=>details(r)+note(r.warning||r.note)+'<p>'+report(r)+'</p><p>'+link('#registers/anas/'+tab+'/'+r.id,'Link to this record')+'</p>',get(tab,id||initial))
 }
 const area=r=>r.id+' · '+r.name
 const summary=r=>join(markers(r.site),
  ...data.naito.khajuu.filter(v=>v.planning&&v.codes.split(' | ').includes(r.id)).map(v=>go('naito/khajuu/'+v.id,'Khajuu Ulaan · '+v.number)),
  data.eruu.sites.some(v=>v.id===r.id)?go('eruu/sites/'+r.id,'Later placement · review evidence'):'',
  data.eruu.geometry.some(v=>v.id===r.id)?go('eruu/geometry/'+r.id,'Compare Bayangol areas'):'',
  ...data.eruu.checks.filter(v=>v.code===r.id).map(v=>go('eruu/checks/'+v.id,v.entry)),nav('timeline',r.id,'Compare editions'),
  related('cases',v=>v.codes?.includes(r.id),v=>v.locator),
  related('facilities',v=>v.codes?.includes(r.id),v=>v.name),
  r.id==='MV-017121'?nav('quarry','Mar12','Named quarry outline'):'',
  r.id==='MV-000198'?nav('fluids','KBI','Boroo quartz fluids · deposit only'):'')
 if(tab==='licences')return show('MV-014532','March 2025 · EITI-hosted MRPAM data. This screen places 753 project references. The archive review adds 178 separately. A point marks the interior of one area. It cannot establish production, mine count or pit location.',by('decision'),area,r=>{
   const matches=related('pairs',is('code',r.id),v=>v.report+' · '+v.form)
   const land=related('land',is('code',r.id),v=>'TW-'+v.polygon+' · '+v.licence_pct+'%')
   return title(area(r))+note(r.decision+' · '+r.kind)+summary(r)+grid([['Name',r.native],['Listed material',r.commodity],['Source term',r.mineral],['Listed holder',r.holder],['Filed as',r.holder_mn],['Grant / expiry',r.grant+' / '+r.expiry],['Reference district',r.district+' · '+r.province],['Second boundary',r.control],['Stated / calculated ha',r.area_ha+' / '+r.measured_ha],['Geometry valid',r.valid],['Derived centre',!r.site&&data.eruu.sites.some(v=>v.id===r.id)?'Placed in the archive review':r.site?r.method+' · '+Number(r.lat).toFixed(5)+', '+Number(r.lon).toFixed(5):'Withheld from map']])+
    (r.control!==r.district?note('District names or boundaries differ between editions. Review the source boundaries.'):'')+
    title('Project reports')+(matches?join(matches):note('No parsed EIA match. Earlier names and local codes can escape this screen.'))+
    (land?title('Mining land · share of licence')+join(land):'')
 })
 if(tab==='reports')return show('E9931','2,097 EIC listings in the mining category. Includes plants, closure and exploration. The displayed date belongs to the listing. Open the report for its original wording.',r=>r.qualified?'Eligible link':r.matched?'Review':'No current match',r=>r.id+' · '+r.date+' · '+(r.tokens||'No parsed code'),r=>
  title(r.id+' · '+r.date)+grid([['List row',r.serial],['Licence tokens',r.tokens||'None parsed'],['Title clue',r.witness],['Eligible references',r.qualified]])+
  join(codes(r.codes),related('pairs',is('report',r.id),v=>v.token+' · '+v.decision),r.id==='E9931'?nav('cases','A1','Read the signed letter'):''))
 if(tab==='pairs')return show('E9931-1','Each row keeps one distinct token and its matching rule. A qualifying project has a mining term and two checks among operator, province and district. Suffix codes alone stay leads.',by('decision'),r=>r.report+' · '+r.token+' · '+r.decision,r=>
  title(r.report+' · '+r.decision)+grid([['As printed',r.token],['Comparison',r.form],['Candidate',r.code],['Title clue',r.witness],['Agrees on',r.agreement||'No positive checks']])+join(nav('reports',r.report,r.report),codes(r.code)))
 if(tab==='timeline')return show('MV-017121','Three inventory snapshots. A matching code is a comparison key. A change in the list cannot date a transfer, opening or closure. Geometry comparison uses the first available 2024 edition and March 2025.',by('span'),r=>r.id+' · '+r.span,r=>
  title(r.id+' · '+r.span)+join(codes(r.id))+grid([['Changes',r.changes],['Shared ha',r.intersection_ha],['Earlier only ha',r.old_only_ha],['Later only ha',r.new_only_ha]])+
  [['apr01','1 April 2024'],['apr16','16 April 2024'],['mar12','12 March 2025']].map(([k,t])=>title(t)+(r[k+'_fid']?grid([['Feature',r[k+'_file']+' · '+r[k+'_fid']],['Name',r[k+'_name']],['Holder',r[k+'_holder']],['Area ha',r[k+'_area_ha']],['Material',r[k+'_commodity']]]):note('Absent in this edition'))).join(''))
 if(tab==='land')return show('MV-000198-30936','Intersections of at least 1 m² between valid March mining licences and valid Tang & Werner polygons. Mining land can include tailings and processing areas. This check uses whole areas independently of the point screen.',r=>+r.footprint_pct>=90?'At least 90% of footprint':'Under 90% of footprint',r=>r.code+' · TW-'+r.polygon,r=>{
  const bar=(s,p)=>'<p>'+esc(s+' · '+p+'%')+'<span style="display:block;background:#364950;height:6px"><span style="display:block;height:6px;background:#f1c679;width:'+Math.min(100,+p)+'%"></span></span></p>'
  return title('TW-'+r.polygon+' · '+r.code)+note(r.intersection_m2+' m² in common')+bar('Share of the licence',r.licence_pct)+bar('Share of the footprint',r.footprint_pct)+
   join(codes(r.code),related('land',v=>v.polygon===r.polygon&&v.id!==r.id,v=>'Same footprint · '+v.code))
 })
 if(tab==='facilities')return show('MNG0018','All 19 Mongolian Yearbook IDs. A link identifies a project reference. Companies and boundaries change over time.',by('decision'),area,r=>
   title(area(r))+note(r.decision)+grid([['Operator',r.operator],['District',r.place],['Products',r.commodity],['Entries',r.entries]])+join(markers(r.site),codes(r.codes),...data.eruu.trail.filter(t=>t.key===r.id).map(t=>go('eruu/trail/'+t.id,'Evidence · '+t.id))))
 if(tab==='cases')return show('A1','Geological fund entries, ministry correspondence and company records have different dates and scopes. Use the original file to check each step.',by('topic'),r=>r.topic+' · '+r.locator,r=>
   title(r.topic)+grid([['Record',r.locator],['Tokens',r.token]])+join(codes(r.codes),r.topic==='Anas'?nav('reports','E9931','Impact listing 9931'):r.topic==='Hövbulag'?nav('quarry','Mar12','Quarry comparison'):'',
   related('cases',v=>v.topic===r.topic&&v.id!==r.id,v=>v.id)))
 if(tab==='quarry')return show('Mar12','A named quarry on OpenStreetMap compared with Bulagt. The overlap supports a locality link. Neither outline establishes where a geologist collected coal in 2002.',by('label'),r=>r.id+' · '+r.label,r=>
   title('Hövbulag · '+r.label)+note(r.of_way_pct+'% of the named quarry falls in '+r.code)+grid([['Edit',r.edit],['Way',r.way+' · v'+r.version],['Licence file',r.file+' · '+r.fid],['Quarry ha',r.quarry_ha],['Licence ha',r.licence_ha],['Shared ha',r.shared_ha],['Licence covered',r.of_licence_pct+'%']])+
   join(codes(r.code),nav('labs','S31-book','Lab 220962'),nav('cases','F7588','2015 feasibility'))+link('https://www.openstreetmap.org/copyright',r.credit))
 if(tab==='labs')return show('S31-book','Each of 37 coal samples has three published positions. Distances are approximate to the closest valid March coal licence area using the printed coordinate numbers. Different source datums and map scales limit precision.',by('version'),r=>r.lab+' · '+r.mine+' · '+r.version,r=>
  title(r.mine+' · '+r.lab)+grid([['Collected',r.collection+' · '+r.method],['Version',r.version],['District',r.district],['Latitude',r.lat],['Longitude',r.lon],['Closest coal area',r.closest],['Distance m',r.distance_m],['Inside',r.inside]])+
  (r.sample==='S31'?note('To Bulagt · '+r.bulagt_m+' m. None of these positions is inside. Keep the sample unassigned.'):'')+
  join(go('paro/samples/'+r.sample,'Original locations and assays'),related('labs',is('sample',r.sample),v=>v.version),codes(r.closest),r.sample==='S31'?nav('quarry','Mar12','Test Hövbulag'):''))
 if(tab==='fluids')return show('KBI','Published inclusion populations. Th is homogenization, Td is halite dissolution. Temperature and salinity extrema need not come from the same inclusion. A NaCl equivalent constrains a model without identifying a full dissolved inventory.',by('deposit'),r=>r.deposit+' · '+r.vein+' · '+r.phase,r=>
  title(r.deposit+' · '+r.phase)+grid([['Host',r.host],['Vein or zone',r.vein],['Th °C',r.th_min+'–'+r.th_max],['Td °C',r.td_min?r.td_min+'–'+r.td_max:''],['NaCl eq. wt%',r.salinity_min?r.salinity_min+'–'+r.salinity_max:'Unreported here'],['Method',r.method]])+
  (r.deposit==='Bayan-Uul'?join(nav('marks','PV10','Inspect plotted points'),nav('growth','G5','Crosscutting order')):r.deposit==='Boroo'?join(nav('facilities','MNG0025','Mine context only')):''))
 function graph(chosen){
  const txt=(x,y,s)=>'<text x="'+x+'" y="'+y+'" font-size="10" fill="#b9d5d8">'+esc(s)+'</text>'
  const dots=d.marks.map(r=>{
   const x=36+4.6*+r.approx_wt,y=187-.28*+r.approx_th_c
   const color={L:'#b6e0dd',V:'#46a3ff',S:'#f68942'}[r.phase]
   const shape=r.phase==='L'?'<path d="M0 -4L4 3H-4Z"/>':r.phase==='V'?'<path d="M0 -4L4 0L0 4L-4 0Z"/>':'<rect x="-3" y="-3" width="6" height="6"/>'
   return '<a href="#registers/anas/marks/'+r.id+'"><title>'+esc(r.phase+' · '+r.approx_th_c+' °C · '+r.approx_wt+' wt%')+'</title><g transform="translate('+x+' '+y+')" fill="'+color+'">'+shape+(r===chosen?'<circle r="7" fill="none" stroke="#ffe178" stroke-width="1.6"/>':'')+'</g></a>'
  }).join('')
  return '<svg id="mnPlot" viewBox="0 0 330 226" style="display:block;width:100%;max-width:560px;height:auto;max-height:none;pointer-events:auto;stroke:none;margin:12px auto;background:#10252e" role="group" aria-label="Selected marks from figure 14">'+
   [0,200,400,600].map(k=>txt(6,190-.28*k,String(k))+'<path stroke="#364d57" d="M36 '+(187-.28*k)+'h276"/>').join('')+
   [0,20,40,60].map(k=>txt(32+4.6*k,201,String(k))).join('')+txt(7,11,'Th °C')+txt(105,218,'wt% NaCl equivalent')+dots+'</svg>'
 }
 if(tab==='marks')return show('PV10','Bayan-Uul · Figure 14. Select a symbol. Triangles are L, diamonds V and squares S. Fifty readable marks, excluding fused and obscured centres. The ovals label clusters, not individual analyses.',by('phase'),r=>r.id+' · '+r.phase+' · ≈ '+r.approx_th_c+' °C',r=>
   graph(r)+title('≈ '+r.approx_th_c+' °C · '+r.approx_wt+' wt% NaCl eq.')+grid([['Type',r.phase],['Oval',r.oval],['Limit',r.scope]])+
   join(nav('fluids','CL','Check C text'),nav('fluids','AV','A vapor range'),nav('fluids','BV','B vapor range')))
 if(tab==='growth')return show('G5','Bayan-Uul · A, B and C describe vein assemblages. A cut records local relative order. Different samples support separate steps. Repeated minerals need not belong to one generation.',by('early'),r=>r.early+' → '+r.late+' · '+r.locator,r=>
  title(r.early+' → '+r.late)+note(r.evidence)+grid([['Sample as printed',r.sample],['Evidence',r.locator]])+
  join(related('growth',v=>v.early===r.late||v.late===r.early,v=>v.early+' → '+v.late),nav('fluids','AL','Vein populations')))
 if(tab==='isotopes')return show('T5','Bayan-Uul · Table 2. Mineral sulfur and inferred water oxygen are separate from direct inclusion measurements.',by('phase'),r=>r.sample+' · '+r.phase,r=>
  title(r.sample+' · '+r.phase)+note(r.value+' '+r.units)+grid([['Vein',r.vein],['Row',r.locator]]))
}
