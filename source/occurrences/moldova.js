// Expert-Grup marks localities. Survey corners and inclusion evidence stay separate.
function moldovaCard(id){
 id=String(id)
 if(!id.startsWith('MDQ-')&&!['NEU-291','NEU-292'].includes(id))return ''
 const jump=(r,l)=>'<button type="button" class="mineAction" data-sh="moldova/'+r+'">'+esc(l)+' ↗</button>'
 if(!id.startsWith('MDQ-'))return '<section class="pyr irCard"><b>Possible regional correspondence</b>'+jump('links','Check the USGS evidence')+'</section>'
 const k=id.slice(4),t=moldovaStudy.points.find(r=>r[0]===k)
 if(!t)return ''
 return '<section class="pyr irCard"><b>Expert-Grup · locality marker</b><p>Coordinates refer to the mapped locality. Check the section name and direction before using the position.</p>'+
  jump('cards/'+k,'See section records ('+t[5].length+')')+jump('map/'+k,'Compare nearby labels')+
  (['324','325'].includes(k)?jump('plan','Check the Slobodca plan'):'')+
  (['188','122','289','298'].includes(k)?jump('links','Compare yearbook entries'):'')+'</section>'
}
function moldovaView(focus,{go,repo,pick}){
 const s=moldovaStudy,pts=s.points,by=new Map(pts.map(t=>[t[0],t]))
 const [tab='map',arg='']=focus?focus.split('/'):['map']
 const jump=(k,t,on=false)=>go('moldova/'+k,t,on),csv=(k,l)=>link(repo+'Moldova-'+k+'.csv',l)
 const ref=(k,l)=>link('#registers/moldova/'+k,l)
 const header='<section id="moldovaPanel"><h3>Moldova · from village to quarry</h3><nav class="irTabs">'+
  Object.entries({map:'National map',cards:'Section cards',links:'USGS names',plan:'Slobodca plan',cave:'Gypsum textures',water:'Cave waters',salt:'Halite chemistry',units:'Unit check',bukuka:'Bukuka copies'}).map(([k,l])=>jump(k,l,tab===k)).join('')+'</nav>'
 const set=body=>{$('shBody').innerHTML=header+body+'</section>'}
 const note=t=>'<p class="irWarn">'+esc(t)+'</p>',post=(t,b)=>'<article><b>'+esc(t)+'</b><p>'+b+'</p></article>'
 const table=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const names=pts.map(t=>[t[0],t[0]+' · '+t[1]])
 const field=(l,items,v)=>'<div class="irSelect">'+pick('mdSelect',l,items,items.some(r=>r[0]===arg)?arg:v)+'</div><div id="mdResult"></div>'
 const draw=fn=>{
  const item=$('mdSelect')
  item.onchange=()=>$('mdResult').innerHTML=fn(item.value)
  $('mdResult').onclick=e=>{const p=e.target.closest('[data-md]');if(p){item.value=p.dataset.md;item.onchange()}}
  item.onchange()
 }
 const route=(k,l)=>jump('cards/'+k,l||'Card '+k)
 const page=(u,n,l)=>link(u+'#page='+n,l||'PDF '+n)
 const valid=t=>t[4]==='Locality reference'
 const decision=t=>valid(t)?go('map/MDQ-'+t[0],'Show locality on globe'):note(t[4]+' · separate from the mine count.')
 if(tab==='map'){
  const xy=(x,y)=>[+(14+(x-26.58)*80).toFixed(1),+(15+(48.54-y)*108).toFixed(1)]
  const path=s.outline.map(g=>'M'+g.map(pair=>xy(...pair).join(',')).join('L')+'Z').join('')
  const points=[...pts].sort((a,b)=>valid(a)-valid(b)).map(t=>{
   const [x,y]=xy(t[2],t[3])
   return '<circle data-md="'+t[0]+'" cx="'+x+'" cy="'+y+'" r="2.15" fill="'+(valid(t)?'#5ce2c2':t[4]==='Outside working selection'?'#809cad':'#ffc365')+'"><title>'+esc(t[0]+' · '+t[1])+'</title></circle>'
  }).join('')
  set('<h3>What does each dot represent?</h3><p>Expert-Grup lists 811 material entries under 711 IDs at 530 coordinate pairs. Of 157 IDs with some reported operation, 154 enter the globe at 128 different positions. Three location checks remain open.</p>'+
   field('ID · locality and district',names,'324')+
   '<small>Mint · working reference &nbsp; Gold · position held &nbsp; Grey · other entry<br>Shared markers overlap. Use the menu to reach each ID.</small>'+
   '<p>'+route(200,'Criva border')+' · '+route(284,'Mereni')+' · '+route(714,'Valea Perjei')+' · '+route(120,'Mixed use at Druța')+'</p>'+
   note('A marker can represent a village serving several workings. A flag describes the historical publication. It does not establish a current offence.')+
   link('https://www.resurseminerale.md/ro/resources-map','Expert-Grup · Resursele minerale')+' · '+csv('map','All map rows')+' · '+csv('charts','Totals')+' · '+csv('sources','Sources and hashes'))
  draw(k=>{
   const t=by.get(k),[x,y]=xy(t[2],t[3]),same=pts.filter(r=>r!==t&&r[2]===t[2]&&r[3]===t[3])
   return '<svg id="mdCountry" class="mdFig" viewBox="0 0 339 371" aria-label="Locality references in Moldova, north up" role="img"><path d="'+path+'" fill="#12394b" stroke="#45738a"/>'+points+
    '<circle cx="'+x+'" cy="'+y+'" r="6.5" fill="none" stroke="white" stroke-width="1.6" pointer-events="none"/><path d="M20 340v5h49v-5" stroke="white"/><text x="20" y="361" fill="white">≈ 50 km</text><text x="303" y="24" fill="white">N ↑</text></svg>'+
    post(t[1],esc(t[3]+'° N · '+t[2]+'° E')+'<br>'+route(k,'Inspect '+t[5].length+(t[5].length===1?' entry':' entries'))+' · '+link(t[6],'Original')+
     (same.length?'<br>Same position · '+same.map(v=>route(v[0],v[0])).join(' · '):''))+decision(t)
  })
 }else if(tab==='cards'){
  set('<h3>Which section was worked?</h3><p>Read each offset from its named reference. Reserve amounts use the original date and unit. They do not measure output.</p>'+
   field('Expert-Grup detail ID',names,'120')+
   '<p>mii m3 · thousand cubic metres &nbsp; mii tone · thousand tonnes &nbsp; mln m3 · million cubic metres</p>'+
   note('Status comes from the source snapshot. Flagged entries remain historical leads only. Name matches are settlement checks.')+
   csv('entries','Section rows')+' · '+csv('reserves','Reserve cells')+' · '+csv('controls','GeoNames comparisons')+' · '+link('https://www.geonames.org/','GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0'))
  draw(k=>{
   const t=by.get(k),c=s.controls.filter(a=>a.id===k)
   return post(t[1],jump('map/'+k,'National map')+' · '+link(t[6],'Expert-Grup '+k)+' · '+ref('cards/'+k,'Direct link'))+decision(t)+
    (k==='200'?note('The map point falls in Romania under the global country outline. The form locates the quarry relative to Mămăliga station. No relocation applied.')+jump('cave','Criva and the cave'):c.length?note('The nearest namesake and the one in the printed district differ. No point moved.'):'')+
    c.map(a=>post(a.settlement+' · '+a.region,esc(a.km)+' km to settlement · '+link(a.url,'GeoNames '+a.geonames))).join('')+
    (['324','325'].includes(k)?jump('plan','Compare the Slobodca perimeter'):'')+
    t[5].map(([name,direction,state,use,ore,company,lines,res],j)=>post((k==='447'?'Map':('Section '+(j+1)))+' · '+name,
     esc(state)+'<br>'+esc(direction||'No offset in the section')+'<br>'+esc(ore+' · '+use)+(company?'<br>'+esc(company):'')+
     res.map(([date,value,unit])=>'<br>'+esc(date+' · '+value+' '+unit)).join('')+
     '<br><small>Matching map rows · '+esc(lines)+'</small>')).join('')
  })
 }else if(tab==='links'){
  const tr=t=>[+(12+(t.east-239450)*.08).toFixed(2),+(12+(295450-t.north)*.08).toFixed(2)]
  const [x,y]=tr(s.ciorna),f=s.filings
  const trace='<svg id="mdRezina" class="mdFig" viewBox="0 0 340 337" role="img" aria-label="Rezina II listed perimeter with Ciorna marker to the east"><polygon points="'+
    s.rezina.map(t=>tr(t).join(',')).join(' ')+'" stroke="#70efca" stroke-width="1.6" fill="#145247"/>'+
    s.rezina.map(t=>{const [e,n]=tr(t);return '<circle cx="'+e+'" cy="'+n+'" r="3" fill="#70efca"><title>Vertex '+t.vertex+'</title></circle>'}).join('')+
    '<circle cx="'+x+'" cy="'+y+'" r="6" fill="#ffc16e"/><text x="'+(x-7)+'" y="'+(y+19)+'" text-anchor="end" fill="#ffc16e">Ciorna</text>'+
    '<path d="M14 307v5h80v-5" stroke="white" fill="none"/><text x="14" y="329" fill="white">1 km</text><text x="288" y="27" fill="white">N ↑</text></svg>'
  set('<h3>Four unplaced USGS facilities</h3><p>Seven commodity rows refer to four facilities. Operators and products help test identity. A locality marker cannot assign a working coordinate. '+page(f.myb,5,'USGS · 2024 table')+'</p>'+
   post('MDA0003 · Criva',route(200,'Knauf-Gips · gypsum')+' agrees on name, operator and material. The border conflict remains. '+go('map/NEU-292','Kirovskoye deposit')+' is an older regional lead.')+
   post('MDA0006 · Cosăuți',route(188,'Cosăuți')+' lists granite and aggregate. '+route(122,'Egoreni')+' shares the operator and location marker. Check the offset before joining. '+go('map/NEU-291','Kosoutskoye deposit'))+
   post('MDA0007 · Ciorna',route(298,'Card 298')+' pairs Ciorna with Rezina II, Lafarge and all three commodities (clay, limestone, sand and gravel). '+page(f.rezina,1,'The 2025 decision')+' names Lafarge. '+page(f.holcim,12,'The 2026 filing')+' identifies Holcim as its successor.')+
   trace+'<small>Listed points in order · MOLDREF99, north up. Gold marks the village reference.</small>'+
   table(s.scope.map(r=>[r.label,r.value+' '+r.unit]))+
   note('The 21 points enclose a different area from either printed figure. Four exclusions explain the change from 548 to 331.95 ha. The traced outline cannot establish an excavation limit.')+
   page(f.holcim,91,'Points 1–21 · pp. 91–92')+' · '+csv('rezina','Vertices')+' · '+csv('scope','Area tests')+
   post('MDA0008 · Bogdănești',route(289,'Prodănești')+' agrees on operator, bentonite and Florești district. The village name differs. '+route(18,'Bogdănești in Briceni')+' describes another district and material. '+page(f.agrm,1,'AGRM, 2015')+' places the deposit 1 km west of Prodănești. The '+page(f.agrm,2,'2014 balance')+' lists 279.5 thousand tonnes of bentonite. The 2019 card lists 559 thousand tonnes. The reason for the difference is unknown.')+
   link(repo+'Yearbook.csv','USGS · filter MDA0003, 6, 7 and 8')+' · '+csv('entries','Section evidence'))
 }else if(tab==='plan'){
  const xy=(e,n)=>[+(85+(e-231390)*.30).toFixed(1),+(15+(246900-n)*.30).toFixed(1)]
  const path=s.plan.map(r=>xy(r.y,r.x).join(',')).join(' ')
  set('<h3>Where does Slobodca end?</h3><p>The November 2025 plan outlines the proposed sector. Its 16 corners give 22.98 ha against a printed 23.0 ha. Map reference 324 lies 1.37 km beyond it.</p>'+
   field('Compare with the survey',s.plan.map(t=>[t.vertex,'Corner '+t.vertex+' · nearest '+t.nearest_label]),'10')+
   '<small>Mint · plan &nbsp; Blue · 1972 table &nbsp; Gold · 2025 table<br>North up · MOLDREF99. The village marker lies beyond this frame.</small>'+
   note('The 1972 table labels columns Y X. The 2025 table uses X Y for the same repeated control points. The first number behaves as northing here. Heights can differ even at identical positions.')+
   route(324,'PIETRIȘCOM · Slobodca')+' · '+route(325,'Separate Slobodca II')+' · '+csv('plan','Corners')+' · '+csv('survey','Survey points')+' · '+csv('orhei','Axis tests'))
  draw(k=>{
   const t=s.plan[+k-1],q=s.survey.find(a=>a.page===t.nearest_page&&a.row===t.nearest_row)
   const [x,y]=xy(t.y,t.x),[x1,y1]=xy(q.y,q.x)
   return '<svg id="mdPlan" class="mdFig" viewBox="0 0 330 354" aria-label="Slobodca sector and nearest survey point" role="img"><polygon points="'+path+'" stroke="#70efca" stroke-width="1.6" fill="#145247"/>'+
    s.survey.map(a=>{const [u,v]=xy(a.y,a.x);return '<circle cx="'+u+'" cy="'+v+'" r="2.55" fill="'+(a.page==='18'?'#7ebfff':'#ffc16e')+'"/>'}).join('')+
    s.plan.map(a=>{const [u,v]=xy(a.y,a.x);return '<circle cx="'+u+'" cy="'+v+'" r="6" fill="transparent" stroke="#82dac8" data-md="'+a.vertex+'"/>'}).join('')+
    '<path d="M'+x+' '+y+'L'+x1+' '+y1+'" stroke="white"/><circle cx="'+x+'" cy="'+y+'" r="9" fill="none" stroke="white" stroke-width="2"/>'+
    '<path d="M18 324v5h60v-5" stroke="white"/><text x="18" y="346" fill="white">200 m</text><text x="286" y="25" fill="white">N ↑</text></svg>'+
    post('Corner '+k+' · '+t.nearest_label,esc(t.metres)+' m apart · '+link(t.url,'Fig. 6.1.2')+' · '+link(q.url,'Row '+q.row))+
    table([['Plan N, E (m)',t.x+', '+t.y],['Survey N, E (m)',q.x+', '+q.y],['Plan height',t.height+' m'],['Table height',t.other_height+' m'],['Latitude',t.lat],['Longitude',t.lon]])+
    ref('plan/'+k,'Link to corner')
  })
 }else if(tab==='cave'){
  set('<h3>What came after the gypsum?</h3>'+
   post('1 · Gypsum in calcite','Andrejczuk describes microscopic, tabular gypsum crystals scattered through fine calcite. The author interprets the gypsum as a recrystallization product. '+page(s.cave,57,'PDF 57 · Fig. 3.13 and text'))+
   post('2 · Dissolution and replacement','The gypsum crystals show later dissolution and replacement by calcite grains. That texture gives a local order. It cannot date the event or place all calcite after all gypsum.')+
   post('3 · Separate comparison specimen','The second specimen came from a fresh face at Mămăliga, several kilometres west. Keep it separate from the water-exposed cave specimen. '+page(s.cave,58))+
   note('The 2007 book gives a cave reference and describes a transboundary system. Neither the cave coordinate nor the village marker locates a specific working or sample.')+
   route(200,'Criva · gypsum card')+' · '+jump('water','Measure the later water')+' · '+page(s.cave,21,'Cave location'))
 }else if(tab==='water'){
  set('<h3>Water in and around Zolushka cave</h3><p>Compare the printed means with their reported limits. These waters circulated through the cave system. The data cannot reconstruct a gypsum growth fluid.</p>'+
   field('Component · 2007 study',s.waters.filter(t=>t.group==='Cave lakes').map(t=>[t.component,t.component+' · Table '+t.table]),'Ni')+
   note('Tables 6.4 and 6.5 count 12 and 3 slope-spring samples respectively. Treat a dash as unquantified. No common denominator is assumed for differently labelled units.')+
   csv('waters','All 81 summaries')+' · '+jump('cave','Read the texture')+' · '+jump('salt','Compare trapped brines'))
  draw(k=>{
   const rows=s.waters.filter(r=>r.component===k)
   return rows.map(t=>post(t.group+' · n = '+t.n,esc(t.component+' · '+t.unit)+'<br>Mean '+esc(t.mean)+' · limits '+esc(t.limits)+
    (t.check.startsWith('Outside')?'<br><strong>Outside printed limits</strong>':'')+'<br>'+link(t.url,'Table '+t.table+' · column '+t.column))).join('')+
    (k==='Ni'?note('The quarry-spring mean is below the reported minimum. Both values remain as printed.'):'')+ref('water/'+k,'Link to component')
  })
 }else if(tab==='salt'){
  set('<h3>What was trapped in halite?</h3><p>Zimmermann (2000), Table 5, compiles 59 regional rows. Select a printed analysis. The regional halite analyses do not measure the Moldovan quarries.</p>'+
   field('Source block · formation and sample',s.ions.map(t=>[t.key,t.key+' · '+t.site+' · '+t.sample]),'GV01')+
   note('A blank is unreported. A printed zero may reflect a detection limit. The six EDS-SEM balances use the reported values. No missing ions have been inferred.')+
   csv('salt','Table 5 readings')+' · '+jump('units','Check the unit conversion'))
  draw(k=>{
   const r=s.ions.find(t=>t.key===k)
   const ions=['Na','K','Mg','Ca','Cl','SO4']
   return post(r.site+' · '+r.sample,esc(r.method+' · '+r.units)+'<br>'+link(r.url,'PDF '+r.pdf+' · '+r.block+' row '+r.row))+
    table(ions.map(i=>[i,r[i]||'Unreported']))+
    (r.CB?post('Charge balance',esc('Printed '+r.CB+'% · replay '+r.replay+'%')+'<br>200 × (positive − negative) / (positive + negative), using charge equivalents.'):'')+
    post('Relative ion proportions','Mg · K/2 · sulfate<br>'+esc([r.JMg,r.JK,r.JSO4].join(' · '))+'<br>Largest difference on replay · '+r.max_J_difference+' percentage points')+
    (r.site==='Zbudza'?jump('units/'+k,'Compare this source pair'):'')+' '+ref('salt/'+k,'Link to analysis')
  })
 }else if(tab==='units'){
  set('<h3>Does the conversion reproduce Zbudza?</h3><p>Two compilations repeat 18 sample groups. One uses g/L of solution and the other mmol/kg of water. The Table 5 note gives a factor of 1.325. Applying it directly overshoots all 54 values.</p>'+
   field('Paired rows · Zbudza',s.ions.filter(t=>t.site==='Zbudza').map(t=>[t.key,t.key+' · '+t.sample]),'GK07')+
   note('53 values imply a multiplier within 0.001 of 1.325 / 1.20. That ratio is a numerical fit. No sample density or undocumented calculation is assumed.')+
   csv('conversion','All 54 comparisons')+' · '+jump('salt','View all 59 rows'))
  draw(k=>{
   const a=s.conversion.filter(t=>t.key===k),r=a[0]
   return post('Sample '+r.sample+' · '+r.depth+' m',link(r.url,'2004 table 1 · row '+r.row_2004)+' · '+link(s.ions.find(v=>v.key===k).url,'2000 table 5 · '+k))+
    a.map(t=>post(t.ion+' · '+t.g_L+' g/L',esc('Printed '+t.mmol_kg+' mmol/kg H₂O')+'<br>Literal × 1.325 · '+t.literal_1325+'<br>Implied multiplier · '+t.implied_L_kg.toFixed(5))).join('')+
    (k==='GK07'?post('Potassium trial · keep Mg and sulfate fixed','With the fitted multiplier, compare K in mmol/kg of water and the three relative percentages in the 2004 order (K/2, Mg, sulfate).')+
     table([['Reported across both tables','121.4 · 7.9 / 79.4 / 12.8'],['4.4 g/L as printed','124.3 · 8.0 / 79.2 / 12.8'],['4.3 g/L trial','121.4 · 7.9 / 79.4 / 12.8']])+note('A trial of 4.3 g/L fits both the earlier potassium result and the later relative proportions. No lab sheet here establishes a correction.'):'')+
    jump('salt/'+k,'Open the earlier row')+' · '+ref('units/'+k,'Link to trial')
  })
 }else if(tab==='bukuka'){
  set('<h3>Does another copy name pit 18?</h3>'+
   post('Redina et al. · 2019','The journal and geoscience repository PDFs match byte for byte. Their file hash differs from the earlier archive copy. All 13 pages match its extracted text and rendered greyscale pixels.')+
   post('Buk-4 · quartz vein','The paper names bismuthinite, pyrite and wolframite. It gives no pit number. The 1964 pit 18 observation concerns a stockwork, and this association also occurs elsewhere. '+page(s.buk,5,'Read the sample list'))+
   note('Three copies preserve one account. A numbered field label or sample register would change this assessment.')+
   csv('bukuka','Page comparisons')+' · '+link(repo+'Bukuka-trace.csv','Historical evidence')+' · '+go('map/KUK-1','Open Bukuka'))
 }
}
