// The licence, mine, sample and deposit can occupy different positions.
const pipesView=(()=>{
 const s=Object.fromEntries(Object.entries(pipesData).map(([name,[head,...rows]])=>
  [name,rows.map(r=>Object.fromEntries(head.map((k,j)=>[k,r[j]])))]))
 const titles={fields:'Diamond fields',siberia:'Russian archives',karowe:'Karowe survey',fluids:'Udachnaya fluids',phases:'Crystal chemistry',links:'Operation links'}
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Pipes'
 const csv=(k,t)=>link(repo+'-'+k+'.csv',t)
 const cite=(f,t,n)=>link(s.sources.find(r=>r.file===f).url+(n?'#page='+n:''),t)
 const button=(a,k,t)=>'<button class="inlineButton" data-'+a+'="'+esc(k)+'">'+esc(t)+' ↗</button>'
 const btn=(k,t)=>button('pipes-view',k,t||titles[k])
 const start=btn('fields','Diamond fields and pipes')
 const jump=k=>button('arctic-mine',k,k+' on Earth')
 const more=(t,b)=>'<details class="waterMore"><summary>'+esc(t)+'</summary>'+b+'</details>'
 const grid=(head,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+head.map(t=>'<th>'+esc(t)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+esc(v??'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 const point=r=>esc(r.latitude+'°, '+r.longitude+'°')
 const entry=(r)=>'<p><b>'+esc(r.name)+'</b> · '+esc(r.country)+'<br>'+esc(r.decision)+' · '+point(r)+'<br>'+
  esc('XLS row '+r.row+' · '+r.key+' · '+r.production+' / '+r.location+' / '+r.deposit+(r.errata?' · ERRATA':''))+
  (r.compare?'<br>'+btn('siberia/'+r.compare,'Compare passport '+r.compare)+' · '+fmt(r.separation_m)+' m between references':'')+
  (r.discovery||r.first_output?'<br><small>'+esc('Discovery '+(r.discovery||'—')+' ('+r.disc_precision+') · Output '+(r.first_output||'—')+' ('+r.prod_precision+')')+'</small>':'')+
  '<br>'+(r.site?jump(r.site):'Held off map')+' '+cite('dia.zip','Workbook')+'</p>'
 function archive(r){
  const t=s.cards.find(x=>x.id===r.id)
  return '<p><b>'+esc(r.name)+'</b> · '+link(r.source,'№ '+r.id)+'<br>'+esc(r.passport+' / '+r.edition+' · '+r.sheet)+
   '<br>'+esc(r.district)+' · '+point(r)+'<br>'+cite(r.file,'Search p. '+r.page+' · row '+r.row)+
   (t?' · '+esc(t.catalogue)+' passport · ±60′':' · Detail unchecked')+
   (r.other_editions?'<br>Same passport '+r.other_editions.split(' | ').map(k=>btn('siberia/'+k,k)).join(' '):'')+
   (r.asset?'<br>'+link(r.assessment,r.asset+' · '+r.division+' · '+r.method)+' '+jump(r.site):'')+'<br>'+esc(r.scope)+'</p>'
 }
 function directory(key,focus){
  const ru=key==='siberia',data=ru?s.passports:s.screen
  const chosen=data.find(r=>(ru?r.id:r.row)===+focus)
  const values=[...new Set(data.map(r=>ru?r.edition:r.country))].sort()
  return (chosen?'<section class="waterMore" data-pipes-selected>'+(ru?archive:entry)(chosen)+'</section>':'')+
   '<div data-pipes-index="'+key+'"><p><label>Find <input data-query type="search" style="max-width:95%" placeholder="'+
   (ru?'Удачная, Q-49, 8542…':'Mine, river or key…')+'"></label> <select aria-label="'+(ru?'Edition':'Country')+'" data-group style="max-width:95%"><option value="">'+
   (ru?'Every edition':'All countries')+'</option>'+values.map(v=>'<option>'+esc(v)+'</option>').join('')+'</select> '+
   '<select data-outcome aria-label="Decision" style="max-width:95%"><option value="">Every decision</option><option value="map">Mapped</option><option value="hold">Held</option>'+
   (ru?'<option value="prior">Through 1991</option>':[...new Set(data.map(r=>r.decision))].filter(v=>v!=='Historical reference').sort().map(v=>'<option>'+esc(v)+'</option>').join(''))+
   '</select></p><p data-tally role="status"></p><div data-results></div><button class="inlineButton" data-next-page>Show 20 more</button></div>'
 }
 function filter(box,add=false){
  const ru=box.dataset.pipesIndex==='siberia',q=box.querySelector('[data-query]').value.toLowerCase().trim(),group=box.querySelector('[data-group]').value
  const choice=box.querySelector('[data-outcome]').value
  const list=(ru?s.passports:s.screen).filter(r=>(!group||(ru?r.edition:r.country)===group)&&
   (!choice||(choice==='map'?!!r.site:choice==='hold'?!r.site:choice==='prior'?+r.edition<1992:r.decision===choice))&&
   (!q||[r.id,r.name,r.asset,r.passport,r.sheet,r.district,r.site,r.key,r.row,r.country,r.edition,r.division].join(' ').toLowerCase().includes(q)))
  const shown=Math.min(list.length,add?Number(box.dataset.shown)+20:20)
  box.dataset.shown=shown
  box.querySelector('[data-tally]').textContent=fmt(list.length)+' records · '+fmt(list.filter(t=>t.site).length)+' mapped · '+shown+' shown'
  box.querySelector('[data-results]').innerHTML=list.slice(0,shown).map(ru?archive:entry).join('')
  box.querySelector('[data-next-page]').hidden=shown===list.length
 }
 function fields(focus){
  return '<h3>From a river name to a working</h3><p>PRIO lists 1,175 diamond localities in 53 countries. We mapped 416 historical production references in 26 countries. A single point may stand for many workings. '+cite('prio.html','Gilmore et al.')+'</p>'+
   more('How to read the codes', '<p>Y, YA and YC record production, respectively unspecified scale, artisanal and commercial. A1 means the authors found coordinates in a source. Accuracy varies. P, S, M and U are primary, secondary, marine and unknown. ERRATA includes uncertain classifications.</p>'+
   '<p>Dates are codes. 1946 can mean earlier. Parentheses show precision. January 1 may stand for a year. Do not use these fields as an opening chronology. '+cite('code.pdf','Codebook §§4.10–4.27',13)+'</p>'+
   '<p>Rows 1009 and 1010 share TZ011DIA. Keep Usongo and Uduhe separate. '+btn('fields/1009','Usongo')+' '+btn('fields/1010','Uduhe')+'</p>')+
   more('Review all 53 countries',grid(['Country','Rows','Mapped','Status held','Location held','Other'],s.countries.map(t=>Object.values(t))))+
   more('Five field visits in Shinyanga', '<p>IPIS surveyed 447 mining and processing sites across four regions in northwest Tanzania in 2018. Five diamond sites appear in two groups. Individual coordinates remain unresolved. '+tanzaniaView.btn('diamonds','Two approximate areas')+' · '+cite('tzsurvey.pdf','IPIS §3.3.2',32)+' · '+cite('ip2.html','Download status')+'</p>'+
    grid(['Area','Sites','Activity'],s.gaps.map(r=>[r.district,r.count,r.kind])))+
   '<p>'+csv('screen','All decisions')+' · '+btn('fields/814','Check the Udachnaya offset')+'</p>'+directory('fields',focus)
 }
 function siberia(focus){
  return '<h3>Different editions of one deposit</h3><p>330 diamond entries across 292 passport numbers. 198 editions date to 1991 or earlier. '+csv('passports','Directory')+'</p>'+
   '<p><b>Approximate areas.</b> All 28 checked diamond cards warn ±60 arcminutes. Extra digits do not locate a shaft or a specimen. Current refers to the passport. The 19 working references rely on '+cite('ass0.pdf','Micon’s 2018 assessment',8)+'.</p>'+
   '<p>'+btn('siberia/42940','Zarnitsa · three editions')+' '+btn('siberia/10848','Mir · suspension')+' '+btn('siberia/8542','Udachnaya')+'</p>'+
   more('Bukuka · pit 18 remains open','<p>'+cite('rf258.html','Tungsten passport 258')+' gives a 1981 deposit reference with the same warning. No pit number or tie to the 2019 samples. A field sketch or sample ledger could distinguish the workings.</p>')+
   directory('siberia',focus)
 }
 function map(){
  const x=a=>(a-339450)/16,y=a=>(7625600-a)/16
  const poly=s.vertices.map(r=>x(r.east)+','+y(r.north)).join(' ')
  return '<svg role="img" aria-label="Karowe mining licence with drill collars, geographic and UTM positions, AK6-S and the earlier facility" width="100%" class="karowePlan" viewBox="0 0 420 501">'+
   '<rect width="420" height="501" rx="12" fill="#0a202b"/><path d="M34 72V30l-5 11m5-11 5 11M294 466h62.5" stroke="#b1dad9" fill="none" stroke-width="2"/>'+
   '<polygon points="'+poly+'" fill="#163943" stroke="#79cebd" stroke-width="2"/><g font-size="13" fill="#ccede6"><text x="29" y="22">N</text><text x="309" y="455">1 km</text><text x="54" y="441">ML 2008/6L</text></g>'+
   s.collars.map(t=>'<circle cx="'+x(t.printed_N)+'" cy="'+y(t.printed_E)+'" r="3.5" fill="'+(t.flag?'#0a202b':'#b2dfdc')+'" stroke="#b2dfdc"><title>'+esc(t.hole+' · '+(t.flag||'no flag'))+'</title></circle>').join('')+
   s.positions.map((t,i)=>{
    const [u,v,label]=[[174,343,'DMS'],[49,277,'UTM'],[233,270,'AK6-S'],[263,62,'AFR-BWA009']][i]
    const a=x(t.east),b=y(t.north),color=['#ffc778','#ffc778','#ff9ca7','#bbcbe1'][i]
    return '<g fill="'+color+'"><line x1="'+a+'" y1="'+b+'" x2="'+(u+(i===1?29:14))+'" y2="'+(v-14)+'" stroke="'+color+'"/><circle cx="'+a+'" cy="'+b+'" r="4.5"/><text x="'+u+'" y="'+v+'" font-size="15">'+label+'</text></g>'
   }).join('')+'</svg>'
 }
 function karowe(){
  return '<h3>Two positions, 978 m apart</h3><p>'+jump('KDM-1')+' '+cite('kar1.pdf','Property §4.1',75)+' · '+cite('kar1.pdf','Licence corners',79)+'</p>'+map()+
   '<p>Both positions are inside ML 2008/6L. The UTM point and the gas sample are inside the collar outline. The geographic point (DMS) sits 674 m beyond it. It remains the published property reference.</p>'+
   '<p>Small circles mark 2017 drill collars. Hollow circles have survey warnings. The result holds with those seven omitted. The enclosing polygon shows drilling coverage. Pit boundaries remain separate.</p>'+
   grid(['Reference','Inside licence','To edge · m','To AK6-S · m'],s.positions.map(t=>[t.reference,t.inside?'Yes':'No',t.licence_edge_m,t.gas_distance_m]))+
   '<p>'+button('reef-view','gases/9','AK6-S · gas evidence')+' '+jump('AFR-BWA009')+'</p>'+
   more('Why test the axes?', '<p>Both editions put six digits under Northing and seven under Easting. Switching them places all 15 collars inside the licence in UTM 35S. The datum is assumed WGS84. Both reports may reuse one survey. '+cite('kar0.pdf','2019',134)+' · '+cite('kar1.pdf','2023 study',131)+'</p>'+
   grid(['Hole','Printed N','Printed E','Survey'],s.collars.map(t=>[t.hole,t.printed_N,t.printed_E,t.flag]))+'<p>'+csv('positions','Projection checks')+' · '+csv('vertices','Corners')+'</p>')
 }
 function fluids(){
  return '<h3>When is there a free fluid?</h3><p>'+jump('RFD-8542')+' '+button('reef-view','gases/19','UV-1 gas measurements')+'</p>'+
   '<p>Sharygin’s orthopyroxene bubbles show molecular CO₂. Golovin and colleagues saw no free volatile in another suite of olivine inclusions. The host rock and inclusion kind matter. Neither finding measures a precursor recipe.</p>'+
   [...new Set(s.fluid.map(t=>t.host))].map(k=>{
    const rows=s.fluid.filter(t=>t.host===k)
    return '<h3>'+esc(k)+'</h3><small>'+esc(rows[0].kind)+' · '+link(rows[0].source,rows[0].locator)+'</small>'+
     grid(['Observation','Value or limit','Method'],rows.map(t=>[t.observation,[t.value,t.upper].filter(v=>v!=null).join(' to ')+(t.unit?' '+t.unit:''),t.method]))+
     more('Read the limitations and figures',rows.map(t=>'<p><b>'+esc(t.observation)+'</b> · '+esc(t.scope)+' '+link(t.source,t.locator)+'</p>').join(''))
   }).join('')+
   '<h3>What grew first?</h3><p>The arrow indicates relative order. A plus sign shows association only. Each observation belongs to its own material.</p>'+
   s.growth.map(t=>'<p><small>'+esc(t.host+' · '+t.basis)+'</small><br><b>'+esc(t.first+(t.ordered?' → ':' + ')+t.second)+'</b><br>'+esc(t.scope)+' '+link(t.source,t.locator)+'</p>').join('')+
   '<p>'+csv('growth','Growth observations')+' · '+csv('fluid','Fluid evidence')+'</p>'
 }
 function phases(){
  const column=k=>s.melt.filter(r=>r.column===k)
  return '<h3>How much salt?</h3><p>The laser measured clusters of secondary melt inclusions in olivine. The authors assumed 50 wt% total because the internal standard was unknown. Compare relative patterns only. The methods call UV-01/03 “UV-1/03”. No specimen link to UV-1 has been established.</p>'+
   '<p>'+cite('ru1.pdf','Methods',10)+' · '+cite('ru1.pdf','Table 3 and footnote',42)+' · '+csv('melt','48 values')+'</p>'+
   grid(['Reported','Unit','UV-67/03 · 6','UV-01/03 · 12'],s.melt.slice(0,24).map(t=>[t.analyte,t.unit,...column(t.column).map(r=>r.reported)]))+
   '<h3>Inside individual crystals</h3><p>Golovin et al. (2003) used an electron microprobe on solids. These are phase compositions in wt%. Columns 3 and 4 of Table 1 follow one crystal from core to margin. '+cite('ru3.pdf','Original tables',3)+' · '+csv('phases','258 fields')+'</p>'+
   s.phases.filter(t=>t.row===1).map(t=>more(t.table+'.'+t.column+' · '+t.phase,
    '<p>'+esc(t.context+' · '+t.analyses+' analyses')+'</p>'+grid(['Field','Printed','Status'],s.phases.filter(v=>v.table===t.table&&v.column===t.column).map(v=>[v.field,v.printed,v.status])))).join('')
 }
 function links(){
  return '<h3>Three operation references</h3>'+s.links.map(r=>'<p><b>'+esc(r.name)+'</b> · '+link(r.yearbook,r.facility)+'<br>'+
   esc(r.scope)+' '+link(r.report,'Operator evidence')+'<br>'+link(r.survey,r.candidate)+' · '+esc(r.old_operator+' / '+r.operator)+'<br>'+jump(r.site)+'</p>').join('')+
   '<h3>Sample offsets</h3><p>Distances compare coordinates. They cannot identify a sampled working. Murowa M3 needs the locality record behind the supplementary table.</p>'+
   s.distances.map(r=>'<p>'+button('reef-view','gases/'+r.s1,r.sample)+' '+jump(r.site)+' · '+fmt(r.separation_m)+' m</p>').join('')+
   more('12 Russian identities still open',s.comparison.map(r=>'<p><b>'+link(r.yearbook,r.facility)+'</b> '+esc(r.name)+' · '+esc(r.operator)+'<br>'+esc(r.scope)+' '+link(r.report,'Table 1.1')+'<br>'+
    (r.leads?r.leads.split(' | ').map(jump).join(' '):'')+'</p>').join(''))+'<p>'+csv('links','Facility links')+' · '+csv('comparison','Open comparisons')+'</p>'
 }
 function card(id){
  if(id.startsWith('DIA-'))return btn('fields/'+(+id.slice(4)+1),'Check the production and location codes')
  if(id.startsWith('RFD-'))return '<p>Catalogue warning · ±60 arcminutes</p>'+btn('siberia/'+id.slice(4),'Passport and editions')+(id==='RFD-8542'?btn('fluids'):'')
  if(id==='KDM-1'||id==='AFR-BWA009')return btn('karowe','Compare the two Karowe positions')+btn('links')
  if(['AFR-ZWE056','AFR-SLE007'].includes(id))return btn('links','Operation and sample offsets')
  return ''
 }
 function open(k,f){
  display(titles[k],'<div class="mineDirectory atlasAudit" data-pipes="'+k+'" style="overflow-wrap:anywhere"><nav>'+
   Object.keys(titles).filter(v=>v!==k).map(v=>btn(v)).join(' ')+'</nav>'+({fields,siberia,fluids,phases,karowe,links})[k](f)+
   '<p>'+csv('sources','Source fingerprints')+' · '+link(repo+'.md','Methods and limits')+'</p></div>')
  const box=document.querySelector('[data-pipes-index]')
  if(box)filter(box)
 }
 document.addEventListener('click',e=>{
  const t=e.target.closest('[data-pipes-view]')
  if(t){
   const route='#pipes/'+t.dataset.pipesView
   if(location.hash===route)open(...t.dataset.pipesView.split('/'))
   else location.hash=route
  }
  if(e.target.hasAttribute('data-next-page')&&e.target.closest('[data-pipes-index]'))filter(e.target.closest('[data-pipes-index]'),true)
 })
 document.addEventListener('input',e=>{
  const box=e.target.closest('[data-pipes-index]')
  if(box)filter(box)
 })
 return {start,card,open}
})()
