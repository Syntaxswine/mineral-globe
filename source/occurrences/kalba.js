// Historical and current outlines can share a deposit without sharing a perimeter.
function kalbaView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites'],d=data.kalba
 const menus={sites:'Project areas',outlines:'Compare outlines',notices:'Hearing records',workings:'Mine history',development:'Zherek surveys',order:'Growth order',histograms:'Quartz temperatures',isotopes:'Stibnite sulfur',inclusions:'Core 263',assays:'Gas & salts',archive:'Open questions'}
 const nav=(t,k,label)=>go('kalba/'+t+(k?'/'+k:''),label||menus[t],!k&&tab===t)
 const get=(t,k)=>d[t].find(v=>v.id===k)
 const fmt=(x,n=2)=>Number(x).toLocaleString('en-US',{maximumFractionDigits:n})
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=t=>'<h4>'+esc(t)+'</h4>'
 const src=r=>link(r.source,r.locator)
 const source=k=>link(repo+'Kalba-'+k+'.csv','Download '+k)
 const next=(t,p,label)=>{const r=d[t].find(x=>x.place===p);return r?nav(t,r.id,label):''}
 function show(intro,initial,group,label,detail){
  const rows=d[tab],menu=Object.keys(menus)
  $('shBody').innerHTML='<h3>Kazakhstan · a mine through time</h3><nav>'+menu.slice(0,5).map(t=>nav(t)).join('')+'</nav><h3>East Kazakhstan · gold and antimony</h3><nav>'+menu.slice(5).map(t=>nav(t)).join('')+'</nav><p>'+intro+'</p>'+
   '<div id="shFilters">'+query('Search this register')+pick('kaGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
   '<p>'+[source(tab),source('intersections'),source('sources'),link(repo+'Kalba.md','Evidence and limits')].join(' · ')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('kaGroup').value||$('kaGroup').value===group(r))&&index.get(r).includes(q),label,
    r=>detail(r)+warn(r.note)+'<p>'+src(r)+'</p><p>'+link('#registers/kalba/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 function plan(a){
  const b=get('outlines','B'+a.id.slice(1)),old=get('outlines','O'+a.id.slice(1)),site=get('sites',b.site)
  const overlap=get('intersections',a.id),cmp=old&&get('intersections',old.id)
  const versions=[b,...(old?[old]:[])],rings=versions.map(x=>JSON.parse(x.geometry).coordinates[0])
  const xs=rings.flat().map(v=>v[0]),ys=rings.flat().map(v=>v[1])
  const lon=(Math.max(...xs)+Math.min(...xs))/2,lat=(Math.max(...ys)+Math.min(...ys))/2,cos=Math.cos(lat*Math.PI/180)
  const scale=Math.min(290/((Math.max(...xs)-Math.min(...xs))*cos),139/(Math.max(...ys)-Math.min(...ys)))
  const p=([x,y])=>[160+(x-lon)*cos*scale,83-(y-lat)*scale].map(v=>v.toFixed(2))
  const polys=rings.map((v,i)=>'<polygon stroke-width="2" points="'+v.map(x=>p(x).join(',')).join(' ')+'" '+(i?'fill="none" stroke="#ffca76" stroke-dasharray="5 4"':'fill="#83dfcb24" stroke="#83dfcb"')+'/>').join('')
  const dot=site?p([site.lon,site.lat]):null
  const legend='Solid · '+(b.site?'mapped project':'held boundary')+(old?'   /   Dashed · 2011':'')
  const hits=JSON.parse(overlap.footprints),areas=JSON.parse(overlap.areas_m2)
  const filings=d.notices.filter(x=>x.outline===b.id)
  const work=d.workings.find(x=>x.outline===b.id)
  return '<svg id="kaPlan" viewBox="0 0 320 166" width="100%" role="img" aria-label="'+esc(a.name+' · north up · '+legend)+'">'+polys+
   (dot?'<circle cx="'+dot[0]+'" cy="'+dot[1]+'" r="4" fill="#fff" stroke="#14252d"/>':'')+'</svg><small>'+legend+'. North up. '+(dot?'Dot · approximate plan reference.':'No map point.')+'</small>'+
   grid([['Selected',a.decision+' · '+a.vertices+' corners'],['Area',fmt(a.sqm)+' m²'],['Stated',a.reported_km2&&a.reported_km2+' km²'],['Basis',a.datum],
    ['Corners retained',old&&cmp.same_corners+' of '+old.vertices],['2011 area inside later plan',old&&cmp.old_percent+'%'],['Mining footprints',overlap.count+' overlapping this edition']])+
   (hits.length?'<details><summary>Inspect overlap areas</summary><p>'+hits.map((x,i)=>link('#mine/'+x,x)+' · '+fmt(areas[i])+' m²').join('<br>')+'</p><small>Satellite land class only. Identity, date and output unresolved.</small></details>':'')+
   '<nav>'+versions.map(x=>nav('outlines',x.id,x.id+' · '+x.decision)).join('')+
   (site?link('#mine/'+site.id,'Show '+site.id):'')+(site?.facility?go('sary/facilities/'+site.facility,site.facility):'')+
   (work?nav('workings',work.id,'Read the history'):'')+next('order',a.name)+next('isotopes',a.name)+next('histograms',a.name)+
   (b.id==='B4'?nav('inclusions','T13-5')+nav('assays','A2'):b.id==='B2'?nav('development','D6-1'):b.id==='B23651'?nav('outlines','B24373','Compare Tellur'):b.id==='B24373'?nav('outlines','B23651','Compare Stepok'):'')+next('archive',a.name)+'</nav>'+
   (filings.length?'<p>Notices · '+filings.map(x=>nav('notices',x.id,x.id+(x.decision==='Name conflict'?' ⚠':''))).join(' ')+'</p>':'')
 }
 if(tab==='sites')show('40 area references across Kazakhstan. Plans may cover several workings or none. Select a project to compare surveys and follow the chemistry where available.',
  'KBA-2',r=>r.commodity,r=>r.name+' · '+r.commodity,r=>title(r.name+' · '+r.kind)+plan(get('outlines',r.outline)))
 if(tab==='outlines')show('Compare 40 plotted areas, 25 held outlines and three earlier surveys. Overlap measures shared ground. Boundaries can serve different legal purposes.',
  'B3',r=>r.decision,r=>r.name+' · '+r.id,r=>title(r.name+' · '+r.material)+plan(r)+
  '<details><summary>Printed coordinates · N, E</summary>'+grid(JSON.parse(r.dms).map(([y,x],i)=>[i+1+'',y.join(' ')+' / '+x.join(' ')]))+'</details>')
 if(tab==='notices')show('120 public hearing records grouped by their coordinate lists. Four Tellur titles carry the Stepok outline. Check the attached tables before using either location.',
  '25569',r=>r.decision,r=>r.id+' · '+r.project,r=>title(r.project)+grid([['Hearing',r.id],['Published',r.published],['Hearing date',r.hearing_date],['Filing',r.title],['Decision',r.decision]])+
  '<nav>'+nav('outlines',r.outline,'See '+r.outline)+(r.decision==='Name conflict'?nav('archive','R15','Read the attached plan')+nav('outlines','B24373','Other outline'):'')+'</nav>')
 if(tab==='workings')show('Production, development and proposed work come from different dates. A historical total cannot demonstrate current mining.',
  'W6',r=>get('outlines',r.outline).name,r=>get('outlines',r.outline).name+' · '+r.year,r=>title(r.year+' · '+r.body)+
   '<nav>'+nav('outlines',r.outline,'Check the plan')+(r.outline==='B2'?nav('development','D6-1'):'')+'</nav>')
 if(tab==='development')show('Zherek · Table 2.2 compares three exploration campaigns. Totals and component rows overlap. Blank cells and the two text qualifiers remain visible.',
  'D6-1',r=>r.period,r=>r.period+' · '+r.field,r=>title(r.field+' · '+r.unit)+grid(d.development.filter(x=>x.field===r.field).map(x=>[x.period+(x===r?' •':''),x.printed||'Blank']))+
   '<nav>'+nav('workings','W6','Levels +265 and +245')+nav('archive','R11')+'</nav>')
 function chart(r){
  const other=d.histograms.filter(x=>x.place===r.place)
  const max=Math.max(...other.map(x=>+x.estimated_count))
  const bars=other.map(x=>{const h=110*x.estimated_count/max
    return '<rect x="'+(21+(x.bin_c-160))+'" width="8" y="'+(126-h)+'" height="'+h+'" fill="'+(x.stage==='Stibnite'?'#89e7d4':'#ffc36d')+'"'+(r===x?' stroke="white" stroke-width="2"':'')+'><title>'+esc(x.stage+' · '+x.bin_c+' °C · '+x.estimated_count)+'</title></rect>'
  }).join('')
  return '<svg id="kaTemps" viewBox="0 0 310 151" width="100%" role="img" aria-label="Quartz inclusion homogenization bins in degrees Celsius. Maximum count '+max+'"><path d="M18 14V126H295" fill="none" stroke="#658792"/>'+bars+'<g font-size="10" fill="#e2edeb"><text x="1" y="19">'+max+'</text>'+
   [160,210,260,310,360,410].map(x=>'<text x="'+(x-135)+'" y="142" text-anchor="middle">'+x+'</text>').join('')+'</g></svg><small>Teal · stibnite'+(r.place==='Suzdal'?' / amber · gold and multiple sulfides':'')+'. White edge · selected bin.</small>'
 }
 const siteOf=name=>{const s=d.sites.find(x=>x.name===name);return s?nav('sites',s.id,'Inspect project'):''}
 if(tab==='order')show('17 growth relationships. Textures and published stage models carry different evidence. The regional figures do not identify a specific mine for each image.',
  'G14',r=>r.place,r=>r.place+' · '+r.earlier+' → '+r.later,r=>title(r.place)+grid([['Earlier',r.earlier],['Later',r.later],['Evidence',r.mode]])+
   '<nav>'+siteOf(r.place)+next('archive',r.place)+next('histograms',r.place)+(r.place==='Southern Ashaly'?nav('inclusions','T13-5'):'')+'</nav>')
 if(tab==='histograms')show('Read the 38 visible bars in Fig. 6. Bar centres mark 10 °C bins. Counts are estimates from the published graphic. Lower tails extend beyond the text summary at Suzdal.',
  'H9',r=>r.place,r=>r.place+' · '+r.bin_c+' °C · '+r.stage,r=>title(r.place+' · '+r.stage)+chart(r)+
   grid([['Bin centre',r.bin_c+' °C'],['Estimated count',r.estimated_count],['Bar height',r.height_pt+' pt'],['Scale',r.pt_per_count+' pt per count']])+
   '<nav>'+siteOf(r.place)+next('isotopes',r.place)+next('order',r.place)+(r.place==='Suzdal'?nav('archive','R3','Check the tails'):next('archive',r.place))+'</nav>')
 if(tab==='isotopes')show('Seven sulfur isotope analyses of solid stibnite. These samples have no documented link to individual quartz inclusions.',
  'S2',r=>r.place,r=>r.place+' · '+r.sample,r=>title(r.place+' · '+r.sample)+grid([['Setting',r.rock],['Stibnite δ³⁴S',r.delta34S_permil+' ‰']])+
   '<nav>'+siteOf(r.place)+next('histograms',r.place)+next('order',r.place)+'</nav>')
 if(tab==='inclusions')show('Southern Ashaly · hole 263. Seven depths, 13 printed lines. Each card highlights one of four fields. Ranges retain their published order. Endpoints are not paired measurements.',
  'T13-5',r=>r.field,r=>r.depth_m+' m · '+r.method+' · '+r.field,r=>title(r.depth_m+' m · '+r.method)+
   grid(d.inclusions.filter(x=>x.line===r.line).map(x=>[(r===x?'• ':'')+x.field,x.printed+(x.printed==='–'?'':' '+x.unit)]))+
   '<nav>'+d.inclusions.filter(x=>x.depth_m===r.depth_m&&x.field==='Salinity').map(x=>nav('inclusions',x.id,x.method+' salinity')).join('')+
   nav('assays','A16','Compare the summary')+nav('assays','A2','Raman gases')+nav('order','G16','Vein order')+nav('sites','KBA-4')+'</nav>')
 if(tab==='assays')show('Southern Ashaly · gas composition, salinity and limits of interpretation. L1 denotes secondary mixed capture. L2 denotes two-phase inclusions in growth zones. No whole-fluid recipe is established.',
  'A2',r=>r.population,r=>r.population+' · '+r.field,r=>title(r.population+' · '+r.field)+grid([['Reported',r.value+' '+(r.unit||'')],['Method',r.method]])+
   '<nav>'+nav('archive',r.method==='Raman'?'R6':'R5','Apparatus')+nav('inclusions','T13-5','Check the table')+nav('archive','R7','Photographed sample')+'</nav>')
 if(tab==='archive')show('Follow contradictions, quotations of earlier Soviet work and missing laboratory logs to the document that raises each question.',
  'R3',r=>r.place,r=>r.place+' · '+r.locator,r=>title(r.place)+grid([['Next check',r.followup]])+
   '<nav>'+siteOf(r.place)+next('order',r.place)+next('histograms',r.place)+(r.place==='Southern Ashaly'?nav('assays','A2')+nav('inclusions','T13-5'):r.place==='Koksu'?nav('outlines','B20738'):'')+'</nav>')
}
