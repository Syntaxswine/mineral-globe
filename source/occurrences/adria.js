// Field boundaries and laboratory evidence have separate scales and sources.
function adriaView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('adria/'+k,t,k===tab),root=$('shBody')
 const site=(k,t)=>nav('sites/'+k,t||k)
 const fluid=k=>nav('fluids/'+k,k)
 const fac=k=>nav('facilities/'+k,k)
 const small=t=>t?'<small class="gold">'+esc(t)+'</small>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const head='<h3>Croatia · extraction fields</h3><nav>'+Object.entries({sites:'Fields',districts:'Counties',overlaps:'Overlaps',limits:'Outside scope',facilities:'USGS'}).map(([k,v])=>nav(k,v)).join('')+'</nav>'+
  '<b>Bosnia and Herzegovina · Ljubija district</b><nav>'+nav('fluids','Leachates')+nav('thermal','Temperature')+nav('growth','Growth')+'</nav>'
 const credit='<small>Croatian Ministry of Economy · '+link('https://registri.nipp.hr/izvori/523','JISMS')+' and '+link('https://registri.nipp.hr/izvori/1850','INSPIRE')+' · 26 Dec 2026. Boundaries checked against '+link('https://geoportal.dgu.hr/services/atom/au/xml','DGU administrative units')+' · 21 Dec 2026.</small>'
 const search=(rows,intro,cat,title,detail,current,keys,extra='')=>{
  root.innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('hrGroup','Group',all('All',rows.map(cat)))+extra+'</div>'+box+
   '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Adria-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'+credit
  list(rows,(r,q)=>(!$('hrGroup').value||cat(r)===$('hrGroup').value)&&(!$('hrShow')||!$('hrShow').value||r.action===$('hrShow').value)&&
    normalize(Object.entries(r).filter(([k])=>k!=='lines'&&k!=='alternative').map(([,v])=>v).join(' ')).includes(q),title,detail,current)
 }
 const outline=r=>{
  const a=r.lines,b=r.alternative||[],all=[...a,...b].flat(),xs=all.map(p=>p[0]),ys=all.map(p=>p[1])
  const x=Math.min(...xs),y=Math.min(...ys),w=Math.max(...xs)-x,h=Math.max(...ys)-y,m=Math.min(270/w,158/h)
  const pos=([u,v])=>[(146+m*(u-x-w/2)).toFixed(2),(93-m*(v-y-h/2)).toFixed(2)]
  const [cx,cy]=pos([0,0]),bar=10**Math.floor(Math.log10(80/m))
  const path=(v,c)=>'<path stroke="'+c+'" stroke-width="1.35" fill="'+c+'" fill-opacity=".19" fill-rule="evenodd" d="'+v.map(t=>'M'+t.map(pos).join('L')+'Z').join('')+'"/>'
  return '<svg role="img" aria-label="North up. Field polygon and candidate marker" viewBox="0 0 292 208" style="background:#0b202d;width:100%">'+
   path(a,'#63dcd3')+path(b,'#ff986f')+'<circle cx="'+cx+'" cy="'+cy+'" r="3.3" fill="#fff"/><path stroke="#efe7cc" stroke-width="2" d="M10 189h'+bar*m+'"/><text x="'+(18+bar*m)+'" y="193" fill="#efe7cc" font-size="10">'+bar+' m</text><text x="271" y="19" fill="#efe7cc" font-size="11">N</text></svg>'+
   small('Blue · field polygon. White · '+(r.action==='map'?'map point.':'withheld candidate.')+(b.length?' Orange · conflicting vertex list.':'')+' Simplified preview.')
 }
 if(tab==='sites'){
  search(d.sites,'738 fields · 673 mapped · 65 held. These are rights and historical entries. Status is a registry label. Extraction and output need separate evidence.'+
   '<nav>'+site('HRE-803','Barbati · conflicting outlines')+site('HRE-151','Plovanija · which county?')+site('HRE-138','Korenići · operator pin')+'</nav>',
   r=>r.mr_status,r=>r.site+' · '+r.name+' · '+r.action,r=>{
    const refs=d.facilities.filter(t=>t.candidates.split(' ').includes(r.site))
    const adjacent=d.overlaps.filter(a=>[a.first,a.second].includes(r.site))
    return '<h3>'+esc(r.name)+'</h3>'+small(r.action==='map'?'Field reference only · no surveyed entrance':'Withheld · '+r.reason)+
     (r.action==='map'?link('#mine/'+r.site,'Locate field on globe'):'')+outline(r)+
     grid([['Field',r.feature],['Products',r.product],['Main',r.main],['All registered',r.raw],['INSPIRE',r.inspire],['Status',r.reg_status+' · '+r.mr_status],
      ['Register dates',[r.start,r.end].filter(Boolean).join(' – ')],['Concession dates',r.concessions],['Register',r.municipality+' · '+r.county],['DGU point',[r.settlement,r.dgu_municipality,r.dgu_county].filter(Boolean).join(' · ')],
      ['Stated area',r.reported_ha+' ha'],['Polygon',r.polygon_ha+' ha'],['Vertex check',r.vertex_check],['Grid E, N',r.x+', '+r.y+' m'],['Edge clearance',r.clearance_m+' m']])+
     (r.world!==undefined&&r.world!=='HR'?small('Generalized globe outline differs. See county check.'):'')+
     (refs.length?'<b>USGS review</b><nav>'+refs.map(t=>fac(t.facility)).join('')+'</nav>':'')+
     (adjacent.length?'<b>Overlapping fields</b><nav>'+adjacent.map(t=>site(t.first===r.site?t.second:t.first)).join('')+'</nav>':'')
   },d.sites.find(t=>t.site===(id||'HRE-151')),'sites areas',pick('hrShow','On globe',[['','All'],['map','Mapped'],['hold','Held']]))
 }else if(tab==='districts'){
  search(d.districts,'Counted once by marker, including held candidates. A field may extend across a boundary. The last two status counts use mapped fields only.',r=>r.county,r=>r.county+' · '+r.mapped+' mapped',
   r=>grid([['Fields',r.fields],['Mapped',r.mapped],['Held',r.held],['Operating label',r.operating_label],['Closed label',r.closed_label],['Main products',r.products]])+'<nav>'+d.sites.filter(v=>(v.dgu_county||'outside county check')===r.county).map(v=>site(v.site,v.name)).join('')+'</nav>',null,'districts')
 }else if(tab==='overlaps'){
  search(d.overlaps,'72 polygon pairs share more than 1 m². Rights may span different dates or products. Shared land alone cannot establish identity.',r=>r.scope,r=>r.name1+' / '+r.name2,
   r=>grid([['Shared area',r.shared_ha+' ha'],[r.first,r.first_pct+'%'],[r.second,r.second_pct+'%']])+'<nav>'+site(r.first)+site(r.second)+'</nav>',null,'overlaps')
 }else if(tab==='limits'){
  search(d.limits,'93 exploration areas, 27 extraction requests and 107 exploration requests. None contribute a mine marker.',r=>r.register,
   r=>r.site+' · '+r.name,r=>grid([['Feature',r.feature],['Type',{IP:'Exploration',TEP:'Extraction request',TIP:'Exploration request'}[r.register]],['Status code',r.reg_status],['Place',r.municipality+' · '+r.county],['Material',r.product||r.main],['Geometry',+r.valid?'Valid':'Invalid']]),null,'limits')
 }else if(tab==='facilities'){
  search(d.facilities,'32 USGS facilities · 14 located. A link identifies a field reference for the operation. Check activity and products separately.'+
   '<nav>'+['HRV0044','HRV0043','HRV0025','HRV0049'].map(fac).join('')+'</nav>',r=>r.site?'Located':'Unplaced',r=>r.facility+' · '+r.name,
   r=>'<h3>'+esc(r.name)+'</h3>'+small(r.site?'Located · '+r.site:'Unplaced')+'<p>'+esc(r.reason)+'</p>'+
    grid([['USGS place',r.place],['Operator',r.operator],['First holder',r.first_holder],['Listed',r.material],['Status',r.status+' · '+r.as_of],['Entries',r.entries],
     ['Operator point',r.lat&&r.lat+', '+r.lon],['To closest field',r.gap_m&&r.gap_m+' m'],['To second field',r.second_m&&r.second_m+' m']])+
    link(r.source,'USGS')+(r.operator_url?' · '+link(r.operator_url,r.locator):'')+'<nav>'+r.candidates.split(' ').filter(Boolean).map(k=>site(k)).join('')+'</nav>',
   d.facilities.find(r=>r.facility===(id||'HRV0043')),'facilities')

 }else if(tab==='fluids'){
  search(d.fluids,'39 bulk leach rows · 378 numbers, 4 limits and 47 blanks. Mineral separates can mix generations. Two rock controls and two quartz rows outside the methods list remain visible.'+
   '<nav>'+fluid('A01')+fluid('Z02')+fluid('Z05')+fluid('Z14')+'</nav>',r=>r.material,r=>r.id+' · '+r.sample+' · '+r.material,r=>{
    const tests=d.unitcheck.filter(t=>t.id===r.id)
    return '<h3>'+esc(r.sample+' · '+r.material)+'</h3>'+small(r.locator+' · '+r.evidence)+'<p>'+esc(r.event)+'</p>'+small(r.note)+
     '<p>Leoben · bulk crush–leach. Halogens by ion chromatography, cations by atomic absorption.</p>'+
     link(r.url,'Printed p. 20')+' · '+link(r.url.split('#')[0]+'#page=19','Continuation')+' · '+link(r.url.split('#')[0]+'#page=7','Method')+
     grid(d.analytes.filter(t=>t.id===r.id).map(t=>[t.ion_print,t.raw?t.raw+' '+t.unit_print:'blank']))+
     small('Literal headings including meg/l and the unusual nitrate charge. Units unresolved. No recipe conversion.')+
     '<b>Check the units</b><p>Divide the first number by atomic mass. All 149 available pairs reproduce the second number within rounding. Assuming meq/L and converting to mol/L explains none.</p>'+
     grid(tests.map(t=>[t.ion,t.left+' ÷ '+t.divisor+' ≈ '+t.right+' printed · '+t.if_meq+' if meq/L']))+
     small('A numerical fit cannot establish the original dilution, mass scale or fluid salinity.')
   },d.fluids.find(t=>t.id===(id||'A01')),'fluids analytes unitcheck')
 }else if(tab==='thermal'){
  search(d.thermal,'Study populations · no join to individual leaches. Homogenization and salinity endpoints are unpaired. Type IV fluorite has two conflicting descriptions.',r=>r.material,r=>r.id+' · '+r.material+' · '+r.population,
   r=>grid([['Locality',r.locality],['Population',r.population],['wt% NaCl equivalent',r.wt_NaCl_equiv],['Th °C',r.Th_C||'unpaired']])+small(r.note)+
    (r.id==='T07'||r.id==='T08'?'<p>Reported IV intervals · 5.1–33.4 and 0.4–5 wt% at 125–245 °C.</p>':'')+link(r.url,'§5.2 · p. '+r.printed),d.thermal[6],'thermal')
 }else if(tab==='growth'){
  search(d.growth,'14 text observations · compare the cavity sequences. Fig. 8B puts sulphides before quartz. Section 5.2 gives the opposite order in the studied Adamuša cavities. Their generations may differ.',
   r=>r.kind,r=>r.id+' · '+r.context,r=>'<h3>'+esc(r.earlier)+' → '+esc(r.later)+'</h3>'+small(r.context)+'<p>'+esc(r.note)+'</p>'+
    link(r.url,r.doi+' · PDF '+r.pdf)+(r.kind==='order in tension'?'<p>'+link(d.growth[r.id==='G06'?13:5].url,'Read the other passage')+'</p>':''),d.growth[5],'growth')
 }
}
