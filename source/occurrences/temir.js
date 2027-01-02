// Kazakhstan extraction objects are a separate map layer. A marker is a label inside the geometry.
const temirLayer=(()=>{
 const byId=new Map(),rings=new Map(),related=new Map(),matches=new Map()
 const focus='KZO-270127903432000000'
 const tests={'':'All screened objects',kzPoint:'Public position inside',kzNone:'No public position inside',kzArea:'Overlaps another object',kzDiff:'Status labels differ',kzContract:'Number and issue date match',kzMixed:'Exploration and extraction',kzPile:'Technogenic, tailings or slag'}
 const translate=v=>({'Сохранен':'Saved','Удален':'Deleted','Договор подписан':'Contract signed','Черновик':'Draft','Протокол подписан':'Protocol signed','Создан конкурс':'Competition created','Конкурс ожидается (Отправляется на ЭТП)':'Competition pending','Произведена оплата в бюджет':'Payment recorded','Действующий':'Active in register','Завершен':'Completed','Разведка и Добыча':'Exploration and extraction','Добыча':'Extraction'}[v]||v)
 const diff=t=>!!t.detail_status&&t.detail_status!==t.listed
 function add(rows){
  byId.clear();rings.clear();related.clear();matches.clear()
  for(const t of temirData.objects){
   if(t.hold)continue
   byId.set(t.key,t)
   rings.set(t.key,temirData.paths[t.key].map(a=>a.map(p=>xyz(p))))
   matches.set(t.key,temirData.matches.filter(r=>r.key===t.key))
   related.set(t.key,temirData.overlaps.filter(r=>r.first===t.key||r.second===t.key))
   rows.push([+t.lon,+t.lat,t.name,'Kazakhstan',t.material,'',translate(t.listed),t.key])
  }
 }
 function words(k){
  const t=byId.get(k)
  return [k,t.name,t.kazakh,t.material,t.number,t.dated,t.purpose,t.listed,t.detail_status,...matches.get(k).map(v=>v.record)].join(' ')
 }
 function passes(k,v){
  const t=byId.get(k)
  switch(v){
   case 'kzPoint':return matches.get(k).some(r=>r.layer==='Inventory')
   case 'kzNone':return !passes(k,'kzPoint')
   case 'kzArea':return related.get(k).length>0
   case 'kzDiff':return diff(t)
   case 'kzContract':return !!t.same_number_and_date
   case 'kzMixed':return t.purpose==='Разведка и Добыча'
   case 'kzPile':return /Technogenic|Slag|Tailings/.test(t.material)
   default:return !v
  }
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  // Same geocentric axes and front-face test as the point renderer. No joins across the limb.
  c.save();c.lineWidth=1.6;c.strokeStyle='#ffbd69';c.lineJoin='round'
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.beginPath()
  for(const i of result)for(const ring of rings.get(rows[i][7])){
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
 const back=k=>{
  const i=temirData.karaganda.find(t=>t.nearest===k)
  const key=k==='GN-11475879'||k==='COM00619.00'?'COM-2':i?.key
  return key?'<button class="mineAction" data-sh="temir/karaganda/'+key+'">Compare the eight Karaganda positions ↗</button>':''
 }
 function card(k){
  const t=byId.get(k)
  return '<h3>e-Qazyna · Kazakhstan</h3><p>'+esc(t.name)+'<br>'+esc(t.kazakh)+'</p><p>'+esc(t.material||'No material extracted from the description')+
   '<br>'+esc(translate(t.purpose))+' · '+t.parts+' polygon(s). Label inside the largest component. No opening, production or present activity inferred.</p>'+
   '<p>Index · '+esc(translate(t.listed))+'<br>Card · '+esc(translate(t.detail_status))+'</p>'+
   '<p>'+link(t.url,k)+' · '+matches.get(k).length+' interior positions including names.</p>'+
   '<button class="mineAction" data-sh="temir/objects/'+k+'">Open object, geometry & evidence ↗</button>'
 }
 return {focus,tests,add,draw,back,card,passes,words,translate,has:k=>byId.has(k)}
})()
function temirView(focus,{go,repo,pick}){
 const d=temirData,[tab='karaganda',id]=focus?focus.split('/'):[]
 const jump=(k,l,on=false)=>go('temir/'+k,l,on)
 const file=(k,l)=>link(repo+'Temir-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const lead=s=>'<h4>'+esc(s)+'</h4>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const source=(f,n,s)=>link(d.urls[f+'.pdf']+'#page='+n,s+' · PDF '+n)
 const tr=temirLayer.translate,code=temirLayer.focus
 const com=(i,l='Karaganda #'+i)=>go('kzpoint/COM00619.00/'+i,l+' ↗')
 const svg=(title,h,a)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;border-radius:10px;background:#071a26;fill:#d0ddeb;font:11px system-ui">'+a+'</svg>'
 const tt=(x,y,s)=>'<text x="'+x+'" y="'+y+'">'+esc(s)+'</text>'
 function sketch(t,hits){
  const shapes=d.paths[t.key]
  if(!shapes)return ''
  const points=shapes.flat(),xs=points.map(v=>v[0]),ys=points.map(v=>v[1]),min=Math.min(...xs),top=Math.max(...ys)
  const mid=(min+Math.max(...xs))/2,lat=(top+Math.min(...ys))/2,c=Math.cos(lat*Math.PI/180)
  const m=Math.min(292/((Math.max(...xs)-min)*c),146/(top-Math.min(...ys)))
  const x=v=>(160+(v-mid)*m*c).toFixed(2),y=v=>(91-(v-lat)*m).toFixed(2)
  const paths=shapes.map(r=>'<path d="M'+r.map(pt=>x(pt[0])+','+y(pt[1])).join('L')+'Z" fill="none" stroke="'+(t.hold?'#ed947a':'#ffc174')+'" stroke-width="1.7"/>').join('')
  return svg('Register outline and strictly interior positions, north up',184,paths+hits.map(r=>'<circle cx="'+x(r.longitude)+'" cy="'+y(r.latitude)+'" r="3.6" fill="'+(r.layer==='Name'?'#ceabff':'#88ecd8')+'"/>').join('')+tt(8,15,'N ↑'))+
    p(t.hold?'Review only. No spatial matches asserted.':'Mint · inventory position. Lilac · gazetteer name. Local sketch, north up.')
 }
 function objects(t){
  const hits=d.matches.filter(u=>u.key===t.key),mat=d.materials.filter(u=>u.key===t.key)
  const same=d.overlaps.filter(r=>[r.first,r.second].includes(t.key))
  const id=t.key
  return lead(t.name)+p(esc(t.kazakh))+
   (t.hold?warn('Held · '+t.hold):go('map/'+id,'Show boundary on Earth ↗'))+
   (id===code?warn('Contract 144 names fifteen mine fields. This single polygon contains only position 8 of the eight-point facility. Its scope is unresolved.')+jump('karaganda','Compare the positions'):'')+
   sketch(t,hits)+grid([['Register page / row',t.sheet+' / '+t.row],['Index',tr(t.listed)],['Card',tr(t.detail_status)],['Purpose',tr(t.purpose)],['Parts',t.parts],['Number / date',[t.number,t.dated].filter(Boolean).join(' · ')]])+
   (t.detail_status&&t.detail_status!==t.listed?warn('Index and card use different labels. Neither is a production report.'):'')+
   (mat.length?lead('Description terms')+grid(mat.map(u=>[u.metal_or_material,u.token+(u.field==='flDescriptionKz'?' · Kazakh':'')])):p('No verified material tag for this entry.'))+
   (t.same_number_and_date?'<nav>'+t.same_number_and_date.split(' ').map(k=>jump('contracts/'+k,'Same number and issue date')).join('')+'</nav>':'')+
   (hits.length?lead('Strictly inside')+'<nav>'+hits.map(v=>go('kzpoint/'+v.record+'/'+v.position,v.name+' · '+v.record+' #'+v.position+' ↗')).join('')+'</nav>':'')+
   (same.length?lead('Compare objects')+'<nav>'+same.map(u=>{const k=u.first===id?u.second:u.first;return jump('objects/'+k,u.relation+' · '+k)}).join('')+'</nav>':'')+
   p(link(t.url,'e-Qazyna · '+t.http)+' · '+file('parts','WKT')+' · '+file('materials','Terms')+' · '+file('matches','Positions')+' · '+file('overlaps','Overlaps'))+
   p('<a href="#kazakhstan">Browse 169 mapped objects</a>')
 }
 function contracts(t){
  const a=d.objects.filter(v=>v.same_number_and_date.split(' ').includes(t.key))
  return lead('Contract '+t.number)+grid([['Issued',t.issued],['Start',t.begins],['Term as listed',t.term],['Register label',tr(t.status)],['Page / row',t.sheet+' / '+t.row]])+
   (t.number==='144'?warn('The 2022 filing says 2042. The list gives 21 January 2050. An amendment establishing the change has not been checked.')+source('kuz22',5,'Compare contract text'):'')+
   (a.length?lead('Same number and issue date')+'<nav>'+a.map(v=>jump('objects/'+v.key,v.name)).join('')+'</nav>':p('No exact issue-date and number candidate in the parsed descriptions.'))+
   p(link(t.url,'Open register page')+' · Dates use day, month, year. Status follows the captured list.')
 }
 function karaganda(t){
  const a=d.karaganda
  const x=v=>16+(v-72.48)*422,y=v=>160-(v-49.66)*635
  const area=d.paths[code].map(r=>'<path d="M'+r.map(s=>x(s[0])+','+y(s[1])).join('L')+'Z" fill="#ffb85822" stroke="#ffb858" stroke-width="1.5"/>').join('')
  return lead('One facility · eight positions')+svg('Contract 144 polygon and Karaganda positions, north up',181,area+a.map(r=>'<circle cx="'+x(r.lon)+'" cy="'+y(r.lat)+'" r="'+(t===r?6:3)+'" fill="'+(t===r?'#ffe187':'#89e2dc')+'"/>'+tt(x(r.lon)+6,y(r.lat)-6,r.position)).join('')+tt(149,170,'Amber · listed polygon'))+
   '<nav>'+a.map(r=>jump('karaganda/'+r.key,r.position,r===t)).join('')+'</nav>'+
   grid([['Position '+t.position,t.lat+', '+t.lon],['Nearest coal record',t.label+' · '+t.metres+' m'],['Next closest',t.second+' · '+t.second_metres+' m'],['Inside listed polygon',t.inside_144]])+
   '<nav>'+com(t.position)+go('map/'+t.nearest,t.nearest+' ↗')+jump('objects/'+code,'Object 144')+jump('contracts/CT-269177074303000000','Contract dates')+'</nav>'+
   lead('Why are there two names?')+
   p('The combined Kuzembaev mine includes District 1, formerly the 50th Anniversary of the USSR mine, and District 2, formerly Kuzembaev. The October Revolution anniversary mine was a neighbour.')+
   p(source('kuz',120,'Districts')+' · '+source('kuz',17,'Boundary')+' · '+source('kuz22',5,'Second filing'))+
   warn('These sources support the grouping. Neither identifies an individual shaft at position 2. Keep production with the facility.')+
   '<nav>'+jump('control/All','Test the historical symbols')+go('map/GN-11475879','USSR anniversary name ↗')+'</nav>'
 }
 function control(t){
  return lead(t.key==='All'?'Six controls':'Omit '+t.control)+p('Fit three map symbols against GN-11475879. The full fit and each omission put the USSR symbol closest. The errors are too large to select a shaft.')+
   grid([['USSR · 566,230',t.USSR_m+' m'],['Kuzembaev · 630,207',t.Kuzembaev_m+' m'],['October · 692,173',t.October_m+' m'],['Fitted RMS',t.rms_m+' m'],['Omitted error',t.omitted_m&&t.omitted_m+' m']])+
   p(source('basin',17,'Fig. 2.1')+' · 884 × 754 source pixels from upper left. Affine fit to UTM 43N. No target used as a control.')+
   (t.key==='All'?'':go('map/'+t.key,'Control ↗'))+jump('karaganda/COM-2','Return to position 2')
 }
 function emerald(t){
  const r=d.salinity.find(u=>u.key===t.key)
  const a=d.emerald
  const x=v=>75+21*v
  return lead('Delbegetey · emerald · '+t.key)+
   svg('Reported salinity and water-salt check by assemblage',206,a.map((b,i)=>{
    const t0=d.salinity[i],h=17+20*i
    return tt(9,h+3,b.key+' '+b.type)+'<path stroke="#c1dbe6" d="M'+x(0)+' '+h+'H'+x(10)+'" opacity=".16"/>'+
      '<path stroke="#84ebd9" stroke-width="6" d="M'+x(t0.box_low)+' '+h+'H'+x(t0.box_high)+'"/><circle cx="'+x(b.salinity)+'" cy="'+h+'" r="2.6" fill="#ffbf6d"/>'}).join('')+tt(75,200,'0')+tt(179,200,'5')+tt(259,200,'10 wt%'))+
   p('Amber · reported salinity. Mint · reconstruction from printed fractions with rounding allowed.')+
   grid([['Class and count',t.type+' · '+t.n+' inclusions'],['Ice / total Th · °C',t.TmIce+' / '+t.ThTotal],['CO₂ melt / Th · °C',t.TmCO2&&t.TmCO2+' / '+t.ThCO2],['Clathrate · °C',t.TmClathrate],['Vapour vol% / g cm⁻³',t.Vvap+' / '+t.density],['Reported wt% NaCl eq',t.salinity],['x H₂O / Na⁺ / Cl⁻',[t.H2O,t.Na,t.Cl].join(' / ')],['x CO₂ / CH₄',t.CO2&&t.CO2+' / '+t.CH4],['Fraction sum',r.shown_sum],['Water + salt wt%',r.water_salt_pct],['Print interval',r.box_low+'–'+r.box_high+' · '+r.box_test],['Require sum = 1',r.closed_low+'–'+r.closed_high+' · '+r.closed_test],['Including gases',r.gas_inclusive_pct&&r.gas_inclusive_pct+' · '+r.gas_test]])+
   p('One NaCl formula unit per Na⁺ and Cl⁻ pair. Use mass of salt divided by water plus salt. Allow half a printed unit per value. Requiring exact closure also assumes no unlisted components.')+
   warn('These are group summaries. The authors modelled salinity and composition from phase changes. CH₄ is inferred. A blank cannot establish absence. A failed reconstruction does not identify an error in the measurements.')+
   p(source('emerald',7,'Table 3')+' · '+source('emerald',10,'Methods')+' · '+file('cells','Cell locations')+' · '+file('salinity','Bounds'))+
   '<nav>'+jump('emerald/I-1','I-1')+jump('emerald/I-2','I-2')+jump('textures/KZ-8','Growth zones')+'</nav>'
 }
 function bins(t){
  const a=d.bins.filter(u=>u.fig===t.fig),w=289/a.length
  return lead(t.area+' · '+t.variable+' · Fig. '+t.fig)+
   svg('Frequency by temperature bin',136,a.map((r,i)=>'<rect x="'+(16+i*w)+'" y="'+(110-22*r.count)+'" height="'+22*r.count+'" width="'+(w-4)+'" fill="'+(r===t?'#ffc674':'#77cdc3')+'"/>'+tt(18+i*w,105-22*r.count,r.count)).join('')+tt(12,127,a[0].low_C+' °C')+tt(275,127,a.at(-1).high_C+' °C'))+
   p(esc(t.low_C+' to '+t.high_C+' °C · '+t.count+' of '+a.reduce((n,u)=>n+Number(u.count),0)))+
   '<nav>'+['2a','2b','3a','3b'].map(f=>jump('bins/'+f+'-1','Fig. '+f,t.fig===f)).join('')+'</nav>'+
   p(t.fig[0]==='2'?'Dombar Hills · 17 analyses. Table 1 gives Th 76–106 °C. Prose gives 78–106 °C. Reported salinity 11.2 wt% NaCl equivalent.':'Alexandrovka · 13 analyses. Table 1 gives Th 90–255 °C. Prose gives 91–242 °C. Reported salinity 5.3 wt% NaCl equivalent.')+
   warn('Histograms count intervals. They cannot establish exact endpoints or pair the melting and heating observations.')+
   p(source('eng',+t.pdf_page,'Histogram')+' · '+source('eng',2,'Table 1')+' · '+source('eng',3,'Text')+' · '+file('heights','Pixel checks'))
 }
 function textures(t){
  return lead(t.source==='eng.pdf'?'Pre-Urals · limestone':'Delbegetey · emerald district')+grid([['Earlier or associated',t.earlier],['Later or associated',t.later]])+warn(t.limit)+p(source(t.source.split('.')[0],+t.page,t.locator))
 }
 const tabs={
  karaganda:['Eight points','Distances to the 21 Kazakhstan coal records in the August 2026 Global Coal Mine Tracker subset.',t=>t.label,karaganda,'COM-2'],
  control:['Basin map','Change the omitted control and compare distances to the gazetteer name.',t=>t.control,control],
  objects:['Objects','247 public listings, including 78 held. Areas can overlap and include several fields.',t=>t.name,objects,code],
  contracts:['Contracts','55 separately listed contracts. Repeated numbers and draft entries retained.',t=>t.number+' · '+t.issued,contracts,'CT-269177074303000000'],
  emerald:['Emeralds','Table 3 · nine assemblages, 64 inclusions. P primary, PS pseudosecondary.',t=>t.type+' · '+t.salinity+' wt%',emerald,'I-2'],
  bins:['Limestone','Tf melting and Th homogenization. Each pair of plots summarizes one sample population.',t=>t.area+' · '+t.variable+' '+t.low_C+' to '+t.high_C,bins],
  textures:['Growth','Ten local observations and interpretations. No district-wide sequence inferred.',t=>t.later,textures,'KZ-8']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,desc,fn,start]=tabs[tab],rows=d[tab],chosen=rows.find(t=>t.key===id)||rows.find(t=>t.key===start)||rows[0]
 $('shBody').innerHTML='<section id="temirPanel" style="overflow-wrap:anywhere"><h3>Kazakhstan · mine fields & emeralds</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('kzEntry',label,rows.map(t=>[t.key,t.key+' · '+desc(t)]),chosen.key)+'<div id="kzReading"></div>'+
  p(link(repo+'Temir.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('kzEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('kzReading').innerHTML=fn(t)+p(file(tab,'Table')+' · <a href="#registers/temir/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
