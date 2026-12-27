// Review individual features under a disputed parent, without moving the source point.
function taigaView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['cases']
 const nav=(k,t)=>go('taiga/'+k,t||k,k===tab)
 const head='<h3>When one name leads to two places</h3><nav>'+nav('cases','Nine conflicts')+nav('sites','Working map')+nav('local','Local registers')+nav('permits','Russian reviews')+nav('aliases','MSHA comparisons')+'</nav>'+
 '<nav>'+nav('fluids','Fluorite fluids')+nav('growth','Growth order')+nav('evidence','Evidence')+nav('evidence/E13','Bukuka · pit 18')+'</nav>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const source=r=>link(r.url,r.locator)
 const parent=r=>go('forge/projects/'+r.project,'Tracker '+r.project)
 const locate=r=>r.site?link('#mine/'+r.site,'Globe · '+r.site):''
 const geo=r=>r.lat+', '+r.lon
 const related=r=>'<nav>'+d.evidence.filter(e=>e.project===r.project&&e.id!==r.id).map(e=>nav('evidence/'+e.id,e.id+' · '+e.locator)).join('')+'</nav>'
 const gem=link('https://globalenergymonitor.org/projects/global-coal-mine-tracker/','Global Energy Monitor · GCMT August 2026')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · individual features and comparisons'
 const thesis='A. A. Redina · 2024 · Sobolev Institute of Geology and Mineralogy'
 function show(intro,key,initial,category,title,detail,credit=gem){
  const rows=d[tab]
  $('shBody').innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('taigaGroup','Group',all('All',rows.map(category)))+'</div>'+box+
   '<p>'+[tab,...(tab==='permits'?['hits']:[]),'sources'].map(k=>link(repo+'Taiga-'+k+'.csv',k+' CSV')).join(' · ')+'</p><small>'+credit+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('taigaGroup').value||$('taigaGroup').value===category(r))&&index.get(r).includes(q),
   title,r=>detail(r)+'<p>'+link('#registers/taiga/'+tab+'/'+r[key],'Link to this record')+'</p>',rows.find(r=>r[key]===(id||initial)))
 }
 if(tab==='cases')return show('The tracker groups these records under one ID. Compare the operators, methods and evidence before treating the positions as a single mine.',
  'project','M3324',r=>r.country,r=>r.project+' · '+r.name,r=>{
   const sites=d.sites.filter(x=>x.project===r.project),us=d.aliases.filter(x=>x.project===r.project)
   const permits=['RU-a806fa82f3efbe','RU-2a3032a3bae997','RU-c00eda210e7847']
   return '<h4>'+esc(r.name+' · '+r.outcome)+'</h4>'+note(r.limit)+parent(r)+
    (sites.length?'<p>'+esc(sites[0].separation_km)+' km apart · WGS84</p>':'')+
    sites.map(x=>'<article>'+nav('sites/'+x.site,x.name)+grid([['Owner',x.owner],['Method',x.method],['Mt/y',x.capacity],['GCMT status',x.status]])+locate(x)+'</article>').join('')+
    us.map(x=>'<article>'+nav('aliases/'+x.id,x.mine_id+' · '+x.state)+grid([['Operator',x.operator],['Offset · m',x.distance_m]])+locate(x)+'</article>').join('')+
    related(r)+(r.project==='M3324'?'<nav>'+permits.map((k,i)=>nav('permits/'+k,['Vorkuta waste','Urgal construction','Urgal drainage'][i])).join('')+'</nav>':'')
  })
 if(tab==='sites')return show('Source positions show operations or phases. Shaft locations and survey precision remain unknown.',
  'site','GCO-3324-930',r=>r.country,r=>r.name,r=>'<h4>'+esc(r.name)+'</h4>'+locate(r)+
  grid([['GCMT feature',r.ordinal],['Reported',r.reported_name],['Local',r.local_name],['Owner',r.owner],['Method',r.method],['Mt/y',r.capacity],['Status',r.status],['Position',geo(r)],['Region',r.division],['Separation · km',r.separation_km]])+note(r.scope)+source(r)+
  '<nav>'+nav('cases/'+r.project,'Compare both')+nav('sites/'+r.other,'Other position')+parent(r)+d.local.filter(x=>x.feature===r.ordinal).map(x=>nav('local/'+x.id,x.id)).join('')+'</nav>'+related(r))
 if(tab==='aliases')return show('Compare names and operators or a controlling company. Identical coordinates can also belong to unrelated entries.',
  'id','US-6230',r=>r.state,r=>r.mine_id+' · '+r.operator,r=>'<h4>'+esc(r.name)+'</h4>'+grid([['GCMT feature',r.ordinal],['Reported',r.reported_name],['Owner',r.reported_owner],['Position',geo(r)],['MSHA ID',r.mine_id],['Operator',r.operator],['Controller',r.controller],['District',r.district],['MSHA',r.msha_lat+', '+r.msha_lon],['Offset · m',r.distance_m],['Basis',r.match]])+note(r.scope)+source(r)+' '+locate(r)+'<nav>'+nav('cases/'+r.project,'Compare both')+parent(r)+'</nav>')
 if(tab==='permits')return show('Rosprirodnadzor · 2,306 search hits across 11 Russian stems. These entries include plans, water, oil and waste facilities. Search by title, authority or reference. A review does not establish production.',
  'record','RU-a806fa82f3efbe',r=>r.authority,r=>r.title.slice(0,85),r=>'<h4>'+esc(r.title)+'</h4>'+grid([['Entry',r.header],['Authority',r.authority],['Search terms',r.terms],['Snapshot key',r.record]])+source(r)+
  (['RU-a806fa82f3efbe','RU-2a3032a3bae997','RU-c00eda210e7847'].includes(r.record)?nav('cases/M3324','Compare Severnaya'):''),
  link('https://rpn.gov.ru/activity/gee-registry/','Росприроднадзор · environmental review registry')+' · search pages can change')
 if(tab==='local')return show('West Ujimqin Banner safety list and Komi legacy objects. A waste dump, parcel or permit can refer to part of a mine.',
  'id','CN-2',r=>r.place,r=>r.id+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4>'+grid([['Region',r.place],['Register',r.status],['Commodity',r.commodity],['Method',r.method],[r.unit,r.capacity],['Area · ha',r.area_ha],['License',r.license],['Land references',r.cadastral],['GCMT feature',r.feature],['GCMT status',r.tracker_status]])+note(r.note)+source(r)+(r.project?'<nav>'+parent(r)+d.sites.filter(x=>x.ordinal===r.feature).map(x=>nav('sites/'+x.site,x.name)).join('')+'</nav>':''))
 if(tab==='fluids')return show('Fluorite · Linkam microthermometry and Raman phase identifications. Read Te and Tm as magnitudes below zero. nd means undetermined. Blank fields stay omitted. Salt equivalents and inferred mixtures cannot specify a recipe.',
  'id','R10-7',r=>r.place,r=>r.id+' · '+r.place+' · '+r.kind+' · '+r.generation,r=>'<h4>'+esc(r.place+' · '+r.kind)+'</h4>'+
  grid([['Rock',r.rock],['Generation',r.generation],['Inclusions',r.n],['Th · °C',r.Th_C],['Te · −°C',r.Te_minus_C],['Tm · −°C',r.Tm_minus_C],['wt% NaCl eq.',r.salinity_wt_pct_NaCl_eq],['Gas',r.gas],['Liquid',r.liquid],['Solids',r.solids]])+note(r.note)+source(r)+'<nav>'+nav('evidence/E17','Methods and caveats')+nav('growth/'+d.growth.find(x=>x.place===r.place).id,'Growth at this locality')+'</nav>',thesis)
 if(tab==='growth')return show('Compare author interpretations with replacement textures and named generations. The link opens fluids from the same locality. A single inclusion need not record this event.',
  'id','RG1',r=>r.place,r=>r.place+' · '+r.earlier+' → '+r.later,r=>'<h4>'+esc(r.place+' · '+r.relation)+'</h4>'+grid([['Earlier',r.earlier],['Later',r.later],['Text anchor',r.anchor]])+note(r.note)+source(r)+'<nav>'+nav('fluids/'+d.fluids.find(x=>x.place===r.place).id,'Local fluid populations')+'</nav>',thesis)
 return show('Follow each interpretation back to a document or a page. For Bukuka the missing evidence is a field identifier tying Buk-4 to pit 18.',
  'id','E13',r=>r.project,r=>r.id+' · '+r.project+' · '+r.locator,r=>'<h4>'+esc(r.project)+'</h4>'+note(r.reading)+grid([['Text anchor',r.anchor]])+source(r)+
  (r.project.startsWith('M')?nav('cases/'+r.project,'Back to the pair'):r.project==='Bukuka'?link(repo+'Bukuka-trace.csv','3/56 · pit 18 evidence'):nav('fluids','Inclusions'))+related(r),'See the register and page hashes in the CSV files.')
}
