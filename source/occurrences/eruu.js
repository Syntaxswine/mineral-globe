// The point locates a licence area. The event belongs to the reporting scope.
function eruuView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites'],d=data.eruu
 const tabs={sites:'Projects',archive:'Archive',checks:'Code review',planning:'Map sheets',filings:'Assessments',history:'Area history',corners:'Vertices',geometry:'Boundaries',production:'Output',trail:'Field checks',inclusions:'Inclusions',compositions:'Composition',gases:'Volatiles',growth:'Growth',formation:'Pressure'}
 const get=(t,k)=>d[t].find(r=>r.id===k)
 const nav=(t,k,l)=>go('eruu/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&t===tab)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:6px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const parts=s=>s?s.split(' | '):[]
 const old=k=>go('anas/licences/'+k,'Cadastre · '+k)
 const related=(t,key,name)=>d[t].filter(key).map(v=>nav(t,v.id,name?name(v):v.id)).join(' ')
 const codes=s=>join(...parts(s).map(k=>get('sites',k)?nav('sites',k,k):data.anas.licences.some(r=>r.id===k)?old(k):esc(k)))
 const project=k=>join(related('filings',v=>parts(v.codes).includes(k)),related('checks',v=>v.code===k,v=>v.entry),related('trail',v=>v.key===k),get('geometry',k)?nav('geometry',k,'Bayangol boundaries'):'')
 const by=k=>r=>r[k]||'Unclassified'
 const point=k=>go('map/'+k,'Map · '+k)
 const fmt=(x,n=2)=>Number(x).toFixed(n)
 function show(initial,intro,group,label,details){
  const rows=d[tab],keys=Object.keys(tabs)
  const band=(s,a,b)=>'<h3>'+s+'</h3>'+join(...keys.slice(a,b).map(t=>nav(t)))
  $('shBody').innerHTML=band('Mongolia · follow the filing',0,5)+band('Eruu Valley and Yearbook checks',5,10)+band('Modoto · Lidernaya vein',10)+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('erGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+link(repo+'Eruu-'+tab+'.csv','Register')+' · '+link(repo+'Eruu-sources.csv','Sources and hashes')+' · '+link(repo+'Eruu.md','How to verify')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('erGroup').value||group(r)===$('erGroup').value)&&index.get(r).includes(q),label,
   r=>details(r)+note(r.note)+(r.source?'<p>'+link(r.source,r.locator||'Open original source')+'</p>':'')+
     '<p>'+link('#registers/eruu/'+tab+'/'+r.id,'Link to this record')+'</p>',get(tab,id||initial))
 }
 const svg=(name,v,html)=>'<svg id="'+name+'" style="display:block;width:100%;max-width:560px;height:auto;max-height:none;pointer-events:auto;stroke:none;margin:12px auto;background:#112835;border-radius:8px" viewBox="0 0 '+v+'" xmlns="http://www.w3.org/2000/svg">'+html+'</svg>'
 const scopes={
  'tz22-9837':'Fund 9837 names iron and zinc together across two codes. The tags miss төмөр (iron). Do not allocate both commodities to each parcel.',
  'tz25-10858':'The Manakht filing concerns construction stone and crushed aggregate. The licence also names Oyu Tolgoi and lists metals. The filing cannot verify their extraction.',
  'tz25-11102':'Material conflict. The project title describes construction stone. The March register lists brick clay. Check the project revision before attributing either product.'
 }
 const land=d.geometry.slice(0,5)
 function diagram(k){
  const colors=['#e1bc65','#86d9cc','#97bdea','#a6c686','#d696ac']
  const xy=([x,y])=>fmt(14+(x-107)*2900)+','+fmt(13+(49.668-y)*4476)
  return svg('erAreas','530 201',land.map((v,i)=>{
    const path=JSON.parse(v.shape).map(ring=>'M'+ring.map(xy).join('L')+'Z').join(' ')
    return '<a href="#registers/eruu/geometry/'+v.id+'"><title>'+v.id+'</title><path d="'+path+'" fill="'+colors[i]+'" fill-rule="evenodd" fill-opacity="'+(v.id===k?'.92':'.43')+'" stroke="'+colors[i]+'" stroke-width="1.5"/></a>'
   }).join('')+'<text x="14" y="186" font-size="13" fill="#deede9">N ↑   March 2025   ·   licence boundaries</text><path d="M468 178h40" stroke="#deede9" stroke-width="2"/><text x="425" y="182" font-size="12" fill="#deede9">1 km</text>')+
   join(...land.map(r=>nav('geometry',r.id)))+note('Select an area. The small cutout in MV-016947 is the water protection exclusion. The diagram cannot locate a pit or establish flooding.')
 }
 if(tab==='sites')return show('MV-016947','178 additional references from the March 2025 cadastre. A feasibility entry may concern a proposed development. The marker lies inside a licence area.',by('commodity'),r=>r.id+' · '+r.name,r=>
  title(r.name+' · '+r.native)+note(r.decision)+parts(r.entries).map(k=>note(scopes[k])).join('')+grid([['Cadastre material',r.commodity],['Index terms',parts(r.entries).map(k=>get('archive',k)?.keywords).filter(Boolean).join(' / ')],['Holder',r.holder],['District',r.district+' · '+r.province],['Control',r.control],['Reported ha',r.area_ha],['Reference',fmt(r.lat,5)+', '+fmt(r.lon,5)]])+
  join(point(r.site),old(r.id),...parts(r.entries).map(k=>nav('archive',k)))+project(r.id)+
  (r.id==='MV-016947'?diagram(r.id)+join(nav('history','A3','Why a hole?'),nav('production','P5041-3','Ore mined')):''))
 if(tab==='archive')return show('tz22-10016','National Geological Survey · 20 lists from 2020–25. Entries index reports. Search terms are extracted from the page and can miss wrapped text. A fund number alone cannot establish identity.',by('kind'),r=>r.id+' · '+(r.keywords||r.district||r.kind),r=>
   title(r.kind+' · '+r.fund)+note(scopes[r.id])+grid([['Series',r.year],['Date in text',r.date],['Page / row',r.pdf+' / '+r.serial],['Opening words',r.district],['Terms',r.keywords],['Older dates',r.historical],['Printed tokens',r.printed]])+
   codes(r.codes)+join(related('checks',v=>v.entry===r.id,v=>v.code+' · '+v.decision),related('planning',v=>parts(v.funds).includes(r.fund),v=>'Sheet · '+v.number),related('archive',v=>v.id!==r.id&&r.fund===v.fund,v=>'Also '+v.id)))
 if(tab==='checks')return show('tz22-10016-1','Each decision refers to the literal archive entry and the original cadastre. The separate survey check resolves the topology of MV-016947.',by('decision'),r=>r.code+' · '+r.entry,r=>
   title(r.code)+note(r.decision)+grid([['As printed',r.token],['Code form',r.form],['List',r.kind],['Extraction term',r.term],['Agreements',r.agreement]])+join(nav('archive',r.entry),codes(r.code)))
 if(tab==='planning')return show(d.planning.find(v=>v.number==='260').id,'National Institute of Regional Development · planning and reference only. All 1,075 locations are map sheet centres. None are plotted. Fund matches are leads.',by('mineral'),r=>r.number+' · '+r.mineral+' · '+r.sheet,r=>
   title('No. '+r.number+' · '+r.sheet)+note(r.precision)+join(...data.naito.khajuu.filter(v=>v.planning===r.id).map(v=>go('naito/khajuu/'+v.id,'Inspect ore-body evidence')))+grid([['Commodity code',r.mineral],['Funds',r.funds],['Code leads',r.codes]])+
   codes(r.codes)+join(...parts(r.entries).map(k=>k.startsWith('Paro/')?link(repo+'Paro-'+k.split('/')[1]+'.csv',k):nav('archive',k)))+
   (['363','364','365'].includes(r.number)?nav('inclusions','I4','Separate study · Lidernaya'):''))
 if(tab==='filings')return show('E8975','Compare scope, date and licence field. Surface and underground projects can share a deposit name.',by('company'),r=>r.id+' · '+r.scope,r=>
   title(r.scope)+grid([['Operator',r.company],['Approved',r.approved],['Field 11',r.label]])+codes(r.codes)+join(go('anas/reports/'+r.id,'View listing'),...parts(r.codes).filter(k=>get('geometry',k)).map(k=>nav('geometry',k,k))))
 if(tab==='history')return show('A3','Khandgait · the 2025 report describes three changes to MV-016947. Check its account against the earlier surveys.',by('code'),r=>r.date+' · '+r.remaining_ha+' ha',r=>
   title(r.date)+grid([['Change, ha',r.change_ha],['Remaining, ha',r.remaining_ha]])+join(nav('sites',r.code),nav('geometry',r.code,'See the cutout'),nav('corners','p344-2','Vertex 2'),nav('trail','T10','Earlier account')))
 if(tab==='corners')return show('p344-2','Compare both survey tables with the unrounded cadastre. Residuals are cadastre minus survey in arcseconds. The ring returns to vertex 2 at row 28.',by('file'),r=>r.file+' · '+r.row+' · '+r.role,r=>
   title(r.role+' · '+r.row)+grid([['Printed E then N',r.dms],['Cadastre',r.lon+', '+r.lat],['Δ east / north ″',r.dx_sec+' / '+r.dy_sec]])+
   join(nav('corners',(r.id.startsWith('p344')?'p6853':'p344')+'-'+r.row,'Other edition'),nav('geometry',r.code),nav('history','A3','Exclusion')))
 if(tab==='geometry')return show('MV-016947','Five Bayangol licences, two districts at Ulaanbulag and four corner checks for Tumurtiin Ovoo. These are cadastral controls.',by('kind'),r=>r.id+' · '+r.kind,r=>
   title(r.id+' · '+r.kind)+(r.area?grid([['Calculated ha',r.area]]):'')+join(point(r.site),old('MV-'+r.site.slice(4)))+
    (r.shape?diagram(r.id)+project(r.id)+join(nav('production','P5041-3','Compare scopes'),nav('trail','T7','Open Yearbook ID')):nav('trail',r.id.startsWith('U')?'T1':'T5','Yearbook check')))
 if(tab==='production')return show('P5041-3','Interim production. Keep scopes, units and dates separate. The 2024 joint report uses abbreviated units and two different cutoffs. Compare values within each row.',by('measure'),r=>r.company+' · '+r.date+' · '+r.measure,r=>
   title(r.measure+' · '+r.date)+note(r.scope)+grid([['Unit as reported',r.unit],[r.initial,r.base],['Actual',r.actual],[r.field,r.printed],[r.test,r.calculated]])+
   join(nav('filings',r.company==='Infinity Space'?'E8975':'E9712','Check reporting area'),nav('production','P7779-2','Check 90.8%'),nav('production','P4525-1','Cumulative check')))
 if(tab==='trail')return show('T1','The record for a town, the administrative district and the land inside a licence can describe different parts of one operation.',by('key'),r=>r.key+' · '+r.locator,r=>
   title(r.key)+join(r.key.startsWith('MNG')?go('anas/facilities/'+r.key,'Yearbook review'):nav('sites',r.key),related('trail',v=>v.key===r.key&&v.id!==r.id),
     ...({MNG0026:['tz22-10058'],MNG0034:['tz24-10330'],MNG0029:['ng22-9835','tz22-10016','ng25-11157','tz25-11132']}[r.key]||[]).map(k=>nav('archive',k)),
     related('geometry',v=>r.key==='MNG0026'?v.id.startsWith('U'):r.key==='MNG0034'?v.id.startsWith('Z'):r.key==='MNG0029'&&v.shape)))
 // A specimen can occur on multiple lines. Only connect related tables at specimen level.
 const same=(a,b)=>parts(a.replaceAll(' / ',' | ')).some(s=>parts(b.replaceAll(' / ',' | ')).includes(s))
 function specimen(r){
   const label={inclusions:v=>v.id+' · '+v.th_mean_c+' °C',compositions:v=>v.analyte,gases:v=>v.method+' · '+v.gas,
    growth:v=>v.kind,formation:v=>v.assumed_low_c+'–'+v.assumed_high_c+' °C'}
   return title('Compare by specimen')+join(...Object.keys(label).map(t=>related(t,v=>r.id!==v.id&&same(r.sample,v.sample),v=>tabs[t]+' · '+label[t])))
 }
 function plot(k){
  const x=t=>110+(t-100)*1.02
  return svg('erHeat','538 317','<g fill="#bed2d9" font-size="13">'+[100,200,300,400,500].map(t=>'<text x="'+x(t)+'" y="20" text-anchor="middle">'+t+'</text><path d="M'+x(t)+' 24v259" stroke="#304652"/>').join('')+
   d.inclusions.map((v,i)=>{
    const y=39+i*23,accent=v.id===k?'#f0c06e':'#8fd5cd'
    return '<a href="#registers/eruu/inclusions/'+v.id+'"><title>'+v.sample+' · '+v.context+' · '+v.th_mean_c+' °C</title>'+
     '<text x="10" y="'+(y+4)+'" fill="'+accent+'">'+v.sample+' · n'+v.th_n+'</text>'+
     '<path d="M'+x(v.th_min_c||v.th_mean_c)+' '+y+'H'+x(v.th_max_c||v.th_mean_c)+'" stroke="'+accent+'" stroke-width="4"/>'+
     '<circle cx="'+x(v.th_mean_c)+'" cy="'+y+'" r="'+(v.id===k?7:5)+'" fill="'+accent+'" stroke="#0c2535"/></a>'
   }).join('')+'<text x="10" y="306">Total homogenization · °C   /   observed range and mean</text></g>')
 }
 const host=r=>title(r.sample+' · '+r.host)+(r.context?'<p>'+esc(r.context)+'</p>':'')
 const sample=r=>r.sample+' · '+r.host
 if(tab==='inclusions')return show('I4','Schmidt, Kempe & Dandar · Table 1. Select a line to inspect the host. Each count applies to its own measurement. Homogenization can precede the estimated trapping temperature.',by('host'),r=>sample(r)+' · '+r.th_mean_c+' °C',r=>
   host(r)+plot(r.id)+grid([['Mean Th · °C',r.th_mean_c+' · n'+r.th_n],['Range · °C',r.th_min_c&&r.th_min_c+' to '+r.th_max_c],['Mode',r.mode],
    ['Ice melting · °C',r.tm_ice_c],['Solid CO₂ · °C',r.tm_co2_c],['Clathrate · °C',r.tm_cla_c],['Carbonic Th · °C',r.th_car_c],['Carbonic volume fraction',r.vf_car],['Salinity',r.salinity],['Basis',r.basis]])+
   '<p>[1] Bodnar (1993), freezing point. [2] Diamond (1992), clathrate. * No liquid CO₂. n.o. means unobserved. V and L indicate vapor and liquid.</p>'+specimen(r))
 if(tab==='compositions')return show('X1C-3','Calculated from microthermometry, Raman spectroscopy and petrography. Read ranges independently. One topaz composition spans two thermal groups.',by('analyte'),r=>sample(r)+' · '+r.analyte,r=>
    host(r)+grid([['Component',r.analyte],[r.unit,r.value]])+specimen(r))
 if(tab==='gases')return show('R5','The authors discuss some specimens together. Detection limits, fluorescence and unresolved phases matter.',by('method'),r=>sample(r)+' · '+r.gas,r=>
    host(r)+grid([['Method',r.method],['Observation',r.gas]])+specimen(r))
 if(tab==='growth')return show('G6','From vein fractures to later cavity growth. Compare observed textures with the proposed sequence. The paper leaves alternatives open.',by('kind'),r=>r.kind+' · '+r.early+' / '+r.late,r=>
    title(r.kind)+grid([['Earlier or proposed',r.early],['Later or proposed',r.late],['Specimen context',sample(r)]])+specimen(r))
 if(tab==='formation')return show('F5','Table 4. Change the assumed trapping temperature and the calculated pressure changes with it. Read each case separately.',by('host'),r=>sample(r)+' · '+r.assumed_low_c+'–'+r.assumed_high_c+' °C',r=>
    host(r)+grid([['Minimum · °C / bar',r.min_c+' / '+r.min_bar],['Method',r.min_method],['Assumed · °C',r.assumed_low_c+'–'+r.assumed_high_c],
    ['Calculated · bar',r.calculated_low_bar+'–'+r.calculated_high_bar],['Method',r.method]])+specimen(r))
}
