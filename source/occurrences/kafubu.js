// Keep the two editions and the laboratory populations independently navigable.
function kafubuView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const d=data.kafubu,[tab,id]=focus?focus.split('/'):['americas']
 const menus={americas:'Latin America & Caribbean',earlier:'Africa · 2006 file',africa:'Africa · survey',links:'Yearbook links',fluids:'Raman evidence',populations:'Fluid populations',growth:'Growth evidence',archive:'Studies & Bukuka'}
 const nav=(t,k,label)=>go('kafubu/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const heading=s=>'<h4>'+esc(s)+'</h4>'
 const point=(lat,lon)=>lat+', '+lon
 const refs=s=>(s||'').split(' | ').filter(Boolean)
 const compare=s=>refs(s).map(k=>nav('africa',k,k)).join('')
 const lot=()=>nav('archive','M','Sample limits')+nav('archive','F','Figure numbering')
 function show(intro,key,initial,group,label,detail){
  const rows=d[tab]
  $('shBody').innerHTML='<h3>Which mine did the survey mean?</h3><nav>'+Object.keys(menus).map(t=>nav(t)).join('')+'</nav><p>'+intro+'</p>'+
   '<div id="shFilters">'+query('Search a place, company, ID or observation')+pick('kfGroup','Filter',all('All',rows.map(group)))+
   (rows[0].country?pick('kfCountry','Country or area',all('All',rows.map(r=>r.country))):'')+'</div>'+box+
   '<p>'+link(repo+'Kafubu-'+tab+'.csv','Full table')+(tab==='americas'?' · '+link(repo+'Kafubu-lines.csv','All 1,557 rows'):'')+
   ' · '+link(repo+'Kafubu-sources.csv','Sources & hashes')+' · '+link(repo+'Kafubu.md','Read the audit')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('kfGroup').value||$('kfGroup').value===group(r))&&(!$('kfCountry')?.value||$('kfCountry').value===r.country)&&index.get(r).includes(q),label,
   r=>detail(r)+warn(r.note)+'<p>'+link(r.source,r.locator||'USGS source')+(r.site?' · '+link('#mine/'+r.site,'Globe · '+r.site):'')+'</p><p>'+
    link('#registers/kafubu/'+tab+'/'+r[key],'Link to this record')+'</p>',rows.find(r=>r[key]===(id||initial)))
 }
 if(tab==='americas')show('USGS · 2013–15. 578 mapped groups and 18 held for review. Mine classes can include mills. A and E indicate approximate and exact in the survey. Capacity can cover several facilities. The metadata checksum differs from the catalog. The data CSV checksum matches.',
  'key','LMF-CL226R659',r=>r.hold||'Mapped',r=>r.country+' · '+r.name,r=>
   heading(r.name)+warn(r.hold&&'Off map · '+r.hold)+grid([['Group',r.key],['Country',r.country],['Region',r.region],['Class',r.kind],['Status',r.status],['Years',r.years],['Products',r.product],['Positions',r.positions],['Spread',r.span_m+' m'],['Reference row',r.ref_row]])+
   d.americas.filter(x=>x.facility===r.facility&&x.key!==r.key).map(x=>nav('americas',x.key,'Same ID · '+x.product+' · '+x.name)).join('')+
   d.lines.filter(x=>x.key===r.key).map(x=>heading('ROWID '+x.ROWID+' · '+x.COMMODITY)+grid([['Year',x.YEAR],['Place',x.LOCDESC],['Lat, lon',point(x.DDLAT,x.DDLONG)],['LOCACC',x.LOCACC],['Type',x.FACTYPE],['Operator',x.OPERATOR],['Ownership',x.OWNER],['Form',x.MIN_PROD],['Status',x.STATUS],['Capacity',x.ANNCAP&&[x.ANNCAP,x.UNITS,x.ECAP].filter(Boolean).join(' ')],['Combined',x.COMBOCAP],['Source IDs',x.SOURCEID],['Comments',x.COMMENTS]])).join(''))
 if(tab==='earlier')show('USGS Open-File Report 2006–1135. All 504 historical rows stay off the map. A shared name suggests a comparison only. Offsets use the earlier decimal pair minus the later reference. A repeated difference is a reason to look for a field map.',
  'position','1073',r=>r.offset||r.comparison,r=>r.country+' · '+r.name,r=>
   heading(r.name)+warn(r.offset)+grid([['Sheet1 row',r.record],['Country',r.country],['Type',r.kind],['Product',r.commodity],['Operator',r.company],['Status',r.status],['DMS as stored',point(r.lat_dms,r.lon_dms)],['Decimal',point(r.lat_decimal,r.lon_decimal)],['Readout',r.comparison],['Later name',r.same_name],['Distance',r.km&&r.km+' km'],['Δ longitude',r.delta_lon],['Δ latitude',r.delta_lat]])+
   '<nav>'+go('azzer/reviews/'+r.position,'Test the longitude')+compare(r.same_name)+'</nav>')
 if(tab==='africa')show('USGS Africa. Location accuracy refers to the published feature. The same operation can include several pits. See the separate searches for historical names and Yearbook facilities.',
  'ref','AFR-ZMB018',r=>r.accuracy||'Unspecified',r=>r.country+' · '+r.name,r=>
   heading(r.name)+grid([['Survey',r.ref],['Status',r.map_status],['Country',r.country],['Location',r.loc],['Operator',r.company],['Year',r.year],['Activity',r.status],['Commodity',r.commodity],['Product',r.product],['Lat, lon',point(r.lat,r.lon)],['Accuracy',r.accuracy],['Method',r.method],['Rows',r.ids]])+
   '<nav>'+d.links.filter(x=>refs(x.candidates).includes(r.ref)).map(x=>nav('links',x.facility,x.facility+' · '+x.decision)).join('')+
    (r.ref==='AFR-MAR006'?go('azzer/gas','Bou Azzer fluid populations'):'')+
    d.earlier.filter(x=>refs(x.same_name).includes(r.ref)).map(x=>nav('earlier',x.position,'Earlier name · '+x.name)).join('')+
    (r.ref==='AFR-ZMB018'?nav('archive','C','Chama and Kagem')+nav('fluids','R5','Emerald gas'):'')+'</nav>')
 if(tab==='links')show('USGS Yearbook. 107 new operation references, including 93 with approximate coordinates. Products sold by an operation may come from different workings. The survey IDs can change between editions.',
  'facility','ZMB0055',r=>r.decision,r=>r.facility+' · '+r.name,r=>heading(r.name)+warn(r.decision)+
   grid([['Facility',r.facility],['Country',r.country],['Place',r.place],['Operator',r.company],['Products',r.commodity],['Shared class',r.common_commodity],['Articles',r.articles],['Source rows',r.records]])+
   '<nav>'+compare(r.candidates)+(r.facility==='ZMB0055'?nav('archive','C','Check pit names'):'')+(r.code==='ZA'?go('veld/facilities/'+r.facility,'South African comparison'):'')+'</nav>')
 const panels={D:'2005 · GIA spectrum',K1:'2023 · Pair 1',K2:'2023 · Pair 2',KM:'2023 · host',KS:'2023 · solid',P:'2005 · single phase',H:'2005 · multiphase'}
 function chart(r){
  if(!r.shift_cm_1)return ''
  const series=d.fluids.filter(x=>x.panel===r.panel)
  const px=n=>36+Number(n)*.071
  const marks=(x,i)=>x.shift_cm_1.split(', ').map(pair=>{
   const [a,b]=pair.split('–'),y=11+21*i
   return '<rect data-shift="'+esc(pair)+'" x="'+(px(a)-1)+'" y="'+y+'" width="'+(b?px(b)-px(a):2.5)+'" height="16" fill="'+(x===r?'#ffd276':'#77dccc')+'"/>'
  }).join('')
  const h=24+21*series.length
  return '<svg id="kfPlot" role="img" aria-label="Reported Raman shifts by record, selected row in gold" style="display:block;width:100%;max-width:435px;background:#0a212b;margin:8px auto" viewBox="0 0 320 '+(h+24)+'" font-size="11" fill="#d8efea">'+
   [0,1000,2000,3000].map(n=>'<path d="M'+px(n)+' 5V'+h+'" stroke="#33515c"/><text x="'+px(n)+'" text-anchor="middle" y="'+(h+14)+'">'+n+'</text>').join('')+
   '<text x="285" y="'+(h+14)+'">cm⁻¹</text>'+series.map((x,i)=>'<text x="5" y="'+(23+i*21)+'">'+esc(x.id)+'</text>'+marks(x,i)).join('')+'</svg>'+
   '<small>Peak positions and reported intervals only. Gold marks the selected row. Heights have no intensity scale.</small><nav>'+
   series.map(x=>nav('fluids',x.id,x.id+' · '+x.phase+' · '+x.species)).join('')+'</nav>'
 }
 if(tab==='fluids')show('Kafubu emeralds. Fourteen Raman assignments include host controls. Four further descriptions pool observations. The two pairs refer to figure traces, without individual stone or pit IDs. Presence alone cannot constrain a precursor concentration.',
  'id','R5',r=>panels[r.panel],r=>r.id+' · '+r.phase+' · '+r.species,r=>
   heading(r.species+' · '+r.phase)+grid([['Figure group',panels[r.panel]],['Shift (cm⁻¹)',r.shift_cm_1],['Method',r.method],['Area',r.area],['Sample',r.sample]])+chart(r)+
   '<nav>'+(r.file==='kg.pdf'?lot():nav('archive','A','Method notes'))+nav('growth','G6','Nested minerals')+'</nav>')
 if(tab==='populations')show('Seifert et al. · 12 vein samples, Linkam THMSG 600. These 28 entries describe ranges, modes and interpretations. They are not 28 individual inclusions. Note how the denominators change between bulk fluid and gas. The first salinity bands pool the hosts.',
  'id','E1T',r=>r.kind,r=>r.id+' · '+r.measurement+' · '+r.system,r=>{
   const value=x=>(x.low===x.high?x.low:x.low+' to '+x.high)+' '+x.unit
   const same=d.populations.filter(x=>x.kind===r.kind&&x.id!==r.id)
   return heading(r.measurement+' · '+value(r))+grid([['System or stage',r.system],['Host',r.host],['Sample',r.sample],['Method',r.method],['Record',r.evidence]])+
    '<nav>'+same.map(x=>nav('populations',x.id,x.id+' · '+value(x))).join('')+nav('archive','T','Check 2005 citation')+'</nav>'
  })
 if(tab==='growth')show('A field contact, an inclusion and a proposed replacement support different kinds of order. Read each pair separately. No common time axis connects the observations.',
  'id','G6',r=>r.mode,r=>r.id+' · '+r.earlier+' → '+r.later,r=>heading(r.mode)+grid([['Area',r.area],['Earlier',r.earlier],['Later',r.later]])+
   '<nav>'+nav('fluids','R2','Kafubu Raman evidence')+nav('populations','E1T','Early quartz estimates')+'</nav>')
 if(tab==='archive')show('From field histories to figure labels. Which evidence would let us assign a named sample to a working?',
  'id','Z',r=>r.area,r=>r.area+' · '+r.title,r=>heading(r.title)+'<nav>'+(r.area==='Bukuka'?link(repo+'Bukuka-trace.csv','Pit 18 evidence')+' '+nav('archive',r.id==='Z'?'S':'Z','Other archive lead'):
   nav('africa','AFR-ZMB018','Kagem Mine')+nav('fluids','R5','Read the spectra')+nav('populations','E1T','Check the 2004 study')+nav('archive',r.id==='T'?'V':'T','Compare temperature estimates'))+'</nav>')
}
