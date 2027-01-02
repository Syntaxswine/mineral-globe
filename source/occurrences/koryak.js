// Proposed subsoil areas are a separate reference layer. One marker per distinct released geometry.
const koryakLayer=(()=>{
 const byID=new Map(),lines=new Map()
 function list(){
  const d=koryakData
  if(!byID.size)for(const t of d.entries){
   const a=d.map.find(v=>v.key===t.key)
   byID.set(t.key,{...t,...a,code:'RU',title:t.name.split(/местоположение/i)[0].trim()})
  }
  return [...byID.values()]
 }
 const aliases={'RN-606-22':'Kichavayam','RN-606-26':'Ravninny','RN-627-12':'Kechichma','RN-627-18':'Perspektivny','RN-624-25':'Krutoy','RN-326-42':'Belukha Belukhinskoe','RN-418-48':'Tarskoe'}
 function add(pacific,rows){
  for(const t of list()){
   if(t.marker!==t.key)continue
   const group=list().filter(v=>v.marker===t.key)
   const name=(aliases[t.key]?aliases[t.key]+' · ':'')+t.title
   const text=group.flatMap(v=>[v.key,v.name,v.region,v.raw_commodity,v.tags,v.date]).join(' ')
   pacific.set(t.key,{...t,text:text+' '+name+' Russia Rosnedra'})
   rows.push([+t.lon,+t.lat,name,'Russian Federation',t.tags,'','Rosnedra · proposed area',t.key])
  }
 }
 function thumbnail(t){
  const rings=koryakData.features[t.key],a=rings.flat()
  const xs=a.map(v=>v[0]),ys=a.map(v=>v[1])
  const W=Math.min(...xs),E=Math.max(...xs),N=Math.max(...ys),S=Math.min(...ys)
  const mid=(N+S)/2,cos=Math.cos(mid*Math.PI/180),scale=Math.min(198/((E-W)*cos),82/(N-S))
  const point=([x,y])=>[(130+(x-(E+W)/2)*cos*scale).toFixed(2),(55+(mid-y)*scale).toFixed(2)]
  const [x,y]=point([+t.lon,+t.lat])
  const paths=rings.map(r=>'<path d="M'+r.map(v=>point(v).join(' ')).join(' L')+' Z" stroke="#72f5c9" stroke-width="1.5" fill="#72f5c924"/>').join('')
  return '<svg viewBox="0 0 260 110" role="img" aria-label="Proposed parcel outline, north up. Dot marks the interior map label." style="display:block;width:100%;height:auto;background:#061c29;border-radius:10px;stroke:none;stroke-width:1">'+paths+'<text x="10" y="17" fill="#badbe8" font-size="10">N ↑</text><circle cx="'+x+'" cy="'+y+'" r="3" fill="#b0ffec" stroke="#061820"/></svg>'
 }
 function card(t){
  return '<h3>'+esc(t.title)+'</h3>'+thumbnail(t)+'<p>'+esc(t.tags+' · '+t.region)+'</p><p>Rosnedra order '+esc(t.order+' · '+t.date)+'<br>'+esc(t.km2)+' km² · proposed area</p><p class="irWarn">The marker sits inside the parcel. Workings, rights and current operations require separate evidence.</p><button class="mineAction" data-sh="koryak/orders/'+t.key+'">Parcel evidence ↗</button>'
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.save();c.lineWidth=1.8;c.strokeStyle='#78f4d3';c.beginPath()
  for(const i of result){
   const id=rows[i][7],paths=koryakData.features[id]
   if(!paths)continue
   if(!lines.has(id))lines.set(id,paths.map(a=>[...a,a[0]].map(v=>xyz(v))))
   for(const ring of lines.get(id)){
    let pen=false
    for(const p of ring){
     if(dot(p,Z)<=.005){pen=false;continue}
     const x=x0+R*dot(p,X),y=y0-R*dot(p,Y)
     if(pen)c.lineTo(x,y);else c.moveTo(x,y)
     pen=true
    }
   }
  }
  c.stroke();c.restore()
 }
 return {list,add,card,draw,aliases}
})()

function koryakView(focus,{go,repo,pick}){
 const d=koryakData,all=koryakLayer.list(),{aliases}=koryakLayer
 const [tab='rivers',id]=focus?focus.split('/'):[]
 const jump=(path,label,on=false)=>go('koryak/'+path,label,on)
 const file=(k,s)=>link(repo+'Koryak-'+k+'.csv',s)
 const src=(f,s,n)=>link(d.sources.find(t=>t.file===f).url+(n?'#page='+n:''),s)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table style="width:100%;min-width:0;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+rows.map(([a,b])=>'<tr><th scope="row">'+esc(a)+'</th><td>'+esc(String(b))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(caption,H,body)=>'<svg role="img" aria-label="'+esc(caption)+'" viewBox="0 0 320 '+H+'" style="display:block;width:100%;height:auto;max-width:440px;margin:12px auto;stroke:none;stroke-width:1;background:#071b26;border-radius:12px;font:11px system-ui;fill:#d9eff9">'+body+'</svg>'
 const mint='#72f5c9',gold='#ffc06f',sky='#80ceff'
 const label=(x,y,s,c='#cee6ee')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const km=v=>(+v).toFixed(3)+' km'
 const ring=(pts,project,color)=>'<path d="M'+pts.map(p=>project(p).map(x=>x.toFixed(2)).join(' ')).join(' L')+' Z" stroke="'+color+'" fill="'+color+'19" stroke-width="1.5"/>'
 function sketch(t,outline){
  const rings=d.features[t.marker],outside=outline?d.compare[outline]:[]
  const pts=rings.flat().concat(outside)
  const range=a=>[Math.min(...a),Math.max(...a)]
  const [W,E]=range(pts.map(v=>v[0])),[S,N]=range(pts.map(v=>v[1]))
  const cos=Math.cos((S+N)*Math.PI/360),scale=Math.min(277/((E-W)*cos),136/(N-S))
  const proj=([x,y])=>[160+(x-(W+E)/2)*scale*cos,98-(y-(S+N)/2)*scale]
  let body=label(12,17,'N ↑')+label(184,17,'Order '+t.order+' · '+t.km2+' km²',mint)
  if(outline)body+=ring(outside,proj,gold)
  body+=rings.map(r=>ring(r,proj,mint)).join('')
  const [x,y]=proj([+t.lon,+t.lat])
  body+='<circle cx="'+x+'" cy="'+y+'" r="3" fill="'+mint+'" stroke="#07222a"/>'
  const width=100*111.195/scale,step=10**Math.floor(Math.log10(width)),size=Math.floor(width/step)*step
  body+='<path d="M14 186v5h'+(size*scale/111.195)+'v-5" stroke="#bfdae8" fill="none"/>'+label(14,183,'≈ '+(+size.toPrecision(2))+' km')
  body+=label(127,189,outline?'Gold · '+outline+' (1998)':'Dot · interior map label',outline?gold:mint)
  return svg('Proposed area in mint'+(outline?' against the 1998 outline '+outline:''),204,body)
 }
 function links(t){
  return p(src(t.order+'.html','Order '+t.order)+' · '+src(t.order+'.xlsx','Original workbook')+' · '+file('vertices','DMS vertices'))+
   p('First sheet · rows '+t.row+'–'+t.last+' · E–K · GSK-2011')
 }
 const holds=all.filter(t=>t.hold)
 const rivers=['RN-627-18','RN-606-22','RN-627-12','RN-606-26','RN-624-25'].map(k=>all.find(t=>t.key===k))
 function controls(t){
  return grid(d.controls.filter(v=>v.key===t.key).map(v=>[v.control,(v.inside==='1'?'Inside · ':'Outside · ')+km(v.edge_km)]))
 }
 function river(t){
  const east=['RN-606-22','RN-624-25'].includes(t.key),opposite=east?'P58-06':'P58-08'
  const caption={
   'RN-627-18':'Two orders for Perspektivny share all four corners. The parcel is inside the outline labelled Kichavayam. The 1997 western point misses this creek parcel by 15.164 km.',
   'RN-606-22':'The Kichavayam parcel sits just beyond the 1998 outline labelled Perspektivny. The nearest edges are about 329 m apart. The 1997 eastern point lies 12.474 km outside the parcel.',
   'RN-627-12':'This separate Kechichma River parcel is much closer to the western point than the Perspektivny tributary parcel. Proximity cannot decide which workings that point represents.',
   'RN-606-26':'Ravninny Creek also falls inside the western outline. Its separate listing shows why a regional district can contain multiple gold targets.',
   'RN-624-25':'Krutoy Creek lies east of both historical outlines. A shared administrative region alone cannot link it to either district.'
  }
  return h(aliases[t.key]+' · placer gold')+p(caption[t.key])+sketch(t,opposite)+
   p('Mint traces the proposed area. Compare its boundary to each gold district.')+
   grid(d.districts.filter(v=>v.key===t.key).map(v=>[v.district,v.relation+' · '+km(v.edge_gap_km)]))+
   p(jump('orders/'+t.key,'Inspect parcel')+' · '+go('map/'+t.key,'Show on Earth ↗'))+
   h('Which side of the peninsula?')+p('The orders support the 1997 west–east order. The 1998 outline labels look exchanged. Simply swapping them still misses the eastern parcel. Original positions are retained.')+
   p(go('creeks/areas/FEP-0105','FEP-0105 · west')+' · '+go('creeks/areas/FEP-0107','FEP-0107 · east'))+
   (d.controls.some(v=>v.key===t.key)?h('Reference points to parcel edge')+controls(t)+
     p(src('k1.html','14572 · Kichavayam')+' · '+src('k2.html','31571 · Kechichma'))+
     warn('Both catalogue positions have approximately ±60 minutes of uncertainty. A point inside is weak evidence.'):'')+
   (t.key==='RN-606-22'?h('After “probably exhausted”')+p('The 1997 district estimate was tentative. A regional report documents continued placer extraction in 2017, alongside 4,520.3 m of drilling and 990 m of trenches. The 51.24 kg figure is reserve growth. The 2025 order does not locate those trenches.')+
    p(src('kamt.pdf','2018 bulletin · printed p. 48',50)+' · '+src('dv.pdf','2025 auction order',1)):'')+
   (t.key==='RN-627-18'?p(src('d26.xlsx','Regional list · row 8')+' · '+src('dper.docx','Notice 22000092350000000284')):'')+
   links(t)+p(file('districts','Outline distances')+' · '+file('controls','Point tests'))
 }
 function order(t){
  const twins=all.filter(v=>t.marker&&v.marker===t.marker&&t.key!==v.key)
  const name=aliases[t.marker]||aliases[t.key]||t.tags
  return h(name)+p(esc(t.name))+p(esc(t.region+' · '+t.date))+
   (t.hold?warn('Off map · '+t.hold):sketch(t)+p(go('map/'+t.marker,'Show parcel ↗')+' · '+link('#rosnedra','Map 88 areas')))+
   (rivers.some(v=>v.key===t.marker)?p(jump('rivers/'+t.marker,'Compare the two district outlines')):'')+
   (t.key==='RN-326-42'?h('Belukha and Bukuka')+controls(t)+
    p('The Belukhinskoe catalogue position (261) falls inside. The nearby Bukuka position (258) is 14.62 km outside. KUK-1 and KUK-2 are approximate study map references. The order distinguishes the tungsten target. The 2019 sample Buk-4 still has no proven link to pit 18.')+
    p(go('disc/cases/Bukuka','Pit section and sample')+' · '+link(repo+'Chita-tungsten.csv','Catalogue')+' · '+link(repo+'Kukulbey-mines.csv','Study map')):'')+
   grid([['Listed commodity',t.raw_commodity],['Search tags',t.tags],['Order / item',t.order+' / '+t.item],['Listed area',t.km2+' km²'],['Gross area',t.gross_km2+' km²'],['Parts',t.parts],['Core sites inside',t.hold?'Not tested':t.records]])+
   (t.exclusions?p('Exclusions begin at row '+esc(t.exclusions)+'. Gross area precedes exclusions. '+file('headings','Original headings')):'')+
   (twins.length?p('Same outline · '+twins.map(v=>jump('orders/'+v.key,v.date+' · order '+v.order)).join(' · ')):'')+
   (t.key==='RN-418-48'?p(jump('orders/RN-326-56','Compare the first six vertices')):'')+
   (t.key==='RN-326-56'?p(jump('held/RN-418-48','Inspect the repeated vertices')):'')+
   warn('A proposal does not establish extraction, an open pit or a current licence. The core count tests geometry alone.')+
   (t.records>0?p(d.inside.filter(v=>v.key===t.marker).map(v=>go('map/'+v.site,v.site)).join(' · ')):'')+
   h('As filed · Russian')+p(esc(t.purpose+' · '+t.period))+p(esc(t.reserve_text))+p(esc(t.basis))+
   links(t)+p(file('entries','111 listings')+' · '+file('map','Map decisions')+' · '+file('inside','Core positions'))
 }
 function chart(t){
  const x=v=>106+184*(v-150)/170
  let b=label(12,17,'Homogenization · °C',sky)
  for(const v of [160,200,240,280,320])b+=label(x(v)-8,39,String(v))+'<path stroke="#204052" d="M'+x(v)+' 45v117"/>'
  d.fluids.forEach((r,i)=>{
   const [a,z,m]=r.Th_C_range_mean.match(/\d+/g).map(Number),y=57+i*24,c=r.key===t.key?gold:sky
   b+=label(9,y+4,r.name,c)+'<path stroke="'+c+'" stroke-width="3" d="M'+x(a)+' '+y+'H'+x(z)+'"/><circle cx="'+x(m)+'" cy="'+y+'" r="4" fill="'+c+'"/>'
  })
  return svg('Homogenization ranges and means in degrees Celsius',191,b+label(10,182,'Line · range       Dot · mean       Gold · selected'))
 }
 const asKey={S2:'FEL-0300',S3:'FEL-0310',S5:'FEL-0296'}
 function fluid(t){
  const q=d.totals.find(a=>a.key===t.key)
  const stages={
   S2:'Page 3 assigns the study material to early gold–pyrite–quartz. The 2021 inclusions belong to later gold–sulfosalt–quartz. The new count of 31 cannot resolve that earlier paper’s 30 versus 31 discrepancy.',
   S3:'The study examined the gold–sulfide–quartz assemblage. Separate replacement textures have no demonstrated one-to-one match to RSV-3.',
   S4:'The authors describe the Kirganik field of Kamchatka. The similarly named FEL-0055 in Primorye is a different locality. No sample pin assigned.',
   S5:'The authors describe sulfide bands in adularia–quartz veins. The gas run pools material. Do not assign individual compounds to specific bands.',
   S6:'Early pyrite–quartz and later maletoyvayamite–quartz overlap in temperature. The sulfur entry FEL-0743 alone cannot locate this gold sample.'
  }
  return h(t.name+' · quartz '+t.sample)+p(stages[t.key])+
   (t.key==='S2'?p(go('creeks/fluids/BAR-2','Read the later quartz data')):'')+
   (asKey[t.key]?p(go('far/survey/'+asKey[t.key],'Regional survey reference')+' · Sample position unknown'):'')+
   chart(t)+grid([['Table 2 · row '+t.table2_row,t.inclusions+' observations'],['Inclusion types',t.types],['Ice melting',t.ice_C+' °C'],['Eutectic',t.eutectic_C==='-'?'—':t.eutectic_C+' °C'],['NaCl equivalent',t.NaCl_eq_wt_pct+' wt%'],['Pressure',t.bar+' bar']])+
   p('P · primary. PS · pseudosecondary. Salinity and pressure are calculated.')+
   (t.key==='S2'?warn('Page 10 gives −1 to −6 °C in prose. Table 2 prints −1 to −0.6 °C.'):'')+
   h('Individual inclusions · Raman')+p(['S4','S5'].includes(t.key)?'CO₂ and H₂O observed.':'Only H₂O spectra reported. This does not demonstrate that CO₂ is absent.')+
   h('Crushed quartz · GC–MS')+p(jump('peaks/'+t.key+'-001','Inspect '+q.rows+' peak areas ↗'))+
   grid([['Water · area %',q.water],['CO₂ · area %',q.co2],['Methane · area %',q.ch4],['CO₂ / (CO₂ + H₂O)',q.ratio+' from areas'],['Published ratio',t.ratio],['Rows / title / Table 3',[q.rows,t.declared,t.table3].join(' / ')],['Below limits',q.limits],['Sum without limits',q.uncensored_sum+'%'],['Adding stated limits',q.plus_limits+'%']])+
   (t.key==='S2'?warn('The printed CO₂ ratio does not follow from these areas. No correction assumed.'):'')+
   (t.key==='S6'?warn('The component counts disagree. Water is 57.686% in S6 and 57.67% in Table 3. The total stays below 100% even with limits added. Two rows share a CAS number.'):'')+
   (t.key==='S3'?warn('The 154 area rows fall one short of both stated counts. No missing peak inferred.'):'')+
   p('Areas are relative detector responses for pooled inclusions. Rounding affects the sums. No conversion to dissolved ppm or molality is supported.')+
   p(src('epi.pdf','Methods · p. 6',6)+' · '+src('epi.pdf','Table 2',10)+' · '+src('epi.pdf','Raman',11)+' · '+src('epi.pdf','Table 3',12)+' · '+src('s.zip','Supplement ZIP'))+
   p(file('totals','Calculation')+' · '+file('fluids','Population table')+' · '+jump('growth/'+(t.key==='S3'?'KG3':t.key==='S6'?'KG2':'KG1'),'Growth evidence'))
 }
 function peak(t){
  const f=d.fluids.find(v=>v.key===t.group)
  const matches=d.peaks.filter(v=>v.key!==t.key&&v.cas_printed===t.cas_printed&&/^\d/.test(v.cas_printed))
  return h(t.component)+p(esc(f.name+' · quartz '+t.sample))+
   grid([['As printed',t.formula],['CAS field',t.cas_printed],['Nominal mass',t.mass],['Retention',t.rt_min+' min'],['Peak area',t.area_pct+'%'],['Table / PDF page',t.group+' / '+t.page],['Area row on page',t.row],['x, y · PDF points',t.x_pt+', '+t.y_pt]])+
   (t.area_pct.startsWith('<')?warn('Below the stated reporting limit. The threshold is not a measurement.'):'')+
   p('GC–MS of gases released together by crushing quartz. Normalized chromatogram area cannot identify an individual inclusion’s concentration.')+
   (matches.length?h('Same printed CAS')+p(matches.map(v=>jump('peaks/'+v.key,v.sample+' · '+v.area_pct+'%')).join(' · '))+p('Check names and retention times before matching identities.'):'')+
   p(jump('fluids/'+t.group,'Read the group and limits')+' · '+file('peaks','All peak areas'))+
   p(src('s.zip','Supplement ZIP')+' · '+esc(f.file)+' · '+file('members','File hashes'))
 }
 function growth(t){
  return h(t.earlier+' → '+t.later)+p(esc(t.locator))+p(esc(t.scope))+
   p(src(t.file,'Page '+t.page,t.page)+' · '+file('growth','Evidence rows')+' · '+jump('fluids/'+(t.file==='rod.pdf'?'S3':t.key==='KG1'?'S2':'S6'),'Inclusion evidence'))
 }
 const tabs={
  rivers:['Rivers',rivers,t=>aliases[t.key],river],
  orders:['Orders',all,t=>t.title,order,'RN-326-42'],
  held:['Held',holds,t=>t.title,order,'RN-418-48'],
  fluids:['Quartz',d.fluids,t=>t.name,fluid],
  peaks:['Gas peaks',d.peaks,t=>t.sample+' · '+t.component,peak],
  growth:['Growth',d.growth,t=>t.earlier+' → '+t.later,growth]
 }
 const [title,options,name,render,defaultID]=tabs[tab]||tabs.rivers
 const selected=options.find(t=>t.key===(id||defaultID))||options[0]
 $('shBook').innerHTML='<style>#koPanel .inlineButton{white-space:normal;text-align:left;max-width:100%;height:auto;overflow-wrap:anywhere}#koPanel select{max-width:100%;box-sizing:border-box}#koPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}</style><section id="koPanel" style="overflow-wrap:anywhere"><h3>Russia · parcels and quartz</h3><nav style="display:flex;gap:10px;flex-wrap:wrap;margin:10px 0">'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  pick('koPick',title,options.map(t=>[t.key,t.key+' · '+name(t)]),selected.key)+
  '<nav style="display:flex;justify-content:space-between;margin:12px 0"><button class="inlineButton" id="koPrev">← Previous</button><button class="inlineButton" id="koNext">Next →</button></nav><div id="koRead"></div>'+
  p(link(repo+'Koryak.md','Methods and coverage')+' · '+file('sources','Source files')+' · '+file('pages','Pages'))+'</section>'
 const sel=$('koPick')
 sel.onchange=()=>{
  const t=options[sel.selectedIndex]
  $('koPrev').disabled=sel.selectedIndex===0
  $('koNext').disabled=sel.selectedIndex===options.length-1
  $('koRead').innerHTML=render(t)+p('<a href="#registers/koryak/'+tab+'/'+t.key+'">Link to this reading</a>')
 }
 for(const [k,delta] of [['koPrev',-1],['koNext',1]])$(k).onclick=()=>{sel.selectedIndex+=delta;sel.onchange()}
 sel.onchange()
}
