function belgiumView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['wallonia'],d=data.belgium
 const tabs={wallonia:'Wallonia · outlines',flanders:'Flanders · sites',history:'Annual parcels',permits:'Permits',yearbook:'Yearbook',raman:'Gas · Raman',fluids:'Derived fluids',growth:'Chaudfontaine',archive:'Bukuka'}
 const nav=(t,k,l)=>go('belgium/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&t===tab)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const map=k=>k&&go('map/'+k,'Map · '+k)
 const csv=(k,l)=>link(repo+'Belgium-'+k+'.csv',l)
 const spw='Adapted from Service public de Wallonie · '+link('https://geoportail.wallonie.be/catalogue/f8a238fd-d87b-456f-be48-d6f96f83b4fe.html','2020')+' / '+link('https://geoportail.wallonie.be/catalogue/5194a4bb-ac6c-4371-9072-a30fd63308ae.html','2022')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')
 const dov='GDI-Vlaanderen · Databank Ondergrond Vlaanderen · '+link('https://www.dov.vlaanderen.be/page/ontginningenatlas','Ontginningenatlas')+' · 27/12/2026'
 function view(initial,intro,group,label,detail){
  const rows=d[tab]
  $('shBody').innerHTML='<h3>Quarries and field evidence</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search a name, ID or sample')+pick('beGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+csv(tab,'Register')+' · '+csv('sources','Sources and hashes')+' · '+link(repo+'Belgium.md','How to verify')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).filter(v=>typeof v==='string').join(' '))]))
  list(rows,(r,q)=>(!$('beGroup').value||group(r)===$('beGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
     '<p>'+link('#registers/belgium/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 const name=r=>r.id+' · '+(r.name||r.label||'Unnamed')
 const links=(t,rows,caption=r=>r.id)=>rows.length?join(...rows.map(r=>nav(t,r.id,caption(r)))):''
 function footprint(r){
  let left=Infinity,bottom=Infinity,right=-Infinity,top=-Infinity
  const sets=r.rings.map(rings=>rings.map(a=>{
   const xy=[]
   for(let x=0,y=0,i=0;i<a.length;){
    x+=a[i++];y+=a[i++];left=Math.min(left,x);bottom=Math.min(bottom,y);top=Math.max(top,y);right=Math.max(right,x)
    xy.push([x,y])
   }
   return xy
  }))
  const w=right-left,h=top-bottom,k=Math.min(292/w,154/h)
  const X=x=>(158+(x-left-w/2)*k).toFixed(2),Y=y=>(87-(y-bottom-h/2)*k).toFixed(2)
  const path=i=>sets[i].map(ring=>'M'+ring.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'Z').join(' ')
  const earlier=sets[0].length>0
  return '<svg viewBox="0 0 316 178" role="img" aria-label="North up. White dot inside selected survey polygon" style="width:100%;background:#0b212d;border-radius:8px">'+
    '<path d="'+path(1)+'" fill="#e6b45c" fill-opacity=".32" stroke="#ffcf73" fill-rule="evenodd" stroke-width="1.4"/>'+
    (earlier?'<path d="'+path(0)+'" fill="none" stroke="#87edff" stroke-dasharray="4 3"/>':'')+
    '<circle cx="'+X(Number(r.x)*10)+'" cy="'+Y(Number(r.y)*10)+'" r="3.2" fill="white" stroke="#102130"/></svg>'+
    '<p>'+(earlier?'Blue dashes · 2020 &nbsp; ':'')+'Gold · '+esc(r.year||'2022')+' · north up · '+(w/10).toFixed(1)+' m across the survey extent. White dot marks the map reference.</p>'
 }
 const place=r=>join(map(r.site),...d.yearbook.filter(y=>y.candidate===r.id).map(y=>nav('yearbook',y.id,y.id+' · '+y.decision)))+
   grid([['Material',r.material],['Survey',r.raw],['Municipality',r.municipal],['Inside by',r.boundary_m+' m'],['Position',r.lat+', '+r.lon],['Status',r.status]])
 if(tab==='wallonia')return view('W4','155 quarries. Outlines can include roads, plant and storage. Changes in mapped area alone cannot establish production. '+spw,r=>r.change,name,r=>{
  const survey=d.surveys.filter(s=>s.poty===r.poty)
  return title(r.name)+note(r.change+' · Poty '+r.poty)+footprint(r)+place(r)+
   grid([['Rock family',r.family],...survey.map(s=>[s.year+' · OID '+s.oid,s.area_m2+' m² · '+s.parts+' part(s)']),
    ['Shared m²',r.shared_m2],['Only 2020 m²',r.removed_m2],['Only 2022 m²',r.added_m2]])+
   title('2022 area by municipality')+grid(d.communes.filter(s=>s.id===r.id).map(s=>[s.municipal,s.share_pct+'%']))+
   '<p>'+csv('communes','Intersections')+' · '+csv('surveys','Both surveys')+' · '+csv('shapes','Coordinates')+'</p>'
 })
 const parent=r=>r.parent?nav('flanders',r.parent,'Survey · '+r.parent):''
 if(tab==='flanders')return view('F18','123 full labels. Each dot represents one surveyed parcel with evidence of working. A site may include several parcels. '+dov,r=>r.material,name,r=>{
  const lines=d.history.filter(t=>t.parent===r.id),papers=d.permits.filter(t=>t.parent===r.id)
  const colours={'In extraction':'#ffce77','Completed':'#79daca','Restoration underway':'#79daca','Finished · release':'#79daca','Finished · no release':'#79daca','Extraction ended':'#79daca'}
  const years=Array.from({length:13},(_,i)=>String(i+2013)),tall=Math.max(...years.map(y=>lines.filter(t=>t.year===y).length))
  const bars=years.map(y=>{
   const batch=lines.filter(t=>t.year===y)
   return '<span style="flex:1;text-align:center;font-size:10px;'+(y===r.year?'border-bottom:2px solid #fbcc75':'')+'">'+
    (batch.length?'<small>'+batch.length+'</small>':'')+
    batch.map(t=>'<span title="'+esc(t.id+' · '+t.status)+'" style="display:block;height:'+90/tall+'px;background:'+(colours[t.status]||'#8997ae')+'"></span>').join('')+
    '<span>'+y.slice(2)+'</span></span>'
  }).join('')
  return title(r.label)+footprint(r)+place(r)+title('Parcel observations · 2013–25')+
   '<div style="display:flex;gap:3px;align-items:end">'+bars+'</div><p>Gold · extraction. Green · ended or restoring. Grey · other. The underline marks the chosen year. Blank years lack this full label. Both earliest surveys omit all names.</p>'+
   join(nav('history',r.test,'Selected parcel · '+r.test))+
   grid([['Annual records',r.rows],['Eligible',r.eligible],['Permits · label only',papers.length]])+
   '<details><summary>Survey rows</summary>'+links('history',lines)+'</details>'+
   (papers.length?'<details><summary>Permit rows</summary>'+links('permits',papers)+'</details>':'')
 })
 if(tab==='history')return view('T2025-457','5,393 observations. Parcel numbers recur across labels. Follow the full survey name and check the feature before inferring continuity. '+dov,r=>r.decision,name,r=>
  title(r.label||'No survey name')+note(r.decision)+join(parent(r))+
  grid([['Survey',r.year],['Feature',r.feature],['Row',r.row],['Parcel number',r.number],['State',r.status],['Reported',r.raw],
   ['Resource',r.resource],['Revised',r.revision],['Area m²',r.area_m2],['Geometry',r.quality],['Check',r.geometry_note],['Note',r.note],['File',r.file]])+
  (r.number?title('Others with this number')+links('history',d.history.filter(t=>t.number===r.number&&t!==r),t=>t.id+' · '+(t.parent||'unnamed')):''))
 if(tab==='permits')return view('A2','General and active lists compared by permit ID. A matching site label gives context. It cannot establish that an individual parcel was being worked. '+dov,r=>r.review,name,r=>
  title(r.label||'No name')+note(r.review)+join(parent(r))+
  grid([['List',r.layer],['ID',r.number],['Differences',r.differences],['Permit',r.verg_nr],['Inventory',r.inventaris_id],['Decision',r.besluit],['Dated',r.datum_besluit],['End',r.einddatum],['Rubric',r.rubriek],['Resource',r.resource],['Type',r.kind],['Feature',r.feature],['File',r.file],['Row',r.line]])+
  title('Same ID')+links('permits',d.permits.filter(t=>t.number===r.number&&t!==r)))
 if(tab==='yearbook')return view('BEL0054','17 historical references among 40 IDs. The mapped quarry is a site reference only. Operators and working limits can change.',r=>r.decision,name,r=>
  title(r.name)+note(r.decision)+grid([['Operator',r.operator],['Location',r.location],['Product',r.product],['Entry',r.entries],['Operator marker',r.pin_lat&&r.pin_lat+', '+r.pin_lon],['Offset m',r.offset_m]])+
  '<p>'+esc(r.reason)+'</p>'+join(map(r.site),r.candidate&&nav(r.candidate.startsWith('W')?'wallonia':'flanders',r.candidate,(r.site?'Survey · ':'Candidate only · ')+r.candidate))+
  '<p>'+link(r.yearbook,'Minerals Yearbook')+'</p>')
 const lab=r=>r.id+' · '+r.sample+' · '+r.locality
 const specimen=r=>title(lab(r))+note(r.note)+grid([['Host',r.host],['Method',r.method]])
 const related=(r,t)=>title('Same sample label only')+links(t,d[t].filter(s=>s.sample===r.sample))
 if(tab==='raman')return view('L8','Darimont · 64 gas-phase rows in quartz. Z denotes gas fractions. nd means no detection. Counts are trials. Individual inclusions cannot be paired to the derived compositions by sample alone.',r=>r.sample,lab,r=>
  specimen(r)+grid([['Z CO₂',r.Z_CO2],['Z N₂',r.Z_N2],['Z CH₄',r.Z_CH4],['Detected sum',r.detected_sum||'No detections'],['Trials',r.trials],['Lab',r.laboratory],['Analyst code',r.operator]])+
  note(r.id==='L8'?'The printed values sum to 0.994. Original fractions retained.':'')+related(r,'fluids'))
 if(tab==='fluids')return view('QR12a','Darimont · 51 Table 5 rows and 6 Table 6 rows. X is a derived mole percentage. Blank cells stay missing and printed zeroes remain visible.',r=>r.sample,lab,r=>
  specimen(r)+grid([['Type',r.kind],['CO₂ melting °C',r.Tf_CO2_C],['Th species',r.Th_species],['Th °C',r.Th_C],['Phase',r.phase],['v H₂O',r.v_H2O],['Z CO₂',r.Z_CO2],['Z N₂',r.Z_N2],['Z CH₄',r.Z_CH4],
   ['H₂O mol%',r.X_H2O_pct],['NaCl mol%',r.X_NaCl_pct],['CO₂ mol%',r.X_CO2_pct],['N₂ mol%',r.X_N2_pct],['Sum mol%',r.printed_sum],
   ['d',r.d_lower],['D',r.D_upper],['v',r.v_lower],['V',r.V_upper]])+note(r.printed_sum&&Number(r.printed_sum)!==100?'Printed sum retained.':'')+related(r,'raman'))
 if(tab==='growth')return view('G5','Chaudfontaine · ten petrographic observations and interpretations. G4–G8 follow a single core interval. The other fabrics have their own scope.',r=>r.scope,r=>r.id+' · '+r.relation,r=>
  title(r.scope)+note(r.relation)+grid([['Observed or proposed',r.earlier],['Subsequent',r.later]])+'<p>'+esc(r.note)+'</p>'+links('growth',d.growth.filter(t=>t.scope===r.scope&&t!==r)))
 if(tab==='archive')return view('B9','Bukuka · report numbers and map references. No document here connects pit 18 to the 2019 sample Buk-4.',r=>r.deposit,r=>r.deposit+' · '+r.label,r=>
  title(r.label)+note(r.date)+'<p>'+esc(r.note)+'</p>'+grid([['Text repeated',r.duplicate]])+
  join(go('namur/archive/B309229','Catalogue · 309229'),go('fjord/archive/P11','Pit trail'),go('gravel/fluids/B13-1','2019 study')))
}
