// Slovenian Mining Book. Historical areas and decision polygons are separate evidence.
function savaView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const root=$('shBody')
 const nav=(k,t)=>go('sava/'+k,t,k===tab)
 const site=(k,t)=>nav('sites/'+k,t||k)
 const fluid=(k,t)=>nav('fluids/'+k,t||k)
 const facility=k=>nav('facilities/'+k,k)
 const source=(r,t)=>link(r.url,t||'PDF '+r.pdf)
 const small=t=>t?'<small class="gold">'+esc(t)+'</small>':''
 const card=(t,b)=>'<article><b>'+esc(t)+'</b>'+b+'</article>'
 const grid=a=>'<table><tbody>'+a.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const files=keys=>'<p>'+keys.split(' ').map(k=>link(repo+'Sava-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'
 const head='<h3>Slovenia · from pit to inclusion</h3><nav>'+
  Object.entries({sites:'Register',districts:'Municipalities',overlaps:'Shared areas',bulletin:'2024 concessions',facilities:'USGS',growth:'Growth',fluids:'Leachates',thermal:'Thermometry',rocks:'Sphalerite'}).map(([k,t])=>nav(k,t)).join('')+'</nav>'
 const search=(rows,intro,category,title,detail,initial,fileset,extra='')=>{
  root.innerHTML=head+intro+'<div id="shFilters">'+query('Find a record')+pick('siCategory','Filter',all('All',rows.map(category)))+
   extra+'</div>'+box+files(fileset+' sources')+'<small>Adapted from '+link(d.links['data.html'],'GeoZS · Slovenian Mining Book')+
   ' · CC BY 4.0. Municipality checks using '+link(d.links['open.html'],'GURS / RPE')+'.</small>'
  list(rows,(r,q)=>(!$('siCategory').value||category(r)===$('siCategory').value)&&
   (!$('siAction')||!$('siAction').value||$('siAction').value===(r.action==='map'?'map':'held'))&&normalize(Object.values(r).join(' ')).includes(q),title,detail,initial)
 }
 function sketch(r,areas){
  if(!areas.length)return '<small>No matching register polygon.</small>'
  const pt=[+r.e,+r.n],xy=[pt,...areas.flatMap(a=>a.lines.flat())]
  const xs=xy.map(t=>t[0]),ys=xy.map(t=>t[1]),x=Math.min(...xs),y=Math.min(...ys)
  const w=Math.max(...xs)-x,h=Math.max(...ys)-y,m=Math.min(268/w,164/h)
  const p=([u,v])=>[(146+(u-x-w/2)*m).toFixed(2),(95-(v-y-h/2)*m).toFixed(2)]
  const [cx,cy]=p(pt),bar=10**Math.floor(Math.log10(70/m))
  return '<svg viewBox="0 0 292 204" style="width:100%;background:#0a1b26" role="img" aria-label="Register point and associated outlines, north up">'+areas.map(a=>{
   const color=a.category==='decision'?'#f69d77':'#6de0d0'
   return '<path stroke="'+color+'" fill="'+color+'" fill-opacity=".25" fill-rule="evenodd" d="'+a.lines.map(ring=>'M'+ring.map(t=>p(t).join(',')).join('L')+'Z').join('')+'"/>'
  }).join('')+'<circle cx="'+cx+'" cy="'+cy+'" r="4" fill="#fff8b0" stroke="#1c2432"/><path d="M12 193h'+(bar*m)+'" stroke="white" stroke-width="2"/><text x="'+(18+bar*m)+'" y="197" font-size="10" fill="white">'+bar+' m</text><text x="259" y="196" fill="white" font-size="11">N ↑</text></svg>'+
   '<small>Yellow point · teal area · orange decision. Simplified D96/TM sketch. Boundaries do not establish the extent excavated.</small>'+
   areas.map(a=>card(a.category+' · '+a.id,'<p>'+esc(a.type||a.name)+' · '+(+a.area_m2).toLocaleString('en-US',{maximumFractionDigits:2})+' m²</p>'+small(a.point_relation+' · '+a.edge_m+' m to edge'))).join('')
 }
 function special(r){
  const k=r.site,t=d.test
  if(k==='SIM-5030')return card('Mercury · 5 July 1960','<p>Decision 09-3/88-1960, §§1–3. Extraction underway. The 11 June plan at 1∶1,000 and schedule for nine markers are missing from this scan. Catalogue years do not imply continuous production.</p>'+
   link(d.links['id60.pdf'],'Read the decision')+'<nav>'+nav('growth','Grübler crusts')+fluid('I03','Cinnabar · provisional')+'</nav>')
  if(k==='SIM-5093')return small('Large point discrepancy. The historical plan is approximate. No position selected.')
  if(k==='SIR-37')return small('The layer indicates a concession, the search list does not. No current status inferred.')
  if(k==='SIR-156')return card('Stahovica · which perimeter?','<p>The 2016 survey agrees with the full area to 0.01 m². The permit coordinates give a larger quadrilateral. Compare sheet 3 with the 2021 partial termination.</p>'+
   grid([['Full m²',t.original],['Decision m²',t.decision],['Outside full area',t.beyond+' m²'],['Full minus overlap',t.difference+' m²'],['Above listed area',t.delta+' m²']])+
   small('Geometric test only. The difference remains unresolved.')+source(t,'Decision 361-7/2021/39')+files('plans'))
  if(k==='SIR-85')return card('Žerjav · ten markers','<p>The plan reconstructs the polygon within 0.01 m² in area. The limestone and tailings right does not locate the Moring ore samples.</p>'+files('plans')+nav('rocks','Compare Mežica sphalerite'))
  if(k.startsWith('SIM')&&r.name.includes('Mežica'))return '<nav>'+nav('rocks','District only · Moring evidence')+site('SIR-85','Separate Žerjav right')+'</nav>'
  return ''
 }
 const bulletin=r=>card('2024 · '+r.area,'<p>'+esc(r.deposit+' · '+r.resource+' · '+r.town)+'</p>'+source(r,'Page.row '+r.row)+' · '+site(r.site)+small(r.method+(r.inherited?' · merged columns '+r.inherited:'')))
 const cross=r=>card(r.facility+' · '+r.name,'<p>'+esc(r.place+' · '+r.material)+'</p>'+small((r.site?'Area reference only · '+r.site:'Unplaced')+' · '+r.reason)+
  '<nav>'+r.candidates.split(' ').map(k=>site(k)).join('')+'</nav>'+source(r,'USGS · '+r.as_of)+'<small>'+esc(r.entries)+'</small>')
 if(tab==='sites'){
  const mapped=d.sites.filter(r=>r.action==='map').length
  search(d.sites,'<p>4,767 register records · '+fmt(mapped)+' mapped. Search includes withheld rows. A right may be expired. Survey status describes the source, with no inference of legality or present activity.</p>'+
   '<nav>'+site('SIM-5030','Idrija')+site('SIR-156','Stahovica')+site('SIM-5093','Studence')+site('SIQ-2910','Field survey')+site('SIQ-7023','Three names')+'</nav>',
   r=>r.register,r=>r.name+' · '+r.site,r=>{
    const k=r.site,ok=r.action==='map',docs=d.documents.filter(t=>t.site===k),aa=d.areas.filter(t=>t.site===k)
    return card(r.name+' · '+k,small(ok?'Mapped · '+r.working:'Held · '+r.action)+
     '<nav>'+(ok?go('map/'+k,'On globe'):'')+source(r,'GeoZS profile')+(r.plan?link(r.plan,'Original plan'):'')+'</nav>'+
     grid([['Catalogue',r.kind],['Source status',r.state||r.register],['Resource',r.product],['Original',r.material],['Other minerals',r.other],['Rock',r.rock],['Age',r.age],
      ['Field visit',r.survey],['Excavated field',r.excavated],['Sample',r.sample],['Complexometry',r.complexometry],['Petrography',r.petrography],
      ['Method',r.method],['Start',r.start==='0'?'0 · unknown':r.start],['End',r.end==='0'?'0 · unknown':r.end],['Maximum · raw',r.maximum],['Peak year',r.peak_year],
      ['Site area',r.area],['Drawing',r.drawing],['Pit bottom',r.floor],['Concession limit',r.ceiling],['Source photos',r.photos],['Municipality',r.municipality],
      ['Inside',r.screened],['Grid E, N',r.e+', '+r.n],['Sheet',r.sheet],['Layer · OID',r.layer+' · '+r.oid]])+
     small(r.position_check==='zero grid'?'Missing grid values. No coordinate inferred.':r.position_check!=='inside'?r.position_check+' · '+r.distance_m+' m from named municipality':r.world&&r.world!=='SI'?'World outline assigns '+r.world+' despite GURS municipal containment.':'')+
     (r.shared?small('Other records at the same grid point')+'<nav>'+r.shared.split(' ').map(k=>site(k)).join('')+'</nav>':'')+
     d.overlaps.filter(t=>t.site===k||t.right===k).map(t=>'<p>Point within '+esc(t.area)+' · '+site(t.site===k?t.right:t.site)+' · identity open</p>').join('')+
     sketch(r,aa)+special(r))+
     d.facilities.filter(t=>t.candidates.split(' ').includes(k)).map(cross).join('')+d.bulletin.filter(t=>t.site===k).map(bulletin).join('')+
     docs.map(t=>card([t.category,t.reference||'no number'].join(' · '),'<p>'+esc([t.date,t.end,t.detail].filter(Boolean).join(' · '))+'</p>'+
      (t.years?'<small>Registry years '+esc(t.years.join(', '))+'</small>':'')+(t.link?link(t.link,'Document link'):'') )).join('')
   },d.sites.find(r=>r.site===(id||'SIM-5030')),'sites documents areas',pick('siAction','Map status',[['','All'],['map','Mapped'],['held','Held']]))
 }else if(tab==='districts'){
  search(d.districts,'<p>194 municipalities have working evidence, six have rights only and 12 have no mapped reference in these registers. Counts by point containment across these four registers. Blank areas are research gaps. Seven zero points and four outside the municipal union are excluded here.</p>',
   r=>r.coverage,r=>r.name+' · '+r.mapped+' mapped',r=>card(r.name+' · '+r.code,grid([['Mapped',r.mapped],['Pit survey',r.pits],['Solid rights',r.rights],['Metal',r.metal],['Coal',r.coal],['Material unknown',r.missing_material],['Held inside',r.held]])+
    small('RPE · '+r.eid)+'<nav>'+d.sites.filter(s=>s.screened===r.name).slice(0,12).map(s=>site(s.site,s.name)).join('')+'</nav>'),null,'districts sites')
 }else if(tab==='overlaps'){
  const rights=new Map(d.sites.filter(r=>r.site.startsWith('SIR')).map(r=>[r.site,r]))
  const scope=r=>rights.get(r.right).action==='map'?(r.action==='map'?'Both mapped':'Working held'):'Right outside scope'
  search(d.overlaps,'<p>258 points · 287 containments. Just 28 pairs have a mapped reference on each side. Broad subsurface rights account for 252 pairs. Dates and workings may differ.</p>',
   scope,r=>r.site+' · '+r.right,r=>card(r.area,grid([['Right',rights.get(r.right).name],['Scope',scope(r)],['Edge',r.edge_m+' m'],['Visit',r.survey],['Point status',r.action]])+
    '<nav>'+site(r.site)+site(r.right)+'</nav>'+small('Containment only')),null,'overlaps areas')
 }else if(tab==='bulletin'){
  search(d.bulletin,'<p>155 commodity lines in the GeoZS bulletin name 147 areas. Seven duplicate names resolve by contract year and two by operator history. Ten other IDs have contract rows for 2024. The two lists have different scope.</p>',
   r=>r.method,r=>r.row+' · '+r.area,bulletin,null,'bulletin documents')
 }else if(tab==='facilities'){
  search(d.facilities,'<p>49 USGS facilities · 63 entries. Twenty-two links to operation areas. Other IDs are leads. The 2024 bulletin and 2026 USGS file are separate editions.</p><nav>'+facility('SVN0027')+facility('SVN0028')+'</nav>',
   r=>r.site?'Area link':'Unplaced',r=>r.facility+' · '+r.name,r=>cross(r)+d.bulletin.filter(t=>r.bulletin.split(' ').includes(t.row)).map(bulletin).join(''),
   d.facilities.find(r=>r.facility===id),'facilities bulletin')

 }else if(tab==='growth'){
  const crusts='<figure style="margin:12px 0"><svg viewBox="0 0 310 122" role="img" aria-label="Spatial sequence of six breccia crusts and central cement. Arrows run from older to younger." style="width:100%">'+
   '<defs><marker id="siArrow" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0 0L5 2.5L0 5Z" fill="#ffc678"/></marker></defs>'+
   [1,2,3,4,5,6,'C'].map((n,j)=>'<rect x="'+(j*44+4)+'" y="51" width="38" height="42" rx="3" stroke="#8baba8" fill="'+(n==='C'?'#a15540':n%2?'#c2ded2':'#16313c')+'"/><text text-anchor="middle" x="'+(23+j*44)+'" y="78" font-size="15" fill="'+(n%2?'#16313c':'white')+'">'+n+'</text>').join('')+
   d.growth.slice(0,6).map(t=>{
    const x=23+44*(t.first.startsWith('Crust')?Number(t.first.slice(-1))-1:6),y=23+44*(Number(t.then.slice(-1))-1)
    return '<path d="M'+x+' 44Q'+((x+y)/2)+' -4 '+y+' 44" fill="none" stroke="#ffc678" stroke-width="2" marker-end="url(#siArrow)"/>'
   }).join('')+'<text x="4" y="112" fill="#d5efef" font-size="11">Fragment side</text><text x="305" y="112" text-anchor="end" fill="#d5efef" font-size="11">Central cement</text></svg>'+
   '<figcaption>Grübler · positions from wall to centre. Arrows point to younger fills. Crust 2 is younger than 1 and 3. Many sections lack some crusts. Schematic, no scale.</figcaption></figure>'
  search(d.growth,crusts+'<p>Read one relationship at a time. Textures can show spatial variation without establishing age. Bulk fluids have no crust assignment.</p>',
   r=>r.locality,r=>r.id+' · '+r.first+(r.kind==='order'?' → ':' / ')+r.then,r=>card(r.locality+' · '+r.setting,
    '<p>'+esc(r.first+(r.kind==='order'?' → ':' / ')+r.then)+'</p>'+small(r.kind+' · '+r.evidence)+source(r,'Printed p. '+r.printed)+'<nav>'+
    (r.locality==='Mežica'?nav('rocks','Moring samples'):r.locality==='Idrija'?site('SIM-5030','Mine record')+fluid('I03','Provisional analysis'):fluid('R14','Vein leachate'))+'</nav>'),null,'growth')
 }else if(tab==='fluids'){
  search(d.fluids,'<p>Rude, Croatia · 14 bulk inclusion leachates in µmol/L. Idrija, Slovenia · three provisional host summaries in mmol/kg. No conversion to a starting broth. Select a sample to check its ion ratios.</p>'+
   '<nav>'+fluid('R02','S6/B · charge')+fluid('R14','S8/A · caption')+fluid('I02','Grübler · barite')+'</nav>',
   r=>r.locality,r=>r.id+' · '+(r.sample||r.locality)+' · '+r.host,r=>card(r.host+' · '+r.setting,small(r.evidence+' · '+r.table)+
    '<p>'+esc(r.method+' · '+r.basis)+'</p>'+grid(['Li','Na','K','Mg','Ca','Cl','I','Br','SO4'].map(k=>[k,r[k]||'—']))+
    (r.salinity_wt_pct_NaCl_eq?'<p>Host range '+esc(r.salinity_wt_pct_NaCl_eq)+' wt% NaCl eq.</p>':'')+small(r.note)+
    source(r,r.publisher?'Text mirror':'Original table')+(r.publisher?' · '+link(r.publisher,'Publisher · verify scan'):' · '+link(d.links['pal.pdf']+'#page=6','Methods')))+
    '<h4>Printed → recomputed</h4><p>Q is the charge ratio of reported ions. Blanks stay unmeasured. Interval assumes rounding to the final digit of each value. It is not an analytical error bound.</p>'+
    d.ratios.filter(t=>t.id===r.id).map(t=>card(t.key.replaceAll('_','/')+' · '+t.reported+' → '+t.calculated,
     small(t.result+' · '+t.low+' to '+t.high))).join(''),d.fluids.find(r=>r.id===id),'fluids ratios')
 }else if(tab==='thermal'){
  search(d.thermometry,'<p>Rude · 64 rows from Table 1. Row IDs are assigned here. No sample crosswalk to Table 2. Temperatures in °C. Empty cells are omitted.</p>',
   r=>r.setting,r=>r.id+' · '+r.host+' · '+r.setting,r=>card(r.host+' · '+r.setting,
    grid([['Type',r.phase],['F',r.F],['Te',r.Te_C],['Tm hydrate',r.Tm_hyd_C],['Tm ice',r.Tm_ice_C],['Th',r.Th_C],['wt% NaCl eq.',r.wt_pct_NaCl_eq],
     ['Density g/cm³',r.density_g_cm3],['Molality',r.molality],['NaCl wt%',r.wt_pct_NaCl],['CaCl₂ wt%',r.wt_pct_CaCl2],['Salt ratio',r.salt_ratio]])+
     small(r.id==='T54'?'Printed −1.1 °C and 9.2 wt% NaCl eq. kept together for review.':'')+source(r,'p. '+r.printed+' · section row '+r.section_row)),null,'thermometry')
 }else if(tab==='rocks'){
  search(d.concentrates,'<p>Mežica · Moring orebody. INAA measures solid sphalerite concentrates in mg/kg. A fluid interpretation requires additional evidence. No assignment to a growth zone or the Žerjav quarry.</p>',
   r=>r.prose_class,r=>r.sample,r=>card(r.sample+' · '+r.host,grid([['Br',r.Br==='BDL'?'Below detection (<5.0)':r.Br],['Cl',r.Cl],['I',r.I],['Table',r.printed_class],['Prose',r.prose_class]])+
    small(r.prose_class!==r.printed_class?'Table and text conflict. Both preserved.':'')+source(r,'Table 2')+' · '+link(d.links['mez.pdf']+'#page=5','Limits and textures')),
   d.concentrates[3],'concentrates')
 }
}
