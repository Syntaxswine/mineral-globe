// Permit boundaries, mapped resources and outcrop stations have different meanings.
const drinLayer=(()=>{
 const entries=new Map(),shapes=new Map()
 const tests={'':'All references',drMine:'Historical mine areas',drQ:'Lebanon · quarry areas',drPermit:'Extraction permits',drActive:'Extraction · active in map',drStatus:'Extraction · other status',drPoint:'Grid-checked deposits',drField:'Field observations',drCo:'Copper',drCr:'Chromium',drFi:'Calcite outcrops'}
 function add(rows){
  entries.clear();shapes.clear()
  const permits=new Map(drinData.permits.map(v=>[v.key,v]))
  for(const t of drinData.sites){
   if(t.hold)continue
   entries.set(t.key,t)
   const rings=drinData.paths[t.key]
   if(rings)shapes.set(t.key,rings.map(a=>a.map(p=>xyz(p))))
   const p=permits.get(t.key)
   rows.push([+t.lon,+t.lat,t.name,t.country==='ALB'?'Albania':'Lebanon',t.material,p?.permit||'',t.group+' · '+t.status,t.key])
  }
 }
 function words(k){
  const t=entries.get(k),v=drinData.permits.find(p=>p.key===k)
  return [k,t.name,t.material,t.family,t.group,t.status,t.district,v?.permit,v?.method,v?.status].join(' ')
 }
 function passes(k,v){
  const t=entries.get(k)
  if(!v)return true
  if(v==='drActive'||v==='drStatus')return t.group==='Permits'&&(t.status==='Active in map')===(v==='drActive')
  if(v==='drCo'||v==='drCr')return t.family===(v==='drCo'?'Copper':'Chromium')
  if(v==='drFi')return t.group==='Field'&&t.material==='Calcite'
  return t.group===({drMine:'Old mines',drQ:'Quarries',drPermit:'Permits',drPoint:'Deposits',drField:'Field'})[v]
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.save();c.lineWidth=1.5
  for(const i of result){
   const k=rows[i][7],rings=shapes.get(k)
   if(!rings)continue
   c.strokeStyle=k.startsWith('DRM-')?'#ffcd72':'#69dccd'
   c.beginPath()
   for(const ring of rings){
    let pen=false
    for(const p of ring){
     if(dot(p,Z)<=.005){pen=false;continue}
     const x=x0+R*dot(p,X),y=y0-R*dot(p,Y)
     if(pen)c.lineTo(x,y);else c.moveTo(x,y)
     pen=true
    }
   }
   c.stroke()
  }
  c.restore()
 }
 function route(k){
  return ({DRM:'history',DRP:'permits',DRD:'deposits',DRQ:'quarries',DRF:'field'})[k.slice(0,3)]+'/'+k
 }
 function card(k){
  const t=entries.get(k)
  const qualifier=({'Old mines':'Amber outlines trace historical areas. An area can include several openings.',Permits:'Mint lines show permit limits. Authorisation alone cannot establish production.',Deposits:'National resource map at 1:200,000. No extraction implied.',Quarries:'AUB · interior label for a quarry polygon. Present status unknown.',Field:'Literature station. The coordinate locates the reported field site.'})[t.group]
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.material+' · '+t.status)+'</p><p>'+qualifier+'</p><button class="mineAction" data-sh="drin/'+route(k)+'">Check evidence & limits ↗</button>'+
   (k.startsWith('DRQ-')&&typeof qadishaData!=='undefined'?'<button class="mineAction" data-sh="qadisha/matches/'+k+'">Compare ministry parcel ↗</button>':'')
 }
 return {add,passes,draw,tests,card,route,words,has:k=>entries.has(k)}
})()

function drinView(focus,{go,repo,pick}){
 const d=drinData,[tab='kcira',id]=focus?focus.split('/'):[]
 const sites=new Map(d.sites.map(t=>[t.key,t]))
 const jump=(k,s,on=false)=>go('drin/'+k,s,on)
 const map=(k,s)=>go('map/'+k,s+' ↗')
 const site=(k,s)=>jump(drinLayer.route(k),s||k+' · '+sites.get(k).name)
 const file=(k,l)=>link(repo+'Drin-'+k+'.csv',l)
 const pdf=(k,n)=>link(d.urls[k]+'#page='+n,({'albcu.pdf':'Váczi-Lovász et al.','isotopes.pdf':'de Graaf et al.','ak26.pdf':'AKBN'})[k]+' · PDF '+n)
 const p=s=>'<p>'+s+'</p>',head=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v==null||v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(title,h,a)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;border-radius:10px;background:#071a26;fill:#d0ddeb;font:11px system-ui">'+a+'</svg>'
 const txt=(x,y,s)=>'<text x="'+x+'" y="'+y+'">'+esc(String(s))+'</text>'
 const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const num=x=>Number(x).toLocaleString('en-US')
 const viewSource=t=>t.group==='Field'?pdf(t.file,d.stations.find(z=>z.key===t.key).page):
  t.group==='Quarries'?link(d.urls[t.file],'AUB · features'):link(d.urls[t.file],'ASIG · KML')
 function kcira(t){
  const x=e=>30+(+e-4401600)*.19,y=n=>18+(4653600-n)*.19
  const points=d.kcira.slice(0,3)
  const target=sites.get(t.key)
  return head(target.name)+svg('Kçira. The historical polygon encloses the stream station. The field mine marker lies south of the outline.',221,
   '<path d="M30 56 L106 18 L258 170 L144 170 Z" fill="#173747" stroke="#ffcb73" stroke-width="1.6"/>'+
   points.map(a=>dot(x(a.east),y(a.north),t===a?6:4,t===a?'#ffbc58':'#65dfcf')).join('')+
   txt(12,15,'N ↑')+txt(44,94,'Stream')+txt(165,51,'Deposit')+txt(172,187,'Mine')+
   '<path d="M12 199h38" stroke="white" stroke-width="2"/>'+txt(11,215,'200 m')+txt(157,213,'Old mine area · amber'))+
   p(points.map(r=>jump('kcira/'+r.key,sites.get(r.key).name,r===t)).join(' '))+
   (t.key==='DRF-TH'?warn('Thirra lies east of this diagram. Its own copper reference is DRD-111.'):p('The point on the diagonal is catalogue record DRD-113. Its printed grid position is only millimetres from the transformed line. The source map cannot establish that precision.'))+
   grid([['Old area · DRM-23',t.relation],['Edge gap · m',t.mine_edge_m],['Deposit gap · m',t.deposit_gap_m],['E · N, grid metres',t.east+' · '+t.north]])+p(esc(t.note))+
   p(site(t.key,'Inspect selected record')+' · '+site('DRM-23','Old boundary')+' · '+site(t.deposit,'Deposit record'))+
   p(pdf('albcu.pdf',6)+' · '+pdf('albcu.pdf',7)+' · '+file('kcira','Distances'))+
   p('Grid comparison uses Albanian 1987 zone 4. The mine station refers to the surface and waste. A drill hole or gallery tie remains unknown.')
 }
 function ledger(t){
  const list=d.links.filter(a=>a.key===t.key)
  return head(t.permit+' · '+t.locality)+p(esc(t.municipality+' · '+t.material+' · '+t.kind))+
   grid([['July 2026 list',t.row],['Printed date',t.date],['Listed km²',t.km2],['Locality · PDF box',t.place_box]])+
   p(pdf('ak26.pdf',t.page)+' · '+file('register','520 rows'))+
   head('Compare the map')+list.map(r=>r.map?p(site(r.map)+' · '+esc(r.match))+
    grid([['Map active',r.active==='1'?'Yes':'No'],...['place','material','date','area'].map(k=>[k,r['same_'+k]==='1'?'Agrees':'Differs'])]):
    warn('No matching permit number or stem in the map. No position assigned.')).join('')+
   warn('An exact identifier can cover several polygons. A shared number before the slash is a research lead. Compare document dates separately from status. No working inferred.')+
   p('441 numbers match exactly, 68 have only a stem in common and 11 have neither. The list includes one exploration row. '+file('links','All comparisons'))
 }
 function context(t){
  const events=d.overlap.filter(v=>v.first===t.key||v.second===t.key)
  const hits=d.point_links.filter(v=>v.point===t.key||v.key===t.key)
  const yrs=d.yearbook.filter(v=>v.leads.split(' ').includes(t.key))
  const other=k=>sites.has(k)?site(k,k):k.startsWith('VKM')?jump('zones/'+k,k):map(k,k)
  return (yrs.length?p(yrs.map(y=>jump('yearbook/'+y.key,y.key)).join(' ')):'')+
   (events.length?head('Area shared · ≥1 m²')+p(events.map(v=>other(v.first===t.key?v.second:v.first)+' '+num(v.area_m2)+' m²').join('<br>')):'')+
   (hits.length?head('Inside or within 1 m of an edge')+p(hits.map(v=>other(v.point===t.key?v.key:v.point)+' · '+esc(v.relation)+' '+v.edge_m+' m').join('<br>')):'')+
   (events.length||hits.length?p('Overlap alone cannot identify a mine. '+file('overlap','Areas')+' · '+file('point_links','Points')):'')
 }
 function permit(t){
  const v=d.permits.find(r=>r.key===t.key)
  const prev=d.editions.filter(r=>r.key===t.key)
  const now=d.links.filter(r=>r.map===t.key)
  return grid([['Permit',v.permit],['Document',v.document],['Date',v.date],['Kind',v.kind],['Method',v.method],['Status as published',v.status],['Listed km²',v.km2],['Features with ID',v.same_id]])+
   (v.identical_now?warn('The map also gives this exact shape to '+v.identical_now+'. Both source IDs survive.'): '')+
   head('Earlier map edition')+
   p(prev.length?prev.map(r=>esc(r.earlier+' · '+r.before+' → '+r.after+' · '+(Number(r.grid_delta_m)<.001?'within 1 mm':num(r.grid_delta_m)+' m apart'))).join('<br>'):'No exact ID in the 2025 layer.')+
   p('Maximum vertex distance to the other outline in either direction. Close agreement can reflect repeated mapping. '+file('editions','Edition pairs'))+
   head('July 2026 register')+p(now.length?now.map(r=>jump('register/'+r.key,r.key+' · '+r.match)).join(' '):'No comparison returned under the exact-first rule.')+
   warn('The map includes ended and revoked permits. A status is evidence about a permit. Production and dates of extraction require separate records.')
 }
 function deposit(t){
  const v=d.grid.find(r=>r.key===t.key),q=d.conflicts.find(r=>r.key===t.key)
  return grid([['E · N',v.east+' · '+v.north],['Grid as lat, lon',v.alt_lat+', '+v.alt_lon],['Grid district',v.alternate_district],['Gap · m',v.gap_m]])+
   p('ASIG mineral map, 1:200,000. The EPSG 2462 test agrees within 0.5 m at 861 of 911 records. The district screen changes in seven of the 50 conflicts.')+
   (q?head('Nearest extraction or old area')+p('From map · '+site(q.map_near)+' · '+q.map_gap_m+' m<br>From grid · '+site(q.grid_near)+' · '+q.grid_gap_m+' m')+
    (t.key==='DRD-494'?p('Paç 4 and Paç 1–6 occur in Tropojë in both register and map. The permit names support the northern district but cannot authenticate this deposit position. '+jump('register/R133','Paç 4')+' · '+jump('register/R194','Paç 1–6')):'')+
    p('Both positions stay off Earth. '+file('conflicts','Compare 50 conflicts')):'')+
   p('A resource reference alone establishes no extraction. '+file('grid','Grid conversions'))
 }
 function place(t){
  let detail=''
  if(t.group==='Old mines'){
   const v=d.history.find(r=>r.key===t.key)
   detail=grid([['Printed name',v.name],['Material',v.mineral],['Type',v.type]])+(v.note?warn(v.note):'')+
    (t.key==='DRM-9'?p(site('DRM-57')):'')+p('63 historical areas are shown. A control feature and a hazard label stay in this ledger. Openings and production dates are unknown.')
  }
  if(t.group==='Quarries'){
   const a=d.districts.filter(r=>r.key===t.key)
   detail=head('American University of Beirut')+p('Seven gravel polygons in the Nabatieh extract. Two services repeat the same survey. Each pin is an interior label. Coverage outside this extract remains unknown.')+
    grid([['Survey district',a[0].source_district],...a.map(r=>['Area in '+r.district,(+r.share*100).toFixed(2)+'%'])])+
    (a.length>1?warn('This outline crosses a coarse geoBoundaries district line. Keep the original district. No parcel adjudication.'):'')+p(file('districts','District screen'))
  }
  if(t.group==='Field'){
   const r=d.stations.find(z=>z.key===t.key),a=d.samples.filter(v=>v.site===t.key)
   detail=head(r.context)+grid([['North · DMS',r.dms_n],['East · DMS',r.dms_e],['Bedding',r.bedding]])+
    p('DMS read from the printed page. WGS84 assumed. '+file('stations','Station table'))+
    (a.length?p(a.map(v=>jump('samples/'+v.key,v.key)).join(' ')):p('Pyrite analyses identify areas. Assignment to this exact station remains open. '+jump('epma','Solid assays')))
  }
  if(t.group==='Permits')detail=permit(t)
  if(t.group==='Deposits')detail=deposit(t)
  if(d.kcira.some(z=>z.key===t.key)||t.key==='DRM-23')detail+=p(jump('kcira/'+(t.key==='DRM-23'?'DRF-KM':t.key),'Station diagram ↗'))
  return head(t.name)+p(esc([t.material,t.status,t.district].filter(Boolean).join(' · ')))+
   (t.hold?warn('Off Earth · '+t.hold):p(map(t.key,'Find on Earth')))+
   grid([['Feature',t.file+' · '+t.fid],['Source lat, lon',t.original_lat?t.original_lat+', '+t.original_lon:''],['Reference lat, lon',t.lat+', '+t.lon],['Position',t.choice],['Computed m²',t.area_m2?num(t.area_m2):'']])+
   p(viewSource(t)+' · '+file('sites','Position decisions'))+detail+context(t)
 }
 function years(t){
  return head(t.name)+p(esc(t.place+' · '+t.commodity))+grid([['Yearbook',t.entries],['Operator',t.operator]])+
   p(t.leads.split(' ').filter(Boolean).map(k=>site(k)).join(' '))+warn(t.note)+p('All 16 comparisons remain open. A company and municipality may cover several workings.')
 }
 function sample(t){
  return head(t.key+' · '+t.stage)+p(site(t.site))+
   grid([['Orientation',t.orientation],['Calcite δ¹³C · ‰ VPDB',t.d13Cc],['Calcite δ¹⁸O · ‰ VPDB',t.d18Oc],['Water δ¹⁸O · ‰ VSMOW',t.d18Ow],['Water δ²H · ‰ VSMOW',t.d2Hw]])+
   (t.caution?warn(t.caution):'')+
   p(t.d2Hw?'Water released by crushing bulk calcite. Each pair can represent many inclusions.':'No water isotope pair in this row. A dash carries no numerical value.')+
   p(d.populations.filter(r=>r.samples.split(' ').includes(t.key)).map(r=>jump('populations/'+r.key.replaceAll(' ','-'),r.key)).join(' '))+
   head('Table 2 · printed page '+t.print_page)+grid(d.cells.filter(v=>v.key===t.key).map(v=>[v.field+' · '+(v.printed||'blank'),v.box_pt||'No cell position']))+
   p('Boxes in PDF points from the upper left. '+pdf('isotopes.pdf',t.page)+' · '+file('cells','164 cells')+' · '+pdf('isotopes.pdf',7))
 }
 function pop(t){
  const ids=t.samples.split(' '),a=d.samples.filter(v=>v.d2Hw),sel=a.filter(v=>ids.includes(v.key))
  const x=v=>40+(+v+8)*28,y=v=>180-(+v+60)*3.2
  return head(t.title+' · '+t.n+' pairs')+svg('Bulk water isotopes. Selected rows in gold, others in blue. Horizontal axis oxygen 18, vertical axis hydrogen 2.',220,
   [-60,-40,-20].map(v=>'<path d="M36 '+y(v)+'h264" stroke="#29455a"/>'+txt(9,y(v)+4,v)).join('')+
   [-8,-6,-4,-2,0,1].map(v=>txt(x(v)-5,196,v)).join('')+txt(12,17,'δ²H')+txt(176,215,'δ¹⁸O · ‰ VSMOW')+
   a.map(v=>dot(x(v.d18Ow),y(v.d2Hw),3,'#7aaac8')).join('')+sel.map(v=>dot(x(v.d18Ow),y(v.d2Hw),4,'#ffc66d')).join(''))+
   p('Gold shows selected rows. Some points overlap. Both axes use ‰ VSMOW.')+
   grid([['Median δ¹⁸O',t.O_median],['Median δ²H',t.H_median],['Slope · H on O',t.slope],['Intercept',t.intercept],['Pearson r',t.r]])+
   p(sel.map(v=>jump('samples/'+v.key,v.key+' · '+v.d18Ow+' / '+v.d2Hw)).join(' '))+
   head('Two stages at Frashtan')+p(jump('populations/Frashtan-early','Before folding · 2')+' '+jump('populations/Frashtan-late','During folding · 3'))+
   p('Medians shift from −3.45 and −38 to −6.9 and −47.9. FR3.1 and FR3.2 have the same orientation. Independence is uncertain.')+
   warn('Bulk inclusion water by crushing and isotope mass spectrometry. These are descriptive fits. No single inclusion salinity or dissolved recipe follows.')+
   p(jump('samples/TE1','Check TE1')+' · '+jump('populations/Synfolding-without-TE1','Exclude TE1')+' · '+pdf('isotopes.pdf',15))
 }
 function solid(t){
  return head(t.area+' · pyrite')+p('Table 2 · electron probe · row '+t.line+' on this page. Fe, S and total in wt%. Other elements in ppm.')+
   grid('Fe S Cu Zn Pb Bi As Se Co Ni Te Ag Au Tl Total'.split(' ').map(k=>[k,t[k]]))+
   grid([['Numerical sum · wt%',t.numeric_sum],['Sum minus total',t.delta],['Co/Ni',t.co_ni]])+
   warn('Dashes are below detection. Only 25 rows quantify both Co and Ni. This assay describes the solid. It cannot establish a fluid concentration.')+
   p(pdf('albcu.pdf',t.page)+' · '+file('assays','All 1,620 cells')+' · '+jump('growth/T01','Growth relations'))
 }
 const subset=g=>d.sites.filter(t=>t.group===g)
 const names=t=>t.name+(t.hold?' · held':'')
 const tabs={
  kcira:['Kçira',d.kcira,t=>sites.get(t.key).name,kcira],
  history:['Old mines',subset('Old mines'),names,place,'DRM-23'],
  permits:['Permit areas',subset('Permits'),names,place,'DRP-138'],
  register:['Printed register',d.register,t=>t.permit+' · '+t.locality,ledger,'R194'],
  deposits:['Resource grid',subset('Deposits'),names,place,'DRD-494'],
  quarries:['Lebanon',subset('Quarries'),names,place,'DRQ-2','districts'],
  field:['Stations',subset('Field'),names,place,'DRF-FR','stations'],
  zones:['VKM areas',d.zones,t=>t.label,t=>head(t.label)+warn('Published administrative area. This record cannot establish current conditions.')+p(link(d.urls[t.file],'ASIG · KML'))+context(t)],
  yearbook:['Yearbook',d.yearbook,names,years],
  samples:['Calcite',d.samples,t=>t.stage,sample,'FR3.1'],
  populations:['Inclusion waters',d.populations.map(t=>({...t,title:t.key,key:t.key.replaceAll(' ','-')})),t=>t.title+' · '+t.n,pop,'Frashtan-late'],
  epma:['Solid assays',d.epma,t=>t.area,solid,'P15-23'],
  growth:['Sequence',d.growth,t=>t.area+' · '+t.earlier,t=>head(t.area)+p(esc(t.earlier+' → '+t.later))+warn(t.limit)+p(esc(t.locator)+' · '+pdf(t.file,t.page))]
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,rows,desc,fn,start,csv]=tabs[tab],chosen=rows.find(t=>t.key===id)||rows.find(t=>t.key===start)||rows[0]
 $('shBody').innerHTML='<section id="drinPanel" style="overflow-wrap:anywhere"><h3>Albania & Lebanon · From boundary to sample</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  p('<a href="#drin">Explore 1,514 references on Earth ↗</a> · 59 withheld. Areas, resource points and stations can coincide. Counting them together would overstate mine coverage.')+
  pick('drinEntry',label,rows.map(t=>[t.key,t.key+' · '+desc(t)]),chosen.key)+'<div id="drinReading"></div>'+
  p(link(repo+'Drin.md','Methods & limits')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('drinEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('drinReading').innerHTML=fn(t)+p(file(csv||(tab==='deposits'?'grid':tab),'Data table')+' · <a href="#registers/drin/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
