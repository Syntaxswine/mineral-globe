function tarnView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=tarnData.urls,cache={}
 function data(k){
  const [fields,values]=tarnData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"windows":"54 areas","aligned":"Three markers","pairs":"All pairs","evidence":"Field evidence","gas":"Gakara gases","isotopes":"Isotopes","thermal":"Rwanda salinity","trace":"Rwanda metals","rwanda":"Rwanda mines","burundi":"Burundi permits"}
 const jump=(k,l,on=false)=>go('tarn/'+k,l,on)
 const csv=(k,l)=>link(repo+'Tarn-'+k+'.csv',l)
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
  const search=searchable?'<label class="tnFind">Find a record<input id="tnQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="tnCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="tarnPanel"><h3>Overprint comparisons</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('tnPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="tnRead"></div>'+p(link(repo+'Tarn.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('tnPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('tnQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape','path','cell_hash','row_hash','wkb_sha256'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('tnCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('tnPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('tnPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('tnRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('tnRead'),permalink=s=>p(link('#registers/tarn/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
   if(tab==='aligned'||(tab==='windows'&&+r.within)){
    $('tnGap').oninput=e=>{
     $('tnMax').textContent=e.target.value
     $('tnResult').innerHTML=sensitivity(r,+e.target.value)
    }
   }
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const by=(k,f='key')=>{
  const index=new Map()
  for(const r of data(k)){
   if(!index.has(r[f]))index.set(r[f],[])
   index.get(r[f]).push(r)
  }
  return id=>index.get(id)||[]
 }

 const study=(k,l)=>'<a href="#mineral-layers/overprint/'+esc(k)+'">'+esc(l)+'</a>'
 const open=(k,n,l)=>link(u[k]+(n?'#page='+n:''),l)
 const mark=['L01','L06','L34'],short=s=>s.split(', ')[0]
 const parents=k=>jump('windows/'+k,k+' · area')
 const compare=()=>p(jump('aligned/D144232-189638','Split at Frøyså')+' '+jump('aligned/D14152-189693','Together at Katterås')+' '+jump('aligned/D32604-189643','One change at Ljosland'))

 function sensitivity(t,limit){
  const joint=tab==='aligned'
  const pairs=joint?data('aligned'):data('pairs').filter(r=>r.area===t.key&&+r.within)
  const gap=r=>joint?Math.abs(r.other_A-r.other_B):+r.gap
  const eligible=pairs.filter(r=>gap(r)<=limit)
  const changes=eligible.filter(r=>joint?r.mode!=='No contrast':r.report==='contrast')
  const any=name=>changes.filter(r=>r.mode===name)
  const examples=joint?[any('Together')[0],any('Split')[0],any('Single')[0]].filter(Boolean):changes.slice(0,3)
  return p('<b>'+eligible.length+' of '+pairs.length+' pairs</b> · '+changes.length+' with differences in '+(joint?'the markers':'the focus mineral'))+
   (joint?p(any('Together').length+' together · '+any('Split').length+' split · '+any('Single').length+' single'+(gap(t)>limit?' · Current pair outside limit':' · Current pair included')):'')+
   (examples.length?p(examples.map(r=>jump((joint?'aligned/':'pairs/')+r.key,joint?r.mode+' · '+short(r.parent):short(r.left))).join(' · ')):'')
 }
 function slider(t){
  const joint=tab==='aligned'
  if(!joint&&!+t.within)return ''
  const max=joint?Math.max(...data('aligned').map(r=>Math.abs(r.other_A-r.other_B))):5
  return '<div class="tnLimit"><label for="tnGap">Maximum list length difference <output id="tnMax" for="tnGap">0</output></label>'+
   '<input id="tnGap" type="range" min="0" max="'+max+'" value="0" step="1">'+
   '<div id="tnResult" aria-live="polite">'+sensitivity(t,0)+'</div>'+
   '<small>Exclude '+(joint?'all three markers':'the focus mineral')+' first. Zero means equal counts, which can still hide different names. '+csv('balance','Thresholds')+'</small></div>'
 }
 function counts(t){
  let a=Number(t.both),b=Number(t.changed),c=Number(t.neither),total=a+b+c
  if(!total)return ''
  const layers=[['Both list it',a,mint],['One lists it',b,amber],['Neither lists it',c,blue]]
  return svg('Microcline, muscovite and quartz in both lists. '+layers.map(([s,n])=>s+' '+n).join(', '),126,
   txt(12,20,'Shared trio  ·  '+total+' pairs')+layers.map(([s,n,c],i)=>txt(12,48+i*28,s)+
     line(128,44+i*28,288,44+i*28,'#233741',10)+line(128,44+i*28,128+160*n/total,44+i*28,c,10)+txt(301,48+i*28,n,c)).join(''))
 }
 if(tab==='windows')show(p('Where does the same contrast repeat? Compare nearby pairs within the same catalogue grouping. Both lists must share at least three other minerals.'),'Candidate area',data(tab),'key',r=>r.key+' · '+r.focus+' · '+r.place,'L06',t=>{
  const id=t.key
  const links=t.clean?t.clean.split('|').map(k=>jump('pairs/'+k,short(data('pairs').find(t=>t.key===k).left))).join(' · '):''
  return title(t.place+' · '+t.focus)+
   (+t.repeated?p('The most widespread shared trio is '+esc(t.top.split(' | ').join(', '))+'. The focus mineral differs between lists in '+t.max_groups+' named groups with this trio.')+counts(t)+
    p('L01, L06 and L34 use these same 52 pairs. Only three differ by one mineral across the full lists.')+compare():
     warn(+t.different?'No shared trio recurs in contrasts under two different group names.':+t.contrasts?'All contrasts cross catalogue group names.':+t.pairs?'No close pair contrasts on this mineral.':'No eligible pair within 174.5 m. The original spatial lead remains open.'))+
   slider(t)+table([['Pairs within 174.5 m',t.pairs],['Focus contrasts',t.contrasts],['Same group · all',t.within],['Same group · contrasts',t.different],['Groups with contrasts',t.parents],['Distinct shared trios in contrasts',t.combos],['Trios repeated across groups',t.repeated],['Focus alone differs',t.exact]])+
   (links?p('Inspect the one-mineral differences · '+links):'')+
   warn('A group is the text after the first comma. It may cover several workings. Unlisted minerals could be unreported.')+
   p(study(id,'Return to the pattern')+' · '+go('rutile/windows/'+id,'Independent pairs')+' · '+(t.examples?jump('pairs/'+t.examples.split('|')[0],'First contrast')+' · ':'')+csv('repeat','All repeated trios'))
 })
 const matrix=t=>{
  const rows=[['Zircon',t.zircon],['Monazite-(Ce)',t.monazite],['Spessartine',t.spessartine]]
  return svg(rows.map(([s,x])=>s+' · '+x).join(', '),155,txt(12,20,'Catalogue reports')+txt(222,20,'A',mint)+txt(287,20,'B',amber)+
   rows.map(([s,x],i)=>txt(12,50+i*26,s)+['A','B'].map((a,j)=>'<circle cx="'+(226+65*j)+'" cy="'+(46+i*26)+'" r="6" fill="'+([a,'Both'].includes(x)?(j?amber:mint):'none')+'" stroke="'+(j?amber:mint)+'"/>').join('')).join('')+
   txt(12,135,'Other names on one side')+txt(221,135,t.other_A,mint)+txt(286,135,t.other_B,amber))
 }
 if(tab==='aligned')show(p('Both localities list microcline, muscovite and quartz. Compare the same pair across three Mineral Layers candidates.'),'52 pairs · 64 records',data(tab),'key',t=>t.mode+' · '+short(t.A)+' / '+short(t.B),'D144232-189638',t=>{
  const exact=+t.other_A + +t.other_B===0&&t.mode==='Single'
  const notes={'Split':'The two extra markers occur on opposite lists.','Together':'One list contains both extra markers.','Single':'One of the three markers differs.','No contrast':'These three markers agree.'}
  return title(short(t.parent)+' · '+t.metres+' m')+table([['A · '+t.first,short(t.A)],['B · '+t.second,short(t.B)]])+matrix(t)+
    p('Filled means listed. Open means unlisted. '+notes[t.mode])+
    (exact?p('All other names match. '+go('karoo/field/'+(t.zircon==='A'||t.zircon==='B'?t.L01:t.L06),'Read the 1935 field record')):'')+
    p(mark.map((k,i)=>jump('pairs/'+t[k],['Zircon','Monazite','Spessartine'][i])).join(' · '))+
    warn('A and B follow locality ID order. Neither direction implies earlier growth. No pair with two marker changes has identical remaining lists.')+
    slider(t)+p('Across all 52 pairs, the side with two extra markers also lists at least four more minerals in all seven cases. Richer reporting and a geological difference can look alike.')+compare()+p(jump('evidence/NYARU','What would replacement look like?')+' · '+csv(tab,'Aligned records'))
 })
 if(tab==='pairs')show(p('The original pair screen retains both contrasts and controls. Within each pair, the shared list excludes its focus mineral.'),'Area and pair',data(tab),'key',t=>t.area+' · '+t.report+' · '+short(t.left)+' / '+short(t.right),'L06-32604-189643',t=>{
  const joint=data('aligned').find(x=>x[t.area]===t.key)
  const field=['L06-32604-189643','L06-189636-189637','L01-189696-223811','L34-32427-189645'].includes(t.key)
  return title(t.focus+' · '+t.metres+' m')+table([[t.key.split('-')[1],t.left],[t.key.split('-')[2],t.right],['Focus',t.report==='contrast'?'First list only':t.report],['Same group',+t.within?'Yes':'No'],['Other shared names',t.shared||'None'],['Other differences',t.extra],['Length difference',t.gap]])+
   (field?p(go('karoo/field/'+t.key,'Compare survey evidence')):'')+
   p(parents(t.area)+(joint?' · '+jump('aligned/'+joint.key,'Compare all three markers'):'')+(t.report==='contrast'?' · '+go('rutile/pairs/'+t.key,'Position and list checks'):''))+
   p(link(repo+'Karoo-pairs.csv','Pair and source rows')+' · '+link(repo+'Overprint-records.csv','Locality register'))
 })

 if(tab==='evidence')show(p('Read the observation before deciding how much history it supports.'),'Field or archive record',data(tab),'key',t=>t.tag+' · '+t.place,'NYARU',t=>{
  const next={
   Iveland:p(jump('aligned/D32604-189643','Ljosland lists')+' · '+jump('aligned/D189636-189637','Æretveit lists')+' · '+jump('evidence/NYARU','Compare a replacement texture')),
   Gakara:p(jump('evidence/Stages','Author sequence')+' · '+jump('evidence/GASA','Rim timing')+' · '+jump('gas/G6-06','Gases')+' · '+jump('evidence/Gakara','Mine history')+' · '+parents('L06')),
   'Source trail':p(go('rutile/history/Bukuka','Earlier source trail')+' · '+pdf('dob',10,'1973 bibliography')),
   'Mine history':t.key==='Gakara'?p(globe('AFR-BDI003')+' · '+pdf('bd18',3,'2018 listing')+' · '+pdf('bd24',6,'2024 inactive flag')+' · '+pdf('gak',30,'Rounded corners')+' · '+csv('gakara','26 corners')+' · '+jump('evidence/NYARU','Textures')):
    p(globe('AFR-RWA027')+' · '+pdf('rw18',4,'2018 listing')+' · '+jump('rwanda/RMP-L006','2020 list')+' · '+jump('rwanda/RMP-L023','Name collision'))
  }
  return title(t.place)+p(esc(t.observed))+p('<b>Interpretation</b> · '+esc(t.interpretation))+warn(t.limit)+p(open(t.file,t.page,t.locator)+(t.file==='gaart.pdf'?' · '+pdf('gaart',12,'Text on p. 12'):''))+next[t.tag]+p(csv(tab,'All readings'))
 })
 const discrepancy='The university serves a PDF with a different size and checksum from its catalogue. Three downloads match after excluding the PDF identifier.'
 const number=s=>s.replace(',','.')
 if(tab==='gas')show(p('Gakara · the volatile phase and the calculated whole inclusion use different denominators. Compare mole percentages separately.'),'Inclusion',data(tab),'key',t=>t.key+' · '+t.host+' · '+t.inclusion,'G6-06',t=>{
  const origin={P:'Primary',PS:'Pseudosecondary',S:'Secondary'}
  const gas=+t.gas_sum
  return title(t.inclusion+' · '+t.host)+p(origin[t.origin]+' · type '+t.kind+' · '+esc(t.subtype))+
   (gas>100.1?warn('CO₂ and N₂ total '+t.gas_sum+' mol%. Check the printed values. No normalization applied.'):'')+
   table([['Mole %','CO₂  /  N₂'],['Raman gas',number(t.gas_CO2)+'  /  '+number(t.gas_N2)],['Gas sum',t.gas_sum],['Overall · calculated','H₂O  /  CO₂  /  N₂  /  NaCl'],['Printed values',[t.total_H2O,t.total_CO2,t.total_N2,t.total_NaCl].map(number).join('  /  ')],['Shown subtotal',t.shown_sum]])+
   (t.kind==='1'?p('⁎ The table refers to salt-cube melting. No numerical salt value is printed in this cell.'):'')+
   (t.table==='6'?warn('Table 6 names quartz for Raman gas but bastnaesite for overall composition. The overall host is unresolved.'):'')+
   (t.gas_N2==='0'?warn('Printed zero. The text describes a positive range of 0.3–15.2%. No detection limit inferred.'):'')+
   p(pdf('gak2',t.page,'Table '+t.table+' · row '+t.row)+' · '+pdf('gak2',115,'LabRAM method')+' · '+pdf('gak2',124,'Gas range')+' · '+csv(tab,'Values and hashes'))+
   p(jump('gas/G5-09','Bastnaesite check')+' · '+jump('isotopes','Bulk samples')+' · '+jump('evidence/GASA','Rims at GASA'))+warn(discrepancy)
 })
 if(tab==='isotopes')show(p('Gakara · the authors crushed grains and separated CO₂. These measurements pool inclusions.'),'Sample',data(tab),'key',t=>t.sample+' · '+t.host,'GASA-17-7',t=>
  title(t.sample)+table([['Printed type',t.host],['δ¹³C · PDB ‰',number(t.carbon13_PDB)],['δ¹⁸O · SMOW ‰',number(t.oxygen18_SMOW)],['δ¹³C CO₂−Bst ‰',number(t.difference)]])+
  (t.host==='Bsrt'?warn('The source prints Bsrt. Check this label before grouping.'):'')+
  p('The authors interpret the carbon difference between host populations as disequilibrium. Analytical precision is given as 0.2‰.')+
  warn('No individual gas row inherits this value. '+discrepancy)+p(pdf('gak2',120,'Table 4')+' · '+pdf('gak2',119,'Method')+' · '+pdf('gak2',127,'Interpretation')+' · '+jump('gas','Raman data')+' · '+csv(tab,'Samples')))
 const sourceMix=t=>p(pdf('mix',t.page,'Table '+t.table+' · name '+t.name)+' · '+pdf('mix',t.table<6?15:16,'Method')+' · '+pdf('mix',19,'Why the vein fluids were excluded')+' · '+csv(tab,'Readings and hashes'))
 const mixLimit='The tin-vein inclusions were damaged. These comparison fluids cannot verify a vein recipe. No row joins by number across tables.'
 if(tab==='thermal')show(p('Rwanda · the tabulated salinities separate two populations. The authors report an average of 12.7 and 4.3 wt% NaCl equivalent.'),'Microthermometry',data(tab),'key',t=>t.key+' · '+t.host+' · '+t.NaCl_mass_pct+'%','R4-08',t=>{
  const scale=x=>32+x*17
  return title(t.host+' · '+t.NaCl_mass_pct+'%')+
   svg('Mass percent NaCl equivalent. Magmatic 11.8 to 14.4, metamorphic 3.3 to 5.9.',104,txt(18,18,'NaCl equivalent  ·  mass %')+
    line(scale(0),79,scale(16),79,'#598096',1)+[0,4,8,12,16].map(x=>txt(scale(x)-4,96,x)).join('')+
    line(scale(11.8),36,scale(14.4),36,amber,8)+txt(25,41,'Magmatic')+line(scale(3.3),60,scale(5.9),60,mint,8)+txt(155,65,'Metamorphic')+
    '<circle cx="'+scale(+t.NaCl_mass_pct)+'" cy="'+(t.table==='4'?36:60)+'" r="5" fill="#ffffff"/>')+
   table([['Name',t.name],['Vgas',t.Vgas],['Tm CO₂ · °C',t.TmCO2],['First melt · °C',t.Tfm],['Tm ice · °C',t.TmIce],['Tm clathrate · °C',t.TmClath],['Th CO₂ · °C',t.ThCO2],['Total Th · °C',t.ThTot]])+
   warn('Tables 4 and 5 count 52 magmatic and 63 metamorphic rows. Pages 19–20 give the opposite counts. Table headings retained. n.o. and n.d. remain missing.')+
   p(pdf('mix',20,'Selection')+' · '+pdf('mix',21,'Results')+' · '+jump('trace','Trace elements'))+sourceMix(t)+warn(mixLimit)
 })
 if(tab==='trace')show(p('Rwanda · LA-ICP-MS of quartz-hosted inclusions. The Rwamagana–Musha–Ntunga pegmatite and Kibuye comparison fluids overlap in tin.'),'Laser analysis',data(tab),'key',t=>t.key+' · '+t.host+' · Sn '+t.Sn_ppm+' ppm','R7-16',t=>
  title(t.host+' · '+(t.table==='6'?'RMN':'Kibuye'))+table([['Spot · µm',t.spot_um],['Na · wt% (standard)',t.Na_wt],['K · wt%',t.K_wt],...['Li','Rb','Sr','Sn','Cs','W'].map(e=>[e+' · ppm',t[e+'_ppm']])])+
  p('Na was the internal standard. The authors used population-average salinity. A leading &lt; marks a detection limit.')+
  p(jump('trace/R6-23','26,414 ppm Sn in RMN')+' · '+jump('trace/R7-16','6,215 ppm at Kibuye')+' · '+jump('trace/R7-21','Below 2 ppm')+' · '+jump('thermal','Salinity'))+
  warn(mixLimit)+sourceMix(t))

 const where=t=>t.hold?warn('Off globe · '+t.hold):p(globe(t.site)+' · '+esc(t.lon+', '+t.lat))
 if(tab==='rwanda')show(p('Three REMA catchment plans · 2020. Of 235 mine listings, 221 pass the district and country checks. A listing does not establish current production.'),'Survey record',data(tab),'key',t=>t.key+' · '+t.name+' · '+(t.hold||t.district),'RMP-L006',t=>{
  const peers=data(tab).filter(x=>x.key!==t.key&&t.lon===x.lon&&t.lat===x.lat)
  return title(t.name+' · '+t.basin)+where(t)+table([['Mine type',t.mine_type||'Blank in survey'],['District / sector',t.district+' / '+t.sector],['Cell',t.cell],['Latitude column',t.latitude_column],['Longitude column',t.longitude_column],['East / north',t.lon+' / '+t.lat],['2012 district',t.district_check],['2012 sector',t.sector_check]])+
   p('The headings appear reversed. All 235 pairs fall in Rwanda with longitude first. None do in the printed order.')+
   (t.sector.toLowerCase()!==t.sector_check.toLowerCase()?warn('Sector strings differ. Check spelling, boundary date and placement.'):'')+
   (peers.length?p('Same coordinates, separate listing · '+peers.map(r=>jump('rwanda/'+r.key,r.name)).join(' · ')):'')+
   p(open(t.file,t.page,t.annex+' · row '+t.serial)+' · '+csv(tab,'All survey rows')+' · '+jump('evidence/Nyakabingo','Tungsten mine history'))+
   p(link(u['RWA2.json'],'Open Data Rwanda via geoBoundaries')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · derived point comparisons')
 })
 if(tab==='burundi')show(p('Burundi · 133 historical permits in seven issues, 2018–19. The 41 mapped interiors locate authorized areas. The workings themselves remain unplaced.'),'Permit area',data(tab),'key',t=>t.key+' · '+t.name+' · '+(t.hold||t.commodities),'BAQ-036',t=>
  title(t.name+' · '+t.commodities)+where(t)+table([['Order',t.order],['Printed material',t.material],['Province / commune',t.province+' / '+t.commune],['Boundary check',[t.province_check,t.commune_check].filter(Boolean).join(' / ')],['Parsed corners',t.letters],['Rejected lines',t.rejected_lines],[t.hm?'Reported · hm':'Reported · ha',t.hm||t.ha],['Calculated · ha',t.calculated_ha]])+
   (t.note?warn(t.note):'')+
   p('We require a complete, simple perimeter, area within 10% and matching administrative labels. The 2014 and 2007 boundaries can disagree with later permits.')+
   p(open(t.file,t.page,'Bulletin '+t.issue+' · PDF '+t.page)+' · '+csv('vertices','Original corners')+' · '+csv(tab,'All decisions')+' · '+jump('evidence/Gakara','Gakara licence check')))
}
