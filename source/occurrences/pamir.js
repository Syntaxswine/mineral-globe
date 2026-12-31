function pamirView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=pamirData.urls,cache={}
 function data(k){
  const [fields,values]=pamirData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 patterns',pairs:'Shared minerals',controls:'Common names',growth:'Growth',compare:'Gas test',bulk:'Chemistry',inclusions:'Inclusions',fluids:'Skarn fluids',gold:'Gold survey',atlas:'Kyrgyz atlas',tien:'CAREE',facilities:'Yearbook',archive:'Bukuka'}
 const jump=(k,l,on=false)=>go('pamir/'+k,l,on)
 const csv=(k,l)=>link(repo+'Pamir-'+k+'.csv',l)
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
  const search=searchable?'<label class="pmFind">Find a record<input id="pmQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="pmCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="pamirPanel"><h3>Central Asia · Hidden stages</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('pmPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="pmRead"></div>'+p(link(repo+'Pamir.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('pmPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('pmQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('pmCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('pmPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('pmPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('pmRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('pmRead'),permalink=s=>p(link('#registers/pamir/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const multi=(k,ids,f)=>ids?ids.split('|').map(id=>jump(k+'/'+id,f(id))).join(' '):''
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const join=(k,key,v,label)=>data(k).filter(x=>x[key]===v).map(x=>jump(k+'/'+x[Object.keys(x)[0]],label(x))).join(' ')
 const loc=(x,y)=>x?y+'° N · '+x+'° E':''
 const doc=(r,l)=>r.page?link(u[r.file]+'#page='+r.page,l):link(u[r.file],l)
 const testIntro=p('At Kuru-Tegerek, six mineral names recur in two alteration stages. Could those names alone account for everything a pair of localities shares on the simulator map?')+
  p(jump('growth/K4','Read the comparison')+' '+jump('windows/L01','Iveland')+' '+jump('windows/L02','Rainy Creek')+' '+jump('windows/L13','Juneau'))
 const reason=warn('A shared name cannot date an event. Only mapped names enter this test. An unlisted mineral may still be present.')
 if(tab==='windows')return show(testIntro,'Candidate',data(tab),'tag',r=>r.tag+' · '+r.mineral+' · '+r.region,'L13',r=>{
  const rules=['original','exact','relaxed']
  const diagram=svg('Pairs sharing only recurring names out of all available pairs',117,txt(5,14,'Only recurring names / reviewed pairs',muted)+rules.map((k,i)=>{
   const y=35+i*31,n=+r[k],v=+r[k+'_all']
   return txt(5,y+4,k)+line(73,y,253,y,'#273848',8)+(n?line(73,y,73+180*v/n,y,amber,8):'')+txt(267,y+4,n?v+' / '+n:'—',n?mint:muted)
  }).join(''))
  return title(r.region+' · '+r.mineral)+diagram+(r.pairs?p(r.flagged?'All shared names recur in the following pairs.':'Each pair shares at least one mapped mineral outside the test set.')+p(multi('pairs',r.flagged,id=>'Pair '+id))+
   p('All comparisons · '+multi('pairs',r.pairs,id=>id)):warn('No matched pair here. The window remains untested.'))+
   p('Across the globe, 4 of 34 exact comparisons share only names that recur. Different matching rules can reuse the same sites.')+
   p(jump('controls/1','Compare 96 sets of common names'))+p(esc(r.test))+p(go('scarp/bands/'+r.tag,'Move the sample locations')+' '+go('ghat/windows/'+r.tag,'Test what the list leaves out'))+reason+details(r,tab)
 })
 if(tab==='controls')return show(p('Would other common minerals do as well? Four of the six recurring minerals appear in the mapped lists. The Kuru-Tegerek set covers all shared terms in four of 34 exact pairs.'),'Comparison set',data(tab),'no',r=>r.kind+' · '+r.tested+' sets','1',r=>{
  const bins=r.histogram.split('|').map(Number),step=312/bins.length
  const bars=bins.map((n,i)=>{
   const x=17+i*step,y=141-96*Math.sqrt(n/Math.max(...bins)),c=i===4?amber:i>4?mint:blue
   return (n?'<rect x="'+(x-step*.29)+'" y="'+y+'" width="'+step*.58+'" height="'+(141-y)+'" rx="2" fill="'+c+'"/>':'')+txt(x-(i>9?7:3.5),158,i,c)+txt(x-(n>99?10.5:n>9?7:3.5),y-7,n,c)
  }).join('')
  return title(r.kind)+svg('Number of four-mineral sets by exact pairs covered, square-root scale',194,txt(3,15,'Sets · square-root scale',muted)+bars+txt(3,186,'Pairs covered · 4 in the reference set',amber))+
   table([['Fewer than 4',r.lower],['Equal to 4',r.equal],['More than 4',r.higher],['Largest count',r.highest],['One such set',r.example.replaceAll('|',', ')]])+
   p('Pairs for this example · '+multi('pairs',r.pair_ids,id=>id))+
   p(r.no==='1'?'Rank bands match the frequency ranks of quartz, pyrite, chalcopyrite and molybdenite. Choose two minerals from ranks 1–4, one from 5–8 and one from 13–16.':'Every four-mineral subset of this list is included.')+
   warn('The reference set is included. These are overlapping combinations of inventory names. Counts are descriptive and give no probability of an overprint.')+
   p(jump('growth/K4','Read the two stages')+' '+jump('pairs/74','Check Juneau'))+
   table(r.ranked.split('|').map((k,i)=>[(i+1)+' · '+k,r.frequency.split('|')[i]+' listings']))+details(r,tab)
 })
 if(tab==='pairs')return show(p('Only minerals shared by both mapped lists enter the test. The complete source lists can include other minerals.'),'Pair',data(tab),'row',r=>r.row+' · '+r.tag+' · '+r.rule+' · '+r.mineral,'74',r=>
  title(r.tag+' · '+r.mineral)+table([['Listing',r.first],['No listing',r.second],['Recur at Kuru-Tegerek',r.recurring.replaceAll('|',', ')],['Other shared names',r.other.replaceAll('|',', ')],['100 m allowance each',({'1':'Listed closer','0':'Uncertain','-1':'Unlisted closer'})[r.at_100]]])+
  p(jump('windows/'+r.tag,'Candidate')+' '+go('scarp/stability/'+r.row,'Distance bounds')+' '+jump('growth/K4','Two stages'))+reason+details(r,tab))
 if(tab==='growth')return show(p('A replacement can preserve the name of the mineral family. Look for contacts, rims and inclusions that distinguish separate events.'),'Observation',data(tab),'id',r=>r.place+' · '+r.id+' · '+r.second,'K1',r=>
  title(r.place)+table([['Earlier or host',r.first],['Later or associated',r.second]])+p(esc(r.reading))+p('Field test · '+esc(r.test))+
  p(doc(r,r.locator))+(r.id==='M1'?p('Arsenopyrite II follows quartz II within the early ore stage. '+pdf('dis',165,'p. 165, opening paragraph')):'')+(r.id[0]==='K'?p(jump('fluids','Fluid stages')+' '+jump('gold/44','Locate the deposit')+' '+jump('windows','Test 54 patterns')):r.id[0]==='M'?p(jump('compare/7','Compare sample М-273')+' '+jump('inclusions','Thermal data')):p(link(u['ree2.jpg'],'Photographs')+' '+jump('tien/206','GPS reference')))+details(r,tab))
 const sampleNote=r=>{
  const row={
   'М-273':[164,'Earlier label РМ-4-177д. The sampled zone includes arsenopyrite, K-feldspar and scheelite. A dike cuts a vein in that zone. The sampled piece is not located on that contact.'],
   'М-256':[167,'The author calls this quartz–tourmaline–pyrite vein barren. Its placement under an ore stage does not make this specimen productive. Table 33 reports a secondary group.'],
   'М-231':[167,'Earlier label МТ-9, crosscut 9-2-25. The gold-bearing quartz–arsenopyrite vein has fine carbonate veinlets cutting its margins. The bulk extract cannot be assigned to those veinlets.']
  }[r.sample]
  return row?p(esc(row[1])+' '+pdf('dis',row[0],'Sample history')+' · '+pdf('dis',173,'Primary vs secondary')):''
 }
 const gasIntro=p('Muruntau · Compare CO₂/CH₄ in the gas table with the ratio calculated from a bulk quartz analysis. Three labels have numbers in both. One needs a punctuation match.')
 const phase={Q1:'Pre-ore quartz I',Q2:'Gold-quartz II',Q3:'Gold-sulfide III',West:'Barren veins 2–4 km west',Auminzatau:'Separate gold vein · Auminzatau'}
 if(tab==='compare')return show(gasIntro,'Shared label',data(tab),'no',r=>r.sample+' · '+phase[r.phase]+' · '+r.rule,'7',r=>{
  const b=data('bulk').find(v=>v.no===r.no)
  const bar=(y,label,x,c)=>txt(4,y+4,label)+line(95,y,266,y,'#273848',6)+(x?line(95,y,95+171*x/30,y,c,6):'')+txt(273,y+4,x||'—',c)
  return title(r.sample+' · '+r.rule)+svg('Carbon dioxide to methane ratios on a common zero to thirty scale',99,txt(4,14,'CO₂ / CH₄',muted)+bar(39,'Bulk',r.bulk_ratio,mint)+bar(68,'Gas',r.gas_ratio,amber)+txt(93,93,'0',muted)+txt(256,93,'30',muted))+
   table([['Bulk molal ratio',b.CO2+' ÷ '+b.CH4+' ≈ '+r.bulk_ratio],['Gas ÷ bulk',r.factor?r.factor+'×':'Gas ratio unavailable'],['Secondary',r.secondary]])+
   sampleNote(r)+p(jump('bulk/'+r.no,'Bulk row')+' '+multi('inclusions',r.tests,id=>id))+
   warn('Same label and host stage. No proof of the same aliquot or inclusion population. Do not rescale one table to fit the other.')+
   p('Check extraction fractions and match the analyzed trails to growth zones. The gas discussion describes selection against visible secondary inclusions.')+
   p(pdf('dis',177,'Gas selection')+' · '+pdf('dis',38,'Extraction limits'))+details(r,tab)
 })
 if(tab==='bulk')return show(p('Muruntau · Table 36, bulk inclusion analyses. Nine mine samples and six comparisons. Printed zeros retain their original precision.'),'Quartz sample',data(tab),'no',r=>r.sample+' · '+phase[r.phase],'7',r=>{
  const vals=(x,unit)=>x.split(' ').map(k=>[k,r[k]+' '+unit])
  return title(phase[r.phase]+' · '+r.sample)+p(esc(r.heading))+
   table([['Water in sample',r.H2O+' ppm'],...vals('CO2 CH4 Cl SO4 HCO3 Na K Ca Mg B','mol/kg H₂O'),...vals('As Sb Pb Bi Ag Au','mg/kg H₂O')])+
   table([['Cations / anions',r.cations+' / '+r.anions+' eq/kg'],['Partial imbalance',r.balance_pct+'%'],['CO₂/CH₄',r.gas_ratio]])+
   sampleNote(r)+p(join('compare','no',r.no,()=> 'Compare gas table'))+warn('Bulk extraction can mix generations and miss insoluble metals. Charge closure cannot verify a recipe.')+
   p(pdf('dis',172,'Table 36 · layout line '+r.line)+' · '+pdf('dis',34,'Method'))+details(r,tab)
 })
 const labels={33:['Eutectic °C','Ice melt °C','ГГ melt °C','Homogenization °C','Mode °C'],34:['Eutectic °C','Solid phases','Liquid–gas °C','NaCl melt °C','Pressure MPa'],35:['CO₂/CH₄','Homogenization °C','Density g/cm³','Formation °C','Formation MPa']}
 if(tab==='inclusions')return show(p('Muruntau · 43 liquid–gas groups, 15 brine groups and 17 carbon dioxide groups. Each row can summarize several cavities.'),'Population',data(tab),'id',r=>r.id+' · '+r.phase+' · '+r.sample,'T34-8',r=>
  title(r.sample+' · '+r.phase)+p(esc(r.heading))+table([['Type',r.kind==='П'?'П · Primary':'В · Secondary'],['n',r.n],...labels[r.tab].map((x,i)=>[x,r['c'+(i+1)]])])+
  p('Ж liquid · Г gas · К critical · декр decrepitation · Н.о. undetermined. Empty cells and dashes share a display mark. The CSV preserves both.')+
  sampleNote(r)+p(data('compare').filter(v=>v.tests.split('|').includes(r.id)).map(v=>jump('compare/'+v.no,'Compare bulk sample')).join(' '))+
  p(pdf('dis',r.page,'Table '+r.tab+' · layout line '+r.line)+' · '+pdf('dis',169,'Sampling scope'))+details(r,tab))
 if(tab==='fluids')return show(p('Kuru-Tegerek · Soloviev and colleagues, 2018. The abstract separates a low-salinity vapor and a concentrated brine during the same boiling episode.'),'Stage or fluid',data(tab),'id',r=>r.id.slice(1)+' · '+r.phase+' · '+r.fluid,'K3',r=>
  title(r.phase)+table([['Fluid',r.fluid],['wt% NaCl eq.',r.NaCl_eq_wt_pct],['°C',r.temperature_C],['Basis',r.basis],['Limit',r.limit]])+
  p(jump('fluids/K3','Gas-rich')+' '+jump('fluids/K4','Brine')+' '+jump('growth/K3','Skarn overprint'))+
  warn('Abstract-level ranges and interpretations. No sample table here. Keep the two fluids separate.')+
  p(link(u['kuru.html'],'HERO abstract')+' · '+link('https://doi.org/10.1007/s00126-017-0729-5','Article'))+details(r,tab))
 if(tab==='gold')return show(p('Kyrgyzstan · 96 coordinate statements. Of 18 readable pairs checked against named licence sheets, 14 fall inside, two lie on edges and two fall outside.')+
  p(jump('gold/24','Taldybulak')+' '+jump('gold/36','Ishtamberdy')+' '+jump('gold/44','Kuru-Tegerek')),'PDF page',data(tab),'page',r=>r.page+' · '+r.name,'24',r=>{
  const bar=(y,l,x,c)=>txt(4,y+4,l)+line(84,y,84+170*x/250000,y,c,7)+dot(84+170*x/250000,y,c)+txt(261,y+4,km(x),c)
  return title(r.name)+p(esc(r.printed))+table([['Reading',r.parse],['Book',loc(r.lon,r.lat)],['Register rows',r.rows.replaceAll('|',', ')],['Licensed object',r.objects],['Sheets',r.sheets.replaceAll('|',', ')],['Book vs sheets',r.book_test],['Plate estimate',loc(r.plate_lon,r.plate_lat)],['Plate vs sheets',r.plate_test],['Book to symbol',r.offset_m?km(r.offset_m):'']])+
   (r.trial_m?svg('Distance to historical symbol in kilometres, from zero to 250',85,txt(4,14,'Distance to symbol',muted)+bar(38,'Printed',r.offset_m,amber)+bar(66,'Trial',r.trial_m,mint))+
    p('One-digit trial · '+loc(r.trial_lon,r.trial_lat)+' · '+r.trial_test)+warn('Diagnostic only. The original value stays in the survey. A sheet covers an area and the plate has substantial symbol error.'):'')+
   p((r.atlas?jump('atlas/'+r.atlas,'Atlas '+r.atlas)+' ':'')+join('facilities','book',r.page,x=>x.commodity+' · '+x.record)+(r.page==='44'?' '+jump('growth/K1','Garnet replacement'):'')+(r.page==='24'?' '+jump('gold/50','Talas namesake'):''))+
   p(pdf('gold',r.page,'Survey p. '+r.page)+' · '+link(repo+'Kyrgyzstan.csv','Register, edition 26'))+details(r,tab)
 })
 if(tab==='atlas')return show(p('Kyrgyzstan · 606 catalogue entries, 63 mapped references. The list includes water, fuel and unworked deposits. A reference number may occur more than once.'),'Catalogue entry',data(tab),'no',r=>r.no+' · '+r.name+' · '+r.material,'223',r=>
  title(r.name)+table([['Catalogue number',r.no],['Map reference',r.ref],['Material group',r.material],['Index status',r.status],['Plate observation',r.symbol],['Image x / y',r.pixel_x?r.pixel_x+' / '+r.pixel_y:''],['Plate estimate',loc(r.plate_lon,r.plate_lat)],['Map point',r.site?loc(r.lon,r.lat):'']])+
  (r.site?p(globe(r.site)+' '+pdf(r.position_source,r.source_page,'Position source')):warn(r.hold))+
  (r.no==='87'?p(link(u['bo.html'],'Later operator evidence')):'')+
  p(join('gold','atlas',r.no,x=>'Gold survey p. '+x.page)+(r.no==='122'?jump('tien/163','Possible repeat'):'')+(r.no==='216'?jump('tien/206','Kutessai II pit'):''))
  +warn('Historical symbols can be displaced by 10 km or more. Decimal places preserve the calculation only. Group headings do not establish recovery.')+
  p(pdf('bro',r.page,'UN index p. '+r.page)+' · '+pdf('un',2,'Plate 2')+' · '+link(u['esc.html'],'Repository'))+details(r,tab))
 if(tab==='tien')return show(p('Central Asia · 384 USGS entries. Only 23 have been selected as mine references. The occurrence inventory includes prospects and districts.'),'CAREE worksheet row',data(tab),'no',r=>r.no+' · '+r.name+' · '+r.country,'206',r=>
  title(r.name+' · '+r.id)+p(r.site?globe(r.site):esc(r.hold))+
  table([['Country',r.country],['Other names',r.also],['Includes',r.includes],['WGS84',loc(r.lon,r.lat)],['Accuracy / verified',r.accuracy+' / '+r.verified],['Position',r.where],['Location note',r.note],['Historical status',r.status],['Type',r.operation],['Commodity list',r.commodities],['REE minerals',r.ree],['Other minerals',r.minerals],['Alteration',r.alteration],['Sources',r.source]])+
  p(r.no==='349'?jump('compare','Muruntau gas ratios'):r.no==='206'?jump('growth/U1','Read the outcrop'):r.no==='163'?jump('atlas/122','Earlier reference'):'')+
  warn('Listed commodities can include by-products and unworked resources. Status reflects the inventory date.')+
  p(link(u['ree0.xlsx'],'CAREE row '+r.no)+' · '+link('https://doi.org/10.5066/F7TM7913','USGS dataset'))+details(r,tab))
 if(tab==='facilities')return show(p('Kyrgyzstan · 21 entries for 14 facilities. Four newly linked names cover nine entries. Eight facilities remain unplaced.'),'Yearbook row',data(tab),'record',r=>r.record+' · '+r.name+' · '+r.commodity,'8659',r=>
  title(r.name)+table([['Facility',r.facility],['Place',r.place],['Operator',r.operator],['Status',r.status],['2007 comparison',r.legacy]])+
  p(esc(r.reason))+p((r.site?globe(r.site):'Unplaced')+' '+(r.book?jump('gold/'+r.book,'Survey evidence'):'')+' '+(r.site.startsWith('KYA-')?jump('atlas/'+r.site.slice(4),'Map symbol'):''))+
  p(link(repo+'Yearbook.csv','Annual entries')+' · '+link(repo+'facilities.csv','Older positions'))+details(r,tab))
 if(tab==='archive')return show(p('Bukuka · Two bibliographies point to a 1960 study of bismuth and silver in galena.'),'Citation',[
  {id:'1',file:'li.pdf',page:10,name:'2024 · issue and pages',note:'Geokhimiya, no. 5, pp. 414–426. Seek the sample table and collection notes by Ontoev, Nissenbaum and Organova.'},
  {id:'2',file:'sv.pdf',page:5,name:'1981 · bibliography',note:'Reference 4 identifies the authors and mineral. It gives no link to the 2019 field sample.'}
 ],'id',r=>r.name,'1',r=>title(r.name)+p(esc(r.note))+p(doc(r,'Check bibliography')+' · '+go('terrace/archive/2','Earlier lead'))+
  warn('No original 1960 sample table here. Buk-4 still needs an independent field label or traverse to connect it to pit 18.'))
}
