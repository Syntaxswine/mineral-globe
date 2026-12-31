function mantoView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=mantoData.urls,cache={}
 function data(k){
  const [fields,values]=mantoData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 areas',pairs:'Nearby pairs',plaka:'Plaka',quarries:'Mølland',events:'Growth order',contrasts:'Fluid changes',fluids:'Inclusions',workings:'Peru workings',earlier:'Earlier survey',units:'Units & pits',links:'USGS links'}
 const jump=(k,l,on=false)=>go('manto/'+k,l,on)
 const csv=(k,l)=>link(repo+'Manto-'+k+'.csv',l)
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
  const searchable=rows.length>=54
  const search=searchable?'<label class="obFind">Find a record<input id="mxQuery" type="search" placeholder="'+('Name, number or mineral')+'" autocomplete="off"></label><small id="mxCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const cap=Math.min(rows.length,80)
  let filtered=rows.slice(0,cap)
  if(!filtered.includes(current))filtered=[current,...filtered.slice(0,cap-1)]
  $('shBody').innerHTML='<section id="mantoPanel"><h3>Peru & fluid history</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('mxPick',label,filtered.map(t=>[t[key],name(t)]),current[key])+'</div><div id="mxRead"></div>'+p(link(repo+'Manto.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('mxPick')
  const report=n=>{if(searchable)$('mxCount').textContent=n+' of '+rows.length+' records'+(n>cap?' · showing '+cap+' · refine search':'')}
  report(rows.length)
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('mxQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(' ')))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    const found=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    report(found.length)
    filtered=found.slice(0,cap)
    sel.parentElement.parentElement.innerHTML=pick('mxPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('mxPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length){if(sel.selectedIndex<0)sel.selectedIndex=0;paint()}
    else $('mxRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('mxRead'),permalink=s=>p('<a href="#registers/manto/'+tab+'/'+esc(sel.value+s)+'">Direct link</a>')
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const site=r=>r.site?p(globe(r.site)):warn('Off globe · '+r.hold)
 const ref=(tab,id)=>jump(tab+'/'+id,id)
 const items=(key,s)=>s?s.split('|').map(v=>ref(key,v)).join(' · '):'—'
 const layer=(id,l)=>'<a href="#mineral-layers/overprint/'+esc(id)+'">'+esc(l)+'</a>'
 const local=r=>p(pdf(r.file.slice(0,-4),r.page,r.locator))
 const names={zinc:'Sphalerite + galena',carbonate:'Sphalerite + galena + rhodochrosite'}
 if(tab==='windows'){
  show(p('Can a list preserve a later event? Compare 1,730 localities against two published sequences. A mineral name can survive when its timing is lost.'),'Mineral Layers area',data(tab),'key',r=>r.key+' · '+r.place+' · '+r.focus,'L22',r=>{
   const a=data('pairs').filter(t=>t.area===r.key)
   const hits=data('hits').filter(t=>t.window===r.key)
   return title(r.place+' · '+r.sites+' locality lists')+
    p('Start with quartz and pyrite. Count lists that also report minerals from later stages in the Jackeline vein. These combinations can form in other settings.')+
    table([['Quartz + pyrite',r.ground],['Also tennantite',r.copper],['Also sphalerite + galena',r.zinc],['Also both + rhodochrosite',r.carbonate],['All six names',r.all_six]])+
    p(jump('events/crack','See the healed fracture')+' · '+jump('contrasts/Cu-2-Quartz','Test copper in quartz'))+
    title('A second question · oxidation')+
    table([['Pyrite + chalcopyrite',r.sulfides],['Also chalcanthite',r.salt]])+
    p(jump('events/salt','Where the order was observed'))+
    (r.salt!=='0'?p('The same 13 matches recur in L22 and L49. The paper names Hilarion. Two sulfate galleries at Plaka have nearly identical lists.')+p(jump('plaka','Compare the last name')):'')+
    (hits.some(t=>t.carbonate==='1')?p('Five-name lists · '+hits.filter(t=>t.carbonate==='1').map(t=>esc(t.record)+' · row '+t.row).join(' / ')):'')+
    title(r.pairs+' nearby comparisons · '+r.leads+' contrasts')+
    (a.length?p(a.map(t=>jump('pairs/'+t.key,t.positive+' / '+t.other+' · '+t.rule)).join('<br>')):p('No pair here changes one of the tested combinations while retaining its starting minerals.'))+
    (['L01','L06','L34'].includes(r.key)?p(jump('quarries','Follow the Mølland sketches')):'')+
    warn('No contrast passes both checks for separate locations and equal list lengths. An unlisted name remains unknown.')+
    p(layer(r.key,'Open Mineral Layers')+' · '+go('orebody/windows/'+r.key,'Other textures')+' · '+csv('hits','All locality tests'))+details(r,tab)
  })
 }
 if(tab==='pairs'){
  show(p('Seventeen contrasts reduce to ten distinct pairs. Six share coordinates. The other four have unequal list lengths.'),'List comparison',data(tab),'key',r=>r.area+' · '+r.positive+' / '+r.other+' · '+r.rule,'L22-8008-10476-zinc',r=>
   title(names[r.rule])+p('Both lists include quartz and pyrite. The first also reports the entire combination above.')+
   table([[r.positive+' · row '+r.row,r.name],[r.other+' · row '+r.other_row,r.comparison],['Full list lengths',r.length+' / '+r.other_n],['Separation',r.metres+' m']])+
   warn(+r.metres?'Check unequal sampling and the scale of each locality before testing an overprint.':'Shared coordinates cannot locate a front.')+
   (r.positive==='8008'?p(jump('plaka','Compare sulfate galleries')):'')+
   p(ref('windows',r.area)+' · '+layer(r.area,'See both on Earth')+' · '+jump('events/zinc','Why sphalerite is ambiguous'))+details(r,tab))
 }
 if(tab==='plaka'){
  const labels={'8008':'Adami No. 2 & others','10476':'Sulfate locality I','269588':'Sulfate locality II'}
  show(p('Plaka · Lavrion, Greece. The two sulfate lists differ by one name on each side. In the narrower globe vocabulary they coincide.'),'Compare complete MED lists',data(tab),'key',r=>labels[r.left]+' / '+labels[r.right],'10476-269588',r=>{
   const bar=(y,n,col,s)=>'<rect x="9" y="'+y+'" width="'+(n*2.7)+'" height="16" rx="2" fill="'+col+'"/>'+txt(9,y-5,s)
   return title(r.shared+' shared names · '+r.metres+' m')+
    svg('Shared names within each list',83,[r.left_n,r.right_n].map((n,i)=>bar(21+39*i,n,blue,labels[i?r.right:r.left]+' · '+n)+bar(21+39*i,r.shared,mint,'')).join(''))+
    p('Green marks shared names. Blue marks names reported on one side only.')+
    table([['MED rows',r.row_a+' / '+r.row_b],['Shared / union',(+r.similarity*100).toFixed(1)+'%'],['Same mapped list',+r.same_screen?'Yes':'No']])+
    [['Only in '+labels[r.left],r.left_only],['Only in '+labels[r.right],r.right_only],['Shared',r.common]].map(([l,t])=>'<details'+(t.length<30?' open':'')+'><summary>'+esc(l)+'</summary>'+p(esc(t.split('|').join(' · ')))+'</details>').join('')+
    p(r.selected?'The same comparison recurs in two areas. Adami groups multiple workings.':'The galleries are outside the original 174.5 m search. This follow-up stays separate from the 446 pairs.')+
    warn('Check original labels and repeat the mineral identifications at each wall. Shared reporting, hydration changes and genuinely different fluids remain possible.')+
    p(jump('events/adami','Adami specimens')+' · '+jump('events/salt','Hilarion oxidation')+' · '+jump('windows/L49','View L49'))+details(r,tab)
  })
 }
 if(tab==='quarries'){
  show(p('Mølland 12 and 13 · Norway. The nearest feldspar record lies 27.5 m from one point and 112.2 m from the other.'),'Follow the source trail',data(tab),'key',r=>r.locator,'Kjetevann',r=>
   title(r.locator)+p(esc(r.note))+p(link(u[r.file]+(r.page?'#page='+r.page:''),'Open original'))+
   warn('No numbered plan yet links these two workings. Test for calcite cutting albite only after matching locations and rock type.')+
   p(go('orebody/pairs/299409','See the original lists')+' · '+items('windows',r.windows))+details(r,tab))
 }
 if(tab==='events'){
  show(p('Look for the contact that fixes the order. Some captions document only where a specimen came from.'),'Observation or interpretation',data(tab),'key',r=>r.locality+' · '+r.first,'crack',r=>
   title(r.locality)+table([[r.key==='adami'?'Photo f':'Earlier',r.first],[r.key==='adami'?'Photo g':'Later',r.second]])+
   p(esc(r.method))+p(esc(r.note))+local(r)+
   (r.file==='fr2.pdf'?p(pdf('fr2',10,'Figure 2')+' · '+jump('fluids/241a_16','Sphalerite-hosted L2')+' · '+jump('contrasts','Compare fluids')):
    p(jump('plaka','Test Plaka')+' · '+jump('windows/L22','View L22')+' · '+csv('hits','Check MED 1936 and 8008')))+details(r,tab))
 }
 const unit=r=>r.table==='2'?'µg/g':r.field+'/Na'
 const host={sl:'Sphalerite',qz:'Quartz',carb:'Mn-carbonate'}
 const step={L1:'Early liquid',L2:'Later liquid',V:'Vapour'}
 const trail={S:'Secondary',PS:'Pseudosecondary',P:'Primary','S-boiling':'Secondary · boiling'}
 if(tab==='contrasts'){
  show(p('Jackeline vein · Peru. Compare equal-weight medians of printed assemblage means before (L1) and after (L2) the Zn–Pb stage. Keep the single vapour assemblage separate.'),'Element, scale and host',data(tab),'key',r=>r.field+' · '+unit(r)+' · '+r.host,'Cu-2-Quartz',r=>{
   const g=['L1','L2','V'],scale=Math.max(...g.map(k=>+r[k+'_high']),...g.map(k=>+r[k]),1e-9)
   const pos=x=>64+175*x/scale
   const bars=svg('Median and range after leaving one assemblage out',111,g.map((k,i)=>{
    const y=20+i*35,v=r[k],x=pos(+v),u=r[k+'_low'],w=r[k+'_high']
    return txt(4,y+4,k)+line(64,y,239,y,'#294457')+
     (v!==''?((u!==''?line(pos(u),y,pos(w),y,blue,6):'')+'<circle cx="'+x+'" cy="'+y+'" r="5" fill="'+(k==='L2'?amber:mint)+'"/>'):'')+txt(250,y+4,v||'—')
   }).join(''))
   const other=(k,h)=>jump('contrasts/'+r.field+'-'+k+'-'+h,h+' · '+(k==='2'?'mass':'ratio'))
   return title(r.field+' · '+unit(r)+' · '+r.host)+bars+
    p('Dots show medians. The blue span shows how far each median moves when any one reported value is removed.')+
    table(g.map(k=>[step[k],r[k+'_count']+' / '+r[k+'_of']+' reported']).concat([['After omissions',r.test]]))+
    p(other(r.table,r.host==='All'?'Quartz':'All')+(r.field==='Na'?'':' · '+other(r.table==='2'?'3':'2',r.host)))+
    (r.field==='Cu'?p('The vapour has more Cu per Na than any liquid, yet less Cu by mass than 241a_9-B. Its Na is just 500 µg/g. Check both scales.'):'')+
    warn('Only numerical means enter this comparison. A limit or missing result can change which rows contribute. Fewer than three means in either liquid group is marked sparse. This is a sensitivity check, not a confidence interval.')+
    g.map(k=>r[k+'_ids']?p(k+' · '+items('fluids',r[k+'_ids'])):'').join('')+
    p(pdf('fr2',r.table==='2'?7:9,'Table '+r.table)+' · '+jump('events/zinc','Stage evidence'))+details(r,tab)
  })
 }
 const display=c=>{
  if(!c.value)return c.kind+(c.n?' · n '+c.n:'')
  return (c.kind==='Less than'?'<':'')+c.value+(c.alternate?' ('+c.alternate+')':'')+(c.sd?' ± '+c.sd:'')+(c.n?' · n '+c.n:'')
 }
 if(tab==='fluids'){
  show(p('KMO-7-241 · Jackeline vein, 200 m below surface. Each row summarizes an assemblage. The authors report 194 temperature measurements and 105 laser analyses.'),'Assemblage',data(tab),'key',r=>r.key+' · '+r.group+' · '+host[r.host],'241a_16',r=>{
   const a=data('cells').filter(t=>t.fia===r.key)
   const grid=n=>table(a.filter(t=>t.table===n).map(t=>[n==='1'?t.field+' · '+t.units:n==='2'?t.field:t.units,display(t)]))
   return title(r.key+' · '+step[r.group])+
    p(host[r.host]+' · '+trail[r.trail]+(r.pressure_basis?' · '+r.pressure_basis+' pressure':''))+
    p(pdf('fr2',6,'Table 1 · row '+r.row))+grid('1')+
    p('Th is the homogenization temperature. Parentheses show the assumption of 1.6 mol% CO₂ or its salinity result. Uncertainties are one standard deviation.')+
    (r.key==='241_1_3-G'?warn('The bold 53 ± 26 bar lies outside the 39–47 bar range on PDF 11 by its central value. Both are retained.'):'')+
    (r.host==='sl'?warn('PDF 13 describes Cu below 50 µg/g below 260 °C. Both sphalerite-hosted means exceed 50. Compare their counts and uncertainties.'):'')+
    (r.assay?title('LA-ICP-MS · µg/g')+p(pdf('fr2',7,'Table 2 · row '+r.assay)+' · '+pdf('fr2',5,'Method and salinity standard'))+grid('2')+
     p(pdf('fr2',9,'Table 3 · row '+r.assay+' · printed ratios'))+grid('3')+
     warn('Counts vary by field. Printed ratios may differ from dividing two rounded means. A blank says nothing about absence.'):
     p('No elemental row in Tables 2 or 3.'))+
    p(jump('contrasts','Compare stages')+' · '+jump('events/late','Timing')+' · '+csv('cells','Cell locations & counts'))+details(r,tab)
  })
 }
 const os=u['osmin.json'].split('/layers')[0]
 const obj=(r,n)=>p(link(os+'/'+n+'/'+r.oid,'OSINERGMIN · layer '+n+' · object '+r.oid))
 if(tab==='workings'){
  show(p('Peru · 6,043 legacy IDs across two MINEM inventories. Only 3,163 working records pass the 2025 type and location checks.'),'Legacy ID · district',data(tab),'key',r=>r.key+' · '+r.unit+' · '+r.district,'PEL-2194',r=>
   title(r.unit+' · '+r.edition)+[24,25].map(y=>r['page'+y]?p(pdf('book'+y,r['page'+y],'20'+y+' · PDF '+r['page'+y]+' · row '+r['row'+y])+' · '+esc(r['description'+y])):'').join('')+
   table([['Changed fields',r.changes||'None compared or detected'],['WGS84 · zone '+r.zone+'S',r.east+' E · '+r.north+' N'],['District at point',r.district+' · '+r.ubigeo],['Other IDs at point',r.coincident]])+
   site(r)+p('The original ID can persist across a change of description. A liability listing does not establish current production.')+
   p(csv('returns','Both PDF readings')+' · '+jump('earlier','Compare older survey'))+details(r,tab))
 }
 if(tab==='earlier'){
  show(p('Peru · earlier inventory. Of 7,743 features, 305 historical working records pass the checks. Near matches stay separate.'),'OSINERGMIN · object',data(tab),'key',r=>r.key+' · '+r.unit+' · '+r.work,'PEH-7',r=>
   title(r.unit+' · '+r.work)+obj(r,25)+table([['Modified',r.modified],['Reported',r.situation+' · '+r.state],['District named',r.reported_district],['At point',r.district+' · '+r.ubigeo],['Later IDs within 25 m',r.near25],['Within 250 m',r.near250]])+
   (r.near_id?p('Nearest within 250 m · '+ref('workings','PEL-'+r.near_id)+' · '+r.near_m+' m'):'')+
   (r.similar_id?p('Same name and type · '+ref('workings','PEL-'+r.similar_id)+' · '+r.similar_m+' m'):'')+
   site(r)+p('We withhold records within 25 m of any later entry or within 250 m of the same normalized name and type.')+details(r,tab))
 }
 if(tab==='units'){
  show(p('Peru · 122 production points and 252 outlines. For polygons the marker lies inside the recorded area. A pit, a unit and an entrance may all describe one operation.'),'Production unit, area or pit',data(tab),'key',r=>r.key+' · '+r.name+' '+r.pit,'PEU-16',r=>{
   const entries=data('links').filter(t=>t.candidate===r.key)
   return title(r.name+(r.pit?' · '+r.pit:''))+obj(r,r.layer)+
    table([['Recorded stage',r.state],['Updated',r.date],['Material',r.material],['Listed minerals',r.minerals],['Location',r.district+' · '+r.department],['Named district',r.named_district],['Area · ha',r.ha],['Outline',r.topology||'Point'],['Original issue',r.reason]])+
    (r.reported||r.inside?p('Name or code · '+items('units',r.reported)+'<br>Point inside · '+items('units',r.inside)+'<br>Entire pit covered · '+items('units',r.whole)):'')+
    (r.key==='PEU-16'?warn('The Morococha point falls inside Toromocho. The matching name belongs to another polygon. No sample has been pinned here.')+p(jump('events/crack','Read the district vein evidence')):'')+
    site(r)+p(entries.map(t=>jump('links/'+t.key,t.facility+' · '+t.commodity)).join(' · '))+details(r,tab)
  })
 }
 if(tab==='links'){
  show(p('Peru · 15 additional USGS facility IDs pass the operation checks, covering 30 commodity entries. The link applies only to the production unit.'),'Yearbook match or hold',data(tab),'key',r=>r.facility+' · '+r.name+' · '+r.commodity+' '+r.candidate,'FAC_PER0020_01-PEU-64',r=>
   title(r.name+' · '+r.commodity)+table([['Facility',r.facility],['USGS record',r.record],['Division',r.division],['Operator',r.operator],['Candidate',r.unit],['Listed holder',r.listed_holder],['Decision',r.result]])+
   p(items('units',r.candidate)+' · '+items('units',r.outline))+(r.site?p(globe(r.site)):warn('No placement from this comparison.'))+
   p(link(repo+'Yearbook.csv','Yearbook rows'))+details(r,tab))
 }
}
