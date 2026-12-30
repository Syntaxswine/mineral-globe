function terraceView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['sites']
 const arg=route
 const u=terraceData.urls,cache={}
 function data(k){
  const [fields,values]=terraceData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={sites:'Workings',deposits:'Deposits',sequence:'Index test',annual:'Yearbook',inclusions:'Inclusions',growth:'Overprints',waters:'Waters',archive:'Bukuka'}
 const jump=(k,l,on=false)=>go('terrace/'+k,l,on)
 const csv=(k,l)=>link(repo+'Terrace-'+k+'.csv',l)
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
  const searchable=rows.length>100
  const search=searchable?'<label class="teFind">Find a record<input id="teQuery" type="search" placeholder="Name, number or mineral in Spanish" autocomplete="off"></label><small id="teCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="terracePanel"><h3>Argentina · Field evidence</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('tePick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="teRead"></div>'+p(link(repo+'Terrace.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('tePick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('teQuery')
   const terms=rows.map(r=>normalize([name(r),r.association,r.alteration,r.name,r.commodity,r.material,r.origin,r.area,r.model,r.number,r.ref,r.kind].join(' ')))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('teCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('tePick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('tePick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('teRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('teRead'),permalink=s=>p(link('#registers/terrace/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const idx=(k,field)=>new Map(data(k).map(r=>[r[field],r]))
 const pos=(x,y)=>x&&y?y+'°, '+x+'°':'—'
 const dist=v=>v===''?'—':+v<1000?Number(v).toFixed(2)+' m':km(v)
 const source=p('FUENTE: Instituto Geográfico Nacional de la República Argentina · 24 Oct 2021 metadata, retrieved 30 Dec 2026 · '+link(u['terms.html'],'Terms')+' · '+link(u['capas.html'],'Layers')+' · '+link(u['codes.xlsx'],'Codes'))
 const geo=p(link(u['sig.html'],'SEGEMAR · SIGAM')+' · '+link(u['sigam.html'],'CC BY 4.0')+' · '+link(u['deposit.html'],'Index'))
 const site=t=>jump('sites/'+t,t),dep=n=>jump('deposits/'+n,'DEPNO '+n)
 const rows=()=>data('annual')
 const annual=t=>jump('annual/'+t.record,t.facility+' · '+t.commodity)
 const chips=(s,fn)=>s?s.split('|').map(fn).join(' '):''
 const card=r=>r.card_name?link(u['dp'+r.number+'.html'],'Card · '+r.card_date):''
 const links=r=>p([card(r),r.page?pdf('sig25',r.page,'2025 PDF · p. '+r.page):'',r.ref?site(r.ref):''].filter(Boolean).join(' · '))
 if(tab==='sites'){
  const refs=new Map(data('deposits').filter(r=>r.ref).map(r=>[r.ref,r]))
  const codes=data('codes')
  return show(p('2,215 mapped records · 361 held. Includes quarry outlines, mapped points and named deposit references. Sites can overlap.'),'Survey record',data(tab),'ref',r=>r.ref+' · '+(r.name||r.kind||'—')+(r.site?'':' · Held'),'AIM-145348',r=>{
   const ref=refs.get(r.ref),ign=r.source!=='SGA',q=r.source==='AIQ'
   const code=(field,n,label)=>n+' · '+(label||'Unlisted')+' · '+(codes.find(t=>t.field===field&&t.code===n)?.cell||'—')
   return title(r.name||r.ref)+(r.hold?warn('Held · '+r.hold):p(globe(r.site)+' · '+esc(r.material.replaceAll('|',', ')||'No material given')))+
    table([['Reference',r.ref],['Latitude, longitude',pos(r.lon,r.lat)],['Source feature',r.fid+' · '+r.kind],['Origin',r.origin],...(q?[['Outline area',(+r.area_m2).toLocaleString('en-US')+' m²']]:[]),...(ign?[['FUN · inventory',code('FUN',r.fun,r.status)],['PPO · product',code('PPO',r.ppo,r.code_product)],['Label reading',r.word_product]]:[['Deposit field',r.word_product]])])+
    (q?p('Point inside the source polygon. Area says nothing about output.'):r.inside?p('Covered by '+chips(r.inside,site)):'')+(r.duplicate?p('Repeated position · '+site(r.duplicate)):'')+
    (ref?p(dep(ref.number)+(ref.index_row?' · '+jump('sequence/'+ref.number,'Compare coordinates'):'')):'')+p(rows().filter(t=>t.site===r.ref).map(annual).join(' '))+
    (ign?p('Labels take precedence for display. Check both fields. Inventory activity has no verified current date. '+csv('codes','Field dictionary'))+source:warn('Product of the deposit, with possible truncation. No proof of production or precise entrance.')+geo)+csv(tab,'Survey ledger')
  })
 }
 if(tab==='sequence'){
  const keys=idx('deposits','number')
  return show(p('Read the coordinate pairs in page order, including two outside the location column. Matches within 20 m rise from 1,153 to 3,321. No pins moved.')+
   p(jump('sequence/26215','Name cell')+' '+jump('sequence/291','Product cell')+' '+jump('sequence/26196','Counterexample')),'Index record',data(tab),'number',v=>v.index_row+' · '+v.number+' · '+keys.get(v.number).name,'339',t=>{
   const r=keys.get(t.number),lines=[['Same row',r.index_m,amber],['Page order',t.test_m,mint],['2025 table',r.report_m,blue],['Detail card',r.card_m,muted]]
   const px=v=>94+158*Math.min(1,Math.log10(Math.max(1,+v))/7)
   const chart=svg('Distance from survey point on logarithmic scale in metres',134,txt(6,13,'Distance to map · log scale',muted)+line(px(20),19,px(20),115,muted,1)+txt(px(20)-8,129,'20 m',muted)+lines.map(([k,v,c],i)=>{
    const y=31+i*24
    return txt(5,y+3,k)+line(94,y,252,y,'#273848',1)+(v===''?'':line(94,y,px(v),y,c,3)+dot(px(v),y,c))+txt(256,y+3,dist(v),c)
   }).join(''))
   return title(t.number+' · '+r.name)+chart+
    table([['Survey point',pos(r.lon,r.lat)],['Row '+t.index_row,pos(r.index_lon,r.index_lat)],['Same row',t.raw],['Test cell',t.source_row+' · '+t.field],['Page order',pos(t.test_lon,t.test_lat)],['Test result',t.test],['Card',pos(r.card_lon,r.card_lat)],['Test vs card',r.card_name?(+t.test_lon===+r.card_lon&&+t.test_lat===+r.card_lat?'Same printed numbers':'Different numbers'):'Not sampled']])+
    (r.card_name&&(+t.test_lon!==+r.card_lon||+t.test_lat!==+r.card_lat)?warn('The detail card conflicts with this reading. Retain both positions for review.'):'')+
    (t.test==='Within 20 m'?p('Close in this test. These views may share one database.'):warn('The reading test leaves this position unresolved.'))+
    p(dep(t.number)+(t.lag==='0'?'':' · '+jump('deposits/'+t.source_number,'Inspect row '+t.source_row)))+links(r)+geo+csv(tab,'All 3,523 trials')
  })
 }
 if(tab==='deposits')return show(p('3,558 deposit numbers across three editions. 2,096 list mineral associations and 710 describe alteration. Association alone cannot establish order.')+p(dep('559')+' '+dep('585')+' '+dep('26077')+' '+dep('5124')),'Deposit number',data(tab),'number',r=>r.number+' · '+r.name,'559',r=>
   title(r.name||r.number)+p(esc(r.commodity||'No mapped commodity')+' · '+esc(r.result))+
   (r.index_row?p(jump('sequence/'+r.number,'Test the index coordinates')):'')+links(r)+
   table([['Source',r.series+' · '+r.fid],['Survey',pos(r.lon,r.lat)],['Report',pos(r.pdf_lon,r.pdf_lat)],['PDF page / line',r.page?r.page+' / '+r.line:''],['Index row',r.index_row],['Index label',r.index_name],['Index products',r.index_products],['Card',r.card_name],['Card products',r.card_product],['Card to survey',dist(r.card_m)],['Location',r.card_place||r.place],['District',r.district],['Model',r.model],['Style',r.style],['Host rock',r.host],['Associations',r.association],['Alteration',r.alteration],['Shorter DBF fields',r.shp_prefix]])+
   (r.number==='559'?p('Chalcopyrite appears twice here. The studied replacement textures distinguish later products from earlier sulfides. The list itself cannot show that sequence.')+p(jump('growth/E2','Read Escondida textures')+' '+jump('inclusions/12','Quartz inclusions')):['585','11179'].includes(r.number)?p(jump('annual/421','Compare both mine references')):'')+
   p('Commodity is a deposit description. Some labels end mid-word. A reference here need not be a mine.')+geo+csv(tab,'All deposit numbers'))
 if(tab==='annual')return show(p('2024 USGS Yearbook · Argentina. 14 of 35 facility IDs linked at mine or district scale. 21 remain open.')+p(['390','418','430','421'].map(k=>jump('annual/'+k,'Row '+k)).join(' ')),'Inventory entry',rows(),'record',t=>t.facility+' · '+t.commodity+' · '+t.name,'390',r=>
   title(r.name)+table([['Record',r.record+' · '+r.facility],['Commodity',r.commodity],['Operator',r.operator],['Place',r.place],['Inventory',r.status],['Page / line',r.page+' / '+r.line],['Map to deposit',dist(r.anchor_m)]])+p(esc(r.note))+
   (r.site?p(site(r.site)+' '+dep(r.number)):warn('No link assigned.'))+
   (r.record==='390'?p(pdf('jujuy',39,'Jujuy · extraction and processing')):'')+
   (r.record==='421'?p(dep('585')+' '+dep('11179')+' '+jump('growth/E14','María vein')+' '+pdf('pa',14,'Project centre')):'')+
   p(pdf('arg24',r.page,'USGS · p. '+r.page)+' · '+csv(tab,'48 comparisons')))
 if(tab==='inclusions')return show(p('Guido · Table 4-18. Quartz in five areas of Patagonia. Ranges can overlap the detailed readings. Parentheses follow the table.')+p(jump('inclusions/15','Michelle')+' '+jump('inclusions/21','3 Lomas')+' '+jump('inclusions/28','Del Dique 2')),'Printed line',data(tab),'line',r=>r.line+' · '+r.area+' · '+r.vein+' · '+r.kind,'21',r=>{
   const rows=data(tab).filter(t=>t.Tice_C&&t.NaCl_eq_wt_pct)
   const px=v=>38+(v-2.2)*305,py=v=>135-(v-3.5)*76
   const chart=svg('Ice depression and printed salinity. Dots are published values. The line shows the Bodnar equation.',166,txt(4,12,'NaCl equivalent · wt%',muted)+[4,4.5,5].map(v=>txt(5,py(v)+4,v)+line(34,py(v),310,py(v),'#263742',1)).join('')+
    [2.3,2.5,2.7,3].map(v=>txt(px(v)-8,153,v)).join('')+txt(300,153,'°C')+
    '<polyline fill="none" stroke="'+mint+'" stroke-width="1.6" points="'+Array.from({length:71},(_,i)=>{const x=2.3+i/100;return px(x)+','+py(1.78*x-.0442*x*x+.000557*x*x*x)}).join(' ')+'"/>'+
    rows.map(t=>dot(px(-t.Tice_C),py(+t.NaCl_eq_wt_pct),amber,3)).join('')+
    (r.NaCl_eq_wt_pct?'<circle cx="'+px(-r.Tice_C)+'" cy="'+py(+r.NaCl_eq_wt_pct)+'" r="6" fill="none" stroke="white"/>':''))
   return title(r.area+' · '+r.vein)+chart+p('Ice depression in °C. Gold dots show FLINCOR results. Mint line shows the Bodnar equation. Some points coincide.')+
    table([['Table line',r.line],['Reading',r.kind+' · n = '+r.n],['Size · µm',r.size_um],['Vapor · %',r.vapor_pct],['Th · °C',r.Th_C],['Mode · °C',r.mode_C],['Ice melt · °C',r.Tice_C],['Eutectic · °C',r.Te_C],['Reported · wt%',r.NaCl_eq_wt_pct],['Calculated · wt%',r.Bodnar_wt_pct],['Difference · pp',r.reported_minus_Bodnar],['Density · g/cm³',r.density_g_cm3],['Minimum · bar',r.Pmin_bar]])+
    warn('At −2.5 °C the table gives both 4.074 and 4.153 wt%. Rounded inputs and different calculations may matter. Salinity does not identify the dissolved ions.')+
    p(pdf('nat',185,'Table 4-18')+' · '+pdf('odp',4,'Equation 1')+' · '+csv(tab,'Source readings'))+
    p((['Chispas','Cerro Moro'].includes(r.area)?jump('growth/'+(r.area==='Chispas'?'E13':'E2'),'Compare textures'):jump('growth','Compare other areas'))+' '+jump('waters/183','Modern water'))
 })
 if(tab==='growth')return show(p('A deposit list can combine several generations. Look for a rim, a crosscutting vein or a preserved earlier texture.')+
   p(['E2','E3','E4','E5','E14'].map(k=>jump('growth/'+k,k)).join(' ')),'Relationship',data(tab),'event',t=>t.event+' · '+t.area+' · '+t.vein,'E5',r=>{
   const m=r.area==='Manantial Espejo'
   return title(r.area+' · '+r.vein)+p(esc(r.claim))+
    table([[r.claim==='Overlap'?'One fabric':'Earlier',r.first],[r.claim==='Overlap'?'Other fabric':'Later',r.second],['Basis',r.evidence]])+
    p(pdf(r.file,r.page,'p. '+r.locator)+' · '+csv(tab,'All relationships'))+
    (m?p('María vein · Primary two-phase inclusions in sphalerite homogenize to liquid at 140–197 °C. The reported ice-melt maximum is 12.28 wt% NaCl equivalent. The broader 0.35–6.54% range has no explicit single host in that sentence.')+
     p(csv('observations','Host and range ledger')+' · '+pdf('sch',5,'Generations')+' · '+pdf('sch',6,'Host and limits')+' · '+jump('annual/421','Mine question')):r.area==='Cerro Moro'?
     p(dep('559')+' '+jump('inclusions/12','Escondida inclusions'))+warn('No exact quartz pulse is named for the table row. Compare porous and compact bands in the same vein before attributing a chemical shift to oxidation.'):
     p(jump('inclusions/33','Stockwork quartz')))+p(go('scarp/bands/L02','Explore 54 other pattern candidates'))
 })
 if(tab==='waters')return show(p('233 records at 209 positions. A partial charge balance compares seven major ions. Adding reported carbonate brings 15 more records within ±5%. Missing or negative inputs stay out of the calculation.')+p(jump('waters/45','Palmar 2')+' '+jump('waters/183','Dique')),'Thermal water',data(tab),'objectid',t=>t.objectid+' · '+t.area+' · '+(t.nombre||t.id),'183',r=>{
  const bar=(l,v,y,c)=>txt(6,y+4,l)+line(106,y,255,y,'#273848',2)+(v!==''?line(180,y,180+Math.max(-70,Math.min(70,2*v)),y,c,6):'')+txt(260,y+4,v===''?'—':Number(v).toFixed(2)+'%',c)
  return title(r.nombre||r.id||r.area)+svg('Signed charge residual. The center is zero. Scale capped at 35 percent.',85,txt(6,13,'Partial charge residual',muted)+bar('Seven ions',r.residual_pct,36,amber)+bar('With CO₃',r.with_carbonate_pct,61,mint)+line(180,23,180,72,muted,1))+
   table([['Object / sample',r.objectid+' · '+r.id],['Area',r.area],['Type',r.tipo],['Year',r.fecha],['Coordinates',pos(r.lon,r.lat)],['Temperature °C',r.temperatura_c],['pH',r.ph],...['Na','K','Ca','Mg','Cl','SO4','HCO3','CO3'].map(k=>[k+' · mg/L',r[k.toLowerCase()+'_mgl']]),['Positive · meq/L',r.cations_meq_L],['Negative · 7 ions',r.anions_meq_L]])+
   (r.residual_pct===''?warn('No result. Check for a blank or a negative value, including the −0.1 Mg codes.'):'' )+warn('Modern thermal water. The screening threshold does not certify quality or establish the composition of an ancient fluid.')+
   p(esc(r.referencia))+geo+csv(tab,'Raw fields and charge screen')
 })
 const examples=[
  ['1','Pit 18 · specimen 3/56','Ontoev’s diagram places solid bismuthinite 3/56 at the stockwork. It does not identify the later sample Buk-4.','ont',4,'Fig. 2 · column 11'],
  ['2','Second-generation galena','Ontoev describes galena II in steep veins and also in the pit 18 stockwork, with quartz II, wolframite and sphalerite II. Bi reaches 7.61% and Ag 3.44% in galena II. Neither maximum is tied to the pit or to a shared grain.','ont',11,'pp. 144–145'],
  ['3','Trace the earlier study','Dobrovolskaya and colleagues cite the 1960 Geokhimiya article on Bi and Ag in Bukuka galena. The primary analytical table and collection register are still needed.','dob',10,'Bibliography · Ontoev and colleagues']
 ]
 if(tab==='archive')return show(p('Bukuka · a different host can record a different event.'),'Evidence',examples.map(([id,name,text,k,n,l])=>({id,name,text,k,n,l})),'id',t=>t.name,'2',r=>
  title(r.name)+p(esc(r.text))+p(pdf(r.k,r.n,r.l)+' · '+pdf('ont',12,'Solid inclusions')+' · '+csv('observations','Reported limits')+' · '+csv('pages','Page checks'))+warn('Solid inclusions cannot be used as fluid analyses. Pit 18 to the 2019 samples remains open.'))
}
