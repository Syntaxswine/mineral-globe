// Each register has its own evidence scale. Only repeated survey marks open a map point.
function landingView(focus,{go,repo,pick}){
 const d=landingData, [tab='sites',arg]=focus?focus.split('/'):[]
 const tabs={sites:'Map 14',checks:'Location checks',section:'Pit 18',quartz:'Frozen inclusion',factors:'Ice corrections',fluids:'El Cobre fluids',growth:'Growth order'}
 const jump=(k,l,on=false)=>go('landing/'+k,l,on)
 const map=k=>go('map/'+k,'Locate '+k+' ↗')
 const file=(k,l)=>link(repo+'Landing-'+k+'.csv',l)
 const pdf=(k,n,l)=>link(d.urls[k+'.pdf']+'#page='+n,l)
 const p=s=>'<p>'+s+'</p>'
 const caution=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const heading=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const svg=(h,title,s)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="width:100%;display:block;background:#091a27;border-radius:8px;margin:10px 0">'+s+'</svg>'
 const text=(x,y,s,c='#dcecf5')=>'<text font-size="11" x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const line=(x,y,u,v,c,w=1)=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const mint='#66e5c9',amber='#ffcb79',faint='#89adc2'
 const ref=k=>jump('sites/'+k,'Read '+k)
 function render(intro,label,values,key,name,start,fn){
  const rows=values.map(x=>[x[key],name(x)])
  const selected=values.find(t=>t[key]===arg)||values.find(t=>t[key]===start)||values[0]
  $('shBody').innerHTML='<section id="landingPanel"><h3>Reading the map</h3><nav>'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   pick('bbEntry',label,rows,selected[key])+'<div id="bbReading"></div>'+
   p(link(repo+'Landing.md','Evidence guide')+' · '+file('sources','Source files')+' · '+file('pages','Page checks'))+'</section>'
  const sel=$('bbEntry')
  sel.onchange=()=>{
   const r=values[sel.selectedIndex]
   $('bbReading').innerHTML=fn(r)+p(file(tab,'All rows')+' · <a href="#registers/landing/'+tab+'/'+esc(r[key])+'">Link to this reading</a>')
  }
  sel.onchange()
 }
 if(tab==='sites'){
  render(p('Barbados · 22 limestone areas, seven closed quarries and two sand or clay areas. One small mark is held. Map 14 appears at two scales in the same plan. Its shapes can divide a single operation.')+
   p(jump('checks/10062303','Where is Arawak?')+jump('sites/BBQ-14','See held mark')),
   'Area on the 2016 survey',d.sites,'key',r=>r.key+' · '+(r.label||r.legend)+(r.hold?' · held':''),'BBQ-11',r=>{
   const related=d.checks.filter(c=>r.key===c.nearest)
   const peers=d.sites.filter(s=>s.key!==r.key&&s.label===r.label&&r.label&&!['Unknown','Unnamed'].includes(r.label))
   return heading(r.name)+p(esc(r.status))+caution(r.hold||'Approximate area reference. A nearby label need not identify the working. The plan gives no present operating status.')+
    table([['Legend',r.legend],['Parish check',r.parish],['Map 14 box',r.box],['Small print box',r.inset_box],['Fit difference',r.check_px?r.check_px+' px':'No match'],['Largest test shift',r.stress_m+' m']])+
    '<small>Boxes give left, top, width and height in image pixels. The shift tests shoreline choices and omitted sectors. It does not measure excavation accuracy.</small>'+
    (r.key==='BBQ-30'?caution('Gemswick falls outside the generalized world shoreline. The elevation grid and parish outline both place it on land. The point remains in the location review.'):'')+
    (r.site?p(map(r.site)):'')+(peers.length?p('Same label · '+peers.map(s=>ref(s.key)).join(' ')):'')+
    related.map(c=>p(jump('checks/'+c.key,'Compare '+c.name))).join('')+
    p(pdf('partA',227,'Large map')+' · '+pdf('partA',145,'Small map')+' · '+file('fits','Shoreline fits')+' · '+file('terrain','Land checks'))
  })
 }
 if(tab==='checks'){
  render(p('The parish printed on a record can disagree with its coordinates. The nearest mapped area is only a comparison.'),'Source or field stop',d.checks,'key',r=>r.name,'10062303',r=>{
   const plant=['10062303','Checker'].includes(r.key)
   return heading(r.name)+caution(r.note)+
    (plant?svg(93,'Arawak MRDS coordinate and plant directions are 18.35 km apart.',
      text(14,21,'Saint Michael',amber)+text(241,21,'Saint Lucy',mint)+
      line(22,42,295,42,faint)+line(22,34,22,50,amber,3)+line(295,34,295,50,mint,3)+
      text(132,36,'18.35 km')+text(14,68,'MRDS 10062303')+text(204,68,'Plant directions')+text(14,84,'Neither point is used as a quarry location.',faint)):'')+
    table([['Latitude',r.lat],['Longitude',r.lon],['Parish check',r.parish],...(r.key===r.nearest?[]:[['Nearest mark',r.nearest],['Separation',r.distance_m+' m']])])+
    p(ref(r.nearest)+(plant?jump(r.key==='Checker'?'checks/10062303':'checks/Checker',r.key==='Checker'?'MRDS record':'Field guide'):'') )+
    p(link(r.url,'Source')+(plant?' · '+pdf('partA',143,'Plan §3.10.3')+' · '+pdf('myb24',4,'Plant capacity'):''))
  })
 }
 if(tab==='section'){
  const strips=d.section.map(r=>r.raw.split(' ').map(piece=>{
   const [a,b]=piece.split('-').map(Number)
   return line(a-499,r.y-1089,b-498,r.y-1089,mint,1.1)
  }).join('')).join('')
  const picture=svg(162,'Three bands of ink above and below adit 18. Blank rows in the middle are excluded.',
   text(11,18,'Pit 18   /   Ozerov, 1946',amber)+text(225,18,'Scan rows',faint)+strips+
   line(11,71,309,71,faint)+text(66,87,'Adit 18  ·  omitted from test',faint)+line(11,96,309,96,faint)+text(11,149,'Scan pixels 510–807   /   no ground scale',faint))
  render(heading('Can a vein be picked from the section?')+picture+
   p('Three broad quartz bands appear on both sides of the tunnel. In 52 of 56 scan rows the raw ink test recovers three runs. Bridging single white pixels raises this to 55. Row 1212 still gives two.')+
   caution('No field number links Buk-4 to any band. Sample 3/56 is bismuthinite. These later measurements are in quartz.')+
   p(link(d.archive,'1946 · Fig. 5')+' · '+link(d.older,'1964 · Fig. 2')+' · '+file('section','Scan rows')),
   '2019 quartz population',d.modern,'table_row',r=>'Buk-4 · row '+r.table_row+' · '+r.timing+' '+r.phase,'13',r=>
    table([['Host',r.host],['Trapping',r.timing],['Th · °C',r.Th_C],['wt% NaCl eq.',r.wt_pct_NaCl_eq==='н.о.'?'Undetermined':r.wt_pct_NaCl_eq],['Raman gas',r.Raman_gas]])+
    '<small>± indicates qualified presence. Gas names carry no concentrations. The marker represents the deposit area.</small>'+
    p(link(r.table_url,'2019 · table')+' · '+map('KUK-1'))+
    p('<a href="#field-notes/bukuka">Compare the historical workings</a>'))
 }
 if(tab==='factors'){
  render(p('Linares · Do the two ice columns follow the same correction? Of 578 below-zero pairs on ten sheets, 43 fit only the printed factor, 386 fit only the trial factor and 149 also fit no change.')+
   p(jump('factors/51919-Te','Ojo Vecino')+jump('factors/51914-Te','Cañada Incosa')+jump('factors/53665-Te','El Cobre')),
   'Sheet and column',d.factors,'key',r=>r.locality+' · '+r.sheet+' · '+r.column,'51919-Te',r=>{
    const tests=d.controls.filter(t=>t.key===r.key)
    const other=r.column==='Te'?'Tmi':'Te'
    const bars=[['× 0.933',r.match_0933,amber],['× 0.993',r.match_0993,mint],['No change',r.unchanged,faint]]
    const title=bars.map(([k,v])=>k+' matches '+v+' of '+r.tested).join('. ')
    return heading(r.locality+' · '+r.sample+' · '+(r.column==='Te'?'First melting':'Final melting'))+
     svg(96,title,bars.map(([label,n,c],i)=>{
      const y=i*30+17
      return text(8,y+4,label,c)+line(85,y,245,y,'#253946',9)+
       line(85,y,85+160*n/r.tested,y,c,9)+text(257,y+4,n+' / '+r.tested)
     }).join(''))+
     caution(r.key==='51919-Te'?'Only this column requires 0.933 among the three tests. Six rows have no Te value.':
      r.unchanged===r.tested?'Every printed pair here also fits no change. Rounding hides the difference.':
      'Each pair fits 0.993 after rounding. That cannot establish the laboratory procedure.')+
     p(jump('factors/'+r.sheet+'-'+other,'Switch to '+other)+jump('quartz','Frozen inclusion'))+
     p(link(r.url,'Sheet '+r.sheet)+' · '+pdf('lillo',377,'Method')+' · '+file('controls','All comparisons'))+
     '<small>°C, rounded to '+(r.page==='409'?'0.01':'0.1')+' °C. Matched results share a color with their bar. Counts overlap. A dash means no value. Only paired readings below zero enter the test.</small>'+
     '<table><thead><tr><th>Row</th><th>Raw</th><th>Print</th><th>× .933</th><th>× .993</th></tr></thead><tbody>'+
      tests.map(t=>{
       const cell=(v,c)=>'<td'+(v&&v===t.reported?' style="color:'+c+';font-weight:700"':'')+'>'+esc(v||'—')+'</td>'
       return '<tr><th scope="row">'+t.ordinal+'</th>'+cell(t.raw,faint)+'<td>'+esc(t.reported||'—')+'</td>'+cell(t.factor_0933,amber)+cell(t.trial_0993,mint)+'</tr>'
      }).join('')+'</tbody></table>'
  })
 }
 if(tab==='quartz'){
  render(p('1992 · Linares district, Spain. Two quartz sheets contain 49 inclusions. Each has two below-zero measurements with raw and corrected values.')+
   p(jump('quartz/LC129-10-01','Cañada Incosa')+jump('quartz/LC129-31-01','El Cobre')),
   'Sheet and inclusion row',d.quartz,'key',r=>r.locality+' · '+r.sheet+' · '+r.ordinal,'LC129-10-01',r=>{
   const matched=d.correction.filter(t=>t.key===r.key)
   const evidence=d.edx.filter(t=>t.sample===r.sample)
   const headingRow='<tr><th scope="col">°C</th><th scope="col">Raw</th><th scope="col">Printed</th><th scope="col">× .933</th><th scope="col">× .993</th></tr>'
   return heading(r.locality+' · '+r.sample+' · row '+r.ordinal)+
    (evidence.length?
     p('Frozen inclusion · '+esc(evidence.map(x=>x.element).join(', '))+' identified by SEM/EDX. The author accepts these as qualitative detections. The spectrum has no row number or concentrations.')+
     p(link(evidence[0].spectrum,'Fig. 6.17')+' · '+link(evidence[0].reading,'Interpretation')+' · '+file('edx','Elements'))+
     '<small>Sample evidence only. Two other samples were rejected because the beam also excited the host. The separate type Ib attempts on p. 246 were rejected too.</small>':
     caution('No element assignment here. The accepted spectrum is from LC129-10 at Cañada Incosa.'))+
    '<table><thead>'+headingRow+'</thead><tbody>'+matched.map(t=>'<tr><th scope="row">'+esc(t.column)+'</th><td>'+esc(t.raw)+'</td><td>'+esc(t.reported)+'</td><td style="color:#ffca85">'+esc(t.factor_0933)+'</td><td style="color:#78e7cf">'+esc(t.trial_0993)+'</td></tr>').join('')+'</tbody></table>'+
    '<small>Te is first ice melting. Tmi is final ice melting. Multiplication followed by decimal rounding to 0.1 °C, ties away from zero.</small>'+
    table([['Printed type',r.type_mark],['L/V %',r.lv_percent],['Th · °C',r.Th_text]])+
    (r.review?caution(r.review):'')+
    p('Across these sheets, the methods factor 0.933 matches 0 of 98 cells. A trial factor of 0.993 matches all 98. The original calibration is unresolved. Both published columns are preserved.')+
    p(link(r.url,'Sheet '+r.sheet)+' · '+pdf('lillo',377,'Method p. 332')+' · '+file('correction','All calculations'))+
    p(jump('factors/'+r.sheet+'-Te','Test this sheet')+jump('factors/51919-Te','The exception')+jump('growth/ES1','Compare the 2000 study'))
  })
 }
 if(tab==='fluids'){
  render(p('Spain · Linares–La Carolina. The paper says 96 inclusions. The four printed counts sum to 94. These are nine group summaries. The difference of two remains unresolved.')+
   p(jump('quartz','1992 spectrum')+jump('growth/ES1','Stage 1')+jump('growth/ES4','Stage 3')+jump('growth/CU2','Other El Cobre · Cuba')),
   'Table 4 · host and subtype',d.fluids,'key',r=>r.sample+' · '+r.host+' '+r.key,'Ib',r=>{
   const bar=r.host==='Barite'
   return heading(r.host+' · '+r.key+' · stage '+r.stage)+
    table([['Sample',r.sample],['Timing',r.timing],['Te · °C',r.Te],['Ice melt · °C',r.Tm_ice],['CO₂ melt · °C',r.Tm_CO2],['Th · °C',r.Th],['Text · wt% NaCl eq.',r.prose_wt]])+
    '<small>Ranges keep the printed order. A dash means blank. Salinity is the authors’ estimate for a type or host, not a direct ion assay.</small>'+
    p(esc(r.note))+(bar?caution('No measured barite Th appears in Table 4. Figure 6 places barite at 180 °C by extrapolation. The calcite value is tabulated.')+
    p(jump('fluids/IIIc','Inspect calcite')+jump('fluids/'+(r.key==='Ib'?'IIb':'Ib'),'Compare barite')):'')+
    p(link(r.url,'Table 4 · row '+r.row)+' · '+pdf('boletin',+r.prose+4,'Type description')+' · '+pdf('boletin',14,'Figure 6'))
  })
 }
 if(tab==='growth'){
  render(p('Two deposits named El Cobre. The Spanish stages and the Cuban stockwork and bedded ore come from separate studies.'),
   'Stage or texture',d.growth,'key',r=>r.key+' · '+r.earlier,'CU3',r=>{
   const spain=r.key.startsWith('ES')
   return heading(spain?'Linares district · Spain':'Sierra Maestra · Cuba')+
    table([[r.key==='CU1'?'Starting point':'Earlier',r.earlier],[r.key==='CU1'?'Direction':'Later',r.later]])+p(esc(r.reading))+
    (r.compare?p('Compare host groups · '+r.compare.split(' ').map(k=>jump('fluids/'+k,k)).join(' ')):'')+
    (spain?'':caution('The English title says western Cuba. The Spanish title and mapped locality place this deposit in the east. No Spanish fluid data are assigned here.'))+
    p(link(r.url,r.locator)+' · '+(spain?pdf('boletin',8,'Spanish sequence'):pdf('elcobre',1,'Compare titles')))
  })
 }
}
