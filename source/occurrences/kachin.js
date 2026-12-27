// One group is one Yearbook ID. Only positions cited by that ID are drawn here.
function kachinView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const d=data.kachin,[tab,id]=focus?focus.split('/'):['groups']
 const tabs={groups:'Rare earth tanks',sites:'SWAsia survey',links:'Cross-checks',isotopes:'Inclusion water',thermal:'Heat & salinity',growth:'Growth order',sulfur:'Sulfide isotopes',assays:'Vein assays'}
 const nav=(k,t)=>go('kachin/'+k,t||tabs[k],tab===k)
 const source='https://doi.org/10.5066/P9OCRYYO'
 const grid=a=>'<table><tbody>'+a.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const point=k=>k?link('#mine/'+k,'Globe · '+k):''
 const cite=r=>note(r.note)+link(r.url,r.locator)+' '+point(r.site)
 const tanks=new Map()
 for(const [f,n,x,y,confidence,date,imagery,town,district,pc]of d.tanks){
  if(!tanks.has(f))tanks.set(f,[])
  tanks.get(f).push({n,x:+x,y:+y,confidence,date,imagery,town,district,pc})
 }
 function show(intro,key,initial,group,label,detail,after){
  const rows=d[tab],menu=Object.keys(tabs)
  const credit=tab==='groups'?'Townships from MIMU via '+link('https://data.humdata.org/dataset/cod-ab-mmr','HDX · CC BY-IGO')+'. States checked with Myanmar Analytics Project / '+link('https://www.geoboundaries.org/','geoBoundaries · CC BY 4.0')+'. Derived checks by Mineral Globe.':tab==='sites'||tab==='links'?link(source,'USGS · SWAsia, 2022 release'):'Mawchi · '+link('https://doi.org/10.1016/j.oregeorev.2018.03.014','Myint et al. 2018')+'. Mosakhee is a separate prospect studied by Myint (2025).'
  $('shBody').innerHTML='<h3>Asia · facility evidence</h3><nav>'+menu.slice(0,3).map(k=>nav(k)).join('')+'</nav><h3>Mawchi · inside the veins</h3><nav>'+menu.slice(3).map(k=>nav(k)).join('')+'</nav><p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('krGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+link(repo+'Kachin-'+tab+'.csv','Download table')+' · '+link(repo+'Kachin-sources.csv','Sources & hashes')+'</p><small>'+credit+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' ')+' '+(tab==='groups'?tanks.get(r.facility).map(t=>t.town+' '+t.n).join(' '):''))]))
  list(rows,(r,q)=>(!$('krGroup').value||$('krGroup').value===group(r))&&index.get(r).includes(q),label,
   r=>detail(r)+'<p>'+link('#registers/kachin/'+tab+'/'+key(r),'Link to this record')+'</p>',rows.find(r=>key(r)===(id||initial)),after)
 }
 function groupDetail(r){
  const a=tanks.get(r.facility)
  return '<h4>'+esc(r.name+' · '+r.facility)+'</h4><p>'+r.through_2024+' through 2024 · '+r.later+' observed in 2025</p>'+
   '<div id="krPlot" data-facility="'+r.facility+'"></div><small>North up · local metres. Filled through 2024, hollow in 2025. Gold ring marks the map reference.</small>'+
   pick('krTank','Inspect a tank',a.map(t=>[t.n,'#'+t.n+' · '+t.date+' · '+t.confidence]),r.ref||a[0].n)+'<div id="krReading" aria-live="polite"></div>'+
   note(r.ref?'The high-confidence tank with the smallest sum of distances to the through-2024 group. No pit or entrance location established.':'Position withheld · no high-confidence tank through 2024.')+point(r.site)+
   grid([['Yearbook',r.status+' · since '+r.since],['Reported',r.pits+' pits · '+r.clusters+' clusters'],['Through 2024',r.high+' high · '+r.medium+' medium · '+r.low+' low'],['Span',r.span_m+' m through 2024'],['25 m groups',r.single25],['250 m groups',r.single250]])+
   note(r.single25!==r.clusters||r.single250!=='1'?'The distance test differs from the published grouping. Retain the original IDs.':'')+
   '<small>Checks use direct links at each distance independently. The Yearbook reports two grouping stages. The exact procedure is unknown. Observation dates do not establish when extraction began.</small>'+
   note(+r.ne_conflicts?r.ne_conflicts+' cited points fall outside Myanmar on the reference outline. '+(+r.mimu_conflicts?'MIMU and geoBoundaries disagree.':'MIMU and geoBoundaries support the reported state.'):'')+
   '<p>'+link(r.pdf,'Yearbook · p. '+r.print_page)+' · '+link(data.yearbook.source,'Facility footnote')+' · '+link('https://doi.org/10.5066/P1BSFNQ2','Padilla & Lederer')+' · '+link(repo+'Kachin-tanks.csv','All 9,744 observations')+'</p>'
 }
 function plot(){
  const root=$('krPlot'),sel=$('krTank'),r=d.groups.find(v=>v.facility===root.dataset.facility),a=tanks.get(r.facility)
  const rad=Math.PI/180,cos=Math.cos(a[0].y*rad)
  const x=a.map(t=>(t.x-a[0].x)*111320*cos),y=a.map(t=>(a[0].y-t.y)*110900)
  const extent=z=>Math.max(...z)-Math.min(...z)
  const s=Math.min(265/Math.max(1,extent(x)),155/Math.max(1,extent(y))),bar=[200,100,50,20,10,5,2,1,.5,.1].find(v=>v*s<91)
  const pos=(z,i)=>s*(z[i]-(Math.max(...z)+Math.min(...z))/2)
  function paint(){
   const t=a.find(v=>v.n===sel.value)
   root.innerHTML='<svg viewBox="0 0 320 218" style="display:block;width:100%;max-width:480px;background:#0b2028;border-radius:8px" role="group" aria-label="Cited tank positions">'+
    '<path d="M18 32V13l-4 7m4-7 4 7M16 198h'+bar*s+'" stroke="#b5d1d7" stroke-width="1.5" fill="none"/><text x="12" y="47" font-size="11" fill="#c6e1e8">N</text><text x="16" y="212" font-size="11" fill="#c6e1e8">≈ '+bar+' m</text>'+
    a.map((v,i)=>'<g transform="translate('+(162+pos(x,i))+' '+(100+pos(y,i))+')" data-number="'+v.n+'" role="button" tabindex="0" style="cursor:pointer" aria-label="Tank '+v.n+' · '+v.date+'"><circle r="8" fill="transparent"/>'+
     (v.n===r.ref?'<circle r="7" stroke="#f7c66e" stroke-width="2" fill="none"/>':'')+
     (t===v?'<circle r="10" stroke="white" stroke-dasharray="2 2" fill="none"/>':'')+
     '<circle r="4" fill="'+(v.date.startsWith('2025')?'#0b2028':'#74ddcb')+'" stroke="#74ddcb" stroke-width="1.6"/></g>').join('')+'</svg>'
   $('krReading').innerHTML=grid([['SHP record',t.n+' · FID '+(+t.n-1)],['Imagery',t.imagery+' · '+t.date],['Confidence',t.confidence],['Position',t.y.toFixed(6)+', '+t.x.toFixed(6)],['MIMU',t.pc?t.town+' · '+t.district+' · '+t.pc:'Outside township polygons']])
  }
  root.onclick=root.onkeydown=e=>{
   const n=e.target.closest('[data-number]')?.dataset.number
   if(!n||e.type==='keydown'&&![' ','Enter'].includes(e.key))return
   e.preventDefault();sel.value=n;paint()
   if(e.type==='keydown')root.querySelector('[data-number="'+n+'"]').focus()
  }
  sel.onchange=paint;paint()
 }
 if(tab==='groups')return show('278 USGS rare earth facilities in Myanmar. A cited tank can locate a group. Confidence describes the imagery classification. The underlying facility status remains an assumption.',
   r=>r.facility,'MMR0378',r=>r.decision,r=>r.facility+' · '+r.name,groupDetail,plot)
 if(tab==='sites')return show('15 September 2021 · 719 facility IDs across ten countries. Nine positions withheld. Mixed mine and plant records may locate processing infrastructure.',
  r=>r.uid,'IND267',r=>r.country,r=>r.uid+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4>'+point(r.site)+
   grid([['Country',r.country],['District',r.place],['Operator',r.operator],['Class',r.kind],['Products',r.commodity],['2021 status',r.status],['Decision',r.decision],['Accuracy',r.accuracy==='A'?'Approximate':r.accuracy==='E'?'Source exact':r.accuracy]])+
   (d.links.some(v=>v.uid===r.uid)?'<nav>'+nav('links/'+d.links.find(v=>v.uid===r.uid).facility,'Yearbook comparison')+'</nav>':'')+
   d.features.filter(v=>v.uid===r.uid).map(v=>'<h4>Feature '+v.feature+'</h4>'+grid([['Label',v.label],['Name',v.name],['Product',v.commodity],['Form',v.form],['Coordinates',v.lat+', '+v.lon],['Geometry',v.y+', '+v.x],['Country check',v.point_iso||'Unassigned'],['Position citation',v.location_ref],['References',v.references]])).join('')+link(repo+'Kachin-features.csv','Survey rows'))
 if(tab==='links')return show('Compare the survey and the 2024 Yearbook. IDs belong to different editions. Links identify facilities at operation scale.',
  r=>r.facility,'MMR0094',r=>r.decision,r=>r.facility+' · '+r.name,r=>note(r.decision+' · '+r.note)+
   grid([['Survey',r.uid+' · '+r.earlier],['Operator',r.prior_operator],['Place',r.earlier_place],['Status',r.prior_status],['Yearbook',r.entries+' · '+r.name],['Operator',r.operator],['Place',r.locality],['Status',r.status]])+
   link(r.prior_url,'Earlier inventory')+' · '+link(r.url,'Yearbook')+' '+point(r.site)+'<nav>'+ (r.uid.startsWith('MMR')?go('baksan/sites/'+r.uid,'Review earlier site'):nav('sites/'+r.uid,'Survey record'))+'</nav>')
 const item=r=>r.id
 if(tab==='isotopes')return show('Table 3 · per mil SMOW. Twelve bulk extractions of inclusion water, three measurements on tourmaline and 20 blanks. Water oxygen values are calculated. No individual inclusion or broth composition inferred.',
  item,'O8',r=>r.hydrogen,r=>r.sample+' · '+r.mineral+' · '+r.stage,r=>
   '<h4>'+esc(r.sample+' · '+r.mineral)+'</h4>'+grid([['Stage',r.stage],['Material',r.habit+' · '+r.rock],['δD medium',r.hydrogen],['δD',r.dd_smow_per_mil?r.dd_smow_per_mil+'‰':'Unreported'],['Mineral δ¹⁸O',r.d18o_mineral_smow+'‰'],['Water δ¹⁸O',r.calculated_water_d18o+'‰ · calculated'],['Temperature',r.temp_c+' °C · '+r.basis]])+
   (r.hydrogen==='Inclusion water'?'<p>Vacuum heating above 700 °C, chromium reduction and VG 602D mass spectrometry. Authors estimate about ±5‰ for inclusion samples.</p>':'')+
   cite(r)+' · '+link(r.url.split('#')[0]+'#page=21','Hydrogen methods')+
   '<nav>'+d.thermal.filter(x=>x.locality==='Mawchi'&&x.mineral.toLowerCase()===r.mineral).map(x=>nav('thermal/'+x.id,x.stage+' · population only')).join('')+'</nav>')
 if(tab==='thermal')return show('Population ranges. Salinity is in wt% NaCl equivalent. Th is homogenization temperature. Endpoints are unpaired. The studies give no tank or Yearbook sample IDs.',
  item,'F2',r=>r.locality,r=>r.locality+' · '+r.mineral+' · '+r.stage,r=>
   grid([['Host',r.mineral],['Stage',r.stage],['Th',r.th_min_c+'–'+r.th_max_c+' °C'],['Ice melt',r.ice_c_as_printed&&r.ice_c_as_printed+' °C'],['Salinity',(r.upper_bound==='exclusive'?'< ':r.min_wt_pct_nacl_eq+'–')+r.max_wt_pct_nacl_eq+' wt% NaCl eq.'],['Method',r.method+' · PDF '+r.methods_pdf]])+cite(r))
 if(tab==='growth')return show('Read each observation locally. Replacement and crosscutting constrain order. Overlap and intergrowth can coexist with later replacement elsewhere.',
  item,'G4',r=>r.locality,r=>r.locality+' · '+r.mineral+' / '+r.other,r=>
   grid([[r.order==='Open'?'Mineral':'Earlier',r.mineral],[r.order==='Open'?'Associated':'Later',r.other],['Evidence',r.relation],['Order',r.order]])+cite(r))
 if(tab==='sulfur')return show('Table 2 · δ³⁴S in sulfide minerals. Retain repeated sample IDs. All eight chalcopyrite type labels are disputed. No sulfur concentration in solution follows from these values.',
  item,'L18',r=>r.mineral,r=>r.id+' · '+r.sample+' · '+r.mineral,r=>
   grid([['Sample',r.sample],['Printed phase',r.printed],['Stage',r.stage],['δ³⁴S',r.d34s_cdt_per_mil+'‰ CDT'],['Method',r.method+' · PDF 20–21']])+cite(r)+' · '+link(r.url.split('#')[0]+'#page=61','Figure 10'))
 if(tab==='assays')return show('Table 1 · tin and tungsten trioxide at successive mine levels. The assay table has no shared key to the fluid samples. No point assigned to a vein.',
  item,'R7',r=>'Level '+r.level,r=>'Vein '+r.vein+' · level '+r.level,r=>
   grid([['Vein',r.vein],['Level',r.level],['Sn',r.sn_pct+'%'],['WO₃',r.wo3_pct+'%'],['Total',r.total_pct+'%']])+cite(r))
}
