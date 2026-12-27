// Romania · keep the authority's perimeters separate from the Apuseni samples.
function carpathView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('carpath/'+k,t||k,k===tab),root=$('shBody')
 const small=t=>t?'<small class="gold">'+esc(t)+'</small>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'

 const head='<h3>Romania · extraction areas</h3><nav>'+nav('sites','Perimeters')+nav('facilities','USGS links')+nav('stone','Heritage stone')+'</nav>'+
  '<b>Apuseni · evidence in quartz</b><nav>'+nav('growth','Growth')+nav('summaries','Reported ranges')+nav('panels','Plots')+nav('readings','Read a mark')+'</nav>'
 const credit='<small>ANRMPSG · INSPIRE perimeters, adapted. geoBoundaries · county and municipality contacts. '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · 26 Dec 2026. See the source ledger for editions and credit.</small>'
 const search=(rows,intro,cat,title,detail,current,keys,extra='')=>{
  root.innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('roGroup','Group',all('All',rows.map(cat)))+extra+'</div>'+box+
   '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Carpath-'+k+'.csv',k+' CSV')).join(' · ')+'</p>'+credit
  list(rows,(r,q)=>(!$('roGroup').value||cat(r)===$('roGroup').value)&&normalize(Object.entries(r).filter(([k])=>k!=='outline').map(([,v])=>v).join(' ')).includes(q),title,detail,current)
 }
 const locate=r=>r.action==='map'?link('#mine/'+r.site,'Locate on globe'):small('Held · '+r.reason)
 const pdf=r=>link(r.url+'#page='+r.pdf,'Open PDF · page '+r.pdf)

 const events=ref=>d.events.filter(t=>t.reference===ref).map(t=>'<p><b>'+esc(t.date)+'</b> · '+esc(t.note)+' '+pdf(t)+'</p>').join('')
 const areas=s=>s?s.split(' ').map(k=>nav('sites/'+k,d.sites.find(r=>r.site===k).name+' · '+k)).join(''):''
 const facility=f=>nav('facilities/'+f,f)
 function outline(r){
  const rings=r.outline,pts=rings.flat(),v=Math.max(...pts.map(([x,y])=>Math.max(Math.abs(x),Math.abs(y)*1.5)))*1.06
  const path=rings.map(ring=>'M'+ring.join('L')+'Z').join('')
  return '<svg style="display:block;width:100%;background:#0c2430" role="img" aria-label="Register outline and interior reference point" viewBox="'+[-v,-v/1.5,2*v,2*v/1.5].join(' ')+'">'+
    '<path d="'+path+'" fill-rule="evenodd" fill="#388589" stroke="#85d8cb" stroke-width="'+v/115+'"/><circle r="'+v/35+'" fill="#ffcb77" stroke="#12232f" stroke-width="'+v/100+'"/></svg>'+
    '<small>Grid north up · width '+fmt(Math.round(2*v))+' m · simplified perimeter · gold reference point</small>'
 }
 if(tab==='sites')return search(d.sites,
   '325 mapped areas. Four gas and two exploration records held. Precious metal ores and other categories are omitted by the source. '+nav('sites/ROM-910','Praid flood')+nav('sites/ROM-364','Roșia Poieni'),
   r=>r.reason||r.primary,r=>r.name+' · '+r.site,r=>{
    const refs=d.facilities.filter(t=>t.site===r.site),stones=d.stone.filter(t=>t.inside.split(' ').includes(r.site))
    return '<h3>'+esc(r.name)+'</h3>'+small(r.product+' · '+r.county+' · '+r.municipality)+outline(r)+locate(r)+
     '<p>“'+esc(r.status)+'” is a register code. Production and present conditions are unverified.</p>'+events(r.site)+
     (r.review.startsWith('End')?small('Warning · the recorded end date predates this snapshot.'):'')+
     grid([['Area',r.area_ha+' ha'],['Edge clearance',r.clearance_m+' m'],['Period fields',(r.period_start.slice(0,10)||'?')+' → '+(r.period_end.slice(0,10)||'?')],['Version',r.version],['Occurrence / Mine IDs',r.mineral_object+' / '+r.mine_object],['Energy ID',r.energy_object],['Raw material codes',r.raw],['Uses',r.uses]])+
     refs.map(t=>'<p>'+facility(t.facility)+' '+esc(t.reason)+'</p>').join('')+
     stones.map(t=>nav('stone/'+t.row,'Inside · '+t.name)).join('')+
     d.overlaps.filter(t=>[t.first,t.second].includes(r.site)).map(t=>'<p>Shared area '+t.sq_m+' m² · identity unresolved '+areas(t.first===r.site?t.second:t.first)+'</p>').join('')+
     '<p>'+link(r.url,'ANRMPSG · source query')+'</p>'
   },d.sites.find(r=>r.site===(id||'ROM-910')),'sites areas events overlaps')
 if(tab==='facilities')return search(d.facilities,
   '24 area references across 97 IDs. A perimeter link does not locate an entrance or establish ownership. '+facility('ROU0058')+facility('ROU0054'),
   r=>r.site?'Placed to area':'Unplaced',r=>r.facility+' · '+r.name,r=>
    '<h3>'+esc(r.name)+'</h3>'+small(r.reason)+grid([['USGS',r.facility],['Operator',r.operator],['Place',r.place],['Material',r.material],['Source status',r.status+' · '+r.currentness],['Entries',r.entries]])+
    events(r.facility)+(r.site?'<p>Area reference '+areas(r.site)+'</p>':'')+
    (r.candidates?'<p>Name and place leads · may include false matches</p>'+areas(r.candidates):'')+'<p>'+link(r.source,'USGS yearbook')+'</p>',
   d.facilities.find(r=>r.facility===id),'facilities events')
 if(tab==='stone')return search(d.stone,
   'Heritage stone · Table 5. Test printed coordinates against extraction areas. Four fall inside. Neither distance nor containment proves quarry identity.',
   r=>r.status,r=>r.row+' · '+r.name,r=>'<h3>'+esc(r.name)+'</h3>'+small(r.rock)+
    grid([['Table status',r.status],['X as latitude',r.x_lat],['Y as longitude',r.y_lon],['Distance to nearest area',r.offset_m+' m']])+
    '<p>'+pdf(r)+' · Table 5 row '+r.row+'</p>'+areas(r.nearest)+
    (r.row==='7'?small('Combined entry. The register says limestone.'):r.row==='10'?small('Table 5 says trachyte, PDF 14 says andesite and the perimeter says basalt.'):''),
   d.stone.find(r=>r.row===id),'stone')
 if(tab==='growth')return search(d.growth,
   'Wallier et al. · Roșia Montană. Each relation has its own scope. '+nav('growth/RM.G13','Follow one crystal'),
   r=>r.sample,r=>r.id+' · '+r.subject,r=>
    '<h3>'+esc(r.sample)+'</h3><p>'+esc(r.subject)+' <b>'+esc(r.relation)+'</b> '+esc(r.target)+'</p>'+
    small(r.limit)+'<p>'+esc(r.locator)+' · '+pdf(r)+'</p>'+
    (r.sample==='RM-CH-99-04'?'<h3>Entrapment within this crystal</h3>'+grid(d.sequence.map(t=>['Zone '+t.zone,t.assemblage||'Unmeasured']))+
    small('Zone 4 includes solid carbonate. Zone 8 uses the zone 7 temperature for an isotope calculation. The text reports eight aqueous assemblages.')+
    '<p>Fig. 11 · '+pdf(d.sequence[0])+' · Fig. 12 · '+pdf(d.sequence[7])+'</p>'+nav('summaries/RM-CH-99-04','Compare measured ranges'):''),
   d.growth.find(r=>r.id===(id||'RM.G13')),'growth sequence')
 if(tab==='summaries')return search(d.summaries,
   'Roșia Montană · reported ranges, thresholds and detection limits. The archived article cites Appendix 2 for individual analyses. That appendix is missing from this copy.',
   r=>r.field,r=>r.field+' · '+r.population,r=>{
    const n=d.growth.find(t=>t.sample===r.population)
    return '<h3>'+esc(r.population)+'</h3>'+small(r.qualifier+' · '+r.field+' '+(r.low===r.high?r.low:[r.low,r.high].filter(Boolean).join(' – '))+' '+r.unit)+
     '<p>'+esc(r.limit)+'</p><p>'+esc(r.method+' · '+r.locator)+' · '+pdf(r)+'</p>'+(n?nav('growth/'+n.id,'Growth context'):'')
   },d.summaries.find(r=>r.population===id),'summaries')


 const panel=k=>d.panels.find(p=>p.panel===k),marks=p=>d.marks.filter(t=>t.panel===p.panel)
 const warning=p=>small(p.panel==='PC-Cu'?'Horizontal axis says Na. Caption says Na+K. Interpretation unresolved.':
   p.panel.startsWith('RM-')?'Mixed populations. Thermal styles cannot securely identify chemistry samples. RR-30B and RR-30 remain separate.':
   p.panel.startsWith('RF-')?'RF-04-GH-54 and RF-05-GH-54 differ between legend and prose. Inspect contamination and temperature arrows.':
   'Clast evidence only. The printed points and prose span different ranges.')
 function graph(p,current){
  const x=v=>24+258*(v-p.left)/(p.right-p.left),y=v=>8+143*(v-p.top)/(p.bottom-p.top)
  const title=p.y_axis+' vs '+p.x_axis+(p.scale==='log10'?' · ppm, log scales':' · wt% NaCl eq. vs °C')
  function dot(t,focus=false){
   const col=focus?'#fff':t.flags?'#f28b73':t.match==='Unique legend style'?'#63dbcb':'#e1c075'
   return '<circle cx="'+x(t.x_pt)+'" cy="'+y(t.y_pt)+'" r="'+(focus?5:2.35)+'" fill="'+col+'" stroke="'+(focus?'#13252e':'none')+'"/>'
  }
  return '<p>'+esc(title)+'</p><svg style="display:block;width:100%;background:#0a2230" role="img" aria-label="'+esc(title)+'" viewBox="0 0 310 175">'+
   '<path d="M24 8H282V151H24Z" fill="none" stroke="#527480"/>'+marks(p).map(t=>dot(t)).join('')+(current?dot(current,true):'')+
   '<g fill="#c7dee4" font-size="10"><text x="21" y="166">'+p.xmin+'</text><text x="284" text-anchor="end" y="166">'+p.xmax+'</text>'+
   '<text x="26" y="20">'+p.ymax+'</text><text x="26" y="148">'+p.ymin+'</text></g></svg>'+
   '<small>Teal · one legend style. Gold · uncertain label. Coral · flagged.'+(current?' White · selected mark.':'')+'</small>'
 }
 const caveat='Herbort et al. · PDF 4. Each dot is a printed symbol. Panels can repeat the same inclusions. No cross-panel joins or verified recipes.'
 if(tab==='panels')return search(d.panels,caveat,r=>r.method,r=>r.panel+' · '+r.population,p=>
   '<h3>'+esc(p.population)+'</h3>'+warning(p)+graph(p)+nav('readings/'+p.panel,'Inspect '+p.marks+' marks')+
   grid([['Analysis',p.method],['Distinct centres (0.01 pt)',p.centres_001pt],['Grid check',p.grid_residual_pt+' pt'],['Frame',p.frame]])+pdf(p),
   panel(id||'RF-K'),'panels legend')
 const rows=panel(id)?marks(panel(id)):d.marks
 return search(rows,caveat+(panel(id)?' '+nav('readings','All panels'):'')+' '+nav('readings/RF-K-c442','Contamination example'),
   r=>r.panel,r=>r.id+' · '+(r.legend||r.match),r=>{
    const p=panel(r.panel)
    return '<h3>'+esc(r.id)+'</h3>'+small(r.flags||r.match)+'<p>'+esc(p.population+' · '+p.method)+'</p>'+
     grid(d.values.filter(v=>v.id===r.id).map(v=>[v.field+' · '+v.qualifier,'≈ '+v.estimate+' '+v.unit+' ('+v.low_at_1pt+' – '+v.high_at_1pt+')']))+
     '<small>Parentheses show sensitivity to moving the mark one PDF point, clipped at the axes. Analytical uncertainty is unknown.</small>'+
     graph(p,r)+warning(p)+grid([['Legend test',r.match],['Possible labels',r.candidates],['Shape',r.symbol],['Path ID',r.path],['Centre in pt',r.x_pt+', '+r.y_pt],['Legend paths',r.legend_paths],['Annotation',r.annotation]])+
     '<p>'+pdf(p)+' '+nav('panels/'+p.panel,'View panel')+'</p>'
   },rows.find(r=>r.id===id),'marks values legend panels')
}
