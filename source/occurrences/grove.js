function groveView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['groups']
 const arg=route
 const u=groveData.urls,cache={}
 function data(k){
  const [fields,values]=groveData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={groups:'Fluid populations',analyses:'Inclusions',cells:'Assays',growth:'Growth order',areas:'54 candidates',hits:'Locality lists',localities:'Binghi',neighbours:'Survey records',grids:'Yankee grids',quarries:'Morocco',sites:'Israel & Nigeria',permits:'Licences'}
 const jump=(k,l,on=false)=>go('grove/'+k,l,on)
 const csv=(k,l)=>link(repo+'Grove-'+k+'.csv',l)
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
  const searchable=rows.length>50
  const search=searchable?'<label class="gvFind">Find a record<input id="gvQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="gvCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="grovePanel"><h3>Quarries · Veins & fluids</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('gvPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="gvRead"></div>'+p(link(repo+'Grove.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('gvPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('gvQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('gvCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('gvPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('gvPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('gvRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('gvRead'),permalink=s=>p(link('#registers/grove/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const multi=(k,ids,f)=>ids?ids.split('|').map(id=>jump(k+'/'+id,f(id))).join(' '):''
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const indexes=new Map()
 function related(k,f,v){
  const h=k+'_'+f
  if(!indexes.has(h)){
   const by=new Map()
   for(const t of data(k)){
    if(!by.has(t[f]))by.set(t[f],[])
    by.get(t[f]).push(t)
   }
   indexes.set(h,by)
  }
  return indexes.get(h).get(v)||[]
 }
 const jumpTo=(k,f,v,label)=>related(k,f,v).map(x=>jump(k+'/'+x.key,label(x))).join(' ')
 const source=(r,label='Open source')=>link(u[r.file]+(r.page?'#page='+r.page:''),label+(r.page?' · p. '+r.page:''))
 const pos=t=>t.lat+'°, '+t.lon+'°'
 const where=t=>t.site?p(globe(t.site)):warn('Off globe · '+t.hold)
 const browse=(intro,label,name,def,render)=>show(intro,label,data(tab),'key',name,def,t=>render(t)+details(t,tab))
 const terms=s=>esc(s?s.split('|').join(', '):'—')
 const get=(k,id)=>related(k,'key',id)[0]

 const au=(page,text)=>pdf('au',page,text)
 const mindat=id=>link('https://www.mindat.org/loc-'+id+'.html','Mindat '+id)
 const local=id=>jump('localities/'+id,'MED '+id)
 const doi=link('https://doi.org/10.3929/ethz-a-002095022','Audétat · ETH 13168, 1999')
 const raw=v=>v==='-'?'—':v.replace('~','≈ ')
 const assays=r=>jump('analyses/'+r.key,r.key+' · '+r.phase)
 const ensemble=t=>data('groups').find(r=>r.ids.split('|').includes(t.key))
 function chart(t,other){
  const cols=[['salt','NaCl eq. · wt%'],['Cu','Copper · ppm'],['Pb','Lead · ppm'],['Sn','Tin · ppm']]
  const peers=[t,...other],many=peers.length===2
  let y=19,g=''
  for(const [k,label] of cols){
   const vals=peers.map(r=>r.ids.split('|').map(id=>get('analyses',id)[k]).filter(x=>x!=='-'&&!x.startsWith('~')).map(Number))
   const max=Math.max(0.01,...vals.flat())
   g+=txt(7,y,label,muted)+txt(110,y,'0',muted)+txt(227,y,max,muted)
   peers.forEach((s,i)=>{
    y+=19
    const col=s.phase==='Vapour'?amber:s.phase==='Brine'?mint:blue
    g+=txt(7,y,s.phase+'  '+vals[i].length+'/'+s.n,col)+line(113,y-4,241,y-4,'#364759')
    for(const a of vals[i])g+=dot(113+128*a/max,y-4,col,2.5)
    if(s[k]){const x=113+128*Number(s[k])/max;g+=line(x,y-10,x,y+2,'#fff')}
    g+=txt(263,y,s[k]?String(+s[k]):'—',col)
   })
   y+=25
  }
  return svg('Reported values and medians for '+t.sample+' '+t.trail,y-10,g)+p('Dots show individual values. White tick and right column show the median. Counts give usable values over all entries. Each row starts at zero. '+(many?'Both phases use the same scale for each element.':''))
 }
 const groups=t=>{
  const other=data('groups').filter(v=>v.key!==t.key&&v.sample===t.sample&&v.trail===t.trail&&v.event===t.event)
  const siblings=[t,...other]
  return title(t.sample+' · '+t.trail)+p(esc(t.event))+chart(t,other)+
   siblings.map(r=>p(esc(r.phase)+' '+multi('analyses',r.ids,x=>x))).join('')+
   (other.length?warn('Same trail, different phases. These columns do not establish another pulse or pair individual inclusions.'):p('Only this phase is tabulated here for this marker.'))+
   (t.trail.includes('26')?p('Three uses of 26. '+jump('groups/122','Trail 26')+' in Yank 20C, '+jump('groups/148','piece 26')+' in Yank 21 and '+au(85,'stage 26 in Fig. 49')+' use different numbering.'): '')+
   p(jump('groups/125','Compare trail 26')+' '+jump('groups/112','Trail 39')+' '+jump('growth/Y2','Growth zones')+' '+jump('areas/L46','Test a locality list'))+
   p(doi+' · '+au(get('analyses',t.key).register,'Column key')+' · '+au(85,'Na calibration'))+
   warn('Dashes and approximate values stay out of the medians. Several numbers can coincide. NaCl equivalent is apparent salinity. No recipe is inferred.')
 }
 if(tab==='groups')browse(p('Can a single growth trail hold two different fluids? Compare brine and vapour in quartz from the Yankee Lode study.'),'Sample and setting',t=>t.sample+' · '+t.trail+' · '+t.phase+' · '+t.key,'125',groups)
 if(tab==='analyses')browse(p('61 entries from the fluid inclusion appendix. Trail numbers do not give the order of growth.'),'Analysis',t=>t.key+' · '+t.sample+' · '+t.trail+' · '+t.phase,'125',t=>
  title(t.sample+' · '+t.trail+' · '+t.phase)+p(esc(t.event))+
  table([['Analysis',t.key],['F',t.F],['Th total · °C',raw(t.Th_C)],['NaCl eq. · wt%',raw(t.salt)],['Based on',t.basis],['Boiling mark',t.boiling||'Unmarked']])+
  (t.sample==='Yank 17'?warn('Separate embayment series. Salinity is approximate. The source leaves Th unknown.'):p('See '+au(82,'p. 73')+' for the two quartz crystals and microthermometry.'))+
  p('Open an element to check its isotope row. A dash carries no numerical value.')+
  p(jumpTo('cells','analysis',t.key,r=>r.analyte+' '+(r.value?r.value+' '+r.unit:'—')))+
  p(jump('groups/'+ensemble(t).key,'See population')+' '+jump('grids','Working check'))+
  p(esc(t.locator)+' · '+source(t)+' · '+au(t.register,'Find sample ID')))
 if(tab==='cells')browse(p('Twelve selected elements. The appendix contains additional analytes.'),'Element and analysis',t=>t.key+' · '+t.sample+' · '+(t.value?t.value+' '+t.unit:'—'),'122-Cu',t=>{
  const a=get('analyses',t.analysis)
  return title(t.sample+' · '+a.trail+' · '+a.phase)+
   table([['Row',t.analyte+' '+t.mass],['Value',t.value?t.value+' '+t.unit:'Dash'],['Method',t.qualifier],['Position',t.locator]])+
   p('The author calculated Na using apparent salinity and major cations. Absolute concentrations depend on that calibration.')+
   p(au(83,'LA-ICP-MS')+' · '+au(85,'Calibration')+' · '+au(t.page,'Table')+' · '+au(t.register,'Key'))+
   p(assays(a)+' '+jump('groups/'+ensemble(a).key,'Compare phases'))
 })
 if(tab==='growth')browse(p('Compare growth markers in quartz with the rock contacts at Cabanas. Each observation has its own scope.'),'Observation',t=>t.key+' · '+t.older,'Y2',t=>
  title(t.place)+table([['Earlier',t.older],['Observation',t.relation],['Later',t.later]])+
  warn(t.limit)+p(esc(t.locator)+' · '+source(t))+
  (t.key.startsWith('Y')?p(jump('groups/'+({Y5:148,Y6:153,Y7:163,Y8:165}[t.key]||122),'Inclusions')+' '+jump('grids','Working check')+' '+jump('areas/L46','Compare Cabanas')):
  p(jump('hits/L46-32126','Cabanas list')+' '+jump('growth/'+(t.key==='C1'?'C2':'C1'),'Other observation'))))
 if(tab==='areas')browse(p('Which lists could collapse more than one growth zone into a single assemblage? The test uses exact names in the MED locality field.'),'Candidate area',t=>t.key+' · '+t.place+' · '+t.target,'L46',t=>
  title(t.place+' · '+t.target)+table([['All entries',t.total],['MED tested',t.med],['Quartz + cassiterite',t.base],['Both + ilmenite',t.ilmenite],['All three + muscovite',t.quartet],['Distinct full lists with all four',t.families]])+
  (t.med==='0'?warn('No MED records here. This comparison is unavailable.'):p(multi('hits',t.ids,x=>{const r=get('hits',x);return (r.quartet==='1'?'◆ ':'')+r.name.split(',')[0]})))+
  p('◆ marks all four. Seven distinct localities across 54 areas share those names. Four are placer records with identical lists. The four names alone give no growth order.')+
  p(esc(t.test))+p(jump('areas/L04','Placer check')+' '+jump('growth/C2','Cabanas')+' '+jump('localities/105496','Binghi')+' '+go('rift/windows/'+t.key,'Sulphide test'))+
  p('<a href="#mineral-layers/overprint/'+esc(t.key)+'">Return to Mineral Layers · '+esc(t.key)+'</a> · '+csv('flags','All MED checks')))
 if(tab==='hits')browse(p('All 68 area memberships with quartz and cassiterite. Localities can recur.'),'Locality',t=>t.key+' · '+t.name,'L46-32126',t=>{
  const twins=data('hits').filter(r=>r.family===t.family&&r.key!==t.key)
  return title(t.name)+table([['MED row',t.row],['Full list size',t.n],['Screened names',t.terms.replaceAll('|',', ')],[t.target,t.evidence],['Original comparison list',t.strict.replaceAll('|',', ')]])+
   (twins.length?p('Same full list '+twins.map(r=>jump('hits/'+r.key,r.key)).join(' ')):'')+
   (t.window==='L46'?p(jump('growth/C1','Cabanas veins')+' '+jump('growth/C2','Albitization')+' '+jump('hits/'+(t.code==='32126'?'L46-230850':'L46-32126'),'Other Portuguese record')):'')+
   warn('A missing name is not evidence of absence. Schorl is kept separate from the broader tourmaline label.')+
   p(mindat(t.code)+' · '+jump('areas/'+t.window,t.window)+(t.window==='L45'?local(t.code):''))
 })

 const getPine=k=>['18813','242920','242918','242921','242922'].includes(k)?p(go('pine/labels/'+k,'Compare Report 42 and the two Pine labels')):''
 if(tab==='localities')browse(p('101 Binghi locality records. Open every Geological Survey of NSW occurrence within 100 metres, including sites without mine markers.'),'Locality',t=>t.key+' · '+t.name,'105496',t=>
  title(t.name)+p('MED row '+esc(t.row)+' · '+esc(pos(t))+' · '+mindat(t.key))+
  (t.ids?p(multi('neighbours',t.ids,x=>{const s=get('neighbours',x);return s.label+' · '+s.distance_m+' m'})):warn('No occurrence inside this search radius.'))+
  (['105496','242934','105497'].includes(t.key)?
   p('The Bailiff records are 11.1 m apart. One records copper, the other a closed tin mine. Both state 50 m accuracy. '+local('105496')+' '+local('242934')+' '+local('105497'))+p(go('rift/section/'+(t.key==='105497'?t.key:'105496'),'What underlies the covellite?')):'')+
  (getPine(t.key))+warn('21 of 101 have multiple neighbours. Distance alone cannot identify a working.')+p(jump('areas/L45','Binghi lists')+' '+jump('grids','Compare grids')))
 if(tab==='neighbours')browse(p('Occurrence records and mine records have different coverage. Distances use the published coordinates.'),'Survey occurrence',t=>t.key+' · '+t.label,'105496-162123',t=>
  title(t.label+' · '+t.occ)+p(esc(t.name))+
  table([['Offset',t.distance_m+' m'],['Stated accuracy',t.accuracy],['Survey point',pos(t)],['Method',t.method],['Source',t.source],['Commodity',t.commodity],['Mine status',t.status||'No linked status'],['Occurrence row',t.ordinal]])+
  p((t.site?globe(t.site):'No mapped mine for this ID')+' '+local(t.code))+
  p(link(t.url,'Geological Survey of NSW')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')))
 if(tab==='grids')browse(p('Audétat uses the singular Yankee Lode for the Kathida Mine. Try GR 351.5 E / 6759.9 N as kilometres in four zone 56 grids.'),'Trial and occurrence',t=>'EPSG '+t.epsg+' · '+t.label,'20256-156412',t=>
  title(t.label)+table([['Trial',t.epsg],['Grid point',pos(t)],['Survey ID',t.occ],['Separation',t.distance_m+' m'],['Survey accuracy',t.accuracy]])+
  p('Closest occurrence within 750 m for each interpretation')+
  p(['20256','20356','28356','32756'].map(k=>{const r=related('grids','epsg',k)[0];return jump('grids/'+r.key,k+' · '+r.label+' · '+r.distance_m+' m')}).join(' '))+
  warn('Changing the assumed datum changes which lode is nearest. The sample list ends at Yank 17. No assignment of Yank 20 or 21 to either survey point.')+
  p(au(81,'Mine definition')+' · '+au(171,'Sample register')+' · '+au(176,'Thin sections'))+
  p(link(t.url,'GSNSW · '+t.occ)+' '+(t.site?globe(t.site):'')+' '+jump('groups','Inclusions')))
 const credit=()=>p(link(u['adm.json'],'geoBoundaries · 2017')+' · '+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL 1.0'))
 if(tab==='quarries')browse(p('Morocco · 1,885 historical entries. The globe shows 1,152 after grid and boundary checks. The other 733 stay here for review.'),'Commune or inventory number',t=>t.key+' · '+t.commune+' · '+(t.site?t.material:'Held'),'MCQ-520',t=>
  title(t.commune+' · '+t.province)+p(esc(t.region)+' · '+esc(t.status))+
  table([['Material',t.material_code+' · '+t.material],['PDF · entry',t.page+' · '+t.entry],['Coordinate cell',t.raw],['Layout extraction',t.layout],['Interpretation',t.method],['Span · m',t.span_m],['Inferred EPSG',t.epsg],['Screened point',t.lon?pos(t):''],['Province match',t.province_id]])+
  where(t)+(t.shared?p('Same position '+multi('quarries',t.shared,x=>x)):'')+
  warn('The inventory omits the grid datum. Locations are provisional. Entries may share coordinates. Au means other material, Ag means clay. Ca is unresolved.')+
  p(pdf('mar',t.page,'Original row')+' · '+pdf('mar',1,'Codes')+(t.other?' · '+pdf('mar3',t.other.split('-')[0],'Matching mirror row'):'')+' · '+csv('trials','All grid trials'))+credit())
 if(tab==='sites')browse(p('Keep licence references and project areas separate from proven excavation locations.'),'Site',t=>t.key+' · '+t.name,'HIL-4',t=>
  title(t.name+' · '+t.country)+table([['Status',t.status],['Material',t.material],['Original',t.raw],['Location',pos(t)],['Basis',t.method],['File',t.dates]])+
  p(esc(t.note))+where(t)+p(esc(t.locator)+' · '+source(t))+
  (t.key.startsWith('HIL')?p(jumpTo('permits','site',t.key,r=>r.key)):p(pdf('akwa',35,'Previous operators')+' · '+pdf('akwa',58,'Rock type'))))
 if(tab==='permits')browse(p('Israeli quarry licences · read the dated permissions separately.'),'Licence',t=>t.key+' · '+t.name,'699-3010',t=>
  title(t.key)+table([['Name',t.name],['Material',t.material],['Grid',t.raw],['From',t.from_date],['Until',t.until]])+
  p('An authorised interval does not demonstrate production throughout it.')+p(source(t)+' '+jump('sites/'+t.site,'Compare file')))
}
