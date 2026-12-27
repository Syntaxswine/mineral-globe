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
 function district(area){
  const buk=area==='Bukuka'
  return '<h3>'+area+' · survey archive</h3>'+
   (buk?'<p>Report 305670 covers the 1956 season. The index mentions mine surveying. No plan or sample key ties pit 18 to the 2019 samples.</p>'+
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
  if(!h)return ''
  return '<h3>Greenland · extraction history</h3>'+
    (p?'<p>'+esc(p.position)+'</p>'+link(p.url,p.locator)+' · '+link(p.evidence,'Field account'):'')+
    '<p>'+esc(h.name+' · '+h.commodity)+'<br>'+esc(h.period)+' · '+(h.ore_t_as_printed==='unknown'?'Ore tonnage unknown':esc(h.ore_t_as_printed)+' t of ore')+' in the 2020 table.</p><small>'+esc(h.limit)+'</small>'+
    related(id)+(id==='GL-4'?lab():jump('GL-4','Nalunaq · inspect inclusion chemistry'))+
    details('23 historical entries · 8 linked areas','<p>Small trials and extraction are both represented. Quantities refer to ore, with no uniform cutoff or current status.</p>'+
     s.history.map(t=>'<p><b>'+esc(t.name)+'</b><br>'+esc(t.commodity+' · '+t.period+' · '+(t.ore_t_as_printed==='unknown'?'unknown tonnage':t.ore_t_as_printed+' t'))+'</p><small>'+esc(t.limit)+'</small>'+
      (t.site&&t.site!==id?jump(t.site,t.site):'')).join(''),'data-arctic-history')+
    link(h.source,'Finland 2020:57 · Table 4')+' · '+report
 }
 document.addEventListener('click',ev=>{
  const target=ev.target.closest('[data-arctic-mine]')
  if(target)mineLayer.jump(target.dataset.arcticMine)
 })
 document.addEventListener('change',ev=>{
  const el=ev.target,root=el.closest('[data-arctic-lab]')
  if(!root)return
  if(el.hasAttribute('data-arctic-column'))root.querySelector('[data-arctic-assay]').innerHTML=assay(s.analyses.find(t=>t.analysis===el.value))
  if(el.hasAttribute('data-arctic-sample'))root.querySelector('[data-arctic-thermal]').innerHTML=thermal(el.value)
 })
 return {card}
})()
