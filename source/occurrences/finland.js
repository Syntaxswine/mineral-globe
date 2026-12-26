// One mine ID can have two statuses. Deposit attributes remain separate.
const finlandView=(()=>{
 const btn=(key,label,on=false)=>'<button class="inlineButton" data-fi="'+esc(key)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(label)+'</button>'
 const csv=k=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Finland-'+k+'.csv',k+' CSV')
 const tabs={mine:'Mines',nearby:'Overlaps',islands:'Åland',chem:'Pampalo',groups:'Salinity',lapland:'Lapland',sequence:'Growth'}
 const go=k=>btn('point/'+k,'On globe ↗')
 const byid=(d,k)=>d.mines.find(r=>r.site===k&&!r.decision.startsWith('Same'))
 const card=(d,k)=>k.startsWith('AXH-')?btn('islands/'+k,'Inspect Åland register ↗'):
  btn('mine/'+k,'GTK mine history ↗')+(k==='GTK-156'?btn('chem/341','Pampalo fluid inclusions ↗'):'')
 const refs=()=>'<small>GTK Open License CC Attribution 4.0 · '+link('https://gtkdata.gtk.fi/MDaE/pages/layer_description.html','Mineral Deposits and Exploration')+' · '+link('https://www.gtk.fi/en/open-licence/','CC BY 4.0')+' · Dec 2026. Selected, regrouped and compared.</small>'
 const choices=(id,label,rows,current)=>'<label>'+label+'<select id="'+id+'">'+rows.map(([k,t])=>'<option value="'+esc(String(k))+'"'+(k===current?' selected':'')+'>'+esc(String(t))+'</option>').join('')+'</select></label>'
 function boundary(data,k){
  const v=data.finland.boundaries.find(t=>t.site===k)
  return '<div class="fiBounds"><small>'+(data.pointChanges[k]===''?'Outside simplified global coastline':'Inside global map unit')+
   '</small><b>'+esc(v.municipality)+' · '+(v.relation==='Inside'?'inside municipality':'nearest municipality only')+'</b>'+
   '<small>'+v.boundary_m+' m from the mapped boundary · '+link(v.source,'Statistics Finland 2026')+' · '+csv('boundaries')+'</small>'+
   (v.contour_id?'<p>'+v.ring_test+' the nearest closed '+link(v.contour_query,'5 m contour')+' by '+v.contour_distance_m+' m. '+
     (v.low_1m==='1'?'Both low-area layers flag the rounded grid point.':'Both low-area layers return NoData. No elevation follows.')+
     ' '+link(v.low_query,'Åland terrain check')+'. Boundaries and contours cannot establish current water levels.</p>':'')+'</div>'
 }
 function mine(d,key,element,data){
  const a=byid(d,key)||byid(d,'GTK-156')
  const active=d.mines.filter(r=>r.site&&!r.decision.startsWith('Same')).sort((x,y)=>x.MINE_NAME.localeCompare(y.MINE_NAME))
  const variants=d.mines.filter(r=>r.site===a.site)
  const dep=d.deposits.find(r=>r.DEPOSIT_ID===a.DEPOSIT_ID)
  const others=active.filter(r=>r.DEPOSIT_ID===a.DEPOSIT_ID&&r.site!==a.site)
  const near=d.nearby.filter(t=>t.site===a.site)
  const icon=k=>btn('mine/'+k,byid(d,k).MINE_NAME,a.site===k)
  return '<p>238 status records describe 235 mine IDs and 225 deposits. The map includes 214 mine IDs. Twenty-one development projects lack extraction evidence.</p>'+
   choices('fiMine','Mine or quarry',active.map(r=>[r.site,r.MINE_NAME+' · '+r.MAIN_COMMODITY_MINED+' · '+r.MINE_ID]),a.site)+
   '<div class="fiFlex">'+['GTK-156','GTK-159','GTK-205','GTK-355','GTK-242','GTK-51'].map(icon).join('')+'</div>'+
   '<article id="fiMineFacts"><small>'+a.site+' · '+esc(a.region)+' · '+esc(a.MINING_ACTIVITY_TYPE||'Method unspecified')+'</small>'+
   '<h3>'+esc(a.MINE_NAME)+(a.MINE_ALTERNATIVE_NAMES?' · '+esc(a.MINE_ALTERNATIVE_NAMES):'')+'</h3>'+
   '<p>'+variants.map(r=>esc(r.MINE_STATUS)).join(' + ')+' · '+(a.MINING_START_YEAR?a.MINING_START_YEAR+'–'+(a.MINING_END_YEAR||'end unspecified')+' · '+a.YEARS_MINED+' recorded years':'No start year')+'</p>'+
   (variants.length===2?'<p class="gold">One mine, two statuses. Both repeat the same production. Count once.</p>':'')+
   (a.MINE_STATUS==='Under development'?'<p class="gold">Ore extraction recorded during a project classed as under development. Commercial operation remains unconfirmed.</p>':'')+
   '<div class="fiTons"><span>Main product<b>'+esc(a.MAIN_COMMODITY_MINED)+'</b></span><span>Ore mined<b>'+esc(a.TOTAL_ORE_MINED||'—')+'</b></span><span>Ore processed<b>'+esc(a.TOTAL_ORE_PROCESSED||'—')+'</b></span><span>Waste mined<b>'+esc(a.TOTAL_WASTE_MINED||'—')+'</b></span></div>'+
   '<p>Production · '+esc(a.PRODUCTION||'No quantity given')+'</p><small>GTK totals have no annual breakdown here. Status as recorded, updated '+a.updated+'.</small>'+
   boundary(data,a.site)+'<p>'+go(a.site)+link(a.LINK_TO_DATABASE,'GTK database')+' · '+csv('mines')+'</p>'+
   (a.site==='GTK-156'?btn('chem/341','Inspect 310 fluid inclusions ↗'):'')+
   (near.length?btn('nearby/'+a.site,'Compare '+near.length+' nearby records'):'')+
   (a.region==='Åland Islands'?btn('islands','Compare Åland registers'):'')+'</article>'+
   '<article><b>Deposit '+a.DEPOSIT_ID+' · '+esc(dep.NAME)+'</b>'+
   '<p>'+esc(dep.DEPOSIT_TYPE||'Type unspecified')+' · '+esc(dep.DISTRICT||dep.PROVINCE||'District unspecified')+'</p>'+
   '<p>Host rock · '+esc(dep.HOST_ROCKS||'Unreported')+'<br>Wall rock · '+esc(dep.WALL_ROCKS||'Unreported')+'</p>'+
   '<p>Deposit commodities · '+esc([dep.ALL_MAIN_COMMODITIES,dep.OTHER_COMMODITIES].filter(Boolean).join(', '))+'</p>'+
   '<small>A deposit can have other constituents beyond its reported products. Mine and deposit grid points differ by '+a.deposit_offset_m+' m. '+csv('deposits')+'</small>'+
   (others.length?'<p>Also listed at this deposit · '+others.map(t=>icon(t.site)).join('')+'</p>':'')+'</article>'+
   '<details><summary>Check the coordinates and sources</summary>'+variants.map(r=>'<p>'+link(r.query,'Layer '+r.layer+' · OBJECTID '+r.OBJECTID)+' · '+esc(r.MINE_STATUS)+' · '+(r.thematic?'also on commodity layer '+r.thematic:'absent from commodity layers')+'</p>').join('')+
   '<p>EPSG 3067 · '+a.service_x.toFixed(3)+' E, '+a.service_y.toFixed(3)+' N. Published WGS84 · '+a.LAT_WGS84+'°, '+a.LON_WGS84+'°. Grid check differs by '+a.utm_check_m+' m. This checks conversion only.</p></details>'+
   '<details><summary>Why some sites are missing</summary><p>43 thematic layers miss 42 IDs present in the consolidated services. All 195 thematic records have exact counterparts there. Three development-only projects have both ore and production figures and are mapped.</p>'+
   '<b>Development only · held off map</b>'+d.mines.filter(r=>!r.site).map(r=>'<p>'+link(r.LINK_TO_DATABASE,r.MINE_NAME)+' · '+esc(r.MAIN_COMMODITY_MINED)+'</p>').join('')+'</details>'+refs()
 }
 function nearby(d,key){
  const rows=d.nearby.filter(t=>!key||key===t.site)
  return '<p>Compare 214 GTK mine IDs with 87 previously published Finland records. '+d.nearby.length+' pairs lie within 2 km. Distance can suggest shared workings or adjacent mines. No identities or quantities have been combined.</p>'+
   (key?btn('nearby','All pairs'):'')+csv('nearby')+
   rows.map(t=>'<article>'+btn('mine/'+t.site,t.mine)+' · '+t.distance_m+' m · '+btn('point/'+t.compare,t.other+' ↗')+'<small>'+t.site+' and '+esc(t.compare)+'</small></article>').join('')
 }
 function islands(d,key,element,data){
  const a=d.areas.find(r=>r.site===key)||d.areas.find(r=>r.site==='AXH-1277')
  return '<p>Three GTK mine points and three extraction areas recorded by Åland. A registered area can contain many workings.</p>'+
   d.areas.filter(r=>r.site).map(r=>btn('islands/'+r.site,r.label,r===a)).join('')+
   '<article id="fiArea"><small>'+a.register+' · '+a.components+' mapped component'+(a.components>1?'s':'')+'</small><h3>'+esc(a.label)+' · '+a.material+'</h3><p>'+esc(a.observation)+'</p>'+
   '<p>The point represents the largest register component. Circular outlines may be conventional symbols. The boundary of extraction remains unknown.</p>'+
   boundary(data,a.site)+go(a.site)+link(a.source,'Registered geometry')+' · '+csv('areas')+'</article>'+
   (a.site==='AXH-1277'?'<h3>Four workings, two circles, three named pits</h3><p>Laurén sampled two walls of the western pit and material from two dumps. The paper gives no key to the two circles. Compare magnetite separates below, in percent.</p>'+
    d.magnetite.map(r=>'<article><b>'+r.material+'</b><small>Ti '+r.Ti_pct+' · V '+r.V_pct+' · Cr '+esc(r.Cr_pct)+' · '+link(r.source,'Table 1, col. '+r.column)+'</small></article>').join('')+
    '<p>Solid magnetite analyses only. The eastern dump supplied pegmatite. Its iron source is a separate geological question.</p>'+btn('sequence','Compare growth evidence')+csv('magnetite'):'')+
   '<h3>GTK mine points</h3>'+d.mines.filter(r=>r.region==='Åland Islands').map(r=>btn('mine/'+r.site,r.MINE_NAME+' · '+r.MAIN_COMMODITY_MINED)).join('')+
   '<details><summary>Four unresolved descriptions</summary>'+d.areas.filter(r=>!r.site).map(r=>'<p>'+r.register+' · '+r.label+' · '+r.observation+'</p>').join('')+'</details>'+
   '<small>Screened 1,870 register features. '+d.leads.length+' textual matches include incidental damage and landmarks. '+csv('leads')+' · Ålands landskapsregering · '+link('https://www.arcgis.com/home/item.html?id=5e1725b01c994196b97436b335841bb1','Fornminnen · CC BY 4.0')+' · Dec 2026, selected, summarized and reprojected.</small>'
 }
 const elements='Li B Na Mg S Cl K Ca Mn Fe Cu Zn As Br Rb Sr Ag Sb Cs Ba W Au Pb'.split(' ')
 const thermal=['Tm Ice','Tm Cla','T q3','Th carb'],sal='Salinity (FIA avg)'
 const raw=d=>d.pampalo.filter(r=>r.kind==='FI')
 const lab=a=>a.sample+' · '+a.fia+' · FI '+a.fi
 const entry=(d,key)=>raw(d).find(r=>r.row===Number(key))||raw(d).find(r=>r.row===341)
 const col=e=>{const i=elements.indexOf(e)+8;return (i>=26?'A':'')+String.fromCharCode(65+i%26)}
 function chem(d,key,element){
  const a=entry(d,key),all=raw(d),i=all.indexOf(a)
  const group=d.groups.find(g=>g.first_row===a.fia_row),rows=d.pampalo.filter(g=>g.fia_row===a.fia_row)
  const stats=rows.filter(r=>r.kind!=='FI')
  const dots=all.map(r=>typeof r[element]==='number'?r[element]:+r[element].slice(1))
  const logs=dots.map(y=>y>0?Math.log10(y):null),positive=logs.filter(Number.isFinite)
  const lo=Math.floor(Math.min(...positive)),hi=Math.ceil(Math.max(...positive))
  const y=z=>14+158*(hi-z)/(hi-lo||1),x=j=>46+j*1.91
  const samples=[...new Set(all.map(q=>q.sample))]
  const count=all.filter(t=>typeof t[element]==='number').length
  const grid=Array.from({length:hi-lo+1},(_,j)=>'<path stroke="#405866" d="M43 '+y(lo+j)+'H644"/><text x="37" y="'+(4+y(lo+j))+'" text-anchor="end" fill="#c0d6df" font-size="11">10<tspan dy="-4" font-size="8">'+(lo+j)+'</tspan></text>').join('')
  const bands=samples.map((s,k)=>{
   const first=all.findIndex(t=>t.sample===s)
   const w=1.91*all.filter(t=>t.sample===s).length
   return '<rect x="'+(x(first)-1)+'" y="7" width="'+w+'" height="172" fill="'+(s===a.sample?'#376272':k%2?'#1a3a4c':'#122d3d')+'"/><text x="'+(x(first)+w/2-1)+'" y="196" fill="#d3e1de" text-anchor="middle" font-size="12">'+(k+1)+'</text>'
  }).join('')
  const marks=all.map((r,j)=>{
    if(logs[j]===null)return ''
    const bound=typeof r[element]!=='number'
    return '<g data-fi="chem/'+r.row+'" transform="translate('+x(j)+' '+y(logs[j])+')"><title>'+esc(lab(r)+' · '+col(element)+r.row+' · '+r[element])+'</title>'+
     (bound?'<path d="M-2 -1 L0 2 L2 -1" stroke="#efba8e" stroke-width="1.1"/>':'<circle r="2.3" fill="#8adfd1"/>')+'</g>'
  }).join('')
  const pick=choices('fiEl','Analyte',elements.map(c=>[c,c+' · '+col(c)]),element)
  return '<h3>Pampalo · gold in quartz veins</h3><div class="fiSelect">'+pick+
    choices('fiRow','Sample · group · inclusion',all.map(t=>[t.row,t.row+' · '+lab(t)]),a.row)+'</div>'+
    '<small>'+count+' numeric · '+(positive.length-count)+' usable upper limits · μg/g on a log scale</small>'+
    '<svg viewBox="0 0 658 202" id="fiPlot" role="img" aria-label="Element values and detection limits by sample in workbook order">'+
    bands+grid+marks+(logs[i]===null?'':'<circle cx="'+x(i)+'" cy="'+y(logs[i])+'" r="6" stroke="#fff" stroke-width="1.6" pointer-events="none"/>')+'</svg>'+
    (positive.length<all.length?'<p class="gold">X358 and X447 read &lt;0. Both strontium limits are unresolved. Neither appears on the log scale.</p>':'')+
    '<small><span class="fiNum">● Value</span> · <span class="gold">⌄ Upper limit</span> · sample '+(samples.indexOf(a.sample)+1)+' of 9. Shading follows workbook order. It does not show age.</small>'+
    '<div class="fiFlex">'+(i?btn('chem/'+all[i-1].row,'← Previous'):'')+'<button class="inlineButton" data-fi="chem/341" data-symbol="Au">AD341 · Au</button><button class="inlineButton" data-fi="chem/453" data-symbol="S">M453 · S</button>'+(i+1<all.length?btn('chem/'+all[i+1].row,'Next →'):'')+'</div>'+
    '<article id="fiReceipt"><small>'+esc(lab(a))+' · A'+a.sample_row+' / B'+a.fia_row+' / C'+a.row+'</small>'+
    '<h3>'+element+' · '+esc(String(a[element]))+' μg/g · '+col(element)+a.row+'</h3>'+
    (a[element]==='<0'?'<p class="gold">Nonpositive limit printed. Exclude from quantitative comparisons.</p>':typeof a[element]==='string'?'<p class="gold">Below the reported limit. No concentration assigned.</p>':'')+
    '<p>'+stats.map(s=>s.kind+' '+esc(String(s[element]===''?'—':s[element]))+' ('+col(element)+s.row+')').join(' · ')+(stats.length?' · published summaries':'Single inclusion · no summary')+'</p>'+
    '<div class="fiFlex">'+rows.filter(r=>r.kind==='FI').map(r=>btn('chem/'+r.row,'FI '+r.fi,r===a)).join('')+'</div>'+
    '<p>'+thermal.map(t=>t+' '+(a[t]===''?'—':a[t]+' °C')).join(' · ')+'</p>'+
    '<p>H'+a.row+' · '+a[sal]+' wt% NaCl equivalent · '+esc(group.salinity_review)+'</p>'+
    btn('groups/'+a.row,'Audit salinity ↗')+btn('sequence','Growth evidence ↗')+'</article>'+
    '<div id="fiCells">'+elements.map(e=>'<button data-element="'+e+'" aria-pressed="'+(element===e)+'"><span>'+e+'</span> '+esc(String(a[e]))+'</button>').join('')+'</div>'+
    '<p>LA-ICPMS · all 23 concentrations in μg/g. Sulfur has coarser rounding. Only inclusions with laser data appear. No row-level growth stage is assigned.</p>'+
    '<small>Sheet “Summary of FI data” · '+link(a.source,'Original XLS')+' · '+link('https://doi.org/'+a.doi,'Paper')+' · '+csv('pampalo')+'</small>'+btn('mine/GTK-156','Back to mine')
 }
 function groups(d,key){
  const active=entry(d,key),current=d.groups.find(g=>g.first_row===active.fia_row)
  const mixed=d.groups.filter(g=>g.salinity_review.includes('hold'))
  const table=g=>'<article><b>'+g.sample+' · group '+g.fia+'</b><small>H'+g.first_row+'–H'+g.last_FI_row+' · '+esc(g.salinity_review)+'</small>'+
   raw(d).filter(t=>t.fia_row===g.first_row).map(t=>btn('chem/'+t.row,'H'+t.row+' · '+t[sal],t.row===active.row)).join('')+'</article>'
  return '<h3>One column, five unresolved groups</h3>'+
   '<p>The workbook calls column H an assemblage average in wt% NaCl equivalent. Of 58 groups, 49 repeat a single value, four have one row, and five contain different values. Keep the five out of group estimates until the authors’ calculation is clear.</p>'+
   choices('fiGroup','Inspect a group',d.groups.map(g=>[g.first_row,g.sample+' · '+g.fia+' · '+g.count+' rows']),current.first_row)+table(current)+
   '<h3>All five conflicts</h3>'+mixed.filter(g=>g!==current).map(table).join('')+(mixed.includes(current)?'<small>Includes the selected group above.</small>':'')+
   '<p>Open any cell to compare the ice or clathrate readings on that row. Groups labelled L and V retain the letters in the workbook.</p>'+csv('groups')
 }
 function lapland(d,key){
  const a=d.lapland.find(r=>r.row===Number(key))||d.lapland[0]
  return '<h3>Hirvilavanmaa · separate study</h3><p>Choose a row of Table 2. Compare primary (P) and pseudosecondary (PS) inclusions in reference 57. Their ranges separate within a single breccia. S means secondary.</p>'+
   '<div class="fiFlex">'+d.lapland.map(r=>btn('lapland/'+r.row,r.row+' · '+r.type+' '+r.origin,r===a)).join('')+'</div>'+
   '<article id="fiCold"><b>'+a.type+' · '+a.setting+' · '+a.origin+' ('+a.references+')</b><p>NaCl equivalent · wt%<br>Ice '+(a.ice_wt_pct_eq||'—')+' · clathrate '+(a.clathrate_wt_pct_eq||'—')+'</p>'+
   '<p>CO₂ · '+(a.CO2_vol_pct||'—')+' vol%<br>CO₂ melting '+(a.TmCO2_C||'—')+' · homogenization '+(a.ThCO2_C||'—')+' °C</p>'+
   '<p>First melting '+(a.TmInitial_C||'—')+' · liquid–vapour homogenization '+(a.ThLV_C||'—')+' · total '+(a.ThTotal_C||'—')+' °C</p>'+
   '<small>Printed ranges. Total refers to final halite dissolution. Endpoints across fields are unpaired. '+esc(a.method)+'</small></article>'+
   '<p>The authors treat calculated salinities as maxima because other dissolved salts may contribute. The table includes a 5.0–6.4 range for type II despite the text describing 9–22 overall.</p>'+
   link(a.source,'Table 2')+' · '+link(a.discussion,'Discussion')+' · '+csv('lapland')
 }
 function sequence(d){
  return '<p>Keep the populations separate. The Pampalo abstracts describe early and late fluids but provide no row-by-row key to the workbook.</p>'+
   d.history.map(r=>'<article><small>'+r.site+' · '+r.type+'</small><b>'+esc(r.observation)+'</b><p>'+esc(r.limit)+'</p>'+link(r.source,r.locator)+'</article>').join('')+csv('history')
 }
 function open(data,route,jump,back,element='Au'){
  const d=data.finland,[tab,key]=route.split('/')
  const pages={mine,nearby,islands,chem,groups,lapland,sequence}
  display('Finland and Åland','<section id="fiPanel">'+btn('back','← Mine directory')+
    '<div class="awTabs">'+Object.keys(tabs).map(k=>btn(k,tabs[k],k===tab)).join('')+'</div>'+pages[tab](d,key,element,data)+'</section>')
  const show=(k,e=element)=>open(data,k,jump,back,e)
  const panel=$('fiPanel')
  panel.onclick=e=>{
   const el=e.target.closest('[data-element]')?.dataset.element
   if(el)return show(route,el)
   const target=e.target.closest('[data-fi]'),k=target?.dataset.fi
   if(!k)return
   if(k==='back')return back()
   if(k.startsWith('point/'))return jump(k.slice(6))
   show(k,target.dataset.symbol||element)
  }
  panel.onchange=e=>{
   const id=e.target.id,v=e.target.value
   if(id==='fiEl')show(route,v)
   else show(({fiRow:'chem/',fiMine:'mine/',fiGroup:'groups/'})[id]+v)
  }
 }
 return {card,open}
})()
