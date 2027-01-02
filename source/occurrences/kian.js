// Historical locality references and observed material are separate from mine identity.
const kianLayer=(()=>{
 const shown=[],close=new Set()
 const status=t=>t.mining==='1'?'Production reported':t.mining==='0'?'Production absent or unknown':'Undefined production code '+t.mining
 function add(dest,rows){
  shown.length=0;close.clear()
  for(const v of kianData.near)close.add(v.source)
  const cave=kianData.places.find(v=>v.key==='1063531')
  for(const t of [...kianData.sites,{...cave,name:'Kianjavato · place reference',country:'Madagascar',code:'MG',site:'KIG-KIAN',gems:'Emerald, Quartz'}]){
   if(!t.site)continue
   const kind=t.site==='KIG-KIAN'?'Study locality':status(t)
   const words=[t.key,t.site,t.country,t.name,t.gems,t.place_note,kind,t.note].join(' ')
   const v={...t,words}
   shown.push(v);dest.set(t.site,v)
   rows.push([+t.lon,+t.lat,t.name,t.country,t.gems,'',kind,t.site])
  }
 }
 function passes(t,v){
  if(!t?.site?.startsWith('KIG-'))return false
  if(t.site==='KIG-KIAN')return v==='dKIplace'
  if(v==='dKIall')return true
  if(v==='dKIprod'||v==='dKIout')return t.mining==='1'&&(v==='dKIprod'||!close.has(t.key))
  const i=['dKIruby','dKIsapp','dKIemer'].indexOf(v)
  return i>=0&&['1','5'].includes(t.flags[i])
 }
 function countries(k){
  const list=new Set(shown.filter(t=>passes(t,k)).map(t=>t.code))
  return [['','All areas'],...kianData.countries.filter(t=>list.has(t.key)).map(t=>['@'+t.key,t.name])]
 }
 function card(t){
  const place=t.site==='KIG-KIAN'
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.gems||'Resource unassigned')+'</p>'+
   (place?'<p>GeoNames settlement. The emerald sampling point is unknown.</p>':'<p>'+esc(t.country+' · '+status(t))+'</p><p>GEMDATA · historical reference. The label can represent a nearby town or region.</p>')+
   (place||t.code==='MG'?'<button class="mineAction" data-sh="bary/mines/A2">Emerald workings ↗</button>':'')+
   '<button class="mineAction" data-sh="kian/'+(place?'marks/B32':'sites/'+t.key)+'">'+(place?'Read the inclusion evidence':'Check the site and its group')+' ↗</button>'
 }
 return {add,card,passes,status,countries}
})()

function kianView(focus,{go,pick,repo}){
 const d=kianData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('kian/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Kian-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const ids=s=>s?s.split(' '):[]
 const to=(k,v,title)=>jump(k+'/'+v,title||v)
 const sitesOf=key=>d.sites.filter(v=>v.code===key)
 const near=t=>d.near.filter(v=>v.source===t.key)
 const fmt=(v,f)=>!v||v==='0'||v==='99999'?'Unknown':(v==='1945'?'1945 or earlier':v)+' · '+({0:'precision unknown',1:'disputed',2:'source precise'}[f]||'precision unknown')
 const short=r=>r.name+' · '+(r.gems||'Unassigned')
 const districtLink=()=>p(anchor('registers/bary/mines/A2','Explore the quarry sections')+' · '+anchor('registers/bary/fluids/MGBe-L','Compare the 2003 samples'))
 const study=()=>districtLink()+p(to('marks','B32','Read the Kianjavato plot')+' · '+to('raman','R1284','Inspect one mixed inclusion')+' · '+to('growth','G1','Trace quartz growth'))
 const locality=()=>districtLink()+p(anchor('mine/KIG-KIAN','Kianjavato settlement ↗')+' · '+link('https://www.geonames.org/1063531/','GeoNames')+' · '+file('places','Place checks')+'. The exact collection site remains unknown.')
 const names=keys=>ids(keys).map(k=>to('sites',k,k+' · '+short(find('sites',k)))).join('<br>')
 const menu=(k,values)=>values.map(t=>to(k,t.key,t.key+' · '+t.name)).join(' · ')
 function countries(t){
  const list=sitesOf(t.key),n=+t.mapped_production- +t.production_near
  const bars=[['Reported · no core point within 1 km',n,teal],['Reported · nearby core point',+t.production_near,'#88b6ff'],['Other location references',+t.mapped- +t.mapped_production,'#728fa9'],['Withheld in this atlas',+t.held,gold],['Publisher errata',+t.errata,'#d494b1']]
  let x=10
  const plot=svg(t.name+' · reference coverage',155,bars.map(([label,num,c],i)=>{
   const w=300*num/list.length
   const rect='<rect x="'+x+'" y="12" height="18" width="'+w+'" fill="'+c+'"/>'
   x+=w
   return rect+txt(10,53+i*22,label,c)+txt(309,53+i*22,num,c,'end')
  }).join(''))
  return h(t.name+' · '+list.length+' references')+plot+
   p('The historical GEMDATA inventory records '+t.productive+' production flags in '+t.main+' main rows. The map shows '+t.mapped+' locations. A kilometre is only a search radius. One label may cover several mines or an entire district.')+
   p(anchor('gems','All gem references ↗')+' · '+anchor('gemmines','Reported production ↗')+' · '+anchor('gemgaps','Beyond 1 km ↗'))+
   p('Core records · '+t.existing+' · Unplaced Yearbook IDs · '+t.unplaced+'. These inventories can overlap.')+
   (t.key==='MG'?p(to('deposits','M15','Compare 69 deposits')+' · '+to('facilities','F13','Check shared capacity'))+study():'')+
   h('Follow a record')+list.map(r=>p(to('sites',r.key,r.key+' · '+r.name)+'<br>'+esc((r.gems||'Unassigned')+' · '+(r.hold?'Withheld':kianLayer.status(r))))).join('')+
   p(file('countries','All 85 areas')+' · '+file('near','1 km screen'))
 }
 function sites(t){
  const refs=ids(t.tags).map(tag=>{
   const v=find('references',tag)
   return v?src('gem.zip',tag+' · codebook p. '+v.pdf):esc(tag)+' · missing in codebook'
  })
  const linked=near(t),offset=find('offsets',t.key),country=find('countries',t.code)
  const group=find('groups',t.group)
  const deps=d.deposits.filter(v=>ids(v.refs).includes(t.key)),fac=d.facilities.filter(v=>ids(v.refs).includes(t.key))
  return h(t.name||t.key)+p(to('countries',t.code,country.name)+' · '+esc(t.key))+
   (['MA015GEM','MA021GEM'].includes(t.key)?p(anchor('registers/bary/mines/B1','Check the reported alias')+' · The two populated-place entries are 216.19 km apart. Their start dates are disputed.'):'')+
   (t.hold?warn('Off map · '+t.hold):p(anchor('mine/'+t.site,'See reference on Earth ↗')+' · Positions may represent towns, districts or islands.'))+
   grid([['Resource flags',t.gems||'None set'],['Production',kianLayer.status(t)],['Discovery',fmt(t.discovery,t.disc_p)],['Production start',fmt(t.production,t.pro_p)],['Source lat, lon',t.lat&&t.lon?t.lat+', '+t.lon:''],['Location note',t.place_note],['Comment',t.note]])+
   (t.gems.includes('★')?p('★ marks source code 5, a major gem. Other flags give presence only.'):'')+
   (/Moganite|Periodit/.test(t.gems)?warn('Literal register spelling. Mineral identity needs review.'):'')+
   (t.mining!=='1'&&+t.production?warn('A production date appears without a confirmed production flag. The filter follows the flag.'):'')+
   (group?p(to('groups',group.key,'Compact group '+group.key)+' · '+esc(t.link)+(group.aggregate_check?' · field differences':'')):'')+
   (offset?h('Test against the district map')+p(esc(offset.city_km+' km from coastal Mananjary, '+offset.kian_km+' km from Kianjavato village. ')+(offset.namesake_km?esc('Another Morafeno lies just '+offset.namesake_km+' km away. '):'')+page('emer',3,'Schwarz · Fig. 2')+' · '+file('offsets','Distances'))+
    p('The map shows these mining areas near Mananjary. A matching village name alone cannot identify an excavation.')+study():'')+
   (deps.length||fac.length?h('Same words in Madagascar')+p(menu('deposits',deps)+' '+menu('facilities',fac)):'')+
   (t.site?h('Within 1 km')+(linked.length?p(linked.map(v=>anchor('mine/'+v.record,(v.name||v.record)+' · '+v.m+' m')).join('<br>')):p('No core point within the search radius. The source only gives two decimal places.')):'')+
   h('Source trail')+grid([['Place source',t.position],['Site source',t.location],['Details',t.info]])+
   p(src('gem.zip',t.book==='Main'?'GEMDATA.dbf · row '+t.row:'ERRATA.xls · Sheet1 row '+t.row)+' · '+file(t.book==='Main'?'dbf':'errata','Row and fingerprint'))+
   (refs.length?p(refs.join(' · ')):'')+p(file('sites','All decisions')+' · '+file('borders','Border exceptions'))
 }
 function groups(t){
  const diffs=d.differences.filter(v=>v.group===t.key),members=ids(t.members).map(k=>find('sites',k))
  const special={121:'Brazil · one missing key',262:'Sri Lanka · 33 missing keys',210:'The compact key PP001GEM differs from CG001GEM. Both point to 14° E in Central Africa. Unmapped.',301:'The full file says Niger. The source refers to Cameroon. The compact table swaps latitude and longitude and its geometry differs again. Unmapped.',395:'Egypt · the Philae row has zero longitude. The group positions disagree.',486:'Tajikistan · four full positions coincide outside the country. The grouped file moves them.'}[t.key]
  return h('Group '+t.key+' · '+t.country)+p('The compact file combines '+t.count+' site records. '+t.production_rows+' report production individually. Group flags cannot be applied to every member.')+
   (special?warn(special+(['121','262'].includes(t.key)?'. The printed list ends in a comma. The complete coordinate multiset agrees after including the inferred tail.':'')):'')+
   grid([['Compact flags',t.gems],['Compact mining code',t.mining],['Mean of sites',t.lat+', '+t.lon],['Table mean',t.compact_lat+', '+t.compact_lon],['Unmatched vertices',t.mismatch]])+
   (diffs.length?h('Recomputed → compact')+grid(diffs.map(v=>[v.field,v.recomputed+' → '+v.printed]))+
    p('Maxima for gem, mining and precision codes. Earliest nonzero year for dates. 99999 marks missing years.'):p('All 25 tested flags, years and precision fields agree.'))+
   (t.mismatch!=='0'?grid(d.vertices.filter(v=>v.group===t.key).map(v=>['Part '+v.part,v.lat+', '+v.lon])):'')+
   h('Members')+members.map(v=>p(to('sites',v.key,v.key+' · '+v.name)+' · '+esc(v.link+' · '+kianLayer.status(v)))).join('')+
   h('Printed list')+p(esc(t.printed))+p(src('gem.zip','Compact DBF · row '+t.row)+' · '+file('vertices','Vertices')+' · '+file('differences','Differences'))+
   p(['121','262','210','301','395','486'].map(k=>to('groups',k)).join(' · '))
 }
 function deposits(t){
  const a=ids(t.s4),op=ids(t.facilities).map(k=>find('facilities',k))
  return h(t.name)+p(esc(t.stone+' · '+(t.primary==='Yes'?'Primary':'Secondary')+' deposit'))+
   p('Devenish et al. compiled 69 deposits. These tables give distances to modeled prospective zones. They supply no working coordinates.')+
   grid(a.map(k=>{const r=find('distances',k);return [r.name,r.km+' km']}))+
   (a.length>1?warn('Two identical names in S3. S4 distinguishes a 2018 rush. Both distances remain possible for this row.'):'')+
   p(esc(t.source))+p(esc(t.note))+
   (t.refs||op.length?h('Locality leads')+p(names(t.refs))+p(menu('facilities',op))+warn('Name matches only. Products and operators can differ.'):'')+
   (t.key==='M43'?p('S3 lists emerald and separately notes ruby here. GEMDATA flags only ruby.'):'')+
   p(page('dev',+t.pdf,'Table S3 · '+t.top_pt+' pt')+' · '+a.map(k=>{const v=find('distances',k);return page('dev',+v.pdf,'S4 · '+v.top_pt+' pt')}).join(' · '))+
   p(file('deposits','All deposits')+' · '+file('distances','All distances'))+study()
 }
 function facilities(t){
  const hits=d.deposits.filter(v=>ids(v.facilities).includes(t.key))
  return h(t.form+' · '+t.name)+p(esc(t.place+' · '+t.facility))+
   grid([['Operator',t.operator],['Capacity',t.value==='NA'?'Unknown':t.value.split('e')[0]+' t · estimate'],['Source code',t.value]])+
   (t.shared?warn('C2 is one shared estimate of 9 tonnes across seven sapphire listings. Allocation is unknown. Adding the rows would give a spurious 63 tonnes.'):p('These are facility capacities. Actual production and the exact position remain unknown.'))+
   (t.shared?p(menu('facilities',d.facilities.filter(v=>v.shared))):'')+
   (hits.length||t.refs?h('Place names only')+p(menu('deposits',hits))+p(names(t.refs)):'')+
   (t.key==='F4'?study():'')+
   p(page('madmyb',7,'USGS · row at '+t.top_pt+' pt')+' · '+page('madmyb',9,'Capacity key')+' · '+file('facilities','Compare 19 entries'))
 }
 const kinds={P:'Emerald · primary',S:'Emerald · pseudosecondary',Q:'Quartz · secondary or pseudosecondary',X:'Overlapping symbols · unresolved'}
 const colors={P:teal,S:gold,Q:'#96b4ff',X:'#fa9fc0'}
 function scatter(t){
  const x=a=>36+(a-4)*9.5,y=a=>149-a*1.27
  return svg('Mixed CO₂ and water inclusions by host. Ring marks the selected position.',202,
   txt(11,16,'Water share by volume (%)')+
   [0,20,40,60,80,100].map(v=>txt(27,y(v)+4,v,'#b2c9de','end')+'<path d="M35 '+y(v)+'h268" stroke="#203d54"/>').join('')+
   [4,8,12,16,20,24,28,32].map(v=>txt(x(v),170,v,'#b2c9de','middle')).join('')+
   txt(165,192,'CO₂ homogenization (°C)',teal,'middle')+
   d.marks.map(r=>{
    const k=r.type
    return '<g transform="translate('+x(r.Th_CO2_C)+' '+y(r.water_vol_pct)+')" stroke="'+colors[k]+'" fill="none" stroke-width="1.4">'+
     ({P:'<circle r="2.6"/>',S:'<rect x="-2.2" y="-2.2" width="4.4" height="4.4"/>',Q:'<path d="M0 -2.3L2.3 0L0 2.3L-2.3 0Z" fill="'+colors.Q+'"/>',X:'<path d="M-3 -3L3 3M3 -3L-3 3"/>'}[k])+
     (t.key===r.key?'<circle r="7.5" stroke="white"/>':'')+'</g>'
   }).join(''))
 }
 function marks(t){
  return h('Kianjavato · water and CO₂')+scatter(t)+p('○ Primary emerald · □ Pseudosecondary emerald · ◆ Quartz · × Overlap')+
   grid([['Position',t.key],['Host / origin',kinds[t.type]],['CO₂ Th','≈ '+t.Th_CO2_C+' °C'],['Water volume','≈ '+t.water_vol_pct+'%'],['Raster x, y',t.x+', '+t.y]])+
   (t.type==='X'?warn('Two marks appear to coincide here. No unique host or inclusion count assigned.'):'')+
   p('The authors visually estimated the water fraction of water plus CO₂. Each position is read from a figure. It cannot give dissolved concentrations or trapping temperature.')+
   p(to('bins',String(Math.floor(+t.Th_CO2_C)),'Compare the histogram')+' · '+to('raman','R1284','Raman spectra')+' · '+to('thermal','T03','Ice melting'))+
   p(page('kian',11,'Vapnik et al. · Fig. 8b')+' · '+file('marks','Pixel boxes')+' · '+page('kian',3,'Method'))+locality()
 }
 function bins(t){
  const bars=d.bins.map((v,i)=>{
   let y=145
   return ['Q','S','P'].map(k=>{
    const h=+v[k]*19
    y-=h
    return '<rect x="'+(26+i*10)+'" y="'+y+'" width="9" height="'+h+'" fill="'+colors[k]+'"/>'
   }).join('')
  }).join('')
  return h('Do the two panels agree?')+
   svg('Stacked inclusion counts in 1 °C bins',186,txt(10,16,'Figure 8a · inclusions')+
    '<rect x="'+(26+(t.key-4)*10)+'" y="25" width="10" height="120" fill="#36536d"/>'+
    [0,2,4,6].map(v=>txt(8,149-v*19,v)+'<path d="M25 '+(145-v*19)+'h281" stroke="#274254"/>').join('')+bars+
    [4,8,12,16,20,24,28,32].map(v=>txt(26+(v-4)*10,162,v,teal,'middle')).join('')+txt(162,180,'CO₂ homogenization (°C)',teal,'middle'))+
   h(t.key+' to '+t.upper+' °C')+grid(['P','S','Q'].map(k=>[kinds[k],t[k]]))+
   p('Mint · primary emerald. Gold · pseudosecondary emerald. Blue · quartz.')+
   p('Visible Fig. 8b positions in this interval · '+(ids(t.marks).map(k=>to('marks',k)).join(' · ')||'none'))+
   warn('Figure 8a totals 52. Figure 8b resolves to 48 positions, two with overlapping symbols. Individual measurements cannot be matched across the panels.')+
   p('For browsing only, plotted values are rounded to 0.5 °C and assigned to the bin beginning at the lower edge.')+
   p(page('kian',11,'Compare Fig. 8a and b')+' · '+file('bins','Bar readings'))
 }
 function thermal(t){
  return h(t.fluid+' · '+t.measurement)+grid([['Host',t.host],['Reported range',t.low_C+' to '+t.high_C+' °C']])+p(esc(t.limit))+
   p('Cooling and heating stage · reported ranges across inclusions. P means primary, PS pseudosecondary and S secondary.')+
   h('What can these temperatures tell us?')+p('The authors estimate roughly 1–2 wt% NaCl equivalent for aqueous inclusions. Their model uses 2 wt% and two aqueous homogenization values, 150 and 290 °C. Intersections with gas isochores suggest emerald growth between 250 and 450 °C at 1.5 kbar.')+
   warn('Equivalent salinity cannot identify the dissolved salts. The modeled growth conditions are an interpretation.')+
   p(page('kian',+t.pdf,'Measurement · '+(t.figure==='text'?'p. '+(140+ +t.pdf):'Fig. '+t.figure))+' · '+page('kian',10,'Salinity')+' · '+page('kian',14,'Model · Fig. 12')+' · '+file('thermal','All ranges'))+study()
 }
 function raman(t){
  return h('One mixed inclusion · three peaks')+p('Figure 9 shows both CO₂ and methane in one inclusion. The caption gives a final melting point of −65 °C and homogenization to liquid at −19 °C.')+
   grid(d.raman.map(v=>[(t.key===v.key?'● ':'')+v.phase+' · Fig. '+v.figure,v.raman_cm+' cm⁻¹']))+
   warn('The caption leaves the individual host and sample number unspecified. Peak positions identify species. No gas proportions can be inferred here.')+
   h('Solid phases in emerald')+p('Raman analysis identified nahcolite, calcite, Mg-calcite, magnesite and dolomite. The authors report nahcolite in two inclusions. Figure 10 counts phases. A bar height need not equal the number of inclusions.')+
   grid(d.solids.map(v=>[v.key+'–'+v.upper+' cm⁻¹',v.phases+' phases']))+
   p('The authors could not analyze the tiny solids in quartz. They suggest carbonates by analogy.')+
   p(page('kian',9,'Phase descriptions')+' · '+page('kian',12,'Figs. 9–10')+' · '+file('raman','Gas data')+' · '+file('solids','Bar heights'))+locality()
 }
 function growth(t){
  return h(t.title)+h('Observation')+p(esc(t.observation))+h('Authors’ interpretation')+p(esc(t.interpretation))+warn(t.limit)+
   p(page('kian',+t.pdf,t.locator)+' · '+page('kian',13,'Order discussion')+' · '+file('growth','All four arguments'))+
   d.growth.map(v=>p(jump('growth/'+v.key,v.title,v.key===t.key))).join('')+study()+locality()
 }
 const tabs={
  countries:['Countries',d.countries,t=>t.name,countries,'MG'],
  sites:['Gem sites',d.sites,short,sites,'MA010GEM'],
  groups:['Groups',d.groups,t=>t.country+' · '+t.count+' sites',groups,'301'],
  deposits:['Madagascar',d.deposits,t=>t.name+' · '+t.stone,deposits,'M15'],
  facilities:['Facilities',d.facilities,t=>t.form+' · '+t.name,facilities,'F13'],
  growth:['Growth',d.growth,t=>t.title,growth,'G1'],
  marks:['Mixed fluids',d.marks,t=>t.Th_CO2_C+' °C · '+t.water_vol_pct+'%',marks,'B32'],
  bins:['Histogram',d.bins,t=>t.key+'–'+t.upper+' °C',bins,'10'],
  thermal:['Thermal',d.thermal,t=>t.fluid+' · '+t.measurement,thermal,'T03'],
  raman:['Raman',d.raman,t=>t.phase+' · '+t.raman_cm+' cm⁻¹',raman,'R1284']
 }
 const [tab='countries',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.countries
 $('shBook').innerHTML='<style>#kiPanel{overflow-wrap:anywhere}#kiPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#kiPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#kiPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#kiPanel table{table-layout:fixed;width:100%;min-width:0}#kiPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#kiPanel th{width:39%}#kiPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="kiPanel"><h3>Global gems & Madagascar emeralds</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="kiFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="kiChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="kiPrev">← Previous</button><button class="inlineButton" id="kiNext">Next →</button></nav><div id="kiRead"></div>'+
  p(link(repo+'Kian.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('kiPrev'),next=$('kiNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('kiChoose').innerHTML='No matching record';$('kiRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('kiChoose').innerHTML=pick('kiPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('kiPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('kiRead').innerHTML=render(t)+p(anchor('registers/kian/'+tab+'/'+t.key,'Link to this record'))
 }
 $('kiFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
