function suomiView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['contrast']
 const u=suomiData.urls,cache={}
 function data(k){
  const [fields,values]=suomiData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={cases:'All 54',contrast:'Two fluids',fluids:'Assemblages',populations:'Salinity',ratios:'Shigar',cores:'Drill holes',growth:'Growth',road:'Road quartz',facilities:'Facilities',near:'Distances',holds:'Conflicts',records:'Permits'}
 const jump=(k,l,on=false)=>go('suomi/'+k,l,on)
 const csv=(k,l)=>link(repo+'Suomi-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff',muted='#93aabd'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const km=x=>(+x/1000).toFixed(2)+' km'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="suomiPanel"><h3>Luumäki · Two fluids in one specimen</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('suPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="suRead"></div>'+p(link(repo+'Suomi.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('suPick')
  const paint=()=>$('suRead').innerHTML=render(rows[sel.selectedIndex])+p(link('#registers/suomi/'+tab+'/'+sel.value,'Direct link'))
  sel.onchange=paint
  paint()
 }
 const book=link('https://doi.org/10.17632/cg3nsh79b3.1','Michallik · Sheet1')
 const article=link('https://doi.org/10.1016/j.lithos.2020.105852','Lithos · study')
 const cite=()=>p(book+' · '+article+' · '+link('https://creativecommons.org/licenses/by-nc/3.0/','CC BY-NC 3.0 data')+' · '+csv('cells','Source cells'))
 const compact=x=>x.trim()&&!isNaN(+x)?String(Number((+x).toPrecision(6))):x.trim()||'—'
 const group=t=>t.group==='U'?'untyped':'Type '+t.group
 const study=r=>jump('fluids/'+r,'Sheet1 · row '+r)
 const label=t=>t.sample+' · '+group(t)+' · row '+t.row
 const access=id=>jump('records/'+id,id)
 const cores=()=>jump('cores/33602','Locate R-009')
 const measured=(value,sd)=>compact(value)+(sd.trim()?' ± '+compact(sd):'')
 const rowlist=(t,f)=>data('fluids').filter(r=>r[f]===t[f]).map(r=>study(r.row)).join(' ')
 if(tab==='cases')return show(p('Do several patterns rely on the same places? The 159 selected comparisons use 129 distinct pairs of positions at 5 km. Each rule can select the same pair again.'),'Candidate',data('cases'),'tag',t=>t.tag+' · '+t.mineral+' · '+t.region,'L01',t=>{
  const v=data('reuse').filter(r=>r.tag===t.tag)
  const rules={original:'Original names',exact:'Mapped lists',relaxed:'Similar lists'}
  return title(t.mineral+' · '+t.region)+p('Read left to right. Selected → drop pairs sharing a place with another target → allow new partners → require locations eligible for this target alone.')+
   table(Object.entries(rules).map(([k,l])=>[l,[t[k],t[k+'_unshared'],t[k+'_rematched'],t[k+'_exclusive']].join(' → ')+(t[k+'_cases']?' · shared with '+t[k+'_cases'].replaceAll('|',', '):'')]))+
   p('Each rule is tested separately. Rematching excludes positions selected for other targets, one case at a time. Only the last test excludes every cross-target option.')+p(link(repo+'Overprint-rematch.csv','Alternative pairs')+' · '+link('#mineral-layers/overprint/'+t.tag,'Return to pattern '+t.tag)+' · '+csv('cases','All 54 cases'))+
   (t.tag==='L34'?title('One alternative · Skripeland 1 and Mølland 13')+
    p('Both list albite, beryl and quartz. Topaz is extra at Skripeland. The original comparison used Landås 1, where the author observed garnet and cleavelandite replacing beryl.')+
    p(link('https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=40','Landås · Fig. 11')+' · '+link('https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf#page=41','Skripeland · Fig. 12'))+
    warn('At Skripeland the photograph supports cleavelandite replacing part of a beryl crystal. It cannot date the listed spessartine. The survey numbers Mølland 1–11. Number 13 remains unlinked.'):'')+
   title('Next observation')+p(esc(t.next_test))+
   (v.length?title('Reused pairs first')+v.sort((a,b)=>Number(!!b.reversed)-Number(!!a.reversed)||Number(!!b.reused)-Number(!!a.reused)).map(r=>
    p('<b>'+rules[r.rule]+' · '+r.km+' km</b><br>'+esc(r.first)+'<br>↔ '+esc(r.second))+
    table([['Listed / unlisted',r.source+' '+r.yes_code+' / '+r.no_code],['Common terms',r.shared.replaceAll('|',', ')],['Same pair',r.reused||'—'],['Sides switch',r.reversed||'—']])+
    (r.reversed?warn('A different target reverses the reporting contrast. Neither omission establishes absence or timing.'):'')+
    (r.reused?jump('cases/'+(r.reversed||r.reused).split('|')[0],r.reversed?'See opposite target':'See shared pair'):'')+go('agder/pairs/'+r.row,'Location check '+r.row)).join(''):warn('No selected pair at 5 km. The spatial pattern is still a lead.'))+
   p(csv('reuse','159 comparisons')+' · '+link(repo+'Overprint-pairs.csv','Original rows'))+jump('contrast/38','What a specimen can add')
 })
 if(tab==='contrast'){
  const tests=data('contrasts'), pairs=tests.filter(t=>t.element==='Cu')
  return show(p('Did every metal concentrate in the brine? Compare one type III and one type IV assemblage in the same quartz sample.'),'Comparison · Sheet1 rows',pairs,'low_row',t=>t.sample+' · '+t.low_row+' and '+t.salt_row,'38',t=>{
   const v=tests.filter(x=>x.low_row===t.low_row),a=data('fluids').find(x=>x.row===t.low_row),b=data('fluids').find(x=>x.row===t.salt_row)
   const val=x=>esc(compact(x))
   const scale=x=>Math.max(1,240*(+x)/45)
   const bars=svg('Salinities of the two assemblages on a common scale from zero to 45 weight percent',100,
    [[a,mint],[b,amber]].map(([r,c],i)=>txt(6,20+i*45,group(r)+' · '+compact(r.salt_wt)+' wt% · P'+r.row,c)+line(6,32+i*45,6+scale(r.salt_wt),32+i*45,c,7)).join('')+txt(263,80,'45 wt%',muted))
   return title(t.sample+' · '+a.host)+bars+
    p('Na, K, Li, Mn, Fe and Cl are higher in the brine in all nine comparisons. Copper runs the other way in three.')+
    title('Copper · '+t.direction)+p(val(t.low)+' ('+t.low_cell+') versus '+val(t.brine)+' ('+t.salt_cell+') µg/g')+
    p(study(t.low_row)+' '+study(t.salt_row)+(t.sample==='R-009-8'?' '+cores():''))+
    warn('Three specimens supply nine comparisons. Rows recur. The authors discuss phase separation, but the worksheet gives no trail key. A sample match cannot prove co-trapping.')+
    title('LA-ICP-MS · µg/g')+p('Read III → IV. Each row compares means or a reported upper limit, without testing significance.')+
    table(v.map(x=>[x.element+' · '+x.direction,compact(x.low)+' ('+x.low_cell+') → '+compact(x.brine)+' ('+x.salt_cell+')']))+
    jump('growth/5','Check the texture')+p(csv('contrasts','All 216 comparisons')+' · '+link('#mineral-layers/overprint/L34','Return to the 54 patterns'))+cite()
  })
 }
 if(tab==='fluids')return show(p('40 fluid inclusion assemblages across 12 specimens. The 253 inclusions contribute to summaries. The workbook supplies no individual analyses.'),'Assemblage',data('fluids'),'row',label,'38',t=>{
  const a=data('analytes').filter(v=>v.row===t.row)
  return title(t.sample+' · '+t.host)+table([['Source',t.reference],['Sample / host cells',t.sample_ref+' / '+t.host_ref],['FIA / n',t.fia+' / '+t.count],
   ['Type · T',t.printed_group||'Blank'],['Phase · E',t.phase],['Salinity · P',compact(t.salt_raw)+' wt%'],['Calculation · S',t.calc],['Total Th · N / O',measured(t.total,t.total_sd)+' °C'],['Into · R',t.into],
   ['Tm Q3 · F / G',measured(t.q3,t.q3_sd)],['Tm ice · H / I',measured(t.ice,t.ice_sd)],['Tm clathrate · J / K',measured(t.clathrate,t.clathrate_sd)],
   ['L / M as stored',measured(t.carbonic,t.carbonic_sd)],['CO₂ fraction · U',compact(t.co2)]])+
   (t.row==='37'?warn('L37 holds 195.89 under the CO₂ heading in a halite-bearing row. Column Q also holds a dash. Retain both cells without interpreting the temperature.'): '')+
   (t.row==='38'?warn('Q38 is headed density. It cannot be assumed to be the uncertainty on P38.'):'')+
   (t.group==='IV'?p('Footnote b derives salt from halite melting. The suffix is preserved.'):'')+
   (t.group==='U'?warn('The paper discusses type II in gem beryl. T is blank and this row has no elemental concentrations.'):'')+
   p('Temperatures in °C. ± indicates the supplied adjacent standard deviation. A dash can mean a blank or literal dash. '+csv('cells','Inspect originals'))+
   title('LA-ICP-MS · µg/g')+table(a.map(x=>[x.analyte+' · '+x.cell+' / '+x.sd_cell,measured(x.value,x.sd)+(x.kind==='value'?'':' · '+x.kind)]))+
   p('Other rows from this sample, including the selected row')+rowlist(t,'sample')+jump('populations/'+t.group,'Population')+
   (['III','IV'].includes(t.group)?data('contrasts').filter(x=>x.element==='Cu'&&[x.low_row,x.salt_row].includes(t.row)).map(v=>jump('contrast/'+v.low_row,'Compare '+v.low_row+' & '+v.salt_row)).join(''):'')+
   p(csv('fluids','Thermal data')+' · '+csv('analytes','960 analyte fields'))+cite()
 })
 if(tab==='populations')return show(p('What does a typical fluid mean? Give every assemblage one vote, then try weighting by the inclusion count.'),'Population',data('populations'),'group',t=>group(t)+' · '+t.host,'I',t=>{
  const start=t.group==='I'
  return title(group(t)+' · salinity in wt%')+table([['Specimens',t.specimens],['Assemblages',t.assemblages],['Inclusions',t.count],['Range',compact(t.first)+' – '+compact(t.last)],
   ['Mean ± sample SD',measured(t.mean,t.sample_sd)],['Weighted by n',compact(t.n_weighted)],['Article',t.published?measured(t.published,t.published_sd):'No separate group']])+
   warn(t.check)+p('Using the P column, one row per assemblage. Weighting by n is a sensitivity check. The individual readings are unavailable.')+
   (start?title('Where the 8 came from')+p('P30, P31 and P32 reproduce the published 8.0 ± 2.7. All three are from Luu14-15. The 20 inclusions give one specimen’s range of evidence for the Shigar analogue.')+jump('ratios/30','Compare the model'):'')+
   title('Contributing rows')+data('fluids').filter(a=>a.group===t.group).map(a=>p(study(a.row)+' '+esc(a.sample)+' · '+compact(a.salt_wt)+' wt% · n '+a.count)).join('')+
   p(csv('populations','Recalculate populations'))+cite()
 })
 if(tab==='ratios'){
  const m=suomiData.model
  return show(p('The pinned Shigar recipe cites Finnish fluids. Its 8‰ gives a 0.8 wt% activity proxy. The analogue gives 8.0 ± 2.7 wt%.'),'Core quartz · type I',data('fluids').filter(t=>t.group==='I'),'row',label,'30',t=>{
   const rows=data('ratios').filter(v=>v.row===t.row)
   return title('Same starting proportions?')+p('K/Na and Fe/Mn are higher in the recipe in all three comparisons. Each entry shows the observed ratio first, then the model inventory ratio.')+
    table(rows.map(v=>[v.pair+' · '+v.top_cell+' / '+v.bottom_cell,v.operator+' '+compact(v.ratio)+' vs '+compact(v.model)+' ('+compact(v.model_a)+' / '+compact(v.model_b)+')']))+
    warn('Conditional comparison only. Workbook means are in µg/g. Model inventories may represent different available fractions. Finnish measurements cannot verify Shigar geology.')+
    study(t.row)+jump('populations/I','Recover 8.0 ± 2.7')+p('Vugg '+m.revision.slice(0,8)+' · '+m.temperature_C+' °C · seed '+m.seed+' · '+m.steps+' steps. Replay at '+m.trial_per_mille+'‰. '+esc(m.measured_effect)+'.')+
    p(link(m.field_source.replace('#L2232','#L2231-L2232'),'Scenario lines')+' · '+link(repo+'salinity-audit.csv','Unit audit')+' · '+csv('ratios','Values & ratios'))+cite()
  })
 }
 if(tab==='cores')return show(p('The paper names two drill cores. The Geological Survey of Finland lists 16 holes drilled by Karelia Beryl Oy in 2006.'),'Archive · Loppi',data('cores'),'number',t=>t.hole+' · '+t.number,'33602',t=>{
  const sx=x=>45+(x-539760)*1.07,sy=y=>29+(6760042-y)*1.07
  const holes=data('cores')
  const picture=svg('North-up archive positions, GTK mine and MED locality. Selected borehole highlighted. East and north use the same scale.',459,
   txt(8,18,'N ↑',muted)+line(45,37,45,394,'#324955',1)+
   [6760000,6759900,6759800,6759700].map(y=>line(45,sy(y),314,sy(y),'#324955',1)+txt(5,sy(y)+4,String(y).slice(-3),muted)).join('')+
   dot(sx(t.gtk_e),sy(t.gtk_n),amber,5)+txt(sx(t.gtk_e)+9,sy(t.gtk_n)+3,'GTK-327',amber)+
   dot(sx(t.med_e),sy(t.med_n),blue,5)+txt(49,sy(t.med_n)+20,'MED',blue)+
   holes.map(r=>dot(sx(r.east),sy(r.north),r.paper?mint:muted,r.paper?4:2.8)).join('')+
   '<circle cx="'+sx(t.east)+'" cy="'+sy(t.north)+'" r="8" fill="none" stroke="white" stroke-width="1.5"/>'+
   line(sx(t.east)+8,sy(t.north),274,sy(t.north),'#ffffff',1)+txt(277,sy(t.north)+4,t.hole)+
   line(45,419,152,419,mint,3)+txt(163,423,'100 m')+txt(45,448,'TM35FIN · northing suffix in m',muted))
  return title(t.label)+picture+p('Mint marks holes named in the study. White ring marks selection. R-006 and R-010 share coordinates. Positions come from attributes. Geometry was absent in the detail response.')+
   table([['Source ID',t.number+' · object '+t.objectid],['E / N · m',t.east+' / '+t.north],['Legacy YKJ check',t.residual+' m'],['Mine / MED',t.gtk_m+' m / '+t.med_m+' m'],['Hole length',t.length+' m'],['Azimuth / dip',t.azimuth+'° / '+t.dip+'°'],['Received',t.received],['Storage',t.store+' · '+t.address+' · '+t.boxes+' boxes']])+
   (t.possible?warn('R-009-8 shares the prefix. No sample log links the suffix to a depth or box. Six boxes are listed.')+jump('contrast/38','Compare R-009-8'):t.paper?warn('The paper names R-011. No sample label in the worksheet starts with that code.'):p('District context. No assignment to a sample.'))+
   p(globe('GTK-327')+' '+jump('near/GTK-327','Nearby permits'))+p(link(u['proof.json'],'GTK · archive numbers')+' · '+link('https://www.mindat.org/loc-21777.html','MED 21777 locality')+' · '+article+' · '+csv('cores','Positions'))
 })
 if(tab==='growth')return show(p('Keep the sequence in the rock separate from the history of sampling.'),'Evidence',data('growth'),'id',t=>t.topic,'5',t=>
  title(t.topic)+p(esc(t.record))+p(esc(t.basis))+warn(t.limit)+
  p((t.page?link(u[t.file]+'#page='+t.page,t.locator):article+' · '+esc(t.locator))+' · '+csv('growth','Event notes'))+
  jump('contrast/38','Test the late populations')+cores()+jump('road/1','Check another locality'))
 if(tab==='road')return show(p('Poutiainen, 1991 · loose road-work quartz from Luotoistenkylä. These are ranges from an independent locality.'),'Table 1 · p. 91',data('road'),'id',t=>t.stage+' · '+t.phase,'1',t=>
   title(({P:'Primary',PS:'Pseudosecondary',S:'Secondary'})[t.stage])+
   table([['Phase',t.phase],['F',t.f],['Tm CO₂',t.tm_co2_C],['Tm ice',t.tm_ice_C],['Tm clathrate',t.tm_clathrate_C],['Th CO₂',t.th_co2_C],['Th total',t.th_C+' °C · '+t.into],['Salinity',t.salt_wt+' wt%'],['CO₂ · wt%',t.co2_pct]])+
   warn('All temperatures in °C. Bedrock origin uncertain. Do not merge these populations into the Luumäki beryl mine.')+
   p(pdf('quartz',1,'Setting')+' · '+pdf('quartz',5,'Table 1')+' · '+csv('road','Readings')))
 const unique=(k,f)=>Array.from(new Map(data(k).map(r=>[r[f],r])).values())
 if(tab==='facilities')return show(p('44 USGS product entries describe 26 Finnish facilities. Check names and holders against GTK. Thirteen operations now have links. '+go('emirates/facilities/FAC_FIN0003_01','See decisions by product')),'Yearbook facility',unique('facilities','facility'),'facility',t=>t.facility+' · '+t.name,'FIN0017',t=>
  title(t.name)+p(esc(t.operator+' · '+t.place+' · '+t.status))+table(t.entries.split('|').map((k,i)=>[k,t.products.split('|')[i]]))+warn(t.question)+
  data('facilities').filter(v=>v.facility===t.facility).map(r=>title(r.match+' · '+r.town)+p(esc([r.holder,r.commodity,r.end?'End '+r.end:''].filter(Boolean).join(' · ')))+globe(r.site)+jump('near/'+r.site,'Permit context')+p(link(r.site_link,'GTK deposit'))).join('')+
  p(link(t.source,'USGS facility table')+' · '+csv('facilities','Review leads')))
 if(tab==='near')return show(p('63 of 211 GTK references in mainland Finland have a positive extraction permit point within 2 km. When none qualifies, the nearest is shown for comparison.'),'Mine',data('near').filter(t=>t.rank==='1').sort((a,b)=>a.name.localeCompare(b.name)),'gtk',t=>t.name+' · '+t.gtk,'GTK-327',t=>
   title(t.name+' · '+t.commodity)+globe(t.gtk)+
   (t.gtk==='GTK-327'?cores()+warn('The nearest permit only says Other. Its reported volume cannot be credited to beryl.'):warn('No identity inferred from distance. A facility can have several permits.'))+
   data('near').filter(v=>v.gtk===t.gtk).map(v=>p(access(v.site)+' '+v.metres+' m · '+esc(v.licensed.replaceAll('|',' / '))+(v.within_2km==='1'?'':' · outside 2 km'))).join('')+p(csv('near','WGS84 distances')))
 if(tab==='holds')return show(p('177 permits disagree between material layers. Two more have a point different from their coordinate fields. These do not appear on the globe.'),'Withheld permit',unique('layers','permit'),'permit',t=>t.permit+' · '+t.town,'5788',t=>{
  const list=data('layers').filter(v=>v.permit===t.permit)
  return title('Permit '+t.permit)+list.map(v=>table([['Layer',v.layer],['Place',v.town+' · '+v.area],['Point · m',v.x+' / '+v.y],['Fields · m',v.east+' / '+v.north],['Volume · k-m³',v.taken],['Row',v.file+' · '+v.ordinal]])+p(link(u[v.file],'Syke · source page'))).join('')+
   warn('No averaging or preferred version. Other exclusions and all source variants are in the downloadable tables.')+p(csv('records','All 39,888 IDs')+' · '+csv('layers','All material rows'))
 })
 if(tab==='records'){
  const rows=data('records'),start=rows.find(t=>t.site===arg)||rows.find(t=>t.site==='SYK-7488')
  const towns=Array.from(new Set(rows.map(t=>t.town))).sort((a,b)=>a.localeCompare(b,'fi'))
  const intro=p('15,708 permits with reported extraction at 14,904 distinct positions. Permit dates do not measure the years worked.')+
   '<div class="irSelect">'+pick('suTown','Municipality',towns.map(t=>[t,t]),start.town)+'</div>'
  show(intro,'Syke · NOTTO',rows.filter(t=>t.town===start.town),'site',t=>t.site+' · '+(t.area||t.licensed),start.site,t=>{
   const other=t.same_xy.split('|').filter(Boolean)
   return title(t.area||t.town)+globe(t.site)+table([['Permit',t.start+' – '+t.end],['Register',t.status==='1'?'In force':'Expired'],['Permitted',t.licensed.replaceAll('|',' / ')],['Sand & gravel',t.sand],['Rock',t.rock],['Other',t.other],['Reported taken',t.taken],['Remaining',t.remaining],['Difference',t.delta],['TM35FIN · m',t.east+' / '+t.north],['File · row',t.file+' · '+t.ordinal]])+
   p('Volumes in k-m³. Difference is licensed minus taken and remaining. Negative balances carry no legal conclusion.')+
   (!t.material?warn('Mixed authorization or Other. The total cannot identify a particular material.'):'')+
   (t.world!=='FI'?warn('Municipal boundary agrees. Coarse world map gives '+(t.world||'no interior')+'.'):'')+
   (other.length?title('Other permits here')+other.map(i=>access('SYK-'+i)).join(''):'')+
   data('near').filter(v=>v.site===t.site&&v.within_2km==='1').map(v=>jump('near/'+v.gtk,v.name+' · '+v.metres+' m')).join('')+
   p(link(u[t.file],'Syke · source page')+' · '+link(u['terms.html'],'CC BY 4.0')+' · '+csv('records','All decisions')+' · '+csv('layers','Variants'))
  })
  $('suTown').onchange=()=>{const t=rows.find(r=>r.town===$('suTown').value);suomiView('records/'+t.site,{go,repo,pick})}
 }
}
