// Drill from a project to every source row, or from a Swedish inclusion to its original cells.
function forgeView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['projects']
 const nav=(k,t)=>go('forge/'+k,t||k,k===tab)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const join=(s,render)=>(s||'').split(' | ').filter(Boolean).map(render).join(' ')
 const locate=k=>k?link('#mine/'+k,'Locate '+k):''
 const project=k=>k?nav('projects/'+k,k):''
 const study=link('https://doi.org/10.1016/j.gca.2012.10.015','Smith, Gleeson & Yardley (2013)')
 const credit=link('https://globalenergymonitor.org/projects/global-iron-ore-mines-tracker/','Global Energy Monitor · iron ore, September 2026 v1')+' · '+
 link('https://globalenergymonitor.org/projects/global-coal-mine-tracker/','coal, August 2026 and boundaries, February 2026')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · selected fields, grouped and checked here'
 const head='<h3>Iron and coal · follow the record</h3><nav>'+nav('projects','Projects')+nav('facilities','USGS iron')+nav('inspections','Odisha inspections')+go('taiga','Review nine conflicts')+'</nav>'+
 '<nav>'+nav('analyses','Swedish fluids')+nav('review','Cell checks')+nav('thermal','Temperatures')+nav('growth','Growth order')+'</nav>'
 function search(rows,intro,cat,title,detail,key,keys,initial){
  const projects=tab==='projects'
  const more=projects?pick('forgeCountry','Country or area',all('All',rows.map(r=>r.country)))+pick('forgeMaterial','Material',all('All',['Iron ore','Coal'])):''
  $('shBody').innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('forgeGroup','Group',all('All',rows.map(cat)))+more+'</div>'+box+
    '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Forge-'+k+'.csv',k+' CSV')).join(' · ')+'</p><small>'+(projects||tab==='facilities'?credit:tab==='inspections'?'Indian Bureau of Mines · Bhubaneswar region':study)+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  const match=(k,v)=>!$(k).value||$(k).value===v
  list(rows,(r,q)=>match('forgeGroup',cat(r))&&(!projects||match('forgeCountry',r.country)&&match('forgeMaterial',r.material))&&index.get(r).includes(q),title,detail,rows.find(r=>r[key]===(id||initial)))
 }
 if(tab==='projects'){
  const events=new Map()
  for(const e of d.events){
   if(!events.has(e.project))events.set(e.project,[])
   events.get(e.project).push(e)
  }
  return search(d.projects.map(r=>({...r,aliases:events.get(r.project).map(x=>[x.other,x.name,x.owner,x.coalfield].join(' ')).join(' ')})),
   '6,809 mapped projects across 88 countries and areas. Search by owner, local name or ID. Filter by decision to see why 1,085 projects have no single marker. Six individual features have separate references. Rows may overlap other inventories.',
   r=>r.decision,r=>r.project+' · '+r.name+' · '+r.country,r=>{
    const same=join(r.shared,k=>project((k.startsWith('GIO-')?'P':'M')+k.slice(4)))
    return '<h4>'+esc(r.name)+'</h4>'+grid([['Decision',r.decision],['Country',r.country],['Region',r.division],['Material',r.material],['Status rows',r.status],['Accuracy',r.accuracy],['Selected feature',r.chosen_row]])+
     note(r.reason)+(r.decision==='Competing positions'?go('taiga/cases/'+r.project,'Compare individual workings'):'')+locate(r.site)+' '+link(r.url,'Tracker source')+'<nav>'+(r.facility?nav('facilities/'+r.facility,'Check '+r.facility):'')+
     (r.facility==='SWE0016'?nav('analyses/S1-A5','Vein fluid · KR2.4'):'')+'</nav>'+
     (same?'<p>Same coordinates · separate IDs</p><nav>'+same+'</nav>':'')+
     '<small>Source features in file order. Capacities and outputs stay separate. A polygon row gives context only.</small>'+
     events.get(r.project).map(e=>'<h4>'+esc(e.layer+' #'+e.ordinal+' · '+e.status)+'</h4>'+grid([['Name',e.name],['Local name',e.other],['Reported area',e.country],['Owner',e.owner],['Parent',e.parent],['Geometry',e.geometry],['Latitude',e.lat],['Longitude',e.lon],['Map unit',e.geometry==='Point'?e.point_iso||'No match':''],['Method',e.mine_type],['Coalfield',e.coalfield],['Start',e.start],['End',e.end],['Capacity',e.capacity&&e.capacity+' '+(e.capacity_unit||'unit absent')],['Coal output · source value',e.output],['Output year',e.output_year]])).join('')
   },'project','projects events checks','P100000128505')
 }
 if(tab==='facilities')return search(d.facilities,'393 USGS facility IDs with an iron and steel entry. 188 new operation links and 11 earlier placements. Remaining IDs need independent evidence.',r=>r.decision,r=>r.facility+' · '+r.name,r=>
   grid([['USGS',r.name],['Operator',r.operator],['Place',r.place],['Country',r.country],['Decision',r.decision],['Tracker',r.tracker],['Owner',r.owner],['Region',r.division],['USGS rows',r.entries]])+
   note(r.note)+locate(r.site)+' '+link(r.url,'USGS source')+'<nav>'+project(r.project)+join(r.inspections,k=>nav('inspections/'+k,k))+'</nav>'+
   (r.other?'<p>Compare only</p><nav>'+join(r.other,project)+'</nav>':''),
   'facility','facilities','IND0765')
 if(tab==='inspections')return search(d.inspections,'Bhubaneswar, 2024–25 and 2025–26, page one of each index. Filter for 22 date conflicts. Eleven dates remain unresolved. Names follow the index. Visits add no mine markers.',r=>r.date_check,r=>r.inspection+' · '+r.name,r=>
   grid([['Listing',r.name],['Operator',r.operator],['District',r.district],['Commodity',r.material],['Index date',r.date],['Date check',r.date_check],['Report dates',r.report_dates],['Field',r.date_field],['Code on page 1',r.printed],['Normalized',r.code]])+
   note(r.note)+link(r.index_url,'Index · serial '+r.serial)+' '+(r.url?link(r.url+'#page=1','Report · p. 1')+(r.date_page&&r.date_page!=='1'?' · '+link(r.url+'#page='+r.date_page,'Date · p. '+r.date_page):''):'')+
   '<nav>'+(r.facility?nav('facilities/'+r.facility,r.facility):'')+d.inspections.filter(v=>v!==r&&r.code&&v.code===r.code).map(v=>nav('inspections/'+v.inspection,'Same code · '+v.date)).join('')+'</nav>',
   'inspection','inspections','o24-35')
 if(tab==='analyses')return search(d.analyses,'142 individual analysis rows. Concentrations are reconstructions constrained by salinity. Blank cells stay absent, bd means below detection. Phase alone cannot establish trapping order.',r=>r.district,r=>r.district+' · '+r.label,r=>
   grid([['Sample',r.label],['Host',r.host],['Method',r.method],['Phase · '+r.phase_cell,r.phase],['Salinity · '+r.salinity_cell,r.salinity+' '+r.unit]])+
   note(r.note)+link(r.url,r.sheet+' · '+r.cell)+'<nav>'+nav('review','Compare paper and workbook')+(r.district==='Kiirunavaara'?nav('projects/P100000128628','Kiruna district'):'')+'</nav>'+
   grid(d.readings.filter(x=>x.analysis===r.analysis).map(x=>[x.field+' · '+x.cell,x.state==='Numeric'?(+x.value).toLocaleString('en-US',{maximumSignificantDigits:7})+' '+x.unit:x.value+' · '+x.state])),
   'analysis','analyses readings','S2-A2')
 if(tab==='review')return search(d.review,'Check the manuscript against the electronic appendix. The readings use the worksheet headers. The printed conflicts stay here.',r=>r.sheet,r=>r.subject,r=>
   grid([['Check',r.subject],['Paper',r.printed],['Worksheet',r.sheet],['Cells',r.cells]])+note(r.finding)+link(r.url+(r.page?'#page='+r.page:''),r.page?'Manuscript p. '+r.page:'Workbook')+
   '<nav>'+nav('analyses/'+({NK2:'S2-A2',NK4:'S2-A4',Br:'S1-A28',Ag:'S4-W2'}[r.case]),r.case==='Ag'?'Compare a labeled row':'Open analysis')+'</nav>',
   'case','review readings','Br')
 if(tab==='thermal')return search(d.thermal,'Linkam heating and freezing stage. Temperatures in °C follow the workbook column order, mean / minimum / maximum. P primary, PS pseudosecondary, S secondary. Missing counts stay open.',r=>r.unit,r=>r.population+' · '+r.sample+' · '+r.phase,r=>
   grid([['Sample',r.sample],['Depth',r.depth],['Group n',r.count],['Phase',r.phase],['Trapping',r.paragenesis],['First melting',r.first_melt],...Object.entries(JSON.parse(r.celsius)).filter(([,v])=>v!=='— / — / —')])+link(r.url,r.sheet+' · '+r.cell),
   'population','thermal','T4')
 if(tab==='growth')return search(d.growth,'Cross-cutting and overgrowth observations. Mineral order within each vein remains open.',r=>r.district,r=>r.district+' · '+r.sample,r=>
   grid([['Sample',r.sample],['Earlier',r.earlier],['Relation',r.relation],['Later',r.later]])+note(r.scope)+link(r.url+'#page='+r.page,'Manuscript p. '+r.page),
   'claim','growth','K4')
}
