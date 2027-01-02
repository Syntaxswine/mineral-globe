// Draw the historical district outlines, with independent point markers.
const creekLayer=(()=>{
 const byKey=new Map(),traces=new Map()
 function add(points,rows){
  byKey.clear();traces.clear()
  for(const t of creeksData.districts)byKey.set(t.key,t)
  for(const t of creeksData.shafts){
   points.set(t.key,{...t,code:'US'})
   rows.push([+t.lon,+t.lat,'Tammany · '+t.shaft,'United States','Gold','','1970 USGS · shaft symbol',t.key])
  }
 }
 const gap=k=>byKey.get(k)?.records==='0'
 function shaft(t){
  return '<h3>Tammany · '+esc(t.shaft)+'</h3><p>Valdez Creek · Alaska · gold</p><p>Approximate historical symbol. No present-day status or surveyed coordinates.</p>'+
   '<button class="mineAction" data-sh="creeks/shafts/'+t.key+'">Inspect Smith’s map ↗</button>'
 }
 function link(t,go){
  const button=(path,label)=>go?go('creeks/'+path,label):'<button class="mineAction" data-sh="creeks/'+path+'">'+esc(label)+' ↗</button>'
  const district=byKey.get(t.key)
  if(district)return (district.covers==='0'?'<p class="irWarn">'+(+district.edge_km).toFixed(1)+' km outside the 1998 district outline. Treat the position as disputed.</p>':'')+
    button('areas/'+t.key,'Inspect 1998 outline')
  if(creeksData.cycles.some(v=>v.key===t.key))return '<p class="irWarn">Coordinate conflict across editions.</p>'+button('cycles/'+t.key,'Follow the shifts')
  return t.key==='FEL-0300'?button('fluids/BAR-2','Inspect quartz inclusions'):''
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  const codes=new Set()
  for(const i of result){
   const k=rows[i][7],t=byKey.get(k)
   if(t)codes.add(t.number)
   if(k.startsWith('TAM-'))codes.add('P06-02')
  }
  if(!codes.size)return
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.save();c.lineWidth=1.7;c.strokeStyle='#ffc06f';c.beginPath()
  for(const [code,i,ring]of creeksData.rings){
   if(!codes.has(code))continue
   if(!traces.has(i))traces.set(i,ring.map(v=>xyz(v)))
   let pen=false
   for(const p of traces.get(i)){
    if(dot(p,Z)<=.005){pen=false;continue}
    const x=x0+R*dot(p,X),y=y0-R*dot(p,Y)
    if(pen)c.lineTo(x,y);else c.moveTo(x,y)
    pen=true
   }
  }
  c.stroke();c.restore()
 }
 return {add,draw,link,shaft,gap}
})()

function creeksView(focus,{go,repo,pick}){
 const d=creeksData,[tab='areas',id]=focus?focus.split('/'):[]
 const jump=(k,s,on=false)=>go('creeks/'+k,s,on),map=(k,s)=>go('map/'+k,s+' ↗')
 const file=(k,s)=>link(repo+'Creeks-'+k+'.csv',s)
 const src=(f,n,s)=>link(d.sources.find(r=>r.file===f).url+(n?'#page='+n:''),s)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>',head=s=>'<h4>'+esc(s)+'</h4>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,h,s)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;height:auto;max-width:420px;margin:12px auto;stroke:none;stroke-width:1;background:#071b26;color:#dceef3;border-radius:12px;font:11px system-ui;fill:currentColor">'+s+'</svg>'
 const text=(x,y,s,c='#c0d6df')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const line=(x,y,X,Y,c='#284658',w=1)=>'<path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const mint='#6ff1bd',gold='#ffbc66',blue='#67d8eb',red='#ff8a92'
 const survey=k=>farData.survey.find(t=>t.key===k)
 const xy=t=>[+t.lon,+t.lat]
 const km=s=>(+s).toFixed(2)+' km'
 const pos=(v,x)=> (v==='1'?'Inside · ':'Outside · ')+km(x)+' to edge'
 const trail=t=>p(go('far/survey/'+t.key,'1997 record')+' · '+(survey(t.key).hold?'Point held':map(t.key,'On Earth')))
 function sketch(rings,points,legend){
  const a=rings.flat().concat(points.map(t=>t[0]))
  const extent=b=>[Math.min(...b),Math.max(...b)]
  const [W,E]=extent(a.map(v=>v[0])),[S,N]=extent(a.map(v=>v[1]))
  const mid=(S+N)/2,cos=Math.cos(mid*Math.PI/180),span=Math.min(280/((E-W)*cos),142/(N-S))
  const project=([x,y])=>[160+(x-(E+W)/2)*cos*span,95-(y-mid)*span]
  const shape=r=>'<path d="M'+r.map(v=>project(v).map(x=>x.toFixed(2)).join(' ')).join(' L')+' Z" stroke="'+gold+'" fill="#ffbc661c" stroke-width="1.4"/>'
  const dot=([v,s,c])=>{
   const [x,y]=project(v)
   const offset=s==='M'||s==='BC'
   return '<circle cx="'+x+'" cy="'+y+'" r="'+(offset?6:4)+'" fill="'+(offset?'none':c)+'" stroke="'+(offset?c:'#081828')+'" stroke-width="1.6"/>'+text(x+(x<268?8:-18),y+(offset?-7:13),s,c)
  }
  return svg(legend,205,text(11,15,'N ↑')+rings.map(shape).join('')+points.map(dot).join('')+text(10,194,legend))
 }
 function bc(t){
  const a=d.controls.filter(q=>q.key===t.key)
  if(!a.length)return ''
  const notes={
   'M10-02':'The Fraser runs for hundreds of kilometres. A single river label cannot identify a mined reach.',
   'M10-04':'British Columbia reports workings below Princeton. This shared position is much closer to Princeton than Ymir. The district contains many workings.',
   'M11-06':'Ymir Creek also went by Wild Horse Creek. Galloway’s 1932 account concerns lodes. It helps identify the name but cannot locate the placer. The point repeats Tulameen exactly.',
   'M11-09':'The 1863 discovery and Fort Steele account identify the Wild Horse River in the southeast. Both the published point and the district outline miss its gazetteer reference. The survey also mentions rivers in the north. No replacement point is justified.',
   'N10-03':'The northern Hixon Creek on sheet 93G/7 is the relevant name. This position repeats Quesnel-Horsefly and falls within that district instead.',
   'N10-04':'Barkerville supplies a place-name check for the Cariboo. It cannot identify a working.',
   'N10-05':'The Horsefly River reference falls inside this outline. The camp still covers several places and periods.'
  }
  const books={
   'M10-02':[['b21.pdf',22,'Regional history']], 'M10-04':[['b21.pdf',24,'Similkameen and Tulameen'],['tl.html',0,'BC 092HNE199']],
   'M11-06':[['g32.pdf',100,'Ymir and Wild Horse'],['b33.pdf',46,'Nelson placer streams']],
   'M11-09':[['b28.pdf',32,'Fort Steele production limits'],['b33.pdf',44,'Wild Horse workings'],['wh.html',0,'BC 082GNW099']],
   'N10-03':[['b33.pdf',36,'Hixon history'],['hixon.pdf',1,'Federal inventory card'],['hx.html',0,'BC 093G 054']],
   'N10-04':[['b21.pdf',22,'Cariboo history']], 'N10-05':[['b28.pdf',47,'Quesnel and Horsefly'],['b33.pdf',39,'Horsefly workings']]
  }
  return head('British Columbia · check the names')+p(esc(notes[t.number]))+p(books[t.number].map(v=>src(...v)).join(' · '))+
   grid(a.map(q=>[q.name+' · '+q.sheet,km(q.to_point_km)+' from 1997 point · '+pos(q.covers,q.edge_km)]))+
   p('Name references can mark a community or a single point along a river. They cannot trace a channel. '+file('controls','Check all positions')+' · '+src('gaz.csv',0,'BC Gazetteer')+' · '+link('https://www2.gov.bc.ca/gov/content/data/open-data/open-government-licence-bc','Open Government Licence – BC'))
 }
 function areas(t){
  const r=survey(t.key),rings=d.rings.filter(q=>q[0]===t.number).map(q=>q[2])
  const a=d.controls.filter(q=>q.key===t.key)
  const mas=farData.districts.find(q=>q.survey===t.key)
  const markers=[[xy(r),'97',blue]]
  if(mas)markers.push([xy(mas),'M',mint])
  if(a.length)markers.push([xy(a[0]),'BC',mint])
  const other=d.districts.find(q=>q.number===t.inside_other)
  return head(t.number+' · '+t.name)+
   sketch(rings,markers,'1998 outline · 97 survey'+(mas?' · M archive':a.length?' · BC '+a[0].name:''))+
   grid([['1997 position',pos(t.covers,t.edge_km)],['Polygons',t.polygons],['Core records inside',t.records],...(mas?[['MAS position',pos(t.mas_inside,t.mas_edge_km)]]:[])])+
   (t.covers==='0'?warn('The survey position lies outside its own outline. Editions remain separate.'):'')+
   (+t.edge_km>100&&t.covers==='0'?sketch(rings,a.length?markers.slice(1):[],a.length?'Detail · BC '+a[0].name:'Detail · 1998 district outline'):'')+
   (other?p('The position falls in '+jump('areas/'+other.key,other.number+' · '+other.name)+'. '+(other.inside_other===t.number?'The reverse is also true. Compare the later parcel evidence where available.':'')):'')+
   (t.records==='0'?warn('No core position inside in this edition. A gap in coverage cannot establish whether mining occurred.'):'')+
   (mas?p(go('far/districts/'+mas.key,'Review the MAS row')):'')+
   (t.key==='FEP-0105'||t.key==='FEP-0107'?p(go('koryak/rivers/'+(t.key==='FEP-0105'?'RN-627-18':'RN-606-22'),'Test the labels against federal parcels')):'')+
   (t.key==='FEP-0077'?p(jump('shafts','Two shaft symbols in Denali')):'')+
   trail(t)+bc(t)+
   p('Gold outlines are the 1998 district map. Distances run to the nearest boundary. Core points inside can record unrelated commodities or activities. The small sketch uses local longitude scaling with north up.')+
   p(src('98db.html',0,'USGS map fields')+' · '+src('geodep.html',0,'Shapefiles')+' · '+file('districts','Distances')+' · '+file('inside','Core record IDs'))+
   p(link('#placers','All mapped placers')+' · '+link('#gaps98','Map 55 gaps')+' · '+jump('empty','All 57 gaps'))
 }
 function cycles(t){
  const a=d.cycles,ring=d.auction.map(xy),ky=t.key==='FEL-1019'
  const q=a.find(v=>v.key===t.occupies)
  const markers=[[[+t.lon97,+t.lat97],'97',blue],[[+t.lon98,+t.lat98],'98',red]]
  const seq=[t]
  while(seq.length<=a.length){
   const v=a.find(r=>r.key===seq[seq.length-1].occupies)
   if(v===t)break
   seq.push(v)
  }
  return head(t.name+' · '+t.number)+sketch(ky?[ring]:[],markers,ky?'2012 auction area · 97 and 98 points':'Survey point 97 · GIS point 98')+
   p('The 1998 position moves '+km(t.km)+'. It lands within '+Math.round(1000*t.residual_km)+' m of the earlier position for '+jump('cycles/'+q.key,q.name)+'.')+
   p('Follow the coordinates · '+seq.map(r=>jump('cycles/'+r.key,r.number)).join(' → ')+' → '+esc(t.number))+
   grid([['1997 digital',[t.lat97,t.lon97].map(v=>(+v).toFixed(5)).join(', ')],['1998 geometry',[t.lat98,t.lon98].map(v=>(+v).toFixed(5)).join(', ')],['2003 · '+t.entry,t.name03+' · same arcsecond as 1997']])+
   p('The names stay with the record numbers. Two loops move seven points. The 2003 survey repeats the earlier name and location, with a spelling change for Kyuchyus. Shared sources limit independent confirmation.')+
   (ky?head('Does the auction boundary help?')+
    grid(d.lease.map(r=>[r.edition,pos(r.inside,r.edge_km)]))+
    p('The 2012 notice describes an auction area of 225.5 km². Both points fall outside. The earlier location is closer but the datum and relationship between this area and the mine remain uncertain.')+
    p(src('ky.html',0,'Order 1909-р §II.4')+' · '+src('ky2.html',0,'Second transcription')+' · '+file('auction','Five vertices'))+
    p(map(t.site,'2003 underground workings')):p(jump('cycles/FEL-1019','Compare the Kyuchus boundary')))+
   trail(t)+p(src('geodep.html',0,'1998 archive')+' · '+link(t.source,'2003 line '+t.line)+' · '+file('cycles','Seven shifts')+' · '+file('positions','All 1,079 comparisons'))
 }
 function shafts(t){
  return head('Tammany channel · '+t.shaft)+
   sketch([],d.shafts.map(q=>[xy(q),q.shaft.split(' ')[0],q===t?mint:blue]),'Smith 1970 · approximate shaft symbols')+
   grid([['North / west',(+t.lat).toFixed(3)+'° / '+(-t.lon).toFixed(3)+'°'],['Symbol centre · px',t.x+', '+t.y],['1998 Valdez outline',pos(t.inside,t.edge_km)]])+
   p('The published 1997 point is 193.72 km from the district. Smith’s two historical shaft symbols fall inside one component of the 1998 outline.')+
   warn('Positions estimated from marginal ticks and a 2,000 ft bar. Neither a modern survey nor evidence of safe access.')+
   p(map(t.key,'Find shaft')+' · '+jump('areas/FEP-0077','Valdez Creek district')+' · '+link('#tammany','Map both shafts'))+
   p(src('valdez.pdf',152,'Figure 1 · D147')+' · '+src('valdez.pdf',153,'Underground workings')+' · '+file('shafts','Pixel measurements'))
 }
 function fluids(t){
  return head('Baranyevskoe · '+t.sample)+
   p('Kamchatka · Northern zone · gold–sulfosalt–quartz association. The authors studied three parts of sample Bar-5-2 using a Linkam THMSG-600.')+
   grid([['Table 7 · row '+t.row,t.analyses+' analyses'],['Quartz · homogenization',t.hom_C+' °C'],['Eutectic',t.eutectic_C+' °C'],['Final ice melting',t.ice_C+' °C'],['Estimated salinity',t.NaCl_eq_wt_pct+' wt% NaCl eq.'],['Calculated pressure',t.calculated_MPa+' MPa']])+
   warn('The three rows total 30 analyses. Figure 12a appears to show 31. The original measurements are needed to reconcile them.')+
   svg('Counts read from the published temperature histogram',165,line(15,132,307,132)+d.bins.map((b,i)=>{
    const x=20+i*29,y=132-10*b.implied_count
    return '<rect x="'+x+'" y="'+y+'" width="25" height="'+(132-y)+'" fill="'+blue+'"/>'+text(x+7,y-5,b.implied_count)+text(x,149,b.low_C)
   }).join(''))+
   p('Lower edge in °C · ten-degree bins. Counts come from the image. The table retains printed range order. The text gives different eutectic limits on pages 15 and 16. Proposed salts and mixing remain interpretations. No separate ion concentrations were measured here.')+
   p(src('baran.pdf',16,'Table 7 and Fig. 12')+' · '+src('baran.pdf',2,'Methods')+' · '+src('baran.pdf',15,'Study scope')+' · '+file('fluids','Group values')+' · '+file('bins','Bin readings'))+
   p(go('koryak/fluids/S2','Compare the earlier quartz and gas measurements'))+p(jump('growth','Follow mineral stages')+' · '+go('far/survey/FEL-0300','Regional lode reference'))
 }
 function growth(t){
  return head(t.earlier+' → '+t.later)+p(esc(t.reading))+
   p('Baranyevskoe · '+src('baran.pdf',t.page,t.locator)+' · '+file('growth','Five relationships'))+
   p(jump('fluids','Later quartz inclusions'))
 }
 const empty=d.districts.filter((r,i,a)=>r.records==='0'&&a.findIndex(t=>t.number===r.number)===i)
 const tabs={
  areas:['Outlines',d.districts,t=>t.number+' · '+t.name,areas,'FEP-0016'],
  empty:['Gaps',empty,t=>(t.code||'Held')+' · '+t.name,areas,'FEP-0099'],
  cycles:['Seven lodes',d.cycles,t=>t.name,cycles,'FEL-1019'],
  shafts:['Shafts',d.shafts,t=>t.shaft,shafts],
  fluids:['Fluids',d.fluids,t=>t.sample,fluids,'BAR-2'],
  growth:['Growth',d.growth,t=>t.earlier+' → '+t.later,growth,'B3']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [title,a,label,fn,first]=tabs[tab],chosen=a.find(r=>r.key===id)||a.find(r=>r.key===first)||a[0]
 $('shBody').innerHTML='<section id="creekPanel" style="overflow-wrap:anywhere"><h3>North Pacific · check the map</h3><nav style="display:flex;flex-wrap:wrap;gap:12px;margin:12px 0">'+
   Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
   pick('creekPick',title,a.map(t=>[t.key,t.key+' · '+label(t)]),chosen.key)+
   '<nav style="display:flex;justify-content:space-between;margin:12px 0"><button class="inlineButton" id="ckPrev">← Previous</button> <button class="inlineButton" id="ckNext">Next →</button></nav><div id="ckRead"></div>'+
   p(link(repo+'Creeks.md','Methods and limits')+' · '+file('sources','Sources')+' · '+file('pages','Pages'))+'</section>'
 const sel=$('creekPick')
 sel.onchange=()=>{
  const t=a[sel.selectedIndex]
  $('ckPrev').disabled=sel.selectedIndex===0
  $('ckNext').disabled=sel.selectedIndex===a.length-1
  $('ckRead').innerHTML=fn(t)+p('<a href="#registers/creeks/'+tab+'/'+t.key+'">Link to this reading</a>')
 }
 for(const [k,m]of [['ckPrev',-1],['ckNext',1]])$(k).onclick=()=>{sel.selectedIndex+=m;sel.onchange()}
 sel.onchange()
}
