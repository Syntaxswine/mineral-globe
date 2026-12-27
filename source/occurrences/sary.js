// Kazakhstan · compare working references, archive shapes, analytical tables and inferred history.
function saryView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('sary/'+k,t||k,k===tab),root=$('shBody')
 const small=t=>t?'<small class="gold">'+esc(t)+'</small>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const head='<h3>Kazakhstan · mines and ore</h3><nav>'+nav('sites','References')+nav('facilities','USGS links')+nav('pits','Named pits')+nav('ore','Ore outlines')+nav('prospects','Map archive')+'</nav>'+
  '<b>Turgai skarns and historical fluids</b><nav>'+nav('growth','Growth')+nav('thermal','Turgai inclusions')+nav('analyses','Historical fluids')+go('turgai','Turgai & Vasilkovskoye')+'</nav>'
 function search(rows,intro,cat,title,detail,key,keys,initial){
  root.innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('kzGroup','Group',all('All',rows.map(cat)))+'</div>'+box+
   '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Sary-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'
  list(rows,(r,q)=>(!$('kzGroup').value||cat(r)===$('kzGroup').value)&&(/^kaz\d{4}$/.test(q)&&key==='facility'?normalize(r.facility)===q:normalize(Object.entries(r).filter(([k])=>k!=='geometry').map(([,v])=>v).join(' ')).includes(q)),
    title,detail,rows.find(r=>r[key]===(id||initial)))
 }
 const src=r=>link(r.url+(r.pdf?'#page='+r.pdf:''),r.pdf?'PDF · page '+r.pdf:r.file||'Source')
 const xy=r=>r.lon&&r.lat?(+r.lat).toFixed(5)+'°, '+(+r.lon).toFixed(5)+'°':''
 const layer=r=>d.layers.find(x=>x.layer===r.layer)
 const ref=k=>k.startsWith('KQS-')?d.sites.find(v=>v.site===k):d.prospects.find(v=>v.id===k)
 const jump=k=>k.startsWith('NEU-')?go('baksan/legacy/N'+k.slice(4),'Review '+k):k.startsWith('GIO-')?go('forge/projects/P'+k.slice(4),'Review '+k):k.startsWith('KML-')?go('veld/sites/'+k,'Review '+k):k.startsWith('KBA-')?go('kalba/sites/'+k,'Review '+k):k.startsWith('KTG-')?go('turgai/sites/'+k,'Review '+k):!ref(k)?esc(k):nav((k.startsWith('KQS-')?'sites/':'prospects/')+k,k+' · '+ref(k).name)
 const links=k=>d.contacts.filter(c=>c.reference===k).map(c=>nav('ore/'+c.area,c.area+' · '+c.relation+' · '+c.edge_m+' m to edge')).join('')
 function sketch(r){
  // North up, local equirectangular for display only. Distances in contacts use UTM.
  const rings=JSON.parse(r.geometry).coordinates,marks=d.contacts.filter(c=>c.area===r.id)
  const loc=c=>[+ref(c.reference).lon,+ref(c.reference).lat]
  const all=rings.flat().concat(marks.map(loc)),x=all.map(p=>p[0]),y=all.map(p=>p[1])
  const mid=a=>(Math.min(...a)+Math.max(...a))/2,cx=mid(x),cy=mid(y),cos=Math.cos(cy*Math.PI/180)
  const scale=Math.min(248/((Math.max(...x)-Math.min(...x))*cos),142/(Math.max(...y)-Math.min(...y)))
  const project=([a,b])=>[150+(a-cx)*scale*cos,88-(b-cy)*scale].map(i=>i.toFixed(2))
  return '<svg role="img" aria-label="Archive ore outline, north up. Reference positions and distances listed below." viewBox="0 0 300 176" style="width:100%;background:#0e2027"><path stroke="#90d6d1" fill="#28535c" fill-rule="evenodd" d="'+rings.map(ring=>'M'+ring.map(project).join('L')+'Z').join('')+'"/>'+
    marks.map(c=>'<g transform="translate('+project(loc(c))+')">'+(c.reference.startsWith('CS-')?'<circle r="4" fill="#ffe4a7" stroke="#000"/>':'<path d="M-5 -5h10v10h-10Z" fill="#fc8e73" stroke="#000"/>')+'</g>').join('')+'</svg>'+
    small('North up · ○ assessment · □ filing · distance to edge')+marks.map(c=>'<p>'+jump(c.reference)+esc(c.relation+' · '+c.edge_m+' m')+'</p>').join('')
 }
 if(tab==='ore')return search(d.ore,'14 ore outlines from the 2010 compilation. Compare filed and assessment points. Ore boundaries do not delimit the excavation.',r=>r.layer,r=>r.id+' · '+(r.name||'Unnamed'),
  r=>sketch(r)+grid([['Layer',layer(r).member],['Row',r.row]])+src(layer(r)),'id','ore contacts layers','D-2')
 if(tab==='sites')return search(d.sites,'15 project or deposit points and nine holds. Do not navigate to a pit using these points.',r=>r.action,r=>r.site+' · '+r.name,r=>
  '<h4>'+esc(r.name)+'</h4>'+small(r.note)+grid([['Source',r.source_name],['Scope',r.kind],['Material',r.commodity],['Reference',xy(r)],['Locator',r.locator]])+
  src(r)+(r.action==='map'?' · '+link('#mine/'+r.site,'Locate on globe'):small('Held'))+
  '<p>'+(r.facility?nav('facilities/'+r.facility,r.facility):'')+(r.site==='KQS-6'?nav('pits','Check the 15 named pits'):'')+links(r.site)+'</p>'+
  d.comparisons.filter(v=>v.site===r.site).map(v=>'<p>'+esc(v.label+' · '+v.gap_m+' m · '+v.decision)+jump(v.candidate)+'</p>').join('')+
  d.boundaries.filter(b=>b.file===r.file).map(b=>'<p>'+src(b)+esc(' · '+b.vertices+' vertices · '+b.check)+'</p>').join(''),
  'site','sites boundaries comparisons','KQS-10')
 if(tab==='facilities')return search(d.facilities,'30 of 168 USGS IDs linked at reference scale. 138 open. Name and distance alone cannot resolve identity.',r=>r.site?'Linked':'Open',r=>r.facility+' · '+r.name,r=>
  small(r.note)+grid([['USGS',r.entries],['Name',r.name],['Place',r.place],['Operator',r.operator],['Listings',r.commodities]])+src(r)+
  (r.site?jump(r.site):'')+(r.candidates?'<p>Leads and exclusions</p>'+r.candidates.split(' ').map(jump).join(''):''),'facility','facilities','KAZ0095')
 if(tab==='pits')return search(d.pits,'Zhilandy · 15 named pits. The plan locates waste dumps for 14. A missing dump in a later period cannot establish mine closure.',r=>r.note,r=>r.pit+' · '+r.listed,r=>
  grid([['Agenda',r.listed],['Table 3',r.table_name],['2026–29',r.before],['2030–35',r.after]])+small(r.note)+src(r)+jump('KQS-6')+
  d.dumps.filter(x=>x.pit===r.pit).map(x=>grid([['Period',x.period],['Dump '+x.source_id,x.material],['Location',x.dms_lat+' '+x.dms_lon],['DOC byte',x.byte]])+src(x)).join(''),
  'pit','pits dumps','Akchi-Spassky')
 if(tab==='prospects')return search(d.prospects,'764 features from Soviet and later compilations. Includes forecasts. Compare native coordinates before interpreting the WGS84 shift. Links are leads only.',r=>r.layer,r=>r.id+' · '+r.name,r=>
  '<h4>'+esc(r.name)+'</h4>'+small(+r.field_delta_m>1?'Check printed coordinates against geometry':'')+small(r.inside==='no'?'Outside national boundary screen':'')+
  grid([['Also',r.alias],['Class',r.kind],['Material',r.material],['Other',r.secondary],['Map · WGS84',xy(r)],['Attribute · source',r.field_lat+', '+r.field_lon],['Map · source',r.native_lat+', '+r.native_lon],['Native gap',r.field_delta_m+' m'],['Layer',layer(r).member],['Row',r.row]])+src(layer(r))+links(r.id)+
  (['T-101','T-103'].includes(r.id)?'<p>Same geographic fields as '+jump(r.id==='T-101'?'T-103':'T-101')+'</p>':'')+
  d.pairs.filter(v=>[v.later,v.nearest,v.field_nearest,...v.label_hits.split(' ')].includes(r.id)).map(v=>'<p>'+jump(v.later)+grid([['Nearest map',v.nearest+' · '+v.nearest_name+' · '+v.distance_m+' m'],['Nearest fields',v.field_nearest+' · '+v.field_gap_m+' m'],['Label matches',v.label_hits]])+jump(v.nearest)+'</p>').join(''),
  'id','prospects pairs layers members','T-101')
 if(tab==='growth')return search(d.growth,'Relations from textures and author interpretations. Intergrowth alone does not define an order.',r=>r.scope,r=>r.id+' · '+r.scope,r=>
  grid([['Scope',r.scope],['Subject',r.subject],['Relation',r.relation],['Target',r.target],['Text offset',r.offset]])+small(r.note)+src(r)+
  (r.id.startsWith('TG')?nav('thermal','Compare Turgai fluids'):nav('analyses','Compare historical fluids')),'id','growth')
 if(tab==='thermal')return search(d.thermal,'Hawkins et al. · Table 7. Ten readings have a host and locality link via the figure caption. NaCl equivalent is inferred from phase behaviour. No ion concentrations or trapping pressure inferred.',r=>r.host,r=>r.id+' · '+(r.deposit||'Open')+' · '+r.host+' '+r.sample,r=>
  grid([['Table row',r.row],['Sample',r.sample],['Host',r.host],['Deposit',r.deposit||'Unresolved'],['Mineral',r.mineral],['Phases',r.phase],['Ice melt °C',r.ice_C],['Solid Th °C',r.solid_C],['L–V Th °C',r.Th_LV_C],['wt% NaCl eq.',r.wt_pct_NaCl_eq],['Link',r.link]])+
  small(r.note)+src(r)+' · '+link(r.url+'#page=61','Fig. 18 caption')+' · '+link(r.url+'#page=29','§6.6'),'id','thermal','SKN.9')
 if(tab==='analyses')return search(d.analyses,'Roedder · Table 6. Includes leaches, cavity waters and a well comparison. N.d. means undetected. Dashes mean unreported, ambiguous for 7–11. Th is homogenisation temperature.',r=>r.scope,r=>'№ '+r.analysis+' · '+r.host+' · '+r.locality,r=>
  grid([['Source group',r.scope],['Locality',r.locality],['Host',r.host],['Cited',r.citation],['Notes',r.footnotes]])+small(r.note)+
  grid(d.cells.filter(v=>v.analysis===r.analysis).map(v=>[v.field,v.token+' · '+(v.state==='numeric'?v.unit:v.state+' · '+v.unit)+(v.locator==='Table 6'?'':' · '+v.locator)]))+
  grid([['Quantified solutes',r.known_sum],['Printed total − sum',r.difference]])+small('Diagnostic sum only. No missing species inferred.')+(r.analysis==='15'?link('https://doi.org/10.1080/11035899309442177','1893 publication')+' · ':'')+src(r)+' · '+link(r.url+'#page=170','Footnotes')+nav('analyses/15','Cianciana gypsum')+nav('analyses/7','Tien Shan core')+nav('analyses/11','Outer amethyst'),'analysis','analyses cells','45')
}
