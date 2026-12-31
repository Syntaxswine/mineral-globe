function sudView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['fits']
 const arg=route
 const u=sudData.urls,cache={}
 function data(k){
  const [fields,values]=sudData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"fits":"Sudbury bands","stress":"54 gap tests","names":"Four mines","symbols":"1983 sheets","register":"Workings","pairs":"27 pooled pairs","growth":"Textures","groups":"Trapped fluids","quarries":"Italy","overlaps":"Shared ground","contacts":"Lombardy","tuscany":"Tuscany","themes":"Water layers","lakes":"Water overlap"}
 const jump=(k,l,on=false)=>go('sud/'+k,l,on)
 const csv=(k,l)=>link(repo+'Sud-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff',muted='#93aabd'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>50
  const search=searchable?'<label class="sdFind">Find a record<input id="sdQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="sdCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="sudPanel"><h3>Sudbury & Italian quarries</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('sdPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="sdRead"></div>'+p(link(repo+'Sud.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('sdPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('sdQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape','other'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('sdCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('sdPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('sdPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('sdRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('sdRead'),permalink=s=>p(link('#registers/sud/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const indexes=new Map()
 function related(k,f,v){
  const h=k+'_'+f
  if(!indexes.has(h)){
   const by=new Map()
   for(const t of data(k)){
    if(!by.has(t[f]))by.set(t[f],[])
    by.get(t[f]).push(t)
   }
   indexes.set(h,by)
  }
  return indexes.get(h).get(v)||[]
 }
 const jumpTo=(k,f,v,label)=>related(k,f,v).map(x=>jump(k+'/'+x.key,label(x))).join(' ')
 const source=(r,label='Open source')=>link(u[r.file]+(r.page?'#page='+r.page:''),label+(r.page?' · p. '+r.page:''))
 const pos=t=>t.lat+'°, '+t.lon+'°'
 const where=t=>t.site?p(globe(t.site)):warn('Off globe · '+t.hold)
 const browse=(intro,label,name,def,render)=>show(intro,label,data(tab),'key',name,def,t=>render(t)+details(t,tab))
 const get=(k,id)=>related(k,'key',id)[0]
 const modeName=t=>{
  const m=t.mode
  if(m==='asMapped')return 'As mapped'
  if(m==='eligible')return 'Remove shared eligible points'
  if(m==='all')return 'Remove all shared points'
  return (m.startsWith('control-')?'Only drop ':m.startsWith('joint-')?'Drop '+m.split('-')[2]+' and ':m.startsWith('one-')?'Shared + ':'Drop shared ')+t.drop+' · '+t.name
 }
 if(tab==='stress')browse(p('Which patterns depend on a single locality? All 54 survive removing shared points. After that, dropping one more position opens a gap in two cases.')+
   p(jump('stress/L45-joint-62861-63090','Binghi')+' '+jump('stress/L36-one-138354','Black Hills')),
   'Candidate and positions withheld',t=>t.area+' · '+t.result+' · '+modeName(t),'L45-joint-62861-63090',t=>{
   const start=t.area+'-',runs=related('stress','area',t.area)
   const spots=t.stations.split('|').map(s=>+s.split('@')[1])
   const x=km=>18+304*km/t.span,i=+t.gap_index,col=t.result==='gap'?amber:mint
   const cut=x(spots[i]),end=x(spots[i+1])
   const diagram=svg('Positions projected along the fitted axis. Largest gap and matching allowed length on the same scale.',132,
    txt(16,19,'Largest gap · '+t.gap+' km',col)+line(18,43,322,43,'#637b8c')+line(cut,43,end,43,col,5)+
    spots.map(k=>dot(x(k),43,'#ecf6fa',3.6)).join('')+txt(15,65,'0',muted)+txt(254,65,t.span+' km',muted)+
    txt(16,95,'Gap limit · '+t.limit+' km',blue)+line(18,112,x(t.limit),112,blue,4))
   const one=t.mode.startsWith('one-'),joint=t.mode.startsWith('joint-')
   const note=t.mode==='asMapped'?'Original positive positions, counted once each.':
    t.mode==='all'||one?'Flag every coordinate with multiple records in this window, even if one record is held.'+(one?' Then drop the indicated extra point.':''):
    t.mode==='eligible'?'Flag positions shared by multiple eligible rows. Held rows have no vote.':
    joint?'Test Empress Shaft together with just one shared position. Other points stay in.':'Remove only the named position, including all listed rows there.'
   const compare=(k,l)=>jump('stress/'+start+k,l)
   const pins=runs.filter(a=>a.mode.startsWith('one-')&&a.result==='gap')
   const singles=runs.filter(a=>a.mode.startsWith('one-'))
   return title(t.area+' · '+t.region+' · '+t.focus)+p(esc(modeName(t)))+p(note)+diagram+
    (t.result==='gap'?warn('The largest gap exceeds the limit. The remaining positions no longer form a continuous band by this test.'):p('Retained · '+esc(t.result)))+
    table([['Positions retained',t.retained],['Positive positions removed',t.lost.split('|').join(' · ')||'None'],['Removed listed IDs',t.lost?t.lost.split('|').map(id=>get('stress',start+'control-'+id).code.split('|').join(' · ')).join(' · '):'None'],['Largest gap between IDs',t.from+' and '+t.to],['Width / span',t.ratio],['Strict edges left',t.raw_edges]])+
    p('Distances run along the newly fitted axis. The allowable gap is the smaller of 44% of span and 72% of the search radius. This test concerns spacing alone.')+
    p(compare('asMapped','Original')+' '+compare('eligible','Eligible shares')+' '+compare('all','All shares'))+
    (one||joint?p(compare('control-'+t.drop,'Omit '+t.drop+' alone')):'')+
    (t.area==='L45'?p(compare('omit-63090','Pine–Burtons alone')+' '+compare('control-62861','Empress alone')+' '+compare('joint-62861-63090','Both')+' '+compare('joint-62861-62856','Empress + Tunnel')):'')+
    p('After removing all shared positions, '+pins.length+' of '+singles.length+' single omissions break the fit here. '+pins.map(r=>compare(r.mode,r.name)).join(' '))+
    p('<a href="#mineral-layers/overprint/'+t.area+'">Open original candidate</a> · '+go('pine/areas/'+t.area,'Check pooling')+' · '+link(repo+'Overprint-records.csv','Position IDs and names'))+
    warn('A gap in catalogue support can arise from missing observations. It does not establish a break in the rock or a later event.')
 })
 const ref=k=>get('names',k)
 const mine=k=>jump('names/'+k,ref(k).name)
 const rowlinks=(k,f,x,fn)=>jumpTo(k,f,x,fn)
 const book=(k,l)=>link(u[k+'.html'],l)
 const sym=t=>pdf(t.sheet==='W'?'p2602':'p2603',t.sheet==='W'?3:2,t.sheet==='W'?'P.2602 west':'P.2603 east')
 const trail=t=>p(mine(t.mine)+' · '+book(t.mine,ref(t.mine).record)+' · '+csv('raw','Original lines'))
 const colors={b:amber,c:blue,f:mint}
 if(tab==='fits')browse(p('Sudbury · 54 candidates, one close look. Do the two bands survive when four mine labels stop sharing a point? Change the location assumptions below.'),'Replay a fixed 15 km window',t=>t.area+' · '+t.focus+' · '+t.label,'L14-cards',t=>{
  const base=get('fits',t.area+'-base'),runs=related('paths','run',t.key),old=related('paths','run',base.key)
  const xy=a=>[170+6*a.x,114-6*a.y]
  const marks=runs.map(a=>{
   const b=old.find(p=>p.code===a.code),col=colors[a.location[0]]||colors[get('symbols',a.location)?.mine]||muted
   return a.location==='MED'?dot(...xy(a),muted):line(...xy(b),...xy(a),col,1)+dot(...xy(a),col,5)
  }).join('')
  const u=Math.sin(t.bearing*Math.PI/180),v=-Math.cos(t.bearing*Math.PI/180)
  // Use the same unique positions and bearing as the fit. The window centre
  // stays fixed while the centroid and measured limits move with the data.
  const points=[...new Map(runs.filter(a=>a.inside==='yes').map(a=>[a.x+','+a.y,xy(a)])).values()]
  const avg=i=>points.reduce((s,p)=>s+p[i],0)/points.length
  const cx=avg(0),cy=avg(1),at=(s,w=0)=>[cx+s*u-w*v,cy+s*v+w*u]
  const range=(x,y)=>{
   const p=points.map(([a,b])=>(a-cx)*x+(b-cy)*y)
   return [Math.min(...p),Math.max(...p)]
  }
  const [lo,hi]=range(u,v),[left,right]=range(-v,u)
  const bounds=[at(lo,left),at(hi,left),at(hi,right),at(lo,right)]
  const band='<polygon points="'+bounds.map(p=>p.join(',')).join(' ')+'" fill="#73badb" fill-opacity=".1" stroke="#669bb7" stroke-width="1"/>'+
   line(...at(lo),...at(hi),'#85bcd4',1)
  const plot=svg('Sudbury. Comparison of listed positions within a 15 kilometre circle. North is up.',220,
   '<circle cx="170" cy="114" r="90" fill="#0d2332" stroke="#617989"/>'+txt(166,16,'N')+
   band+marks+
   txt(6,16,'15 km',muted)+line(8,190,38,190,muted)+txt(8,208,'5 km',muted)+txt(255,208,t.bearing+'°'))
  const swatch=(c,s)=>'<span style="color:'+c+'">'+s+'</span>'
  return title(t.focus+' · '+t.result)+plot+p('The box spans the fitted points. Grey points stay fixed. '+swatch(amber,'Blezard')+', '+swatch(blue,'Creighton')+' and '+swatch(mint,'Frood')+' move from the shared point when selected. Positions beyond the ring drop out of the fit.')+
   table([['Listed / positions',t.positive+' / '+t.n],['Span × width',t.span+' × '+t.width+' km'],['Bearing',t.bearing+'° vs '+base.bearing+'° originally'],['Excluded by radius',t.outside],['Withheld IDs',t.skip],...runs.filter(p=>p.location!=='MED').map(a=>[a.code,a.location+' · '+a.km+' km'])])+
   p(['base','omit','cards'].map((s,i)=>jump('fits/'+t.area+'-'+s,['Original','Drop point','Ontario'][i])).join(' ')+
    ' '+jump('fits/'+(t.area==='L14'?'L15':'L14')+t.key.slice(3),'Other mineral'))+
   warn('The same 16 positive records support both bands. All 58 runs retain a band. This is one spatial pattern counted twice. It cannot establish which mineral grew first.')+
   p(jump('pairs','What pooling adds')+' · '+jump('names/g','Why hold Gertrude?')+' · '+jump('symbols/W47-4','Historical positions'))+
   p('<a href="#mineral-layers/overprint/'+t.area+'">View candidate on globe</a> · '+csv('paths','All tested points'))
 })
 if(tab==='names')browse(p('The export places four names at 46.5° N, 80.966667° W. Ontario gives separate references for the mines. These are alternatives for testing. Original positions remain intact.'),'Ontario reference',t=>t.name+' · '+t.record,'g',t=>{
  const a=get('raw',t.code)
  return title(t.name+' · '+t.area)+p(esc(t.note))+
   table([['Catalogue',t.code+' · '+a.evidence+' · line '+a.line],['MDI reference',pos(t)],['UTM 17 · NAD83',t.east+' E · '+t.north+' N'],['From shared point',t.distance+' m'],['Pentlandite rank',t.pentlandite||'Unlisted'],['Pyrrhotite rank',t.pyrrhotite],['Card revised',t.modified]])+
   p('Ranks are the numbers in the economic mineral rows. They give no growth order. A missing entry leaves occurrence open.')+
   (t.key==='g'?warn('The exported list is held out of both fits. The MDI card lists pyrrhotite. That separate evidence does not change the input list.'):'' )+
   p(rowlinks('symbols','mine',t.key,s=>s.key)+' '+rowlinks('register','mine',t.key,s=>s.name+' '+s.key))+
   p(book(t.key,t.record)+' · '+link(a.link,'Locality '+t.code)+' · '+csv('raw','Row checks'))+
   p(pdf('1900',105,'1899 inspection · p. 99')+' · '+pdf('arm',2,'District map')+' · '+jump('fits/L14-cards','Replay'))
 })
 if(tab==='symbols')browse(p('Seven symbols read from the 1983 survey sheets. Four graticule crosses fit each sheet. Three additional crosses miss by 16–25 m. Map generalization and datum uncertainty remain.'),'Sheet and property',t=>t.key+' · '+ref(t.mine).name,'W47-4',t=>{
  const tests=related('grid','sheet',t.sheet).filter(t=>t.role==='Held out')
  return title(ref(t.mine).name+' · '+t.key)+trail(t)+
   table([['PDF pixel',t.pixel_x+', '+t.pixel_y+' at long edge 6,784 px'],['Approximate',pos(t)],['MDI offset',t.mdi_m+' m'],['Nearest tested feature',t.nearest+' · '+t.gap_m+' m'],['Check crosses',tests.map(i=>i.residual_m+' m').join(', ')]])+
   warn(({g:'Closer to the western workings than to the open pit. Two feature rows share the western point. A shaft number remains unresolved.',
    c:'The distant test pits share a name. No specific shaft is identified here.',b:'The shaft references and the map symbol are hundreds of metres apart.',
    f:'The group label covers Frood and Stobie. Linework obscures the second number. Keep both alternatives.'})[t.mine])+
   p(sym(t)+' · '+csv('grid','Control points')+' · '+csv('distances','All offsets'))+
   p(rowlinks('register','mine',t.mine,r=>r.key+' · '+r.name))
 })
 if(tab==='register')browse(p('Ontario AMIS records. The header and individual features can have different coordinates. Some features share a reference point.'),'Feature list',r=>r.key+' · '+r.name,'05268',t=>
  title(t.name)+trail(t)+p(esc(t.note))+
  table([['Header to MDI',t.distance+' m'],['Revised',t.modified],...related('features','record',t.key).map(r=>[r.row+' · '+r.kind,r.east+' E · '+r.north+' N · '+r.mdi_m+' m'])])+
  p('UTM zone 17 · distances to the MDI reference. These records document historical features and provide no indication of safe access.')+
  p(book('a'+t.key,'AMIS '+t.key)+' · '+csv('features','Feature rows')+(t.site?' · '+globe(t.site):''))+
  p(rowlinks('symbols','mine',t.mine,r=>r.key))
 )
 if(tab==='pairs')browse(p('Taking the union at one map point produces 27 extra pairs. Each joins a name from Creighton with one from Frood.'),'Pair visible only after pooling',t=>t.creighton+' + '+t.frood,'1',t=>
  table([['Creighton only vs Frood',t.creighton],['Frood only vs Creighton',t.frood],['Shared input position','75143'],['Single lists supporting this pair here','0']])+
  p(mine('c')+' · '+mine('f')+' · '+go('pine/pools/L14-75143','See the pool'))+
  warn('None of the four Ontario cards lists both names together in its economic mineral rows. This does not establish absence. A shared hand specimen with a documented texture would be stronger evidence.')+
  p(jump('growth/BH11','See a replacement texture elsewhere'))
 )
 const paper=n=>p(link(u.doi,'Péntek et al. 2008')+' · '+pdf('cu',n,'See page '+(1004+Number(n))))
 const limit=warn('North Range comparison only. These samples cannot date either Sudbury band or supply a recipe for the four mines.')
 if(tab==='growth')browse(p('What evidence could establish overprinting? At Broken Hammer and the South zone, textures constrain specific grains. Several descriptions concern the same event.'),'Texture or association',t=>t.key+' · '+t.zone+' · '+t.relation,'BH11',t=>
  title(t.relation)+table([['Context',t.zone],['Observed',t.first],[['Growth context','Intergrowth only'].includes(t.relation)?'Associated':'Later at contact',t.next],['Locator',t.locator]])+
  p(esc(t.note))+paper(t.page)+limit+p(jump('groups/Q1','Inclusion measurements')+' · '+jump('fits','Return to bands'))
 )
 if(tab==='groups')browse(p('Broken Hammer · Table 5. Each row summarizes quartz inclusions. Read mean, range and sample count for each column separately.'),'Setting and trapping stage',t=>t.key+' · '+t.setting+' · '+t.kind,'QB',t=>{
  const cells=related('cells','group',t.key)
  return title(t.origin+' · '+t.kind)+p(esc(t.setting)+' · '+esc(t.host)+' · row '+t.row)+
   table(cells.map(c=>[c.field,c.n?(c.status==='Mean outside range'?'⚠ ':'')+c.mean+' ('+c.low+' to '+c.high+') '+c.unit+' · n='+c.n:'Blank']))+
   (cells.some(c=>c.status==='Mean outside range')?warn('⚠ Mean outside the printed range. Values preserved without sign repair.'):'' )+
   p(esc(t.note))+cells.filter(c=>c.note).map(c=>p(esc(c.field+' · '+c.note))).join('')+
   p('The NaCl and CaCl₂ equivalents use different models. Neither gives a full ion analysis. A final solid may dissolve well after the bubble disappears.')+
   paper(17)+p(pdf('cu',16,'Fig. 10 & text')+' · '+csv('cells','Cell checks')+' · '+jump('growth/BH8','Quartz trails'))+limit
 })
 const subjects={ATT:'Active layer',CES:'Closed layer',LAG:'Reclaimed as lake',FAL:'Extraction in groundwater'}
 const outline=r=>{
  const path=(shape,c)=>'<path fill-rule="evenodd" d="'+shape+'" fill="'+c+'" fill-opacity=".16" stroke="'+c+'" stroke-width="1.6"/>'
  return svg('North up. National footprint in mint. Comparison in amber.',231,path(r.shape,mint)+(r.other?path(r.other,amber):'')+
    (r.dot?dot(...r.dot.split(','),amber,4):'')+line(15,218,115,218,muted)+txt(126,222,r.m100+' m')+txt(312,22,'N'))
 }
 const national=()=>p(link(u.catalog,'Università degli Studi della Tuscia · DEB')+' · CC BY · Derived outlines and locations. '+link(u.istat,'Istat 2026'))
 const regional=()=>p(link(u.lom,'Regione Lombardia · Catasto cave')+' · CC BY 4.0 · Clipped area comparisons')
 const tuscan=()=>p(link(u.pior,'Fonte dei dati: Regione Toscana – “Pietre Ornamentali e marmi (BD_PIOR)”')+' · CC BY 4.0 · Transformed points')
 const qgo=id=>jump('quarries/'+id,id)
 const lom=id=>go('lombardy/'+id,'CAVA '+id)
 const context=id=>{
  const r=get('water',id)
  return table([['Water level class',r.water_m+' m'],['Water body distance',r.distance_m+' m'],['Hydrogeology',r.complex]])
 }
 const caveat=warn('The national classes describe water context. They cannot establish pit depth, current flooding or a hydraulic connection.')
 const pct=x=>+x?x+'%':'<0.00001%'
 const ratio=r=>table([['Shared area',r.area_m2+' m²'],['Of mint',pct(r.national_pct)],['Of amber',pct(r.other_pct)],['Intersection / union',+r.iou?r.iou:'<0.000001']])+(+r.area_m2<1?warn('Under 1 m². Boundary precision could account for this overlap.'):'')
 if(tab==='quarries')browse(p('4,043 Italian quarry records across 20 regions. Search a municipality or ID. Each marker sits in the largest mapped part. The source gives no commodity or individual mine name.'),'National footprint',t=>t.key+' · '+t.comune+' · '+t.region,'ITQ-3483',t=>{
  const a=get('water',t.key),m=related('municipal','quarry',t.key)
  const b=[...related('overlaps','left',t.key),...related('overlaps','right',t.key)]
  const connect=(k,label,fn)=>related(k,'quarry',t.key).length?p(label+' · '+rowlinks(k,'quarry',t.key,fn)):''
  return title(t.gml+' · '+t.comune)+outline(get('plans',t.key))+p('Amber point · '+globe(t.site)+' · '+pos(t))+
   table([['Reported region',t.region],['Marker region',t.istat_region],['Municipality',t.municipality+' · '+t.edge_m+' m from edge'],['Parts',t.parts+' · marker on '+t.largest],['Area',t.derived_m2+' m²'],['Source row','FID '+a.fid+' · '+t.gml]])+
   (t.screen==='Italy'?'':warn(t.screen+'. The finer Istat test places this point inside Italy.'))+
   (t.istat_region===t.region?'':warn('The marker and source region disagree. Even a very small boundary overlap can touch another region. Both labels remain visible.'))+
   (m.length>1?table(m.map(r=>[r.name+' · '+r.region,r.pct+'% · '+r.area_m2+' m²'])):'')+
   connect('lakes','Water evidence',r=>subjects[r.topic]+' '+r.oid)+connect('contacts','Regional plans',r=>r.cava+' · '+r.oid)+
   connect('tuscany','Tuscan symbols',r=>r.symbol)+(b.length?p('Other national footprints · '+b.map(r=>jump('overlaps/'+r.key,r.left===t.key?r.right:r.left)).join(' ')):'')+
   context(t.key)+table([['Runoff',a.runoff_mm+' mm/yr'],['Infiltration',a.infiltration_mm+' mm/yr'],['Slope',a.slope_pct+'%'],['Soil',a.soil]])+caveat+
   p(csv('water','Source fields & hashes')+' · '+csv('parts','All parts')+' · '+csv('municipal','Municipal shares'))+national()
 })
 if(tab==='overlaps')browse(p('92 national pairs share area. Five overlap by at least 95% of their union. Small intersections can also be boundary slivers.'),'Compare the two outlines',r=>r.left+' × '+r.right+' · '+r.iou,'ITQ-360-ITQ-361',r=>
  p('Mint '+qgo(r.left)+' · amber '+qgo(r.right))+outline(r)+ratio(r)+
  warn((r.shared==='1'?'Both markers have the same coordinates. ':'')+'Separate source IDs retained. Similar outlines alone do not identify an operator or an operation.')+national()
 )
 if(tab==='contacts'||tab==='lakes')browse(p(tab==='lakes'?'22 overlaps link 14 national footprints to mapped water features. Compare the actual coverage before interpreting a water class.':'425 intersections link 197 national footprints to 264 CAVA IDs. Layer and status can disagree.'),'National × regional',r=>r.quarry+' · '+subjects[r.topic]+' · '+r.cava+' · '+r.oid,tab==='lakes'?'ITQ-3483-70601':'ITQ-3443-50518',r=>{
  const a=tab==='lakes',x=a?get('themes',r.oid):null
  return title(subjects[r.topic])+p('Mint '+qgo(r.quarry)+' · amber '+lom(r.cava))+outline(r)+ratio(r)+
   table([['Layer / object',r.layer+' / '+r.oid],['Regional status',r.status],['Regional material',r.material]])+
   (a?context(r.quarry)+caveat+p(jump('themes/'+r.oid,'Review theme')+' · '+link(x.url,'Regional row'))+
    p(rowlinks('lakes','quarry',r.quarry,t=>subjects[t.topic]+' '+t.oid)):
    warn('The status and material belong to the regional feature. Shared ground does not transfer either to the national record.'))+
   regional()+national()
 })
 if(tab==='themes')browse(p('Every regional water feature, including misses. Of 17 groundwater extraction polygons, 16 intersect national outlines. Of 31 reclaimed lakes, six intersect.'),'Regional object',t=>t.key+' · '+subjects[t.topic]+' · '+t.cava,'52646',t=>
  title(subjects[t.topic])+table([['Layer / object',t.layer+' / '+t.key],['Regional area',t.area_m2+' m²'],['Overlaps',t.n]])+
  p(lom(t.cava)+' · '+link(t.url,'Source feature'))+
  (+t.n?p(rowlinks('lakes','oid',t.key,r=>r.quarry)):warn('No positive area in common. A different feature under the same CAVA number may still intersect.'))+regional()+national()
 )
 if(tab==='tuscany')browse(p('514 regional symbols fall inside 72 national footprints. The footprints can enclose many smaller workings. Positions held back in the regional review remain off the globe.'),'Regional point',r=>r.symbol+' · '+r.code+' · '+r.quarry,'ITQ-1909-TPQ-1',r=>
  p('Mint '+qgo(r.quarry)+' · amber '+go('pine/tuscany/'+r.symbol,r.symbol))+outline(r)+
  table([['Map code',r.code],['At survey',r.status],['Inside edge',r.m+' m']])+
  (r.site?p(globe(r.site)):warn('Regional point held for review. Geometry alone does not release it.'))+
  p(go('pine/tuscany/'+r.symbol,'Read the survey evidence'))+tuscan()+national()
 )
}
