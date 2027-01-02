// Keep land references out of the mine totals. Never map the research drill hole as a mine.
const bellevueLayer=(()=>{
 function add(dest,rows){
  for(const t of bellevueData.tests)if(t.site){
   const name=t.name+' · '+t.tag
   const words=[t.site,t.name,t.code,t.commodity,t.farms,t.district,t.id,t.oid,t.tag,'South Africa'].join(' ')
   dest.set(t.site,{code:'ZA',entry:t,words})
   rows.push([+t.lon,+t.lat,name,'South Africa',t.commodity,'','D1 · portion interior',t.site])
  }
 }
 function card({entry:t}){
  return '<h3>'+esc(t.name)+'</h3><p>'+esc('D1 '+t.code+' · '+t.commodity)+'</p><p>'+esc(t.listed)+
   '<br>Parcel interior. The footprint may belong to a different operation.</p>'+
   '<button class="mineAction" data-sh="bellevue/land/'+t.key+'">Inspect the overlap ↗</button>'
 }
 return {add,card,passes:(v,k)=>!!v?.entry?.site&&v.entry.site.startsWith('BVP-')&&(k==='dZAland'||k==='dZAold'&&!!v.entry.prior)}
})()

function bellevueView(focus,{go,pick,repo}){
 const d=bellevueData,land=d.tests.filter(t=>t.site)
 const jump=(k,s,on)=>go('bellevue/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Bellevue-'+k+'.csv',s)
 const source=(f,label)=>link(d.sources.find(t=>t.file===f).url,label)
 const page=(n,s='PDF '+n)=>link(d.sources[0].url+'#page='+n,s)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#c7ddea',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const label=k=>k.replace('.','-')
 const associated=(a,k)=>a.filter(t=>t.depth===k)
 const teal='#76e8d2',gold='#ffbc68'
 function plan(q){
  const set=land.filter(t=>t.code===q.code&&t.parent===q.parent).map(t=>d.maps[t.key])
  const m=d.maps[q.key],points=set.flatMap(a=>a.outline.flat())
  const x=points.map(p=>p[0]),y=points.map(p=>p[1]),minX=Math.min(...x),maxX=Math.max(...x),minY=Math.min(...y),maxY=Math.max(...y)
  const scale=Math.min(274/(maxX-minX),164/(maxY-minY))
  const pos=([a,b])=>[155+scale*(a-(maxX+minX)/2),98-scale*(b-(maxY+minY)/2)].map(v=>v.toFixed(2))
  const path=(rings,c,edge)=>'<path fill-rule="evenodd" d="'+rings.map(r=>'M'+r.map(pos).join('L')+'Z').join('')+'" fill="'+c+'" stroke="'+edge+'"/>'
  const draw=a=>path(a.outline,'#183f4e','none')+path(a.cover,a===m?gold:'#796954','none')+path(a.outline,'none',a===m?teal:'#7397a6')
  const [u,v]=pos(m.point)
  const bar=[5000,2000,1000,500,200,100,50,20,10,5,1].find(v=>v*scale<=95)
  return svg('Portion outline, intersecting footprint and parcel marker. Grid north up.',310,220,
   set.filter(a=>a!==m).map(draw).join('')+draw(m)+'<circle fill="white" stroke="#011421" stroke-width="2" cx="'+u+'" cy="'+v+'" r="4"/>'+
   txt(290,22,'N ↑',teal,'end')+'<path stroke="white" d="M14 199v5h'+(scale*bar)+'v-5"/>'+txt(21+scale*bar,208,bar+' m')+txt(294,208,'UTM '+(m.zone-32700)+'S',teal,'end'))+
   p('<span style="color:'+teal+'">Outline</span> · <span style="color:'+gold+'">footprint overlap</span> · white dot inside the parcel. '+(m.pin_inside?'The dot falls in the overlap.':'The dot falls outside the overlap.')+(set.length>1?' Related portions are dimmed.':''))+
   p('Simplified for display. The overlap may include waste or infrastructure. '+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner, v2')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0'))
 }
 function parcel(t){
  const ret=d.returns.filter(a=>a.id===t.id),peers=d.tests.filter(a=>a.code===t.code&&a.key!==t.key)
  const spans=d.intersections.filter(a=>a.key===t.key)
  return h(t.name)+p(esc(t.district+' · D1 '+t.code+' · '+t.commodity))+
   (t.site?p(anchor('mine/'+t.site,'Locate the parcel ↗'))+plan(t):warn('Held · '+t.hold))+
   (t.code==='11879'?p('Rietvlei Quarry lists brick clay and shale. The two adjoining portions both intersect TW-50077. The coal property called Rietvlei in Mpumalanga lists different land. '+go('veld/sites/ZAC-632','Check the coal survey')):'')+
   (t.prior?p('Earlier screen · '+esc(t.prior)+'. '+go('reefmap/parcels/'+t.code,'Inspect the earlier keys')):'')+
   (t.site&&t.prior?warn('The parent key begins 0000. The portion has a different prefix. The 21-character survey identifier resolves this search.'):'')+
   grid([['Directory row',t.row],['All listed land',t.farms],['Part '+t.part,t.listed],['Parent',t.parent_key],['Number basis',t.syntax],['Trial ID',t.id],['Codes citing ID',t.codes],['Survey results',t.matches],
    ...(ret.length===1?[['Portion',t.tag],['Area · km²',t.km2],['Within parent · %',t.inside_pct],['Union · ha',t.ha]]:[]),...spans.map(a=>[a.footprint,a.ha+' ha'])])+
   p('A number following a farm is a search hypothesis. A boundary cannot identify an entrance, operator or activity date.')+
   (peers.length?h('Other tests for D1 '+t.code)+p(peers.map(q=>jump((q.site?'land/':'leads/')+q.key,q.listed+' · '+Number(q.id.slice(-5))+(q.site?'':' · held'))).join(' ')):'')+
   p(link(d.directory,'DMPR directory')+' · '+source('dmpr.xlsx','Workbook D1-2024')+' · '+source('sg.html','Key format'))+
   ret.map(a=>p(source(a.file,'DFFE · '+a.oid+' · result '+a.ordinal)+'<br>'+esc(a.parcel+' · '+a.farm+' · '+a.workflow+' / '+a.legal))).join('')+
   p(file('tests','All 876 tests')+' · '+file('intersections','Individual overlaps')+' · '+file('returns','Survey results'))+
   p(anchor('zaportions','44 land references')+' · '+anchor('zakeys','4 recovered keys'))+
   p('34 directory entries span the 44 portions. The core holds '+Number(d.country.public_records).toLocaleString('en-US')+' South African records and '+esc(d.country.unplaced_ids)+' yearbook IDs still lack a position. No identity links added.')+
   p(jump('core','Separate research borehole · BV-1'))
 }
 const depths=[...new Set([...d.depths,...d.growth.map(t=>t.depth),...d.gas.map(t=>t.depth),...d.thermal.map(t=>t.depth)])].sort((a,b)=>a-b)
 const coreRows=depths.map(k=>({key:label(k),depth:k}))
 function profile(focus){
  const blocks=[['thermal','Heat',gold,96],['gas','Raman',teal,198]]
  let body=txt(12,20,'Depth · m')+txt(96,20,'Thermal')+txt(198,20,'Raman')
  depths.forEach((k,i)=>{
   const y=43+i*18
   if(k===focus)body+='<rect x="5" y="'+(y-14)+'" width="300" height="18" rx="3" fill="#234055"/>'
   body+=txt(12,y,k+(d.depths.includes(k)?'':' *'),k===focus?'white':d.depths.includes(k)?'#c5d7e5':gold)
   for(const [tab,,color,x]of blocks){
    const n=associated(d[tab],k).length
    body+='<rect x="'+x+'" y="'+(y-9)+'" width="'+(n*2)+'" height="8" fill="'+color+'"/>'+txt(x+4+n*2,y,n)
   }
  })
  return svg('Row counts by printed depth label, in ascending order',310,depths.length*18+37,body)+p('Rows by depth label. Spacing is categorical. * Absent from the '+page(34,'sampling list')+'.')
 }
 const coreLink=t=>jump('core/'+label(t.depth),'Compare at '+t.depth+' m')
 function group(t){
  const k=t.depth,a=associated(d.thermal,k),b=associated(d.gas,k),e=associated(d.growth,k)
  return h('Bellevue BV-1 · '+k+' m')+p('Upper Zone, Bushveld Complex · Limpopo. Depth describes the core. It cannot order the fluids in time.')+
   profile(k)+(!d.depths.includes(k)?warn('Unlisted depth. Nearby labels remain separate.'):k==='910.10'||k==='106.90'?warn(a[0].note):'')+
   (a.length?h(a[0].rock)+p(a.map(t=>jump('thermal/'+t.key,t.key+(t.check==='Tm conflict'?' ⚠':''))).join(' ')):'')+
   (b.length?h('Raman phase rows')+p(b.map(t=>jump('gas/'+t.key,t.key)).join(' ')):'')+
   (e.length?h('Textures')+p(e.map(t=>jump('growth/'+t.key,t.texture)).join(' ')):'')+
   (!a.length&&!b.length&&!e.length?warn('No row at this label in these three extracts.'):'')+
   p('A shared depth does not identify a shared cavity or growth event.')+
   h('Where the drill entered the rock')+p(page(26,'Buthelezi (2018) · §1.10')+' gives the collar at 23°55′34.669″ S, 28°45′20.327″ E. Assuming WGS84 places it inside Bellevue 808 LR. Datum unconfirmed.')+
   p(d.collar.map(a=>source(a.file,a.tag||a.farm)+' · '+a.edge_m+' m inside').join('<br>'))+
   p('The borehole is separate from the quarry records. '+file('collar','Position trial'))
 }

 const locator=(t,section)=>p(page(t.pdf,section+' · PDF '+t.pdf)+' · grid band '+esc(t.band)+' · '+esc(t.top)+'–'+esc(t.bottom)+' pt from top')
 function plot(t){
  let graph=txt(16,18,'Final melting · °C')+txt(294,18,'sheet / table',teal,'end')
  const x=v=>24+12*(+v+21)
  for(const v of [-20,-15,-10,-5,0])graph+='<path stroke="#315162" d="M'+x(v)+' 28v92"/>'+txt(x(v),137,v,'#d3dfea','middle')
  d.thermal.filter(a=>a.sheet).forEach(a=>{
   const w=d.sheet.find(w=>w.key===a.sheet),y=37+'abcd'.indexOf(a.panel)*22
   const active=t.key===a.key
   if(!active)graph+='<path stroke="#658592" d="M'+x(a.tm)+' '+y+'H'+x(w.tm)+'"/><circle cx="'+x(w.tm)+'" cy="'+y+'" r="2.4" fill="#7191a2"/>'
  })
  for(let i=0;i<4;i++)graph+=txt(9,41+i*22,'abcd'[i])
  const w=d.sheet.find(w=>w.key===t.sheet),y=37+'abcd'.indexOf(t.panel)*22
  graph+='<path stroke="white" stroke-width="2" d="M'+x(t.tm)+' '+y+'H'+x(w.tm)+'"/><circle cx="'+x(t.tm)+'" cy="'+y+'" r="6" fill="none" stroke="'+gold+'" stroke-width="2"/><circle cx="'+x(w.tm)+'" cy="'+y+'" r="3.5" fill="'+teal+'"/>'
  return svg('Melting temperature by rock table, worksheet in green and selected table value in gold',310,148,graph)+
   p('<span style="color:'+gold+'">Table '+esc(t.panel)+' · '+esc(t.tm)+' °C</span> &nbsp; <span style="color:'+teal+'">Sheet · '+esc(w.tm)+' °C</span>')+
   (t.check==='Tm conflict'?warn('Melting temperatures disagree beyond displayed rounding. Keep both readings.'):t.check==='Rounding compatible'?p('The sheet value rounds to the printed integer. The source does not specify a rounding rule.'):p('The final melting values agree.'))+
   p(jump('sheet/'+w.key,'Inspect '+w.key+' · calculation inputs'))+
   p('The two tables share a unique pair of water homogenization temperature and salinity. The sheet gives no inclusion ID.')
 }
 function thermal(t){
  const m=d.thermal_summary.find(a=>a.key===t.panel)
  return h(t.key+' · '+t.rock)+p(esc(t.label))+locator(t,'App. 3.2.1 '+t.panel)+
   (t.note?warn(t.note):'')+
   (t.sheet?plot(t):p('No salinity printed. No worksheet link attempted.'))+
   grid([['Fluid system',t.system],['First melt · °C',t.first],['Final H₂O melt · °C',t.tm],['CO₂ melt · °C',t.co2],['Clathrate · °C',t.clath],['Th H₂O · °C',t.th],['Th CO₂ · °C',t.th_co2],['Td as printed',t.td],['Density · g/cm³',t.density],['wt% NaCl eq.',t.salt]])+
   p('Blank fields display as —. A short dash is printed in the source. '+page(104,'Linkam 6500 stage')+' · '+page(105,'Calculated salt equivalents'))+
   h('Does the mean reproduce?')+p(m.n+' printed salinities span '+m.low+'–'+m.high+' wt% NaCl equivalent and average '+m.mean+'. '+page(m.pdf,'Author’s summary')+' gives '+esc(m.reported)+'.')+
   p('All four means reproduce. Of 70 numeric links, 57 agree on final melting, seven allow integer rounding and six conflict.')+
   p(d.thermal.filter(a=>a.check==='Tm conflict').map(a=>jump('thermal/'+a.key,a.key,a.key===t.key)).join(' '))+
   p(coreLink(t)+' · '+file('thermal','120 rows'))
 }
 function water(t){
  return h(t.key+' · H₂O–NaCl calculation')+locator(t,'App. 3.1.1')+
   (t.reading?p(jump('thermal/'+t.reading,t.reading+' · '+t.check)):warn('No paired homogenization temperature and salinity in the 120-row Bellevue table. No depth assigned.'))+
   grid([['Tm · °C',t.tm],['Phase',t.phase],['Th liquid–vapour · °C',t.th],['wt% NaCl',t.salt],['Bulk density · g/cm³',t.density],['P at Th · bar',t.ph_bar],['Slope · bar/°C',t.slope],['Assumed P · bar',t.pressure_bar],['Calculated trapping T · °C',t.trap_c]])+
   p('All 71 rows use a 3,000 bar estimate. The corrected temperature depends on that assumption. '+file('sheet','Calculation rows'))
 }
 function gas(t){
  return h(t.key+' · Raman no. '+t.number)+p(esc(t.label))+locator(t,'App. 2.1')+
   (t.state==='Undefined'?warn('The source displays hashes and a division error. No gas fractions recovered.'):t.state==='Check sum'?warn('Fractions total '+(+t.x_ch4 + +t.x_n2 + +t.x_co2).toFixed(4)+'. Kept as printed without normalization.'):p('The three printed gas fractions sum to one. Water is outside this normalization.'))+
   grid([['Type',t.type],['Assemblage',t.fia],['Solids',t.solids],['CH₄ area',t.peak_ch4],['N₂ area',t.peak_n2],['CO₂ · 1286 cm⁻¹',t.co2_1286],['CO₂ · 1388 cm⁻¹',t.co2_1388],['Printed sum',t.printed_sum],['X(CH₄)',t.x_ch4],['X(N₂)',t.x_n2],['X(CO₂)',t.x_co2]])+
   p('The table has 223 phase rows across 126 numbers. The text mentions both 224 and 177 analyses. Repeated numbers can refer to separate phases. No one-to-one temperature match assumed.')+
   p(page(35,'LabRAM HR')+' · '+page(88,'Quartz host and counts')+' · '+file('gas','Peak and ratio rows'))+
   p(coreLink(t)+' '+jump('gas/G8','Zero sum')+' '+jump('gas/G97','Check no. 50'))
 }
 function event(t){
  return h(t.depth+' m · '+t.texture)+p(page(t.pdf,'Buthelezi · '+t.locator))+
   (t.earlier?p('<b>'+esc(t.earlier)+' → '+esc(t.later)+'</b> · local order inferred from texture.'):warn('No growth order assigned.'))+
   p(esc(t.limit))+p(coreLink(t)+' · '+file('growth','Textures'))
 }
 const tabs={
  land:['Portions',land,t=>t.name+' · '+t.tag,parcel,'11879-1-1'],
  leads:['All tests',d.tests,t=>t.name+' · '+(t.hold||'Mapped'),parcel,'14098-1-1'],
  core:['Core',coreRows,t=>t.depth+' m',group,'83-81'],
  thermal:['Temperatures',d.thermal,t=>t.depth+' · '+t.check,thermal,'T8'],
  sheet:['Calculations',d.sheet,t=>t.th+' °C · '+t.check,water,'W16'],
  gas:['Raman',d.gas,t=>t.depth+' · '+t.number+' · '+t.state,gas,'G14'],
  growth:['Growth',d.growth,t=>t.depth+' · '+t.texture,event,'E2']
 }
 const [tab='land',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.land
 $('shBook').innerHTML='<style>#bvPanel{overflow-wrap:anywhere}#bvPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#bvPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#bvPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#bvPanel table{table-layout:fixed;width:100%;min-width:0}#bvPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#bvPanel th{width:43%}#bvPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="bvPanel"><h3>South Africa · Land and drill core</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (list.length>30?'<label>Find a record<input type="search" id="bvFind" placeholder="ID, depth, name or value"></label>':'')+
  '<div id="bvChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="bvPrev">← Previous</button><button class="inlineButton" id="bvNext">Next →</button></nav><div id="bvRead"></div>'+
  p(link(repo+'Bellevue.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('bvPrev'),next=$('bvNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('bvChoose').innerHTML='No matching record';$('bvRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('bvChoose').innerHTML=pick('bvPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('bvPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('bvRead').innerHTML=render(t)+p(anchor('registers/bellevue/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('bvFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>Object.values(t).join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
