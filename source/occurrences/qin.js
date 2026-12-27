// A reference may identify a deposit. It never assigns a sample to an individual working.
function qinView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['facilities'],d=data.qin
 const menus={facilities:'Compare editions',positions:'GIS positions',boundaries:'Boundary checks',evidence:'Owners & reports',output:'Annual output',projects:'Asia & Pacific projects',analyses:'Individual inclusions',checks:'Ratio checks',limits:'Salinity ranges',thermal:'Heating & freezing',growth:'Growth order',galleries:'Underground samples',cells:'Table cells',archive:'Source notes'}
 const nav=(t,k,label)=>go('qin/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const get=(t,k)=>d[t].find(v=>v.id===k)
 const units=r=>[r.deposit,r.host,r.generation].join(' · ')
 const pos=r=>[r.lat,r.lon].join(', ')
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=t=>'<h4>'+esc(t)+'</h4>'
 const source=k=>link(repo+'Qin-'+k+'.csv','Download '+k)
 const cta=(t,k,l)=>k?nav(t,k,l):''
 const point=k=>k?go('map/'+k,'Globe · '+k):''
 const geo=r=>grid([['Province',r.adm1||'No match'],['ADM2',r.adm2||'No match'],['ADM3',r.adm3||'No match']])
 const credit=link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · Lee Beryman · '+link('https://www.geoboundaries.org/','geoBoundaries')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL')
 const tag=r=>r.id+' · '+r.name
 const label=r=>r.id+' · '+units(r)
 const pit=()=>nav('facilities','CHN0909','Piaotang · compare two listings')
 const context=r=>r.deposit==='Piaotang'?'<nav>'+pit()+nav('galleries','PT17-7','PT17 samples')+'</nav>':''
 const area=k=>get('boundaries',k)?geo(get('boundaries',k))+nav('boundaries',k,'Check boundary editions')+'<p>'+credit+'</p>':''
 const group=r=>r.decision
 const output=k=>d.output.filter(r=>r.compare.split(' ').includes(k)).map(r=>nav('output',r.id,r.operation+' · 2024')).join('')
 function show(intro,initial,filter,label,detail){
  const rows=d[tab],menu=Object.keys(menus)
  $('shBody').innerHTML='<h3>China · from inventory to mine</h3><nav>'+menu.slice(0,6).map(t=>nav(t)).join('')+'</nav><h3>Jiangxi · what the inclusions contain</h3><nav>'+menu.slice(6).map(t=>nav(t)).join('')+'</nav><p>'+intro+'</p>'+
   '<div id="shFilters">'+query('Search this register')+pick('qnGroup','Filter',all('All',rows.map(filter)))+'</div>'+box+
   '<p>'+[source(tab),source('sources'),link(repo+'Qin.md','Methods and limits')].join(' · ')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('qnGroup').value||$('qnGroup').value===filter(r))&&index.get(r).includes(q),label,
    r=>detail(r)+warn(r.note)+'<p>'+link(r.source,r.locator||'Source')+'</p><p>'+link('#registers/qin/'+tab+'/'+r.id,'Link to this record')+'</p>',get(tab,id||initial))
 }
 function compare(k){
  const r=get('positions',k+'-1')
  return nav('positions',r.id,k+' · '+r.name)
 }
 if(tab==='facilities')return show('349 Chinese Yearbook IDs. 59 have a geographic reference. The other 290 remain unplaced. A matching number across editions carries no weight.','CHN0909',group,tag,r=>
  title(r.name+' · '+r.id)+warn(r.decision)+grid([['Operator',r.operator],['Location',r.place],['Reported',r.commodity],['Status',r.status],['Same code in older GIS',r.same_code]])+
  '<nav>'+point(r.site)+r.entries.split(' ').map(k=>nav('evidence',k,k)).join('')+output(r.id)+'</nav>'+
  (r.id==='CHN0909'?warn('Two listings named Piaotang Mine. Only the tungsten entry agrees with Dayu in its place text. Both points fall within Dayu. No sample coordinate is assigned.')+nav('analyses','L57','Inspect fluorite L57')+compare('CHN0866'):'')+
  Object.entries(JSON.parse(r.hits)).map(([k,s])=>'<article>'+title(k===r.compare?'Reviewed comparison':'Search lead')+compare(k)+grid([['Signals',s.join(', ')],['GIS locality',get('positions',k+'-1').place]])+'</article>').join(''))
 if(tab==='positions')return show('600 coordinates from 811 commodity rows. Six facility IDs have two positions within one satellite outline. Inspect the separation before interpreting a marker.','CHN0941-2',group,tag,r=>
  title(r.name+' · '+r.uid)+warn(r.decision)+grid([['Operator',r.operator],['Products',r.commodity],['USGS place',r.place],['Status',r.status],['Latitude, longitude',pos(r)],['Accuracy flag',r.accuracy],['GIS rows',r.entries],['Initial decision',r.prior],['Metres from first',r.from_first_m],['TW outlines',r.footprints],['Shared TW outline',r.common]])+
  '<nav>'+point(r.site)+d.positions.filter(x=>x.uid===r.uid&&x!==r).map(x=>nav('positions',x.id,'Compare '+x.id)).join('')+
  d.facilities.filter(f=>JSON.parse(f.hits)[r.uid]).map(f=>nav('facilities',f.id,tag(f))).join('')+'</nav>'+area(r.id)+
  (r.uid==='CHN0866'?pit():'')+link(repo+'Baksan-features.csv','Original entries'))
 if(tab==='boundaries')return show('Three separate point-in-polygon tests. Each tuple preserves the name, shape ID and feature ordinal. Names, dates and administrative levels differ. '+credit,'CHN0867-1',r=>r.adm1||'No match',r=>r.id+' · '+(r.adm3||'Unassigned'),r=>
  title(r.id+' · '+pos(r))+geo(r)+grid([['2019 ADM1',r.hits1],['2017 ADM2',r.hits2],['2017 ADM3',r.hits3]])+nav(get('positions',r.id)?'positions':'projects',r.id,'Return to source position'))
 if(tab==='evidence')return show('391 Yearbook entries retain owners and capacities. Potentially signed references have fingerprints in place of URLs. Shared capacities must not be added. An unverified citation can require a subscription.','FAC-CHN0909-01',r=>r.commodity,tag,r=>
  title(r.entry+' · '+r.name)+grid([['Commodity',r.commodity],['Annual capacity',r.capacity],['Unit',r.unit],['Capacity code',r.code],['Shared with',r.shared],['Notes',r.notes],...JSON.parse(r.owners).map(([k,v])=>[k,v==='-999'?'Unspecified':v]),['Company note',r.company],['CSV record with header',r.record],['Reference 1',r.ref1],['Reference 2',r.ref2]])+nav('facilities',r.facility,'Review '+r.facility))
 if(tab==='output')return show('Jiangxi Copper reports 199,700 tonnes of copper in concentrates across these five lines in 2024. Counts are by operation. One operation can appear under several commodities.','J2',r=>r.operation,r=>r.operation,r=>
  title(r.operation)+grid([['Reported unit',r.unit],['Design',r.design],['Production',r.volume],['Contained copper',Number(r.tonnes).toLocaleString('en-US')+' t'],['Reported use',r.reported_pct+'%'],['Calculated from rounded values',r.recomputed_pct+'%']])+r.compare.split(' ').map(k=>nav('facilities',k,k)).join(''))
 if(tab==='projects')return show('1,555 USGS records screened. The 195 project markers include inactive and feasibility listings. Status applies to the cited edition. Check the original source field by fingerprint for withheld URLs. Exploration files and seven country checks remain searchable without a marker.','NZd02',group,r=>r.country+' · '+tag(r),r=>
  title(tag(r))+warn(r.decision)+grid([['Country',r.country],['Area',r.division],['Location',r.place],['Description',r.description],['Status',r.status],['Year field',r.year_field],['Commodities',r.minerals],['Product',r.form],['Operator',r.operator],['Owners',r.owners],['Latitude, longitude',pos(r)],['Country screen',r.point_iso],['Location flag',r.accuracy],['Layer',r.layer],['Object ID',r.oid],['Alternate name',r.alternate]])+point(r.site)+area(r.id)+
  (r.iso==='BT'&&r.site?go('paro/comparisons/'+r.id,'Compare Bhutan survey centres'):'')+
  (r.id==='NZd02'?warn('167.12 m inside permit 51326 in both editions. NZQ-M1759 is 286.53 m away. Identity remains open.')+link(repo+'Waikato-inside.csv','Permit checks')+' · '+link(repo+'QMAP-neighbours.csv','Neighbours'):'')+
  grid([...Object.entries(JSON.parse(r.references)),['Source note',r.memo_source]]))
 const members=(t,k)=>d[t].filter(c=>c.analysis===k)
 const lines=r=>d.analyses.filter(x=>units(x)===units(r))
 const jump=(a,l)=>nav('analyses',a.id,l||a.id+' · '+a.salinity+'%')
 function chart(r,selected){
  const x=v=>24+24*Number(v)
  const points=lines(r),bottom=42+points.length*17
  const outside=v=>+v<+r.thermal_low||+v>+r.thermal_high
  return '<svg id="qnRanges" role="img" aria-label="Table 6 interval with one dot per Table 7 salinity" viewBox="0 0 371 '+(bottom+12)+'" width="100%">'+
   '<rect width="371" height="'+(bottom+12)+'" fill="#101f2c" rx="9"/><rect x="'+x(r.thermal_low)+'" y="26" width="'+(x(r.thermal_high)-x(r.thermal_low))+'" height="'+(bottom-26)+'" fill="#245051"/>'+
   [0,2,4,6,8,10,12].map(t=>'<path d="M'+x(t)+' 26V'+bottom+'" stroke="#a1c9d445"/><text x="'+x(t)+'" y="18" text-anchor="middle" font-size="11" fill="#bfd4e5">'+t+'%</text>').join('')+
   points.map((a,i)=>{
    const y=i*17+40,v=x(a.salinity),color=outside(a.salinity)?'#ffc775':'#8ee7d9'
    return '<g fill="'+color+'"><circle cx="'+v+'" cy="'+y+'" r="4" '+(a.id===selected?'stroke="white" stroke-width="2"':'')+'/><text x="'+(v+8)+'" y="'+(y+4)+'" font-size="11">'+esc(a.id+' · '+a.salinity+(outside(a.salinity)?' *':''))+'</text></g>'
   }).join('')+'</svg><small>wt% NaCl equivalent · shaded range from Table 6. Gold * lies outside. One row per analysis in printed order.</small>'
 }
 function ranges(r,k){
  return title(units(r))+chart(r,k)+grid([['Heating and freezing group',r.thermal_low+' to '+r.thermal_high+'%'],['Laser table',r.laser_min+' to '+r.laser_max+'%'],['Outside',r.outside+' of '+r.lines]])+
   '<nav>'+nav('thermal',r.population,'Open Table 6 · '+r.population)+lines(r).map(a=>jump(a,a.id)).join('')+'</nav>'
 }
 const row=r=>grid(members('cells',r.id).map(c=>[c.field,c.printed+' '+c.unit]))
 if(tab==='analyses')return show('Legros 2017 · Table 7. 61 individual aqueous inclusions, 501 numeric element fields and 475 upper limits. Sodium is calculated with salinity and charge balance. A line number identifies a table row.','L57',units,label,r=>
  title(label(r))+warn(r.salinity+' wt% NaCl equivalent · '+r.detected+' numeric element fields')+
  '<nav>'+members('checks',r.id).map(c=>nav('checks',c.id,c.field+' · '+c.printed)).join('')+nav('archive','A7','Calibration')+nav('cells',r.id+'-1','Table coordinates')+'</nav>'+
  row(r)+ranges(d.limits.find(t=>units(t)===units(r)),r.id)+context(r))
 if(tab==='cells')return show('Columns run from salinity through K/Rb. A less-than sign preserves the printed detection limit. The PDF coordinates are in points from the upper left.','L57-8',r=>r.field,r=>r.analysis+' · '+r.field+' · '+r.printed,r=>
  title(units(r))+grid([['Field',r.field],['Printed',r.printed+' '+r.unit],['Status',r.flag],['Column',r.column],['Column centre',r.x_pt],['Row top',r.top_pt]])+nav('analyses',r.analysis,'Open '+r.analysis))
 if(tab==='checks')return show('Of 107 testable molar labels, 25 fit the mass quotient alone at 10% tolerance. Only 23 do so at all three settings. K/Rb is a mass ratio throughout. A neighbouring match is a clue, never a repair.','L57-KRb',r=>r.test10,r=>r.analysis+' · '+r.field+' · '+r.test10,r=>
  title(units(r)+' · '+r.analysis)+grid([...members('cells',r.analysis).filter(c=>r.field.split('/').includes(c.field)).map(c=>[c.field,c.printed+' ppm']),['Printed '+r.field,r.printed+' · '+r.basis],['Mass quotient',r.mass_ratio||'No point estimate'],['Multiplier',r.multiplier],['On stated basis',r.computed],['5% screen',r.test5],['10% screen',r.test10],['15% screen',r.test15]])+
  '<p>Allow half the last printed place plus the indicated fraction of the computed value. The screen tests arithmetic only.</p>'+nav('analyses',r.analysis,'Open '+r.analysis)+
  title('Adjacent rows · same host and generation')+['previous','next'].map(k=>r[k+'_line']?'<article>'+nav('analyses',r[k+'_line'],r[k+'_line'])+grid([['Mass quotient',r[k+'_mass']||'Unavailable'],['Compared with printed '+r.field,r[k+'_test']]])+'</article>':'').join('')+nav('archive','A7','Check calibration'))
 if(tab==='limits')return show('23 of 61 salinities lie outside the published aqueous range for the same deposit, host and generation. The two tables do not share spot IDs.','S7',r=>r.deposit,label,r=>ranges(r)+context(r))
 if(tab==='thermal')return show('Table 6 keeps aqueous and carbonic populations separate. Values in parentheses are printed modes. See the notes for missing transitions and internal conflicts.','T13',r=>r.deposit,label,r=>
  title(units(r))+grid([['Phases',r.phases],['Estimated fraction',r.visual_pct+'%'],['Habit',r.morphology],['Location',r.arrangement],['Size · μm',r.size_um],['α · %',r.alpha_pct],['N',r.N],['Ice · °C',r.ice_c],['Clathrate · °C',r.clathrate_c],['CO₂ · °C',r.CO2_c],['Total Th · °C',r.total_c],['Salinity · wt% equivalent',r.salinity_wt_pct]])+
  cta('limits',d.limits.find(x=>x.population===r.id)?.id,'Compare laser salinities')+nav('archive','A3','Method'))
 if(tab==='growth')return show('21 relative orders and one coeval observation. Stage and mineral generation are specific to each deposit.','G11',r=>r.deposit,r=>r.id+' · '+r.first,r=>
  title(r.deposit+' · '+r.stage)+warn(r.evidence)+title(r.first+(r.ordered==='yes'?' → ':' + ')+r.second)+
  '<nav>'+d.limits.filter(a=>a.deposit===r.deposit).map(a=>nav('limits',a.id,a.host+' '+a.generation)).join('')+'</nav>'+context(r))
 if(tab==='galleries')return show('Liu et al. 2021 · separate cathodoluminescence survey. These samples have levels, veins and section lines. The 370 images supply no crosswalk to the Legros inclusion rows.','PT17-7',r=>r.level_m,r=>r.id+' · '+r.level_m+' m',r=>
  title(r.id+' · '+r.deposit)+grid([['Level',r.level_m+' m'],['Vein',r.vein],['Section',r.line],['Images',r.images]])+pit())
 if(tab==='archive')return show('Return to the thesis to check preparation, selection, calibration and interpretation.','A7',r=>r.subject,r=>r.subject,r=>title(r.subject)+nav('analyses','L57','Piaotang example'))
}
