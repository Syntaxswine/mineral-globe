// A survey map can preserve the location of a symbol long after its site key is lost.
const lakeLayer=(()=>{
 // Study tables load asynchronously. Read the data only after prepare().
 const byId=new Map(),boxes=new Map(),near=new Map()
 const tests={'':'All Tanzania map references',tzPits:'AngloGold · pit areas',tzAreas:'IPIS · symbol groups',tzGold:'IPIS · gold',tzLime:'IPIS · limestone',tzDiamond:'IPIS · diamond',tzSalt:'IPIS · salt',tzOther:'IPIS · other',tzSensitive:'IPIS · grouping changes',tzAssess:'IPIS · assessment in box'}
 const areaName=t=>[t.material,t.district||'Shoreline',t.key].join(' · ')
 const sensitive=t=>+t.split_count>1||+t.coarse_members>1
 const tab=t=>t.width?'areas':'pits'
 function add(rows){
  const d=lakeData
  byId.clear();boxes.clear();near.clear()
  for(const t of [...d.areas,...d.pits]){
   if(t.hold)continue
   byId.set(t.key,t)
   near.set(t.key,d.near.filter(r=>r.key===t.key))
   if(t.width){
    const {west:w,south:s,east:e,north:n}=t
    boxes.set(t.key,[[w,s],[e,s],[e,n],[w,n],[w,s]].map(([x,y])=>xyz([+x,+y])))
   }
   rows.push([+t.lon,+t.lat,t.name||areaName(t),'Tanzania',t.material,'',t.width?'IPIS · map ink':'Geita · pit plan',t.key])
  }
 }
 function passes(k,v){
  const t=byId.get(k)
  if(!v)return true
  if(v==='tzPits')return !t.width
  if(!t.width)return false
  if(v==='tzAreas')return true
  if(v==='tzSensitive')return sensitive(t)
  if(v==='tzAssess')return near.get(k).some(r=>r.in_ink_box==='yes')
  return t.material===({tzGold:'Gold',tzLime:'Limestone',tzDiamond:'Diamond',tzSalt:'Salt',tzOther:'Other'})[v]
 }
 function words(k){
  const t=byId.get(k)
  return [k,t.district,t.raw_district,t.material,t.name,t.history,t.width?'IPIS':'AngloGold Geita',...near.get(k).map(r=>r.record)].join(' ')
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.save();c.lineWidth=1.3;c.strokeStyle='#6ce6da';c.setLineDash([3,3]);c.beginPath()
  for(const i of result){
   const ring=boxes.get(rows[i][7])
   if(!ring)continue
   let pen=false
   for(const p of ring){
    if(dot(p,Z)<=.005){pen=false;continue}
    const x=x0+R*dot(p,X),y=y0-R*dot(p,Y)
    if(pen)c.lineTo(x,y);else c.moveTo(x,y)
    pen=true
   }
  }
  c.stroke();c.restore()
 }
 const button=(k,label)=>'<button class="mineAction" data-sh="lake/'+esc(k)+'">'+esc(label)+' ↗</button>'
 function back(id){
  const d=lakeData
  if(id==='AFR-TZA007'||id==='COM00446.00')return button('pits/TZM-208','Compare Geita pit areas & quartz')
  if(id==='TDF-1'||id==='TDF-2')return button('areas/'+(id==='TDF-1'?'TZM-091':'TZM-081'),'Read the diamond symbols')
  return (id==='TSP-7038'?button('pits/TZM-201','Compare the later pit'):'')+d.near.filter(t=>t.record===id).map(t=>button('areas/'+t.key,'Compare map ink · '+t.key)).join('')
 }
 function card(k){
  const d=lakeData
  const t=byId.get(k)
  return '<h3>'+esc(t.width?'Northwest Tanzania · IPIS':'Geita · AngloGold Ashanti')+'</h3><p>'+esc(t.name||areaName(t))+'</p><p>'+
   (t.width?esc(d.credit)+'. January 2019. Dashes trace the printed mark extent. Several mining or processing sites may overlap. No individual pit identified. '+link(d.urls['tza-map.png'],'Map · large PNG'):
    'Gold · pit area on the 2025 company plan. '+esc(t.history)+' Alternative datum shifts this reference '+t.shift_m+' m. '+link(d.urls['geita25.pdf']+'#page=23','Fig. 3.2'))+
   '</p>'+button(tab(t)+'/'+k,t.width?'See map scale and comparison':'Read the history & grid')
 }
 return {add,draw,words,passes,tests,card,back,areaName,sensitive,has:k=>byId.has(k)}
})()
function lakeView(focus,{go,repo,pick}){
 const d=lakeData,[tab='fields',id]=focus?focus.split('/'):[]
 const jump=(k,l,on=false)=>go('lake/'+k,l,on),map=(k,l)=>go('map/'+k,l+' ↗')
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>',lead=s=>'<h4>'+esc(s)+'</h4>'
 const file=(k,l)=>link(repo+'Lake-'+k+'.csv',l)
 const pdf=(k,n,l)=>link(d.urls[k+'.pdf']+'#page='+n,(l||k)+' · PDF '+n)
 const thesis=n=>pdf('geita',n,'Van Ryt'),plan=n=>pdf('geita25',n,'AngloGold')
 const grid=rows=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v||'—'))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(title,h,a)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;border-radius:10px;background:#071a26;fill:#d0ddeb;font:11px system-ui">'+a+'</svg>'
 const tt=(x,y,s)=>'<text x="'+x+'" y="'+y+'">'+esc(String(s))+'</text>'
 const dot=(x,y,r,fill)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"/>'
 const earth='<a href="#lake">Browse both maps on Earth ↗</a>'
 function areas(t){
  const hits=d.near.filter(r=>r.key===t.key)
  const codes=[['gold_plain','Gold'],['gold_cyanide','Gold · cyanide'],['gold_mercury','Gold · mercury'],['limestone','Limestone'],['diamond','Diamond'],['salt','Salt'],['other','Other']]
  const key=t.key==='TZM-091'?'TDF-1':t.key==='TZM-081'?'TDF-2':''
  const x=v=>16+(v-29.5)*52,y=v=>20+(-1.25-v)*45
  return lead(lakeLayer.areaName(t))+
   svg('Printed symbol groups in northwest Tanzania. Gold in amber, other commodities in mint. Selected group circled.',224,
    tt(8,15,'N ↑  ·  Jan 2019')+d.areas.map(a=>dot(x(a.lon),y(a.lat),2,a.hold?'#b68a99':a.material==='Gold'?'#ffc16d':'#87e7cf')).join('')+
    '<circle cx="'+x(t.lon)+'" cy="'+y(t.lat)+'" r="6" fill="none" stroke="white" stroke-width="2"/>'+tt(12,215,'Gold in amber · other materials in mint'))+
   (t.hold?warn('Held · '+t.hold):map(t.key,'View symbol extent'))+
   p(esc(d.credit)+'. The box encloses ink on a survey map. Extraction and processing can share one symbol. No present activity or site identity inferred.')+
   grid([['Upper left · px',t.px+', '+t.py],['Width × height',t.width+' × '+t.height+' px'],['Box diagonal',(+t.diagonal_m/1000).toFixed(2)+' km'],['Group at 1 px',t.split_count+' part(s)'],['Group at 4 px',t.coarse_members+' joined group(s)'],['Midpoint district',t.raw_district],['Rounded marker',t.district],...codes.filter(([k])=>+t[k]).map(([k,l])=>[l,t[k]+' pixels'])])+
   (t.district!==t.raw_district?warn('Rounding the label changes the district. Neither district is verified for this site.'):'')+
   p('The default grows the coloured pixels by two pixels before grouping. '+(lakeLayer.sensitive(t)?'This group changes when that tolerance moves.':'The grouping persists at one and four pixels. Hidden symbols remain possible.'))+
   (key?p(map(key,'Earlier diamond area · same mark')):'')+
   lead('Independent pollution assessments')+
   p(hits.length?hits.map(u=>map(u.record,u.record)+' · '+(u.in_ink_box==='yes'?'inside':'~'+u.edge_gap_m+' m outside')).join('<br>'):'No mapped assessment in the box or within the 1 km comparison screen.')+
   p('A location match cannot identify a chemical user. '+file('near','38 comparisons'))+
   p(link(d.urls['tza-map.png'],'Original map · large PNG')+' · '+file('key','Colour key')+' · '+jump('survey','Recount the survey'))
 }
 function pits(t){
  const land=d.land.find(a=>a.key===t.key),near=d.assessment.find(a=>a.key===t.key)
  const x=a=>14+(+a.easting-393000)*.0105,y=a=>126-(+a.northing-9680000)*.012
  return lead(t.name)+svg('Geita pit references on the mine grid, west to east',156,
   tt(11,16,'N ↑   Geita · gold')+d.pits.map(a=>dot(x(a),y(a),a===t?5:3,a===t?'#ffc16d':'#82e0d7')).join('')+tt(11,147,'Nyamulilima')+tt(235,147,'Kukuluma'))+
   map(t.key,'View pit area')+p(esc(t.history))+
   p('The 2025 report describes one operating open pit and three underground mines. A tan patch can be historical. '+plan(13)+' · '+plan(29)+' · '+plan(t.page))+
   grid([['Fig. 3.2 · pixel',t.px+', '+t.py],['Metre grid · E, N',t.easting+', '+t.northing],['Arc 1960 → WGS84',t.lat+'°, '+t.lon+'°'],['If WGS84 grid',t.alt_lat+'°, '+t.alt_lon+'°'],['Displacement',t.shift_m+' m'],['Maus · Arc',land.arc||'No hit'],['Maus · alternative',land.alternative||'No hit']])+
   (t.plan_difference_m?p('Figure 6.19 · '+t.plan_difference_m+' m between selected points in the two plans. Different points can lie in the same pit.'):'')+
   p('UTM 36S on Arc 1960 is documented for drill collars. The overview names geographic coordinates, yet this plan prints metre ticks. Its datum remains conditional. '+plan(20)+' · '+plan(23)+' · '+plan(65))+
   lead('Nearest of 88 assessment points')+
   p(map(near.record,near.record)+' · '+esc(near.name)+' · about '+near.arc_m+' m from the pit label or '+near.alternative_m+' m with the alternative grid. '+link(near.source,'2018 report'))+
   (t.key==='TZM-201'?warn('This artisanal assessment predates the April 2021 start of the open pit. Proximity cannot establish the same working.'):p('The two positions do not establish identity.'))+
   p(link(land.source,'Maus et al. 2022')+' · '+link(land.license,'CC BY-SA 4.0')+' · '+file('land','Containment only'))+
   p(jump('annual','Production by year')+' · '+jump('sample/G05','Where was the sample?')+' · '+map('AFR-TZA007','Operation'))
 }
 function annual(t){
  const max=Math.max(...d.annual.map(v=>+v.ounces))
  return lead(t.year+' · Geita operation')+svg('Annual gold production in troy ounces from 2000 to 2025',136,
   d.annual.map((a,i)=>'<rect x="'+(9+i*11.65)+'" y="'+(112-91*a.ounces/max)+'" width="9" height="'+91*a.ounces/max+'" fill="'+(t===a?'#ffc16d':'#55aeae')+'"/>').join('')+
   tt(8,14,'Peak · '+max.toLocaleString('en-US')+' oz')+tt(8,128,'2000')+tt(140,128,t.year)+tt(284,128,'2025'))+
   grid([['Milled tonnes',t.tonnes],['Grade · g/t Au',t.grade_g_t],['Recovery · %',t.recovery_pct],['Gold · oz',t.ounces]])+
   p('Table 5.1 · 128,577,368 tonnes and 12,568,908 oz across 26 years. Both sums agree. The table cannot divide this gold among pits. '+plan(t.page))
 }
 function survey(t){
  return lead(t.group+' · '+t.name)+grid([['Sites',t.sites],['Rainy season workers',t.rainy],['Dry season workers',t.dry]])+
   p('The project page gives both 450 and 447. Three groupings in the table each total 447 sites, including 131 processing only. The same table is repeated across editions.')+
   warn('Rainy season rows sum to 70,569 workers. The preceding text gives 64,618. The gap of 5,951 is unresolved.')+
   p(link(d.urls['overview.html'],'IPIS overview')+' · '+pdf('tzsurvey',25,'January table')+' · '+pdf('june',24,'June text'))+
   p(esc(d.credit))
 }
 function fields(t){
  const two=t.fluid==='2b',tag=two?'Microfractures':'Vein growth'
  const x=(a,b)=>160+(a-t.apex-(+t.right/2 + +t.left/2-t.apex)*(b-25)/705)*286/(t.right-t.left)
  const y=b=>28+(b-25)*.322
  const point=(a,b)=>x(+a,+b)+','+y(+b)
  const end=f=>160+(f-.5)*286
  const shape=d.fields.filter(a=>a.fluid===t.fluid&&a.outline).map(a=>'<polygon points="'+a.outline.split(' ').map(v=>point(...v.split(','))).join(' ')+'" fill="'+(a.field==='High'?'#247c81':'#517099')+'" stroke="#85d2cd"/>').join('')
  return lead(tag+' · '+t.fluid+' · '+t.field)+
   svg('Water, calcium chloride and sodium chloride. Gold point marks the selected upper salt ratio.',286,
     '<path d="M160 28L17 255H303Z" fill="#112b40" stroke="#aacadc"/>'+shape+
     '<path d="M160 28L'+end(.45)+' 255M88.5 141.5H231.5" stroke="#ffe3ab" stroke-dasharray="4 3"/>'+
     '<path d="M160 28L'+end(t.f_max)+' 255" stroke="#ffbe62" stroke-width="1.5"/>'+
     dot(x(+t.x,+t.y),y(+t.y),4,'#ffbe62')+tt(148,18,'H₂O')+tt(8,271,'40% CaCl₂')+tt(249,271,'40% NaCl')+tt(8,138,'20% total')+tt(111,281,'0.45')+tt(225,44,'f = '+(+t.f_max).toFixed(3)))+
   p('Amber marks the largest NaCl share of total salt in the selected fill. Dashed guides show a share of 0.45 and 20 wt% total salt. The low-salt strip and hatching are omitted.')+
   grid([['Type '+t.fluid,t.domain==='All'?'Full field':'Above 20 wt%'],['Salt in fluid · wt%',t.salt_min+'–'+t.salt_max],['NaCl share',t.f_min+'–'+t.f_max],['Pixel at maximum',t.x+', '+t.y],['Move it ±3 px',t.local_low+'–'+t.local_high],['Caption limit',t.caption_max||'No limit stated']])+
   p('The printed high-salinity limits depend on assuming a common parent salinity. They describe a field, not an individual assay. With that assumption, the vein field falls wholly below 0.45. The microfracture field crosses it.')+
   warn('Table 5.1 starts at 0.55 and 0.45. Results say below 0.45. Summaries say above 0.45. No recipe correction follows.')+
   p(thesis(137)+' · '+jump('statements','Read each statement')+' · '+jump('fields/'+(two?'3b':'2b')+'-High','Compare the other stage'))
 }
 function statements(t){
  return lead(t.passage)+p('NaCl / (NaCl + CaCl₂) by mass · <b>'+esc(t.printed)+'</b>')+
   p('The two table ranges refer to whole aqueous types. The inequalities and conditional figure maxima concern high-salinity brines. Repetition in the abstract and conclusions is one source.')+
   p(thesis(t.page)+' · '+jump('fields/'+(['T04','T07','T08'].includes(t.key)?'3b':'2b')+'-High','Check the plotted constraint'))
 }
 function bins(t){
  const set=d.bins.filter(a=>a.figure===t.figure),max=Math.max(...set.map(a=>+a.count)),n=set.reduce((a,b)=>a+ +b.count,0),w=298/set.length
  const unit=t.parameter==='Tm ice'?'Final ice melting':'Aqueous homogenisation'
  return lead('Fig. '+t.figure+' · '+unit)+svg(t.figure+' · '+unit+' histogram',151,
    set.map((a,i)=>'<rect x="'+(11+i*w)+'" y="'+(120-90*a.count/max)+'" width="'+(w-2)+'" height="'+(1+90*a.count/max)+'" fill="'+(t===a?'#ffbe62':'#67cabb')+'"/>').join('')+
    tt(11,16,max+' at peak')+tt(229,16,n+' plotted')+tt(10,139,set[0].low_C+'°C')+tt(277,139,set.at(-1).high_C+'°C'))+
   p('Type '+t.fluid+' · '+t.low_C+' to '+t.high_C+' °C · <b>'+t.count+' of '+n+'</b>')+
   p('Image '+t.xref+' · column '+t.column+' · '+(t.baseline-t.top)+' px at '+t.pitch+' px per count. Stacked colours pooled.')+
   warn('42 and 101 ice observations, versus 29 and 76 homogenisation observations. Bar counts cannot reconstruct paired measurements. The plotted ends also differ from the text.')+
   p(thesis(t.page)+' · '+jump('fields/'+t.fluid+'-High','Salt field for this stage'))
 }
 function assays(t){
  const v=d.assays.filter(a=>a.key===t.key)
  return lead(t.host+' · '+t.label)+p(esc(t.texture)+' · mean in ppm · solid mineral')+
   grid(v.map(a=>[a.element,a.ppm]))+
   warn('Laser ablation of solids. These averages cannot supply dissolved concentrations in a fluid recipe. bdl means below detection.')+
   p('Table 4.2 switches from Ti in magnetite to Se in sulfides. Each row follows its own header. '+thesis(103)+' · '+jump('sample/'+(t.key==='S06'?'G07':'G04'),'Check the section'))
 }
 const tabs={
  fields:['Salt fields',d.fields,t=>t.fluid+' · '+t.field+' · '+t.domain,fields],
  statements:['Conflicts',d.statements,t=>t.passage,statements],
  bins:['Ice & heat',d.bins,t=>t.low_C+' to '+t.high_C+' °C · '+t.count,bins,'5.8E-4'],
  sample:['Sample trail',d.sample,t=>t.sample,t=>lead(t.sample)+p(esc(t.evidence))+warn(t.limit)+p(esc(t.locator)+' · '+thesis(t.page)+' · '+jump('assays/S07','Check the pyrite')+' · '+jump('growth/R4','Sequence')),'G05'],
  growth:['Overprints',d.growth,t=>t.later,t=>lead(t.earlier+' → '+t.later)+p(esc(t.locator))+warn(t.limit)+p(thesis(t.page)+' · '+jump('sample/G05','Compare sample labels'))],
  assays:['Solid assays',d.assays.filter(t=>t.slot==='1'),t=>t.host+' · '+t.label+' · '+t.texture,assays,'S07'],
  pits:['Pit plans',d.pits,t=>t.name,pits,'TZM-208'],
  annual:['Gold output',d.annual.map(t=>({...t,key:t.year})),t=>t.ounces+' oz',annual,'2025'],
  areas:['Survey map',d.areas,t=>t.material+' · '+(t.hold||t.district),areas,'TZM-052'],
  survey:['Site totals',d.survey.map(t=>({...t,key:t.name})),t=>t.sites+' sites',survey,'Processing']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,rows,desc,fn,start]=tabs[tab],chosen=rows.find(t=>t.key===id)||rows.find(t=>t.key===start)||rows[0]
 $('shBody').innerHTML='<section id="lakePanel" style="overflow-wrap:anywhere"><h3>Tanzania · From map to microscope</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  p(earth+' · <a href="#tanzania/geita">Earlier Geita evidence ↗</a>')+
  pick('lakeEntry',label,rows.map(t=>[t.key,t.key+' · '+desc(t)]),chosen.key)+'<div id="lakeReading"></div>'+
  p(link(repo+'Lake.md','Methods & limits')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('lakeEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('lakeReading').innerHTML=fn(t)+p(file(tab,'Data table')+' · <a href="#registers/lake/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
