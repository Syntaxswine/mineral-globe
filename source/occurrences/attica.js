function atticaView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['vein']
 const u=atticaData.urls,cache={}
 function data(k){
  const [fields,values]=atticaData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={vein:'Vein 80',spots:'Spot files',growth:'Textures',lists:'Two lists',geode:'Core & rim',fluids:'Fluids',isotopes:'Isotopes',leach:'Chloride',grid:'Mine plan',places:'Ancient sites',oxford:'Conflicts'}
 const jump=(k,l,on=false)=>go('attica/'+k,l,on)
 const csv=(k,l)=>link(repo+'Attica-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('places/'+id.replace('PLY-','').replace('TPX-377240','377240QAgr'),id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='places'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="atticaPanel"><h3>Lavrion · Changing mineral growth</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 840 mapped and held places<input type="search" id="atFilter" placeholder="Place, material, country or ID"></label><p id="atHits" aria-live="polite">Selected record and 99 others</p>':'')+
   '<div class="irSelect">'+pick('atPick',label,options(list),current[key])+'</div><div id="atRead"></div>'+p(link(repo+'Attica.md','Evidence guide')+' · '+csv('sources','Source files & hashes'))+'</section>'
  const sel=$('atPick')
  const paint=()=>{
   $('atRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/attica/'+tab+'/'+sel.value,'Direct link'))

  }
  sel.onchange=paint
  if(filter)$('atFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.description,t.material,t.types,t.id,t.site,t.country,t.hold].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('atHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 const simple=n=>String(+Number(n).toFixed(3))
 const gen=t=>t.generation==='I'?'Early':'Late'
 const rowName=t=>t.name.split(',')[0]
 const nav=(...s)=>'<nav class="atJump">'+s.join('')+'</nav>'
 const range=(series,limit,unit,zero=0)=>{
  const x=a=>70+249*(+a-zero)/(limit-zero)
  return svg(unit+' · observed range and arithmetic mean',50+series.length*49,
   txt(10,17,unit)+txt(67,17,zero,blue)+txt(300,17,limit,blue)+
   series.map((a,i)=>{
    const c=i?mint:amber,y=34+49*i
    return txt(9,y+4,a.label,c)+'<path d="M70 '+y+'H319" stroke="#274659" stroke-width="2"/><path d="M'+x(a.low)+' '+y+'H'+x(a.high)+'" stroke="'+c+'" stroke-width="8" stroke-linecap="round"/><circle cx="'+x(a.mean)+'" cy="'+y+'" r="4.5" stroke="'+c+'" stroke-width="2" fill="#07131c"/>'+
     txt(70,y+21,simple(a.low)+' – '+simple(a.high)+'   ·   mean '+simple(a.mean)+'   ·   n '+a.n)
   }).join(''))
 }
 const spots=[...data('epma').map(t=>({...t,key:'E'+t.line,kind:'EPMA'})),...data('laser').map((t,i)=>({...t,key:'L'+(i+1),kind:'LA-ICP-MS'}))]
 const sourceFiles=p(link(u['esm1.docx'],'Tables · DOCX')+' · '+link(u['esm2.7z'],'Laboratory files · 7z')+' · '+pdf('pl',7,'Figure 3'))
 if(tab==='vein')return show(p('Does the later sphalerite have less iron? Select a sample to compare the two generations in the same rock.'),'Plaka district · sample',data('samples'),'sample',t=>t.sample+' · '+t.area,'FL8012',r=>{
  const k=r.sample
  const panels=['EPMA','LA-ICP-MS'].map(m=>{
   const rows=data('iron').filter(t=>t.sample===k&&t.method===m).map(t=>({...t,label:gen(t)}))
   const gap=data('gaps').find(t=>t.sample===k&&t.method===m)
   const details=rows.map(t=>{
    const e=data('published').find(p=>p.sample===k&&p.generation===t.generation)
    return [gen(t),m==='EPMA'?'ESM 1.5 row '+t.esm15_row+' · '+t.reported_mean+' wt% · n '+t.reported_n:'Table 1 · '+e.reported_geomean+' wt% · '+simple(e.calculated)+' replay · '+e.n_fe+' of '+e.n_total]
   })
   return title(m==='EPMA'?'Electron probe · Fe in sphalerite':'Laser · Fe in sphalerite')+range(rows,14,'wt% Fe')+
   (gap?p('Lowest early minus highest late · '+simple(gap.gap_wt)+' percentage points.'+(gap.drop_both_min_decline?' Remove one spot per generation and the mean still drops by at least '+simple(gap.drop_both_min_decline)+' points.':' One late spot. No omission test.')):warn('One generation sampled. No local comparison.'))+
   (m==='LA-ICP-MS'?p('The bars use arithmetic means. Compare the published geometric means below after excluding flagged Fe cells.'):k==='FL8012'?warn('Seven early spots survive in both worksheets. The summary gives eight. No missing spot was inferred.'):'')+table(details)+
   nav(...rows.map(t=>jump('spots/'+spots.find(b=>b.kind===m&&b.sample===k&&b.generation===t.generation&&['include','same','changed'].includes(b.state)).key,gen(t)+' spots')))
  })
  const trails=data('growth').filter(t=>t.site===k)
  return title(k+' · '+r.area)+p(esc(r.style))+
   (trails.length?p(esc(trails.at(-1).observation))+nav(...trails.map(t=>jump('growth/'+t.id,t.locator))):'')+
   panels.join('')+table([['ESM 1.1',r.lat_text+' N · '+r.lon_text+' E'],['To MED 1935',r.to_med1935_m+' m assuming WGS84'],['Sulfides',r.sulfides]])+
   warn('Solid chemistry. The list for Mine 80 cannot place ankerite or epsomite in either growth stage.')+nav(jump('lists/1935','Mine 80 list'))+
   sourceFiles+p(csv('gaps','Range tests')+' · '+csv('iron','Spot statistics')+' · '+csv('published','Table 1 replay'))
 })
 if(tab==='spots')return show(p('103 probe rows and 141 laser spots. The yellow flag applies to the Fe cell. Other elements can have different flags.'),'Workbook · spot',spots,'key',t=>t.sample+' · '+t.kind+' · '+(t.line||t.source)+' · '+t.generation+' · '+t.state,'E595',r=>{
  const t=data('samples').find(t=>t.sample===r.sample)
  return title(r.line?t.epma:t.laser)+p('Sphalerite '+esc(r.generation)+' · '+esc(r.state))+
   (r.line?table([['Line',r.line],['Raw '+r.raw_cell,r.raw_wt+' wt% Fe'],['Processed '+r.processed_cell,r.fe_wt?r.fe_wt+' wt% Fe':'Row omitted']])+
    (r.state==='changed'?warn('The processed Fe value is half the raw entry. Cause unresolved. Both values are preserved.'):''):
    table([['File',r.source],['Diameter',r.size_um+' µm'],['Fe '+r.cell,r.fe_ug_g+' µg/g'],['2 SE '+r.se2_cell,r.se2_ug_g+' µg/g'],['Limit '+r.dl_cell,r.dl_ug_g+' µg/g']])+
    p(r.state==='yellow'?'Excluded by the authors’ inclusion flag.':r.state==='mixed'?'I/II is excluded from both groups.':'Fe measured against zinc as internal standard.'))+
   nav(jump('vein/'+r.sample,'Compare this sample'))+sourceFiles+p(csv('epma','EPMA cells')+' · '+csv('laser','Laser cells'))
 })
 if(tab==='growth')return show(p('Which contacts establish order? Each observation is local to its source.'),'Texture or interpretation',data('growth'),'id',t=>t.site+' · '+t.locator,'13',t=>
  title(t.site+' · '+t.method)+p(esc(t.observation))+warn(t.limit)+p(link(u[t.file]+'#page='+t.page,t.locator+' · PDF '+t.page)+' · '+csv('growth','Observations'))+
  nav(t.file==='pl.pdf'?jump('vein/'+t.site,'Compare Fe'):jump('geode','Calcite bands'),jump('lists','Lists and limits')))
 if(tab==='lists')return show(p('L22 and L49 share all 38 lists. Eight list both minerals, seven only ankerite, one only epsomite and 22 neither. Unlisted minerals could be present.'),'Mineral Evolution Database · locality',data('lists'),'med',r=>r.med+' · '+rowName(r),'1935',r=>
  title(r.name)+table([['Ankerite · L22',r.ankerite],['Epsomite · L49',r.epsomite],['Export row',r.source_row+' · position '+r.position],['Closest site',r.nearest+' · '+r.metres+' m'],['Within 1 km',r.within_1km],['Radii covering point',r.radii]])+
  warn('Nearby ancient sites can have a 10 km accuracy radius. A shared list gives no contact or growth order.')+
  nav(file(r.nearest),jump('lists/10472','Esperanza'),jump('vein','Vein 80 tests'))+
  title('Closest contrasts · strict mineral lists')+
  p('Hold the other flag fixed. The best of 76 epsomite contrasts shares 30 of 43 other terms. For ankerite the best of 148 shares 24 of 39. Neither isolates one mineral.')+
  nav(jump('lists/10470','Sounion 6'),jump('lists/10471','Sounion 19'),jump('lists/8009','Km-3'),jump('lists/8007','Serpieri'))+
  p(link('#mineral-layers/overprint/L22','Ankerite pattern')+' · '+link('#mineral-layers/overprint/L49','Epsomite pattern')+' · '+csv('distances','Distances ≤15 km')+' · '+csv('lists','38 lists')))
 const pops=data('populations')
 if(tab==='geode')return show(p('A calcite geode grew over fluorite at Thorikos. Compare the trapped fluids from its centre and edge.'),'Measured property',[{id:'salt',label:'Salinity · wt% NaCl equivalent'},{id:'heat',label:'Homogenisation temperature · °C'}],'id',t=>t.label,'salt',r=>{
  const salt=r.id==='salt'
  const rows=(salt?[24,30]:[23,29]).map((n,i)=>({...pops[n-1],label:i?'Rim':'Core'}))
  return title(salt?'A gap of 2.0 percentage points':'The ranges overlap')+range(rows,salt?12:140,salt?'wt%':'°C',salt?0:90)+
   p(salt?'The saltiest rim reading is below the least saline core reading. Raman estimates, six core and 25 rim readings.':'The rim includes the whole core interval. The means differ by 13 °C. This alone cannot establish cooling.')+
   warn('Different counts for salt and temperature. The table cannot pair the readings by cavity or identify a mixing fraction.')+
   nav(jump('geode/'+(salt?'heat':'salt'),salt?'Compare temperature':'Compare salinity'),jump('growth/8','Growth bands'),jump('leach/6','Chloride'),jump('grid/M6','Mine 6 lead'))+
   p(pdf('sc',204,'Table 9')+' · '+pdf('sc',203,'Figure 72')+' · '+csv('populations','All ranges'))
 })
 if(tab==='fluids')return show(p('Five thermal populations and four gas groups. Gas percentages refer only to the non-water fraction.'),'Scheffer · table field',pops,'id',t=>t.name+' · '+t.field,'18',t=>
  title(t.field)+p(esc(t.name))+
  table([['Method',t.method],['Low / high',t.low?t.low+' / '+t.high:''],['Mean',t.mean],['Count',t.n],['Row',t.line]])+warn(t.note)+
  nav(jump('leach/4','Chloride test'),jump('geode','Core and rim'))+p(pdf('sc',t.page,'Table '+t.table)+' · '+csv('populations','All fields')))
 if(tab==='isotopes')return show(p('Hydrogen and oxygen isotope values in ‰. Modelled water depends on calibration and assumed temperature. Repeated values need not be independent assays.'),'Scheffer · Table 11',data('isotopes'),'id',t=>t.name+' · '+t.side+' '+t.line,'28',r=>
  title(r.name)+table([['δD',r.dD],['δ¹⁸O water',r.d18O_fluid],['δ¹⁸O solid',r.d18O_solid],['Model water',r.d18O_model],['Assumed °C',r.temperature],['Calibration',r.calibration]])+
  p(pdf('sc',206,'Table 11')+' · '+csv('isotopes','Both halves'))+nav(jump('isotopes/22','Rim'),jump('isotopes/28','Core')))
 if(tab==='leach')return show(p('Bulk crush-leach ratios and a check on the chloride scale. Compare endpoints only.'),'Table 13 · host',data('leach'),'line',t=>t.name,'4',r=>{
  const tests=data('tests').filter(t=>t.source==='T13 · Cl '+r.line)
  return title(r.name)+table([['Cl · mmol/kg',r.cl_min+' – '+r.cl_max],['Cl/Br · molar',r.molar_min+' – '+r.molar_max],['Cl as NaCl wt%',tests.map(t=>simple(t.calculated)).join(' – ')],['Comparison wt%',r.reference_min+' – '+r.reference_max]])+
   p(esc(r.note))+(tests.some(t=>t.verdict==='conflict')?warn('Conflict. Ice melting at −4.6 °C gives 7.307 wt% for pooled fluorite. The chloride maximum implies 12.494 wt% on a pure NaCl scale. The populations may differ. No correction applied.'):'')+
   p('Screen only. Multiply mmol/kg by 0.005844 assuming NaCl per kg solution. Mixed salts and pooled samples restrict interpretation.')+
   p(pdf('sc',209,'Table 13')+' · '+pdf('sc',204,'Ice data')+' · '+csv('tests','18 checks')+' · '+link(u['equation.html'],'Ice equation'))
 })
 if(tab==='grid')return show(p('Thorikos · five mine symbols and four shafts. The map names a Greek grid. The survey history describes UTM zone 35N. Test both before identifying a sample.'),'Plan mark',data('plan'),'id',t=>(t.id[0]==='S'?'Shaft ':'Mine ')+t.id.slice(1),'M6',r=>{
  const all=data('grids'),pts=all.filter(t=>t.epsg==='32635')
  const x=a=>159+(+a-24.054)*39700,y=b=>44+(37.742-b)*49950
  const plot=(a,b,c,label,active)=>'<circle cx="'+x(a)+'" cy="'+y(b)+'" r="'+(active?7:4)+'" fill="'+c+'"/>'+txt(x(a)+(label==='S1'?-41:10),y(b)+(label==='S2'?-9:4),label,c)
  const f=data('photos')[0],t=pts.find(t=>t.id===r.id)
  return title('Figure 65 · distance to outcrop')+
   table(all.filter(t=>t.id===r.id).map(t=>['EPSG '+t.epsg,t.photo_m+' m · '+t.basis]))+
   svg('Conditional UTM placement relative to the Thorikos field photograph',351,
    txt(10,15,'WGS84 · 35N assumed',blue)+txt(291,15,'N ↑')+
    data('symbols').map(t=>'<circle cx="'+x(t.lon)+'" cy="'+y(t.lat)+'" r="6" fill="none" stroke="#9bb2cb" stroke-width="1.5"/>').join('')+
    pts.map(q=>plot(q.lon,q.lat,q.id===r.id?amber:mint,q.id,q.id===r.id)).join('')+
    '<circle cx="'+x(f.lon)+'" cy="'+y(f.lat)+'" r="10" fill="none" stroke="white" stroke-width="2"/>'+
    '<path d="M20 316h45" stroke="white" stroke-width="2"/>'+txt(20,335,'100 m')+txt(89,335,'White · photo    Grey · p. 19',blue))+
   warn('The datum is uncertain. Mine 6 is 2.37 m from the photo point under one interpretation, inside the symbol width. This cannot identify the sampled opening.')+
   table([['Plan grid',r.east+' E · '+r.north+' N'],['Nearest p. 19 mark',t.symbol_m+' m'],['Silver mine GPS',t.gps_m+' m'],['Photo',f.dms]])+
   nav(file('PLY-503211161'),jump('growth/1','Fluorite contacts'))+
   p(pdf('explore',r.page,'Plan')+' · '+pdf('explore',19,'District')+' · '+pdf('stal',191,'Survey history')+' · '+pdf('sc',194,'Figure 65')+' · '+csv('grids','All controls'))
 })
 if(tab==='places')return show(p('664 historical references in 28 present-day reporting areas. Another 176 are held for review. Pleiades contributors · CC BY 3.0. '+link(u['credits.html'],'Credits')+' · '+link(u['license.html'],'Reuse')),'Place or held record',[...data('places'),...data('valley')],'id',t=>(t.site||'Held '+t.id)+' · '+t.name,'503211161',r=>
  title(r.name)+p(esc(r.description))+(r.hold?warn('Held · '+r.hold):nav(globe(r.site)))+
  table([['Area',r.country],['Source types',r.types],['Material',r.material||'Unknown'],['Coordinate',r.lat?r.lat+' · '+r.lon:''],['Source precision',r.precision],['Components',r.components],['Accuracy radius',r.radius?r.radius+' m':'Unknown'],['Places row',r.row]])+
  warn('A gazetteer position can represent a district, settlement or complex. A precise label may still have kilometre-scale uncertainty.')+
  p(link(r.url,r.row?'Pleiades · '+r.id:'ToposText')+' · '+csv('places','Screen')+' · '+csv('locations','Source components'))+nav(jump('grid','Mine plan'),jump('oxford','Check names')))
 if(tab==='oxford'){
  const a=data('addresses')
  return show(p('Oxford lists Agrileza and Thorikos at exactly the same coordinates. Compare both with the silver mine GPS and the Agrileza field reference.'),'Source row',a.filter(t=>t.site==='TPX-377240'),'key',t=>t.key+' · '+t.label,'Q3-13',r=>
   title(r.label)+p(esc(r.lat+' · '+r.lon))+table(a.filter(t=>t.key===r.key).map(t=>[t.site,t.metres+' m']))+
   warn('Shared coordinates can hide different places. Neither a nearby silver mine nor a matching quarry name resolves these records.')+
   nav(file('PLY-503211161'),jump('places/377240QAgr','Agrileza'),jump('oxford/Q56-9','Thorikos row'))+
   p((r.key.startsWith('Q')?pdf('russell',r.key.slice(1).split('-')[0],'Russell · quarries'):link(u['mines.html'],'Wilson · mines'))+' · '+csv('addresses','Name checks')+' · '+csv('oxford','2,191 row tests')))
 }
}
