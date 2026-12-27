// Read from source rows. A title, a point and a year of output have distinct identities.
function waikatoView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const d=data.waikato,[tab,id]=focus?focus.split('/'):['quarries']
 const tabs={quarries:'NZ quarries',relations:'Linked workings',review:'Position reviews',permits:'Mineral rights',inside:'Inside a title',output:'Production',history:'Kalguty history',thermal:'Quartz samples',chemistry:'Inclusion chemistry',comparison:'Compare papers',gas:'Vein fluids',growth:'Growth order'}
 const nav=(k,t)=>go('waikato/'+k,t||tabs[k],tab===k)
 const grid=a=>'<table><tbody>'+a.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const locate=k=>k?link('#mine/'+k,'Globe · '+k):''
 const pos=r=>r.lat+', '+r.lon
 const gns='https://gis.gns.cri.nz/server/rest/services/NZL_CriticalMinerals/NZL_AQA_Quarry_Database/MapServer'
 const title=r=>r.number+(r.edition==='Mirror'?'-M':'-P')
 const permit=r=>nav('permits/'+title(r),r.edition+' · '+r.number)
 const shore=k=>{
  const a=data.nz.shore[k]
  return a?note(a[0]==='outside'?a[3]+' m outside Topo50 land. Check offshore extraction or an uncertain position.':'Inside Topo50 · '+(a[1]||'land')+' · '+a[2]):''
 }
 const src=r=>link(r.url,r.locator)
 const sample=r=>r.sample.replace('К','K')
 const head=r=>'<h4>'+esc(r.sample+' · '+r.working)+'</h4>'+grid([['Stage',r.stage],['Quartz host',r.association]])+link(r.material_url,'Sample descriptions · p.652')
 const russian=Object.keys(tabs).indexOf(tab)>=6
 const ref=r=>d[tab].indexOf(r)+1+''
 const cross=k=>'<nav>'+d.inside.filter(x=>x.site===k).map(permit).join('')+'</nav>'
 function show(intro,key,initial,group,label,detail){
  const rows=d[tab]
  const credit=russian?'Kalgutinskoye · Altai, Russia. Working numbers are local to this deposit. No point inferred.':
   'Adapted from '+link('https://maps.gns.cri.nz/','GNS Science · CC BY')+' / Earth Sciences New Zealand and AQA. NZP&M data © Crown Copyright, reproduced with permission from '+link('https://www.nzpam.govt.nz/about/copyright/','www.nzpam.govt.nz')+'.'
  $('shBody').innerHTML='<h3>New Zealand · workings and rights</h3><nav>'+Object.keys(tabs).slice(0,6).map(k=>nav(k)).join('')+'</nav><h3>Kalguty · from vein to fluid</h3><nav>'+Object.keys(tabs).slice(6).map(k=>nav(k)).join('')+'</nav><p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('waGroup','Group',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+link(repo+'Waikato-'+tab+'.csv','Download table')+' · '+link(repo+'Waikato-sources.csv','Source files & hashes')+'</p><small>'+credit+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' ')).replace(/к-(?=\d)/g,'k-')]))
  list(rows,(r,q)=>(!$('waGroup').value||$('waGroup').value===group(r))&&index.get(r).includes(q.replace(/к-(?=\d)/g,'k-')),label,
   r=>detail(r)+'<p>'+link('#registers/waikato/'+tab+'/'+key(r),'Link to this record')+'</p>',rows.find(r=>key(r)===(id||initial)))
 }
 if(tab==='quarries')return show('5,132 AQA markers and 679 GERM names. Other entries remain searchable here. A name alone cannot establish extraction. Status belongs to the inventory snapshot.',
  r=>r.ref,'1-1999',r=>r.decision,r=>r.ref+' · '+(r.name||r.commodity),r=>{
   const edges=d.relations.filter(x=>[x.from_ref,x.to_ref].includes(r.ref))
   return '<h4>'+esc(r.name||'Unnamed site')+'</h4>'+locate(r.site)+grid([['Decision',r.decision],['Activity',r.activity],['File status',r.file_status],['Class',r.kind],['Q_INDEX',r.q_index],['Material',r.commodity],['Source entry',r.raw],['Prior name',r.alternate],['NZTM',r.east+', '+r.north],['WGS84',pos(r)],['Source note',r.source]])+
    note(!r.site?'No marker · '+r.decision+(+r.offset_m?' · printed coordinates differ by '+r.offset_m+' m':''):r.layer==='6'?'Title evidence only. Verify the working and its status.':r.file_status==='REVIEW'?'The source flags this file for review.':'')+
    shore(r.site)+link(gns+'/'+r.layer+'/query?objectIds='+r.objectid+'&outFields=*&f=pjson','Layer '+r.layer+' · OBJECTID '+r.objectid)+cross(r.site)+
    '<nav>'+edges.map(x=>nav('relations/'+x.id,x.kind+' · '+x.id)).join('')+d.review.filter(x=>x.target===r.site&&r.site).map(x=>nav('review/'+x.entries,'Position comparison')).join('')+'</nav>'
  })
 if(tab==='relations')return show('Line length follows the source path. An endpoint link requires both index and coordinates. Four starts remain open.',r=>r.id,'L1',r=>r.kind,r=>r.id+' · '+r.child+' → '+r.parent,r=>
  grid([['Relation',r.kind],['Q_INDEX',r.child],['PRIMARY_Q',r.parent],['Path',r.length_m+' m']])+link(r.url,'Layer 5 · '+r.id)+'<nav>'+(r.from_ref?nav('quarries/'+r.from_ref,'Start'):'Start unresolved')+(r.to_ref?nav('quarries/'+r.to_ref,'Primary'):'End unresolved')+'</nav>')
 const reviewKey=r=>r.entries.split(' ')[0]+(r.target?.startsWith('GIO')?'-G':'')
 if(tab==='review')return show('Positive distances are inside the polygon. Negative distances are outside. Yearbook links locate an operation, never a particular face.',reviewKey,'IPP968',r=>r.site,r=>r.name+' · '+(r.target||r.facility||r.permit),r=>
   '<h4>'+esc(r.name)+'</h4>'+locate(r.site)+grid([['USGS',pos(r)],['Operator',r.operator],['Yearbook',r.facility],['Compare',r.target],['Separation',r.separation_m&&r.separation_m+' m'],['Footprint',r.footprint],['First edge · m',r.edge_m],['Comparison edge · m',r.target_edge_m],['Permit',r.permit],['Permit edge · m',r.permit_edge_m]])+
   note(r.scope)+shore(r.site)+src(r)+'<nav>'+go('baksan/sites/'+r.site.slice(4),'USGS evidence')+(r.permit?nav('permits/'+r.permit+'-P','Title '+r.permit):'')+(r.target?.startsWith('NZA')?nav('quarries/'+r.target.slice(4),'AQA point'):'')+'</nav>')
 if(tab==='permits')return show('Compare two snapshots by title number. Neither a permit nor its absence establishes production. Mirror vintage uncertain.',title,'52661-P',r=>r.kind,r=>r.edition+' · '+r.number+' · '+(r.operation||r.location||r.kind),r=>{
  const hits=d.inside.filter(x=>title(x)===title(r))
  const path=r.edition==='Mirror'?'https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/Petroleum_and_minerals/FeatureServer/30':'https://gis.nzpam.govt.nz/server/rest/services/Public/Permits_Minerals_Layers/FeatureServer/1'
  return '<h4>'+esc(r.edition+' · '+r.number)+'</h4>'+grid([['Right',r.kind],['Operation',r.operation],['Operator',r.operator],['Region',r.location],['Minerals',r.minerals],['Area',r.area+' '+r.unit],['Grant',r.grant],['Expiry',r.expiry]])+
   link(path+'/query?objectIds='+r.objectid+'&outFields=*&f=pjson','Feature '+r.objectid)+'<nav>'+d.permits.filter(x=>x.number===r.number&&x!==r).map(permit).join('')+'</nav>'+
   note(r.stage==='Mining'?hits.length+' mapped points covered. Check identity separately.':'Outside mining title screen.')+hits.map(x=>locate(x.site)).join(' · ')
 })
 if(tab==='inside')return show('Mapped point against mining title geometry in NZTM. Overlap does not assign an operator or commodity.',ref,'1',r=>r.edition,r=>r.site+' · '+r.number,r=>
  locate(r.site)+grid([['Point',pos(r)],['Title',r.kind],['Operation',r.operation],['Minerals',r.minerals],['Relation',r.relation],['Edge',r.edge_m+' m']])+permit(r))
 if(tab==='output')return show('NZP&M annual figures. Keep private or withheld years distinct from a reported zero. Ironsand is national and Waihi combines workings.',ref,'1',r=>r.commodity,r=>r.year+' · '+r.operation,r=>
  '<h4>'+esc(r.operation+' · '+r.year)+'</h4>'+grid([['Reported',r.quantity?r.quantity+' '+r.unit:'No quantity published'],['Material',r.commodity],['Region',r.region],['Coalfield',r.field],['Operator',r.operator],['Rank',r.rank],['Type',r.kind]])+note(r.note)+src(r)+' '+locate(r.site))
 if(tab==='history')return show('Trace the Soviet workings through the Altai archive proceedings. The original exploration reports remain a lead.',ref,'2',r=>r.date||'Cadastre',r=>r.event,r=>grid([['Date',r.date],['Evidence',r.event]])+note(r.limit)+src(r))
 if(tab==='thermal')return show('2016 · Table 1. Quartz thermometry in °C. Intervals retain printed direction. A dash stays unquantified.',sample,'K-197',r=>r.stage,r=>r.sample+' · '+r.working,r=>head(r)+
  grid([['Method',r.method],['Eutectic',r.eutectic_c],['Th',r.th_c],['Ice melt',r.ice_c],['wt% NaCl eq',r.salinity_wt_pct_nacl_eq],['CO₂ Th',r.co2_th_c]])+src(r)+(d.chemistry.some(v=>v.sample===r.sample)?'<nav>'+nav('chemistry/'+sample(r)+'-W','Tungsten in this sample')+'</nav>':''))
 const component=r=>sample(r)+'-'+r.component
 if(tab==='chemistry')return show('2016 · Table 2. Four sample columns summarize 20 inclusions in quartz. Chlorides are calculated. Limits stay censored.',component,'K-197-W',r=>r.sample,r=>r.sample+' · '+r.component+' · '+r.result+' '+r.unit,r=>
  head(r)+grid([['Component',r.component],['Method',r.method],['Inclusions in column',r.n],['Range',r.interval],['Reporting',r.kind],['Result',r.result+' '+r.unit]])+src(r)+'<nav>'+nav('thermal/'+sample(r),'Thermometry')+(r.sample!=='К-371'?nav('comparison/'+component(r),'Compare 2020'):'')+'</nav>')
 if(tab==='comparison')return show('Three vein summaries match 56 numbers. Sample identities are unconfirmed. Symbols and zeros cannot replace detection limits.',component,'K-149-Mo',r=>r.finding,r=>r.sample+' · '+r.component+' · '+r.finding,r=>
  grid([['2016 · '+r.sample,r.primary],['2020 · '+r.vein,r.later],['Units',r.unit],['Finding',r.finding]])+note(r.scope)+link(r.primary_url,r.primary_locator)+' · '+src(r)+'<nav>'+nav('chemistry/'+component(r),'Inspect primary result')+'</nav>')
 if(tab==='gas')return show('2020 · Table 1. Vein groups only. Gas mole fractions and aqueous presence are separate from bulk salinity.',ref,'15',r=>r.vein,r=>r.vein+' · '+r.component,r=>
  grid([['Vein',r.vein],['Component',r.component],['Reported',r.result+' '+r.unit],['Method',r.method]])+note(r.caution)+src(r))
 if(tab==='growth')return show('Texture and proposed sequence have different scopes. The two papers number stages differently.',r=>r.id,'KG1',r=>r.scope,r=>r.id+' · '+r.earlier,r=>
  grid([['Earlier',r.earlier],['Later',r.later],['Evidence',r.scope]])+note(r.basis)+src(r)+(r.id==='KG1'?'<nav>'+nav('thermal/K-197','Other evidence from vein 87')+'</nav>':''))
}
