// Cyprus, the ophiolite workbooks and a historical comparison at Bukuka.
function cyprusCard(id){
 const jump=(v,t)=>'<button type="button" class="mineAction" data-sh="cyprus/'+v+'">'+esc(t)+' ↗</button>'
 if(id==='KUK-1')return jump('bukuka','Compare the 1940 assays')
 if(!String(id).startsWith('CYD-'))return ''
 const k=id.slice(4)
 return '<section class="pyr irCard"><b>Topographic symbol · Cyprus DLS</b><p>The number identifies a map feature. The name comes from the containing community. Nearby mines may produce different materials.</p>'+
  jump('map/'+k,'Check the survey point')+(['6','7'].includes(k)?jump('phoenix','Inspect the Skouriotissa evidence'):jump('facilities','Check facility names'))+'</section>'
}
function cyprusView(focus,{go,repo,pick}){
 const s=cyprusStudy,u=s.urls,[tab='map',arg='']=focus?focus.split('/'):['map']
 const jump=(k,t,on=false)=>go('cyprus/'+k,t,on),csv=(k,l)=>link(repo+'Cyprus-'+k+'.csv',l)
 const ref=k=>link('#registers/cyprus/'+tab+'/'+k,'Direct link')
 const title={map:'Survey points',history:'Mine history',facilities:'USGS names',phoenix:'Phoenix veins',salt:'Tourounjia',troodos:'Troodos',thermal:'Thermal rows',laser:'Laser analyses',chem:'Recalculate',bukuka:'Bukuka 1940'}
 const note=t=>'<p class="irWarn">'+esc(t)+'</p>',post=(h,b)=>'<article><b>'+esc(h)+'</b><p>'+b+'</p></article>'
 const tbl=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const page=(k,n,t)=>link(u[k]+'#page='+n,t||'PDF '+n)
 const top='<section id="cyprusPanel"><h3>Cyprus · mines and vanished fluids</h3><nav class="irTabs">'+Object.entries(title).map(([k,v])=>jump(k,v,tab===k)).join('')+'</nav>'
 const set=body=>{$('shBody').innerHTML=top+body+'</section>'}
 const field=(l,a,d)=>'<div class="irSelect">'+pick('cySelect',l,a,a.some(r=>r[0]===arg)?arg:d)+'</div><div id="cyResult"></div>'
 function draw(fn){
  const sel=$('cySelect'),box=$('cyResult')
  sel.onchange=()=>{box.innerHTML=fn(sel.value)}
  box.onclick=e=>{const p=e.target.closest('[data-cy]');if(p){sel.value=p.dataset.cy;sel.onchange()}}
  sel.onchange()
 }
 const stages=k=>s.growth.filter(r=>r.site===k).map(t=>post(t.early+' → '+t.later,'<strong>'+esc(t.level)+'</strong> · '+esc(t.note)+' '+link(t.url,t.pdf?'PDF '+t.pdf:'File 1'))).join('')
 const num=v=>v!==''&&Number.isFinite(+v)?String(+Number(v).toPrecision(6)):v
 const tags=a=>'<div class="cyBand">'+a.map(v=>'<b>'+esc(v)+'</b>').join('')+'</div>'
 const group=(a,field)=>[...new Set(a.map(t=>t[field]))]
 const m=s.markers
 if(tab==='map'){
  const xy=(x,y)=>[+(11+(x-32.15)*131).toFixed(1),+(17+(35.72-y)*160).toFixed(1)]
  const path=s.outline.map(g=>'M'+g.map(p=>xy(...p).join(',')).join('L')+'Z').join('')
  const markers=m.map(t=>{const [x,y]=xy(t.lon,t.lat)
   return '<circle data-cy="'+t.id+'" cx="'+x+'" cy="'+y+'" r="3.2" fill="'+(t.kind==='Mine'?'#ffc263':'#68e4d3')+'"><title>'+esc(t.id+' · '+t.area)+'</title></circle>'
  }).join('')
  set('<h3>Which features survived the comparison?</h3><p>English layer 5 and Greek layer 6 agree on 22 mine and 75 quarry symbols. The catalogue also links to Greek layer 5, now mountain summits.</p>'+
   field('DLS object · containing community',m.map(t=>[t.id,t.id+' · '+t.kind+' · '+t.area]),'6')+
   note('Natural Earth boundaries are approximate. The DLS source has no commodity or operating dates. The GSD candidate is the nearest of the same class. A matching outline or name does not establish identity.')+
   link(u.top,'DLS · CC BY 4.0')+' · '+csv('markers','All symbols')+' · '+csv('editions','Edition checks')+' · '+csv('sources','Sources'))
  draw(k=>{
   const t=m[+k-1],[x,y]=xy(t.lon,t.lat)
   const sat=t.satellite?t.satellite.split(' ').map(v=>go('map/'+v,v)).join(' · '):'No strict interior match'
   return '<svg class="mdFig" id="cyIsland" viewBox="0 0 343 237" role="img" aria-label="Mine and quarry symbols in Cyprus"><path d="'+path+'" fill="#144450" stroke="#518394"/>'+markers+
    '<circle cx="'+x+'" cy="'+y+'" r="7" stroke="white" stroke-width="1.7" fill="none" pointer-events="none"/><text x="13" y="25" fill="#ffc263">● Mine</text><text x="73" y="25" fill="#68e4d3">● Quarry</text><text x="284" y="213" fill="white">N ↑</text><path d="M22 200v4h72v-4" stroke="white"/><text x="23" y="222" fill="white">≈ 50 km</text></svg>'+
    post(t.kind+' '+k+' · '+t.greek,esc(Number(t.lat).toFixed(5)+'° N · '+Number(t.lon).toFixed(5)+'° E')+'<br>'+go('map/CYD-'+k,'Locate on globe')+' · '+ref(k))+
    (['6','7'].includes(k)?jump('phoenix','Compare the two Skouriotissa points'):'')+
    post('Nearest GSD record · '+t.metres+' m',link(t.gsd,t.lead)+' · '+esc(t.material)+'<br>Next candidate · '+link(u.gsd+(t.kind==='Mine'?5:6)+'/'+t.other,'ID '+t.other)+' · '+esc(t.other_m)+' m')+
    (k==='5'?note('The other GSD edition places Mavrovouni 1,130.76 m from the first. Both versions retain object 1.'):'')+
    post('Inside mapped mining land',sat)+tbl([['Quarry outlines',t.outlines||'No match'],['Quarry zones',t.zones||'No match'],['Natural Earth unit',t.map_unit],['DLS community',t.area+' · '+t.municipality]])+
    link(t.url,'English record')+' · '+link(t.parallel,'Greek record')+' · '+csv('lines','Line checks')
  })
 }else if(tab==='history'){
  set('<h3>When did the working change?</h3><p>The Mines Service CSV and spreadsheet agree across 35 records and eight fields. These entries cover 1921–2016. A dash means no reported value.</p>'+
   field('Working and row',s.history.map(t=>[t.row,t.row+' · '+t.label+' · '+t.period]),'5')+
   note('Amounts keep the source numbers. The portal does not specify a unit in the quantity column. Mining and leaching entries may refer to the same material.')+
   csv('history','Both editions')+' · '+csv('mines','GSD comparison'))
  draw(k=>{
   const r=s.history.find(t=>t.row===k)
   const rows=s.history.filter(t=>t.label===r.label||(r.gsd_lead==='2'&&t.gsd_lead==='2'))
   return post(r.greek,link(r.url,'Mines Service · row '+k)+' · '+ref(k))+
    rows.map(t=>post(t.label+' · '+t.period,esc(t.company+' · '+t.method)+'<br>Cu % '+esc(t.copper_pct)+' · S % '+esc(t.sulphur_pct)+'<br>Quantity '+esc(t.amount)+' · row '+t.row)).join('')+
    (r.gsd_lead?'GSD name leads · '+r.gsd_lead.split(' ').map(i=>link(u.gsd+'5/'+i,s.mines[+i-1].name)).join(' · '):note('No GSD name link assigned.'))+
    (r.gsd_lead==='2'?'<p>'+jump('phoenix','Read the sequence')+'</p>':'')
  })
 }else if(tab==='facilities'){
  set('<h3>Which USGS labels can we place?</h3><p>21 commodity entries, 16 facilities. All remain unplaced. Search by community and compare the documented products.</p>'+
   field('Facility',s.facilities.map(t=>[t.id,t.id+' · '+t.name]),'CYP0014')+
   note('The two GSD quarry layers share 291 usable positions. At 36 the material wording differs. One point occurs only in the newer layer. Object 286 has no usable coordinates.')+
   csv('facilities','Name tests')+' · '+csv('quarries','293 GSD checks')+' · '+csv('locality','Community leads'))
  draw(k=>{
   const r=s.facilities.find(t=>t.id===k)
   return post(r.name+' · '+r.status,esc(r.products)+'<br>'+esc(r.district)+' · '+r.rows.split(' ').length+' USGS rows')+note(r.note)+
    (r.markers?r.markers.split(' ').map(i=>jump('map/'+i,'DLS '+i)).join(' '):'No topographic symbol linked by this name screen.')+
    (k==='CYP0014'?jump('phoenix','Compare both points and the plan'):'')+
    s.locality.filter(t=>t.id===k).map(t=>post(t.area,link(t.url,'GSD '+t.object+' · '+t.material))).join('')+
    '<p>'+page('cu',6,'USGS · pp. 6–7')+' · '+link(repo+'Yearbook.csv','Facility table')+' · '+ref(k)+'</p>'
  })
 }else if(tab==='phoenix'){
  set('<h3>Two points, three orebodies</h3><p>DLS 6 lies 529.41 m west and slightly south of DLS 7. Both fall inside the same two satellite outlines. Figure 64 places Phoenix west of Phoukasa and Three Hills southeast of it.</p>'+
   tags(['6 · west','7 · east','TW-11920','MV-7223'])+
   jump('map/6','DLS 6')+' · '+jump('map/7','DLS 7')+' · '+page('bgs',116,'Figure 64')+' · '+page('gfz',36,'Compare Fig. 11')+
   note('Phoenix and Phoukasa are plausible leads. The schematic cannot assign the symbols. Neither point inherits the USGS facility or its commodities.')+
   jump('history/5','Mine periods')+' · '+jump('facilities/CYP0014','USGS status')+
   '<h3>What came after the pyrite?</h3><p>Figure 79 shows chalcocite coating fractured pyrite. The authors explicitly describe the substrate as unaltered. The order of the copper sulphides is harder to read.</p>'+
   page('bgs',124,'Figure 79')+' · '+page('bgs',125,'Compare both sentences')+' · '+page('bgs',126,'Figure 82')+
   stages('Phoenix')+csv('growth','All growth evidence'))
 }else if(tab==='salt'){
  set('<h3>Does the printed salinity replay?</h3><p>Tourounjia · quartz wafer T06. Only one of three wafers yielded suitable inclusions. The 12 measurements span two clusters. Individual cluster membership is unknown.</p>'+
   field('Table 15 · inclusion',s.T06.map(t=>[t.inclusion,t.inclusion+' · '+t.Th+' °C']),'4')+
   note('All 11 salinities differ from a direct replay of the rounded temperatures. All fit within rounding of the printed inputs and outputs. No correction applied.')+
   post('Which temperatures count?','All 12 average 208.77 °C. Excluding rows 1 and 4 gives 222.42 °C and reproduces the stated 205–249 °C interval after rounding. The text mentions necking at the low end without identifying each affected row.')+
   post('Ice melting','The 11 last melts average −2.236 °C. The text gives −2.08 °C. The authors caution against interpreting the first observed bubble movement as a precise first melt.')+
   page('bgs',96,'Wafer')+' · '+page('bgs',98,'Authors’ selection')+' · '+csv('T06','All calculations'))
  draw(k=>{
   const r=s.T06[+k-1]
   return tbl([['Freezing °C',r.Tfr||'Blank'],['First movement °C',r.Tfm||'Blank'],['Last ice melt °C',r.Tm||'Blank'],['Homogenization °C',r.Th],['Reported wt% NaCl eq.',r.wt_percent_NaCl_eq||'Blank'],['Replayed wt%',r.replay||'No input'],['At T ± 0.05 °C',r.low?r.low+' to '+r.high:'No input']])+
    post('Table 15 · row '+k,'−1.78T − 0.0442T² − 0.000557T³, using negative last ice melt T in °C. '+link(r.url,'Report and formula')+' · '+ref(k))
  })
 }else if(tab==='troodos'){
  const a=s.troodos,band=t=>t.event+' · '+t.host,bands=[...new Set(a.map(band))]
  set('<h3>Temperatures by host</h3><p>At CY5_1 the six analcime inclusions span 183.5–210.7 °C and three calcite inclusions span 147.3–172.3 °C. Their homogenization temperatures do not date the two minerals.</p>'+
   field('Sample and host',a.map(t=>[t.sample,t.sample+' · '+t.host+' · '+t.Th+' °C']),'CY5_1_4')+
   stages('Troodos')+note('Across four companion datasets, matching sample names alone cannot tie a temperature to an isotope analysis or to a particular vein in Figure 9d.')+
   link(a[0].url,'Quandt et al. · PANGAEA · CC BY 4.0')+' · '+page('quandt',19,'Fig. 9d')+' · '+csv('troodos','78 inclusions')+' · '+csv('labels','Compare labels'))
  draw(k=>{
   const t=a.find(r=>r.sample===k),x=v=>+(18+(v-140)*3.38).toFixed(2)
   const dots=a.map((r,i)=>{
    const y=bands.indexOf(band(r))*44+30+(i%3-1)*5
    return '<circle data-cy="'+r.sample+'" cx="'+x(+r.Th)+'" cy="'+y+'" r="3.6" fill="'+({Quartz:'#9ebeff',Calcite:'#ffc263',Analcime:'#68e4d3'})[r.host]+'"><title>'+esc(r.sample+' · '+r.Th+' °C')+'</title></circle>'
   })
   const chosen=dots.splice(a.indexOf(t),1)[0].replace('r="3.6"','r="5" stroke="white" stroke-width="2"')
   return '<svg class="mdFig" id="cyTh" viewBox="0 0 343 243" role="img" aria-label="Homogenization temperatures in degrees Celsius by event and host">'+
    [140,160,180,200,220].map(v=>'<path d="M'+x(v)+' 16v202" stroke="#284557"/><text x="'+x(v)+'" text-anchor="middle" y="234" fill="white">'+v+'°</text>').join('')+
    bands.map((v,i)=>'<text x="9" y="'+(14+i*44)+'" fill="white">'+esc(v)+'</text>').join('')+dots.join('')+chosen+'</svg>'+
    post(k+' · '+t.Th+' °C',esc(t.host+' · '+t.vein+' · '+t.area)+'<br>'+esc(t.lat+'° N · '+t.lon+'° E · data row '+t.row)+' · '+ref(k))
  })
 }else if(tab==='thermal'){
  set('<h3>Two ophiolites · File 1</h3><p>164 Semail and 32 Troodos entries. The 42 blocks follow worksheet layout. The 37 published rows summarize fluids differently.</p>'+
   field('First worksheet row',s.blocks.map(t=>[t.block,t.block+' · '+(t.sample||t.label||t.host)]),'S97')+
   stages('Semail')+note('Temperatures in °C. N (Semail) and Q (Troodos) keep the workbook’s “Realistic salinity” values. The sheet headings give no units. Empty cells stay empty. Context on the first line of a block is not copied to individual rows. The thermal rows have no established one-to-one link to laser files.')+
   go('oman/thermal','Table 4')+' · '+link(u.zip,'Supplement 4')+' · '+csv('blocks','Comparisons')+' · '+csv('temperatures','Columns A–S'))
  draw(k=>{
   const t=s.blocks.find(r=>r.block===k),cols=k[0]==='S'?['P','M','N','O']:['R','O','Q','P']
   return post(t.sheet+' · '+t.first+'–'+t.last,esc([t.sample,t.host,t.label].filter(Boolean).join(' · '))+' · '+ref(k))+
    (t.compare?post('Compare Table 4 · '+t.compare,esc([t.table_sample,t.table_host,t.table_Th].join(' · '))):'')+
    (t.note?note(t.note):'')+
    tbl(s.temperatures.filter(r=>r.block===k).map(r=>[r.row,[k[0]==='S'?['G origin',r.G]:['H origin',r.H],...cols.map((c,i)=>[c+' '+['Th','ice','salinity','halite'][i],r[c]])].filter(x=>x[1]).map(x=>x.join(' ')).join(' · ')||'See A–S']))
  })
 }else if(tab==='laser'){
  set('<h3>Oman · LR17-BUN-Ta</h3><p>Of four vapour analyses, only V15 has numerical readings for Li, B, Br, Ba and Ca. That is one shared observation for those elements.</p>'+
   field('Acquisition row',s.analyses.map(t=>[t.key,t.key+' · '+t.analysis]),'V15')+
   note('The ratio sheets use Na = 1 despite a µg/g header. Only LVH_Mass gives concentrations here. Flags, blanks and limits stay separate. Values below are rounded for display.')+
   link(u.zip,'Supplement 4')+' · '+csv('analyses','Identifiers')+' · '+csv('laser','1,392 cells'))
  draw(k=>{
   const a=s.analyses.find(t=>t.key===k),readings=s.laser.filter(t=>t.key===k)
   return post(a.group+' · '+a.basis,esc('File '+a.file+' · '+a.sheet+' · row '+a.row+' · '+a.time)+' · '+ref(k))+
    tbl([['Analysis',a.analysis],['Group label',a.subgroup||'—'],['Info',a.info||'—']])+
    tbl(readings.map(t=>[t.cell+' · '+t.isotope,t.status==='Numeric'?num(t.reading):(t.reading||'Blank')+' · '+t.status]))+
    '<h3>Trace the group result</h3>'+readings.map(t=>jump('chem/'+k[0]+t.isotope.replace(/[0-9]/g,''),t.isotope)).join(' ')
  })
 }else if(tab==='chem'){
  set('<h3>From cells to molality</h3><p>46 of 48 workbook results round to the earlier Table 5 transcription, including one conditional exponent reading. The article table still needs an independent recheck.</p>'+
   jump('chem/VNa','Vapour Na')+' · '+jump('chem/EFe','Epidosite Fe')+' · '+jump('chem/BCl','Brine Cl')+
   field('Population and element',s.molal.map(t=>[t.key,t.group+' · '+t.element]),'VNa')+
   note('15 of 24 saved totals differ from sums of the visible cells. The conversion replay uses the workbook totals. Its agreement only checks the downstream arithmetic.')+
   link(u.zip,'Supplement 4')+' · '+csv('molal','48 comparisons')+' · '+csv('totals','Check sums'))
  draw(k=>{
   const t=s.molal.find(r=>r.key===k),rows=s.laser.filter(r=>r.key[0]===k[0]&&r.isotope===t.isotope&&r.status==='Numeric')
   const bad=s.totals.filter(r=>r.file===t.file&&r.agrees==='0')
   return tags([t.numeric+' / '+t.n+' numerical',t.match==='1'?'Agrees at stated precision':'Difference'])+
    post('File '+t.file+' · '+t.sheet,esc(t.start+'–'+t.end+' · '+t.basis)+' · '+ref(k))+
    tbl([[t.summary_cell+' · '+t.method,num(t.summary)],...(t.conversion?[[t.conversion,t.ratio_cell+' → '+t.output_cell],['Salts / water',num(t.total_salts)+' / '+num(t.water)]]:[]),
    ['Final '+t.final_cell+' · mol/kg H₂O',num(t.molal)],['Transcript',t.article]])+
    (t.note?note(t.note):'')+go('oman/'+({B:1,V:2,S:3,E:4})[k[0]],'Table 5 transcript')+
    (bad.length?'<details><summary>Saved and visible totals</summary>'+tbl(bad.map(t=>[t.cell,num(t.total)+' vs '+num(t.visible_sum)]))+'</details>':'')+
    '<h3>Numerical cells</h3>'+(rows.length?rows.map(t=>jump('laser/'+t.key,t.key+' · '+t.cell)).join(' '):jump('laser/'+s.analyses.find(r=>r.key[0]===k[0]).key,'Inspect the first row'))
  })
 }else if(tab==='bukuka'){
  set('<h3>Belukha and Bukuka · 1940</h3>'+stages('Belukha and Bukuka')+
   note('The joint discussion cannot assign the overprint or gas to a specific working. Table 5 names шт. 3 at Bukuka. There is no demonstrated connection to pit 18 or Buk-4.')+
   field('Table 5 · wolframite solids',['1','2'].map(k=>[k,s.wolframite.find(t=>t.column===k).label]),'2')+
   post('Gas released from 362 g quartz','Approximately 30 cm³ of bulk gas. The eight percentages total 99.94%. This pooled measurement cannot specify an individual fluid or a host generation.')+
   tbl(s.bulk.map(t=>[t.component,t.percent+'%']))+
   link(s.bulk[0].url,'Printed page 190')+' · '+csv('bulk','Gas')+' · '+csv('wolframite','Solids')+' · '+go('map/KUK-1','Bukuka'))
  draw(k=>{
   const r=s.wolframite.filter(t=>t.column===k)
   return post('Wolframite · solid assay',esc(r[0].label)+' · '+link(r[0].url,'Table 5')+' · '+ref(k))+
    tbl([...r.map(t=>[t.component,t.printed]),['Printed total',r[0].table_total]])
  })
 }
}
