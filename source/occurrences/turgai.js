// Plan references, competing locations and analytical scales.
function turgaiView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('turgai/'+k,t||k,k===tab)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const head='<h3>Kazakhstan · from plans to crystals</h3><nav>'+nav('sites','Locations')+nav('plans','Hearings')+nav('specimens','Turgai samples')+nav('growth','Growth')+go('sary','Ore archive')+'</nav>'+
  '<b>Vasilkovskoye · compare by hole and depth</b><nav>'+nav('thermal','Thermal')+nav('elements','ICP-MS')+nav('gas','Bulk gases')+nav('raman','Raman')+'</nav>'
 const site=k=>d.sites.find(a=>a.site===k)
 const jump=k=>nav('sites/'+k,site(k).name)
 const ref=r=>link(r.url,r.locator||'Open original notice')
 const match=(t,k)=>d[t].filter(x=>x.site===k)
 function search(rows,intro,cat,title,detail,key,keys,initial){
  $('shBody').innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('tgGroup','Group',all('All',rows.map(cat)))+'</div>'+box+
    '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Turgai-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.entries(r).filter(([k])=>!['geometry','url'].includes(k)).map(([,v])=>v).join(' '))]))
  list(rows,(r,q)=>(!$('tgGroup').value||cat(r)===$('tgGroup').value)&&(index.get(r).includes(q)),title,detail,rows.find(r=>r[key]===(id||initial)))
 }
 function outline(r){
  const variants=match('variants',r.site),rings=(variants.length?variants:match('boundaries',r.site)).map(v=>JSON.parse(v.geometry).coordinates[0])
  if(!rings.length)return ''
  const p=[+r.lon,+r.lat],points=rings.flat().concat([p]),x=points.map(v=>v[0]),y=points.map(v=>v[1])
  const mid=a=>(Math.min(...a)+Math.max(...a))/2,cx=mid(x),cy=mid(y),cos=Math.cos(cy*Math.PI/180)
  const scale=Math.min(254/((Math.max(...x)-Math.min(...x))*cos),140/(Math.max(...y)-Math.min(...y)))
  const project=([a,b])=>[150+(a-cx)*scale*cos,85-(b-cy)*scale].map(i=>i.toFixed(2))
  const [a,b]=project(p)
  return '<svg role="img" aria-label="North up. White dot marks the globe reference. Project outlines are approximate." viewBox="0 0 300 170" style="width:100%;background:#0e2027">'+
   rings.map((ring,i)=>'<path fill="'+(i?'none':'#28535c')+'" stroke="'+(i?'#f9c566':'#84e4da')+'" stroke-width="1.6" '+(i?'stroke-dasharray="4 3"':'')+' d="M'+ring.map(project).join('L')+'Z"/>').join('')+
   '<circle cx="'+a+'" cy="'+b+'" fill="white" r="3"/><text fill="#b9d9db" x="10" y="20" font-size="11">N ↑</text></svg><small>White dot · globe reference. Approximate outline.</small>'+
   match('boundaries',r.site).map(v=>grid([['Printed pairs',v.points],['Area check',v.km2+' km²']])).join('')+
   (variants.length?grid(variants.map((v,i)=>[i?'Plan · dashed':'Impact · solid',v.first_E+' · '+v.computed_km2+' km²']))+
   note('The reported 105.33 km² agrees with the solid line to two decimals. Both language sheets of the ministry register support 53″ E. Keep the plan’s 33″ variant pending a signed annex.')+go('veld/licenses/ML-6','Compare 6-ML · Sarbai')+
   link(variants[0].url,'Compare archive members · plan pp.12, 127 and assessment p.7'):'')
 }
 if(tab==='sites')return search(d.sites,'33 approximate references. Seven extend the USGS crosswalk. Plans alone cannot establish production.',r=>r.kind,r=>r.site+' · '+r.name,r=>
  '<h4>'+esc(r.name)+'</h4>'+note(r.basis)+grid([['Name',r.source_name],['Material',r.commodity],['Scope',r.kind],['Facility',r.facility],
  ['Reference',(+r.lat).toFixed(5)+'°, '+(+r.lon).toFixed(5)+'°'],['Datum',r.datum]])+ref(r)+' · '+link('#mine/'+r.site,'Locate on globe')+
  '<nav>'+d.plans.filter(a=>a.sites.split(' | ').includes(r.site)).map(a=>nav('plans/'+a.hearing,'Notice '+a.hearing)).join('')+
  ['specimens','growth','thermal','elements','gas','raman'].map(k=>{const m=match(k,r.site);return m.length?nav(k+'/'+m[0].id,k+' · '+m.length):''}).join('')+'</nav>'+outline(r)+
  match('conflicts',r.site).map(c=>note(c.reason+(c.distance_m?' Offset '+(+c.distance_m/1000).toFixed(2)+' km.':''))+ref(c)).join('')+
  match('receipts',r.site).map(v=>'<p>'+esc(v.note)+' · '+link(v.url,(v.member||v.file)+' p.'+v.pdf+' · '+v.locator)+'</p>').join(''),
  'site','sites boundaries variants conflicts receipts members','KTG-2')
 if(tab==='plans')return search(d.plans,'3,516 public hearing IDs from a title search. The venue is meeting geography. A detail scan counts possible angles, including villages and impact areas. Only reviewed locations reach the map.',
  r=>r.review,r=>r.hearing+' · '+r.title.slice(0,84),r=>'<h4>'+esc(r.title)+'</h4>'+grid([['Hearing',r.hearing],['Registration',r.registration],['Published',r.published],['Meeting',r.hearing_date],
  ['Status at capture',r.status],['Meeting region',r.venue_region],['Identical titles',r.identical_titles],['Review',r.review],['Angle hits',r.angle_hits],['File links',r.attachment_links],['Search rows',r.index_rows]])+
  note(r.note)+ref(r)+(r.sites?'<nav>'+r.sites.split(' | ').map(jump).join('')+'</nav>':''),'hearing','plans','33520')
 if(tab==='specimens')return search(d.specimens,'28 magnetite descriptions share three localities. #9 and #23 are candidates for comparison with Hawkins Table 7. Numbers alone cannot identify a specimen. Probe label #25 has no matching description.',
  r=>r.deposit,r=>r.deposit+' · '+r.sample,r=>'<h4>'+esc(r.sample+' · '+r.deposit)+'</h4>'+grid([['Host',r.host],['Locality',r.north+' '+r.east],['Workbook',r.locator],['Probe rows',r.probe_rows],['Laser rows',r.laser_rows],['Solution rows',r.solution_rows],['Compare',r.candidate]])+
  note(r.link_basis)+link(r.url,'Smith · Table 2')+' · '+link(r.workbook,'Brighton dataset')+'<nav>'+jump(r.site)+(r.candidate?go('sary/thermal/'+(r.id==='SM-9'?'SKN.8':'SKN.12'),'Check Hawkins fluid'):'')+
  (d.growth.some(x=>x.id==='G-'+r.id)?nav('growth/G-'+r.id,'Check replacement'):'')+'</nav>','id','specimens','SM-27')
 if(tab==='growth')return search(d.growth,'Compare host replacement with ore assemblages. Both ore associations include both colours of quartz. The colour labels do not prove a sequence.',
  r=>site(r.site).name,r=>r.id+' · '+r.earlier+' → '+r.later,r=>grid([['Earlier',r.earlier],['Later',r.later]])+note(r.note)+ref(r)+'<nav>'+jump(r.site)+
  (r.id.startsWith('VG')?nav('raman','Compare inclusions'):nav('specimens/'+r.id.slice(2),'Inspect sample'))+'</nav>','id','growth','VG-2')
 const title=r=>r.well+' · '+r.depth_m+' m · '+r.host
 function more(r){
  const atDepth=['thermal','elements','gas','raman'].filter(k=>k!==tab).map(k=>{
   const hits=d[k].filter(x=>x.host===r.host&&x.well===r.well&&x.depth_m===r.depth_m)
   return hits.length?nav(k+'/'+hits[0].id,k+' · '+hits.length):''
  }).join('')
  return ref(r)+(atDepth?'<p>Same host, hole and depth. Samples may differ.</p><nav>'+atDepth+'</nav>':'')+'<nav>'+jump(r.site)+nav('growth/VG-2','Ore sequence')+'</nav>'
 }
 const cell=(r,rows)=>'<h4>'+esc(title(r))+'</h4>'+grid([['Method',r.method],...rows])+more(r)
 if(tab==='thermal')return search(d.thermal,'Table 1 reports ranges. Homogenization and trapping temperature differ. Dashes mean undetermined. Keep irregular calcite salinity signs as printed.',
  r=>r.host,r=>title(r)+' · '+r.id,r=>note(r.assignment.startsWith('Inferred')?r.assignment:r.host==='Calcite'?'Check the printed signs before interpreting these cells.':'')+
  cell(r,[['Total Th °C',r.total_hom_C],['Ice melt °C',r.ice_melt_C],['Eutectic °C',r.eutectic_C],['NaCl eq wt%',r.NaCl_eq_wt_pct],['Pressure kbar',r.pressure_kbar],['Density g/cm³',r.density_g_cm3]]),'id','thermal','V1-4')
 if(tab==='elements')return search(d.elements,'Table 2 · ICP-MS by depth. The 150 elemental cells and 70 calculated fields have different meanings. No single-cavity assignment.',
  r=>r.field,r=>r.field+' · '+title(r),r=>cell(r,[['Field',r.field],['Printed',r.value+' '+r.unit],['Basis',r.basis]]),'id','elements','V2-1-2')
 if(tab==='gas')return search(d.gas,'Table 3 · bulk extraction in mg/kg. Gold comes from a separate fire assay. Residual is the printed total minus the three displayed gases.',
  r=>r.host,r=>title(r),r=>cell(r,[['CO₂ mg/kg',r.co2_mg_kg],['H₂O mg/kg',r.h2o_mg_kg],['CH₄ mg/kg',r.ch4_mg_kg],['Total mg/kg',r.reported_total_mg_kg],['Residual mg/kg',r.total_minus_sum],['CO₂/CH₄',r.co2_ch4],['Assay Au g/t',r.fire_assay_Au_g_t]])+
  (Math.abs(+r.total_minus_sum)>.5?note('The displayed components do not sum to this total within 0.5 mg/kg. Printed values retained.'):''),
  'id','gas','V3-3')
 if(tab==='raman')return search(d.raman,'Table 4 · individual inclusion gases in mol%. The gas proportions cannot specify a starting aqueous recipe. CO₂ temperatures refer to that phase alone.',
  r=>r.host,r=>title(r)+' · #'+r.inclusion,r=>cell(r,[['Inclusion',r.inclusion],['CO₂ mol%',r.co2_mol_pct],['CH₄ mol%',r.ch4_mol_pct],['N₂ mol%',r.n2_mol_pct],['Sum mol%',r.sum_pct],['CO₂/CH₄',r.co2_ch4],['CO₂ melt °C',r.co2_melt_C],['CO₂ Th °C',r.co2_hom_C],['Phase',r.phase]]),'id','raman','V4-43')
}
