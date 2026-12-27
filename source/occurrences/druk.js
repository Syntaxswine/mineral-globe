// DGM surveyed centres, audit rows and yearbook operations have their own identities.
function drukView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab='sites',id]=focus?focus.split('/'):['sites']
 const root=$('shBody')
 const home=(k,t)=>go('druk/'+k,t,k===tab)
 const site=(k,t)=>home('sites/'+k,t||k)
 const lease=k=>home('leases/'+k,k)
 const csv=k=>link(repo+'Druk-'+k+'.csv',k+' CSV')
 const files=keys=>'<p>'+keys.split(' ').map(csv).join(' · ')+'</p>'
 const pg=r=>link(r.url,'PDF '+r.pdf_page+(r.table_row?' · row '+r.table_row:''))
 const note=t=>t?'<small style="color:#ffce88">'+esc(t)+'</small>':''
 const card=(title,body)=>'<article><b>'+esc(title)+'</b>'+body+'</article>'
 const grid=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const head='<h3>'+({archive:'Bukuka · mine records',fluids:'Kukulbey and the Trans-Himalaya'}[tab]||'Bhutan · mining records')+'</h3><nav>'+
   Object.entries({sites:'Survey',leases:'2014 leases',facilities:'USGS links',output:'Production',archive:'Bukuka files',fluids:'Growth and fluids'}).map(([k,t])=>home(k,t)).join('')+'</nav>'
 const search=(rows,text,field,category,label,detail,key='id',extra='')=>{
  root.innerHTML=head+text+'<div id="shFilters">'+query('Search records')+pick('btFilter',category,all('All',rows.map(field)))+'</div>'+box+extra+files('sources')
  list(rows,(r,q)=>(!$('btFilter').value||field(r)===$('btFilter').value)&&normalize(Object.values(r).join(' ')).includes(q),
   label,detail,rows.find(r=>r[key]===id))
 }
 const facility=r=>card(r.facility+' · '+r.name,'<p>'+esc(r.reason)+'</p>'+
  note(r.site?'Operation reference only · '+r.site:'No placement from a survey centre')+
  '<nav>'+go('paro/facilities/'+r.facility,'Open full portal review')+r.candidates.split(' ').filter(Boolean).map(k=>site(k)).join('')+(r.lease?lease(r.lease):'')+'</nav>'+link(r.source,r.entry+' · record '+r.record))
 if(tab==='sites'){
  const sites=d.centres.filter(r=>r.action==='map')
  const test=r=>d.map.find(v=>v.site===r.site)
  search(sites,'<p>95 centres from 96 survey rows. Four cross the generalized outline of India. Sixteen district assignments differ between maps. Select a point to compare.</p>'+
   '<nav>'+go('paro/portal','Compare Bhutan portal')+site('BTM-5','Titi · two layers')+site('BTQ-63','Taksha · two centres')+site('BTQ-19','Border check')+'</nav>',
   r=>test(r).world==='IN'?'India on world map':r.compare,'Map checks',r=>r.name+' · '+r.site,r=>{
    const k=r.site,m=test(r),op=d.profiles.find(v=>v.site===k)
    const edges=d.links.filter(v=>v.candidate===k)
    const near=d.pairs.filter(v=>[v.first,v.second].includes(k))
    return card(r.name,grid([['DGM centre',k+' · '+r.lat+'°, '+r.lon+'°'],['From name',r.material||'Unknown'],['NSDI',r.district+' · '+m.boundary_m+' m inside district'],['geoBoundaries',m.comparison],['Natural Earth',m.world==='IN'?'India':'Bhutan']])+
     note(m.world==='IN'?'Both detailed maps place this point in Bhutan. Original coordinates retained.':m.result==='different district'?'District maps disagree. The globe uses the Bhutan NSDI district.':'')+
     '<p>Boundary pillar survey · area centroid. An entrance, working face and current operation are all unconfirmed.</p>'+go('map/'+k,'On globe')+
     d.centres.filter(v=>v.site===k).map(v=>'<p>'+link(v.url,v.record+' · FID '+v.fid+' · id_no '+v.id_no)+' · '+link(v.metadata,'Metadata '+v.publication)+'</p>').join('')+
     note(k==='BTM-5'?'Titi appears in both layers with the same name and point. Both IDs retained.':''))+
     (op?card('State Mining Corporation · '+op.gewog,grid([['Profile year',op.operator_year],['Lease',op.lease_acres+' acres'],['Geological',op.geological_MT+' t'],['Mineable',op.mineable_MT+' t'],['Annual capacity',op.capacity_MT_year+' t']])+note(op.review)+link(op.url,'Operator profile')+home('output','Company figures')):'')+
     (edges.length?card('2014 leads',edges.map(v=>'<p>'+lease(v.lease)+' '+esc(v.lease_name+' · '+v.test)+'</p>').join('')+note('Historical identity unconfirmed.')):'<small>No historical link reviewed here.</small>')+
     (near.length?card('Nearby or same name',near.map(r=>'<p>'+site(r.first===k?r.second:r.first,r.first===k?r.other:r.name)+' '+r.metres+' m</p>').join('')+note('Distance alone cannot identify a lease.')):'')+
     d.facilities.filter(v=>v.candidates.split(' ').includes(k)).map(facility).join('')
   },'site',files('centres map pairs profiles'))
 }else if(tab==='leases'){
  const links=r=>d.links.filter(v=>v.lease===r.id)
  search(d.leases,'<p>81 Appendix B entries and 38 closed or suspended listings in C. Seven dates fail parsing. Both Lower Saureni rows remain. Dates, units and estimates follow the printed schedules.</p>',
    r=>r.review.includes('invalid')?'Date problem':r.id[0]==='C'?'Closed or suspended':links(r).length?'With survey leads':'No survey lead',
    'Lease review',r=>r.id+' · '+r.name,r=>card(r.name,grid([['Place',r.locality+' · '+r.district],['Term',r.start+' → '+r.end],['Area',(r.area||'—')+' '+r.area_unit],['Deposit · Mt',r.deposit_million_MT||'—'],['Notes',r.remarks||'—']])+note(r.review)+pg(r))+
    links(r).map(v=>card(v.test,'<nav>'+site(v.candidate,v.centre_name)+'</nav>'+note('Possible match only.'))).join('')+
    d.annex.filter(v=>v.other_rows.split(' ').includes(r.id)).map(v=>card(v.id+' · '+v.section,
     '<p>'+esc(v.basis+' · '+v.million_MT+' Mt · '+v.area_acres+' acres')+'</p>'+note(v.test)+pg(v))).join(''),
    'id','<details><summary>92 annex entries · check the totals</summary><p>Sum of visible numbers minus printed total. Blanks and text contribute no observation. Precision differs.</p>'+
    grid(d.totals.map(v=>[v.section+' · '+(v.field==='area_acres'?'acres':'Mt'),v.numeric+'/'+v.rows+' · '+v.difference]))+'</details>'+files('leases links annex totals'))
 }else if(tab==='facilities'){
  search(d.facilities,'<p>Three of 17 yearbook facilities linked to surveyed areas. Seven further placements use a different source, the MAS portal.</p>',
   r=>r.site?'Linked':'Unplaced','Review',r=>r.facility+' · '+r.name,facility,'facility',files('facilities'))
 }else if(tab==='output'){
  root.innerHTML=head+'<p>Compare the Royal Audit Authority’s 2024 chart with State Mining Corporation annual reports. Each pair uses a common scale in tonnes.</p>'+
   pick('btMaterial','Audit product',d.balances.map(v=>[v.material,v.material]),'Dolomite')+'<div id="btPlot"></div>'+
   '<details><summary>All 39 annual report readings · 2016–25</summary><p>Company totals can include several sites. Avoid adding components, boulders and crushed products together.</p>'+
   d.output.map(v=>card(v.id+' · '+v.year+' · '+v.material+' · '+v.quantity+' '+v.unit,'<p>'+esc(v.context+' · '+v.scope+' · '+v.check)+'</p>'+pg(v)+(v.site?site(v.site):''))).join('')+
   '</details>'+files('chart balances output sources')
  const redraw=()=>{
   const b=d.balances.find(v=>v.material===$('btMaterial').value)
   const rows=d.chart.filter(v=>v.material===b.material)
   const tonnes=x=>Number(String(x).replaceAll(',',''))
   const max=Math.max(...rows.flatMap(v=>[v.figure_MT,tonnes(v.operator_MT)]))
   const bar=(n,label,c)=>'<div style="margin:.5em 0">'+esc(label)+' · '+(n?fmt(tonnes(n)):'no comparable value')+
    (n?'<div style="margin-top:4px;height:7px;border-radius:2px;background:'+c+';width:'+(100*tonnes(n)/max)+'%"></div>':'')+'</div>'
   $('btPlot').innerHTML=(b.material==='Dolomite'?'<h3>Was 2020 counted twice?</h3><p>307,315.15 + 1,778,371.33 rounds to 2,085,686, the audit’s 2021 figure. Its chart also counts 2020 separately. The worksheet is unavailable.</p>'+note('Including 2020 in the operator sum still leaves 307,314.52 tonnes unexplained. Cause unresolved.'):'')+
    rows.map(v=>{
     const op=d.output.find(r=>r.id===v.compare)
     return card(String(v.year),bar(v.figure_MT,'Audit','#f9be75')+bar(v.operator_MT,op?'SMCL '+op.material:'SMCL','#66d7d2')+
      '<small>Audit minus comparison · '+esc(v.figure_minus_operator_MT||'—')+' t</small>'+note(v.review)+link(v.url,'Fig. 3')+(op?' · '+link(op.url,op.id+' · report PDF '+op.pdf_page):''))
    }).join('')+card('Table 3 · '+b.period,grid([['Audit total',b.actual_MT+' t'],['SMCL · same period',b.sum_selected_MT?fmt(tonnes(b.sum_selected_MT))+' t':'No equivalent series'],['SMCL minus audit',b.selected_minus_audit_MT||'—']])+pg(b))
  }
  $('btMaterial').onchange=redraw
  redraw()
 }else if(tab==='archive'){
  root.innerHTML=head+'<h3>Which files might name pit 18?</h3><p>Inventory 2 includes production and geological teams. The retired catalogue exposes no item numbers. Neither the closure chronology nor the inventory headings connect 3/56 to Buk-1 through Buk-4.</p>'+
   '<nav>'+go('chita','1913 and 1915 plans')+go('chita/compare','Compare workings')+home('fluids','Growth evidence')+'</nav>'+
   d.archive.map(r=>card(r.locator,'<p>'+esc(r.observation)+'</p>'+note(r.limit)+link(r.url,r.anchor))).join('')+files('archive sources')
 }else if(tab==='fluids'){
  root.innerHTML=head+'<h3>From growing grains to later fractures</h3><p>Redina and colleagues, 2019. Six readings of the existing evidence. The paper does not identify pit 18.</p>'+
   d.growth.map(r=>card(r.context,'<p>'+esc(r.earlier)+' → '+esc(r.later)+'</p><small>'+esc(r.basis)+'</small><p>'+esc(r.observation)+'</p>'+note(r.limit)+link(r.url,'p. '+r.printed))).join('')+
   '<nav>'+go('chita','Bukuka plans')+'</nav><h3>A separate comparison · Tangse and Hunza</h3><p>Kharya and colleagues, 2025. Table 1 compiles earlier studies and recalculates fluid properties. Eleven population summaries and three reconstructions. These are separate from Bhutan and Bukuka.</p>'+
   pick('btFluid','Population',d.fluids.map(r=>[r.id,r.id+' · '+r.locality+' · '+r.mode+' '+r.system]),'H03')+'<div id="btPopulation"></div>'+
   '<p>Galale · '+link('https://doi.org/10.17632/kg858tztj3.1','Data catalogue')+' lists inclusion microthermometry. File access unresolved. No data imported.</p>'+files('growth fluids sources')
  const update=()=>{
   const r=d.fluids.find(v=>v.id===$('btFluid').value)
   $('btPopulation').innerHTML=card(r.unit+' · '+r.classification,grid([[r.first_column+' · °C',r.first_C],['Th · °C',r.Th_C],['NaCl · wt%',r.salinity_wt_pct_NaCl],['Vm · cm³/mol',r.Vm_cm3_mol],['Density · g/cm³',r.density_g_cm3],['Model maximum · kbar / °C / km',[r.max_kbar,r.max_C,r.max_km].join(' / ')],['Inclusion reference',r.inclusion_reference]])+
    note(r.classification==='reconstruction'?'Presumed primary system. No observed population assigned.':'No individual assay or dissolved element ratios inferred.')+link(r.url,r.locator))
  }
  $('btFluid').onchange=update
  update()
 }
}
