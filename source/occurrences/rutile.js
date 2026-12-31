function rutileView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=rutileData.urls,cache={}
 function data(k){
  const [fields,values]=rutileData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"windows":"54 areas","pairs":"Close contrasts","hill":"Gold Hill","history":"Vein evidence","inclusions":"Otjikoto fluids","growth":"Growth chart","sites":"Namibia","links":"Mine identities","uganda":"Uganda"}
 const jump=(k,l,on=false)=>go('rutile/'+k,l,on)
 const csv=(k,l)=>link(repo+'Rutile-'+k+'.csv',l)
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
  const searchable=rows.length>50
  const search=searchable?'<label class="ruFind">Find a record<input id="ruQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="ruCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="rutilePanel"><h3>Veins & mine records</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('ruPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="ruRead"></div>'+p(link(repo+'Rutile.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('ruPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('ruQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape','path','cell_hash','row_hash','wkb_sha256'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('ruCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('ruPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('ruPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('ruRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('ruRead'),permalink=s=>p(link('#registers/rutile/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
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
 const label=s=>s.split(',')[0]
 const panel=(k,l)=>p(jump(k,l))
 const split=s=>s?s.split('|'):[]
 const pairs=by('pairs'),area=by('pairs','area'),near=by('anchors','med'),old=by('africa'),zone=by('zones','area')
 const caseName=r=>r.area+' · '+label(r.name)+' / '+label(r.other)+' · '+r.focus
 const summary=(rows,label)=>{
  const max=Math.max(...rows.map(a=>+a[1]),1)
  return svg(label,rows.length*26+10,rows.map(([k,n],i)=>{
   const y=i*26+18,c=[blue,mint,amber,'#eed6ff'][i%4]
   return txt(8,y+3,k)+line(150,y,297,y,'#244758',6)+(Number(n)?line(150,y,150+147*n/max,y,c,6):'')+txt(306,y+3,n,c)
  }).join(''))
 }
 if(tab==='windows')return show(p('Of 54 areas, 18 have a contrast within 174.5 m. Only seven allow two or more pairs without reusing any coordinate. Choose an area to see which reports carry the difference.'),'Study area',data(tab),'key',r=>r.key+' · '+r.place+' · '+r.focus,'L06',r=>{
  const all=area(r.key)
  const exact=all.filter(t=>!+t.extra)
  const proof=split(r.proof).map(k=>pairs(k)[0])
  const bottleneck=all.length&&+r.positions===1
  const explain=bottleneck?'One coordinate touches every contrast. Remove it and the entire local comparison disappears.':all.length?'The largest set of pairs with no coordinate used twice is shown below. Alternative sets may exist.':'No close contrast in the eligible records. This tells us little about unsampled rock.'
  return title(r.place+' · '+r.focus)+p(r.pairs+' nearby comparisons in this window. A contrast means just one list names the focus mineral.')+
   summary([['Contrasts',r.contrasts],['Unique positions¹',r.positions],['Unique lists¹',r.families],['Only focus differs',r.exact]],'Contrasts and maximum pair counts under separate restrictions')+
   warn(explain)+p('¹ Number of pairs, testing position reuse and exact list reuse separately. At 100 m only '+r.at100+' pairs remain without reusing positions. The final bar counts disjoint pairs with identical remaining names.')+
   (r.key==='L17'?panel('hill/10238534','American · one name, multiple records'):'' )+
   (exact.length?title('Only the focus differs')+exact.map(t=>panel('pairs/'+t.key,label(t.name)+' / '+label(t.other))).join(''):'')+
   (proof.length?title('One possible set of distinct positions')+proof.map(t=>panel('pairs/'+t.key,t.metres+' m · '+label(t.name)+' / '+label(t.other))).join('')+
   p('One smallest set of coordinates touching all contrasts, in longitude and latitude')+p(esc(split(r.cover).join(' · '))):'')+
   p(study(r.key,'Open Mineral Layers')+' · '+go('karoo/windows/'+r.key,'All nearby pairs'))+
   warn('Different reports need not mean different fluids. Compare host, crosscutting textures and dated samples before proposing a later event.')+details(r,tab)
 })
 if(tab==='pairs')return show(p('Compare reports from the same area. For Norway, test every NGU industrial mineral point within 174.5 m of each side, including records with no reported activity.'),'Contrast',data(tab),'key',caseName,'L06-189636-189637',r=>{
  const names=['Listed','Unlisted']
  const contents=[r.listed,r.unlisted].map((id,j)=>title(names[j]+' · MED '+id)+p(esc(j?r.other:r.name))+
   near(id).map(t=>p('NGU '+esc(t.oid+' · '+t.name+' · '+t.metres+' m')+(t.site?' '+globe(t.site):''))).join('')).join('')
  const anchor=r.mode==='Outside NGU check'?p('Norwegian survey comparison does not apply here.'):
   warn(r.mode+' · '+split(r.shared_ids).length+' common point(s), '+split(r.assignments).length+' possible assignments to different points. Distance alone cannot identify a working.')+
   (r.assignments?p('Listed → unlisted · NGU IDs '+esc(split(r.assignments).join(' · '))):'')+
   p(csv('anchors','Distance ledger')+' · '+link(repo+'NGU-records.csv','Survey register'))
  return title(r.focus+' · '+r.metres+' m')+p(r.shared+' shared names and '+r.extra+' other differences after removing the focus. Unlisted leaves presence unknown.')+contents+anchor+
   (r.area==='L17'?panel('hill/10238534','Check the American aliases'):!+r.extra||r.key==='L34-32427-189645'?p(go('karoo/field/'+r.key,'Read the field account')):'')+
   p(jump('windows/'+r.area,'Return to '+r.area)+' · '+go('karoo/pairs/'+r.key,'Both catalogue rows'))+details(r,tab)
 })
 if(tab==='hill')return show(p('Five contrasts depend on the American locality. Four of the neighbouring records occupy exactly the same coordinates. The two sides report different lists, but the mine names overlap.'),'Gold Hill · USGS MRDS',data(tab),'key',r=>r.key+' · '+r.name,'10238534',r=>
  title(r.name)+p(esc(r.aliases||'No separate alias field populated.'))+
  table([['MRDS row',r.row],['Status',r.status],['To American · 109831',r['109831']+' m'],['To Richard · 110405',r['110405']+' m'],['To other four',r['110490']+' m']])+
  p('American is a producer name, a Leoch alias and part of the Tennessee group label. Keep all four USGS entries separate.')+
  p('Plate 23 labels American 62, Interocean 63, Oceola 64, White Crow 65, Grand View 66, Golden Harp 69 and Richard 70. Its symbols represent productive sections of veins.')+
  warn('The American junction is suggested at the surface and unseen in the tunnel. Later ankerite at Interocean cannot date coloradoite at American.')+
  panel('history/Interocean','Follow the seams through quartz')+p(pdf('pp',250,'Plate 23 · Sunshine')+' · '+link(r.url,'MRDS '+r.key)+(r.status==='Past Producer'?' · '+globe(r.key):''))+
  p(esc(r.ref))+area('L17').map(t=>panel('pairs/'+t.key,label(t.other)+' · '+t.metres+' m')).join('')+panel('windows/L17','Return to Gold Hill')+details(r,tab))
 if(tab==='history')return show(p('Separate the observed texture from the interpretation it can support.'),'Passage',data(tab),'key',r=>r.title,'Interocean',r=>
  title(r.kind)+p(esc(r.observation))+warn(r.limit)+title('Next observation')+p(esc(r.next))+
  p(pdf(r.source,r.page,r.where))+(r.key==='Bukuka'?p(pdf('gam',165,'Bibliography · 2018')+' · '+go('karoo/resources/Bukuka','Check Buk-4')):panel('hill/10238534','Compare the Gold Hill records'))+details(r,tab))
 const eq=by('salinity')
 if(tab==='inclusions')return show(p('Negonga (2018) · two samples from mineralised quartz veins. Of 105 inclusions studied, 86 have phase transitions. The tables have 87 rows. The only one without a transition is OTC239a-11. The other 86 match both sample counts, 66 and 20.'),'Chip and inclusion',data(tab),'key',r=>r.key+' · '+r.family+' · '+(r.type||'Unassigned'),'OTC239e-11',r=>{
  const sal=eq(r.key)[0]
  const entries=[['Chip / FI',r.chip+' / '+r.fi],['Phase',r.phase],['Timing',r.type||'Unassigned'],['Setting',r.setting],['Size · µm',r.um],['Vapour · %',r.vap]]
  if(r.table!=='8')entries.push(['Ice melt · °C',r.ice])
  if(r.table!=='6')entries.push(['CO₂ melt · °C',r.melt],['CO₂ Th · °C',r.hom],['CO₂ mode',r.mode_co2])
  if(r.table==='7')entries.push(['Clathrate · °C',r.cla])
  if(r.table!=='8')entries.push(['Th total · °C',r.th],['Mode',r.mode])
  if(sal)entries.push(['Halite melt · °C',r.halite],['wt% NaCl eq.',r.nacl])
  if(r.table==='8')entries.push(['X CO₂ · model',r.co2],['X CH₄ · model',r.ch4])
  if(r.table!=='7')entries.push(['Bulk · g/cm³',r.density])
  const compare=sal?title('Salinity check · wt% NaCl equivalent')+
   p('Equation '+sal.equation+' · '+(r.ice?'ice depression magnitude':'halite dissolution °C ÷ 100')+' · θ = '+sal.theta)+
   table([['Published',r.nacl],['Calculated',sal.derived],['Calc. − published',sal.delta],['Check',sal.test],...(r.ice?[['Signed input',sal.signed_result]]:[])])+
   warn('Nine of 14 values reproduce to a tenth. One more permits rounding. Four need the original calculation log. A blank stays blank.')+
   p(pdf('otja',33,'Printed equations')+' · '+csv('salinity','Replay all 15 rows')):r.table==='8'?p('Gas fractions come from a CO₂–CH₄ composition diagram. They are model estimates.'):p('No salinity column in Table 7.')
  const point=t=>{
   const primary=t.type==='Primary',x=34+ +t.nacl*6.2,y=(primary?30:66)+(t.phase==='LVS'?-4:4),on=t.key===r.key
   return '<circle cx="'+x+'" cy="'+y+'" r="'+(on?6:3.5)+'" fill="'+(primary?mint:amber)+'" stroke="'+(on?'#ffffff':'#122434')+'"><title>'+esc(t.key+' · '+t.nacl)+'</title></circle>'
  }
  return title(r.family+' · Table '+r.table+' · PDF '+r.page+' · row '+r.row)+(r.limit?warn(r.limit):'')+
   (sal?svg('Published NaCl equivalent by timing, primary above secondary',114,txt(8,15,'Primary',mint)+txt(8,53,'Secondary',amber)+line(34,82,313,82,blue,1)+[0,15,30,45].map(n=>txt(31+6.2*n,99,n)).join('')+data(tab).filter(t=>t.nacl).map(point).join(''))+
   p('Table 6 · wt% NaCl equivalent. Primary 0.9–32.4 and secondary 5.0–44.5 overlap. No single early-to-late trend follows.'):'')+
   table(entries)+(r.clipped?warn('Text extraction also returns “'+r.clipped+'” in this cell. The rendered page omits it. Excluded from classification.'):'')+compare+
   p('Heating and freezing stage · THMSG600. Th measures homogenisation. An individual row cannot identify a numbered growth bar, pit, or complete fluid recipe.')+
   p(pdf('otja',r.page,'Open table')+' · '+pdf('otja',32,'Method')+' · '+pdf('otja',71,'Sample counts')+' · '+pdf('otja',r.chip.startsWith('OTC')?69:70,'Specimen & figure'))+
   p(jump('growth/Quartz2','Growth chart')+' · '+jump('links/NAM0018','Otjikoto mine')+' · '+jump('inclusions/OTC239a-11','Timing conflict'))+details(r,tab)
 })
 if(tab==='growth')return show(p('Otjikoto · two separate quartz bars in Negonga’s chart. Select a phase to see which intervals overlap it.'),'Published interval',data(tab),'key',r=>r.key,'Quartz2',r=>{
  const x=v=>110+(+v-199)*.75
  const bars=data(tab).map((t,i)=>{
   const c=r.key===t.key?amber:+r.end<+t.start||+r.start>+t.end?'#819db3':mint
   const y=34+i*18
   return txt(6,y+4,t.key,c)+line(x(t.start),y,x(t.end),y,c,6)
  }).join('')
  return title('Early to late · '+r.key)+svg('Relative intervals in Table 1. Amber marks the selection, green marks graphical overlap.',275,txt(107,15,'Early')+txt(297,15,'Late')+bars)+
   p('Amber marks the selection. Green indicates graphic overlap only. Bar widths do not measure duration.')+
   warn('The quartz chips come from mineralised veins. The two bars do not tell us which generation trapped an individual inclusion.')+
   p(pdf('otja',48,'Table 1')+' · '+pdf('otja',68,'Petrography')+' · '+jump('inclusions','Inclusions'))+details(r,tab)
 })
 const marker=id=>{
  const a=old(id)[0]
  return p(globe(id)+' · '+esc(a.name+' · '+a.accuracy+' · rows '+a.ids))
 }
 if(tab==='sites')return show(p('Atlas of Namibia · 67 mining areas in the 2020 map. We show 47 interior points on the globe, including eight areas under care and maintenance. We hold 19 coastal or boundary checks and one blank activity field.'),'Licence area',data(tab),'key',r=>r.ml+' · '+r.party,'NMA-45',r=>{
  const parts=zone(r.key),z=parts[0]
  const dots=split(z.dots).map(s=>{
   const [id,x,y]=s.split(',')
   return '<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+amber+'" stroke="#13273b"><title>'+id+'</title></circle>'
  }).join('')
  return title(r.name)+p(esc(r.commodities))+
   svg('2020 area with any older African inventory positions inside it',219,'<path d="'+z.path+'" fill="#133c44" fill-rule="evenodd" stroke="'+mint+'" stroke-width="1.4"/>'+dots+txt(10,205,'Grid north ↑',mint)+txt(147,205,'2018 inventory · '+split(z.older).length,amber))+
   p('Each outline is fitted separately. A dot marks an earlier inventory coordinate. The licence area cannot locate a shaft.')+
   (r.site?p(globe(r.site)):warn('Off globe · '+r.hold))+
   table([['2020 GIS row','FID '+r.fid],['Title status',r.status],['Activity field',r.operation],['Area · ha',r.ha],['Computed · ha',r.computed_ha],['Grant / expiry',r.granted+' / '+r.expires]])+
   (Math.abs(+r.ratio-1)>.05?warn('The area values differ by more than 5%. Check the original survey.'):'')+
   title('April 2026 · same code')+
   p('Area overlap '+z.combined+'% · intersection divided by union for the full code.')+
   parts.map(t=>p(esc('FID '+t.later_fid+' · '+t.group+' · '+t.status+' · '+t.agreement+'% overlap for this part'))).join('')+
   (z.lost?warn('Outside the later outline · '+z.lost+' m. Retain the original point.'):'')+
   split(z.older).map(marker).join('')+
   data('links').filter(t=>t.key.startsWith('NAM')&&'NMA-'+t.ml===r.key).map(t=>panel('links/'+t.key,t.key+' · '+t.name)).join('')+
   warn('A title can remain active during care and maintenance. No production is inferred. Of 406 separate claims, the later register lists 197 active, 208 inactive and one code is absent. None supplies a pin here.')+
   p(link(u['mining.html'],'Atlas of Namibia Team · 2022 · map 8.14')+' · Namibia Nature Foundation · adapted under '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+link(u['chamber.html'],'Chamber archive'))+
   p(csv('zones','Area comparisons')+' · '+csv('claims','Claim checks'))+details(r,tab)
 })
 if(tab==='links')return show(p('Six operations linked to earlier USGS positions. Five comparisons remain open. Placement identifies an operation at the older record’s precision.'),'Facility',data(tab),'key',r=>r.key+' · '+r.name,'NAM0018',r=>
  title((r.site?'Linked · ':'Open · ')+r.name)+p(esc(r.why))+warn(r.limit)+
  table([['Yearbook rows',r.numbers],['Operator',r.operator],['Place',r.place],['Materials',r.goods],['Status',r.reported]])+
  split(r.refs).map(marker).join('')+p(pdf(r.yearbook,r.new,'USGS 2024')+' · '+pdf(r.src,r.page,'Compare source')+' · '+csv('africa','Earlier positions'))+
  (r.yearbook==='nyb'?panel('sites/NMA-'+r.ml,'Explore ML-'+r.ml):p(pdf('ue21',216,'Earlier licence register')+' · '+pdf('ue23',248,'Company table')+' · '+pdf('ue23',353,'Payments')+' · '+jump('uganda/'+({UGA0015:'UG-1',UGA0039:'UG-107',UGA0040:'UG-67'})[r.key],r.key==='UGA0040'?'Different exploration licence':'Check Annex 10')))+
  (r.key==='NAM0018'?panel('inclusions','Open the quartz wafers'):r.key==='UGA0015'?p(link(u['sale.html'],'Seller statement · provisional')):'')+details(r,tab))
 if(tab==='uganda')return show(p('Uganda EITI · FY 2022–23 · Annex 10. All 233 codes, including exploration. These entries describe rights and areas. None creates a mine position.'),'Register row',data(tab),'key',r=>r.serial+' · '+r.code+' · '+r.goods+' · '+r.area,'UG-107',r=>
  title(r.code+' · '+r.area)+p(esc(r.goods))+table([['Register row',r.serial],['Grant',r.grant],['Expiry',r.expiry],...(r.company?[['Party',r.company]]:[])])+
  p('Dates as printed, day/month/year. Party names shown only for ML rows.')+
  (r.serial==='196'?p(pdf('ue23',232,'Commodity cell continues on the next page')):'')+
  p(pdf('ue23',r.page,'Annex 10 · PDF '+r.page))+
  warn('ML4651 is absent from this annex. EL00027 also lists vermiculite in Manafwa. They have different codes.')+
  p(jump('links/UGA0040','Namekara')+' · '+jump('links/UGA0039','Nyamurilo')+' · '+jump('links/UGA0015','Wampero'))+details(r,tab))
}
