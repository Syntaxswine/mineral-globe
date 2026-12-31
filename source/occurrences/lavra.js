function lavraView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=lavraData.urls,cache={}
 function data(k){
  const [fields,values]=lavraData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:"54 areas",field:"Six contrasts",pairs:"List comparison",events:"Growth evidence",inclusions:"São Jorge fluids",models:"FLINCOR",titles:"Brazil titles",groups:"Group files",juruti:"Juruti"}
 const jump=(k,l,on=false)=>go('lavra/'+k,l,on)
 const csv=(k,l)=>link(repo+'Lavra-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>=40
  const search=searchable?'<label class="lvFind">Find a record<input id="lvQuery" type="search" placeholder="'+(tab==='groups'?'Group number, e.g. 950.734':'Name, number or mineral')+'" autocomplete="off"></label><small id="lvCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const cap=['titles','groups'].includes(tab)?80:rows.length
  let filtered=rows.slice(0,cap)
  if(!filtered.includes(current))filtered=[current,...filtered.slice(0,cap-1)]
  $('shBody').innerHTML='<section id="lavraPanel"><h3>Field checks & Brazil</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('lvPick',label,filtered.map(t=>[t[key],name(t)]),current[key])+'</div><div id="lvRead"></div>'+p(link(repo+'Lavra.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('lvPick')
  const report=n=>{if(searchable)$('lvCount').textContent=n+' of '+rows.length+' records'+(n>cap?' · showing '+cap+' · refine search':'')}
  report(rows.length)
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('lvQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(' ')))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    const found=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    report(found.length)
    filtered=found.slice(0,cap)
    sel.parentElement.parentElement.innerHTML=pick('lvPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('lvPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length){if(sel.selectedIndex<0)sel.selectedIndex=0;paint()}
    else $('lvRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('lvRead'),permalink=s=>p(link('#registers/lavra/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const nav=(k,s)=>jump(k,s)
 const win=r=>nav('windows/'+r.area,r.area+' · area')
 const field=k=>data('field').find(t=>t.key===k)
 const site=k=>nav('titles/'+k,k)
 const source=r=>r.page?link(u[r.file]+'#page='+r.page,r.locator+' ↗'):link(u[r.file],r.locator+' ↗')
 const lists=r=>table([['Other names shared',r.full_shared||'None'],['Extra names · A / B',r.left_only+' / '+r.right_only],['Mapped in both',r.shared||'None'],['Mapped only in A',r.a||'None'],['Mapped only in B',r.b||'None']])
 const rows=data('pairs')
 const controls=[['Same parent','within'],['Equal full lengths','matched'],['Equal mapped lengths','balance'],['Both equal','joint'],['Both + 3 shared¹','distinct']]
 function ladder(r){
  const t=controls.map(([l,k])=>[l,+r[k+'_n'],+r[k+'_change']])
  const denom=Math.max(+r.pairs,1)
  return svg('Pair counts and one-sided reports',201,txt(7,16,'Pairs')+txt(239,16,'Total',mint)+txt(286,16,'Split',amber)+[['All pairs',+r.pairs,+r.contrasts],...t].map(([l,n,c],i)=>{
   const y=37+28*i
   return txt(7,y,l)+line(148,y-4,232,y-4,'#243c4b',7)+(n?line(148,y-4,148+n*84/denom,y-4,mint,7):'')+(c?line(148,y-4,148+c*84/denom,y-4,amber,7):'')+txt(240,y,n,mint)+txt(290,y,c,amber)
  }).join(''))
 }
 if(tab==='windows'){
  show(p('Can the same contrast be seen in two mineral lists? Compare full MED names with the smaller set that Mineral Layers maps directly.'),'Area · target',data(tab),'key',r=>r.key+' · '+r.place+' · '+r.focus,'L06',r=>{
   const matches=rows.filter(t=>r.key===t.area),six=matches.filter(t=>field(t.key))
   return title(r.place+' · '+r.focus)+ladder(r)+p('Split means only one list reports the target. After matching the locality name after the first comma, compare the lengths of the other lists separately, then require both tests.')+
    p('¹ Also require three shared mapped names and different coordinates. Equal length can hide entirely different minerals.')+
    (six.length?p(six.map(t=>nav('field/'+t.key,field(t.key).site)).join(' ')):warn(matches.length?'No split here passes the full-length and locality tests.':'No close MED pair here entered this comparison. This area remains open.'))+
    (matches.length?p(nav('pairs/'+matches[0].key,'Inspect a pair')):'')+
    p('Across 54 areas, 6 of 118 full-length matches split. Three splits remain in 99 matches under both tests. Requiring three shared mapped names at distinct positions leaves '+nav('pairs/L04-100633-100638','one pair')+', with neither listing phlogopite.')+
    p('<a href="#mineral-layers/overprint/'+esc(r.key)+'">See on globe</a>'+' '+go('tarn/windows/'+r.key,'Repeated contrasts')+' '+csv('windows','All counts'))
  })
 }
 if(tab==='field'||tab==='pairs'){
  const review=tab==='field'
  show(p(review?'Six close pairs share a locality suffix and equally long lists of other MED names. What survives a return to the older records?':'The order is A then B. For a one-sided report, A lists the target. The original catalogue rows and the filtered names are retained separately.'),
   review?'Field check':'Full and mapped names',data(tab),'key',r=>review?r.site+' · '+r.verdict:r.area+' · '+r.left.split(',')[0]+' / '+r.right.split(',')[0],'L06-189638-189641',v=>{
    const r=rows.find(t=>t.key===v.key),q=field(r.key)
    const card=title(r.focus+' · '+r.metres+' m')+p('A · '+esc(r.left)+'<br>B · '+esc(r.right))+p(esc(r.report==='contrast'?'Reported only at A':r.report)+' · MED rows '+r.left_row+' / '+r.right_row)
    const more=r.key==='L06-189638-189641'?p('The directions broadly agree. '+data('offsets').map((t,i)=>'Nos. '+(i+2)+'–'+(i+3)+' · '+esc(t.survey)+' in print, '+t.metres+' m at '+t.bearing+'° on the map.').join(' '))+
     p(pdf('ivel',11,'Entry 12 continued')+' '+nav('events/green','Follow the feldspar')+' '+csv('offsets','Offsets')):''
    return card+(review?title(v.verdict)+p(esc(v.observation))+warn(v.limit)+p(esc(v.test))+p(source(v))+more+
     (['L06-32604-189643','L06-189636-189637','L01-189696-223811'].includes(r.key)?p(go('karoo/field/'+r.key,'Earlier field check')):''):'')+
     lists(r)+p(win(r)+' '+(review?nav('pairs/'+r.key,'Compare lists'):q?nav('field/'+r.key,'Open field check'):'')+' '+go('tarn/pairs/'+r.key,'Full list test'))+
     warn('Unlisted means unreported. Co-occurrence does not establish growth order or shared fluid.')+details(v,tab)
  })
 }
 if(tab==='events'){
  const events=data(tab)
  show(p('Follow the observation, its interpretation and what the same source leaves open.'),'Observation',events,'key',r=>r.place+' · '+r.label,'green',r=>{
   const i=events.indexOf(r),more=events[i+1]
   return title(r.place+' · '+r.label)+p(esc(r.observation))+title('Interpretation')+p(esc(r.interpretation))+warn(r.limit)+p(source(r))+
    (more?p(nav('events/'+more.key,'Next · '+more.label)):'')+
    p(r.place==='Iveland'?nav('field/L06-189638-189641','Frøyså lists')+' '+pdf('ivel',36,'Interpretation, p. 246')+' '+pdf('ivel',101,'Plate'):
      r.place==='São Jorge'?nav('inclusions/IF-67','Quartz inclusions')+' '+pdf('uf3',61,'Paragenesis §5.4'):link(repo+'Bukuka-trace.csv','Pit 18 evidence'))+details(r,tab)
  })
 }
 const num=s=>+s.replace(',','.')
 if(tab==='inclusions'){
  const all=data(tab)
  function salts(r){
   const points=all.filter(t=>t.wt_NaCl_eq).map(t=>{
    const x=22+num(t.wt_NaCl_eq)*12,y=t.fluid==='Aqueous'?46:96
    return '<circle cx="'+x+'" cy="'+y+'" r="3" fill="'+(y===46?mint:blue)+'" fill-opacity=".7"/>'+(r===t?'<circle cx="'+x+'" cy="'+y+'" r="7" stroke="'+amber+'" stroke-width="2" fill="none"/>':'')
   })
   return svg('Printed salinity by fluid type, in weight percent NaCl equivalent',139,txt(12,20,'Aqueous · 24',mint)+txt(12,70,'Aqueous–carbonic · 8',blue)+
    [46,96].map(y=>line(22,y,322,y,'#415665',1)).join('')+points.join('')+[0,5,10,15,20,25].map(v=>txt(18+v*12,121,v,amber)).join(''))
  }
  show(p('São Jorge gold deposit, Pará · vein quartz. Borges used a Linkam THMSG600 stage. Primary and pseudosecondary inclusions dominate the work, with secondary inclusions for comparison.'),'Annex 2 · reading',all,'key',r=>r.key+' · '+r.fluid+' · '+r.audit,'IF-67',r=>{
   const aq=r.fluid==='Aqueous',key=r.wt_NaCl_eq,model=data('models').filter(t=>t.candidates.split('|').includes(r.key))
   return title(r.key+' · '+r.fluid)+salts(r)+p('wt% NaCl equivalent · points can coincide. The ring marks the selected value when reported.')+
    table([['Ice melt °C',r.Tfg_C],['Total Th °C',r.Th_total_C],...(aq?[['ρ Zang & Frantz',r.rho_ZF],['ρ Brown & Lamb',r.rho_BL]]:[['CO₂ melt °C',r.TfCO2_C],['CO₂ Th °C',r.ThCO2_C],['Clathrate melt °C',r.TfClat_C],['ρ (g/cm³)',r.rho]]),
     ['Printed wt%',key],['Calculated',r.recalculated],['Printed − calculated',r.delta]])+
    p(esc(r.audit)+(key?' · '+(aq?'Ice depression · Bodnar (1993)':'Clathrate melt · equation credited to Bozzo et al. (1986)'):'')+' · '+pdf('uf3',r.page,'Annex 2 p. '+r.printed+' · line '+r.line))+
    (key?p(pdf('uf3',aq?70:72,'Equation')+' '+(model.length?model.map(m=>nav('models/'+m.key,'Compare '+m.key)).join(' '):aq?'':nav('models/C5','Check possible rounding'))):'')+
    warn('Dashes preserve empty cells. Density is in g/cm³. Salinity is an equivalent inferred from a phase change. No row identifies an individual ion assay, growth zone or gold generation.')+
    p(pdf('uf3',24,'Method')+' '+pdf('uf3',67,'Host')+' '+pdf('uf3',70,'Population')+' '+nav('events/mix','Gold and mixing'))+details(r,tab)
  })
 }
 if(tab==='models'){
  show(p('São Jorge · Table 2. FLINCOR 1.4 with Brown & Lamb (1989). Seven unnamed model columns are compared to eight clathrate readings.'),'Model column',data(tab),'key',r=>r.key+' · '+r.salt+' wt%','C5',r=>{
   const hits=r.candidates?r.candidates.split('|'):[]
   return title('Column '+r.key.slice(1)+' · model output')+
    table([['X H₂O / CO₂ / NaCl',[r.X_H2O,r.X_CO2,r.X_NaCl].join(' / ')],['Sum of X',r.closure],['NaCl mole fraction row',r.mol_fraction_NaCl],['NaCl molarity row',r.molarity_NaCl],['Clathrate melt °C',r.cl],['CO₂ Th °C',r.th_co2],['wt% equivalent',r.salt],['Density g/cm³',r.rho]])+
    p('Require the same clathrate and CO₂ temperatures and salinity rounded to two decimals. '+(hits.length?hits.map(s=>nav('inclusions/'+s,s)).join(' '):'No exact match. '+nav('inclusions/IF-67','IF-67')+' has matching temperatures but 6.9746 rounds to 6.97.'))+
    warn('No sample numbers are printed. Columns 1 and 4 match the same two candidates. Keep both NaCl fraction rows separate until their bases are established.')+
    p(pdf('uf3',73,'Table 2')+' '+nav('inclusions/IF-97','Missing CO₂ Th'))+details(r,tab)
  })
 }
 const ref=r=>p(link(u[r.first_file],r.first+' · row '+r.first_row)+' → '+link(u[r.last_file],r.last+' · row '+r.last_row))
 const groupKey=k=>'G'+k.replace(/[./]/g,'-')
 const groupJump=k=>nav('groups/'+groupKey(k),k)
 const feesTitle=t=>title(t.substance+' · '+t.unit+' · '+t.rows+' payments')
 if(tab==='titles'){
  const gloss=new Map(data('gloss').map(t=>[t.original,t.english]))
  const kind={lav:'Mining concession',lic:'Licensing',pub:'Extraction registration',plg:'Garimpo permit'}
  show(p('Brazil · search ANM process, municipality, state or substance. Includes 3,117 held polygons. The map uses one point inside each accepted title.'),'Title polygon',data(tab),'key',r=>r.display+' · '+r.uf+' · '+(r.municipality||'Check location')+' · '+(gloss.get(r.material)||r.material),'ANB-850010-1991',r=>{
   const fees=r.hold?[]:data('receipts').filter(t=>t.key===r.key)
   const links=data('links').filter(t=>t.related===r.display&&t.decision==='Group file')
   return title(r.display+' · '+kind[r.kind])+(r.hold?warn('Off globe · '+r.hold):p(globe(r.key)+' · Title interior only'+(+r.shared>1?' · '+r.shared+' records here':'')))+
    table([['SIGMINE',r.material],['Title substances',r.substances],['State on file',r.uf],['Point in',r.municipality+' '+r.state+' '+r.mun_code],['Longitude / latitude',r.lon+' / '+r.lat],['Registered ha',r.ha],['Calculated ha',r.computed_ha]])+
    p(link(u['br.html'],'SIGMINE FID '+r.fid)+' · '+(r.title_row?link(u[r.kind+'.csv'],'SCM row '+r.title_row):'No unique title row')+' · '+link(u['mun.html'],'IBGE 2024'))+
    (links.length?p('Related group files · '+links.map(t=>groupJump(t.group)).join(' ')):'')+
    (r.hold?'':fees.length?fees.map(t=>feesTitle(t)+p(t.substance===r.material?'Mapped material':'Compare with listed materials')+ref(t)+p('Last row · '+esc(t.example_quantity+' '+t.unit)+' · R$ '+esc(t.example_paid_BRL))).join(''):warn('No qualifying direct payment match. Extraction status remains open.'))+
    warn('Dates are payment months. A matched material and municipality cannot establish a specific pit or present activity.')+
    p(csv('areas','Titles & holds')+' · '+csv('receipts','Payment checks')+' · '+csv('gloss','Translations'))
  })
 }
 const jur='950.734/2009'
 if(tab==='groups'){
  const groups=[...new Set(data('links').filter(r=>r.decision==='Group file').map(t=>t.group))].map(group=>({key:groupKey(group),group}))
  show(p('Brazil · 461 ANM process files with group requests and qualifying associations. A relationship can be recorded years before an approval.'),'Group number',groups,'key',r=>r.group,groupKey(jur),r=>{
   const members=data('links').filter(t=>t.group===r.group&&t.decision==='Group file'),fees=data('grouped').filter(t=>t.group===r.group)
   return title(r.group+' · '+members.length+' associations')+p(link(u['micro.html'],'SCM · Processo row '+members[0].process_row))+
    (r.group===jur?p(nav('juruti/Group','See the Juruti timeline')):'')+
    p(members.map(t=>(t.site?site(t.site):esc(t.related))+' · '+esc(t.associated)+' · row '+t.association_row).join('<br>'))+
    warn('ProcessoAssociacao rows connect files. Payments below stay at group scale. No member receives a copy.')+
    (fees.length?fees.map(t=>feesTitle(t)+p(esc(t.municipality+' · '+t.state+' · '+t.code))+ref(t)).join(''):p('No matching positive group payments with quantity, material and unit.'))+
    p(csv('links','All links & holds')+' · '+csv('grouped','Group payments'))
  })
 }
 if(tab==='juruti'){
  const shapes=data('shapes'),members=shapes.slice(0,3),group={key:'Group',process:'950734/2009'}
  const tracks=members.concat(group).map(t=>({...t,items:data(tab).filter(s=>s.process===t.process).sort((a,b)=>a.period.localeCompare(b.period))}))
  function chart(k){
   const palette=[mint,blue,'#dfbaff',amber]
   const poly=shapes.slice(0,4).map((s,i)=>'<path d="'+s.path+'" fill="'+palette[i]+'" fill-opacity="'+((k===s.key||i===3) ? .78 : .18)+'" stroke="'+palette[i]+'" stroke-width="'+(i===3?2:1)+'"/>').join('')
   const x=d=>99+((+d.slice(0,4)-2009)*12+ +d.slice(5)-1)*1.06
   return svg('Juruti concessions and payment months by filing number',287,poly+txt(28,78,'850011')+txt(118,79,'808954')+txt(234,77,'850010')+
    txt(11,143,'Payment months · 2009–2026')+tracks.map((t,i)=>{
     const y=164+24*i
     return txt(10,y+4,t.process.slice(0,6),palette[i])+line(99,y,326,y,'#22384a',8)+[...new Set(t.items.map(v=>v.period))].map(s=>line(x(s),y-5,x(s),y+5,palette[i],1)).join('')
    }).join('')+[2009,2014,2019,2024].map(v=>txt(x(v+'-01')-10,268,v)).join(''))
  }
  show(p('Juruti bauxite · Pará. Three title histories give way to a single group number. Choose a filing to see the months and underlying rows.'),'ANM process',tracks,'key',r=>r.process,'Group',r=>{
   const first=r.items[0],last=r.items.at(-1)
   return title(r.process+' · '+r.items.reduce((n,t)=>n+(+t.rows),0)+' CFEM rows')+chart(r.key)+
    p((r.key==='Group'?groupJump(jur):site(r.key))+' · '+first.period+' to '+last.period+' · '+csv('juruti','Every month & row'))+
    p('The association dates to June 2009. The October 2021 notice identifies GM 287. All three individual series end that month and the group begins in November.')+
    p(pdf('board',11,'Decision §2.3.2')+' · '+pdf('protocol',1,'GM 287')+' · '+pdf('yr',11,'USGS · Juruti'))+
    title('Why keep both boundaries?')+
    table(members.map(t=>[t.process+' · ha',t.geodesic]).concat([['Intersection · ha',shapes[3].geodesic],['Union · ha',shapes[4].geodesic],['SLR net · ha','29,410']]))+
    p('The narrow amber line highlights the overlap. SLR’s rounded totals imply 16 ha. The later polygons intersect over 38.05 ha. The affected pair agrees. The extent remains open.')+
    warn('Title outlines are administrative. They do not locate individual workings. Payment months cannot establish when ore was extracted.')+
    p(pdf('jur',43,'SLR §4.2')+' · '+pdf('jur',46,'Table 3-1 note 3')+' · '+csv('shapes','Area checks'))
  })
 }
}
