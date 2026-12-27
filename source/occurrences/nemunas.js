function nemunasView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['areas'],d=data.nemunas
 const tabs={areas:'Lithuania · areas',labels:'Map labels',yearbook:'Yearbook',history:'Menčiai',peat:'Peat certificates',inclusions:'Calcite · inclusions',water:'Well water',baltic:'Baltic Sea',growth:'Growth',museum:'Bukuka · specimens'}
 const nav=(t,k,l)=>go('nemunas/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const map=k=>k&&go('map/'+k,'Map · '+k)
 const csv=(k,l)=>link(repo+'Nemunas-'+k+'.csv',l)
 const credit=link('https://www.geoportal.lt/geoportal/atviri-duomenys','GRPK')+' © Lietuvos Respublikos aplinkos ministerija · SSVA · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · adapted'
 const wet=link('https://www.geoportal.lt/mapproxy/LGF_pelkes_ir_durpynai/MapServer','Gamtos paveldo fondas · 2017–18')
 function view(initial,intro,group,label,detail){
  const rows=d[tab]
  $('shBody').innerHTML='<h3>Baltic surveys and laboratory records</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search a name, sample or record')+pick('ltGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+csv(tab,'Register')+' · '+csv('sources','Source files')+' · '+link(repo+'Nemunas.md','Methods and limits')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).filter(v=>typeof v==='string').join(' '))]))
  list(rows,(r,q)=>(!$('ltGroup').value||group(r)===$('ltGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
     '<p>'+link('#registers/nemunas/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 const split=v=>v?v.split(' '):[]
 const area=k=>k&&nav('areas',k,'Survey · '+k)
 const name=r=>r.id+' · '+(r.label||r.name)
 function drawing(r){
  const path=r.rings.map(ring=>'M'+ring.join(' ')+'Z').join(' ')
  const dot=([x,y],fill,size)=>'<circle cx="'+x+'" cy="'+y+'" r="'+size+'" fill="'+fill+'" stroke="#132931" stroke-width="12"/>'
  return '<svg id="ltPlan" viewBox="0 0 3600 2050" style="display:block;width:100%;background:#0e2229;border-radius:8px" role="img" aria-label="Survey area. White reference point and '+r.dots.length+' gold place labels. North up.">'+
   '<path d="'+path+'" fill="'+(r.code==='ed0'?'#487366':'#855c39')+'" stroke="'+(r.code==='ed0'?'#aad8c2':'#f2be7e')+'" stroke-width="11" fill-rule="evenodd"/>'+
   r.dots.map(p=>dot(p,'#ffd368',46)).join('')+dot(r.dot,'white',37)+'</svg>'+
   '<p>White · interior test point'+(r.dots.length?' &nbsp; Gold · place labels':'')+'. Simplified outline, north up. Width '+esc(r.width)+' m.</p>'
 }
 if(tab==='areas')return view('L624849','1,227 quarry areas and 787 peatlands. Of the latter, 749 have evidence of extraction or abandonment at the test point. 38 stay off the map. '+credit+' · '+wet,r=>r.review,name,r=>{
  const peers=d.yearbook.filter(y=>split(y.candidates).includes(r.id))
  const links=join(map(r.site),...split(r.label_ids).map(n=>nav('labels',n)),...peers.map(y=>nav('yearbook',y.id,y.id+' · '+y.decision)),r.id==='L624849'&&nav('history','H1','Quarry history'))
  return title(r.name)+note(r.status)+drawing(r)+links+note(r.world_conflict?'World layer · '+r.world_conflict+'. Regional boundary places the marker '+r.municipal_m+' m inside its Lithuanian municipality.':'')+
   grid([['Municipality',r.municipal],['Substance',r.material||'Unspecified'],['Name',r.label||'Descriptive label only'],['Survey code',r.code],['Map',r.site||'Withheld'],
    ['Area',(+r.area_m2/10000).toFixed(3)+' ha'],['Interior clearance',r.edge_m+' m'],['Position',r.lat+', '+r.lon],['LKS-94 · x, y',r.x+', '+r.y],
    ['Edited',r.edited&&r.edited.replace(/^(....)(..)(..)$/,'$1-$2-$3')],['TOP_ID',r.top_id]])+
   (r.code==='ed0'?title('Earlier point check')+grid([['Result',r.review],['Feature',r.older_id],['Pit flag',r.older],['Possible mining area',r.permit],['Query files',r.test]])+
    '<p>The older survey describes one point. A + records potential use. Boundaries and land use can change.</p>':'<p>One operation can extend across several outlines. An edit date cannot establish when extraction took place.</p>')+
   '<p>'+csv('outlines','Drawing data')+'</p>'
 })
 if(tab==='labels')return view('N3388','Only a label inside a matching area is carried through. Labels outside remain visible here. '+credit,r=>r.status,name,r=>
   title(r.name)+note(r.status)+join(area(r.parent))+grid([['LKS-94 · x, y',r.x+', '+r.y],['Class sought',r.code],['TOP_ID',r.top_id]])+
   title('Other labels with the same spelling')+join(...d.labels.filter(t=>t.name===r.name&&t!==r).map(t=>nav('labels',t.id,t.id+' · '+t.status))))
 if(tab==='yearbook')return view('LTU0006','Three historical references. Seven open identities. District conflicts and multiple polygons require additional evidence.',r=>r.decision,name,r=>
  title(r.name)+note(r.decision)+grid([['Facility',r.entry],['Operator',r.company],['Location',r.place],['Product',r.commodity]])+'<p>'+esc(r.note)+'</p>'+
  join(map(r.site),...split(r.candidates).map(k=>nav('areas',k,(r.site?'Linked · ':'Candidate only · ')+k)))+
  '<p>'+link(r.yearbook,'USGS Yearbook')+'</p>')
 if(tab==='history')return view('H9','Menčiai · extraction, operators and reclamation. Figures describe different dates and extents. The lake boundary is unknown.',r=>r.unit||'Operator',r=>r.date+' · '+r.field,r=>
  title(r.field)+note(r.value+' '+(r.unit||''))+grid([['Date',r.date],['Find in source',r.anchor]])+'<p>'+esc(r.note)+'</p>'+join(area(r.parent),nav('yearbook','LTU0024')))
 if(tab==='peat')return view('P4','RPP register · 164 records across seven countries. The rows sum to 36,445.31 ha. The footer says 36,445.12. The after-use column marks whole records and gives no separate area for each. No positions added from certificates alone.',r=>r.country,r=>r.country+' · '+r.listings,r=>
  title(r.country)+grid([['Records',r.listings],['Listed area',r.area_ha+' ha'],['After-use mark',r.after_use],['Area of marked records',r.ended_ha+' ha']])+
  '<p>'+esc(r.entries)+'</p>'+join(...(r.country==='Lithuania'?['LTU0014','LTU0015','LTU0016'].map(k=>nav('yearbook',k)):[])))
 function bars(key){
  const lines=d.bars.filter(r=>r.parent===key),counts=lines.map(r=>Number(r.frequency))
  const first=Number(lines[0].from_C),last=Number(lines.at(-1).to_C),sum=counts.reduce((a,b)=>a+b,0)
  const tail=lines.reduce((s,r)=>s+(r.position==='Within'?0:Number(r.frequency)),0)
  const scale=t=>13+318*(t-50)/150
  const rects=lines.map((r,i)=>{
   const a=scale(+r.from_C),b=scale(+r.to_C),top=129-counts[i]*3.65
   return '<g><title>'+r.from_C+'–'+r.to_C+' °C · '+counts[i]+'</title><rect x="'+a+'" width="'+(b-a-1)+'" y="'+top+'" height="'+(129-top)+'" fill="'+(r.position==='Within'?'#8dcac9':'#f6b869')+'"/>'+
    '<text x="'+((a+b)/2)+'" y="'+(top-4)+'">'+counts[i]+'</text></g>'
  })
  return title('Homogenization · '+sum+' plotted counts')+
   '<svg id="ltBars" viewBox="0 0 346 155" role="img" aria-label="'+sum+' plotted counts from '+first+' to '+last+' degrees Celsius" style="width:100%;background:#10232c;border-radius:6px;font:10px system-ui;fill:#edf6f1;text-anchor:middle">'+
   '<rect x="'+scale(70)+'" y="8" width="'+(scale(140)-scale(70))+'" height="121" fill="#223a42"/>'+rects.join('')+
   [50,70,100,140,170,200].map(t=>'<text x="'+scale(t)+'" y="143">'+t+'</text>').join('')+'</svg>'+
   '<p>Gold · '+tail+' counts in bins outside the 70–140 °C interval stated in §5.1. Exact endpoint assignments are unknown.</p>'+
   '<p>'+link(lines[0].source,'Figure 4 · panel '+key)+' · '+csv('bars','All bar heights and pixels')+'</p>'
 }
 if(tab==='inclusions')return view('B','Silurian calcite · Lithuania. The figure extends beyond the text range. These are digitized frequencies. No bin is paired with a particular salinity or modern well.',r=>r.fabric,r=>r.id+' · '+r.fabric,r=>
   title(r.fabric)+note(r.stage)+bars(r.id)+
   grid([['Samples',r.samples],['Size',r.size_um+' μm'],['Vapour / liquid',r.vapour_liquid_pct+'%'],['Salinity',r.salinity_low_wt_pct_eq+'–'+r.salinity_high_wt_pct_eq+' wt% NaCl eq.'],
     ['Text peaks',r.peak_C+' °C'],['Method',r.method]])+
   '<p>'+link(r.method_source,'§2.5 · method and sample counts')+'</p>'+join(nav('growth','G5','Two spar generations'),nav('water','W1','Compare formation water')))
 if(tab==='water')return view('W1','Silurian formation waters · Table 5. These well data describe a different population from the inclusions. A dash below means an empty source cell.',r=>r.pH?'pH listed':'No pH',r=>r.well,r=>{
   const fields=['pH','solids_180C','Cl','Br','J','HCO3','SiO3','SO4','Fe_total','Ca','Mg','NH4','Na','K']
   return title(r.well)+note(r.method)+grid(fields.map(k=>[k==='solids_180C'?'Dissolved solids · 180 °C':k,r[k]||'—']))+
    '<p>'+esc(r.basis)+' '+link(r.units_url,'§6.5 · check the units')+'</p>'+note('Table 5 includes sulfate entries below 0.19. The prose gives 0.19–2.68 g/L. J retains the printed heading.')+join(nav('inclusions','B','Vug inclusions'))
 })
 if(tab==='baltic')return view('F12','Baltic Sea · Cambrian rocks. No coordinates assigned. Each row follows one printed sample. Multiple values sharing cells remain unpaired.',r=>r.host,r=>r.id+' · '+r.depth_m+' m · '+r.host,r=>
   title('Sample '+r.id.slice(1)+' · '+r.host)+note(r.note)+
   grid([['Depth',r.depth_m+' m'],['Th · °C',r.Th_C],['Te cell · °C',r.Te_cell],['Ice melting · °C',r.Tm_ice_C],['FI cell',r.FI_cell],['Conditional wt% NaCl eq.',r.conditional_wt_NaCl_eq]])+
   '<p>Using only ice depression d in °C, compute 1.78d − 0.0442d² + 0.000557d³. Mixed salts and gases can change this estimate. '+link(r.equation,'IODP 376 · equation 2')+'</p>')
 if(tab==='growth')return view('G5','Lithuania · distinguish observed growth from the authors’ basin reconstruction, co-occurrence and isotope trends.',r=>r.relation,r=>r.id+' · '+r.second,r=>{
  const unordered=['G6','G13'].includes(r.id)
  return title(r.relation)+grid([[unordered?'Group A':'Earlier',r.first],[unordered?'Group B':'Later',r.second]])+'<p>'+esc(r.note)+'</p>'+join(nav('inclusions','B','Compare the vug histogram'))
 })
 if(tab==='museum')return view('M1','Bukuka · keep accession 56077, pit 18 sample 3/56 and quartz Buk-4 separate. None has a collection record connecting it to both others.',r=>r.scope,r=>r.id+' · '+r.title,r=>
  title(r.title)+note(r.scope)+'<p>'+esc(r.note)+'</p>'+
  (r.sum_wt?grid([['Bi₂O₃ wt%',r.Bi2O3_wt],['SO₃ wt%',r.SO3_wt],['Calculated H₂O wt%',r.calculated_H2O_wt],['Total wt%',r.sum_wt]])+
   '<p>Electron microprobe · solid minerals. No dissolved concentration can be inferred.</p>':'')+
  join(go('belgium/archive/B9','Survey report 7858'),go('gravel/fluids/B13-1','Buk-4 gas evidence'),go('fjord/archive/P11','Pit 18 trail')))
}
