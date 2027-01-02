// Source-led reading. Survey entries, mining rights and fluid samples have different identities.
function shieldView(d,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,repo}){
 const url=k=>d.sources.find(q=>q.key===k).url
 const file=(k,label)=>link(repo+'Shield-'+k+'.csv',label)
 const sources=()=>p(link(repo+'Shield.md','How to replay')+' · '+file('sources','Source hashes')+' · '+file('pages','PDF pages'))
 const page=k=>{
  const q=d.pages.find(r=>r.key===k)
  return link(url(q.file)+'#page='+q.page,({M:'Metallic',I:'Industrial',T:'Wang et al. (1999)'})[k[0]]+' · PDF '+q.page)
 }
 const choose=(tab,a,label)=>nav(a.map(r=>to(tab,r.key,label(r))))
 const survey=a=>choose('mods',a,r=>r.key+' · '+r.name)
 const nearby=q=>q.kind==='GeoNames'?to('names',q.record,q.name):q.kind==='Hijaz'?go('hijaz/workings/'+q.record,q.name):go('map/'+q.record,q.name)
 const work=r=>['Mine','Quarry','Abandoned quarry'].includes(r.status)
 const byName=t=>nav(d.near.filter(q=>q.kind==='GeoNames'&&q.record===t.key).map(q=>to('mods',q.pair,q.pair+' · '+q.m+' m')))
 function coverage(code){
  if(code==='SA')return h('Saudi mineral inventory · 2016')+
   grid([['Survey rows','1,949 decimal pairs'],['On Earth','1,946 rows at 1,812 distinct coordinate pairs'],['Off map','3 holds and 6 other listings'],['Printed status','6 mines, 2 quarries, 1 abandoned quarry']])+
   p(anchor('saudimods','Show survey')+' · '+anchor('saudiwork','Show only mine and quarry labels'))+
   p('43 links within 1 km across 41 entries. These include 21 distinct GeoNames records. See '+to('mods','M59-21','a Hijaz comparison')+' or '+to('missing','U6','the missing positions')+'.')+survey(d.mods.filter(work))
  if(code==='TW')return h('Taiwan · mining rights')+p('112 districts, all off map. The register supplies locality text. No new mine coordinates are implied.')+
   p(to('rights','R27','Gold in Yilan')+' · '+to('thermal','T25','Chinkuashih fluid populations')+' · '+to('bulk','B209-H2O','Trapped gases'))
  return ''
 }
 function mods(t){
  const near=d.near.filter(q=>q.pair===t.key)
  const others=d.mods.filter(q=>q!==t&&((t.mods&&q.mods===t.mods)||(+q.lon===+t.lon&&+q.lat===+t.lat)))
  return h(t.name+' · '+t.key)+p(page(t.source)+' · pair '+t.row+' · y '+t.y_pt+' pt')+
   grid([['MODS',t.mods||'No number printed'],['Earlier ID',t.old_id],['Old name',t.alias],['Row material',t.field],['Table subject',t.subject],['Printed status',t.status||'Not extracted here'],['Latitude °N',t.lat],['Longitude °E',t.lon]])+
   (t.hold?warn('Off map · '+t.hold):p(anchor('mine/'+t.site,'Locate on Earth')+' · '+anchor('saudimods','All survey rows')))+
   (t.field?'':p('The subject describes a table. The mineral at this position needs separate confirmation.'))+
   (t.source==='I442'&&+t.row>=3?warn('Historical titanium list. The 2009 MODS notes include iron, tungsten and fluorite classifications.'):'')+
   (t.source==='M466'?p('Centre of a prospect area. Multiple identifiers may share one position.'):'')+
   (+t.clipped?warn(t.clipped+' word boxes in this row extend beyond the PDF page. The archive includes the full text layer.'):'')+
   (t.key==='M59-24'?p(to('archive','H4','Japanese mission · JGM-A-1')):'')+
   (others.length?h('Same number string or coordinates')+survey(others):'')+
   (near.length?h('Within one kilometre')+near.map(q=>p(nearby(q)+' · '+esc(q.record)+' · '+q.m+' m')).join('')+p('Distance alone cannot establish identity.'):'')+
   p('A 2016 listing gives no assurance of present operation. '+to('countries','SA','Saudi coverage')+' · '+file('mods','All rows')+' · '+file('near','Distances'))
 }
 function missing(t){
  return h(t.name)+p(page(t.source)+' · after pair '+t.after)+grid([['MODS',t.mods],['Description',t.material],['Position',t.position]])+
   warn('Off map · '+t.hold)+p(to('mods',t.source+'-'+t.after,'Preceding position')+' · '+file('missing','Six listings'))
 }
 function rights(t){
  return h(t.name+' · '+t.district)+p(esc(t.place))+
   grid([['Licence',t.licence],['Materials',t.original],['English',t.materials],['District · ha',t.district_ha],['Mining land · ha',t.land_ha],['Start',t.start],['End',t.end],['List date',t.date]])+
   (t.flag?warn(t.flag+'. No renewal or lapse inferred.'):'')+
   (t.name.includes('?')?warn('Question mark in source name. Spelling unresolved.'):'')+
   p('No coordinates supplied. Of 112 rights, 101 cover solid minerals and 11 cover oil and gas. 17 printed terms end before the list date. Activity is unknown.')+
   p(link('https://data.gov.tw/en/datasets/126847','GSMMA · Taiwan')+' · '+link(url('tw.csv'),'CSV line '+t.line_start+(t.line_start===t.line_end?'':'–'+t.line_end))+' · '+file('rights','Districts'))+
   p(to('countries','TW','Coverage')+' · '+to('thermal','T25','Separate study at Chinkuashih'))
 }
 const thermalLabel=t=>t.sample+' · '+t.body+' · '+t.type+' '+t.origin
 const bulkLinks=()=>nav(d.bulk.filter(q=>q.gas==='H2O').map(q=>to('bulk',q.key,'Gas '+q.sample)))
 const fieldLinks=()=>p(to('thermal','T25','Buffalo quartz')+' · '+to('events','E1','Ore stages')+' · '+to('peaks','F8','Ion counts'))
 function ranges(t){
  const group=d.thermal.filter(v=>v.body===t.body)
  const x=s=>88+4*s
  let body=txt(12,18,'Salinity · wt% NaCl equivalent',teal)
  for(const n of [0,10,20,30,40,50])body+=txt(x(n),40,n,'#afbdcb','middle')+line(x(n),45,x(n),51+group.length*24)
  group.forEach((r,i)=>{
   const y=61+24*i,c=t.key===r.key?'#fff':r.type.startsWith('III')?gold:teal
   const [a,b]=r.salt_wt_NaCl_eq.split('–')
   const label=r.sample+' '+r.type+' '+r.origin
   body+='<a href="#registers/nile/thermal/'+r.key+'" aria-label="'+label+'"><rect x="2" y="'+(y-12)+'" width="316" height="23" fill="'+(c==='#fff'?'#233d57':'transparent')+'"/>'+
    txt(8,y+4,label,c)+(r.hold_range?txt(115,y+4,'range held',gold):line(x(a),y,x(b),y,c,4))+
    '<circle cx="'+x(r.salt_avg_wt)+'" cy="'+y+'" r="3.5" fill="'+c+'" stroke="#081b2b"/></a>'
  })
  return svg('Select a population to read its range and mean',57+group.length*24,body)+
   p('Each dot is a printed mean. Select a row to read its range. P and S follow Table 2. White marks your selection. Teal shows ice melting and amber shows halite melting.')
 }
 function thermal(t){
  const bulk=d.bulk.find(r=>r.sample===t.sample)
  return h('Chinkuashih · '+thermalLabel(t))+ranges(t)+
   grid([['Host',t.host==='H-Qtz'?'Hydrothermal quartz':'Relict igneous quartz'],['Elevation',t.elevation_m+' m'],['Table 2',t.origin==='P'?'Primary':'Secondary'],['Th · °C',t.th_C+' · mean '+t.th_avg_C+' (n = '+t.th_n+')'],['NaCl eq · wt%',t.salt_wt_NaCl_eq+' · mean '+t.salt_avg_wt+' (n = '+t.salt_n+')'],['Basis',t.method]])+
   (t.hold_range?warn('Reversed in print. The range is excluded from the plot. The printed mean is shown independently.'):'')+
   (t.sample==='164'?warn('The table says primary. The discussion allows primary or pseudosecondary trapping. No order among these five groups is established.'):t.th_n!==t.salt_n?p('The two measurement counts differ. No individual pairing is assumed.'):'')+
   p(page('T4')+' · Table 2 row '+t.table_row+' · '+file('thermal','All populations'))+
   (bulk?p(to('bulk',bulk.key,'Bulk gas from sample '+t.sample)):'')+
   (t.body==='Hsumei'?p(page('T6')+' · Hsumei quartz lines fractures and cavities in silicified sandstone.'):p(to('events',t.body==='Penshan'?'E2':t.sample==='164'?'E7':'E6','Stage evidence')+' · '+page(t.sample==='164'?'T8':t.body==='Penshan'?'T6':'T7')))+
   fieldLinks()+bulkLinks()
 }
 function bulk(t){
  const cells=d.bulk.filter(r=>r.sample===t.sample)
  return h('Quartz · bulk QMS · sample '+t.sample)+
   p('Quadrupole mass spectrometry. Heating roughly 0.3 g to 500 °C releases a mixture of inclusion gases. The authors report gas composition in mol%.')+
   grid(cells.map(r=>[r.gas,r.mol_pct||r.mode+' ('+r.raw+')']))+
   warn('SO₂ may form from H₂S during analysis. Atmospheric gas could affect N₂ or Ar. A dash alone supplies no concentration.')+
   p(page('T9')+' · Table 3 column '+t.column+' · '+file('bulk','Individual cells'))+
   h('Same sample in Table 2')+choose('thermal',d.thermal.filter(r=>r.sample===t.sample),thermalLabel)+
   p('The bulk result cannot be assigned to an individual inclusion or growth stage. It supplies no dissolved salt recipe.')+
   bulkLinks()+fieldLinks()
 }
 function peaks(t){
  return h('Sample 201 · Third Changjen')+p('Rapid scans during heating at 10 °C/min. The largest burst near 367 °C may include several inclusions. This is a release temperature, distinct from the homogenization measurement.')+
   grid(d.peaks.map(q=>[(q===t?'› ':'')+q.label+' ['+q.m_z+']',q.imax_counts?Number(q.imax_counts).toLocaleString('en-US')+' counts':'No maximum printed']))+
   warn('Trace 8 reads N₂O [18]. The text discusses water as the main gas. The label remains unresolved. Counts are semiquantitative and cannot be read as mol%.')+
   p(page('T9')+' · Fig. 4 · '+page('T10')+' · '+file('peaks','Trace labels'))+p(to('thermal','T22','Sample 201 · microthermometry'))
 }
 function event(t){
  const loose=['Association','Suggested overlap'].includes(t.basis)
  return h(t.body+' · '+t.basis)+grid([[loose?'Material A':'Earlier',t.first],[loose?'Material B':'Later',t.other]])+
   p(esc(t.reading))+(loose?warn('No directional edge.'):'')+p(page(t.source)+' · p. '+esc(t.locator)+' · '+file('events','All observations'))+
   p('Possible catalogue matches for Chinkuashih. None locates a sample.')+
   nav([go('map/IPP-TWN033','Jinguashi'),go('map/10069689','Chinkuashih'),go('map/10142213','Chin-Qua-Shih')])+
   p(to('thermal',t.body==='Penshan'?'T1':'T25','Compare inclusions')+' · '+to('countries','TW','Taiwan coverage'))
 }
 const tabs={
  mods:['Saudi survey',d.mods,t=>t.name+' · '+(t.field||t.subject),mods,'I109-10'],
  missing:['Unplaced',d.missing,t=>t.name,missing,'U6'],
  rights:['Taiwan rights',d.rights,t=>t.name+' · '+t.materials,rights,'R27'],
  thermal:['Chinkuashih',d.thermal,thermalLabel,thermal,'T25'],
  bulk:['Gas analyses',d.bulk.filter(q=>q.gas==='H2O'),t=>'Sample '+t.sample,bulk,'B209-H2O'],
  peaks:['Ion counts',d.peaks,t=>t.label+' ['+t.m_z+']',peaks,'F8'],
  events:['Ore stages',d.events,t=>t.body+' · '+t.other,event,'E7']
 }
 return {tabs,byName,coverage,sources}
}
