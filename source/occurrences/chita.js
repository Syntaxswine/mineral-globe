// Chita references are evidence, not inventory markers.
function chitaView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab='archive',...rest]=focus?focus.split('/'):['archive']
 const key=rest.join('/').replace(/%2F/ig,'/')
 const tags={archive:'Pit 18',lugokan:'Quartz gases',passports:'Deposit search',compare:'Which working?',growth:'Growth',fluid:'Thermal groups',bulk:'Dissolved chemistry'}
 const root=$('shBody')
 const source=(file,text)=>link(d.pages[file],text)
 const csv=(file,text)=>link(repo+'Chita-'+file+'.csv',text)
 const route=(path,text,on=false)=>go('chita/'+path,text,on)
 const article=(h,b,f='')=>'<article><b>'+h+'</b><p>'+b+'</p>'+f+'</article>'
 const rows=(a)=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const papers=a=>a.map(r=>article(esc(r.deposit)+' · '+esc(r.locator),esc(r.observation),'<small>'+esc(r.limit)+'</small>'+link(r.url,r.file+' · PDF '+r.pdf_page))).join('')
 const clips=a=>a.map(r=>article(esc(r.label),esc(r.fact),link(r.url,'Source page'))).join('')
 const aliases={1215:'Lugokanskoe',258:'Bukuka',260:'Antonova Gora',261:'Belukha',605:'Shakhtama',1402:'Darasun gold',9898:'Darasun sand',335:'Teremkyn',1304:'Talatui',1595:'Delmachik 2004',41431:'Delmachik 2016',20521:'Delmachik 1987',15379:'Delmachik River',266:'Dedovogorskoye'}
 const jump=k=>route('passports/'+k,aliases[k]||'ID '+k)
 const head='<h3>Transbaikalia · Chita</h3><nav>'+Object.entries(tags).map(([k,t])=>route(k,t,tab===k)).join('')+'</nav>'
 const form=s=>'<div id="shFilters">'+s+'</div>'+box
 const nav=ids=>'<nav>'+ids.map(jump).join('')+'</nav>'
 const warning=t=>t?'<small style="color:#ffcd88">'+esc(t)+'</small>':''
 if(tab==='lugokan'){
  root.innerHTML=head+lugokanView(key,route,jump)
 }else if(tab==='archive'){
  const first=d.titles.filter(t=>t.plan_title)
  root.innerHTML=head+'<h3>Two plans. Still no sample key.</h3><p>The 1915 mine plan and the 1913 exploration plan each occupy one sheet. The catalogue supplies the titles. The drawings remain unseen.</p>'+
   first.map(t=>article(esc(t.plan_title),t.dates+' · Ф '+t.fond+' / '+t.inventory+' / '+t.case+' · '+esc(t.note),link(t.url,'Chita catalogue · row '+t.row))).join('')+
   '<small>Ontoev tied 3/56 to pit 18. Buk-4 contains bismuthinite, which also occurs elsewhere. No link from either plan to the modern vein quartz.</small>'+
   '<nav>'+go('map/KUK-1','Bukuka on globe')+go('reefmap/archive/300898','Ontoev · 1956 report')+jump('258')+go('druk/archive','Mine files and closure')+route('growth','Compare stages')+'</nav>'+
   '<details><summary>Which Sherlovogorsk archive?</summary><p>Р-1908 inventory 2 describes technical projects and reports. Its public counter returns zero items. The physical holdings remain open. Р-254 has 21 personnel inventories. Р-2348 concerns the Bukuka settlement council.</p>'+link(repo+'Matra-archive.csv','Three archive checks')+'</details>'+
   bukuka80()+'<h3>Where to look next</h3>'+clips(d.notes.slice(0,4))+papers(d.events.filter(r=>r.category==='archive'&&r.deposit==='Bukuka'))+
   '<details><summary>Five catalogues · 10,227 rows checked</summary>'+rows(d.archive.map(v=>['Ф '+v.fond,v.entries+' rows · '+v.mining_leads+' keyword leads']))+
   '25 title hits for Букук. Fourteen related files, two spelling variants and nine land or settlement matches kept out. '+
   csv('titles','All title decisions')+' · '+csv('cases','1,103 mining leads')+
   d.titles.filter(r=>!r.plan_title).map(t=>article('Ф '+t.fond+' / '+t.inventory+' / '+t.case+' · '+t.status,esc(t.note),link(t.url,t.dates+' · row '+t.row))).join('')+'</details>'
 }else if(tab==='passports'){
  const current=d.rows.find(v=>v[0]===(key||'258'))
  const inside=new Map()
  for(const [k,v] of d.inside)inside.set(k,[...(inside.get(k)||[]),v])
  root.innerHTML=head+'<h3>1,600 deposit passports</h3><p>All 81 pages for Zabaykalsky Krai. Six of 1,606 rows repeat. IDs identify records. The catalogue includes superseded editions and unworked deposits.</p>'+
   nav(['258','1215','605','1402','9898','266','41431'])+
   form(query('Russian name, studied English name, ID, material or sheet')+pick('chGate','Review',[['','All IDs'],['w','Tungsten query'],['repeat','Repeated row'],['near','Satellite interior'],['same','Shared coordinates'],['note','Mining word in note'],['checked','Precision checked']]))+
   '<small>Note hits include nearby mines, planned production and even a substation called Quarry. Names in English are search aids.</small>'+csv('passports','Every row')+' · '+csv('details','20 detail checks')+' · '+link(straitsReport+'-evidence.csv','1215 check')+' · '+csv('interiors','Polygon tests')
  function show(v){
   const [id,name,year,main,extra,district,sheet,tgf,rgf,lat,lon,hint,p,j,n,xy,ed,w]=v
   const original=d.details.find(r=>r.id===id)
   const refs=d.links.filter(r=>r.passport===id||r.compare===id)
   const file='rfregion'+(p===1?'':p)+'.html'
   return article(esc(name)+' · '+id,esc(main)+(extra?'<br>+ '+esc(extra):''),
    rows([['Year / TGF / RGF',year+' · '+tgf+' / '+rgf],['Area',district],['Sheet',sheet],['Lat, lon',lat+', '+lon],['IDs at point',xy],['IDs with RGF',ed||'—'],['Page occurrences',n]])+
    warning(original?original.status+' · approx. ±60′ as printed. Passport status says nothing about operations.':id==='1215'?'±60′ as printed. Deposit location only. No working inferred.':'Individual precision and status unchecked. No working inferred.')+
    (id==='1215'?route('lugokan','Four inclusion groups'):'')+
    (w?'<small>Also returned by the tungsten query.</small>':'')+(hint?'<small>Keywords in notes · '+esc(hint)+'</small>':'')+
    link('https://reports.geologyscience.ru/kadastr_view_one.php?id='+id,'Open passport')+' · '+source(file,'Regional list '+p+' / '+j)+
    (refs.length?rows(refs.map(t=>[t.reason,fmt(t.metres)+' m'])):'')+
    (inside.has(id)?'<p>Strict satellite interior only. No operation identified.</p><nav>'+inside.get(id).map(k=>go('map/'+k,k+' ↗')).join('')+'</nav>':'')+
    '<small>'+link('#registers/chita/passports/'+id,'Record link')+'</small>')
  }
  list(d.rows,(v,q)=>{
   const k=$('chGate').value
   return (!q||normalize([aliases[v[0]],...v.slice(0,9),v[17]?'tungsten':''].join(' ')).includes(q))&&(!k||({w:v[17],repeat:v[14]>1,near:inside.has(v[0]),same:v[15]>1,note:v[11],checked:v[0]==='1215'||d.details.some(r=>r.id===v[0])})[k])
  },r=>r[0]+' · '+r[1]+' · '+r[2],show,current)
 }else if(tab==='compare'){
  const distances=(a,b)=>rows(d.links.slice(a,b).map(t=>[t.reason,fmt(t.metres)+' m']))
  const lines=d.bearings.filter(t=>t.candidate==='41431')
  root.innerHTML=head+'<h3>Which Delmachik?</h3><p>Eight nearby records describe distances from or to a worked gold deposit. Two pairs repeat evidence. Six distinct statements fit the hard-rock district more closely than the river, but cannot fix a pit boundary.</p>'+nav(['20521','1595','41431','15379'])+
   '<small>Distance mismatch by neighbour in km · shorter is closer</small><svg role="img" aria-label="Eight distance mismatches. See values below." viewBox="0 0 310 189" style="width:100%;display:block">'+lines.map((t,i)=>{
    const y=i*23+9,r=d.bearings.find(a=>a.candidate==='15379'&&a.neighbour===t.neighbour)
    return '<text x="1" y="'+(y+5)+'" font-size="11" fill="#c6dcdc">'+t.neighbour+'</text><rect x="53" y="'+(y-6)+'" height="5" width="'+(t.abs_km_error*23)+'" fill="#79dbc9"/><rect x="53" y="'+y+'" height="5" width="'+(r.abs_km_error*23)+'" fill="#efbb82"/>'
   }).join('')+'</svg><small>Teal · 2016 hard rock. Amber · river. Shared scale in km.</small>'+
   '<details><summary>Check the direction and distance tests</summary>'+lines.map(t=>article(t.neighbour+' · '+t.stated_km+' km '+t.from_candidate,esc(t.sense),
    rows(d.bearings.filter(r=>r.neighbour===t.neighbour).map(s=>[s.candidate,s.screen_km+' km · '+s.azimuth_deg+'°']))+link('https://reports.geologyscience.ru/kadastr_view_one.php?id='+t.neighbour,'Original note'))).join('')+csv('bearings','32 comparisons')+'</details>'+
   distances(9,12)+clips(d.notes.slice(5))+'<h3>Which goldfield?</h3>'+papers(d.events.filter(t=>t.category==='mine'&&t.deposit==='Darasun'))+distances(6,9)+nav(['1402','335','1304','9898'])+
   '<h3>Shakhtama · 32 veins worked</h3>'+papers(d.events.filter(t=>t.deposit==='Shakhtama'&&['archive','mine'].includes(t.category)))+clips([d.notes[4]])+
   distances(3,6)+'<nav>'+jump('605')+go('map/10085928','MRDS')+go('map/NEU-509','Enterprise record')+'</nav>'+
   '<h3>Three tungsten mines</h3>'+distances(0,3)+nav(['258','260','261'])+csv('distances','Positions and bearings')+'<small>Distances use the source positions. Their accuracy is much lower than the calculation precision.</small>'
 }else if(tab==='growth'){
  root.innerHTML=head+'<h3>Stages and crosscutting evidence</h3><small>15 interpretations. Stage order belongs to its study. Intergrowth labels do not date individual fluid samples.</small>'+papers(d.events.filter(r=>r.category==='growth'))+csv('chronology','Evidence register')
 }else if(tab==='fluid'){
  const current=d.fluid.find(r=>r.id===(key||'S14'))
  root.innerHTML=head+'<h3>45 microthermometry groups</h3><small>Shakhtama · 21 rows, Σn 227. Darasun · 24 rows, Σn 170, including 20 rows attributed to earlier work. Ranges are printed in source order. Never pair endpoints as a single analysis.</small>'+
   '<nav>'+['S05','S11','S14','D01','D15','D21'].map(k=>route('fluid/'+k,k)).join('')+'</nav>'+
   form(query('Sample, type or group')+pick('chHost','Host',all('All hosts',d.fluid.map(v=>v.host))))+
   '<details><summary>Methods and limits</summary>'+papers(d.events.filter(r=>r.category==='method'))+'</details>'+csv('readings','Every group')
  list(d.fluid,(r,q)=>(!q||normalize([r.id,r.sample,r.type,r.stage_or_timing,r.origin].join(' ')).includes(q))&&(!$('chHost').value||r.host===$('chHost').value),
   r=>r.id+' · '+r.sample+' · '+r.host, r=>article((r.id[0]==='S'?'Shakhtama':'Darasun')+' · '+esc(r.sample),esc(r.host+' · '+r.stage_or_timing+' · '+r.type+' · n '+r.n),
   rows([['Th °C',r.Th_C],['NaCl eq wt%',r.NaCl_eq_wt_pct],['Basis',r.basis],['Eutectic °C',r.eutectic_C],['Also printed',r.additional_eutectic_C],['Ice °C',r.ice_C],['Solid °C',r.solid_C],['Hydrate °C',r.hydrate_C],['CO₂ melt °C',r.CO2_melt_C],['CO₂ Th °C',r.CO2_hom_C],['Density g/cm³',r.density_g_cm3],['Pressure bar',r.pressure_bar]].filter(t=>t[1]))+
   warning(r.caution)+'<small>'+esc(r.origin)+' · Не опр. = undetermined. A dash remains a dash.</small>'+link(r.url,r.locator+' · row '+r.body_row)),current)
 }else if(tab==='bulk'){
  const ids=[...new Set(d.bulk.map(t=>t.field))]
  root.innerHTML=head+'<h3>What was dissolved?</h3><p>Prokofiev et al. · 24 bulk quartz samples. Darasun and Teremkyn represent the main stage. Talatui mixes early and main fluids.</p>'+
    '<div>'+pick('chField','Table 5 · compare a field',ids.map(t=>[t,t]),ids.includes(key)?key:'Na')+'</div><div id="chBulk"></div>'+
    '<details><summary>Eight means outside bounds</summary>'+d.bulk.filter(t=>t.review.includes('mean outside')).map(t=>route('bulk/'+t.field,t.deposit+' · '+t.field)).join(' ')+'</details>'+
    '<small>108 chemical and ratio summaries plus nine physical summaries. Seven means fall outside ordered bounds, one outside an inverted pair. Two pairs are inverted and two cells contain a single value. e-3 means ×10⁻³. No recipe settings changed.</small>'+
    papers(d.events.filter(r=>r.file==='dar2010.pdf'&&r.category==='method'))+csv('chemistry','Printed ranges and means')
  const choose=()=>{
   const f=$('chField').value
   $('chBulk').innerHTML=d.bulk.filter(t=>t.field===f).map(t=>article(t.deposit+' · '+t.sample_count+' samples',esc(t.fluid_population+' · '+t.method),
    rows([['Max–min',t.max_min],['Mean',t.mean||'blank'],['Unit',t.unit]])+warning(t.review)+link(t.url,'p. 408 · row '+t.table_row+' · cols '+t.columns))).join('')+
    link('#registers/chita/bulk/'+encodeURIComponent(f),'Link to this field')
  }
  $('chField').onchange=choose;choose()
 }
}
