// Historical comparison only. No trial coordinate is sent to the mine layer.
function azzerView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['reviews'],d=data.azzer
 const menus={reviews:'Longitude tests',comparisons:'Nearby names',events:'Pit history',farms:'Land records',diamonds:'Diamond mines',output:'2004 production',deposits:'Deposits',gas:'Raman pairs',leach:'Brine ratios',ions:'Ions & metals',thermal:'Aït Abdellah',inland:'Central Asia & Africa',growth:'Growth order',archive:'Read the sources'}
 const nav=(t,k,label)=>go('azzer/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=t=>'<h4>'+esc(t)+'</h4>'
 const distance=v=>v===undefined?'':Number(v)===0?'0 m':Number(v).toLocaleString('en-US',{maximumFractionDigits:2})+' m'
 const src=r=>r.source?link(r.source,r.locator||'Source geometry'):''
 const source=k=>link(repo+'Azzer-'+k+'.csv','Download '+k)
 const land=arr=>arr.map(x=>nav('farms',x.id,x.name+' '+x.number+' · '+x.oid)).join('')
 const loc=(p,label='Test historical position')=>p?nav('reviews',p,label):''
 function show(intro,rows,initial,group,label,detail){
  const menu=Object.keys(menus),test=tab==='reviews'
  $('shBody').innerHTML='<h3>Africa · names and coordinates</h3><nav>'+menu.slice(0,7).map(t=>nav(t)).join('')+'</nav><h3>Bou Azzer &amp; related studies</h3><nav>'+menu.slice(7).map(t=>nav(t)).join('')+'</nav><p>'+intro+'</p>'+
   '<div id="shFilters">'+query('Search this register')+pick('azGroup','Filter',all('All',rows.map(group)))+
   (test?pick('azScreen','Screen',[['','All'],['original','19 original leads'],['decimal','Decimal only'],['near','Both surfaces favour west'],['missing','Missing coordinates']]):'')+
   (rows[0].country?pick('azCountry','Country or area',all('All',rows.map(q=>q.country))):'')+'</div>'+box+
   '<p>'+[source(tab),...(test?[source('trials'),source('surfaces')]:[]),source('sources'),link(repo+'Azzer.md','Evidence and limits')].join(' · ')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>{
   const s=$('azScreen')?.value,c=$('azCountry')?.value
   return (!s||(s==='original'?r.original:s==='decimal'?r.comparison==='Decimal only':s==='missing'?!r.trial_lon:r.near))&&
    (!c||c===r.country)&&(!$('azGroup').value||$('azGroup').value===group(r))&&index.get(r).includes(q)
  },label,r=>detail(r)+warn(r.note)+'<p>'+src(r)+(r.site?' · '+link('#mine/'+r.site,'Existing survey point · '+r.site):'')+'</p>'+
    '<p>'+link('#registers/azzer/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 function ribbon(r){
  const a=d.trials[r.id],m=d.surfaces[r.id]
  if(!a)return warn('No complete decimal pair. No test coordinate created.')
  const read=([id,v])=>id?id+' · '+distance(v):'None ≤10 km'
  const track=(v,y,name)=>'<text x="4" y="'+(y+4)+'">'+name+'</text>'+v.map(([id,x],i)=>{
   const pos=52+31*i
   return '<circle data-hit="'+(id?'1':'0')+'" cx="'+pos+'" cy="'+y+'" r="'+(id?Math.max(3,9-Number(x)*.00059):2)+'" fill="'+
    (!id?'#748d98':Number(x)===0?'#ffce73':Number(x)<=3000?'#82e4d4':'#b4c1c9')+'"><title>'+esc(read([id,x]))+'</title></circle>'
  }).join('')
  return '<svg id="azPlot" role="img" aria-label="Distance to nearest mining surface at nine trial longitudes. Larger circles mean closer." viewBox="0 0 324 103" style="width:100%;display:block;background:#0c2530;margin:6px auto;max-width:460px" font-size="10" fill="#e8f3f0">'+
   '<rect x="100" y="8" width="28" height="88" fill="#66ccb922"/><rect x="162" y="8" width="28" height="88" fill="#ffcf7433"/>'+
   '<text x="114" y="19" text-anchor="middle">West</text><text x="176" y="19" text-anchor="middle">Filed</text>'+
   track(a,38,'TW')+track(m,62,'M2')+a.map((_,i)=>'<text x="'+(52+31*i)+'" y="86" text-anchor="middle">'+((i-4)/2)+'°</text>').join('')+'</svg>'+
   '<small>Longitude shift · larger is closer. Gold indicates zero distance at the displayed precision, teal within 3 km and grey within 10 km. Tiny dim dots have no hit within 10 km.</small>'+
   grid([['TW filed',read(a[4])],['TW west',read(a[2])],['M2 filed',read(m[4])],['M2 west',read(m[2])]])+
   '<small>TW · '+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner v2')+' · CC BY 4.0. M2 · '+link('https://doi.org/10.1594/PANGAEA.942325','Maus et al. v2')+' · distance analysis under '+link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')+'. No polygon identifies an operator.</small>'
 }
 if(tab==='reviews'){
  const historic=new Map(data.kafubu.earlier.map(r=>[r.position,r]))
  const rows=d.reviews.map(r=>({...historic.get(r.position),...r,id:r.position}))
  show('504 historical rows. We held latitude fixed and tested nine longitudes. The 19 original leads came from similar names. A second screen found 29 additional decimal-only leads. No trial has been substituted for the original.',
   rows,'1073',r=>r.focus,r=>r.id+' · '+r.name,r=>{
    const c=data.kafubu.africa.find(x=>x.ref===r.candidate)
    return title(r.name+' · '+r.country)+warn(r.focus)+grid([['Sheet1 row',r.record],['Product',r.commodity],['Company',r.company],['Filed lat, lon',r.lat_decimal+', '+r.lon_decimal],['Test longitude',r.trial_lon&&r.trial_lon+'°'],['Coordinate test',r.comparison],['Later name',c?.name],['Later product',c?.commodity],['Filed → later',distance(r.original_to_ref_m)],['West → later',distance(r.trial_to_ref_m)],['West → Cole survey',distance(r.trial_to_cole_m)],['West → deposits',r.trial_to_deposit]])+
     ribbon(r)+'<nav>'+go('kafubu/earlier/'+r.id,'Original row')+(c?go('kafubu/africa/'+c.ref,c.ref):'')+
     (r.original||r.near?nav('comparisons',r.id,'Nearby names'):'')+
     land(d.farms.filter(q=>q.position===r.id))+
     d.diamonds.filter(q=>q.position===r.id).map(q=>nav('diamonds',q.id,'D7 · '+q.name)).join('')+
     (r.deposit||'').split(' | ').filter(Boolean).map(k=>nav('deposits',k,k)).join('')+
     (r.id==='743'?nav('archive','S','Check mine report'):r.id==='1082'?nav('archive','F','Premier name'):r.id==='794'?nav('gas','R1','District evidence'):'')+'</nav>'
   })
 }
 if(tab==='comparisons')show('50 historical rows selected by name or by two surface inventories. Distances are to survey coordinates. The closest mapped reference in the same country and the closest deposit in any country are independent searches. The selected comparison tests a name or commodity even if its location is disputed.',
  d.comparisons,'338',r=>r.reference_status||'No selected comparison',r=>r.id+' · '+r.name,r=>{
    const find=k=>data.kafubu.africa.find(q=>q.ref===k)
    const n=find(r.nearest),c=find(r.reference),t=d.deposits.find(x=>x.id===r.deposit_ref)
    const see=k=>go('kafubu/africa/'+k,k)
    return title(r.name+' · '+r.country)+grid([['Latitude',r.lat],['Filed longitude',r.filed_lon],['West test',r.trial_lon],
        ['Nearest at west',n.name+' · '+n.commodity],['Distance to nearest',distance(r.nearest_m)],
        ['Nearest deposit',t.name+' · '+t.country],['Products',t.products],['West → deposit',distance(r.deposit_m)],
        ['Selected comparison',c?.name],['Company',c?.company],['Commodities',c?.commodity],['Status',r.reference_status],
        ['Filed → comparison',distance(r.filed_to_ref_m)],['West → comparison',distance(r.west_to_ref_m)]])+
     '<nav>'+loc(r.id)+see(n.ref)+(c&&n!==c?see(c.ref):'')+nav('deposits',t.id,t.id)+
     (r.id==='338'?nav('events','L15','Lefa plan')+nav('deposits','T151-23','Lero deposit'):
      r.id==='1038'?nav('events','E5','Leeuwpan plan')+go('veld/operations/ZAC-636','ZAC-636'):
      r.id==='1173'?nav('farms','F87948','Kroondal 304')+go('veld/directory/13204','Mine 13204'): '')+'</nav>'
  })
 if(tab==='events')show('Lefa and Leeuwpan. The reports distinguish individual cuts, extensions and later returns to older workings. A date describes the cited event. No pit location has been inferred from the parent mine.',
  d.events,'L15',r=>r.operation,r=>r.date+' · '+r.name,r=>title(r.name)+grid([['Operation',r.operation],['Commodity',r.commodity],['Date',r.date]])+
   '<nav>'+nav('comparisons',r.position,'Compare positions')+loc(r.position)+'</nav>')
 if(tab==='farms')show('South Africa · 39 cadastral features. Distances are to the parent farm boundary or zero for points on or inside it. A shared key can cover several pieces. A farm can contain other workings.',
  d.farms,'F23955',r=>r.region,r=>r.name+' · '+r.oid,r=>title(r.name+' '+r.number)+grid([['OBJECTID',r.oid],['Parcel key',r.parcel],['District',r.region],['Province',r.province],['Area',r.area_km2+' km²'],['Comparison',r.ref],['D1 description',r.linked],['As filed',distance(r.reported_m)],['West trial',distance(r.west_m)],['Cole survey',distance(r.survey_m)]])+
   '<nav>'+loc(r.position)+(r.ref.startsWith('D')?nav('diamonds',r.ref,'Directory'):r.linked?go('veld/directory/'+r.ref,'D1 entry'):'')+land(d.farms.filter(q=>q.parcel===r.parcel&&q.id!==r.id))+'</nav>')
 if(tab==='diamonds')show('South Africa · 37 numbered entries from the 2005 diamond directory. Facilities, concession groups and marine operations can overlap. Current status is unknown from this edition.',
  d.diamonds,'D4',r=>r.scope,r=>r.id+' · '+r.name,r=>title(r.name)+grid([['Directory',r.id],['Material',r.commodity],['Section',r.scope],['Location cue',r.place]])+
   '<nav>'+loc(r.position)+land(d.farms.filter(q=>q.ref===r.id))+d.output.filter(q=>q.entry===r.id).map(q=>nav('output',q.id,'Production in 2004')).join('')+'</nav>')
 if(tab==='output')show('Table 3 · seven De Beers reporting lines for 2004. Plant feed is in thousands of tonnes. Yield uses recovered carats per 100 tonnes of feed.',
  d.output,'P1',r=>r.origin,r=>r.name,r=>title(r.name)+grid([['Source',r.origin],['Ore treated (kt)',r.treated_kt],['Recovered (ct)',r.recovered_ct],['ct per 100 t',r.ct_per_100t],['Recalculated',r.recalculated]])+
   '<nav>'+(r.entry?nav('diamonds',r.entry,'Directory'):'')+nav('archive','R','Compare totals')+'</nav>')
 if(tab==='deposits')show('Taylor et al. · 1,084 deposit descriptions across Africa and the Middle East. Original names and coordinates include location conflicts. The compilation draws on MRDS and other sources. These are reference rows only.',
  d.deposits,'T162-12',r=>r.kind,r=>r.country+' · '+r.name,r=>title(r.name)+grid([['Country',r.country],['Source lat, lon',r.lat+', '+r.lon],['Commodity list',r.products],['Deposit type',r.kind],['PDF top (pt)',r.y_pt]])+
   '<nav>'+nav('archive','D','Compilation history')+d.reviews.filter(q=>q.deposit?.split(' | ').includes(r.id)).map(q=>loc(q.position,'2006 row ID '+q.position)).join('')+'</nav>')
 function gases(current){
  return '<p>CH₄ in teal · N₂ in gold · mol% of the reported pair</p><svg id="azGas" role="img" aria-label="Methane fraction in all fifteen inclusions. The first five have 43 to 65 mole percent, the last ten have 82 to 100." style="width:100%;max-width:440px;background:#0b2430" viewBox="0 0 300 268" fill="#e6f3ed" font-size="10">'+
   d.gas.map((x,i)=>{
    const y=i*17+4+(i>=5?4:0)
    return '<g transform="translate(0 '+y+')" data-pair="'+x.id+'">'+(x.id===current.id?'<rect width="300" height="16" fill="#ffffff30"/>':'')+
     '<text x="6" y="12">'+x.id+'</text><rect x="34" y="3" width="200" height="10" fill="#f8c774"/>'+
     '<rect x="34" y="3" width="'+(2*Number(x.CH4_mol_pct))+'" height="10" fill="#65cfbf"/><text x="244" y="12">'+esc(x.CH4_mol_pct+' / '+x.N2_mol_pct)+'</text></g>'
   }).join('')+'</svg><small>Rows 1–5 · Co–As. Rows 6–15 · Ag–Hg. Selection highlighted. The plotted fractions do not measure gas abundance in the whole fluid.</small>'
 }
 if(tab==='gas')show('Bou Azzer silver zone. Fifteen gas pairs from individual inclusions. Their negative homogenization temperatures refer to gas-rich phases. Do not use these temperatures for ore deposition.',
  d.gas,'R1',r=>r.stage,r=>r.id+' · '+r.sample+' · '+r.inclusion,r=>title(r.sample+' · inclusion '+r.inclusion)+grid([['Ore stage',r.stage],['Fluid type',r.kind],['CH₄ (mol%)',r.CH4_mol_pct],['N₂ (mol%)',r.N2_mol_pct],['Th (°C)',r.th_C],['Mode',r.mode],['Protocol',r.method]])+gases(r)+
   '<nav>'+nav('archive','M','Methods')+nav('growth','G5','Silver in cavities')+loc('794','Regional comparison')+'</nav>')
 if(tab==='leach')show('Bou Azzer · three pooled crush-leach samples. Recalculated ratios use the displayed concentrations. The rounding test allows half of the final digit in each printed value. Two checks fall outside that interval.',
  d.leach,'L1-12',r=>r.comparison||(r.numeric?'Concentration':'No number'),r=>r.id+' · '+r.sample+' · '+r.field,r=>{
   const [a,b]=r.field.split('/'),cells=d.leach.filter(x=>x.sample===r.sample)
   const terms=b?[a,b].map(k=>cells.find(x=>x.field===k)):[]
   return title(r.field+' · '+r.sample)+warn(r.comparison)+grid([['Host',r.host],['Printed',r.reported],['Basis',r.unit],['Inputs',b?terms.map(x=>x.field+' '+x.reported).join(' ÷ '):''],['Recalculated',r.recalculated],['Protocol',r.method]])+
    '<nav>'+terms.map(x=>nav('leach',x.id,'Read '+x.field)).join('')+nav('archive','H','Halogen discrepancy')+'</nav>'
  })
 if(tab==='ions')show('Central Bou Azzer and district studies. A water extract, salt residue, laser result and cryometric estimate each describe a different sample or measurement basis. An upper bound is not a concentration measured in every inclusion.',
  d.ions,'I2-1',r=>r.series,r=>r.series+' · '+r.component+' · '+r.reported,r=>title(r.component)+grid([['Reported',r.reported],['Unit',r.unit],['Host',r.host],['Methods',r.method]])+
   '<nav>'+nav('archive','P','Calibration')+nav('archive','X','Earlier account')+'</nav>')
 if(tab==='thermal')show('Five Aït Abdellah quartz groups. The reported counts total 118. Read the temperature and count lists in order. Missing ice melting values are left blank.',
  d.thermal,'H5',r=>r.kind,r=>r.sample+' · '+r.kind+' · '+r.phase,r=>title(r.sample+' · '+r.host)+grid([['Setting',r.setting],['Type',r.kind],['Phases',r.phase],['Th (°C)',r.th_C],['Counts',r.N],['Ice melting (°C)',r.tm_ice_C],['wt% NaCl eq.',r.wt_pct_NaCl_eq],['Method',r.method]])+
   '<nav>'+nav('archive','A','Gas evidence')+'</nav>')
 if(tab==='inland')show('Lebedev et al. 2019 · paired observations and table alignment limits. Endpoints stay in source order. Reported temperatures are homogenization temperatures.',
  d.inland,'B5',r=>r.host,r=>r.id+' · '+r.area,r=>title(r.area)+grid([['Host',r.host],['Th (°C)',r.temperature_C],['Salt',r.salt&&r.salt+' '+r.unit],['Components',r.chemistry],['Basis',r.method]])+
   '<nav>'+nav('archive','T','Table limits')+'</nav>')
 if(tab==='growth')show('Compare the silver zone with the wider district. These relations come from two studies with separate stage names. Read the enclosure and filling evidence before assigning an age.',
  d.growth,'G5',r=>r.area,r=>r.id+' · '+r.earlier+' → '+r.later,r=>title(r.mode)+grid([['Scope',r.area],['Earlier',r.earlier],['Later',r.later]])+
   '<nav>'+(r.file==='brine.pdf'?nav('gas','R6','Ag–Hg gases'):nav('ions','I2-1','District chemistry'))+'</nav>')
 if(tab==='archive')show('Source limitations and calculations to revisit.',d.archive,'H',r=>r.area,r=>r.title,r=>title(r.title))
}
