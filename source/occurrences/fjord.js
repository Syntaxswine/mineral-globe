// © DMF · https://www.dirmin.no/ · National IDs, permit links and source-scale findings.
function fjordView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const d=data.fjord,[tab,id]=focus?focus.split('/'):['workings']
 const menus={workings:'Workings',permits:'Permit outlines',links:'Yearbook',archive:'Archive',growth:'Growth order',gas:'Individual gases',bulk:'Bulk extractions',thermal:'Heat & salt'}
 const home='https://www.dirmin.no/'
 const nav=(t,k,label)=>go('fjord/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const globe=k=>k?link('#mine/'+k,'Globe · '+k):''
 const art=r=>{
  if(!r.plot?.length)return ''
  const pts=r.plot.flat(2).concat([[0,0]])
  const x=pts.map(p=>p[0]),y=pts.map(p=>p[1])
  const left=Math.min(...x),top=Math.min(...y),width=Math.max(...x)-left,height=Math.max(...y)-top
  const k=Math.min(270/width,160/height)
  const a=X=>(154+k*(X-left-width/2)).toFixed(2),b=Y=>(95+k*(Y-top-height/2)).toFixed(2)
  const size=10**Math.floor(Math.log10(92/k))
  const scale=[5,2,1].find(n=>n*size*k<=92)*size
  return '<svg id="fjordPlan" role="img" aria-label="Concession in teal and the registered point in gold" style="display:block;width:100%;max-width:440px;background:#0a212b;margin:8px auto" viewBox="0 0 308 216">'+
    r.plot.map(poly=>'<path fill-rule="evenodd" stroke="#7bdece" stroke-width="1.4" fill="#339d9277" d="'+poly.map(ring=>'M'+ring.map(([x,y])=>a(x)+' '+b(y)).join('L')+'Z').join('')+'"/>').join('')+
    '<circle cx="'+a(0)+'" cy="'+b(0)+'" r="5" stroke="#092129" stroke-width="2" fill="#ffcf74"/>'+
    '<path stroke="#d8efea" d="M14 194v6h'+(k*scale)+'v-6 M289 32V11l-4 7m4-7 4 7" fill="none"/><g fill="#d8efea" font-size="11"><text x="'+(k*scale+21)+'" y="204">'+scale+' m</text><text x="285" y="46">N</text></g></svg>'+
    '<small>Gold point · teal permit · grid north. Display simplified. Distances use the full selected boundary.</small>'
 }
 const chemistry='Kaulina et al. · Kola Peninsula · 2017'
 function show(intro,key,initial,group,label,detail){
  const rows=d[tab],menu=Object.keys(menus)
  const options=menu.slice(0,5).map(k=>nav(k)).join('')
  $('shBody').innerHTML='<h3>Norway &amp; Bukuka</h3><nav>'+options+'</nav><h3>Kola · quartz inclusions</h3><nav>'+menu.slice(5).map(k=>nav(k)).join('')+'</nav><p>'+intro+'</p>'+
   '<div id="shFilters">'+query('Search by name, number or evidence')+pick('fjGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+link(repo+'Fjord-'+tab+'.csv','Full table')+' · '+link(repo+'Fjord-sources.csv','Sources & hashes')+' · '+link(repo+'Fjord-pages.csv','Search pages')+'</p>'+
   '<small>Norwegian register, permissions and report index '+link(home,'© DMF')+' · NLOD. Municipalities © Kartverket. Archive drawings belong to their credited authors.</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.entries(r).filter(([k])=>k!=='plot').map(([,v])=>v).join(' '))]))
  list(rows,(r,q)=>(!$('fjGroup').value||$('fjGroup').value===group(r))&&index.get(r).includes(q),label,
   r=>detail(r)+warn(r.note)+'<p>'+link(r.url,r.locator||'Source record')+' '+globe(r.site)+'</p><p>'+link('#registers/fjord/'+tab+'/'+key(r),'Link to this record')+'</p>',rows.find(r=>key(r)===(id||initial)))
 }
 if(tab==='workings')show('Norway · 2,301 registrations across 15 counties. 2,199 mapped. Records can overlap other inventories. Status does not establish production. Search includes 206 without a product.',
  r=>r.number,'1',r=>r.reading,r=>r.number+' · '+r.name,r=>{
   const permits=d.permits.filter(x=>x.number===r.number),audit=d.links.find(x=>x.number===r.number)
   return '<h4>'+esc(r.name)+'</h4>'+grid([['Working',r.number],['Municipality',r.code+' · '+r.municipality],['County',r.county],['DMF',r.status],['Product',r.product_text||'Unlisted'],['English',r.english],['Operator',r.company],['Registry point',r.lat+', '+r.lon],['Inside municipality',r.boundary_m+' m from edge'],['Feature',r.feature],['County row',r.county_row],['Product rows',r.product_rows]])+
    (!r.site?warn('Withheld from globe · '+r.reading):'')+
    (['3350','5100'].includes(r.number)?warn('The global outline places this point in Sweden. Kartverket confirms the Norwegian municipality.'):'')+
    (permits.length?'<nav>'+permits.map(p=>nav('permits',p.id,p.permit+' · '+p.relation)).join('')+'</nav>':'<p>No permit link in this snapshot.</p>')+
    (audit?nav('links',audit.facility,'Review '+audit.facility):'')+d.archive.filter(x=>r.site&&x.site===r.site).map(x=>nav('archive',x.id,x.report+' · p. '+x.page)).join('')
  })
 if(tab==='permits')show('1,058 permit polygons associated by working ID, plus a point-only record. A permit can cover part of a site, and a registered point can lie outside it. These outlines do not measure excavated land.',
  r=>r.id,'K912',r=>r.relation,r=>r.permit+' · '+r.name,r=>'<h4>'+esc(r.name+' · '+r.permit)+'</h4>'+art(r)+
    grid([['Point',r.relation],['To boundary',r.edge_m&&r.edge_m+' m'],['Geometry',r.basis],['Source vertices',r.vertices],['Service feature',r.feature],['County rows',r.rows]])+nav('workings',r.number,'Working '+r.number))
 if(tab==='links')show('All 17 Norwegian facility IDs. Eleven new operation links join one prior placement. Five leads remain open.',
  r=>r.facility,'NOR0055',r=>r.decision,r=>r.facility+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4>'+grid([['Decision',r.decision],['Yearbook',r.commodity],['Place',r.place],['Operator',r.operator],['Candidate',r.working]])+nav('workings',r.number,'Compare DMF '+r.number)+' '+link(data.yearbook.source,'USGS Yearbook'))
 if(tab==='archive')show('Archive positions describe documents. They can differ sharply from a mine location. '+link(repo+'Fjord-catalogue.csv','Searchable CSV · 16,850 report and map entries')+'.',
  r=>r.id,'BV4688-2',r=>r.area,r=>r.area+' · '+r.report+' · '+r.title,r=>'<h4>'+esc(r.title)+'</h4>'+
   grid([['Index',r.report],['Catalogue point',r.lat&&r.lat+', '+r.lon],['From registry point',r.distance_m&&fmt(+r.distance_m)+' m']])+
   (r.site?nav('workings',r.site.slice(4),'See the working')+(r.site==='DMF-356'?nav('growth','G14','Vein order'):''):
    warn('Pit 18 → Buk-4 remains unresolved.')+go('gravel/fluids/B13-1','Recheck Buk-4 and both journal copies')+nav('archive','P11','3/56 · stockwork')+nav('archive','P17','Buk-4 · vein')+nav('archive','FM','Museum 45305')))
 if(tab==='growth')show('Replacement can run in opposite directions across generations. Neumann’s observations concern Kongsberg. The Ringnes claim comes directly from its exploration report.',
  r=>r.id,'G8',r=>r.area,r=>r.earlier+' → '+r.later,r=>'<h4>'+esc(r.area)+'</h4>'+grid([['Earlier',r.earlier],['Later',r.later],['Evidence',r.texture]])+
   (r.id==='G8'||r.id==='G9'?nav('growth',r.id==='G8'?'G9':'G8','Compare the other argentite generation'):r.site?nav('archive','BV4688-2','See field context'):''))
 const sample=r=>r.area+' · '+r.sample+' · '+r.id
 if(tab==='gas')show(chemistry+'. Gas fractions in individual inclusions. Сл. means trace and Н.о. means not detected. Printed zeros retained. No liquid concentrations inferred.',
  r=>r.id,'R6',r=>r.area,sample,r=>'<h4>'+esc(sample(r))+'</h4>'+grid([['Host',r.host],['Rock',r.rock],['Method',r.method],['CO₂',r.CO2],['CH₄',r.CH4],['N₂',r.N2],['Unit','mol%'],['Printed sum',r.sum_mol_pct]]))
 if(tab==='bulk')show(chemistry+'. Gas chromatography on quartz separates and whole rocks. mg/kg refers to the solid sample. Furnace temperatures describe extraction.',
  r=>r.id,'B7',r=>r.material,sample,r=>'<h4>'+esc(sample(r))+'</h4>'+grid([['Material',r.material],['Release',r.release_C+' °C'],...['CO2','H2O','H2','N2','CH4'].map(k=>[k+' · mg/kg',r[k+'_mg_kg']]),['C / O / H · mol%',[r.C_mol_pct,r.O_mol_pct,r.H_mol_pct].join(' / ')],['CO₂ / (CO₂ + H₂O)',r.CO2_over_CO2_H2O],['CO₂ / CH₄',r.CO2_over_CH4]]))
 if(tab==='thermal')show(chemistry+'. Quartz populations reporting total homogenization temperature or NaCl-equivalent salinity. Blank, dash and ditto cells remain unresolved.',
  r=>r.id,'H16',r=>r.generation,sample,r=>'<h4>'+esc(sample(r))+'</h4>'+grid([['Generation',r.generation],['Total Th · °C',r.Th_C],['wt% NaCl eq.',r.wt_NaCl_eq]])+
   (['H16','H17'].includes(r.id)?nav('thermal',r.id==='H16'?'H17':'H16','Compare this sample’s other generation'):''))
}
