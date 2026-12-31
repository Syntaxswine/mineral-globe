function riftView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['section']
 const arg=route
 const u=riftData.urls,cache={}
 function data(k){
  const [fields,values]=riftData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={section:'Two lodes',windows:'54 candidates',hits:'Mineral lists',pairs:'Compare',growth:'Growth evidence',thermal:'Inclusions',endpoints:'Salinity check',extracts:'Quartz extracts',cells:'Assays',isotopes:'Water isotopes',sulphur:'Sulphur',leads:'Quarry codes',labels:'Map labels',kannur:'Kannur',harbour:'Hong Kong',belt:'Eritrea',salt:'Cabo Verde',vertices:'Boundary',links:'Yearbook'}
 const jump=(k,l,on=false)=>go('rift/'+k,l,on)
 const csv=(k,l)=>link(repo+'Rift-'+k+'.csv',l)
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
  const search=searchable?'<label class="rfFind">Find a record<input id="rfQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="rfCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="riftPanel"><h3>Mines · Tracing overprints</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('rfPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="rfRead"></div>'+p(link(repo+'Rift.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('rfPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('rfQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('rfCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('rfPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('rfPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('rfRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('rfRead'),permalink=s=>p(link('#registers/rift/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+(tab==='section'?p(go('grove/localities/'+r.key,'Compare nearby survey records')):tab==='windows'?p(go('grove/areas/'+r.key,'Compare Yankee growth markers')):'')+permalink('')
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
 const cite=t=>p(esc(t.locator)+' · '+source(t,t.file==='binghi'?'NSW survey ↗':'Read source'))
 const reading=(k,v)=>jumpTo(k,'sample',v,q=>q.analyte||q.mineral||q.kind)
 const book=k=>go('ghat/'+k,'Open quarry evidence')
 const label=t=>t.key+' · '+t.name
 const cu=t=>({covellite:'Covellite only',chalcocite:'Chalcocite only',both:'Both listed',neither:'Neither listed'})[t.marker]
 const geo=r=>r.code?jumpTo('hits','code',r.code,h=>h.window+' · '+h.code):''
 if(tab==='section')browse(p('Silent Grove, Australia · Two mineral lists share ten names. The 1966 survey describes a different surface beneath the covellite at each lode.'),'Inspect a working',t=>t.name,'105496',t=>{
  const chart=data(tab).map((r,i)=>{
   const y=i*69+9,c=r.key===t.key?mint:muted
   return '<rect x="3" y="'+y+'" width="334" height="62" rx="6" fill="#102533" stroke="'+c+'"/>'+txt(14,y+19,r.name,c)+txt(14,y+46,r.precursor)+line(109,y+43,220,y+43,c,1)+txt(115,y+36,r.relation,c)+txt(213,y+46,'›',c)+txt(235,y+46,r.product,amber)
  }).join('')
  return svg('Bailiff has covellite on galena. Copper Lode has partly altered chalcopyrite.',152,chart)+
   title(t.name)+p(esc(get('growth',t.refs.split('|')[0]).basis))+p(multi('growth',t.refs,id=>get('growth',id).first))+
   table([['Atlas positions',t.gap_m+' m apart'],['Shared terms',t.shared.split('|').join(', ')],['Additional here',t.additional.split('|').join(', ')]])+
   warn('A coating can cover an earlier surface without replacing it. The nearby Copper Shaft is a separate working. The survey was readable in indexed text only.')+
   p(link(u.binghi,'Report 42 ↗')+' · '+jump('hits/'+t.hit,'Inspect list')+' · '+jump('windows/L45','Binghi')+' · '+jump('growth/6','Hilarion, Greece'))
 })
 if(tab==='windows')browse(p('Find pyrite, chalcopyrite and sphalerite together. Which of those lists also include covellite or chalcocite? Compare with '+jump('growth/10','Bisha')+' and '+jump('growth/13','Harena')+'.'),'Candidate area',t=>t.key+' · '+t.place+' · '+t.target,'L45',t=>{
  const buckets=[['Neither',t.neither],['Covellite only',t.covellite],['Chalcocite only',t.chalcocite],['Both',t.both]]
  return title(t.place+' · '+t.core+' of '+t.total+' lists have all three')+
   svg('Counts within the three-mineral subset',116,buckets.map(([l,n],i)=>txt(6,18+27*i,l)+(+n?line(128,14+27*i,128+161*n/Math.max(1,...buckets.map(z=>+z[1])),14+27*i,i===3?amber:mint,9):'')+txt(302,18+27*i,n)).join(''))+
   warn('A blank in a locality list cannot establish mineral absence. Candidate areas can share records.')+
   p(jumpTo('hits','window',t.key,r=>r.source+' '+r.code+' · '+cu(r)))+
   (t.contrasts!=='0'?p(jump('pairs/'+related('pairs','window',t.key)[0].key,t.contrasts+' same-source comparisons')):'')+
   table([['Other test',t.three+' lists include chalcanthite with pyrite and chalcopyrite'],['Original target',t.target]])+p(esc(t.test))+
   p(go('ghat/windows/'+t.key,'Reaction band')+' · '+go('pamir/windows/'+t.key,'Shared names')+' · '+jump('growth/6','Photo and caption'))
 })
 if(tab==='hits')browse(p('121 list entries in 27 areas represent 91 distinct source identifiers. Eight identifiers include both copper sulphides alongside the three shared minerals.'),'List entry',t=>t.window+' · '+t.name+' · '+cu(t),'L45-MED-105496',t=>
  title(t.name)+table([['Copper sulphides',cu(t)],['Coordinates',pos(t)],['Source · row',t.source+' '+t.code+' · '+t.row],['Atlas · position',t.atlas_id+' · '+t.position]])+
  p(terms(t.minerals))+p(jumpTo('growth','code',t.code,q=>q.first))+
  warn('Each entry combines reports at a locality. The names do not identify a single sample or event.')+
  p(jump('windows/'+t.window,t.window)+' · '+link(repo+'Overprint-records.csv','Original list and locator')+(t.source==='MED'?' · '+link('https://www.mindat.org/loc-'+t.code+'.html','Locality ↗'):''))
 )
 if(tab==='pairs')browse(p('Compare two lists from the same area and source with different copper sulphide listings. Remove the three required names and the two copper markers before counting shared terms.'),'Contrast',t=>t.window+' · '+get('hits',t.a).name.split(',')[0]+' / '+get('hits',t.b).name.split(',')[0],'L46-MED-233408-50478',t=>{
  const a=get('hits',t.a),b=get('hits',t.b)
  return title(get('windows',t.window).place+' · '+km(t.distance_m)+' apart')+
   table([['Remaining names',t.intersection+' shared of '+t.union+' distinct'],['Jaccard',t.jaccard]])+p(terms(t.shared))+
   [a,b].map((r,i)=>p(jump('hits/'+r.key,r.name.split(',')[0])+' · '+cu(r))+p('Only here after filtering · '+terms(i?t.right:t.left))).join('')+
   warn('Similarity can rest on a single shared term. Different reporting depths can mimic a local change. No event inferred.')+
   p(jump('windows/'+t.window,'Area')+' · '+jump('pairs/L17-MED-110388-110409','One term in common')+' · '+jump('section','Two lodes'))
 })
 if(tab==='growth')browse(p('Follow a coating, an enclosure or a replacement back to its description. Only some observations establish an order.'),'Local observation',t=>t.locality+' · '+t.first,'6',t=>
  title(t.locality)+table([['Feature A',t.first],['Feature B',t.second]])+p(esc(t.basis))+warn(t.limit)+cite(t)+
  p(geo(t)+(t.file==='binghi'?jump('section','Compare the lodes'):t.locality==='Koka'?jump('thermal','Inclusions'):t.locality==='Bisha'?jump('belt/HAR-2','Mine map')+' '+pdf('srk',309,'Unpublished source trail'):t.locality==='Harena'?jump('belt/HAR-1','Mine map'):'')))
 const samples=t=>p(jumpTo('thermal','sample',t,r=>'Type '+r.kind)+' '+jumpTo('extracts','key',t,()=>'Bulk extract')+' '+jumpTo('isotopes','key',t,()=>'Oxygen')+' '+jumpTo('sulphur','sample',t,r=>r.mineral+' · '+r.row))
 if(tab==='thermal')browse(p('Koka, Eritrea · Six quartz samples and 135 observations grouped into 15 rows. The types describe inclusion contents. Roman numerals for the vein stages describe a different thing.'),'Sample · inclusion type',t=>t.sample+' · Type '+t.kind+' · stage '+t.stage,'KO-17-III',t=>
  title(t.sample+' · '+({I:'Aqueous',II:'Carbonic',III:'CO₂ and water'})[t.kind])+
  table([['Stage',t.stage],['Count',t.n+' · '+t.abundance],['Size · µm',t.size_um],['Ice melt °C',t.tm_ice_C],['CO₂ melt °C',t.tm_co2_C],['Clathrate °C',t.tm_clathrate_C],['CO₂ homogenisation °C',t.th_co2_C],['Total °C',t.th_C+' '+t.total_flag],['NaCl eq. wt%',t.wt_NaCl],['Recalculated',t.calculated_endpoints],['Density g/cm³',t.density_g_cm3]])+
  p(jumpTo('endpoints','sample',t.sample,r=>'Type '+r.kind+' · '+r.end))+
  warn(t.kind==='II'?'No total temperature or salinity is printed. The text also mentions rare stage II carbonic inclusions without a table row.':t.kind==='I'?'The table prints (V) while the text describes homogenisation to liquid. Both readings remain visible.':'A range need not preserve the pairing of measurements. CO₂ homogenisation differs from total homogenisation.')+
  p(pdf('koka',8,'Table 1 · row '+t.row)+' · '+pdf('koka',9,'Text')+' · '+pdf('koka',10,'Raman spectra')+' · '+jump('growth/14','Veins'))+samples(t.sample))
 if(tab==='endpoints')browse(p('Apply the paper’s equations to the endpoints. Each bar shows the reported and calculated salinity at one end of a range. Test printed rounding and wider temperature tolerances separately.'),'Endpoint',t=>t.sample+' · Type '+t.kind+' · '+t.end,'KO-7-III-2',t=>{
  const xy=x=>10+x*34
  return title(t.sample+' · '+t.end+' salinity · wt% NaCl equivalent')+
   svg('Reported '+t.reported+' and computed '+t.calculated,105,txt(10,14,'Printed · '+t.reported,amber)+line(10,26,xy(t.reported),26,amber,7)+txt(10,53,'Equation · '+t.calculated,mint)+line(10,65,xy(t.calculated),65,mint,7)+[0,2,4,6,8].map(x=>txt(xy(x),91,x,muted)).join(''))+
   table([[t.kind==='I'?'Ice melt °C':'Clathrate °C',t.input_C],['Calculated − printed',t.difference],['Gap after rounding',t.rounding_gap],['Gap with ±0.1°C',t.narrow_gap],['Gap with ±1°C',t.wide_gap]])+
   p(t.kind==='I'?'Use the magnitude of ice depression d. S = 1.78d − 0.0442d² + 0.000557d³.':'Use clathrate temperature t. S = 15.52022 − 1.02342t − 0.05286t².')+
   warn('Gaps are percentage points left between intervals. Zero means overlap. The paper distinguishes cooling from heating precision. Neither sensitivity trial determines the true endpoint.')+
   p(jump('thermal/'+t.sample+'-'+t.kind,'See whole row')+' · '+pdf('koka',5,'Precision')+' · '+pdf('koka',6,'Equations')+' · '+pdf('koka',8,'Table 1'))+
   p(data(tab).filter(r=>+r.narrow_gap>0).map(r=>jump(tab+'/'+r.key,r.sample+' · '+r.kind)).join(' '))
 })
 if(tab==='extracts')browse(p('Koka · Five quartz extracts. Each analysis combines inclusions released during heating. KO-14 appears in the thermal and sulphur tables only.'),'Bulk sample',t=>t.key+' · stage '+t.stage,'KO-17',t=>
  title(t.key+' · bulk ions in mg/L')+table(['K','Na','Ca','Mg','Cl','SO4'].map(k=>[k,t[k]]).concat([['Na / K · mass',t.Na_K_mass],['Cl / SO₄ · mass',t.Cl_SO4_mass]]))+
  (t.key==='KO-17'?warn('K is below 0.01 mg/L. For positive K, Na/K exceeds 522. The printed early range covers only the two uncensored ratios.'):'')+
  title('Gases · printed mol%')+table([['H₂O',t.water],['CO₂',t.co2],['H₂O + CO₂',t.pair_sum],['CO',t.co],['CH₄',t.ch4]])+
  warn('Every water and carbon dioxide pair totals 1.000. KO-16 adds 0.11 methane. The scale is unresolved. No normalisation or recipe conversion.')+
  p(reading('cells',t.key))+samples(t.key)+p(pdf('koka',11,'Table 2 · row '+t.row)+' · '+pdf('koka',6,'Methods')))
 if(tab==='cells')browse(p('Thirty ion cells checked against the existing archive. Twenty gas entries stay outside the quantitative chemistry pool.'),'Table 2 · printed column',t=>t.sample+' · '+t.analyte,'KO-16-4',t=>
  title(t.sample+' · '+t.analyte)+table([['Printed cell',t.reported+' '+t.unit],['Qualifier',t.qualifier],['Stage',t.stage],['Data row',t.row],['Analyte column',t.column],['Earlier locator',t.locator]])+
  warn(t.status)+p(pdf('koka',11,'Table 2')+' · '+jump('extracts/'+t.sample,'See extract')+' · '+link(repo+'inclusion-chemistry.csv','Ion archive')))
 if(tab==='isotopes')browse(p('Compare measured quartz oxygen and the paper’s calculated water at 290 or 270 °C. Isotope values are in ‰.'),'Quartz sample',t=>t.key+' · stage '+t.stage,'KO-7',t=>
  title(t.key+' · stage '+t.stage)+table([['δD · SMOW',t.dD_SMOW],['Quartz δ¹⁸O · SMOW',t.d18O_SMOW],['δ¹³C · VPDB',t.d13C_VPDB],['Temperature °C',t.temp_C],['Water δ¹⁸O · printed',t.d18O_fluid],['Linear check',t.linear_check]])+
  p('Subtract 3.38 × 10⁶ / T² − 3.40 from quartz δ¹⁸O, with T in kelvin. All five results round to the printed values.')+warn('Water oxygen depends on the assumed equilibrium and temperature.')+
  p(pdf('koka',11,'Table 3')+' · '+pdf('koka',6,'Methods'))+samples(t.key))
 if(tab==='sulphur')browse(p('Koka · 13 sulphide measurements. Repeated rows retain their own table positions.'),'Sulphide',t=>t.sample+' · '+t.mineral+' · '+t.row,'KO-17-8',t=>
  title(t.sample+' · stage '+t.stage)+table([['Mineral',t.mineral],['δ³⁴S · CDT',t.d34S_CDT+'‰'],['Data row',t.row]])+
  warn('Solid sulphide isotope measurement. No direct sulphate or dissolved sulphur concentration.')+p(pdf('koka',13,'Table 4'))+samples(t.sample))
 const lith=t=>t.rock+' · '+t.code
 if(tab==='leads')browse(p('Kerala · 27 field stops with gneiss and charnockite in one village, plus one longitude trial. Only five stops have unambiguous, complete label geometry under this screen.'),'Survey stop',t=>t.village+' · '+t.verdict+' · '+t.key,'KQF-334',t=>{
  const rows=related('labels','field',t.key),found=rows.filter(r=>r.stable)
  const unique=[...new Set(found.map(r=>r.red_left+' '+r.red_top))]
  const diagram=unique.length&&unique.length<=6?svg('Number of distinct nearest printed marker positions',78,txt(10,16,'Printed positions · schematic',muted)+unique.map((k,i)=>{
   const x=(i+.5)*340/unique.length,n=found.filter(r=>r.red_left+' '+r.red_top===k).length
   return dot(x,37,amber,5)+txt(x-8,65,'×'+n)
  }).join('')):''
  return title(t.village+' · '+t.verdict)+p(esc(t.labels))+diagram+
   table([['Linked codes',t.count],['Located once nearby',t.placed],['Clear of rivals',t.stable],['Marker positions',t.positions],['Estimated spread',+t.placed>1?km(t.span_m):'']])+
   p(rows.map(r=>jump('labels/'+r.key,r.code+(r.stable==='yes'?'':' ?'))).join(' '))+
   warn(t.key==='KQF-612'?'Subtracting 100° from the printed longitude still leaves 715 m to the fitted marker. The point stays off the globe.':'Dots count distinct nearest marker positions. Labels can overlap or refer to groups. The gaps describe the drawing. A field section is needed to show replacement.')+
   p(book('field/'+t.key)+' · '+pdf(t.report,t.page,'Field row '+t.row)+' · '+jump('leads/KQF-318','Separated')+' · '+jump('leads/KQF-334','Stacked')+' · '+go('ghat/traverse/M4','Actual section'))
 })
 if(tab==='labels')browse(p('Offsets are in PDF points from the upper left. A nearest marker is a lead. Check all rivals before assigning a quarry.'),'Printed code',t=>t.field+' · '+lith(t),'KQF-334-1-1',t=>
  title(t.locality+' · '+lith(t))+table([['Label hits',t.hits],['Left / top',t.file?t.x+' / '+t.y:''],['Nearest red glyph',t.file?t.red_left+' / '+t.red_top:''],['Overdraws incl. first',t.prints],['Distance · pt',t.gap_pt],['Next · pt',t.next_pt],['Isolation',t.stable],['To field point · m',t.field_gap_m],['Trial',t.trial]])+
  warn('One label, at most 10 pt to the symbol and over 4 pt advantage over the runner-up are needed for a clear reading. Nearby field points may represent groups.')+
  p((t.file?link(u[t.file],t.file)+' · ':'')+jump('leads/'+t.field,'Stop')+' · '+book('links/'+t.link)+' · '+csv('fit','Fits')))
 if(tab==='kannur')browse(p('Kannur · 685 quarry legend rows. Search by code, rock, village or locality. Number matches on the corresponding map are text leads only.'),'Legend row',t=>t.code+' · '+t.village+' · '+t.rock,'KN-227',t=>
  title(t.taluk+' · '+t.village)+table([['Locality',t.locality],['Material as read',t.material],['Rock',t.rock],['Serial',t.number],['Grid / row',t.grid+' / '+t.row],['Code',t.code],['Matches on sheet',t.matches],['Left, top · pt',t.boxes]])+
  warn('Unplaced list. Small numbers may also label map features. No additional marker or live status.')+
  p(link(u[t.file],'Legend ↗')+' · '+link(u[t.sheet],'Taluk map ↗')))
 if(tab==='harbour')browse(p('Hong Kong · 33 mapped symbols or groups and two descriptions of small workings. Seven coastal positions remain off the globe.'),'Working or symbol',label,'HKM-34',t=>
  title(t.name)+where(t)+table([['Source minerals',t.material],['Legend',t.codes],['Major products and dates',t.annex],['Reference',t.raw],['Companion map',t.comparison],['Map gap · m',t.gap_m],['Grid E / N',t.E+' / '+t.N],['Approximate lat, lon',pos(t)]])+
  p(esc(t.note))+warn('Adjacent squares can form one group. The CEDD maps share a design. Agreement measures digitisation consistency only.')+
  p(esc(t.locator))+p(link(u['hk1.jpg'],'Ch. 8 map')+' · '+link(u['min.jpg'],'Ch. 10 map')+' · '+pdf('hkleg',1,'LegCo dates')+' · '+pdf('mine1',71,'Memoir')+' · '+link(u['eco.html'],'Geology')))
 if(tab==='belt')browse(p('Eritrea · Only the two large stars on the filing map denote mines. Harena’s gold cap was worked by 2013 and its pit was idle at the time of the 2017 filing.'),'Map symbol',label,'HAR-1',t=>
  title(t.name+' · '+t.kind)+where(t)+table([['Crop',t.raw],['Zone 37N E / N',t.E+' / '+t.N],['Approximate lat, lon',pos(t)]])+
  p(esc(t.note))+cite(t)+p(pdf('bdoc',33,'Pit history')+' · '+pdf('bdoc',52,'Mining status')+' · '+jump('growth/13','Weathered cap')+' · '+jump('links/ERI0002','Bisha')+' · '+jump('links/ERI0003','Koka')))
 if(tab==='salt')browse(p('Cabo Verde · Compare the reported locations without averaging positions.'),'Saltworks',label,'CVS-1',t=>
  title(t.name)+where(t)+table([['Reference',t.raw],['Alternative',t.comparison],['Disagreement',t.gap_m+' m']])+warn(t.note)+p(esc(t.locator))+
  p(t.key==='CVS-1'?link(u['azores.html'],'MacPaleo')+' · '+link(u['un.html'],'UNESCO')+' · '+link(u['ipc.html'],'Heritage register'):link(u.ramsar,'Ramsar 2182')+' · '+pdf('maio',28,'Salt production')+' · '+jump('vertices','Legal boundary'))+
  p(jump('links/'+(t.key==='CVS-1'?'CPV0001':'CPV0002'),'Yearbook')))
 if(tab==='vertices')browse(p('Porto Inglês · The 56 boundary points trace an open path. Closing them with a straight line gives 322.10 ha against 534.67 ha in the narrative.'),'Vertex',t=>t.key+' · '+t.easting,'1',t=>{
  const vs=data(tab),x=r=>126+(+r.easting.replace(',','.')-243800)*.04,y=r=>14+(56000-r.northing.replace(',','.'))*.04
  const shape='<polyline points="'+vs.map(q=>x(q)+','+y(q)).join(' ')+'" fill="none" stroke="'+mint+'" stroke-width="2"/>'
  return svg('Boundary in published sequence with no closing edge',210,shape+dot(x(t),y(t),amber,5)+txt(10,202,'Vertex '+t.key+' · north up',amber))+
   table([['E',t.easting],['N',t.northing],['Previous point · m',t.previous_m],['Trial lat, lon',pos(t)]])+
   warn('EPSG:4826 is a working assumption. The protected area includes water. This line cannot locate a salt pan.')+
   p(source(t,'Bulletin')+' · '+jump('salt/CVS-2','Saltworks'))
 })
 if(tab==='links')browse(p('Review all ten yearbook identifiers in Eritrea and Cabo Verde. A named facility can have several products.'),'Facility',label,'CPV0002',t=>
  title(t.name)+(t.site?p(globe(t.site)):warn('No map assignment'))+table([['Inventory date',t.date],['Location',t.place],['Products',t.products],['Entries',t.entry.split('|').join(', ')],['Earlier features',t.feature.split('|').join(', ')],['Map offset · m',t.map_gap_m]])+
  p(esc(t.decision))+p(link(t.source,'USGS')+(t.gis?' · '+link(t.gis,'2018 inventory'):'')+(t.key==='ERI0003'?' · '+jump('thermal','Inclusions'):t.key==='ERI0002'?' · '+jump('belt/HAR-2','Filing'):t.key==='CPV0002'?' · '+jump('salt/CVS-2','Water reference'):'')))
}
