function cananeaView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['land'],d=data.cananea
 const tabs={land:'Footprints',survey:'Topography',entries:'Mine directory',deposits:'Tailings',samples:'Profiles',fit:'Map check',fluids:'Quartz fluids',growth:'Milpillas'}
 const nav=(t,k,l)=>go('cananea/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const csv=(k,l)=>link(repo+'Cananea-'+k+'.csv',l)
 const credit='Fuente · '+link('https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=794551163047','INEGI · CNIT 2025')+' · adapted'
 const split=v=>v?v.split(' '):[]
 const tw=k=>nav('land',k)
 const land=r=>join(...split(r.footprint).map(tw))
 const map=k=>k&&go('map/'+k,'Globe · '+k)
 const point=k=>nav(k[0]==='J'?'deposits':k[0]==='D'?'entries':'survey',k)
 const world=r=>note(r.world&&('Generalized world layer · '+(r.world==='unassigned'?'no single country':r.world)+'. Source places this mark in Mexico.'))
 function view(initial,intro,group,label,detail){
  const rows=tab==='survey'?d.survey.map(v=>Object.fromEntries(d.fields.map((k,i)=>[k,v[i]]))):d[tab]
  $('shBody').innerHTML='<h3>Mexico · ground checks</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
   '<p>'+intro+'</p><div id="shFilters">'+query('Find a place, ID or reading')+pick('cnGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+csv(tab,'Register')+' · '+csv('sources','Source files')+' · '+link(repo+'Cananea.md','Methods and limits')+'</p>'
  const idx=new Map(rows.map(r=>[r,normalize(Object.entries(r).filter(([k])=>k!=='paths'&&k!=='points').map(([,v])=>v).join(' '))]))
  list(rows,(r,q)=>(!$('cnGroup').value||group(r)===$('cnGroup').value)&&idx.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
    '<p>'+link('#registers/cananea/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 function plan(r){
  const key='TW-3516'===r.id
  const dots=Object.entries(JSON.parse(r.points))
  const color=k=>({J:'#ffaa68',T:'#df89bb',P:'#ffdc6d',D:'#78d9e5',M:'#78d9e5',B:'#78d9e5'}[k[0]]||(k.startsWith('SN')?'#a3db7b':'#78d9e5'))
  const geometry='<path d="'+r.paths+'" fill="#3b565b" stroke="#98c8c0" stroke-width="1.4" fill-rule="evenodd"/>'+
   dots.map(([k,[x,y]])=>'<circle cx="'+x+'" cy="'+y+'" r="'+(/^(P|SN)/.test(k)?3.4:6)+'" fill="'+color(k)+'" stroke="#051925" stroke-width="1.3"><title>'+esc(k)+'</title></circle>').join('')
  const bar=10**Math.floor(Math.log10(+r.m_per_unit*155))
  return '<svg id="cnShape" style="width:100%;max-width:350px;background:#102731" viewBox="0 0 500 510" role="img" aria-label="Simplified footprint '+esc(r.id)+' with '+dots.length+' study marks. North up.">'+geometry+
   '<g font-size="17" fill="#ffebcc"><path d="M20 483h'+bar/r.m_per_unit+'" stroke="#ffebcc" stroke-width="4"/><text x="20" y="502">'+bar+' m</text><text x="448" y="36">N ↑</text></g></svg>'+
   (key?'<svg viewBox="190 53 68 90" width="132" style="background:#102731;vertical-align:top" role="img" aria-label="Enlarged northern edge. Natural soils outside and tailings profiles inside.">'+geometry+'</svg>':'')+
   note('New study marks only. Cyan for survey and directory, orange for tailings, pink for waste.'+(key?' Inset at the north edge. Yellow for profile tests, green for natural soil. Some symbols overlap.':''))
 }
 if(tab==='land')return view('TW-3516','557 satellite footprints. 95 gained a first inventory position. 382 still lack one. A waste or tailings mark is independent evidence of land use. Tang &amp; Werner (2023) · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · simplified outlines.',
   r=>r.screen,r=>r.id+' · '+r.municipality+' · '+r.screen,r=>{
    const hits=[r.added,r.deposits,r.waste,r.other].flatMap(split)
    const special=r.id==='TW-3516'
    return title(r.id+' · '+r.municipality+', '+r.state)+
     (special?note('Buenavista del Cobre · Presa de jales 3. The tailings record and profile tests support this identification. The extraction references are in TW-3511.'):'')+
     plan(r)+grid([['Area',(+r.area_m2/1e6).toPrecision(4)+' km²'],['Review',r.screen],['Prior positions',split(r.before).length],['New positions',split(r.added).length],['Tailings',r.deposits],['Waste',r.waste],['Other leads',r.other]])+
     join(map(r.id),...hits.map(point))+
     (special?join(nav('samples','H1','Field profiles'),nav('fit','PB02','Why the pins differ'),tw('TW-3511')):'')+
     (r.id==='TW-3511'?join(tw('TW-3516'),nav('fluids','4A','Cananea quartz')):'')+
     note('Interior tests use full geometry. The locality is for the footprint reference point. No entire polygon assigned to an operation.')
   })
 if(tab==='survey')return view('M379618','1,112 mines, 5,047 material banks and 171 artificial salt areas mapped. Natural salt and waste are context only. '+credit,
   r=>r.decision==='Mapped'?r.kind:r.decision,r=>r.id+' · '+r.municipality+' · '+r.name,r=>title(r.name)+
   grid([['Class',r.kind],['Spanish',r.feature||r.spec],['Review',r.decision],['State',r.state],['Municipality',r.municipality+' · '+r.mun],['Name',r.label],['Also known',r.alias],['Position',r.position],['Row',r.row],['Area m²',r.area_m2],['Lat / lon',r.lat+' / '+r.lon]])+
   note(r.kind==='Salt area'?'Interior reference. Several pans can belong to one operation.':r.kind==='Waste deposit'?'Jale o terrero may refer to mine or industrial waste.':'The survey lists no commodity field. Names alone cannot establish material or current activity.')+
   world(r)+join(map(r.site),r.id==='M326470319'&&point('D24'),r.id==='M379618'&&point('D16'))+land(r))
 if(tab==='entries')return view('D16','Servicio Geológico Mexicano · Directory. 29 of 133 entries placed. The screen requires extraction wording, municipality agreement and an independent spatial lead.',
   r=>r.decision,r=>r.id+' · '+r.name,r=>title(r.name)+grid([['Decision',r.decision],['Products',r.material],['Source terms',r.declared],['Activity',r.activity],['Update',r.updated],['State',r.state],['Listed',r.municipality],['At coordinates',r.point_municipality||'Unresolved'],['Lat / lon',r.lat+' / '+r.lon],['Closest mark',r.closest+' · '+r.distance_m+' m'],['Nearest matching name',r.same_name&&r.same_name+' · '+r.same_m+' m']])+
   note(r.id==='D24'?'The Milpillas mark falls in Santa Cruz, 657.89 m from a namesake there. The directory lists Cananea.':r.decision==='Shared directory point'?'La Herradura and Noche Buena have identical coordinates. Neither was placed from this source.':'A footprint can include several facilities. Nearest namesakes can be far away. No records merged.')+
   world(r)+join(map(r.site),point(r.closest),r.same_name&&r.same_name!==r.closest&&point(r.same_name),
    r.print_source&&link(r.print_source,'Same name · PDF '+r.pages),r.id==='D24'&&nav('growth','G3','SEM observations'),r.id==='D43'&&go('plata/groups/F3','Fresnillo fluids'))+land(r))
 if(tab==='deposits')return view('J57','SEMARNAT · 568 tailings references. Status and elements are reported by the source. No mine count or current safety assessment follows.',
   r=>r.admin,r=>r.id+' · '+r.name+' · '+r.municipality,r=>title(r.name)+grid([['Key',r.key],['Key uses',r.uses],['Detail',r.detail],['Inventory status',r.status],['Elements',r.elements],['Reported',r.state+' · '+r.municipality],['Point check',r.observed||r.admin],['Lat / lon',r.lat+' / '+r.lon],['Nearest INEGI waste',r.metres+' m']])+
   note('Use OBJECTID for this snapshot. Repeated source keys and proximity do not establish identity.')+
   land(r)+join(point(r.waste),r.id==='J57'&&nav('samples','H1','Profile table')))
 if(tab==='samples')return view('H1','López Mendoza · 29 printed rows, 28 distinct sample labels. Trial conversion from UTM 12N, WGS84. The table gives X and Y alone. No pin added.',
   r=>r.interpretation,r=>r.id+' · '+r.sample,r=>title(r.sample)+grid([['Profile',r.profile],['Sequence',r.seq],['Setting',r.interpretation],['Depth cm',r.top_cm+'–'+r.base_cm],['X',r.east],['Y',r.north],['Test',r.footprint||'Outside']])+
   note('PE01-M03 appears twice with number 21. Numbers 14 and 17 are absent.')+
   join(tw('TW-3516'),!r.profile.startsWith('SN')&&nav('fit',r.profile,'Test the figure')))
 if(tab==='fit')return view('PB02','Figure 4.1 against Table 4.1. Four pins fit a common scale and rotation. The other four differ by 150–277 m. The fit screens for conflicts and supplies no replacements.',
   r=>r.role,r=>r.id+' · '+r.offset_m+' m',r=>title(r.id)+grid([['Check',r.role],['Crop x / y',r.px+' / '+r.py],['Printed X / Y',r.east+' / '+r.north],['Offset',r.offset_m+' m'],['Omit one fit point',r.min_drop_m+'–'+r.max_drop_m+' m']])+
   note('PA02 and PB02 share a printed position. Figure 4.1 shows separate pins.')+
   join(tw('TW-3516'),nav('samples',d.samples.find(s=>s.profile===r.id).id,'Check the table')))
 if(tab==='fluids')return view('M-1','González-Partida et al. · 12 quartz populations and four additional ore quartz rows. Relative gas fractions cannot specify a whole fluid. '+csv('gas','Raman cells'),
   r=>r.place,r=>r.place+' · '+r.id+' · '+r.setting,r=>{
    const gas=d.gas.filter(v=>v.sample===r.id)
    return title(r.place+' · '+r.id)+grid([['Quartz',r.setting],['Count',r.n],['Th °C',r.Th_C],['Mean Th °C',r.mean_Th_C],['Method',r.method],['Transition °C',r.transition_C],['Mean °C',r.mean_transition_C],['wt% NaCl eq.',r.salinity_wt_NaCl_eq],['Other phases',r.observations]])+
     (gas.length?title('Raman · relative mol%')+grid(gas.map(v=>['Column '+v.gas_column+' · '+v.printed,v.relative_mol_pct]))+note('Two headings read N₂. Blank cells stay missing. The normalized gas total is '+r.gas_total+'%.'):note('No gas fractions tabulated.'))+
     note(r.issue)+join(link(r.discussion,'Raman interpretation'),link(r.other,'UNAM copy'))+note('No individual sample location is inferred from a district or mine name.')
   })
 if(tab==='growth')return view('G3','Milpillas · Noguez-Alcántara et al. Individual observations and inferred stages are listed separately.',
   r=>r.basis,r=>r.id+' · '+r.earlier,r=>title(r.basis)+grid([['Earlier',r.earlier],['Later',r.later]])+note(r.limit)+join(point('M326470319'),point('D24')))
}
