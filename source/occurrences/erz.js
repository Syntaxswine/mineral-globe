// Linked records are keyed by agency reference, never proximity.
const erzFacility=new Set(['KRN-WI2575','KRN-WI1698','KRN-WA1469','KRN-WA1472','KRN-WA1496','KRN-WA2107','LBG-893'])
function erzCaution(k){
 return erzFacility.has(k)?'Associated facility possible. The name suggests a plant, dump or stockpile. Extraction at this position is unconfirmed.':''
}
function erzCredit(k){
 const by=link('https://www.govdata.de/dl-de/by-2-0','dl-de/by-2-0')
 return ({BAY:'Datenquelle: '+link('https://www.lfu.bayern.de','Bayerisches Landesamt für Umwelt, www.lfu.bayern.de')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0'),
  SAX:'Sächsisches Landesamt für Umwelt, Landwirtschaft und Geologie · '+by,
  LBG:'© Landesamt für Bergbau, Geologie und Rohstoffe Brandenburg · '+by,
  KRN:'KRZN · Kleve, Viersen, Wesel · '+link('https://www.govdata.de/dl-de/zero-2-0','dl-de/zero-2-0')})[k]
}
function erzView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const d=data.erz,[tab,id]=focus?focus.split('/'):['workings']
 const menus={workings:'Quarries & mines',historic:'Historical areas',plans:'Operating plans',links:'Yearbook',sheets:'Federal sheets',growth:'Growth order',fluorite:'Fluorite',quartz:'Pamir quartz'}
 const nav=(t,k,label)=>go('erz/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!==null&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const csv=(k,t)=>link(repo+'Erz-'+k+'.csv',t)
 const water=r=>d.art[r.key]?.[7].some(a=>a[1]===4)
 const glow=r=>r.site?link('#mine/'+r.site,'Globe · '+r.site):''
 const info=k=>nav('workings',k,'Review '+k)
 const cat=['Extraction','Inactive','Spoil / stockpile','Backfill','Water','Facility','Unclassified']
 const colors=['#fa9564','#77b89b','#bea7da','#c5af80','#55bdff','#fae4c2','#939da1']
 function plan(key){
  const [outline,x,y,span,boundary,wet,covered,parts]=d.art[key]
  if(!parts.length&&!outline)return warn('No linked land polygons or overview. Water coverage unknown.')
  function path(s){
   return atob(s).split('ÿ').map(r=>{
    let str=''
    for(let i=0;i<r.length;i+=2)str+=(i?'L':'M')+r.charCodeAt(i)+' '+r.charCodeAt(i+1)
    return str+'Z'
   }).join('')
  }
  const size=10**Math.floor(Math.log10(span*.3)),m=[5,2,1].find(n=>n*size<=span*.3)*size
  const guide=outline?'<path d="'+path(boundary)+'" stroke="#d4edea" stroke-dasharray="3 2" fill="none"/>':''
  return '<h4>Land use · '+parts.length+' parts</h4><p>'+(!parts.length?'Water unknown.':wet?wet.toFixed(3)+' ha mapped water · '+(covered?'covers the registry point':'clear of the registry point'):'No water class in the linked parts.')+'</p>'+
   '<svg id="erzLand" viewBox="-14 -15 278 292" role="img" aria-label="Survey drawing with gold registry marker. Water is blue." style="display:block;width:100%;max-width:410px;background:#0b232c;margin:8px auto">'+
   parts.map(([fid,i,ha,s])=>'<path data-part="'+fid+'" fill-rule="evenodd" stroke-width=".6" stroke="#09242c" d="'+path(s)+'" fill="'+colors[i]+'"><title>'+cat[i]+' · '+ha+' ha</title></path>').join('')+
   guide+'<circle cx="'+x+'" cy="'+y+'" r="4.6" fill="#ffcf74" stroke="#1d2732" stroke-width="2"/>'+
   '<path stroke="#e0edec" d="M1 261v6h'+(250*m/span)+'v-6 M255 14V-8l-4 7m4-7 4 7" fill="none"/><g font-size="11" fill="#e0edec"><text x="'+(7+250*m/span)+'" y="270">'+m+' m</text><text x="251" y="26">N</text></g></svg>'+
   '<div>'+cat.map((v,i)=>parts.some(p=>p[1]===i)?'<span style="display:inline-block;margin-right:9px"><b style="color:'+colors[i]+'">■ </b>'+v+'</span>':'').join('')+'</div>'+
   '<small>Gold reference · grid north · '+(outline?'dashed overview '+outline:'no overview')+'. Drawing simplified. Areas use full shapes. Surface water cannot establish depth, groundwater connection or present flooding.</small>'+
   (parts.length?pick('erzPart','Highlight a part',[['','All parts'],...parts.map(([fid,i,ha])=>[String(fid),fid+' · '+(d.types[i]||cat[i])+' · '+ha+' ha'])]):warn('Land classes unavailable.'))+
   '<p>'+csv('land','Part IDs & areas')+' · '+csv('surfaces','Overview checks')+'</p>'
 }
 function inspect(){
  const pick=$('erzPart')
  if(!pick)return
  pick.onchange=()=>document.querySelectorAll('#erzLand [data-part]').forEach(p=>p.style.opacity=!pick.value||pick.value===p.dataset.part?'1':'.22')
 }
 const overview=['BAY','SAX','KRN','LBG']
 const label=['Bavaria','Saxony','Lower Rhine','Brandenburg']
 function show(intro,key,initial,group,title,detail){
  const sites=tab==='workings'
  const rows=sites?d.workings.map(a=>Object.fromEntries(a.map((v,i)=>[d.fields[i],v]))):d[tab]
  const screens=Object.keys(menus)
  $('shBody').innerHTML='<h3>Germany · extraction surveys</h3><nav>'+screens.slice(0,5).map(k=>nav(k)).join('')+'</nav><h3>Mongolia · Russia · Tajikistan</h3><nav>'+screens.slice(5).map(k=>nav(k)).join('')+'</nav><p>'+intro+'</p>'+
    '<div id="shFilters">'+query('Search names, source IDs or evidence')+pick('erzGroup','Filter',all('All',rows.map(group)))+
    (sites?pick('erzStatus','Evidence',[['','All references'],['placed','On globe'],['hold','Held back'],['facility','Possible related facility'],['wet','Mapped water · on globe'],['point','Water at point · on globe'],['none','Missing parts · Bavaria']]):'')+'</div>'+box+
    '<p>'+csv(tab,'Full table')+' · '+csv('sources','Downloads & fingerprints')+(screens.indexOf(tab)>4?' · '+csv('pages','Page hashes'):'')+'</p>'+
    (sites?'<small>Translations, drawings and administrative checks by Mineral Globe. '+link('https://www.bkg.bund.de','© BKG (2026)')+' · '+link('https://www.govdata.de/dl-de/by-2-0','dl-de/by-2-0')+' · '+link('https://sgx.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_vg_nuts.pdf','Datenquellen')+'</small>':'')
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>{
   if($('erzGroup').value&&$('erzGroup').value!==group(r)||!index.get(r).includes(q))return false
   if(!sites)return true
   switch($('erzStatus').value){
    case 'facility':return erzFacility.has(r.key)
    case 'hold':return !!r.hold
    case 'placed':return !r.hold
    case 'wet':return !r.hold&&water(r)
    case 'point':return !r.hold&&d.art[r.key]?.[6]===1
    case 'none':return d.art[r.key]?.[7].length===0
    default:return true
   }
  },title,r=>detail(r)+warn(r.note)+'<p>'+link(r.url||d.urls[r.file],r.locator||'Source record')+' '+glow(r)+'</p><p>'+link('#registers/erz/'+tab+'/'+key(r),'Link to this record')+'</p>',rows.find(r=>key(r)===(id||initial)),inspect)
 }
 if(tab==='workings')show('Four regional collections. 12,994 mapped, 80 held. Products, status and dates describe each register. Coverage outside these areas remains partial.',
  r=>r.key,'BAY-7731AG015076',r=>label[overview.indexOf(r.key.slice(0,3))],r=>r.name+' · '+r.key,r=>{
   const k=r.key,p=k.slice(0,3)
   return '<h4>'+esc(r.name)+'</h4><small>'+erzCredit(p)+'</small>'+grid([['Reference',k],['Feature',r.source_id],['Local number',r.local_number],['Area',r.place],['Class',r.source_type],['Commodity',r.product||'Unspecified'],['English',r.english],['Register',r.source_status],['Year',r.year],['Observation',r.observation],['Operator',r.operator],['Polygon ha',r.area_ha]])+
    (r.hold?warn('Held · '+r.hold):glow({site:k}))+warn(erzCaution(k))+
    (data.pointChanges[k]?warn('Generalized global boundary gives '+data.pointChanges[k]+'. German state boundary supports the register.'): '')+
    (p==='BAY'?plan(k):p==='KRN'?'<p>Derived polygon reference. An entrance was not identified.</p>':'')+
    '<nav>'+d.plans.filter(a=>a.candidate===k).map(a=>nav('plans',a.plan,a.kind+' · '+a.plan)).join('')+
    d.historic.filter(a=>a.interior_references?.split(' | ').includes(k)).map(a=>nav('historic',a.area,a.number)).join('')+
    d.links.filter(a=>a.site===k).map(a=>nav('links',a.entry,a.facility)).join('')+'</nav>'
  })
 if(tab==='plans')show('Brandenburg · 366 plans. Same registry number is a lead. A point outside the plan can still refer to the same operation.',
  r=>r.plan,'bph.24',r=>r.point_relation||'No code match',r=>r.plan+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4><small>'+erzCredit('LBG')+'</small>'+
  grid([['Plan',r.plan],['Stage',r.kind],['Code',r.number],['Area ha',r.area_ha],['Registry point',r.point_relation||'No match'],['Distance m',r.distance_m]])+(r.candidate?info(r.candidate):''))
 if(tab==='historic')show('Historical mining influence areas in Brandenburg can span multiple workings. Original commodity codes retained. Interior points show spatial overlap only.',
  r=>r.area,'altber.108',r=>r.product||'Unspecified',r=>r.name,r=>'<h4>'+esc(r.name)+'</h4><small>'+erzCredit('LBG')+'</small>'+
   grid([['Source',r.area],['Period',r.period],['Code',r.product],['Area ha',r.area_ha],['Notes',r.special]])+
   (r.interior_references?'<p>Inside the historical area</p>'+r.interior_references.split(' | ').map(info).join(''):''))
 if(tab==='links')show('Two operation links in Saxony. Three other facility IDs remain unresolved here.',
  r=>r.entry,'FAC_DEU0096_01',r=>r.site?'Placed':'Held',r=>r.facility+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4>'+grid([['USGS',r.entry],['Commodity',r.commodity],['Location',r.place],['Operator',r.operator]])+link(r.yearbook,'USGS Yearbook')+(r.site?info(r.site):''))
 if(tab==='sheets')show('Datenquelle: KOR250 (WMS), (c) BGR, Hannover, 2020 · 4,301 symbols. BGR warns that some indicate headquarters or groups. All remain off the map. '+link(d.urls['kor.json'],'Service notes'),
  r=>r.file+'-'+r.sheet+'-'+r.edition+'-'+r.kind,'',r=>r.kind,r=>r.sheet+' · '+r.edition+' · '+r.kind,r=>grid([['Sheet',r.sheet],['Edition',r.edition],['Symbol',r.kind],['Count in page',r.symbols],['Download',r.file]]))
 if(tab==='growth')show('Redina 2024 · the evidence distinguishes mineral replacement, author interpretation and later fluids.',
  r=>r.id,'G5',r=>r.place,r=>r.early+' → '+r.late,r=>'<h4>'+esc(r.place)+'</h4>'+grid([['Earlier',r.early],['Later',r.late],['Evidence',r.scope]])+d.fluorite.filter(v=>v.place===r.place).map(v=>nav('fluorite',v.id,v.id)).join(''))
 if(tab==='fluorite')show('Redina 2024 · Raman spectroscopy and microthermometry. Fifteen groups in fluorite. Phase identifications and inferred salt systems cannot establish a complete solution.',
  r=>r.id,'F11-6',r=>r.place,r=>r.place+' · '+r.stage+' '+r.kind+' · '+r.id,r=>'<h4>'+esc(r.place)+'</h4>'+grid([['Rock',r.rock],['Fluorite',r.stage+' · '+r.kind],['Count',r.n],['Th °C',r.Th_C],['Eutectic °C',r.Te_C],['Ice °C',r.Tm_C],['wt% NaCl eq',r.wt_pct_NaCl_eq||'Unassigned'],['Gas',r.gas],['Liquid',r.liquid],['Solids',r.solids]])+
    '<p>'+link(d.urls['red.pdf']+'#page='+({F11:({Arshan:84,Yuzhnoe:86,'Ulan-Ude':88})[r.place],F10:r.id==='F10-6'||r.id==='F10-7'||r.id==='F10-8'?81:80})[r.id.split('-')[0]],'Compare discussion')+'</p>'+(r.shared_Th?nav('fluorite',r.id==='F11-6'?'F11-7':'F11-6','Compare shared Th'):'')+d.growth.filter(v=>v.place===r.place).map(v=>nav('growth',v.id,v.id+' · '+v.scope)).join(''))
 if(tab==='quartz')show('SW Pamir · Smirnov 2015. Estimated from microthermometry with daughter sassolite. Salt is NaCl equivalent. Boric acid is reported as H₃BO₃. Neither column measures elemental concentrations.',
  r=>r.id,'S9',r=>r.place,r=>r.sample+' · '+r.id,r=>'<h4>'+esc(r.place)+'</h4>'+grid([['Quartz',r.sample],['Zone',r.unit],['Type',r.kind],['Th °C',r.Th_C],['Ice °C',r.ice_C],['Sassolite °C',r.sassolite_dissolution_C],['NaCl eq g/kg',r.NaCl_eq_g_kg],['H₃BO₃ g/kg',r.H3BO3_g_kg]])+'<p>'+link(d.urls['sm.pdf']+'#page='+(r.unit==='Peri-pocket'?174:168),'Compare discussion')+'</p>')
}
