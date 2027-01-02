// Resource points, directory barangays and project references represent different evidence.
const suyocLayer=(()=>{
 function add(dest,rows){
  const d=suyocData
  function mark(t,tab,title,detail,kind,kinds,words){
   const k=t.site||t.key
   dest.set(k,{code:'PH',tab,key:t.key,title,detail,kind,kinds,words:[k,title,detail,kind,words,'Philippines'].join(' ')})
   rows.push([+t.lon,+t.lat,title,'Philippines',detail,'',kind,k])
  }
  for(const r of d.working)if(r.site)mark(r,'survey',r.mineral+' · '+r.municipality,r.listed+' · '+r.status,'MGB resource · date unknown',
   ['dPHmet',r.status==='Operating'?'dPHop':'dPHpast'],[r.key,r.oid,r.place,r.province,r.review].join(' '))
  for(const r of d.localities)if(r.site){
   const a=d.directory.filter(v=>v.matches.split(' ').includes(r.key)&&v.kind!=='MPP')
   const detail=Array.from(new Set(a.map(v=>v.product))).join(' · ')
   mark(r,'towns',r.place+' · '+r.municipality,detail,'Barangay · '+r.province,['dPHvii',...(+r.producing?['dPHout']:[])],
    [r.key,r.records,...a.map(v=>v.kind+' '+v.permit)].join(' '))
  }
  for(const pos of d.district.paths)if(pos.site){
   const t=d.district.titles.find(r=>r.key===pos.number)
   mark({...pos,key:t.key},'rights','MPSA '+t.key+' · '+t.holder,t.metals,'Caraga · 2015 agreement piece',['dPHrights'],pos.key+' '+pos.reason)
  }
  for(const r of d.projects)mark(r,'projects',r.name,r.commodity,r.kind,['dPHname'],r.municipality+' '+r.province+' '+r.place)
 }
 function card(t){
  return '<h3>'+esc(t.title)+'</h3><p>'+esc(t.detail)+'<br>'+esc(t.kind)+'</p><p>'+
   (t.tab==='rights'?'Historical title. Marker inside one mapped piece. Extraction site unspecified.':t.tab==='survey'?'The symbol carries no mine name. The status may be historical.':t.tab==='towns'?'Locality marker only. Several permits can share it.':'The card identifies the scale and limits of this position.')+
   '</p><button class="mineAction" data-sh="suyoc/'+t.tab+'/'+t.key+'">Inspect the evidence ↗</button>'
 }
 return {add,card,passes:(t,k)=>!!t?.kinds&&t.code==='PH'&&(k==='dPHall'||t.kinds.includes(k))}
})()

function suyocView(focus,{go,pick,repo}){
 const d=suyocData
 const jump=(k,s,on)=>go('suyoc/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Suyoc-'+k+'.csv',s)
 const src=(f,s,i)=>link(d.sources.find(t=>t.file===f).url+(i?'#page='+i:''),s)
 const page=(f,n,s)=>src(f,s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#d8e6f4',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470',blue='#9fbdff'
 const address=r=>[r.place,r.municipality,r.province].join(' · ')
 const pin=k=>anchor('mine/'+k,'Locate on globe ↗')
 const permit=k=>jump('directory/'+k,k+' · '+d.directory.find(t=>t.key===k).product)
 const town=k=>jump('towns/'+k,d.localities.find(t=>t.key===k).place)
 const pickYear=k=>jump('yearbook/'+k,k)
 const core=t=>{
  const v=d.comparison.find(r=>r.key===t.key)
  return v?p('Closest core reference in the regional screen · '+anchor('mine/'+v.core,v.core)+' · '+esc(v.km)+' km. Check identity separately.'):''
 }
 function plan(id){
  const a=d.outlines[id]
  if(!a)return ''
  const P=a.rings.flat(),x=P.map(v=>v[0]),y=P.map(v=>v[1])
  const x0=Math.min(...x),x1=Math.max(...x),y0=Math.min(...y),y1=Math.max(...y)
  const scale=Math.min(264/(x1-x0),150/(y1-y0))
  const pos=([u,v])=>[155+scale*(u-(x0+x1)/2),91-scale*(v-(y0+y1)/2)].map(v=>v.toFixed(2))
  const [u,v]=pos(a.point)
  const bar=[10000,5000,2000,1000,500,200,100,50,20,10,1].find(v=>v*scale<=80)
  return svg('Simplified outline and interior marker. Grid north up.',310,204,
   '<path fill-rule="evenodd" d="'+a.rings.map(r=>'M'+r.map(pos).join('L')+'Z').join('')+'" fill="#18444f" stroke="'+teal+'" stroke-width="1.4"/>'+
   '<circle fill="'+gold+'" stroke="#061628" stroke-width="2" cx="'+u+'" cy="'+v+'" r="4.5"/>'+txt(295,24,'N ↑',teal,'end')+
   '<path stroke="white" d="M14 183v5h'+(scale*bar)+'v-5"/>'+txt(21+scale*bar,192,bar+' m')+txt(295,192,'UTM 51N',teal,'end'))+
   p(id==='PHX-3'?'Simplified agreement boundary · self-touch checked by two repairs.':'Barangay boundary · '+src('psgc.json','PSGC v1.0.1')+' · PSA / NAMRIA via OCHA · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY-IGO')+'. Simplified for display.')
 }
 const district=d.district
 const original=(file,title,number)=>link(district.hsources.find(x=>x.file===file).url+(number?'#page='+number:''),title)
 const docs=()=>p(link(repo+'Hinatuan.md','Field guide and independent checks')+' · '+file('hsources','Sources')+' · '+file('hpages','Pages'))
 const step=(id,title)=>jump('trials/'+id+'-WGS84',title||('MPSA '+id))
 const traces=t=>p(district.profiles.filter(r=>r.facility===t.key).map(r=>jump('profiles/'+r.key,'2023 · '+r.heading)).join(' '))
 function surveyPlan(t){
  const a=district.plans[t.key],id=t.number
  const data=a.rings.concat(id==='210'||id==='264'?a.against:[]).flat()
  const x=data.map(v=>v[0]),y=data.map(v=>v[1])
  const x0=Math.min(...x),x1=Math.max(...x),y0=Math.min(...y),y1=Math.max(...y)
  const scale=Math.min(245/(x1-x0),194/(y1-y0))
  const pos=([u,v])=>[155+scale*(u-(x0+x1)/2),116-scale*(v-(y0+y1)/2)].map(v=>+v.toFixed(2))
  const paint=(rings,stroke,fill,width,opacity)=>'<path fill-rule="evenodd" d="'+rings.map(r=>'M'+r.map(pos).join('L')+'Z').join('')+'" fill="'+fill+'" fill-opacity="'+opacity+'" stroke="'+stroke+'" stroke-linejoin="round" stroke-width="'+width+'"/>'
  const marks=Object.entries(a.points).map(([k,v],i)=>{
   const [x,y]=pos(v)
   if(x<8||x>302||y<8||y>220)return ''
   const u=k==='M621'?x+34:x-35,v1=k==='COM00541.00'?y-15:y+10
   return '<path d="M'+x+' '+y+'L'+u+' '+v1+'" stroke="#ffe6aa"/><circle fill="'+gold+'" stroke="#071522" stroke-width="1.5" cx="'+x+'" cy="'+y+'" r="4"/>'+txt(u,v1-3,['M621','COM','ASI'][['M621','COM00541.00','ASI-1275'].indexOf(k)]||k,gold,u>x?'start':'end')
  }).join('')
  const bar=[2000,1000,500,200,100,50].find(v=>v*scale<=69)
  return svg('MPSA '+id+' · '+t.model+' boundary test in UTM zone 51N. Grid north up.',310,258,
     Object.values(a.back).map((s,i)=>paint(s,'#3d6475',i?'#384875':'#1f3849',.7,1)).join('')+
     paint(a.rings,teal,teal,1.7,.21)+(id==='246'?'':paint(a.against,'#f3b876',id==='266'?'none':'#eeaf60',1,.13))+marks+
     txt(300,20,'N ↑',teal,'end')+'<path stroke="white" d="M14 237v4h'+(bar*scale)+'v-4"/>'+txt(21+scale*bar,245,bar+' m')+txt(300,245,t.model,teal,'end'))+
     p(id==='246'?'Teal · two parcels. Slate · San Jose. Gold · three candidate positions. Neither parcel overlaps Talavera.':id==='266'?'Teal · printed agreement. Amber · object 507. The lines nearly coincide at this scale. M622 falls west of this view.':'Teal · '+id+'. Amber · '+(474-id)+'. Slate · Biga. Blue · Don Andres Soriano.')+
     (id==='266'?'':p('Boundary excerpts · '+src('psgc.json','PSA / NAMRIA via OCHA')+' · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY-IGO 3.0')))
 }
 function trials(t){
  const k=t.number,group=district.operations.filter(r=>r.number===k)
  const [name,doc,catalogue,signed,ha]={
   246:['Hinatuan · two parcels','mpsa.pdf','98','25 July 2007','773.7700'],
   266:['Taganito · amended agreement','rc85.pdf','85','18 June 2009','4,862.7116'],
   210:['Toledo · Atlas 210','rc92.pdf','92','28 April 2005','234.2875'],
   264:['Toledo · Atlas 264','rc104.pdf','104','9 July 2008','648.0159']
  }[k]
  const distance=v=>(Math.abs(+v)/1000).toFixed(3)+' km '+(+v>0?'inside':'outside')
  const ref=(num,txt)=>original(doc,txt,num)
  let story=''
  if(k==='246')story=h('Which references fall inside?')+
    grid([['M621 · survey',distance(t.M621)],['COM · Hinatuan',distance(t.COM)],['ASI · Tagana-an',distance(t.ASI)],['In San Jose',t.sanjose_pct+'%'],['In Talavera',t.talavera_pct+'%']])+
    p('The three points remain inside Parcel I in all four trials. The 52 corners follow the January 2015 map to within 17 m on its printed grid. No trial reconciles the Talavera label with these polygons.')+
    warn('Agreement-level match only. The environmental certificate covers 577 ha within the agreement. The extraction boundary is missing here.')+
    p(original('rc1109.pdf','Annex B · hilltop plan',4)+' · '+original('ecc.pdf','Certificate · PDF 2',2)+' · '+jump('profiles/h23','2023 output'))+
    p(jump('survey/M621','M621')+' · '+anchor('mine/COM00541.00','COM')+' · '+anchor('mine/ASI-1275','ASI')+' · '+pickYear('PHL0079'))
  else if(k==='266')story=h('Which conversion fits the published file?')+
    grid(group.map(r=>[r.model+' · max',r.max_m+' m']))+
    p('A single fixed conversion per trial, with 42 ordered corner pairs. Selected mean '+esc(t.mean_m)+' m. The symmetric difference covers '+esc(t.xor_ha)+' grid ha.')+
    warn('EPSG 1161 matches within seven centimetres, but its area of use excludes Mindanao. This tests file reproduction. Survey accuracy and the original datum remain open.')+
    p('Section I names nickel. The MGB polygon lists iron, gold and silver. Its approval field reads 28 July 2008 at UTC+8, matching the catalogue. The signed amendment and 2023 profile both give 18 June 2009.')+
    p('Section IV also restricts mining near the shore. The parcel is broader than the area open to extraction. M622 is '+distance(t.M622)+'.')+
    p(jump('profiles/TMC','Mining output')+' · '+jump('profiles/THPAL','Plant')+' · '+jump('projects/PHX-3','Object 507')+' · '+file('residuals','Every pair'))
  else story=h('Why two locality names?')+
    grid([['In Biga',t.biga_pct+'%'],['In Don Andres Soriano',t.soriano_pct+'%'],['Shared with '+(474-k),t.overlap_ha+' grid ha']])+
    p('Both agreements enter both barangays in every trial. That helps explain the different locality labels. It cannot identify the working face or resolve the small overlap.')+
    p('The first pages name Atlas. The catalogue uses Carmen Copper. The signed dates agree with directory effectivity. The bureau profile has separate approval dates.')+
    p(town('0702251004')+' · '+permit(k==='210'?'R13':'R14')+' · '+step(474-k))
  return h(name)+p(['246','266','210','264'].map(id=>jump('trials/'+id+'-'+t.model,id,id===k)).join(' '))+
   surveyPlan(t)+p(group.map(r=>jump('trials/'+r.key,r.model,r.key===t.key)).join(' '))+
   grid([['Signed page',signed],['Printed area',ha+' ha'],['Calculated on WGS84',t.geo_ha+' ha'],['Trial',t.op?'EPSG '+t.op:'Assume WGS84']])+
   story+h('Evidence and limits')+p('Luzon1 excludes Mindanao. Luzon2 is for Mindanao. All four are sensitivity checks. Each test transforms the printed corners as one set.')+
   p(ref(1,'Cover')+' · '+ref(2,'Commodity')+' · '+ref(6,'Corners')+' · '+jump('catalogue/'+catalogue,'Catalogue')+' · '+file('corners','Printed values')+' · '+file('operations','All trials'))
 }
 const right=q=>district.titles.find(t=>t.key===q)
 function backrefs(number,kind,skip){
  const a=district.editions.filter(r=>r.kind===kind&&r.number===number&&r.key!==skip)
  const f=district.profiles.find(r=>r.number===number&&r.kind===kind)
  return p([kind==='MPSA'&&right(number)&&skip!=='right'?jump('rights/'+number,'2015 map key'):'',
   ...a.map(r=>jump('editions/'+r.key,r.year+' directory')),f&&f.key!==skip?jump('profiles/'+f.key,'2023 profile'):'',
   kind==='MPSA'&&['246','266'].includes(number)?step(number,'Signed boundary'):''].filter(Boolean).join(' · '))
 }
 function rights(t){
  const a=district.paths.filter(r=>r.number===t.key)
  return h('January 2015 · MPSA '+t.key)+p(esc(t.holder))+
   grid([['Commodity key¹',t.metals],['Table area',t.ha+' ha'],['Identified pieces',a.length],['MPSA table row',t.line]])+
   p('¹ Short commodity labels. Cr denotes chromite. Au, Ag, Cu and Ni mean gold, silver, copper and nickel. The later directories identify reported output independently.')+
   (a.length?a.map(r=>p(anchor('mine/'+r.site,'Path '+r.key+' ↗')+' · '+esc(r.ha)+' ha · '+esc(r.reason))).join(''):warn('No independently labelled, valid path accepted. The title stays in the register.'))+
   p('A path is one piece of a historical right. Some agreements have additional pieces. The dot sits inside the printed outline. It cannot locate a specific excavation.')+
   backrefs(t.key,'MPSA','right')+
   p('Check permit, year and parties before equating records. Later editions can report transfers or different commodities.')+
   p(original('map15.pdf','Bureau control map',1)+' · '+anchor('phrights','53 map references')+' · '+file('paths','78 path decisions')+' · '+file('titles','Map key'))
 }
 function editions(t){
  return h(t.year+' · '+t.kind+' '+t.number)+p(esc(t.holder))+
   grid([['As printed',t.permit],['Operator',t.operator],['Location',t.town+', '+t.province],['Commodity',t.output],['Status',t.status],['Area field',t.area],['Effective',t.start],['Expiry',t.end]])+
   p('These are directory labels. The MPSA or processing prefix and initial number open related entries. Compare parties, suffixes, terms and dates before combining them.')+
   backrefs(t.number,t.kind,t.key)+p(original(t.file,'Directory · page '+t.pdf,t.pdf)+' · band '+t.band+' including two headers · '+file('editions','48 directory entries'))
 }
 function profiles(t){
  return h(t.heading)+p('2023 · '+esc(t.location))+
   grid([['Permit',t.permit],['Approval fields',t.approval],['Expiry',t.end]])+
   h('Gross output · 2023')+(t.products?t.products.split(' · ').map(q=>p(esc(q))).join(''):warn('No production figure supplied. Quantity unknown.'))+
   (t.key==='OVMPC'?p('The same sheet reports 423,547 wet metric tonnes exported. Shipments cannot fill a missing production figure.'):'')+
   (t.key==='THPAL'?warn('The profile repeats the mine dates and area under a processing permit. The 2023 directory gives renewal in November 2023. Keep the plant separate.'):'')+
   p('Preserve the units. Wet ore, dry ore and processed products cannot be added together.')+
   backrefs(t.number,t.kind,t.key)+h('Yearbook · '+t.scope)+p((t.facility?pickYear(t.facility)+' · ':'')+esc(t.note))+
   p(original(t.file,'Bureau fact sheet',1)+' · '+file('profiles','20 profiles')+' · '+original('new.html','Publisher index'))
 }
 function catalogue(t){
  const id=({'98':246,'1109':246,'92':210,'104':264,'85':266})[t.key]
  return h(t.name)+grid([['Catalogue date',t.catalogued],['Resource',t.resource],['Open contract ID',t.ocid],['Response row',t.row]])+
   (id?p(step(id,'Compare signed evidence')):'')+
   p('The Philippine response includes annexes, related agreements and other resources. These 129 documents do not imply 129 mines.')+
   p(link('https://resourcecontracts.org/contract/'+t.ocid,'ResourceContracts')+' · '+original(t.file,'API response')+' · '+file('catalogue','All documents'))
 }
 const acupan=(n,txt)=>link('https://eprints.soton.ac.uk/468117/1/1_s2.0_S0169136822001342_main.pdf#page='+n,txt)
 function fluids(t){
  const a=district.balatoc
  const bar=(r,l,u,y,color)=>'<path stroke="'+color+'" stroke-width="5" stroke-linecap="round" d="M'+(57+(l-160)*.71)+' '+y+'h'+((u-l)*.71)+'"/>'
  const chart=svg('Homogenization temperatures grouped by stage and phase.',310,176,
    txt(12,17,'Th · °C',teal)+[180,280,380,480].map(v=>txt(57+(v-160)*.71,17,v,'#b3cddd','middle')).join('')+
    a.map((r,i)=>{
     const y=36+i*21,col=r.phase[0]==='V'?gold:teal
     return (t===r?'<rect x="4" y="'+(y-11)+'" width="302" height="21" rx="5" fill="#23435b"/>':'')+txt(11,y+4,r.stage+' · '+r.phase[0],col)+
      bar(r,r.th_lo,r.th_hi,y,col)+(r.second_lo?bar(r,r.second_lo,r.second_hi,y,col):'')
    }).join('')+txt(11,166,'L · liquid-rich',teal)+txt(285,166,'V · vapor-rich',gold,'end'))
  return h('Acupan · Stage '+t.stage+' · '+t.phase)+chart+
   p(a.map(r=>jump('balatoc/'+r.key,r.stage+' '+r.phase[0],r===t)).join(' '))+
   grid([['Host',t.host],['Location',t.material+' · '+t.level],['Th · °C',t.th_lo+'–'+t.th_hi+(t.second_lo?' and '+t.second_lo+'–'+t.second_hi:'')],['Reported',t.report],
         ['wt% NaCl equivalent',t.salt_lo?t.salt_lo+'–'+t.salt_hi:'Up to '+t.salt_hi]])+
   p('The authors propose boiling in the veins and mixing in the GW 4/7 cement. The two liquid-rich modes share one reported salinity range. The table cannot pair a temperature with an individual salinity.')+
   p('Figueroa et al. · Linkam THM 600, Bodnar conversion · '+acupan(t.stage==='I'?6:7,t.locator)+' · '+original('acu.html','Repository')+' · '+file('balatoc','Six populations'))+
   p(jump('events/B1','Growth and solid sulfides')+' · '+anchor('mine/IPP-PHL068','Acupan mine reference'))+
   h('Which gases were measured?')+p('An earlier district study of Antamok and Acupan reports '+esc(district.gas[0].detected.split(' ').join(', '))+'. Together they amount to less than 1 mol per 100 mol water. The abstract gives no per-gas quantities or match to these six populations.')+
   p(link('https://doi.org/10.2113/gsecongeo.74.6.1420','Sawkins et al. · abstract')+' · '+file('gas','Gas evidence'))+
   warn('Group summaries only. The 2022 paper was readable on the web. Its PDF could not be archived locally.')
 }
 function events(t){
  return h('Balatoc · '+t.stage+' · '+t.area)+(t.earlier?p(esc(t.earlier+' → '+t.later)):warn('No local growth order assigned.'))+
   p(esc(t.texture))+
   p('The grey and white quartz sequence appears in veins 90 and 99. White grades into clear quartz in several breccias. Stage numbers alone cannot join every exposure.')+
   p(acupan(6,t.locator)+' · '+file('events','Eight observations')+' · '+jump('balatoc/F5','GW 4/7 fluid populations'))+
   h('Solid sulfides · δ³⁴S vs CDT')+
   p('Published Table 1 · all five negative values come from Stage V at GW 4/7. The two Stage IV samples come from GW 11. Stage and locality change together.')+
   grid(district.sulfur.map(q=>[q.sample,q.stage+' · '+q.d34S_CDT_per_mil+'‰']))+
   p('Pyrite (py) and sphalerite (sp) record sulfur in solid minerals. No dissolved sulfate concentration follows.')+
   p(acupan(12,'Table 1')+' · '+file('sulfur','13 sample values')+' · '+original('acu.html','Study abstract'))+
   warn('Full text checked online. Original PDF missing locally.')
 }
 function towns(t){
  const a=d.directory.filter(q=>t.records.split(' ').includes(q.key))
  return h(address(t))+(t.site?p(pin(t.site))+plan(t.site):warn(t.hold))+
   p('A barangay is a local administrative area. The dot is an interior point. The map cannot locate an excavation within it.')+
   grid([['PSGC',t.key],['Shape record',t.feature],['Area · km²',t.km2],['Directory records',a.length],['Producing entries¹',t.producing]])+
   p('¹ CY 2025 label, excluding processing permits. A single entry can name two places.')+
   a.map(q=>p(permit(q.key)+'<br>'+esc(q.kind+' '+q.permit+' · '+q.state))).join('')+
   (t.key==='0702251004'?h('Is this one mine?')+p(step(210)+' · '+step(264))+
    p('Two copper agreements name Biga. A third permit covers sand and gravel. In 2022 the sales sheet used Don Andreas Soriano for 264 and Biga for 210. In 2025 the directory lists both at Biga.')+
    p(page('sales.pdf',1,'2022 sales table')+' · '+src('car2.html','2025 operator profile')+' · '+pickYear('PHL0035')+' '+pickYear('PHL0140')):'')+
   p(anchor('phvii','114 mapped barangays')+' · '+anchor('phoutput','98 with reported production')+' · '+file('localities','Boundary checks'))
 }
 function directory(t){
  const links=t.matches?t.matches.split(' ').map(town).join(' '):''
  return h(t.product+' · '+t.city)+p(esc(t.locality))+
   (links?p(links):warn('Location review · '+t.review))+
   grid([['Authority',t.kind],['Permit',t.permit],['Directory label',t.state],['Effectivity',t.issued],['Expiration',t.expires],['Area · ha',t.ha],['Province',t.province]])+
   (t.kind==='MPP'?warn('Processing permit. Excluded from extraction markers.'):'')+
   (['R214','R215','R216'].includes(t.key)?warn('Amendment text ends at N on this PDF. No missing number supplied.'):'')+
   (['R13','R14','R17'].includes(t.key)?p('The '+src('car2.html','Carmen Copper profile')+' confirms the permit and status. Its approval field and the directory’s effectivity field report different date information.'):'')+
   p(page('reg7.pdf',t.pdf,'MGB Region VII · PDF '+t.pdf)+' · band '+esc(t.band)+' · '+esc(t.top)+'–'+esc(t.bottom)+' pt from top.')+
   p('CY 2025 covers Cebu and Bohol. 211 rows say producing, 48 say otherwise. A status in this edition does not establish current activity.')+
   p(file('directory','All 259 listings')+' · '+src('reg7.html','Publisher'))
 }
 const candidates=d.resources.map(a=>d.working.find(t=>t.key===a.key)||a)
 function survey(t){
  return h(t.mineral+' · '+t.listed)+(t.key==='M621'?p(step(246,'Check the three Hinatuan positions')):t.key==='M622'?p(step(266,'Test the Taganito distance')):'')+p(esc(t.status)+' · '+esc(t.layer)+' · MGB '+esc(t.oid))+
   (t.site?p(pin(t.site))+p('Boundary check · '+esc(address(t)))+p(esc(t.review)+(t.review.includes('RA ')?' · '+src('ra'+t.review.slice(-4)+'.html','Province record'):''))+core(t):
   t.extent?warn('Off map · '+t.review+'. '+(t.key==='M479'?'No containing barangay. No snapping.':'Davao alone is ambiguous.')):
    p('This layer maps only operating or formerly worked labels. The resource is retained in the register.'))+
   (t.review?.endsWith('8470')?p('The name Davao applied to Davao del Norte. New Bataan and Maragusan became part of Compostela Valley, renamed Davao de Oro. This history fits the label without dating the survey. '+src('ra6430.html','RA 6430')+' · '+src('ra11297.html','RA 11297')):'')+
   (t.key==='M459'?p('RA 7228 prints Maasin. RA 5866 names Kablacan and Maasim together under South Cotabato. The point falls in Kablacan today. '+src('ra7228.html','Compare §1')):'')+
   (t.extent?p(src(t.extent,'Single-object extent')+' · '+src(t.batch,'Group check')+' · '+esc(t.psgc||'No boundary code')):'')+
   p('The public layer omits mine names and status dates. Coordinates come from its point extents. The digits returned by the service do not establish field precision.')+
   (t.key==='M390'?p(jump('projects/PHX-1','Compare the named Lepanto site')):t.key==='M622'?p(jump('projects/PHX-3','Compare the Taganito agreement')):'')+
   p(src(t.file,'Survey response')+' · result '+esc(t.ordinal)+' · '+file('resources','707 resources'))+
   p(anchor('phop','49 operating labels')+' · '+anchor('phstopped','45 stopped labels')+' · '+file('working','95 location checks'))
 }
 function projects(t){
  const ag=d.agreement[0]
  const describe={
   'PHX-1':()=>p('The prospectus gives a mine site in Mankayan. The later report labels longitude “south”. East is our explicit trial. '+page('mineco.pdf',56,'Prospectus · PDF 56')+' · '+page('le.pdf',16,'2017 limits'))+
    p('The Victoria veins have distinct evidence. Quartz Th is 180.9–218.0 °C and sphalerite 184.2–227.5 °C. Both accounts give a combined maximum of 227.8 °C. The readings needed to explain 0.3 °C are absent.')+
    p(page('mineco.pdf',63,'Prospectus · PDF 63')+' · '+page('le.pdf',37,'MGB-Petrolab attribution')+' · '+jump('growth/E10','Quartz and carbonate sequence'))+
    p(pickYear('PHL0036')+' '+pickYear('PHL0050')+' '+jump('survey/M390','Unnamed Cu–Au symbol'))+
    p('A separate study in the same district · '+jump('thermal/Q6','Suyoc quartz inclusions')),
   'PHX-2':()=>p('The technical report gives 12°28′ N, 123°24′ E at minute precision. A mine and its processing plant have separate entries. No transfer of the project point to the plant.')+
    p(page('mas.pdf',41,'2016 technical report · PDF 41')+' · '+pickYear('PHL0044')+' '+pickYear('PHL0045')),
   'PHX-3':()=>p(step(266,'Test all 42 signed corners'))+plan(t.key)+p(esc(ag.holder+' · '+ag.number))+
    grid([['Agreement list',ag.minerals],['Reported area · ha',ag.area],['WGS84 area · ha',ag.ellipsoid_ha],['Approval field · UTC',ag.approved],['Expiry field · UTC',ag.expiry]])+
    p('The issuer reports 4,863 ha, a grant on June 18, 2009 and 8.6 million wet metric tonnes of ore shipped or delivered in 2024. It describes saprolite and limonite. Keep the different agreement dates and commodity labels visible.')+
    p(src('taganito.json','MGB 507')+' · '+page('nickel.pdf',53,'Grant')+' · '+page('nickel.pdf',69,'Ore sales')+' · '+page('nickel.pdf',10,'HPAL link'))+
    p(pickYear('PHL0033')+' '+pickYear('PHL0028')+' '+jump('survey/M622','Unnamed Ni symbol'))
  }
  return h(t.name)+p(pin(t.key)) +p(esc(t.kind+' · '+address(t)))+describe[t.key]()+core(t)+p(file('projects','Project references'))
 }
 function annual(t){
  const target=t.target?(t.target.startsWith('Q-')?'':t.target.startsWith('PHX-')?jump('projects/'+t.target,'Open project evidence'):town(t.target)):''
  return h(t.name)+p(esc(t.operator+' · '+t.place))+grid([['Products',t.commodities],['USGS entries',t.entries],['Review',t.scope]])+
   (t.note?p(esc(t.note)):'')+traces(t)+(t.key==='PHL0079'?p(step(246)):t.key==='PHL0043'?p(jump('balatoc/F1','Acupan fluids')):'')+p(target+(t.core?' '+anchor('mine/'+t.core,t.core):''))+
   h('Philippines · 84 facility IDs')+p('13 have core positions. Among the remaining 71, this review identifies one site, two agreement matches, five operation matches, twelve related leads and 51 still open.')+
   p(['PHL0036','PHL0033','PHL0035','PHL0140','PHL0050','PHL0028','PHL0045','PHL0044'].map(pickYear).join(' '))+
   p('The 268 core records and 264 supplementary markers can overlap. '+anchor('phwork','Show the supplement')+' · '+file('yearbook','Identity checks')+' · '+link(repo+'Yearbook.csv','Facility entries'))
 }

 function plot(t){
  const k=t.key[0],a=d.thermal.filter(r=>r.key[0]===k),color=({Q:gold,S:teal,C:blue})[k]
  const x=v=>40+56*v,y=v=>169-(v-160)*.94
  let s=txt(11,17,'Th · °C')+txt(295,17,t.vein,color,'end')
  for(const v of [180,220,260,300])s+=txt(33,y(v)+4,v,'#bbd0df','end')+'<path stroke="#20394c" d="M40 '+y(v)+'H290"/>'
  for(let i=0;i<=4;i++)s+=txt(x(i),187,i,'#bbd0df','middle')
  s+='<path stroke="#547383" d="M40 29V169H292" fill="none"/>'+txt(161,207,'Salinity · wt% NaCl equivalent','#cce1eb','middle')
  const point=r=>'<circle cx="'+x(r.salt)+'" cy="'+y(r.th)+'" r="3.8" stroke="#071b28" fill="'+color+'"><title>'+esc(r.key+' · '+r.th+' °C · '+r.salt+' wt%')+'</title></circle>'
  s+=a.map(point).join('')+'<circle cx="'+x(t.salt)+'" cy="'+y(t.th)+'" r="7.4" stroke="white" fill="none" stroke-width="1.7"/>'
  return svg(t.vein+' inclusions. Selected '+t.key+' at '+t.th+' °C and '+t.salt+' wt% NaCl equivalent.',310,217,s)
 }
 function thermal(t){
  const k=t.key[0],a=d.contrast.find(v=>v.key===k),rows=d.thermal.filter(r=>r.key[0]===k&&r!==t)
  const avg=key=>rows.reduce((s,r)=>s+Number(r[key]),0)/rows.length
  const x=avg('salt'),y=avg('th')
  const sum=f=>rows.reduce((s,t)=>s+f(t.salt-x,t.th-y),0)
  const drop=sum((a,b)=>a*b)/Math.sqrt(sum(a=>a*a)*sum((a,b)=>b*b))
  return h('Suyoc · '+t.key+' · '+t.vein)+p(d.contrast.map(r=>jump('thermal/'+r.key+'1',r.vein,k===r.key)).join(' '))+
   plot(t)+p('White ring · row '+t.row+' in the '+esc(t.vein.toLowerCase())+' panel. A shared row number across panels carries no sample identity.')+
   grid([['Th · °C',t.th],['Final ice melt · °C',t.ice],['Printed wt% NaCl eq.',t.salt],['Recalculated',t.computed]])+
   p('Use the magnitude of the freezing depression θ in °C. The paper gives 1.78θ − 0.0442θ² + 0.000557θ³. All 56 rows agree at one decimal place.')+
   h('Does one inclusion drive the pattern?')+
   grid([['Observations',a.n],['Pearson r',a.pearson],['Without '+t.key,drop.toFixed(5)],['Any single omission',a.drop_min+' to '+a.drop_max],['Spearman ρ',a.spearman]])+
   p(jump('thermal/'+a.key_min,'Lowest r · omit '+a.key_min)+' '+jump('thermal/'+a.key_max,'Highest r · omit '+a.key_max))+
   p(k==='Q'?'The association stays positive. The authors propose dilution by meteoric water. The pattern alone cannot identify a mixing process.':'The sign depends on which row is omitted. No stable temperature–salinity trend in this check.')+
   p('The authors give a modal band of '+a.band_min+'–'+a.band_max+' wt%. It contains '+a.in_band+' of '+a.n+' printed salinities, counting both ends. The full range is '+a.low+'–'+a.high+'.')+
   p(page('suy.pdf',60,'Table 2 · row '+t.row)+' · '+page('suy.pdf',11,'Calculation')+' · '+page('suy.pdf',51,'Fig. 9')+' · '+page('suy.pdf',18,'Interpretation'))+
   p(jump('isotopes/'+k,'Compare isotope evidence')+' '+jump('growth/E2','See the vein crossing'))+
   p(file('thermal','56 readings')+' · '+file('contrast','Sensitivity checks'))
 }
 function isotopes(t){
  const q=d.isotopes.filter(v=>v.panel===t.key)
  return h(t.vein+' · isotope evidence')+p('Heating separated quartz above 700 °C released inclusion fluids for the hydrogen isotope measurement. Each group has one printed δD. These are bulk measurements.')+
   grid([['Fluid δD · ‰',q[0].fluid_dD],['Modal Th · °C',q[0].th_low+'–'+q[0].th_high],...q.flatMap((v,i)=>[
    ['Quartz δ¹⁸O · '+(i+1),v.quartz_d18O+'‰'],['Water δ¹⁸O · derived',v.water_low+' to '+v.water_high+'‰'],['Pyrite δ³⁴S',v.pyrite_d34S?v.pyrite_d34S+'‰':'No printed value']])])+
   p('No isotope value is assigned to an individual heating-stage row. '+page('suy.pdf',61,'Table 3')+' · '+page('suy.pdf',12,'Methods')+' · '+file('isotopes','Rows'))+
   p(jump('thermal/'+t.key+'1','Compare the '+t.n+' individual inclusions'))
 }
 function growth(t){
  return h(t.area+' · '+t.key)+p(esc(t.texture))+(t.earlier?p('<b>'+esc(t.earlier+' → '+t.later)+'</b>'):warn('No order assigned.'))+
   p(esc(t.limit))+
   p(page(t.file,t.pdf,t.locator)+(t.key==='E2'?' · '+page('suy.pdf',46,'Photograph · Fig. 4d'):['E1','E3','E4'].includes(t.key)?' · '+page('suy.pdf',48,'Fig. 6'):''))+
   (t.file==='suy.pdf'?p('The paper groups fluid readings by vein type. The crossing at Elizabeth does not date an individual inclusion.')+
    p(jump('thermal/S1','Quartz–sulfide')+' '+jump('thermal/C1','Quartz–carbonate')):
    p(jump('projects/PHX-1','Lepanto and Victoria references')))+p(file('growth','Texture and event checks'))
 }
 const tabs={
  trials:['Boundaries',district.operations,t=>'MPSA '+t.number+' · '+t.model,trials,'246-WGS84'],
  rights:['Caraga',district.titles,t=>t.holder,rights,'246'],
  profiles:['Output',district.profiles,t=>t.heading,profiles,'h23'],
  editions:['Editions',district.editions,t=>t.permit+' · '+t.holder,editions,'D23-MPSA-246'],
  catalogue:['Contracts',district.catalogue,t=>t.name,catalogue,'98'],
  balatoc:['Acupan',district.balatoc,t=>t.host+' · '+t.phase,fluids,'F5'],
  events:['Balatoc',district.events,t=>t.stage+' · '+t.area,events,'B1'],
  towns:['Barangays',d.localities,address,towns,'0702251004'],
  directory:['Permits',d.directory,t=>t.city+' · '+t.kind+' '+t.permit,directory,'R13'],
  survey:['Survey',candidates,t=>t.listed+' · '+t.mineral+' · '+t.status,survey,'M390'],
  projects:['Projects',d.projects,t=>t.name,projects,'PHX-3'],
  yearbook:['Yearbook',d.yearbook,t=>t.name,annual,'PHL0036'],
  thermal:['Inclusions',d.thermal,t=>t.vein+' · '+t.th+' °C',thermal,'Q6'],
  isotopes:['Isotopes',d.contrast,t=>t.vein,isotopes],
  growth:['Growth',d.growth,t=>t.area+' · '+t.texture,growth,'E2']
 }
 const [tab='towns',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.towns
 $('shBook').innerHTML='<style>#suPanel{overflow-wrap:anywhere}#suPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#suPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#suPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#suPanel table{table-layout:fixed;width:100%;min-width:0}#suPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#suPanel th{width:43%}#suPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="suPanel"><h3>Philippines · Workings and vein fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (list.length>30?'<label>Find a record<input type="search" id="suFind" placeholder="ID, place, permit or value"></label>':'')+
  '<div id="suChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="suPrev">← Previous</button><button class="inlineButton" id="suNext">Next →</button></nav><div id="suRead"></div>'+
  docs()+p(link(repo+'Suyoc.md','Suyoc methods')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('suPrev'),next=$('suNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('suChoose').innerHTML='No matching record';$('suRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('suChoose').innerHTML=pick('suPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('suPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('suRead').innerHTML=render(t)+p(anchor('registers/suyoc/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('suFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>Object.values(t).join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
