// The four inventories give one year of extraction at deposit scale.
// Keep them distinct from time series and from the Ukrainian sample study.
const polandView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const pages={survey:'Poland',overlap:'Overlap',solotvyno:'Solotvyno',ions:'Brine notebook',growth:'Growth',comparison:'Compare',archive:'Archive'}
 const go=(to,label,on=false)=>'<button class="inlineButton" data-pl="'+esc(to)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(label)+'</button>'
 const locate=k=>go('map/'+k,'Locate '+k+' ↗')
 const doc=(t,title)=>link(repo+t+'.csv',title)
 const seq=['K','Mg','SO4'],labels=['K⁺','Mg²⁺','SO₄²⁻']
 function card(data,v,id){
  if(v.slt){
   const a=data.poland.sites[v.slt-1]
   return '<p class="gold">Extraction period in Table 1 · '+a.start+'–'+a.completion+'</p><p>Approximate area from the printed graticule. Other accounts differ on dates.</p>'+
    link(a.url,'Szűcs et al. · Table 1')+' '+go('solotvyno','Ten mine histories')+(v.slt===9?go('ions','Open mine 9 inclusion data'):v.slt===8?go('growth','Hopper crystal · sample 3'):'')
  }
  const p=v.pgi
  return '<p class="gold">2025 · '+(p.archive?'Archived MIDAS boundary':'MIDAS deposit boundary')+'</p>'+
   '<small>Interior of the largest of '+p.n+' mapped field'+(p.n===1?'':'s')+esc((p.field?' · '+p.field:'')+(p.doc?' · document '+p.doc:''))+' · 2025 county code '+esc(p.teryt)+'. Actual excavation limits unknown. Output applies to the deposit.</small>'+
   p.rows.map(r=>'<p><strong>'+esc(data.poland.labels[r.group])+' · '+esc(r.state)+'</strong><br>'+
    (r.output_kt==='-'?'Dash in extraction column':esc(r.output_kt)+' thousand tonnes'+(r.group==='copper'?' of ore · '+esc(r.Cu_kt)+' thousand tonnes Cu · '+esc(r.Ag_t)+' tonnes Ag':''))+'<br>'+
    link(r.url,'PIG-PIB · p. '+r.page+' · row '+r.lp+' · '+id.slice(4))+'</p>').join('')+
   (polishShapes.sketches[id.slice(4)]?go('overlap/'+id.slice(4),'Compare boundaries'):'')+
   (id==='PGI-287'?go('comparison','Wieliczka · brine evidence'):p.rows.some(r=>r.group==='copper')?go('growth','Calcite in the Lubin district'):'')+go('survey','Review the Polish survey')
 }
 function overlays(data,k){
  const title=n=>data.regional['PGI-'+n].name+' · '+n
  const site=k.split('/')[1]
  const pairs=polishShapes.pairs
  const start=pairs.findIndex(([a,b])=>site?(a===site||b===site):a==='19198'&&b==='21212')
  $('pgPairs').innerHTML=pairs.map(([a,b],i)=>'<option value="'+i+'">'+esc(title(a)+' / '+title(b))+'</option>').join('')
  $('pgPairs').selectedIndex=Math.max(0,start)
  const show=()=>{
   const [a,b,aa,bb,both]=pairs[$('pgPairs').selectedIndex]
   const shapes=polishShapes.sketches
   let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity
   for(const n of [a,b])for(const ring of shapes[n])for(const [x,y] of ring){
    x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)
   }
   const scale=Math.min(320/(x1-x0),216/(y1-y0))
   const path=n=>shapes[n].map(ring=>'M'+ring.map(([x,y])=>[(180+(x-(x0+x1)/2)*scale).toFixed(2),(126-(y-(y0+y1)/2)*scale).toFixed(2)].join(' ')).join('L')+'Z').join('')
   const rule=10**Math.floor(Math.log10(130/scale))
   const metres=rule*([5,2,1].find(m=>rule*m*scale<=130)||1)
   const colour=['#76dbc8','#ffba76']
   const layer=(n,j)=>'<path id="pgPath'+j+'" d="'+path(n)+'" fill-rule="evenodd" fill="'+colour[j]+'" fill-opacity=".28" stroke="'+colour[j]+'" stroke-width="1.35"/>'
   const memo=(n,j,area)=>{
    const refs=polishShapes.notes[n]||[]
    return '<article style="border-color:'+colour[j]+'"><b>'+esc(title(n))+'</b><p>'+(area/10000).toFixed(2)+' ha · '+(100*both/area).toFixed(2)+'% overlaps</p>'+locate('PGI-'+n)+' '+
     link(data.regional['PGI-'+n].url,refs.length?'Check NAKLADANIE · '+refs.length+' field entries':'MIDAS fields')+'</article>'
   }
   $('pgDiagram').innerHTML='<svg role="img" aria-label="Superimposed deposit boundaries in the Polish national grid" viewBox="0 0 360 270" style="display:block;width:100%;background:#0b1e29;border-radius:8px">'+
    layer(a,0)+layer(b,1)+'<g fill="#d2e9ee" font-size="11"><text x="331" y="18">N</text><path d="M335 22l4 13-4-3-4 3Z"/><path d="M16 251v5h'+(metres*scale)+'v-5" fill="none" stroke="#d2e9ee"/><text x="16" y="247">'+metres+' m</text></g></svg>'+
    '<nav><label><input type="checkbox" id="pgLayer0" checked> Teal</label><label><input type="checkbox" id="pgLayer1" checked> Amber</label></nav>'+
    '<b>Shared area · '+both.toLocaleString('en-US')+' m²</b>'+memo(a,0,aa)+memo(b,1,bb)+
    (a==='19198'&&b==='21212'?'<p>The source note says Bukówka 2 was separated from Bukówka. Both field B markers coincide. Table 2, page 103, rows 63–64 gives a dash for Bukówka and 191 thousand tonnes for Bukówka 2. Keep the separate IDs.</p>':'')+
    '<small>All fields per ID combined. Areas use original grid coordinates. Outlines simplified by 1 m for display. The source notes can include denials and missing information. Overlap cannot establish ownership, mine identity or simultaneous extraction.</small>'
   for(const j of [0,1])$('pgLayer'+j).onchange=()=>{$('pgPath'+j).style.visibility=$('pgLayer'+j).checked?'visible':'hidden'}
  }
  $('pgPairs').onchange=show
  show()
  return step=>{$('pgPairs').selectedIndex=($('pgPairs').selectedIndex+step+pairs.length)%pairs.length;show()}
 }
 function survey(p){
  return '<h3>What came out of the ground?</h3><p>Poland’s 2025 balance gives 12,203 rows for four commodity groups. The mapped subset has 7,365 extraction or working-history rows under 7,342 deposit IDs. A mine can work several deposits. A deposit can contain several quarries.</p>'+
   '<div class="pgBar"><span style="width:36.57%"></span></div><nav>'+go('dir/PL-YIELD','2,685 with reported amounts')+go('dir/PL-DASH','4,657 with dashes')+go('dir/','All 7,342 ↗')+'</nav>'+
   '<p>A dash carries no numerical value. Nineteen discontinued sand and gravel entries still report extraction in 2025. Another 22 report output in the year they left the balance.</p>'+
   '<h3>Choose a commodity</h3><nav>'+Object.entries(p.labels).map(([k,t])=>go('dir/PGI-'+k,t)).join('')+'</nav>'+
   '<p>E means regular extraction, T intermittent and Z discontinued. M means removed that year. We include M only with reported extraction and exclude appraisal-only rows. Filter by typing STATE-E, STATE-T, STATE-Z or STATE-M.</p>'+
   '<p>The coarse world map puts 17 markers across a border. All 8,578 field references pass the county check against Polish PRG boundaries. 842 deposits have multiple fields. We mark the interior of the largest. '+go('dir/PL-ARCHIVE','119 archive locations')+'</p>'+
   '<details><summary>What stayed off the map?</summary>'+Object.entries(p.decisions).filter(([k])=>k!=='mapped').map(([k,v])=>'<p>'+esc(k)+' · '+v.toLocaleString('en-US')+'</p>').join('')+'</details>'+
   '<h3>Two ways a single number can mislead</h3><p>At Sieroszowice, the same MIDAS number carries extraction for copper ore and a preliminary appraisal for salt. At Mikoszów, one stone entry carries a dash and another reports 83.77 thousand tonnes.</p>'+
   go('map/PGI-29','Sieroszowice')+' '+go('map/PGI-5785','Mikoszów')+
   '<p>The printed gravel rows sum to 171,318 thousand tonnes. The published total is 171,243. The ore and copper sums each exceed their totals by one thousand tonnes. Aggregation before rounding could explain the differences. We preserve the printed cells.</p>'+
   '<p>'+doc('Poland-extraction','Check every extraction row')+' · '+doc('Poland-fields','Check mapped fields')+'</p>'+
   '<h3>Across the Carpathians</h3>'+go('comparison','Wieliczka and Solotvyno →')
 }
 function salt(p){
  const s=p.sites[8]
  return '<h3>Ten names, nine histories of extraction</h3><p>A UAV map numbers ten Solotvyno workings. Its companion table says mine 10 never operated. Three points have independent gridded references.</p>'+
   p.sites.map(a=>'<article><b>'+esc(a.mine+' · '+a.name)+'</b><p>'+esc((a.start?a.start+'–'+a.completion+' · ':'')+a.decision)+'</p>'+(a.site?locate(a.site):'')+'</article>').join('')+
   link(s.url,'Numbered plan and Table 1')+' · '+doc('Solotvyno','Position register')+
   '<p>Table 1 ends extraction at mines 7, 8 and 9 in 1953, 2007 and 2008. Stoeckl and colleagues discuss later activity and flooding around 2010. Completion, flooding and abandonment may differ.</p>'+
   '<p>A separate Ukrainian table gives 1963–2008 for mine 9 operations and 2010 for liquidation. The 2021 extraction table starts in 1975. What happened between 1963 and 1975 remains open.</p>'+go('archive','Compare histories and report numbers')+
   '<p>We used the printed graticule around Figure 1. Its distance scale disagrees with that grid. Treat these positions as approximate mine areas. Sample collection points are unknown.</p>'+
   link(s.map_url,'Stoeckl et al. · map')+' · '+link(s.map_url.replace('#page=2','#page=3'),'Historical account')+
   '<h3>Which mine yielded the brines?</h3><p>Table 1 in the 2011 halite study places samples 14, 15, 18, 27 and 28 in mine 9. Sample 3 from mine 8 supplies crystal textures only.</p>'+go('ions','Follow mine 9 →')
 }
 function readings(p){
  const sample=$('pgSample').value
  const rows=p.fluids.filter(a=>a.sample===sample)
  const sampleLink=rows[0].url.replace('#page=15','#page='+(sample==='1'?7:6))
  $('pgPanel').innerHTML='<p class="gold">'+(sample==='1'?'Mukachevo borehole 6-T':'Solotvyno · mine 9')+' · sample '+sample+'</p>'+
   seq.map((el,j)=>{
    const same=rows.filter(r=>r.ion===el),a=same.filter(r=>r.category==='primary determination'),avg=same.find(r=>r.category==='printed mean')
    return '<article><b>'+labels[j]+' · g/L</b>'+a.map(r=>'<div class="pgRow"><i style="width:'+100*Number(r.g_L)/65+'%"></i>'+esc(r.g_L)+'</div>').join('')+'<small>'+(avg?'Printed mean · '+avg.g_L:'One reported determination')+'</small></article>'
   }).join('')+link(sampleLink,'Table 1 · host and location')+' · '+link(rows[0].url,'Table 3 · chemical determinations')+
   rows.filter(r=>r.source==='Prose').map(r=>'<p>'+link(r.url,'p. '+(244+r.page))+' · '+esc(r.category+' · '+r.ion+' '+r.g_L+' g/L')+'</p>').join('')+
   (sample==='27'?'<p>Two low-Mg readings were reinterpreted as secondary. An irregular inclusion in clear salt provides a separate comparison. Keep all three apart from the accepted primary population.</p>':sample==='28'?'<p>The authors question the 17.5 g/L sulfate reading. The two secondary readings and their stated mean come from another inclusion.</p>':'')
 }
 function archive(){
  const a=solotvynoArchive
  const study=(year,page,label)=>link(a.sources[year].url+'#page='+page,label)
  const r=a.range_audit
  const ranges=(key,label)=>'<article><b>'+esc(label)+'</b><p>'+r[key].map((v,i)=>labels[i]+' '+v.join('–')).join(' · ')+'</p></article>'
  return '<h3>Where did the ranges change?</h3><p>Solotvyno mine 9 and Mukachevo 6-T together. Seventeen printed sample means reproduce by rounding the individual readings to one decimal, half up. Sample 28 has a single magnesium reading. All concentrations are in g/L.</p>'+
   ranges('individual','38 primary determinations')+ranges('by_sample','Six sample summaries per ion')+
   ranges('abstract_245_summary_267','Abstract and English summary')+ranges('text_257','Main text')+
   '<p>Only the sulfate span in the prose matches the sample summaries. The original tables do not explain the other endpoints. Keep the printed values and the recalculation separate.</p>'+
   [1,13,15,23].map(i=>study('2011',i,'p. '+(244+i))).join(' · ')+
   '<h3>Follow a sample</h3><p>Of 17 samples in Table 1, six have Table 3 ion data. The authors explicitly excluded four hopper samples. They could have trapped surface water with a different composition from the brine at the basin floor.</p>'+
   '<p>A · no rhythms, B · rhythmic, C · rhythmic fragments, D · microrhythms. These are fabric descriptions. Ion readings have no band identifiers.</p>'+
   a.table1_pp250_251.map(s=>'<article><b>'+esc(s.site+' · sample '+s.sample)+'</b><p>'+esc(s.habit+(s.fabric?' · '+s.fabric:'')+' · '+s.evidence)+'</p>'+
    link(s.url,'p. '+s.page)+(s.evidence==='ions in Table 3'?' '+go('sample/'+s.sample,'See ion readings'):'')+'</article>').join('')+
   '<h3>Operating years and closure</h3><p>The Ukrainian study lists operation and liquidation separately. Dates here follow Table 2. The timeline in the Solotvyno tab follows the 2021 extraction table.</p>'+
   a.table2_p244.map(v=>'<article><b>Mine '+v.mine+' · '+esc(v.operations.replace(' ',' and '))+'</b><p>Liquidation · '+(v.liquidation||'unreported')+(v.levels?' · levels '+esc(v.levels):'')+'</p></article>').join('')+
   '<p>* The extra levels at 7 and 8 were planned and never built. Mines 3 and 4 have shared cells for the geometry. Mine 9 has 18 chambers on one level. The 2015 table labels −81 m as the floor at both 8 and 9.</p>'+
   study('2015',12,'Table 2 · p. 244')+' · '+study('2015',3,'Fig. 1 · working outlines')+
   '<h3>Floor or roof at mine 9?</h3><p>The Lviv account dates operations to 1975. It places the roof at −81 m and the floor at −146 m. The elevations differ by 65 m, although both studies report chambers 68 m high. A dated section with survey control could clarify which surfaces were measured.</p>'+
   '<p>Three shafts serve this one working. None of the five halite samples has a confirmed shaft or chamber. The Lviv authors describe flooding of the pumps in December 2008. A 2010 liquidation date can coexist with that event.</p>'+
   study('Lviv',4,'p. 75 · operation')+' · '+study('Lviv',5,'p. 76 · shaft diagram and levels')+
   '<h3>Eleven reports to find</h3><p>These are catalogue numbers cited in the bibliography. The underlying files remain unexamined. The 1973 natural brine report concerns a different type of evidence from brines trapped in crystals.</p>'+
   a.reports_cited_only.map(t=>'<article><b>'+esc(t.number+' · '+t.lead+' '+t.year)+'</b><p>'+esc(t.subject)+'</p>'+link(t.url,'Citation · p. '+t.page)+'</article>').join('')+
   '<p>The 1983 book by Kityk and colleagues remains the lead for the earlier seven-count aggregate. The mine, sample list and individual readings remain open.</p>'+
   study('2011',14,'1983 comparison')+' · '+study('2015',16,'Book citation')+' · '+link(repo+'Solotvyno-archive.json','Audit data')
 }
 function comparison(p){
  const groups=new Map()
  for(const a of p.fluids.filter(r=>!r.sample)){
   const key=a.source+' · '+a.locator
   if(!groups.has(key))groups.set(key,{url:a.url})
   groups.get(key)[a.ion]=a.g_L
  }
  return '<h3>Brines across the salt basins</h3><p>Reported means in g/L. Parentheses give the authors’ counts. The two Solotvyno entries in Table 2 refer to different studies.</p>'+
   [...groups.entries()].map(([k,a])=>'<article>'+link(a.url,k)+'<div class="pgCells">'+seq.map((el,j)=>'<span>'+labels[j]+' <b>'+esc(a[el])+'</b></span>').join('')+'</div></article>').join('')+
   '<h3>Which potassium mean?</h3><p>The five printed sample means are 17.8, 12.0, 13.9, 15.5 and 17.6 g/L. Their equal-weight mean is 15.36, which rounds to 15.4 as in Table 3. Table 2 reports 15.5. The raw weighting is unknown. These summaries overlap.</p>'+
   '<p>The Wieliczka row is a literature compilation. The MIDAS marker falls in the documented Sułków field. The paper does not assign the inclusions to that field.</p>'+go('map/PGI-287','Wieliczka')+' '+go('ions','Inspect mine 9 readings')
 }
 const css='<style>#pgBook nav,.pgCells{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}#pgBook [aria-pressed=true]{color:#ffda93;border-color:#cca357}#pgBook article{border-left:2px solid #63b4a4;padding:5px 0 6px 12px;margin:15px 0}#pgBook article p{margin:5px 0}.pgCells span{padding:5px 8px;background:#83b7b421;border-radius:4px}.pgBar,.pgRow i{display:block;height:6px;background:#579b93}.pgBar span{display:block;height:6px;background:#e8b674}.pgRow{display:flex;gap:10px;align-items:center;font-variant-numeric:tabular-nums}#pgSample{padding:7px;max-width:100%}</style>'
 function open(data,k,jump,back){
  const p=data.poland
  let body
  const overlap=k.split('/')[0]==='overlap'
  if(overlap)body='<h3>Two records, one patch of ground</h3><p>632 pairs share at least 1 m². In 85 pairs the overlap exceeds 90% of the smaller deposit.</p><label>Compare deposits <select id="pgPairs" style="max-width:100%;width:100%;padding:6px"></select></label><nav>'+go('prev','← Previous')+go('next','Next →')+'</nav><div id="pgDiagram"></div>'
  if(k==='survey')body=survey(p)
  if(k==='solotvyno')body=salt(p)
  if(k==='archive')body=archive()
  if(k==='comparison')body=comparison(p)+'<p>The prose ranges for K and Mg differ from the Table 3 summaries.</p>'+go('archive','Check ranges and sample selection')
  if(k==='comparison')body+='<button class="mineAction" data-frontier="brine">Recalculate Zbudza · 32 rows ↗</button>'
  if(k==='growth')body='<h3>Read the growth evidence</h3>'+p.events.map(t=>'<article><small>'+esc(t.site+(t.sample?' · '+t.sample:'')+' · '+t.kind)+'</small><p><b>'+esc(t.a+(t.kind==='order'?' → ':' · ')+t.b)+'</b></p><p>'+esc(t.reading)+'</p>'+link(t.url,t.locator)+'</article>').join('')+go('ions','Check the chemistry')
  if(k==='ions')body='<h3>Primary halite · 2011 study</h3><p>Galamay and Bukowski used ultramicrochemical analysis to measure dissolved ions. Na and Cl could not be reliably determined. The authors report 10–17% error with two or three repeats. A single determination can have much larger error. Each bar is a determination on a 0–65 g/L scale. The paper gives no key pairing ions across the columns.</p>'+
   link(p.fluids[0].url.replace('#page=15','#page=11'),'Method · p. 255')+'<p><label>Sample <select id="pgSample">'+[14,15,18,27,28,1].map(i=>'<option value="'+i+'">'+(i===1?'Mukachevo 6-T · 1':'Mine 9 · '+i)+'</option>').join('')+'</select></label></p><div id="pgPanel"></div>'+go('comparison','Check the pooled means')+' '+locate('SLT-9')
  display('Poland and the Carpathians',css+'<section id="pgBook">'+go('back','← Mine directory')+'<nav>'+Object.entries(pages).map(([i,t])=>go(i,t,k.split('/')[0]===i)).join('')+'</nav>'+body+
   '<p>'+link(repo+'Poland.md','Methods and sources')+' · '+doc('Carpathian-fluids','Fluid cells')+' · '+doc('Carpathian-growth','Growth register')+'</p></section>')
  const move=overlap?overlays(data,k):null
  if(k==='ions'){$('pgSample').onchange=()=>readings(p);readings(p)}
  $('pgBook').onclick=e=>{
   const to=e.target.closest('[data-pl]')?.dataset.pl
   if(!to)return
   if(to.startsWith('sample/')){
    open(data,'ions',jump,back)
    $('pgSample').value=to.split('/')[1]
    readings(p)
    return
   }
   if(to==='back')return back()
   if(to==='prev'||to==='next')return move(to==='prev'?-1:1)
   if(to.startsWith('dir/'))return back(to.slice(4),'PGI')
   if(to.startsWith('map/'))return jump(to.slice(4))
   open(data,to,jump,back)
  }
 }
 return {open,card}
})()
