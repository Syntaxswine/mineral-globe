// Slovakia · independent views of names, permits, published output and laboratory evidence.
function tatryView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['names']
 const nav=(k,t)=>go('tatry/'+k,t||k,k===tab),root=$('shBody')
 const small=t=>t?'<small class="gold">'+esc(t)+'</small>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const head='<h3>Slovakia · evidence by source</h3><nav>'+Object.entries({names:'Mine names',permits:'Parcels',registers:'Registers',output:'Output',facilities:'USGS'}).map(([k,v])=>nav(k,v)).join('')+'</nav>'+
  '<b>Banská Štiavnica · vein systems</b><nav>'+nav('growth','Growth')+nav('thermal','Temperature')+nav('fluids','Fluid chemistry')+'</nav>'
 const credit='<small>GKÚ Bratislava / ÚGKK SR · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · extracted names, parcel references and area checks. HBÚ and district offices · snapshot 26 Dec 2026. See source ledger for editions.</small>'
 const search=(rows,intro,cat,title,detail,current,keys,extra='')=>{
  root.innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('skGroup','Group',all('All',rows.map(cat)))+extra+'</div>'+box+
   '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Tatry-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'+credit
  list(rows,(r,q)=>(!$('skGroup').value||cat(r)===$('skGroup').value)&&normalize(Object.values(r).join(' ')).includes(q),title,detail,current)
 }
 const locate=r=>r.action==='map'?link('#mine/'+r.site,'Locate on globe'):small('Held · '+r.reason)
 const pdf=r=>link(r.url+'#page='+r.pdf,'Open PDF · page '+r.pdf)
 const maria=()=>'<nav>'+nav('names/SKG-85750','Mária · point')+nav('registers/DPKO.114','Area 139/D')+nav('output/SK2025.62.1.3','Ore output')+nav('facilities/SVK0087','USGS entry')+'</nav>'
 function workings(site){
  const rows=d.ladislav.filter(t=>t.site===site)
  if(!rows.length)return ''
  const v=rows[0],first=site==='SKG-75295'
  return '<h3>Lubeník · magnesite</h3>'+small(first?'The name point is just inside the main shaft parcel. The Ladislav adit is described separately. Neither entrance is verified.':'The ministry spells the portal Vojtech. The name point reads Vojtek. Identity unresolved.')+
   grid(rows.map(t=>[t.parcel+' · '+t.label,t.boundary_m+' m '+(t.contains_name==='True'?'inside':'outside')+' parcel edge']))+
   '<p>Registration was pending for the portal. Distances compare the name point and later parcels, with no survey precision implied.</p>'+
   link(v.ministry+'#page=5','Ministry assessment · p.5')+(first?' · '+link(v.names+'#page=12','2013 names · sheet '+v.sheet):'')+
   '<nav>'+nav('names/'+(first?'SKG-103017':'SKG-75295'),first?'Compare Baňa Vojtek':'Compare Baňa Ladislav')+nav('facilities/SVK0026','USGS operation')+'</nav>'
 }
 if(tab==='names'){
  search(d.names,'89 official names. Locations may stand for a mine, shaft or adit. Operating status unknown.<nav>'+nav('names/SKG-75295','Compare the Lubeník parcels')+'</nav>',r=>r.region,r=>r.name+' · '+r.town,
   r=>'<h3>'+esc(r.name)+'</h3>'+locate(r)+grid([['ID',r.site],['Cadastre',r.cadastre+' · '+r.ku],['Town',r.town],['District',r.district],['Boundary distance',r.edge_m+' m'],['GKÚ',r.local_id],['Version',r.version]])+
    (r.site==='SKG-85750'?small('Rožňava ore mine. Other Mária names belong to different locations.')+maria():'')+workings(r.site)+link(r.url,'NamedPlace archive'),
   d.names.find(t=>t.site===(id||'SKG-85750')),'names ladislav')
 }else if(tab==='permits'){
  search(d.permits,'Bratislava district office · 20 Feb 2025. 46 mapped, 30 held. The point is a reference inside the largest listed parcel. Excavation extent and current activity unknown.',r=>r.action,r=>r.site+' · '+r.name,
   r=>'<h3>'+esc(r.name)+'</h3>'+locate(r)+grid([['Register','Hárok1 · B'+r.row],['District',r.district],['Material',r.material],['Decision',r.decision],['Cadastral unit',r.ku],['Parcel text',r.plots],['Checked',r.checked+' of '+r.requested],['Reference',r.reference]])+
    '<b>Parcel · stated / measured m²</b>'+grid(d.parcels.filter(p=>p.site===r.site).map(p=>[p.label,(p.area?p.area+' / '+p.projected_m2+' · ':'')+p.check]))+link(r.url,'Permit workbook'),
   d.permits.find(r=>r.site===(id||'SKP-14')),'permits parcels')
 }else if(tab==='registers'){
  search(d.registers,'DP · mining area. LNN · non-reserved deposit, with Bratislava in Parcels. CHLÚ · protected deposit. These lists overlap. No extraction or location inferred.',r=>r.book,r=>r.book+' · '+r.name,
   r=>'<h3>'+esc(r.name)+'</h3>'+grid([['Register',r.book],['Number',r.number],['District',r.district],['Material',r.material],['Source row',r.id]])+(r.id==='DPKO.114'?maria():'')+link(r.url,'District office'),
   d.registers.find(r=>r.id===(id||'DPKO.114')),'registers')
 }else if(tab==='facilities'){
  search(d.facilities,'60 USGS IDs · one reviewed location. Other name and municipality matches are leads only.',r=>r.site?'Located':'Unplaced',r=>r.facility+' · '+r.name,
   r=>'<h3>'+esc(r.name)+'</h3>'+small(r.reason)+grid([['USGS',r.facility],['Place',r.place],['Commodity',r.commodity],['Operator',r.operator]])+
    '<nav>'+[r.labels,r.gazetteer].join('|').split('|').filter(Boolean).map(k=>nav((k.startsWith('SKG')?'names':k.startsWith('SK2')?'output':'registers')+'/'+k,k)).join('')+'</nav>'+link(repo+'Yearbook.csv','USGS rows'),
   d.facilities.find(r=>r.facility===(id||'SVK0087')),'facilities')
 }else if(tab==='output'){
  const series=r=>'<b>'+esc(r.edition+' · '+r.unit+' · '+r.name)+'</b>'+grid(r.years.split('|').map((y,i)=>[y==='224'?'224 (?)':y,JSON.parse(r.reported)[i]||'blank']))+
    small([r.review,r.years.includes('|224')?'Year printed as 224. Comparison withheld.':'',r.detail].filter(Boolean).join(' · '))+
    '<p>'+pdf(r)+' · '+esc('App. '+r.appendix+' · table '+r.table+' · row '+r.row)+'</p>'
  search(d.output,'2024 and 2025 reports · selected appendices. Compare unique labels within the same section. Rows may pool sites. Keep each edition separate and dashes distinct from zero.<nav>'+nav('output/SK2025.87.2.3','Precious opal')+nav('output/SK2025.86.1.25','Later entry')+'</nav>',
   r=>r.category,r=>r.edition+' · '+r.name,r=>{
    const pair=d.editions.find(t=>t.prior===r.id||t.current===r.id)
    const other=pair&&d.output.find(t=>t.id===(r.id===pair.prior?pair.current:pair.prior))
    return '<h3>'+esc(r.category+' · '+r.branch)+'</h3>'+series(r)+(r.site?maria():'')+
     (other?'<b>Compared by label</b>'+grid([2021,2022,2023,2024].map(y=>[y,pair['year_'+y]]))+series(other):small('No unique same-label pairing.'))
   },d.output.find(r=>r.id===(id||'SK2025.62.1.3')),'output editions')

 }else if(tab==='growth'){
  search(d.growth,'Kovalenker and colleagues · 1991. District model with five stages. No assignment to the 2006 samples.',r=>r.status,r=>r.stage+' · '+r.earlier,
   r=>'<h3>'+esc(r.stage)+'</h3>'+small(r.status)+grid([[r.status==='order disputed'?'Group A':'Earlier',r.earlier],[r.status==='order disputed'?'Group B':'Later',r.later],['Reading',r.note],['Source',r.locator]])+link(r.url+'#page=3','Original paper · Fig. 3'),
   d.growth.find(r=>r.id===id),'growth')
 }else if(tab==='thermal'){
  search(d.thermal,'2006 · Tables 3, 4 and 6. Row summaries, including ranges. T1 is gas-phase homogenization in Table 3. Salinity is NaCl equivalent. Dashes retained.',r=>'Table '+r.table,r=>r.id+' · '+r.vein_or_rock+' '+r.sample+' · '+r.host,
   r=>'<h3>'+esc(r.sample||r.vein_or_rock)+'</h3>'+small(r.flag)+grid([['Group',r.vein_or_rock],['Mineral',r.host],['Elevation m',r.elevation_m],['n',r.n],['Homog. °C',r.T1_C],['Eutectic °C',r.T2_C],['Ice °C',r.T3_C],['Halite °C',r.T4_C],['Salinity wt%',r.wt_pct_NaCl_eq],['Pressure '+r.pressure_unit,r.P],['Density g/cm³',r.density_g_cm3],['Table / page',r.table+' / '+r.page],['y from top',r.y_pt+' pt']])+pdf(r),
   d.thermal.find(r=>r.id===id),'thermal')
 }else{
  const samples=[...new Map(d.analytes.map(r=>[r.id,r])).values()].map(r=>({...r,terms:d.analytes.filter(v=>v.id===r.id).map(v=>v.analyte).join(' ')}))
  search(samples,'Kovalenker and colleagues · 2006. Bulk extracts and gas measurements. A shared sample label alone cannot identify an inclusion or a growth stage.<nav>'+nav('fluids/5-12.23','Vein conflict')+nav('fluids/5-12.25','101 mol%')+nav('fluids/7-col2','Unit conflict')+'</nav>',
   r=>'Table '+r.table,r=>r.id+' · '+(r.sample||r.vein)+' '+r.host,r=>{
    const l=d.leaches.find(t=>t.id===r.id),links=d.labels.filter(t=>t.source===r.id)
    return '<h3>'+esc(r.sample||r.vein)+'</h3>'+small(r.table==='7'?'Host unspecified. Table 7 says ppm, p.133 says g/kg H₂O. Units unresolved. Dashes mean below detection.':r.table==='5'?'Ion and gas chromatography · bulk. Dashes retained. See CSV for method limits.':'Gas chromatography · n measurements. Dashes retained.')+
     grid([['Group',r.vein],['Material',r.host],['n',r.n],['Table / page',r.table+' / '+r.page],['Method',r.table==='5'?'See each field':r.method]])+
     grid(d.analytes.filter(t=>t.id===r.id).map(t=>[t.analyte,t.reading+(t.state==='numeric'?' '+(t.table==='7'?'ppm ?':t.unit):'')+' · y '+t.y_pt]))+
     (l?small('Gas total '+l.gas_sum_pct+' mol% · '+(Math.abs(+l.gas_minus_100)>.02?'outside rounding allowance. Preserved as printed.':'as printed.')):'')+
     '<p>'+pdf(r)+' · '+link('https://doi.org/10.1134/S0016702906020029','DOI')+'</p>'+
     (links.length?'<b>Compare labels only</b><nav>'+links.map(t=>nav((t.other_id.startsWith('5-')?'fluids':'thermal')+'/'+t.other_id,[t.other_id,t.other_group,t.other_host,t.comparison].join(' · '))).join('')+'</nav>':'')
   },samples.find(r=>r.id===id),'leaches analytes labels')
 }
}
