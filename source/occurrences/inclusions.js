// Host observations are browsed separately from the geographic and water-proxy overlays.
const hosts=ordered.filter(k=>items[k].trapped.length)
const studyMeta=catalog.hostInfo
const isPooled=i=>studyMeta[i][1]==='pooled hosts'
const pooledOnly=hosts.filter(k=>items[k].trapped.every(isPooled))
$('studyCoverage').textContent=(hosts.length-pooledOnly.length)+' of '+ordered.length+' entries have host-specific observations. '+
  (pooledOnly.length?'Pooled results only for '+pooledOnly.map(k=>label(k)).join(', ')+'. ':'')+(ordered.length-hosts.length)+' entries have no linked study yet.'
const physical=n=>n!==null&&n!==undefined&&n!==''?esc(n):'—'
function renderHostUncertainty(inspect){
 const spectra=catalog.heldSpectra, modes=catalog.hostModes
 const chips=[...new Set(spectra.map(r=>r.chip))]
 const sum=(rows,k)=>rows.reduce((n,r)=>n+Number(r[k]),0)
 const fields=[
   ['reported','other_numbers','Unverified values','Excluding repeated Na'],
   ['upper limit','upper_limits','Upper limits','Exact amount unknown'],
   ['check calibration','calibration_checks','Repeated Na','Check calibration · 39,339 µg/g'],
   ['unresolved dash','unresolved_dashes','Unexplained dashes','7 Fe and 2 Sr cells']
 ]
 const source=spectra[0]
 $('uncertainty').innerHTML=
  '<div class="holdOverview"><strong>'+sum(spectra,'readings')+' held readings</strong> · '+spectra.length+' spectra · '+chips.length+' chips · <span>'+esc(source.locality)+'</span></div>'+
  '<div class="holdLayout"><div><div class="holdHeading">Primary failure mode <span>Readings</span></div>'+
    modes.map((m,i)=>'<button type="button" class="modeRow" data-mode="'+i+'"><span>'+esc(m.failure_mode)+'</span><b>'+esc(m.readings)+'</b></button>').join('')+
  '</div><div class="holdReason" id="modeNote" aria-live="polite"></div></div>'+
  '<div class="holdHeading">What remains after a host check</div>'+
  '<div class="holdMeasures">'+fields.map(([status,k,title,sub])=>
    '<button data-measure="'+status+'"><b>'+sum(spectra,k)+'</b> '+title+'<small>'+sub+'</small></button>').join('')+'</div>'+
  '<p>All nine spectra come from secondary inclusions. Confirming the host would still leave the original growth fluid uncertain.</p>'+
  '<div class="holdSources">'+link(source.esm2_url,'ESM2 · Sheet2, rows 64–72')+link(source.esm1_url,'ESM1 · Flincs, column C')+
    link(source.methods_url,'Scharrer et al. · methods')+'</div>'+
  '<details id="labSearch"><summary>Search for the Urberg lab records · '+catalog.labSearch.length+' checks</summary>'+
  '<p>No independent host key located in the public material checked on 22 December 2026. The nine spectra still need a laboratory record or author confirmation.</p>'+
  '<div class="labRows">'+catalog.labSearch.map(r=>'<div><strong>'+link(r.url,r.source)+'</strong><small>'+esc(r.locator)+'</small><p>'+esc(r.finding)+'</p></div>').join('')+'</div>'+
  '<details id="labFiles"><summary>Chip and spectrum identifiers for follow-up</summary><pre>'+
    esc(spectra.map(r=>[r.chip,r.spectrum,r.cells,r.host_label].join(' · ')).join('\n'))+'</pre></details></details>'
 function selectMode(i){
   const mode=modes[i]
   document.querySelectorAll('#uncertainty [data-mode]').forEach(el=>el.setAttribute('aria-pressed',String(+el.dataset.mode===i)))
   $('modeNote').innerHTML='<strong>'+esc(mode.resolution_status)+'</strong><p>'+esc(mode.finding)+'</p>'+
     (Number(mode.readings)?'<p>'+esc(source.supporting_gap)+' A chip log, spectrum key or author correction could confirm the host.</p>'+
       '<div class="chipActions">'+chips.map((chip,j)=>{
         const subset=spectra.filter(r=>r.chip===chip)
         return '<button data-chip="'+j+'">'+esc(chip)+'<small>'+subset.length+' spectra · '+sum(subset,'readings')+' readings ↗</small></button>'
       }).join('')+'</div><button class="inlineButton" id="inspectHeld">Inspect all '+esc(mode.readings)+' held readings ↗</button>':
       '<p>Each reading has one primary cause. A missing cross-reference is recorded alongside the conflict without adding a second case.</p>')
 }
 $('uncertainty').onclick=e=>{
   const button=e.target.closest('button')
   if(!button)return
   const d=button.dataset
   if(d.mode!==undefined)selectMode(+d.mode)
   else if(d.chip!==undefined)inspect(chips[+d.chip])
   else if(d.measure)inspect('',d.measure)
   else if(button.id==='inspectHeld')inspect('')
 }
 selectMode(0)
}
function openReadingAudit(startOnHolds=false){
 const body=$('modalBody'),scroller=body.querySelector('.scroll'),position=scroller.scrollTop
 const saved=document.createDocumentFragment()
 saved.append(...body.childNodes)
 $('modalTitle').textContent='Reading audit'
 body.innerHTML='<div class="auditNav"><button class="inlineButton" id="backToStudies">← Return to inclusion studies</button>'+
  '<div><button id="auditRows">Readings</button><button id="auditReasons">Host uncertainty</button></div></div>'+
  '<section id="uncertainty" hidden></section><section id="auditReadings">'+
  '<p>90 Chinese readings have a published host. The 162 German readings remain outside the host totals.</p>'+
  '<div id="auditScope" hidden><span></span> <button class="inlineButton" id="clearScope">Clear selection ×</button></div>'+
  '<div class="studySearch"><select id="auditStatus" aria-label="Host status"><option value="">All host decisions</option><option value="published host">Published host</option><option value="provisional">Provisional host</option></select><input id="find" type="search" aria-label="Search reading audit" placeholder="Sample, mineral, analyte or workbook cell"></div>'+
  '<div id="totals" aria-live="polite"></div><div class="scroll"><table id="studyTable" class="audit"><thead><tr><th>Host &amp; locality</th><th>Sample &amp; cell</th><th>Original reading</th><th>Publisher</th><th>Decision &amp; evidence</th></tr></thead><tbody id="auditList"></tbody></table></div></section>'
 let chip='',measure=''
 function switchAudit(holds){
   $('uncertainty').hidden=!holds
   $('auditReadings').hidden=holds
   $('auditRows').setAttribute('aria-pressed',String(!holds))
   $('auditReasons').setAttribute('aria-pressed',String(holds))
   $('coverage').scrollTop=0
 }
 $('auditRows').onclick=()=>switchAudit(false)
 $('auditReasons').onclick=()=>switchAudit(true)
 renderHostUncertainty((which,kind='')=>{
   chip=which
   measure=kind
   $('auditStatus').value='provisional'
   $('find').value=''
   switchAudit(false)
   refreshAudit()
   $('auditRows').focus({preventScroll:true})
 })
 switchAudit(startOnHolds)
 $('coverage').scrollTop=0
 $('backToStudies').onclick=()=>{
   body.replaceChildren(saved)
   $('modalTitle').textContent='Fluid inclusions'
   scroller.scrollTop=position
   $(startOnHolds?'showHolds':'showAudit').focus({preventScroll:true})
 }
 function refreshAudit(){
   const state=$('auditStatus').value,q=$('find').value.trim().toLowerCase()
   $('auditScope').hidden=!chip&&!measure
   $('auditScope').firstElementChild.textContent=chip||measure
   const visible=catalog.readingAudit.filter(r=>(!chip||r.chip===chip)&&(!measure||r.measurement_status===measure)&&
     (!state||r.host_status===state)&&(!q||[r.locality,r.sample,r.locator,r.analyte,r.candidate_host,r.host_label,
       r.decision,r.evidence,r.isotope_label,r.failure_mode,r.chip,r.measurement_status].join(' ').toLowerCase().includes(q)))
   const spectra=new Set(visible.map(r=>r.sample)).size
   $('totals').textContent=visible.length+' of '+catalog.readingAudit.length+' readings'+(state==='provisional'?' · '+spectra+(spectra===1?' spectrum':' spectra'):'')
   $('auditList').innerHTML=visible.map(r=>{
     const hold=r.host_status==='provisional'
     return '<tr><td>'+esc(label(r.candidate_host))+(hold?'?':'')+'<small>'+esc(r.locality)+'</small><small class="'+(hold?'caution':'')+'">'+esc(r.host_status)+'</small></td>'+
      '<td>'+esc(r.sample)+'<small>'+link(r.source_url,r.locator)+'</small></td>'+
      '<td>'+esc(r.analyte)+' · '+esc(r.reported_text||'blank')+' '+esc(r.unit)+'<small>'+esc(r.qualifier)+'</small></td>'+
      '<td>'+esc(r.comparison_text)+'<small>'+link(r.comparison_url,r.comparison_locator)+'</small>'+esc(r.comparison)+'</td>'+
      '<td>'+(hold?'<small class="caution">'+esc(r.failure_mode)+'</small>':'')+esc(r.decision)+'<small>'+esc(r.host_label)+' · '+esc(r.evidence)+'</small>'+link(r.methods_url,hold?'Methods §5.1.1':'Study')+'</td></tr>'
   }).join('')||'<tr><td colspan="5">No matching readings.</td></tr>'
   $('auditList').closest('.scroll').scrollTop=0
 }
 $('auditStatus').onchange=$('clearScope').onclick=()=>{chip=measure='';refreshAudit()}
 $('find').oninput=refreshAudit
 refreshAudit()
}
function openHostSearch(){
 const latest=catalog.openReview
 const saved=document.createDocumentFragment()
 const body=$('modalBody'),position=body.querySelector('.scroll').scrollTop
 saved.append(...body.childNodes)
 $('modalTitle').textContent='Mineral search · 22 December 2026'
 body.innerHTML='<div class="auditNav"><button class="inlineButton" id="searchBack">← Return to inclusion studies</button>'+
  '<select id="searchBatch" aria-label="Mineral search group"><option value="latest">Latest '+latest.length+' minerals</option><option value="batch101">Earlier 101 · current results</option><option value="previous">Earlier '+catalog.hostSearch.length+' · current results</option></select></div>'+
  '<p id="searchIntro"></p>'+
  '<div class="studySearch"><select id="searchStatus" aria-label="Search outcome"><option value="">All outcomes</option><option value="chemistry">With chemical or isotope data</option><option value="host specific">Host specific</option><option value="pooled only">Pooled only</option><option value="no linked study">Still open</option><option value="leads">Open with archive matches</option></select>'+
  '<input type="search" id="find" aria-label="Search mineral review" placeholder="Mineral, source or evidence"></div>'+
  '<div id="totals" aria-live="polite"></div><div class="scroll"><table id="studyTable"><thead><tr><th>Mineral</th><th>Outcome</th><th>Evidence and follow-up</th></tr></thead><tbody id="searchList"></tbody></table></div>'
 function back(){
   $('modalTitle').textContent='Fluid inclusions'
   body.replaceChildren(saved)
   body.querySelector('.scroll').scrollTop=position
   $('coverage').scrollTop=0
 }
 function render(){
   const rows=$('searchBatch').value==='latest'?latest:$('searchBatch').value==='batch101'?catalog.recentSearch:catalog.hostSearch
   const linked=rows.filter(r=>Number(r.observations)>0)
   const pooled=linked.filter(r=>r.result==='pooled only')
   $('searchIntro').textContent=(linked.length-pooled.length)+' host-specific · '+pooled.length+' pooled only · '+(rows.length-linked.length)+' still open. Archive matches show where a name appears. Only reviewed studies contribute to the host totals.'
   const value=$('searchStatus').value,q=$('find').value.trim().toLowerCase()
   const result=rows.filter(r=>(!value||r.result===value||(value==='chemistry'&&r.evidence_types)||(value==='leads'&&!Number(r.observations)&&catalog.archivePages[r.vugg_id]?.length))&&[label(r.vugg_id),r.source_codes,r.review_note,r.evidence_types,r.locators].join(' ').toLowerCase().includes(q))
   result.sort((a,b)=>Number(b.observations)-Number(a.observations)||label(a.vugg_id).localeCompare(label(b.vugg_id)))
   $('totals').textContent=result.length+' of '+rows.length+' minerals'
   $('searchList').innerHTML=result.map(r=>{
     const name=esc(label(r.vugg_id)),count=Number(r.observations)
     const pages=catalog.archivePages[r.vugg_id]||[]
     const jump=count?'<button class="inlineButton" data-host="'+esc(r.vugg_id)+'">'+name+' ↗</button>':name
     return '<tr><td>'+jump+'</td><td>'+esc(r.result)+(count?'<small>'+count+(count===1?' observation':' observations')+'</small>':'')+
       '</td><td>'+esc(r.review_note)+(r.articles_with_name!=null?'<small>105 articles screened · '+r.articles_with_name+' with name · '+r.blocks_with_fluid_term+' passages with fluid terms. Name matches alone do not identify the host.</small>':'')+(count?'<small>'+r.source_codes.split(' | ').map(code=>link(registry[code].url,code)).join(' · ')+'</small>':'')+
       (r.review_url?'<small>'+link(r.review_url,'Review source')+'</small>':'')+
       (pages.length?'<details class="archiveHits"><summary>Archive name matches · '+pages.length+'</summary><small>Unverified. Check the enclosing mineral, sample and phase.</small><div>'+pages.map(([t,u])=>link(u,t)).join('')+'</div></details>':'')+
       '<details><summary>Search phrase</summary><small>'+esc(r.query)+'</small></details></td></tr>'
   }).join('')||'<tr><td colspan="3">No matching minerals.</td></tr>'
   body.querySelector('.scroll').scrollTop=0
 }
 $('searchBack').onclick=back
 $('searchBatch').onchange=()=>{$('find').value='';$('searchStatus').value='';render()}
 $('searchList').onclick=e=>{
   const button=e.target.closest('button[data-host]')
   if(!button)return
   const k=button.dataset.host
   back()
   for(const id of ['region','timing','method','evidenceType','find'])$(id).value=''
   $('studyMineral').value=k
   $('studyMineral').onchange()
 }
 $('searchStatus').onchange=$('find').oninput=render
 $('coverage').scrollTop=0
 render()
}
function openStudies(initial,sourceOnly='',locators=null){
 const sources=[...new Set(trapped.map(r=>registry[r[1]].country))].sort()
 const rows=trapped.map(([k,src,n,sample,kind,obs,th,sa],i)=>{
   const ref=registry[src]
   const [method,level,thText,saltText,flag,basis]=studyMeta[i]
   const chemistry=catalog.analytes[i]||[]
   return {k,src,n,sample,kind,obs,th,sa,ref,method,level,thText,saltText,flag,basis,i,chemistry}
 })
 display('Fluid inclusions','<div class="studyControls"><select id="studyMineral" aria-label="Host mineral"></select><select id="region" aria-label="Study location"></select><select id="timing" aria-label="Inclusion type"></select><select id="method" aria-label="Method"></select></div>'+
 '<div class="studySearch"><select id="evidenceType" aria-label="Chemistry evidence"></select><input id="find" type="search" aria-label="Search inclusion records" placeholder="Search records"></div><div id="totals" aria-live="polite"></div>'+
 '<div class="scroll"><table id="studyTable"><thead><tr><th>Host &amp; locality</th><th>Sample &amp; source</th><th>Evidence</th><th>Th °C / salinity</th><th>Observations</th></tr></thead><tbody id="studyList"></tbody></table></div>'+
 '<div class="auditLinks"><button class="inlineButton" id="showAudit">Check '+catalog.readingAudit.length+' audited readings ↗</button>'+
 '<button class="inlineButton" id="showHolds">Host uncertainty ↗</button>'+
 '<button class="inlineButton" id="showSearch">Review '+catalog.openReview.length+' mineral searches ↗</button></div>'+
 '<small id="studyFoot">Rows include groups and repeat analyses. Th is homogenization temperature. Salinity uses wt% NaCl equivalent unless qualified. Gas, peak areas and models cannot establish a complete broth.</small>')
 $('showAudit').onclick=()=>openReadingAudit()
 $('showHolds').onclick=()=>openReadingAudit(true)
 $('showSearch').onclick=openHostSearch
 const fill=(id,options)=>options.forEach(([v,t])=>$(id).add(new Option(t,v)))
 fill('studyMineral',[['','All '+hosts.length+' hosts'],...hosts.map(k=>[k,label(k)+' · '+fmt(items[k].trapped.length)])])
 fill('region',[['','All regions'],['nonUS','Outside the US'],...sources.map(s=>[s,s])])
 fill('timing',[['','All classifications'],['primary','Primary only'],['secondary','Secondary only'],['pseudosecondary','Pseudosecondary only'],['pooled','Pooled hosts'],['other','Other or uncertain']])
 fill('method',[['','All methods'],...[...new Set(rows.map(r=>r.method))].sort().map(s=>[s,s])])
 const types=[...new Set(rows.flatMap(r=>r.chemistry.map(c=>c[4])))].sort()
 fill('evidenceType',[['','All evidence'],['any','With analyte data'],['values','Numerical results'],['chem','Elements & dissolved ions'],
   ...types.map(t=>[t,t[0].toUpperCase()+t.slice(1)]),['none','No analyte table']])
 const isElement=c=>c[3]==='reported'&&['elemental analysis','bulk ions','brine summary'].includes(c[4])
 function includesEvidence(entries,filter){
   if(!filter)return true
   if(filter==='any')return entries.length>0
   if(filter==='none')return entries.length===0
   if(filter==='values')return entries.some(c=>c[3]==='reported')
   if(filter==='chem')return entries.some(isElement)
   return entries.some(c=>c[4]===filter)
 }
 $('studyList').addEventListener('toggle',event=>{
   const node=event.target
   if(!node.matches('details[data-chem]')||!node.open||node.children.length>1)return
   const body=document.createElement('div')
   const row=rows[Number(node.dataset.chem)],fields=new Set(row.chemistry.filter(isElement).map(c=>c[0]))
   const trace=new Map(catalog.recentReadings.filter(r=>r.source===row.src&&r.locator===row.n).map(r=>[r.analyte,r]))
   const need=items[row.k].need,missing=need.filter(s=>!fields.has(s))
   const status=fields.size&&need.length?'<div class="measurement">Vugg ingredient labels · '+(need.length-missing.length)+' of '+need.length+
    '<small class="caution">'+(missing.length?'Missing from the elemental or ion results · '+esc(missing.join(', ')):'All labels present. Check units and speciation.')+'</small><small>Exact names in this record only. No inferred compounds.</small></div>':''
   body.innerHTML=status+row.chemistry.map(([symbol,unit,raw,quality,role,limit,uncertainty,method],index)=>{
     const short=v=>typeof v==='number'||/^-?\d+\.\d{7,}$/.test(String(v))?esc(Number(Number(v).toPrecision(6))):physical(v)
     const err=String(uncertainty??'').replace(/^±/,'')
     const copper=row.src==='Taymet-Cu'
     const origin=trace.get(symbol)
     const check=origin?'<small class="trace">'+link(origin.original_page,origin.printed_location)+
        (origin.original_cell!==String(raw)?' · Printed '+esc(origin.original_cell):'')+
        (origin.interpretation!==row.flag?'<br>'+esc(origin.interpretation):'')+'</small>':copper?'<small class="trace">'+link(registry[row.src].download+'#page='+(index<7?192:193),'Table 1 · p. '+(index<7?190:191)+' · entry '+(index<7?index+1:index-6))+'</small>':''
     const extra=(limit!==''&&limit!=null?' · LOD '+short(limit):'')+(quality==='reported'&&err!==''&&Number.isFinite(Number(err))?' · ± '+short(err):'')
     return '<div class="measurement"><b>'+esc(symbol)+'</b> '+short(raw)+' '+esc(unit)+
       (quality==='reported'?'':'<small class="caution">'+esc(quality)+'</small>')+
       '<small>'+esc(role)+' · '+esc(method)+extra+'</small>'+check+'</div>'
   }).join('')
   node.append(body)
 },true)
 $('studyMineral').value=initial
 function filter(){
   const k=$('studyMineral').value,area=$('region').value,kind=$('timing').value,method=$('method').value
   const q=$('find').value.trim().toLowerCase()
   const evidence=$('evidenceType').value
   const matches=rows.filter(r=>(!sourceOnly||r.src===sourceOnly&&(!locators||locators.has(String(r.n))))&&(!k||r.k===k)&&(!area||(area==='nonUS'?!['United States','Unspecified'].includes(r.ref.country):r.ref.country===area))&&
    (!kind||(kind==='pooled'?isPooled(r.i):kind==='other'?!['primary','secondary','pseudosecondary'].includes(r.kind):r.kind===kind))&&
    (!method||r.method===method)&&includesEvidence(r.chemistry,evidence)&&
    (!q||[r.k,r.src,r.n,r.sample,r.obs,r.ref.title,r.ref.country,r.ref.place,r.flag,r.method,...r.chemistry.map(c=>c[0])].join(' ').toLowerCase().includes(q)))
   const pooled=matches.filter(r=>isPooled(r.i)).length
   const studies=new Set(matches.map(r=>r.ref.url))
   $('totals').innerHTML='<strong>'+fmt(matches.length)+(matches.length===1?' row':' rows')+'</strong> · '+studies.size+' source link'+(studies.size===1?'':'s')+' · '+matches.filter(r=>r.kind==='primary').length+' primary'+(pooled?' · <span class="gold">'+pooled+' pooled across hosts</span>':'')
   $('studyList').innerHTML=matches.map(r=>{
    const {k,src,n,sample,kind,obs,th,sa,ref,method,level,thText,saltText,flag,basis}=r
    const older=src==='Ianapera'&&/^(EQ9|S2) · FI (\d+)/.exec(sample)
    const z=src==='min14020176'&&supplement.pulang[n]
    const thermal=(value,raw)=>physical(raw??value)+(value!=null&&raw!==''&&raw!=null&&Number(raw)!==value?'<small>Mean '+esc(value)+'</small>':'')
    return '<tr><td><button class="inlineButton" data-key="'+k+'">'+esc(label(k))+' ↗</button><br>'+esc(ref.place)+'<small>'+esc(ref.country)+'</small></td>'+
    '<td>'+esc(sample)+'<small>'+link(ref.url,src+' · '+n)+'</small>'+
    (older?'<small><a href="#registers/vohy/gas/'+older[1]+'-'+older[2]+'">'+(older[1]==='EQ9'?'Host disputed · quartz in 2009, emerald in 2017':'Check 2009 Raman table')+' ↗</a></small>':'')+
    (ref.download&&ref.download!==ref.url&&/^https:\/\/[^\s]+$/.test(ref.download)?'<small>'+link(ref.download,'Source file')+'</small>':'')+'</td>'+
    '<td><span class="'+(kind==='primary'?'cyan':'')+'">'+esc(kind)+'</span><small>'+esc(method)+' · '+esc(level)+'</small></td>'+
    '<td>'+thermal(th,thText)+'<small>Salinity</small>'+thermal(sa,saltText)+'</td>'+
    '<td>'+esc(obs)+(flag?'<small class="caution">'+esc(flag)+'</small>':'')+(basis?'<small>'+esc(basis)+'</small>':'')+
    (z?'<small>ZKN002 · vein '+z.vein+' · Table 2 · reported ranges. No individual depth assigned.</small><details><summary>Parent sample · '+esc(z.parent)+'</summary>Table 4 · tr '+z.isotopeRow+' · quartz δ¹⁸O '+esc(z.oxygen)+'‰ · water δD '+esc(z.hydrogen)+'‰ · calculated water δ¹⁸O '+esc(z.water)+'‰ VSMOW · Th '+z.isotopeTh+' °C. Parent ID only. These values cannot be assigned to each inclusion.</details>':'')+
    (r.chemistry.length?'<details data-chem="'+r.i+'"><summary>Chemistry · '+r.chemistry.length+'</summary></details>':'')+'</td></tr>'
   }).join('')||'<tr><td colspan="5">No matching records in this collection. Try a different host or clear a filter.</td></tr>'
   $('studyList').closest('.scroll').scrollTop=0
 }
 for(const id of ['studyMineral','region','timing','method','evidenceType'])$(id).onchange=filter
 $('find').oninput=filter
 if(sourceOnly){
  const b=document.createElement('button');b.className='inlineButton';b.textContent='Source · '+sourceOnly+' × Clear source'
  b.onclick=()=>{sourceOnly='';b.remove();filter()}
  $('modalBody').prepend(b)
 }
 filter()
}
$('library').onclick=()=>openStudies('')
$('direct').onclick=()=>openStudies(key)
