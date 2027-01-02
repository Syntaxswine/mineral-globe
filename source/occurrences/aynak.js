// Show GPS observations in a dedicated archive filter. Keep register rows and district tests off the point layer.
const aynakLayer=(()=>{
 function add(dest,rows){
  for(const t of aynakData.positions)if(t.site){
   const kind=t.key==='J1'?'1996 workings endpoint':'Rock observation · no mine inferred'
   const words=[t.name,t.category,t.district,t.region,t.key,t.site,'Afghanistan',t.note].join(' ')
   dest.set(t.site,{...t,kind,words})
   rows.push([+t.lon,+t.lat,t.name,'Afghanistan',t.category,'',kind,t.site])
  }
 }
 const card=t=>'<h3>'+esc(t.name)+'</h3><p>'+esc(t.kind)+'</p><p>'+esc(t.note)+'</p><button class="mineAction" data-sh="aynak/positions/'+t.key+'">Inspect field evidence ↗</button>'
 return {add,passes:(t,v)=>v==='dAYfield'&&!!t?.site?.startsWith('AYF-'),card}
})()

function aynakView(focus,{go,pick,repo}){
 const d=aynakData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('aynak/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Aynak-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const jumpTo=(k,v,title)=>jump(k+'/'+v,title||v)
 const key=s=>s.replaceAll('.','-')
 const yr=(t,s)=>jumpTo('facilities',t.key,s||t.key+' · '+t.facility)
 const lab=t=>t.label+' · '+t.mineral
 const pub=(k,n,s)=>page(k,n,s||'PDF '+n)
 const rowsFor=k=>d.facilities.filter(v=>v.province===k)
 const inArea=t=>d.facilities.filter(v=>v.code===t.code||v.other_code===t.code)
 const province=k=>d.provinces.find(v=>v.name===k)
 const district=k=>find('districts',key(k))
 const links=(list,fn)=>list.length?p(list.map(fn).join(' ')):''
 function outline(t,code='',alt=''){
  const parts=JSON.parse(t.shape),all=parts.flat()
  const xx=all.map(a=>a[0]),yy=all.map(a=>a[1])
  const x=Math.min(...xx),y=Math.min(...yy),w=Math.max(...xx)-x,b=Math.max(...yy)-y
  const k=Math.min(272/w,140/b)
  function paths(lines,color,line){
   return lines.map(coords=>'<polygon points="'+coords.map(([i,j])=>[(160+(i-x-w/2)*k).toFixed(1),(96+(j-y-b/2)*k).toFixed(1)].join(',')).join(' ')+'" fill="'+color+'" stroke="'+line+'" stroke-width=".75"/>').join('')
  }
  return svg('District context in '+t.name+' province',203,
   txt(11,17,t.name+' · district context',teal)+txt(306,17,'N ↑',undefined,'end')+
   paths(parts,'#233e53','#93aec7')+d.districts.filter(v=>v.province===t.name).map(v=>paths(JSON.parse(find('bounds',v.key).lines),
    v.code===code?gold:v.code===alt?'#ee91af':+v.entries?teal:'#193348','#071625')).join('')+
   txt(11,191,code?'Location':'With rows',code?gold:teal)+txt(111,191,alt?'Name':'Other rows',alt?'#ee91af':teal)+txt(305,191,'ARAZI / GSIA',undefined,'end'))
 }
 const credit=()=>p('Generalized districts. Shading counts report coverage only. '+src('af.json','HDX')+' · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY-IGO'))
 function facilities(t){
  const districtName=v=>district(v).name
  const other=d.facilities.filter(v=>v!==t&&(t.shared&&t.shared===v.shared||t.yearbook&&v.yearbook===t.yearbook))
  const refs=d.positions.filter(v=>v.facility===t.key)
  const original=JSON.parse(t.printed)
  return h(t.facility+' · '+t.commodity)+p('2024 Minerals Yearbook · '+pub('yr',t.pdf)+' · band '+t.band+' · '+esc(t.kind))+
   p(esc(t.operator))+
   (t.other?warn('Name and location disagree. Check both districts before assigning any point.'):t.code?'':warn(t.check+' · no district inferred.'))+
   outline(province(t.province),t.code,t.other_code)+
   grid([['Location',t.place],['District check',t.check],['Location candidate',t.code?districtName(t.code):''],...(t.other?[['Name suggests',t.other]]:[]),['Product',t.basis],['Capacity',t.capacity==='NA'?'Unavailable':t.capacity.replace(/e.*/,'')+' '+t.unit+' · estimated'],['Operation',+t.inactive?'Marked inactive':'No inactive mark']])+
   (t.shared?warn('C'+t.shared+' is a shared capacity. Count it once across the pair.'):'')+
   (t.commodity==='Chromite'?warn('Chromium content and gross weight are distinct bases. The two lines can belong to one facility.'):'')+
   p('Capacity does not measure output. A licence or listing cannot establish extraction today.')+
   links(other,v=>yr(v,v.key+' · '+(v.shared?v.facility:v.basis)))+
   h('Link to the facility register')+grid([['Facility ID',t.yearbook],['Entries',t.entries],['Comparison',t.comparison]])+
   (t.site?p(anchor('mine/'+t.site,'Prior placement '+t.site)):t.yearbook?warn('No point assigned in the core register.'):p('Processing facility outside the extracted mine and quarry rows.'))+
   links(refs,v=>jumpTo('positions',v.key,v.name))+
   (t.key==='5-27'?p('Butak is listed alongside Buzmal. Sharing capacity gives no shared position. '+pub('gia',6,'1991 account')):'')+
   h('Before expanding ditto marks')+grid(original.map((v,i)=>[['Product','Company','Facility','Location','Capacity','Unit'][i],v]))+
   p(jumpTo('provinces',province(t.province).key,t.province)+(t.code?jumpTo('districts',key(t.code),districtName(t.code)):'')+
    (t.other_code?jumpTo('districts',key(t.other_code),districtName(t.other_code)):'')+file('facilities','All 233 lines'))+credit()
 }
 function provinces(t){
  const group=rowsFor(t.name),areas=d.districts.filter(v=>v.province===t.name)
  return h(t.name+' · 2024 coverage')+outline(t)+
   grid([['Report lines',t.entries],['Mine lines',t.mines],['Quarry lines',t.quarries],['Linked IDs',t.facilities],['Unplaced IDs',+t.facilities- +t.placed],['District conflicts',t.conflicts]])+
   p('Nationally, 219 extraction rows link to 214 identifiers. Two already have points. The 14 plant and mill lines stay separate.')+
   warn('An empty area is a gap in this index. It says nothing about the presence of quarries.')+
   links(areas,v=>jumpTo('districts',v.key,v.name+' · '+v.entries))+
   h('Conflicts')+links(group.filter(v=>v.other),v=>yr(v))+h('All lines')+links(group,v=>yr(v))+credit()+p(file('provinces','34 provinces'))
 }
 function districts(t){
  const items=inArea(t)
  return h(t.name+' · '+t.province)+outline(province(t.province),t.code)+
   grid([['Boundary ID',t.code],['Uncontested lines',t.entries],['Linked IDs',t.ids],['Disputed lines',t.conflicts]])+
   p('District names include reviewed spelling candidates. Conflicts can appear under both districts. Uncontested counts exclude those rows.')+
   p(jumpTo('provinces',province(t.province).key,t.province)+file('districts','457 districts'))+
   links(items,v=>yr(v,v.key+(v.other?' · disputed':'')+' · '+v.facility))+credit()
 }
 function positions(t){
  const nearby=d.positions.filter(v=>v.key===t.compare)
  const ref=t.source.endsWith('.pdf')?pub(t.source.split('.')[0],parseInt(t.locator),t.locator):src(t.source,t.locator)
  const detail=({
    R137:pub('pan',22,'USGS photograph · Fig. 13A–18')+' · '+pub('gia',4,'1991 field account'),
    R96:pub('2016',3,'Amania and the Nesh district')+' · '+pub('bakh',6,'2011 · Fig. 18A–3'),
    R651:pub('jeg',1,'Sar-e-Sang · regional account'),R84:jumpTo('fluids','F01','Drill sample 104-5'),
    J1:pub('jeg',2,'Read both endpoints')
  })[t.key]||''
  return h(t.name)+p(ref)+p(esc(t.note))+grid([['Source coordinates',t.raw],['Modern province',t.region],['District',t.district],['Role',t.category]])+
   (t.site?p(anchor('mine/'+t.site,'Globe · '+t.site)):'')+(t.old?p(anchor('mine/'+t.old,'Historical point · '+t.old)):'')+
   (t.facility?yr(find('facilities',t.facility)):'')+p(detail)+
   links(nearby,v=>jumpTo('positions',v.key,'Compare '+v.name+' · '+t.metres+' m'))+
   (t.key==='J1'||t.key==='R341'?p(jumpTo('positions','R342','Compare the mica entry')+jumpTo('positions','J1','1996 GPS')):'')+
   p('These distances compare reported locations at computation precision. Neither district agreement nor proximity identifies a pit or licence.')+
   outline(province(t.region),t.code)+credit()+p(jumpTo('districts',key(t.code),t.district)+anchor('ayfield','Four field stations')+' · '+file('positions','All tests'))
 }
 function fluids(t){
  const ordered=d.fluids.filter(v=>v.dissolve_C!=='?')
  const g=svg('Reported salt against liquid–vapour homogenization temperature',192,
   txt(12,17,'Quartz · wt% NaCl equivalent',teal)+[10,20,30,40,50].map(v=>txt(24,176-3*v,v,undefined,'end')+
    '<path d="M32 '+(172-3*v)+'h272" stroke="#324a62"/>').join('')+
   d.fluids.filter(v=>v.salt_wt_pct_NaCl_eq!=='?').map(v=>'<circle cx="'+(32+(+v.liquid_vapour_C-150)*1.78)+'" cy="'+(172-3*v.salt_wt_pct_NaCl_eq)+'" r="'+(v===t?5:3.2)+'" fill="'+(v.equation==='1'?teal:gold)+'" stroke="'+(v===t?'white':'#142232')+'"/>').join('')+
   txt(33,179,'150')+txt(162,179,'Liquid–vapour °C',undefined,'middle')+txt(303,179,'300',undefined,'end'))
  const threshold=t.check==='Threshold only'
  return h('Central Aynak · 104-5 · '+t.key)+g+
   p('Gold · halite dissolution. Teal · final ice melting. Two rows lack salinity. Coincident points can hide a second reading.')+
   p('Secondary inclusions in quartz, depth 282 m. Later fluid generations remain unresolved. No primary ore fluid or recipe inferred.')+
   grid([['Table 4 type',t.type],['First melt °C',t.first_C],['Ice melt °C',t.ice_C],['Halite °C',t.dissolve_C],['Liquid–vapour °C',t.liquid_vapour_C],['Printed wt% eq.',t.salt_wt_pct_NaCl_eq]])+
   (t.flags?warn(t.flags):'')+p('A question mark means undetermined. Sh denotes solid halite.')+
   (t.equation?h('Check equation '+t.equation)+grid([[threshold?'At 400 °C only':'Replay wt% eq.',t.replay],...(threshold?[]:[['Replay − print',t.difference],['Precision test',t.at_precision_low+' to '+t.at_precision_high]])])+
    (threshold?warn('The run exceeded 400 °C and decrepitated. The threshold reproduces the printed number but gives no exact endpoint.'):
    t.check==='Check rounding'?warn('The printed ice temperature gives a different result to one decimal. Check the original readings and precision.') :p('Matches at printed precision.')):'')+
   p('The stated 32.1–47.4 range covers '+ordered.length+' dissolution rows. Four ice rows report lower values. The precision test varies only temperature by ±0.2 °C for ice or ±1 °C for halite.')+
   p(jumpTo('fluids','F05','Ice 1')+jumpTo('fluids','F10','Ice 2')+jumpTo('fluids','F12','Threshold')+jumpTo('cores','104-5','Core')+jumpTo('assays','M05','Solid separate'))+
   p(pub('ay',t.pdf,'Table 4 · XML row '+t.xml_tr)+' · '+pub('ay',18,'Equations')+' · '+file('fluids','Replays'))
 }
 function cores(t){
  return h(t.area+' · '+t.key)+grid([['Depth',t.depth_m+' m'],['Quartz thermometry',+t.thermometry?'17 secondary inclusions':'No usable group reported']])+
   p('Of eight prepared samples, only 104-5 yielded suitable inclusions. Measured with a Linkam THM600 and Nikon ECLIPSE E600 at Brighton.')+
   p(pub('ay',10,'Table 2 · XML row '+t.tr)+' · '+pub('ay',16,'Secondary textures')+' · '+file('cores','Sample list'))+
   p(jumpTo('positions','R84','Central locality')+jumpTo('fluids','F01','Measurements'))+
   links(d.assays.filter(v=>v.label===t.key||v.label.startsWith(t.key+'-')),v=>jumpTo('assays',v.key,'Compare solid '+v.label))+
   warn('The core name can group different preparations. A sulphide digest and a fluid inclusion measure different materials.')
 }
 function assays(t){
  const cells=d.metals.filter(v=>v.assay===t.key)
  return h(t.label+' · solid sulphide separate')+warn('Digest chemistry only. These concentrations do not describe trapped water.')+
   grid([['Paper · Table 3a',t.label],['Sheet c · AJ'+t.workbook_row,t.normalized],['Sheet b · E'+t.raw_row,t.raw_label],['Run',t.run],['Timestamp',t.acquired],['Mineral',t.mineral],['Area',t.area]])+
   (+t.name_check?warn('Label discrepancy. The 11 printed metal fields pick one workbook row at their stated precision. Verify specimen identity separately.'):'')+
   (t.substituted?warn('Sheet b reports <0.000 for '+t.substituted+'. Sheet c uses 0.001 in the calculation.'):'')+
   h('Element · digest ppb → metal %')+
   p('Sheet b holds the instrument output. Sheet c normalizes 13 metals. Each row shows the raw cell, then the normalized cell and any printed value.')+
   grid(cells.map(v=>[v.element+' · '+v.raw_cell,Number.isFinite(+v.ppb)?Number(v.ppb).toPrecision(5)+' → '+v.normalized_cell+' · '+(+v.metal_percent).toPrecision(5)+(v.printed?' / '+v.printed:''):v.ppb+' → '+v.normalized_cell+' · '+(+v.metal_percent).toPrecision(5)+(v.printed?' / '+v.printed:'')]))+
   p(pub('ay',12,'Table 3a · XML row '+t.table3a_tr)+' · '+src('ays.zip','Workbook')+' · '+file('metals','Exact values'))+
   p(jumpTo('assays','M30','S1 / S2 conflict')+jumpTo('assays','M05','104-5 digest')+jumpTo('fluids','F01','104-5 quartz'))
 }
 function growth(t){
  return h(t.sample+' · '+t.relation)+p(esc(t.first)+(+t.ordered?' → ':' ↔ ')+esc(t.second))+p(esc(t.note))+
   p(pub(t.source.split('.')[0],parseInt(t.locator),'PDF '+t.locator)+' · '+file('growth','Texture notes'))+
   links(d.growth.filter(v=>v!==t&&v.sample===t.sample),v=>jumpTo('growth',v.key,'Compare '+v.locator))+
   p('Arrows apply to the cited texture. A two-way mark leaves order open.')+
   p(jumpTo('growth','G07','301-3 alternatives')+jumpTo('growth','G09','Pyrite generations')+jumpTo('fluids','F01','Secondary fluid'))
 }
 const tabs={
  facilities:['Facilities',d.facilities,t=>t.facility+' · '+t.commodity,facilities,'5-25'],
  provinces:['Coverage',d.provinces,t=>t.name,provinces,'AFG-006'],
  districts:['Districts',d.districts,t=>t.name+' · '+t.province,districts,'AFG-008-004'],
  positions:['Field checks',d.positions,t=>t.name,positions,'R137'],
  cores:['Cores',d.cores,t=>t.area+' · '+t.depth_m+' m',cores,'104-5'],
  fluids:['Fluids',d.fluids,t=>t.liquid_vapour_C+' °C · '+t.check,fluids,'F05'],
  assays:['Sulphides',d.assays,lab,assays,'M05'],
  growth:['Growth',d.growth,t=>t.sample+' · '+t.relation,growth,'G01']
 }
 const [tab='facilities',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.facilities
 $('shBook').innerHTML='<style>#ayPanel{overflow-wrap:anywhere}#ayPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#ayPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#ayPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#ayPanel table{table-layout:fixed;width:100%;min-width:0}#ayPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#ayPanel th{width:39%}#ayPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="ayPanel"><h3>Afghanistan · Workings & fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="ayFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="ayChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="ayPrev">← Previous</button><button class="inlineButton" id="ayNext">Next →</button></nav><div id="ayRead"></div>'+
  p(link(repo+'Aynak.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('ayPrev'),next=$('ayNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('ayChoose').innerHTML='No matching record';$('ayRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('ayChoose').innerHTML=pick('ayPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('ayPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('ayRead').innerHTML=render(t)+p(anchor('registers/aynak/'+tab+'/'+t.key,'Link to this record'))
 }
 $('ayFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
