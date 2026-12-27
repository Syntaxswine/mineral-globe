// Independent readings from the article, workbooks and run directory.
const arcticView=(()=>{
 const s=Object.fromEntries(Object.entries(arcticData).map(([key,[cols,...rows]])=>
  [key,rows.map(row=>Object.fromEntries(cols.map((col,k)=>[col,row[k]])))]))
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Arctic'
 const cite=(file,title,n)=>link(s.sources.find(r=>r.file===file).source+(n?'#page='+n:''),title)
 const report=link(repo+'.md','Methods and source trail')
 const csv=(key,title)=>link(repo+'-'+key+'.csv',title)
 const sheet=tab=>link(s.sheets.find(r=>r.table===tab).doi,tab+' workbook')
 const details=(title,body,attr='')=>'<details class="waterMore" '+attr+'><summary>'+esc(title)+'</summary>'+body+'</details>'
 const table=(cols,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+cols.map(v=>'<th>'+esc(v)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(String(v??'—'))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 const show=x=>typeof x==='number'?Number(x.toPrecision(6)):x
 const jump=(id,text)=>'<button class="inlineButton" data-arctic-mine="'+id+'">'+esc(text)+' ↗</button>'
 const number=x=>x===null?'—':show(x)
 const raw=link('https://doi.org/10.17033/DATA.00000274','Instrument archive')
 function assay(r){
  const values=s.pairs.filter(t=>t.analysis===r.analysis)
  const run=s.runs.find(t=>t.file===r.file)
  const p=s.paper.find(t=>t.candidate===r.analysis)
  return '<h4>'+esc(r.analysis+' · '+r.file)+'</h4><p>'+show(r.wt_pct)+' wt% NaCl eq. · “Cl molality” '+show(r.Cl_label)+'</p>'+
   (r.flag?'<p class="gold">'+esc(r.flag)+'. Four S1 formulas use blank inputs. No individual join to S1.</p>':'')+
   '<small>Cells '+r.column+'2 and '+r.column+'3 · the sheet value fits mol/kg of solution. A binary solution at that weight fraction would give '+show(r.per_kg_water_if_binary)+' mol/kg of water. These mixed fluids have no verified binary composition.</small>'+
   (p?'<p>Table 2, column '+p.position+' · candidate by file and Na. Printed '+esc(p.printed_wt)+' wt% and '+esc(p.printed_Cl)+' Cl.'+
      (p.differs?' <b class="gold">'+esc(p.differs)+' differs.</b>':'')+'</p>':'')+
   table(['Isotope','Cell','Na = 1','Cell','mg/kg','Check'],values.map(v=>[v.isotope,v.normal_cell,show(v.relative_to_Na_1),v.result_cell,show(v.reconstructed_mg_kg),v.flag]))+
   '<small>Left, signal normalized to 1 µg/g Na. Right, the authors’ reconstructed fluid. Censored zeros cannot establish absence. Scaling compares the right side with the normalized value times reconstructed Na.</small>'+
   (run?'<p>'+esc(run.path)+' · '+run.rows.toLocaleString('en-US')+' readings · '+run.columns+' chemistry column'+(run.columns===1?'':'s')+' cite this file.</p><small>SHA-256 · '+run.sha256+'</small>':
    '<p class="gold">No matching CSV in the archive. The workbook values remain available for review.</p>')+
   sheet(r.table)+' · '+raw+' · '+cite('nal.pdf','Table 2',45)
 }
 function lab(){
  const first=s.analyses.find(r=>r.analysis==='S2-L')
  return '<section data-arctic-lab style="overflow-wrap:anywhere"><h3>Nalunaq · waters trapped in quartz</h3>'+
   '<p>Eight samples came from the 300 and 350 m levels. The authors found no unequivocally primary inclusions. No whole starting fluid is verified.</p>'+
   details('Vein sequence · five observations',s.stages.map(r=>'<h4>'+r.event+' · '+esc(r.stage)+'</h4><p>'+esc(r.evidence)+'</p><small>'+esc(r.relation)+'</small>'+link(r.source,r.locator)).join(''))+
   '<h4>99 laser analyses · 1,028 element pairs</h4><p>89 columns name one of 33 archived runs. Ten name the missing NAL-7B.csv. Matching the file leaves the exact signal interval open.</p>'+
   '<label>Inspect a workbook column<select data-arctic-column style="width:100%">'+s.analyses.map(r=>'<option value="'+r.analysis+'"'+(r===first?' selected':'')+'>'+esc(r.analysis+' · '+r.file+' · '+show(r.wt_pct)+'%'+(!r.run_sha256?' · missing file':r.flag?' · review':''))+'</option>').join('')+'</select></label>'+
   '<div data-arctic-assay aria-live="polite">'+assay(first)+'</div>'+
   details('Check the printed analyses','<p>Table 2 gives 18 examples. Four differ in salinity or chloride at the displayed precision. The match uses filename and sodium within 1 mg/kg.</p>'+
    table(['Column','Candidate','wt% print','wt% sheet','Cl print','Cl sheet'],s.paper.map(r=>[r.position,r.candidate,r.printed_wt,show(r.sheet_wt),r.printed_Cl,show(r.sheet_Cl)]))+csv('paper','All comparisons'))+
   details('267 thermal rows · 269 in Table 1',
    '<p>Sample 3 accounts for the two-row gap. The workbook also repeats 15 salinities and includes a mean. Neither is counted twice.</p>'+
    '<p class="gold">S1 N7–N10 return 26.242 from blank halite cells. Applying the workbook’s ice equation to J7–J10 gives a mean of 8.9 wt%, range 8.0–9.3%, matching Table 1. The ice test is a diagnostic only.</p>'+
    '<p>CE19 also returns zero from a blank. Nine laser columns carry 26.242. A common value cannot identify a single inclusion.</p>'+
    table(['Sample','S1 rows','Paper'],s.counts.map(r=>[r.workbook,r.sheet_rows,r.table1_counts]))+
    '<label>Sample or exception<select data-arctic-sample style="width:100%"><option value="">All flagged rows</option>'+s.counts.map(r=>'<option>'+esc(r.workbook)+'</option>').join('')+'</select></label>'+
    '<div data-arctic-thermal>'+thermal('')+'</div><small>Temperatures in °C. Salinity in wt% NaCl equivalent. Dashes mean blank. Sample headings follow S1. No one-to-one laser match.</small>'+
    sheet('S1')+' · '+cite('nal.pdf','Table 1',44)+' · '+csv('thermal','Values and formulas'),'data-arctic-heat')+
   '<small>'+cite('nal.pdf','Smith, Banks, Ray & Bowers · methods',8)+' · CC BY 4.0 workbooks · '+csv('pairs','All paired cells')+'</small></section>'
 }
 function thermal(name){
  return table(['Sample','Range','Phase','Th','Halite','Ice','Tfm','Tmhh','wt%','Input','Ice test','Note'],
    s.thermal.filter(r=>name?r.sample===name:r.flag).map(v=>[v.sample,v.cells,v.phase,v.Th,v.Tsol_Halite,v.Tmice,v.Tfm,v.Tmhh,number(v.wt_pct),v.input_cell,number(v.ice_test_only),v.decrep||v.flag]))
 }
 const topics={bukuka:'Bukuka · three meanings of 18',fluorite:'Transbaikalia · fluids in fluorite',greenland:'Greenland · plans and production',glacier:'South Lakes Glacier · when did the ore change?'}
 const sectionLink=(key,label=topics[key])=>'<button class="inlineButton" data-section-open="'+key+'">'+esc(label)+' ↗</button>'
 function observations(area){
  return s.events.filter(r=>r.area===area).map(r=>'<section data-growth-note style="border-left:2px solid '+(r.kind==='Conflict'?'#f6ba72':'#457f86')+';padding-left:14px;margin:1em 0">'+
   '<b>'+esc(r.scope)+'</b> · '+esc(r.kind)+'<p>'+esc(r.claim)+'</p><small>'+esc(r.limit)+'</small>'+link(r.source,r.locator)+'</section>').join('')
 }
 function mentions(q){
  const rows=s.working_mentions.filter(r=>q==='18'?r.number==='18':!q||r.kind===q)
  return rows.map(r=>'<section data-working><h4>'+esc(r.kind+' '+r.number)+'</h4><p>'+esc(r.context)+'</p><small>'+esc(r.limit)+'</small>'+
   link(r.source,'p. '+r.printed_page+' · '+r.locator)+'</section>').join('')
 }
 function pit(){
  const quartz='https://earchive.tpu.ru/jspui/bitstream/11683/56000/1/bulletin_tpu-2019-v330-i9-08.pdf#page='
  return '<p><b>Can we put Buk-4 in pit 18?</b> The location is still open. The number 18 identifies two related workings in the second eastern sector and a vein in a different sector.</p>'+
   '<svg viewBox="0 0 420 153" style="display:block;width:100%;max-width:610px" role="img" aria-label="Schematic only. A surface cut above the adit with steep quartz veins below. The northern vein lies in a different sector.">'+
   '<rect width="420" height="153" fill="#0a222c" rx="10"/><path d="M0 44L45 32 75 32 97 57 189 57 215 25 278 32 320 28 420 48V153H0Z" fill="#3e4648" stroke="#c5a275"/>'+
   '<path d="M25 64L129 80 222 70M44 96L156 69 254 62M126 45L115 143M157 60L170 139M191 49L172 122M70 52L163 86 239 72" stroke="#bde0e7" stroke-width="3" fill="none"/>'+
   '<path d="M28 113H192" stroke="#ffcc81" stroke-width="7"/><path d="M252 43V113M247 43H257M247 113H257" stroke="#ffcc81"/>'+
   '<g fill="#fdf0d8" font-size="14"><text x="114" y="26">Pit 18</text><text x="30" y="138">Adit 18</text><text x="271" y="75">15–20 m</text><text x="271" y="95">steep quartz</text></g></svg>'+
   '<small>Conceptual section drawn from the description. No surveyed scale, direction or pit outline. The reported 50 × roughly 100 m refers to the vein network.</small>'+
   cite('oz.pdf','Ozerov · Fig. 5',13)+' · '+cite('oz.pdf','Sector and dimensions',16)+
   '<h3>Two specimens, one missing link</h3><p><b>3/56</b> · Ontoev assigns solid bismuthinite to the stockwork at pit 18. '+link('https://fmm.ru/images/e/e4/TMM_1964_15_Ontoev.pdf#page=4','Fig. 2, column 11')+
   '</p><p><b>Buk-4</b> · Redina and colleagues measured inclusions in quartz. The vein also contains bismuthinite, pyrite and wolframite. Several sectors contain all four minerals. '+link(quartz+5,'Description')+' · '+link(quartz+7,'Rows 13–15')+'</p>'+
   '<p class="gold">A sample log connecting Buk-4 with a numbered working would discriminate between the candidates. A section alone cannot do this.</p>'+
   jump('KUK-1','Study box and archive')+' · <a href="#bukuka">Compare the 2019 fluids ↗</a>'+
   details('Eight sectors · compare mineral lists',s.sectors.map(r=>'<h4>'+esc(r.name)+'</h4><p>'+esc(r.description+' '+r.observation)+'</p>'+link(r.source,'p. '+r.printed_page)).join('')+csv('sectors','Sector notes'))+
   '<h3>Read the 1946 survey</h3><label>Filter 32 mentions <select data-working-filter><option value="18">Only number 18</option><option value="">All mentions</option>'+
   [...new Set(s.working_mentions.map(r=>r.kind))].map(k=>'<option>'+esc(k)+'</option>').join('')+'</select></label>'+
   '<div data-working-list aria-live="polite">'+mentions('18')+'</div>'+csv('working_mentions','Working references')+
   details('Growth, deformation and the two bismuth accounts',observations('Bukuka'))+
   '<small>Next check · Levitsky, 1939, p. 151. Ozerov could not inspect the collapsed face. The earlier page remains unverified.</small>'
 }
 function plans(){
  const labels={A:[-4,23],B:[11,5],C:[11,5],D:[-16,-8],E:[9,13],F:[10,5]}
  return '<h3>Amitsoq · one historical operation</h3><p>Three old openings appear on the first plan. Two old entrances on the second both lie closest to A. Their individual identities remain open. B represents the mine on the globe.</p>'+
   '<svg viewBox="0 0 369 244" width="100%" style="max-width:540px;display:block" role="img" aria-label="North up. Old marks D and E cluster near A. Proposed entrance F is farther east. B and C lie southwest.">'+
   '<defs><pattern id="planTicksGL" width="43" height="43" patternUnits="userSpaceOnUse"><path d="M43 0H0V43" stroke="#305160" fill="none"/></pattern></defs>'+
   '<rect width="369" height="244" rx="8" fill="#0a222c"/><rect width="369" height="244" fill="url(#planTicksGL)"/>'+
   '<path d="M27 61V29L22 40 27 29 32 40M221 207v7h107v-7" stroke="#d3eee6" stroke-width="1.5" fill="none"/>'+
   '<g fill="#d3eee6" font-size="13"><text x="22" y="21">N</text><text x="258" y="202">50 m</text></g>'+
   s.openings.map(r=>{
    const color=r.mark==='F'?'#ff9379':r.figure===4?'#ffd789':'#91e6dd',d=labels[r.mark]
    return '<g transform="translate('+((r.easting_m-492960)*2.15)+' '+((6683227-r.northing_m)*2.15)+')" fill="'+color+'">'+
      (r.figure===4?'<circle r="6"/>':r.mark==='F'?'<path d="M-6 -6L6 6M6 -6L-6 6" stroke="'+color+'" stroke-width="3"/>':'<path d="M0 -6L6 0 0 6 -6 0Z"/>')+
      '<text x="'+d[0]+'" y="'+d[1]+'" font-size="14">'+r.mark+'</text></g>'
   }).join('')+'</svg><small>● A–C · old openings in Fig. 4 &nbsp; ◆ D–E · old entrances in Fig. 5 &nbsp; × F · proposed. Approximate grid, assumed WGS84 UTM 23N. Symbols can be larger than these separations.</small>'+
   cite('green.pdf','Fig. 4',5)+' · '+cite('green.pdf','Fig. 5',6)+' · '+cite('graphite.pdf','1915 cut',20)+' · '+jump('GL-9','Amitsoq')+
   details('Grid measurements and deposit references',table(['Mark','Fig.','E m','N m','Meaning'],s.openings.map(r=>[r.mark,r.figure,r.easting_m,r.northing_m,r.role]))+
   table(['From','To','Metres','Context'],s.offsets.slice(0,6).map(r=>[r.start,r.finish,r.metres,r.note]))+
   '<small>GR-01 and GR-05 point to the deposit in different surveys. Distances use rounded symbol positions and a nominal ellipsoid. The 1915 map has no matching grid.</small>'+
   cite('graphite.pdf','1992',19)+' · '+cite('mima.pdf','2023',121)+' · '+csv('openings','Control ticks')+' · '+csv('offsets','Offsets'))+
   '<h3>Josva and Lillian · two copper localities</h3><p>The two published points are '+s.offsets[6].metres+' m apart. The 1990 description gives about 1.5 km from the main vein. The endpoints can differ. The map retains both printed positions.</p>'+
   '<p>GEUS reports 2,252 tons of ore at Josva, yielding just over 60 tons of copper. At Lillian, the earlier account describes exploration only and the later one reports mining. No production assigned to Lillian.</p>'+
   cite('noble.pdf','1990 · p. 8',10)+' · '+cite('j2013.pdf','2013 · p. 49',49)+' · '+cite('j2013.pdf','Table 2',52)+
   '<p>'+jump('GL-10','Josva')+' · '+jump('GL-11','Lillian')+'</p>'
 }
 function glacier(){
  return '<p>South Lakes Glacier is a separate prospect in the Black Angel district. This study describes mineral textures. Its specimens have no assigned mine point.</p>'+
   '<p><b>When did stage II form?</b> Compare the text and caption for the first deformation, D1. The later discussion favours retrograde fluids. The specimen photographs constrain local sequences more directly.</p>'+
   cite('slg.pdf','Study area',2)+' · '+jump('GL-6','Black Angel mine')+observations('South Lakes Glacier')
 }
 function comparison(area){
  const rows=s.inclusions.filter(r=>r.area===area)
  return rows.map((r,i)=>{
   const sal=r.wt_pct_NaCl_eq,ink=i?'#8adbd5':'#f8c57a'
   const [a,b]=sal.split('–').map(Number)
   return '<section data-span><h3 style="color:'+ink+'">'+esc(r.timing)+' · '+r.count+'</h3>'+
    '<small>Table 2 · heading '+r.heading+' · fluorite group '+esc(r.group)+' · Fig. 3 '+esc(r.figure3)+'</small>'+
    '<p>Homogenization '+r.Th_C+' °C<br>'+(sal?'<b>'+sal+' wt% NaCl equivalent</b>':'<b>Salinity unreported</b>')+'</p>'+
    (sal?'<div style="background:#203b47;height:9px;border-radius:4px"><div style="height:100%;border-radius:4px;background:'+ink+';margin-left:'+a/0.7+'%;width:'+(b-a)/0.7+'%"></div></div><small>0 to 70 wt% · text gives '+r.prose_wt+' wt%</small>':'')+
    '<p>Gas · '+esc(r.gas)+'<br>Daughter minerals · '+esc(r.daughters||'none listed')+'</p><p>'+esc(r.texture)+'</p><small class="gold">'+esc(r.limit)+'</small>'+
    link(r.table,'Table and images')+' · '+link(r.text,'Description')+' · '+link(r.method,'Methods')+'</section>'
  }).join('')+details('How the authors order the fluorite groups',observations(area))+
   details('Host crystals · laser analyses, separate from fluids','<p>Table 1 uses “med” for average. A dash denotes below detection. The ratios have no concentration unit.</p>'+
   table(['Group','Row','Field','Unit','Average','Min','Max'],s.fluorite.filter(r=>r.area===area).map(r=>[r.group||'Single',r.data_row,r.parameter,r.unit,r.med,r.minimum,r.maximum]))+
   cite('ars2.pdf','Table 1',5)+' · '+csv('fluorite','Host data'),'data-host-table')
 }
 function fluids(){
  return '<p>Redina and colleagues studied 78 inclusions across three occurrences, separately from Bukuka. Seven populations share six sets of results. Each bar spans a reported range.</p>'+
   '<p>Heating and freezing constrain salinity through melting temperatures. Raman spectroscopy identifies gases and some solids. These measurements cannot specify a complete starting solution.</p>'+
   '<small>CF · mostly solids &nbsp; VLS · vapour, liquid and solids &nbsp; VL · vapour and liquid</small>'+
   '<label>Compare an occurrence <select data-fluorite><option>Arshan</option><option>Yuzhnoe</option><option>Ulan-Ude</option></select></label>'+
   '<div data-fluid-reading aria-live="polite">'+comparison('Arshan')+'</div>'+
   '<p>'+cite('ars2.pdf','Occurrence map',3)+' · '+link('https://doi.org/10.3390/min11111183','Redina et al. 2021')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+csv('inclusions','Adapted data')+'</p>'
 }
 function open(key){
  display(topics[key],'<div class="mineDirectory atlasAudit" data-field-notes="'+key+'" style="overflow-wrap:anywhere">'+
   '<nav>'+Object.keys(topics).filter(t=>t!==key).map(t=>sectionLink(t)).join(' ')+'</nav>'+
   ({bukuka:pit,greenland:plans,glacier,fluorite:fluids})[key]()+
   '<p>'+csv('events','All growth observations')+' · '+csv('sources','Source fingerprints')+' · '+report+'</p></div>')
 }
 function district(area){
  const buk=area==='Bukuka'
  return '<h3>'+area+' · survey archive</h3>'+
   (buk?sectionLink('bukuka','Pit 18 · section and survey references')+'<p>Report 305670 covers the 1956 season. The index mentions mine surveying. No plan or sample key ties pit 18 to the 2019 samples.</p>'+
    '<small>The 1981 deposit passport explicitly warns of ±60 arcminutes. It cannot place a pit.</small>'+cite('buk.html','Passport А-19 / А-94'):
    '<p>Report 37653 names blocks 65-С1р and 66-С1р in 2006. Their boundaries relative to the later Koro-Samyr parcel are unknown.</p>'+
    '<small>The April 2018 auction names Drazhnik. The original information packet and datum remain unresolved.</small>'+cite('koro.html','Auction result'))+
   details('Report numbers and next checks',s.archive.filter(t=>t.area===area).map(t=>'<p><b>'+esc(t.year+' · '+t.inventory)+'</b><br>'+esc(t.study)+'</p><small>'+esc(t.next_check)+'</small>'+link(t.source,'Catalogue · row '+t.row)).join(''))+
   '<small>Catalogue metadata only · '+report+'</small>'
 }
 function related(id){
  const links=s.related.filter(r=>r.mrds===id||r.site===id)
  if(!links.length)return ''
  return '<section data-arctic-related><h3>Greenland · location checks</h3>'+
   links.map(r=>'<p><b>'+esc(r.mrds+' · '+r.name)+'</b><br>'+esc(r.commodity+' · '+r.status)+' · '+r.separation_km+' km from '+esc(r.site)+'</p>'+
    '<small class="gold">'+esc(r.limit)+'</small>'+link(r.source,'MRDS · Denmark label')+' · '+
    jump(id===r.site?r.mrds:r.site,'Compare '+(id===r.site?r.mrds:r.site))).join('')+
    '<small>Map containment places these records inside Greenland. This comparison keeps the original points and labels. Individual sites can appear more than once.</small></section>'
 }
 function card(id){
  if(id==='KUK-1')return district('Bukuka')
  if(id==='MV-44818')return district('Allakh-Yun')
  if(!id.startsWith('GL-'))return related(id)
  const p=s.sites.find(t=>t.site===id),h=s.history.find(t=>t.site===id)
  if(!h&&!p)return ''
  const study=id==='GL-6'?sectionLink('glacier'):id==='GL-3'?
   '<p>Pauly and Bailey report 7.17–7.45 wt% F and 3.82–4.66 wt% Cl in water released from siderite inclusions. This is a secondary account. No link to individual later analyses.</p>'+cite('iv.pdf','Ivigtut · p. 47',48):''
  return '<h3>Greenland · extraction history</h3>'+
    (p?'<p>'+esc(p.position)+'</p>'+link(p.url,p.locator)+' · '+link(p.evidence,'Field account'):'')+
    (h?'<p>'+esc(h.name+' · '+h.commodity)+'<br>'+esc(h.period)+' · '+(h.ore_t_as_printed==='unknown'?'Ore tonnage unknown':esc(h.ore_t_as_printed)+' t of ore')+' in the 2020 table.</p><small>'+esc(h.limit)+'</small>':
     '<p>Outside the 23 historical entries. The two accounts disagree about copper production.</p>')+
    study+sectionLink('greenland','Compare Amitsoq, Josva and Lillian')+
    related(id)+(id==='GL-4'?lab():jump('GL-4','Nalunaq · inspect inclusion chemistry'))+
    details('23 historical entries · 10 linked areas','<p>Small trials and extraction are both represented. Quantities refer to ore, with no uniform cutoff or current status.</p>'+
     s.history.map(t=>'<p><b>'+esc(t.name)+'</b><br>'+esc(t.commodity+' · '+t.period+' · '+(t.ore_t_as_printed==='unknown'?'unknown tonnage':t.ore_t_as_printed+' t'))+'</p><small>'+esc(t.limit)+'</small>'+
      (t.site&&t.site!==id?jump(t.site,t.site):'')).join(''),'data-arctic-history')+
    link(s.history[0].source,'Finland 2020:57 · Table 4')+' · '+report
 }
 document.addEventListener('click',ev=>{
  const note=ev.target.closest('[data-section-open]')?.dataset.sectionOpen
  if(topics[note]){
   const route='#field-notes/'+note
   if(location.hash===route)open(note)
   else location.hash=route
   return
  }
  const target=ev.target.closest('[data-arctic-mine]')
  if(target)mineLayer.jump(target.dataset.arcticMine)
 })
 document.addEventListener('change',ev=>{
  const el=ev.target,root=el.closest('[data-arctic-lab]')
  if(el.hasAttribute('data-working-filter'))el.closest('[data-field-notes]').querySelector('[data-working-list]').innerHTML=mentions(el.value)
  if(el.hasAttribute('data-fluorite'))el.closest('[data-field-notes]').querySelector('[data-fluid-reading]').innerHTML=comparison(el.value)
  if(!root)return
  if(el.hasAttribute('data-arctic-column'))root.querySelector('[data-arctic-assay]').innerHTML=assay(s.analyses.find(t=>t.analysis===el.value))
  if(el.hasAttribute('data-arctic-sample'))root.querySelector('[data-arctic-thermal]').innerHTML=thermal(el.value)
 })
 return {card,open}
})()
