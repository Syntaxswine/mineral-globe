// One outcrop per SGB station ID, even when two mineral records refer to it.
const facesLayer=(()=>{
 let index
 function prepare(){
  if(index)return index
  const d=facesData,[keys,...values]=d.stations,by=new Map()
  for(const row of values){
   const t={code:'BR'}
   keys.forEach((k,i)=>t[k]=row[i])
   t.key='AFB-'+t.station
   t.title=(t.station==='313895'?'Garimpo Billig':t.municipality||'Brazil')+' · '+(t.field||t.key)
   t.photos=[];t.areas=[]
   by.set(t.key,t)
  }
  for(const r of d.parcels)by.get(r.key).areas.push(r)
  for(const [id,pic]of d.photos)by.get('AFB-'+id).photos.push(pic)
  for(const [key,site,km,pos]of d.near)by.get(key).near={site,km,pos}
  for(const t of d.sheet)if(by.has('AFB-'+t.station))by.get('AFB-'+t.station).sheetKey=t.key
  return index=by
 }
 const tags={Ágata:'agate',Opala:'opal',Brita:'crushed stone',Ouro:'gold',Calcário:'limestone',Granito:'granite',
  Gnaisse:'gneiss',Argila:'clay',Areia:'sand',Arenito:'sandstone',Basalto:'basalt',Quartzito:'quartzite',Topázio:'topaz'}
 function add(dest,rows){
  for(const [k,t]of prepare())if(!t.hold){
   const desc=t.substances?'Listed · '+t.substances:t.rocks?'Observed rock · '+t.rocks:'Commodity not established'
   t.words=[k,t.title,t.uf,t.kind,t.note,t.field,t.sheet,t.substances,t.rocks,t.occurrence,t.registered,'Brazil Brasil SGB',
    ...Object.entries(tags).filter(([v])=>(t.substances+', '+t.rocks).includes(v)).map(([,s])=>s)].join(' ')
   t.desc=desc
   dest.set(k,t)
   rows.push([+t.lon,+t.lat,t.title,'Brazil',desc,'','SGB · '+t.kind+' station',k])
  }
 }
 const passes=(k,v)=>{
  if(!k.startsWith('AFB-'))return false
  const t=prepare().get(k)
  return !!t&&!t.hold&&(v==='dBRall'||v==='dBRtitle'&&!t.near&&t.areas.length>0||v==='dBRopen'&&!t.near&&!t.areas.length||v==='dBRgap'&&!t.near||v==='dBRreview'&&!!t.occurrence||v==='dBRsheet'&&!!t.sheetKey)
 }
 const card=t=>'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind+' station · '+t.uf)+'<br>'+esc(t.desc)+'</p><p>'+
  esc(t.note||'Field observation. The mapped point may describe only part of a working.')+'</p>'+
  '<button class="mineAction" data-sh="faces/stations/'+t.key+'">Read the field record ↗</button>'+
  (t.sheetKey?'<button class="mineAction" data-sh="faces/sheet/'+t.sheetKey+'">Compare with the printed survey ↗</button>':'')
 return {prepare,add,passes,card}
})()

function facesView(focus,{go,pick,repo}){
 const d=facesData,by=facesLayer.prepare()
 const jump=(k,s,on)=>go('faces/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Faces-'+k+'.csv',s)
 const report='rel_Nota_Explicativa_Sobradinho.pdf'
 const src=(name,page,s)=>link(d.sources.find(t=>t.file===name).url+(page?'#page='+page:''),s)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>',h=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v||'—'))+'</td></tr>').join('')+'</tbody></table>'
 const service='https://geoportal.sgb.gov.br/server/rest/services/geologia/'
 const query=(layer,field,value,caption)=>link(service+layer+'/query?where='+field+'%3D'+value+'&outFields=*&returnGeometry=false&f=html',caption)
 const contact=(n)=>query('afloramentos/MapServer/0','ID_AFLORAMENTO',n,'SGB station '+n)
 const occ=n=>query('ocorrencias/MapServer/0','ID_OCORRENCIA',n,'Occurrence '+n)
 const gotoStation=n=>jump('stations/AFB-'+n,'Inspect station '+n)
 const pin=t=>anchor('mine/'+t.key,'Open station on the globe ↗')
 const aside=()=>p(anchor('brfaces','3,947 GPS stations')+' · '+anchor('brgaps','2,498 coverage leads')+' · '+anchor('brreview','513 revisited stations'))
 function station(t){
  const links=t.occurrence?t.occurrence.split(' ').map(occ).join(' · '):'No matching mineral record by station ID.'
  return h(t.title)+(t.core?p(anchor('mine/'+t.core,'Existing mine card '+t.core)):t.hold?warn('Off this layer · '+t.hold):p(pin(t)))+
   (t.note?p(esc(t.note)):'')+(t.sheetKey?p(jump('sheet/'+t.sheetKey,'Check the Sobradinho field sheet')):'')+
   (t.station==='507107'?p(jump('fluids/AP50-1','Check a topaz fluid from the district')):'')+
   grid([['Exposure',t.kind],['Original position',t.lat+'°, '+t.lon+'°'],['Positioning',t.method],['Municipality',[t.municipality,t.uf].join(' · ')],
    ['IBGE 2024',t.polygon?t.polygon+' · '+t.state:'No unique match'],['Sheet',t.sheet],['Registered',t.registered],
    ['Occurrence list',t.substances||'No linked substance'],['Observed rocks',t.rocks],['Field notes',t.has_note==='1'?'Available in survey':'None recorded']])+
   p('A field exposure can be at an approach, wall or cut. Observed rock does not establish the product or a period of operation.')+
   (t.place_flag==='1'?warn('The place description needs context, for example a road reference or a map sheet. Only the survey position is used.'):'')+
   (!t.hold?(t.near?p(anchor('mine/'+t.near.site,t.near.site)+' · closest inventory position '+esc(t.near.pos)+' at '+esc(t.near.km)+' km. Identity unconfirmed.'):p('No public core position within 1 km. This alone cannot identify a new mine.')):'')+
   (t.areas.length?h('Containing titles')+t.areas.map(a=>p(anchor('mine/'+a.site,a.site)+' · '+esc(a.material)+' · marker '+a.km_to_marker+' km away')).join('')+
     p('Spatial test only. The title may postdate the visit. '+file('parcels','Polygon matches')):'')+
   p(contact(t.station)+' · '+file('stations','Outcrop row '+t.row)+'<br>'+links)+
   (t.photos.length?p(query('afloramentos/MapServer/2','ID_AFLORAMENTO',t.station,'Photo catalogue')+' · '+t.photos.map(esc).join(', ')+
    '. Catalogue references only. Some image links fail. '+file('illustrations','Caption fingerprints')):'')
 }
 function boundary(t){
  const parts=d.boundaries.filter(v=>v.key===t.key)
  const u=by.get('AFB-'+t.station)
  const lines=parts.map(v=>{
   const hot=v.relation==='Inside',color=hot?'#50dabe':'#e6ad65'
   return '<path d="'+v.drawing+'" fill-rule="evenodd" stroke="'+color+'" fill="'+color+'" fill-opacity="'+(hot?'.34':'.11')+'" stroke-width="10"><title>'+esc(v.site+' · '+v.material)+'</title></path>'
  }).join('')
  const plot='<svg viewBox="0 0 316 306" role="img" aria-label="Permit edges and survey point. North up. Ring at 100 metres.">'+
   '<g transform="translate(158,131) scale(.10)">'+lines+
   '<circle r="100" fill="#fff" fill-opacity=".07" stroke="#e6fcff" stroke-width="10" stroke-dasharray="24 16"/>'+
   '<circle r="29" fill="#fff" stroke="#132735" stroke-width="8"/></g>'+
   '<text x="9" y="18">N ↑</text><path d="M10 270h50" stroke="#d9e9ed" stroke-width="2"/><text x="9" y="287">500 m</text>'+
   '<text x="92" y="278" fill="#50dabe">● Contains point</text><text x="210" y="278" fill="#e6ad65">● Outside</text><text x="92" y="296">White ring · 100 m</text></svg>'
  return h(t.key==='MM-0127'?'Garimpo Billig · two boundaries':'Ibarama · the municipal quarry')+
   p(t.key==='MM-0127'?'The closest marker is for opal. The field point lies 26 m inside a chalcedony title and 28 m outside the opal title.':
    'No selected polygon contains the station. One boundary lies 69.8 m away. The printed table calls the quarry active.')+
   plot+warn('The survey lists 5–100 m. The ring illustrates its upper value. It is not a confidence region. Dates of title and observation may differ.')+
   p(jump('sheet/'+t.key,'Compare the activity records')+' · '+gotoStation(t.station))+
   (u.near?p('Nearest inventory marker · '+anchor('mine/'+u.near.site,u.near.site)+' at '+u.near.km+' km'):'')+
   parts.map(v=>p(anchor('mine/'+v.site,v.site)+' · '+esc(v.material)+'<br>'+v.relation+' · '+v.edge_m+' m to edge · FID '+v.fid)).join('')+
   p('Published ANM title subset within 1.2 km. Full boundaries for containment, clipped for drawing. '+file('boundaries','Inset data')+' · '+link(repo+'Lavra-areas.csv','Title records'))
 }
 function sheet(t){
  const u=by.get('AFB-'+t.station)
  const sampled=d.rocks.find(r=>r.station===t.station)
  const chart=[...d.sheet.filter(v=>v!==t),t].map(r=>{
   const x=26+(+r.lon+53.34)*552,y=23+(-29-Number(r.lat))*606
   const hot=t.key===r.key,c=r.result==='Conflict'?'#ffb671':r.result==='Same active flag'?'#75dcc5':'#9badc1'
   return '<a href="#registers/faces/sheet/'+r.key+'" aria-label="'+r.key+'"><title>'+r.key+'</title><circle cx="'+x+'" cy="'+y+'" r="'+(hot?6:3.2)+'" stroke="#071922" fill="'+c+'"/>'+
    (hot?'<circle cx="'+x+'" cy="'+y+'" r="10" fill="none" stroke="#fff"/>':'')+'</a>'
  }).join('')
  const view='<svg viewBox="0 0 338 345" aria-label="Sobradinho stations on a local grid" role="group"><path d="M22 24H220V326H22Z M22 84H220 M22 145H220 M22 205H220 M22 266H220 M103 24V326 M159 24V326" fill="none" stroke="#214257"/>'+
   '<text x="21" y="16">Sobradinho · RS</text><text x="200" y="16">N ↑</text>'+chart+
   '<g transform="translate(232 47)"><text fill="#9ab5c8">FIELD ID</text><text y="21" fill="#fff">'+t.key+'</text><text y="68" fill="#ffb671">● 2 conflict</text><text y="90" fill="#75dcc5">● 11 agree¹</text><text y="112" fill="#9badc1">● 6 others</text><path stroke="#97b2c9" stroke-width="2" d="M0 248h54"/><text y="265">≈10 km</text></g></svg>'
  return h(t.key+' · '+(t.key==='MM-0127'?'Garimpo Billig':t.town))+
   (t.result==='Conflict'?warn('The printed survey says active. The national service says inactive. Neither dates a closure.'):'')+
   grid([['Field setting',t.exposure],['Survey point',t.lat+'°, '+t.lon+'°'],['Listed accuracy',t.error],['Materials',t.materials],
    ['Table 6',t.printed],['National service',[t.service,t.reason].filter(Boolean).join(' · ')],['Comparison',t.result]])+
   (t.result==='Conflict'?p(jump('boundary/'+t.key,'Show nearby title boundaries')):'')+
   (t.key==='MM-0127'?p('The report names MM-127 twice. Only MM-0127 matches after removing zero padding. Figures 61–63 show an open pit and geodes in its face. '+
     src(report,65,'Name')+' · '+src(report,67,'Face')+' · '+jump('growth/G2','Two host samples'))+
     p('Angico’s printed point is 3.7981 km away. Nothing ties that amethyst to this working. '+go('artigas/brazil/BRG-1','Inspect Angico')):'')+
   (u?p(gotoStation(t.station)+' · '+(u.hold?'Held':pin(u))):p('The original outcrop type is a hillside. It stays off the GPS working layer.'))+
   (sampled?p(jump('rocks/'+sampled.lab,'Open '+sampled.lab+' rock chemistry')):'')+
   view+p('¹ Agreement on active versus inactive only. Three fields lack national activity and three lack a mineral row. Nearby points can overlap at this scale.')+
   grid([['Report rows',t.print_rows],['Outcrop DBF',t.station_row],['Mineral DBF',t.ore_row],['Field notes',t.observations]])+
   p(src(report,64,'Table 6 · printed p. 63')+' · '+src('sig_sobradinho_vr.zip',0,'Survey GIS')+' · '+file('sheet','Crosswalk')+(t.occurrence?' · '+occ(t.occurrence):''))
 }
 function rock(t){
  const rows=d.rocks.filter(r=>r.lab===t.lab)
  const station=d.sheet.find(r=>r.station===t.station)
  return h(t.lab+' · '+t.field)+p('Volcanic rock · Acme, Vancouver. The report describes ICP-MS routines 4A and 4B. No fluid composition can be inferred from these bulk values.')+
   (t.station?p('Field label '+esc(t.archive)+' · station '+t.station+(station?' · '+jump('sheet/'+station.key,'Compare this quarry'):'')):
    warn('The sample suffix differs from the survey field. Candidate '+t.candidate+' lists '+t.archive+'. No assignment.'))+
   p(src(report,43,'Table 3 · column '+t.column)+' · '+src(report,42,'Methods')+' · '+file('rocks','All 530 cells'))+
   warn('Two rows print Ni. Both are kept with row numbers. Oxides are percentages. Trace units are unstated in this table.')+
   grid(rows.map(r=>[r.row+' · '+r.label,r.value]))
 }

 function review(t){
  const u=by.get('AFB-'+t.station)
  return h('Occurrence '+t.occurrence+' · '+t.field)+p(esc(t.decision))+
   (u?p(gotoStation(t.station)+(u.hold?'':' · '+pin(u))):warn('No outcrop returned by the ID query. The original occurrence remains available.'))+
   grid([['Station',t.station],['Exposure',t.exposure],['Position method',t.method],['Register',t.file],['Object ID',t.objectid],['Basis',t.evidence]])+
   p(occ(t.occurrence)+' · '+file('review','827 decisions'))+
   p('514 records refer to 513 eligible GPS stations. One pair shares a station. Another 60 use map positions, one differs by municipality, and 252 have no returned station.')+aside()
 }
 function coverage(t){
  const ex=[...by.values()].find(r=>!r.hold&&r.uf===t.key)
  return h(t.key==='BR'?'Brazil · field coverage':'Federal unit · '+t.key)+
   grid([['Survey stations',t.screened],['Already linked',t.core],['Held',t.held],['On this layer',t.mapped],['Distinct positions',t.unique],
    ['Field note present',t.with_note],['Photo catalogue',t.illustrated],['Earlier review',t.description_review],
    ['No occurrence ID',t.no_occurrence],['Beyond 1 km',t.beyond],['Inside a title',t.in_title],['Beyond but inside',t.missed],['Outside both',t.outside_both]])+
   (ex?p(gotoStation(ex.station)):'')+p('Brazil’s existing inventory holds '+esc(d.country.public_records)+' records. These are separate observation sites. The 1 km test counts stations without a nearby inventory position, including extra positions.')+
   p('The new layer requires a GPS station inside the matching municipality. All 781 gallery records are held. A gallery code alone cannot tell us its purpose.')+
   p('Across Brazil, 96 distant stations fall inside a surveyed title. '+anchor('brtitles','See those 96')+' · '+anchor('bropen','Inspect the remaining 2,402')+' · '+jump('boundary/MM-0127','Two close boundaries'))+
   aside()+p(file('coverage','All federal units')+' · '+file('nearby','Every nearby position'))
 }
 function fluid(t){
  const ap=t.key.startsWith('AP50'), checks=d.fractions.filter(q=>q.key===t.key)
  const desc=ap?t.origin:({a:'Parallel to c',b:'Not parallel to c',c:'Random, irregular',d:'Healed fracture'})[t.group_type[1]]
  return h((ap?'Antônio Pereira · ':'Capão do Lana · ')+t.key)+
   (ap?p('Topaz AP50 · '+desc+'. The study tabulates later fluids. Its primary aqueous inclusions lack equivalent rows.')+
    p(gotoStation('507107')+' · '+anchor('mine/SGB-74952','District reference')+'. Trying UTM 23S, WGS 84 gives '+Math.round(d.trial.km*1000)+' m from MF-0634. The printed pair lacks an explicit datum and zone. The sampling face is unknown. '+src('study4.pdf',2,'Location')):
    p('Topaz · '+desc+'. A letter describes texture, a number groups samples. Neither gives a dated sequence. No station assigned.'))+
   p(jump('test/'+t.key,'Replay the salinity calculation')+' · '+jump('growth/'+(ap?'G8':'G6'),'Growth evidence'))+
   grid([...(ap?[['Phases at 25 °C',t.phases25],['Eutectic °C',t.Te_C],['Ice melting °C',t.Tfg_C]]:[['CO₂ volume %',t.VCO2_percent]]),
    ['CO₂ melting °C',t.TfCO2_C],['CO₂ homog. °C',t.ThCO2_C],['Clathrate melt °C',t.TmCl_C],
    ...(!ap?[['Clathrate mean °C',t.TmCl_average_C],['Total range¹ °C',t.total_range_C],['Total mode °C',t.total_mode_C],['Mode phase',t.phase],
     ['CO₂-rich g/cm³',t.dCO2],['H₂O-rich g/cm³',t.dH2O]]:[]),
    ['Bulk g/cm³',t.density],['X H₂O',t.XH2O],['X NaCl',t.XNaCl],['X CO₂',t.XCO2],['wt% NaCl equiv.',t.salinity],...(!ap?[['Table III mean',t.average_salt]]:[])])+
   (checks.some(r=>r.closure!=='Closes')?warn('One or more endpoint sums need review. '+(t.key==='CL-2c'?'The first printed CO₂ fraction exceeds 1.':'No endpoints were changed.')):'')+
   p('Slash pairs retain printed order. A dash means unavailable. Mole fractions, density and salinity are calculated.')+
   (ap?p('The authors infer Na and Ca salts from phase behaviour. Neither ion has an individual assay here. '+src('study4.pdf',3,'Table 2')+' · '+src('study4.pdf',4,'Table 3')+' · '+file('AP50','Values')):
    p('¹ Table I repeats a CO₂ heading over the high-temperature column. We read it as total from the adjacent mode and text. Group 3 starts at 6.51 in the prose and 6.81 in Table II. '+src('study2.pdf',4,'Table I')+' · '+src('study2.pdf',5,'Tables II–III')+' · '+src('study2.pdf',8,'Text')+' · '+file('capao','Values')))
 }
 function test(t){
  const rows=d.fractions.filter(r=>r.key===t.key)
  const bars=q=>{
   const pair=(s,k,c,y)=>'<text x="10" y="'+y+'">'+s+'</text><rect x="99" y="'+(y-9)+'" height="8" rx="3" fill="'+c+'" width="'+(+q[k]*10)+'"/><text x="263" y="'+y+'">'+(+q[k]).toFixed(3)+'</text>'
   return h(t.key+' · '+q.side)+
    '<svg viewBox="0 0 324 118" role="img" aria-label="Printed and calculated salinities"><text x="10" y="18" fill="#a8bac9">NaCl equivalent · wt%</text>'+
    pair('Printed','printed','#bcd3ff',46)+pair('Full X','formula','#ffb678',73)+pair('Half X','half','#52dbc2',100)+'</svg>'+
    grid([['X H₂O / salt / CO₂',[q.water,q.salt,q.carbon].join(' / ')],['Sum',q.total],['Closure',q.closure],
          ['Within rounding',q.half_rounding==='1'?'Half X':q.formula_rounding==='1'?'Full X':'Neither']])+
    (q.closure!=='Closes'?warn('The mass ratio uses just salt and water. Agreement cannot repair an inconsistent triple.'):'')
  }
  return p(jump('fluids/'+t.key,'Read the measured phase changes'))+rows.map(bars).join('')+
   h('What was counted?')+p('For water fraction W and salt fraction S, use 100 × 58.44 S / (18.01528 W + 58.44 S). Exclude CO₂. Repeat with S/2 to test a count of separate ions.')+
   p('All three AP50 groups fit the half fraction within printed rounding. At Capão do Lana, 17 of 24 endpoint tests fit the full fraction, including one with an impossible CO₂ value. Endpoints are paired by print order only.')+
   p('An example of FLUIDS input lists separate ions. This is a possible convention. The AP50 input file is unavailable. '+src('thesis.pdf',198,'ISOC example')+' · '+file('fractions','27 calculations'))
 }
 function growth(t){
  const sheet=t.related.startsWith('MM')
  return h(t.place)+p(esc(t.kind))+'<div class="fbPair">'+esc(t.first)+'<br>·<br>'+esc(t.second)+'</div>'+
   p(esc(t.reading))+p(src(t.file,+t.page,t.locator)+' · '+jump((sheet?'sheet/':'fluids/')+t.related,'Related evidence'))+
   p(file('growth','All observations'))
 }
 const labs=d.rocks.filter(r=>r.row==='1').map(r=>({...r,key:r.lab}))
 const fluids=[...d.AP50,...d.capao]
 const tabs={
  sheet:['Survey',d.sheet,t=>t.town,sheet,'MM-0127'],
  boundary:['Titles',d.sheet.filter(t=>t.result==='Conflict'),t=>t.town,boundary,'MM-0127'],
  stations:['Station',[...by.values()],t=>t.uf+' · '+t.title,station,'AFB-313895'],
  review:['Decisions',d.review.map(t=>({...t,key:t.occurrence})),t=>t.decision,review,'70382'],
  coverage:['Coverage',d.coverage,t=>t.mapped+' mapped',coverage],
  rocks:['Rocks',labs,t=>t.field,rock,'JCC-805'],
  fluids:['Inclusions',fluids,t=>t.origin||'Capão do Lana',fluid],
  test:['Salinity',fluids,t=>t.origin||'Capão do Lana',test],
  growth:['Growth',d.growth,t=>t.place,growth]
 }
 const [tab='sheet',id]=focus?focus.split('/'):[]
 const [label,list,name,render,first]=tabs[tab]||tabs.sheet
 const current=list.find(t=>t.key===(id||first))||list[0]
 $('shBook').innerHTML='<style>#fbPanel{overflow-wrap:anywhere}#fbPanel nav{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}#fbPanel .inlineButton{max-width:100%;height:auto;text-align:left;white-space:normal}#fbPanel :is(input,select){max-width:100%;box-sizing:border-box;width:100%;padding:7px}#fbPanel table{width:100%;min-width:0;table-layout:fixed}#fbPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#fbPanel th{width:44%}#fbPanel svg{display:block;width:100%;max-width:420px;height:auto;background:#091c2b;border-radius:8px;fill:#d2e1ef;stroke:none;font:12px system-ui}#fbPanel .fbPair{text-align:center;background:#102936;line-height:1.45;color:#b2ffeb;padding:13px;border-left:2px solid #69dfca}</style>'+
  '<section id="fbPanel"><h3>Brazil · At the working face</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join(' ')+'</nav>'+
  (list.length>150?'<label>Find a record<input type="search" id="fbFind" placeholder="ID, field or place"></label>':'')+
  '<div id="fbChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="fbPrev">← Previous</button><button class="inlineButton" id="fbNext">Next →</button></nav><div id="fbRead"></div>'+
  p(link(repo+'Faces.md','Methods and limits')+' · '+file('sources','Original files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 const prev=$('fbPrev'),next=$('fbNext')
 function draw(idx){
  const t=filtered[idx],lo=Math.max(0,Math.min(idx-45,filtered.length-100))
  prev.disabled=idx===0;next.disabled=idx>=filtered.length-1
  if(!t){$('fbChoose').innerHTML='No matching record';$('fbRead').innerHTML='';return}
  const choices=filtered.slice(lo,lo+100)
  $('fbChoose').innerHTML=pick('fbPick',label+' · '+(idx+1)+' / '+filtered.length,choices.map(q=>[q.key,q.key+' · '+name(q)]),t.key)
  const sel=$('fbPick')
  sel.onchange=()=>draw(lo+sel.selectedIndex)
  prev.onclick=()=>draw(idx-1)
  next.onclick=()=>draw(idx+1)
  $('fbRead').innerHTML=render(t)+p(anchor('registers/faces/'+tab+'/'+t.key,'Link to this reading'))
 }
 if(list.length>150)$('fbFind').oninput=e=>{
  const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  const q=norm(e.target.value).trim()
  filtered=list.filter(t=>norm([t.key,t.station,t.occurrence,t.municipality,t.field,t.uf,t.substances,t.rocks,t.note,t.kind,t.decision,t.title].join(' ')).includes(q))
  draw(0)
 }
 draw(list.indexOf(current))
}
