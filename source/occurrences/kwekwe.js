// Kwekwe. Keep an anonymous position, a named mine and a fluid sample distinct.
function kwekweView(z,{anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}){
 const doc=z.crosscheck[0],source=key=>z.sources.find(t=>t.key===key).url
 const file=(k,name)=>link(repo+'Kwekwe-'+k+'.csv',name)
 const study=pages=>link(doc.doi,'Buchholz et al. · '+pages)
 const jcu=()=>link(source('jcu.html'),'Blenkinsop · JCU')
 const mine=id=>z.mines.find(t=>t.key===id)
 const row=id=>z.gold.find(t=>t.key===id)
 const toMine=k=>to('district',k,mine(k).name)
 const other=(k,list,label)=>nav(list.map(t=>to(k,t.key,label(t))))
 const byKey=(r,what)=>r.kind==='Name'||r.type==='GeoNames'?to('names',r.record,what):
  r.type==='JCU'?to('gold',r.record,what):r.type==='USGS'?anchor('mine/VOH-'+r.record,what):go('map/'+r.record,what)
 const sources=()=>p(link(repo+'Kwekwe.md','Evidence and replay')+' · '+file('sources','Fingerprints')+' · '+link(doc.row_view,'Article text'))
 const fmt=(n,unit)=>n==='?'?'Unknown (?)':n===''?'Blank':Number(n).toLocaleString('en-US',{maximumFractionDigits:8})+' '+unit
 const pair=v=>fmt(v.kg,'kg')+' · '+fmt(v.grade,'g/t')
 const assays=k=>other('assays',z.assays.filter(t=>t.mine===k),t=>t.sample+' · '+t.key)
 const events=k=>other('reefs',z.events.filter(v=>v.mine===k),t=>t.key+' · '+t.basis)
 const gases=k=>other('gas',z.fluids.filter(v=>v.mine===k),t=>t.host+' · '+t.inclusion+' · '+t.key)
 const districts=()=>nav(z.mines.map(t=>toMine(t.key)))
 function coverage(){
  return h('Zimbabwe · gold records')+p(jcu()+' · 651 historical entries. Four fall across the comparison boundary. The remaining 647 have no names in the source.')+
   bars([['Gold rows near baseline',81,647,teal],['Gap names within 1 km',462,1321,gold],['Within 15″ on both axes',205,1321,teal]])+
   p('The last two bars count names beyond 1 km from the baseline. The 15″ test explores the frequent half-minute spacing. It cannot prove identity or ore content.')+
   nav([anchor('zimgold','647 gold rows'),anchor('zimgaps','566 beyond baseline'),to('gold','Z547','Review holds'),file('near','All distances')])+
   districts()+h('Runde · field visits')+
   p(link(source('ipis.pdf')+'#page=7','ZELA / IPIS · February 2019, p. 7')+' · 317 visited, 173 active. Of those, 132 gold and 37 chrome sites. The survey covers seven wards. These totals have no individual map points here.')
 }
 function byName(t){
  const links=z.near.filter(r=>r.record===t.key),related=z.mines.filter(m=>z.anchors.some(a=>a.mine===m.key&&a.record===t.key))
  return (links.length?h('Anonymous gold rows')+nav(links.map(q=>to('gold',q.gold,q.gold+' · '+q.m+' m')))+
   warn('Nearby survey rows do not establish this name or its commodity.'):p('No mapped JCU gold row within 1 km.'))+
   nav(related.map(q=>toMine(q.key)))+p(anchor('zimgold','Survey layer'))
 }
 function goldView(t){
  const near=z.near.filter(q=>q.gold===t.key),district=z.mines.filter(q=>z.anchors.some(a=>a.mine===q.key&&a.record===t.key))
  const same=z.gold.filter(r=>r.key!==t.key&&r.lat===t.lat&&r.lon===t.lon)
  const dms=(a,b,c)=>a+'° '+b+'′ '+c+'″'
  return h('Zimbabwe · '+t.name)+p(jcu()+' · '+esc(pair(t)))+
   warn('The source has no mine names, shaft locations or production period per row.')+
   (t.site?nav([anchor('mine/'+t.site,'Locate on globe'),to('countries','ZW','Coverage')]):warn('Off map · '+t.hold+' · check Mozambique boundary'))+
   grid([['A–C · “Long”',dms(t.a,t.b,t.c)],['D–F · “Lat”',dms(t.d,t.e,t.f)],['I / J · scale ×100',t.decimal_i+' / '+t.decimal_j],['Latitude · S',t.lat],['Longitude · E',t.lon],['G · gold',fmt(t.kg,'kg')],['H · grade',fmt(t.grade,'g/t')]])+
   p('Coordinates use the first triplet south and the second east. Only this reading fits the archive coverage. The datum is unspecified. The digits reflect conversion precision.')+
   (same.length?h('Same printed position')+other('gold',same,v=>v.key+' · '+pair(v)):'')+
   (district.length?h('Compare the published figures')+nav(district.map(q=>toMine(q.key))):'')+
   (t.site?h('Within 1 km')+(near.length?near.map(v=>p(byKey(v,v.name+' · '+v.m+' m')+' · '+esc(v.kind+(v.gap?' · outside baseline':'')+(v.box?' · within 15″ per axis':'')))).join(''):
    p('No baseline position or mapped Zimbabwe name found here.'))+warn('The closest name need not be the right one.'):'')+
   nav([file('original','CSV and cell locators'),file('near','Neighbour checks'),link(source('jcu.zip'),'Source ZIP'),file('boundary','Boundary holds')])
 }
 // All coordinates below use metre offsets from a single WGS84 inverse solution.
 // Coincident editions share a symbol. The list preserves each claim separately.
 function plot(t,refs){
  const pts=new Map()
  for(const r of refs){
   const x=Math.round(+r.east_m),y=Math.round(+r.north_m),k=x+','+y
   if(!pts.has(k))pts.set(k,{x,y,rows:[]})
   pts.get(k).rows.push(r)
  }
  const points=[...pts.values()],xs=points.map(v=>v.x),ys=points.map(v=>v.y)
  const a=Math.min(...xs),b=Math.max(...xs),c=Math.min(...ys),d=Math.max(...ys)
  const scale=Math.min(228/(b-a||1),154/(d-c||1))
  const X=x=>160+(x-(a+b)/2)*scale,Y=y=>119-(y-(c+d)/2)*scale
  const step=[100,200,500,1000,2000,5000].filter(v=>v*scale<=93).pop()||100
  const dot=(x,y,r,fill)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"/>'
  const colour=r=>r.record===t.focus?gold:r.type==='GeoNames'?teal:'#c3cde9'
  let art=txt(14,19,'N ↑   '+t.focus+' · local position check',teal)+txt(306,19,'E →',teal,'end')
  for(let x=X(0)%(step*scale);x<320;x+=step*scale)art+=line(x,28,x,209,'#112c3f',1)
  for(let y=Y(0)%(step*scale);y<210;y+=step*scale)if(y>28)art+=line(0,y,320,y,'#112c3f',1)
  for(const v of points)art+=line(X(0),Y(0),X(v.x),Y(v.y),'#48677f',1.3)
  // Label positions in the viewBox are independent of the projected points.
  const labels={
   I:[['N889864','Indarama',112,45,'end'],['Z400','Z400',136,45],['Z397','Z397',112,67,'end'],
      ['N891354','Futi',142,68],['N880462','Taba Mali',110,92,'end'],['AFR-ZWE036','Facility',211,53],
      ['10231519','MRDS',207,187],['E1038','USGS · 2 editions',172,199,'end']],
   J:[['N7395357','Anzac · name',157,46],['MXA-62372','Anzac · MinEx',191,154],['Z362','Z362',133,200,'end']],
   G:[['N891037','Globe and Phoenix',58,63],['N882797','Primrose',261,63,'end'],['10256164','MRDS',166,139,'end'],
      ['E1037','USGS · 2 editions',147,183,'end'],['Z393','Z393',274,201,'middle']],
   P:[['Z367','Z367',150,41,'middle'],['N882797','Primrose',164,59],['Z420','Z420',274,42,'middle'],
      ['10256164','Globe · MRDS',59,141],['Z393','Z393',164,188]]
  }
  const href=r=>r.type==='GeoNames'?'registers/nile/names/'+r.record:r.type==='JCU'?'registers/nile/gold/'+r.record:
   'mine/'+(r.type==='USGS'?'VOH-':'')+r.record
  for(const [id,label,x,y,align='start']of labels[t.key]){
   const r=refs.find(q=>q.record===id)
   const px=X(+r.east_m),py=Y(+r.north_m)
   art+=line(px,py,x+(align==='end'?4:align==='start'?-4:0),y-4,'#597c94')+
    '<a aria-label="'+esc(r.record)+'" href="#'+esc(href(r))+'"><title>'+esc(r.name+' · '+r.m+' m')+'</title>'+
    '<g style="paint-order:stroke;stroke:#081b2b;stroke-width:3px">'+txt(x,y,label,colour(r),align)+'</g></a>'
  }
  for(const v of points.slice().reverse()){
   const x=X(v.x),y=Y(v.y),first=v.rows[0]
   art+='<g><title>'+esc(v.rows.map(r=>r.name+' · '+r.m+' m').join(' / '))+'</title>'+dot(x,y,5,'#081b2b')+dot(x,y,3.5,colour(first))+'</g>'
  }
  art+=line(15,222,15+step*scale,222,teal,2)+txt(20+step*scale,226,step>=1000?step/1000+' km':step+' m')+txt(306,226,'Select a label ↗',teal,'end')
  const list=refs.map(r=>p(byKey(r,r.record+' · '+r.name)+' · '+esc(r.m)+' m')).join('')
  return svg('Local coordinates relative to '+t.focus+' with north up. See distances below.',238,art)+
    p('Gold marks the selected row. Green marks GeoNames. Other sources are pale. Overlapping coordinates share space.')+list
 }
 function district(t){
  const z0=row(t.focus),r=z.anchors.filter(v=>v.mine===t.key)
  return h(t.name+' · Kwekwe')+p(study('pp. '+t.pages)+' · production after Bartholomew (1990)')+
   grid([['Published gold',t.reported+' '+t.unit],['Grade',t.grade+' g/t'],['Mass agrees',t.weight_rows],['Pair agrees',t.candidate||'No row'],[t.focus+' · JCU',pair(z0)]])+
   warn(t.candidate?'Unique production pair at the stated precision. The report and dataset may share a source. Identity is provisional.':'Position match only. Production disagrees.')+
   p(esc(t.note))+h('How far apart are the records?')+plot(t,r)+
   (/^[IG]$/.test(t.key)?p('The two USGS editions reuse coordinates. '+link('https://pubs.usgs.gov/of/2005/1294/e/OF05-1294-E.pdf#page=176','Table 2 · PDF 176')):'')+
   (t.key==='J'?p(link('https://www.africabib.org/rec.php?RID=Q00002114','Mashingaidze · 1991 catalogue entry')):'')+
   h('Where the authors sampled')+p(esc(t.scope)+'. No individual analysis is pinned to a survey row.')+
   h('Growth evidence')+events(t.key)+h('Quartz · mixed inclusions')+assays(t.key)+gases(t.key)+
   nav([file('anchors','Inspect positions'),file('mines','Production test')])+districts()
 }
 function assay(t){
  const values=z.cells.filter(v=>v.analysis===t.key)
  const rows=values.map(a=>[a.column+' · DL '+a.limit,a.value==='-'?'Below detection':a.value+'  /  '+Number(a.element_over_Na).toPrecision(4)])
  return h(t.sample+' · '+mine(t.mine).name)+p(toMine(t.mine)+' · '+esc(t.reef)+' reef · quartz · stage '+t.stage+' · dominant '+t.dominant)+
   p(study('p. 360')+' · Table 5 · data row '+t.row+' · '+t.repeats+' row(s) with this code')+
   warn('Heating a quartz separate mixes generations. Unknown fluid mass prevents an absolute concentration. No conversion to dissolved ppm.')+
   h('Decrepitation ICP · equivalent ppm')+
   p('Each line shows the detection limit, reported signal and calculated element / Na ratio. Below-limit signals stay blank in the ratio file.')+
   grid(rows)+
   (t.mine==='J'&&t.stage==='1'?p('The authors could not measure individual inclusions in cloudy quartz 1 at Jojo. The bulk analysis has a different sampling basis.'):'')+
   p(link(doc.row_view,'Check the row')+' · '+link(doc.column_view,'Compare column text')+' · '+file('cells','Signals and ratios')+' · '+file('crosscheck','Transcription audit'))+
   h('Other rows at this mine')+assays(t.mine)+events(t.mine)+gases(t.mine)
 }
 function gas(t){
  return h(mine(t.mine).name+' · '+t.host)+p(toMine(t.mine)+' · '+esc(t.reef)+' reef · inclusion type '+t.inclusion)+
   grid([['Method',t.method],['CH₄ · mean mol%',t.CH4_mol_pct],['N₂ · mean mol%',t.N2_mol_pct],['Salinity wt%',t.salinity_wt_pct?t.salinity_wt_pct+' '+t.basis:''],['Th · °C',t.Th_C]])+
   warn(t.limit)+p(study('p. '+t.page)+' · '+file('fluids','Fluid populations'))+
   p('Equivalent salinity, phase observations and Raman measurements answer different questions. A dash means no result shown.')+
   gases(t.mine)+events(t.mine)
 }
 function reef(t){
  const direct=t.ordered==='yes'
  return h(mine(t.mine).name+' · '+t.basis)+p(toMine(t.mine))+
   grid([[direct?'Earlier':'Host A',t.first],[direct?'Later':'Host B',t.second]])+
   p(esc(t.limit))+p(study('p. '+t.page)+' · '+file('events','All events'))+events(t.mine)+assays(t.mine)+gases(t.mine)
 }
 const tabs={
   district:['Kwekwe',z.mines,t=>t.name,district,'I'],
   gold:['Gold rows',z.gold,t=>pair(t),goldView,'Z393'],
   assays:['Quartz ICP',z.assays,t=>t.sample+' · '+mine(t.mine).name,assay,'Q11'],
   gas:['Fluid types',z.fluids,t=>t.host+' · '+t.inclusion,gas,'F5'],
   reefs:['Veins',z.events,t=>mine(t.mine).name+' · '+t.basis,reef,'H3']
 }
 return {tabs,coverage,byName,sources}
}
