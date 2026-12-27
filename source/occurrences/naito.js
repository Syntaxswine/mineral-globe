// The archive uses a symbol, a reporting unit and an inclusion as distinct evidence units.
function naitoView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['catalogue'],d=data.naito
 const tabs={catalogue:'Symbols',editions:'Edition changes',sheets:'Map bounds',facilities:'Yearbook',
  khajuu:'Ore bodies',vertices:'Licence corners',raman:'Methane',fluids:'Fluid evidence',growth:'Vein history'}
 const get=(t,k)=>d[t].find(r=>r.id===k)
 const nav=(t,k,l)=>go('naito/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const parts=s=>s?s.split(' | '):[]
 const by=k=>r=>r[k]||'Unclassified'
 const cat=k=>nav('catalogue',k,get('catalogue',k).name)
 const point=k=>k&&go('map/'+k,'Map · '+k)
 const ll=r=>r.lon&&r.lon+', '+r.lat
 const other=(t,f,label)=>d[t].filter(f).map(v=>nav(t,v.id,label?label(v):v.id))
 const codes=s=>parts(s).map(k=>data.anas.licences.some(r=>r.id===k)?go('anas/licences/'+k,k):'')
 const cross=locality=>join(locality==='Hishikari'?cat('J10450'):'',locality==='Saganoseki'?nav('raman','Saga03b','Raman table'):'',
   ...other(tab==='growth'?'fluids':'growth',v=>v.locality===locality,v=>v.id+' · '+(v.measure||v.kind)))
 function view(initial,intro,group,label,detail){
  const rows=d[tab],keys=Object.keys(tabs)
  const band=(s,a,b)=>'<h3>'+s+'</h3>'+join(...keys.slice(a,b).map(t=>nav(t)))
  $('shBody').innerHTML=band('Japan · read the original sheet',0,4)+band('Khajuu Ulaan · Mongolia',4,6)+band('Japanese veins and inclusions',6)+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search names, materials or IDs')+pick('naGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+link(repo+'Naito-'+tab+'.csv','Register')+' · '+link(repo+'Naito-sources.csv','Sources and hashes')+' · '+link(repo+'Naito.md','How to verify')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('naGroup').value||group(r)===$('naGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+note(r.note)+(r.source?'<p>'+link(r.source,r.locator||'Open original source')+'</p>':'')+
     '<p>'+link('#registers/naito/'+tab+'/'+r.id,'Link to this record')+'</p>',get(tab,id||initial))
 }
 const key=r=>r.id+' · '+r.name
 const hishi=()=>join(go('gravel/fluids/H1','Gold in inclusions'),nav('growth','G1','Follow vein growth'),nav('fluids','H1','Check extracted water'))
 if(tab==='catalogue')return view('J10450','GSJ, AIST · Naito 2017, updated through 2025. Of 12,981 map symbols, 10,411 carry mining evidence and pass the placement checks. Multiple scales can show the same mine.',by('decision'),key,r=>{
   const e=get('editions','E'+r.original)
   return title(key(r))+note(r.decision==='Mapped'?r.history:'Off map · '+r.decision)+
    grid([['Printed name',r.printed||'None · sheet and ID shown'],['Material',r.material],['Original',r.native],['Symbol',r.symbol],
     ['Legend',r.legend],['History code',r.work_status+' · '+r.history],['Sheet',r.sheet],['Edition year',r.year],
     ['Scale','1:'+Number(r.scale).toLocaleString('en-US')],['Symbol width','≈ '+r.width_m+' m'],['Lon, lat',ll(r)],
     ['Area',[r.region,r.prefecture,r.town,r.ward].filter(Boolean).join(' ')],['MLIT · 2025',r.unit],['Corrected',r.correction],['File',r.locator]])+
    note(r.work_status==='1'?'Mining evidence comes from another scale. The cited symbol alone does not establish it.':'')+
    (r.original==='2622'?note('The new coordinate misses its sheet. Inspect the older Cu symbol and nearby J2631.')+join(cat('J2631')):'')+
    join(point(r.site),nav('editions',e.id,e.decision+' · compare editions'),link(r.map_uri,'GSJ sheet'),
     ...other('facilities',v=>v.reference===r.id||parts(v.other).includes(r.id),v=>'Yearbook review · '+v.id))+
    (['10450','11818'].includes(r.original)?hishi():'')+
    (['5206','11503'].includes(r.original)?join(go('gravel/growth/T1','Follow No. 7 vein at Takatori')):'')+
    join(...data.gravel.positions.filter(v=>v.comparison===r.id).map(v=>go('gravel/positions/'+v.id,v.id+' · '+v.decision)))
 })
 if(tab==='editions')return view('E2622','Compare IDs in the 2015 and revised editions. A changed coordinate is an editorial difference. It cannot show movement of a mine. Bounds checked for 17 sheets.',by('decision'),r=>r.id+' · '+r.decision,r=>{
  const a=get('catalogue',r.later)
  return title(r.id+' · '+r.decision)+grid([['2015 · lon, lat',ll(r)],['Later · lon, lat',a&&ll(a)],['Distance',r.metres&&r.metres+' m'],
    ['Earlier name',r.name],['Earlier sheet',r.sheet],['Year',r.year],['Material',r.material],['Legend',r.legend],['Changed fields',r.changed],
    ['Earlier vs sheet',r.prior],['Later vs sheet',r.current],['Row',r.locator],['Image check',r.edition],['From upper left',r.pixel]])+
    join(a&&cat(r.later),r.bounds&&nav('sheets',r.bounds,'Sheet bounds'),r.tile&&link(r.tile,'View original tile'),r.west&&link(r.west,'Tile to west'),r.id==='E2622'?cat('J2631'):'')
 })
 if(tab==='sheets')return view('S2014','The GSJ tile rectangle screens obvious mismatches. A point inside it can still represent the wrong feature. Follow a sample ID to the original map.',r=>r.outside?'Later exception':'Later positions inside',key,r=>
   title(r.name)+grid([['Sheet',r.sheet],['West, south',r.west+', '+r.south],['East, north',r.east+', '+r.north],['Later rows',r.count],
    ['Outside now',r.outside||'None'],['Outside earlier',d.editions.filter(v=>v.bounds===r.id&&v.prior==='Outside').length]])+
   join(link(r.map_uri,'GSJ sheet'),nav('editions','E'+r.id.slice(1),'Inspect selected example')))
 if(tab==='facilities')return view('JPN0066','Eleven historical reference points for 45 Yearbook facilities. Directory addresses can refer to offices. Other markers remain separate.',by('decision'),key,r=>
   title(key(r))+note(r.decision)+grid([['USGS',r.entries],['Material',r.material],['Place',r.place],['Operator',r.operator],['Directory',r.listing],['Listed company',r.company],
    ['Other markers',r.other],['Distances (m)',r.offsets_m]])+join(point(r.site),r.reference&&cat(r.reference),...parts(r.other).map(cat),
    r.witness&&link(r.witness,'Local check'))+(r.id==='JPN0066'?hishi():''))
 if(tab==='khajuu')return view('K783','A fluorspar field across multiple licences. Follow body 3 through the index and both licence polygons. Project output stays at project level.',by('kind'),r=>r.id+' · '+r.kind+' · '+r.date,r=>
   title('Khajuu Ulaan · '+r.kind)+grid([['Year or date',r.date],['Ore body',r.body],['Record',r.number],['Scope',r.scope],['Fund',r.fund],['Codes',r.codes],['Passage',r.value]])+
    join(...codes(r.codes),r.planning&&go('eruu/planning/'+r.planning,'Planning record'),...parts(r.entries).map(k=>go('eruu/archive/'+k,'Archive · '+k)),
     ...other('vertices',v=>v.corner==='1'&&parts(r.codes).includes(v.code),v=>v.year+' · '+v.code),
     ...other('khajuu',v=>v.id!==r.id&&v.body&&parts(v.codes).some(k=>parts(r.codes).includes(k))&&v.planning,v=>'Compare · '+v.id+' · '+v.body)))
 if(tab==='vertices')return view('V7397-3389-1','A 64 m offset repeats for three of the four titles. The cause is unresolved. Distances compare the printed corner to the nearest cadastral vertex at face value.',by('code'),r=>r.year+' · '+r.code+' · '+r.corner,r=>
   title(r.code+' · '+r.year)+grid([['Corner',r.corner],['Printed',r.printed],['Decimal',ll(r)],['Cadastre','FID '+r.fid+' · vertex '+r.vertex],['Lon, lat',r.east+', '+r.north],
    ['Offset',r.metres+' m']])+join(...codes(r.code),...other('khajuu',v=>v.planning&&parts(v.codes).includes(r.code)),...other('vertices',v=>v.code===r.code&&v.id!==r.id,v=>v.year+' · '+v.corner)))
 function plot(r){
  const body=d.raman.map((v,i)=>{
   const x=p=>90+(Number(p)-2.5)*124,y=20+24*i,c=v===r?'#ffd383':'#89dccc'
   return '<a href="#registers/naito/raman/'+v.id+'"><title>'+v.id+' · '+v.published_MPa+' MPa</title><text x="6" y="'+(y+5)+'" font-size="13" fill="'+c+'">'+v.id+'</text>'+
    '<path d="M90 '+y+' H'+x(v.published_MPa)+'" stroke="#3d5f70" stroke-width="2"/><circle cx="'+x(v.published_MPa)+'" cy="'+y+'" fill="'+c+'" r="5"/>'+
    '<path d="M'+x(v.replay_MPa)+' '+(y-8)+'v16" stroke="white" stroke-width="1.4"/></a>'
  }).join('')
  return '<svg id="naPressure" style="display:block;width:100%;max-width:500px;height:auto;max-height:none;pointer-events:auto;stroke:none;background:#102631;border-radius:8px" viewBox="0 0 445 272" xmlns="http://www.w3.org/2000/svg">'+body+
   '<text x="90" y="263" font-size="12" fill="#dfe9ee">2.5 MPa</text><text x="386" y="263" font-size="12" fill="#dfe9ee">5.3 MPa</text></svg>'
 }
 if(tab==='raman')return view('Saga03b','Saganoseki · isolated bubbles in quartz. Select a dot to compare the published pressure with the white tick calculated from the printed shift. These are internal pressures at 22 °C.',by('host'),r=>r.id+' · '+r.published_MPa+' MPa',r=>
   title(r.id+' · CH₄')+plot(r)+grid([['Method',r.method],['Peak',r.peak_cm1+' cm⁻¹'],['Shift from 2916.22',r.shift_cm1+' cm⁻¹'],['Published',r.published_MPa+' MPa'],['Replay',r.replay_MPa+' MPa'],['Difference',r.residual_MPa+' MPa'],['Shift rounding',r.lower_MPa+' to '+r.upper_MPa+' MPa']])+
    note('The range varies the printed shift by ±0.005 cm⁻¹. It is not analytical uncertainty.')+join(nav('fluids','S6','Trapping pressure'),nav('fluids','S15','Model bubble'),nav('fluids','S2','Salinity')))
 if(tab==='fluids')return view('AS6','Population ranges, individual spectra, model outputs and bulk extracts answer different questions. No inclusion was paired to an unreported salinity.',by('kind'),r=>r.id+' · '+r.locality+' · '+r.measure,r=>
   title(r.locality+' · '+r.sample)+note(r.kind)+grid([['Host',r.host],['Scope',r.scope],['Method',r.method],['Field',r.measure],
    ['Reported',[r.low,r.high].filter(Boolean).join(' to ')+(r.unit?' '+r.unit:'')]])+cross(r.locality))
 if(tab==='growth')return view('G1','Follow a growth interpretation back to the vein description. Pairs without an established order remain unordered.',by('kind'),r=>r.locality+' · '+r.sample,r=>{
   const ordered=r.kind!=='Order unresolved'
   return title(r.locality+' · '+r.sample)+note(r.kind)+grid([[ordered?'Earlier':'A',r.first],[ordered?'Later':'B',r.second]])+cross(r.locality)
 })
}
