function craieView(focus,{go,repo,pick,caseEvidence}){
 const [tab,arg]=focus?focus.split('/'):['sands']
 const u=craieData.urls,cache={}
 function data(k){
  const [fields,values]=craieData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"sands":"Groix sands","lists":"Two patterns","cases":"All 54","galleries":"Gallery lines","inside":"Outlines","borders":"Borders","departments":"Coverage","growth":"Textures","fluids":"Chloride","contrasts":"Compare","assays":"Water","isotopes":"Hosts","field":"Which quarry?"}
 const jump=(k,l,on=false)=>go('craie/'+k,l,on)
 const csv=(k,l)=>link(repo+'Craie-'+k+'.csv',l)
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
 const km=x=>(+x/1000).toFixed(2)+' km'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="craiePanel"><h3>France · What moved the minerals?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('crPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="crRead"></div>'+p(link(repo+'Craie.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('crPick')
  const paint=()=>$('crRead').innerHTML=render(rows[sel.selectedIndex])+p(link('#registers/craie/'+tab+'/'+sel.value,'Direct link'))
  sel.onchange=paint
  paint()
 }
 const rat=t=>t==='trace'?'Trace':t==='blank'?'Blank cell':t+'%'
 const site=k=>data('decisions').find(t=>t.site===k)
 const ref=k=>data('fluids').find(t=>t.id===k)
 const rName=t=>t.id+' · '+t.sample+' · '+t.host
 const chemistry=()=>p(pdf('bl',195,'Blaise · Tables V-1 to V-3')+' · '+pdf('bl',193,'Methods')+' · '+pdf('bl',198,'Limits'))
 if(tab==='sands'){
  show(p('The two bands in Brittany share nine positive lists. All nine describe alluvials. On Groix, none of twelve catalogue lists names staurolite, yet a beach survey found it in 34 of 38 samples.'),
    'Groix · 12 selected samples in Table 5',data('sands'),'station',r=>'Station '+r.station+' · Staurolite · '+rat(r.staurolite),'1',r=>{
     const cell=(x,y,v,c)=>v==='blank'?dot(x,y,muted,1.4):v==='trace'?'<circle cx="'+x+'" cy="'+y+'" r="3.5" fill="none" stroke="'+c+'"/>':dot(x,y,c,Math.sqrt(+v)*2+2)
     return svg('Selected heavy sands. Staurolite in ten columns and kyanite in nine.',122,
     txt(8,22,'Station')+txt(8,54,'Staurolite',mint)+txt(8,81,'Kyanite',amber)+data('sands').map((t,i)=>{
      const x=91+i*21
      return (r===t?'<rect x="'+(x-10)+'" width="20" y="5" height="86" fill="#1b4359" rx="5"/>':'')+txt(x-6,22,t.station)+cell(x,50,t.staurolite,mint)+cell(x,77,t.kyanite,amber)
     }).join('')+txt(9,111,'● quantified     ○ trace     · blank',muted))+
     title('Station '+r.station+' · '+r.heavy_sand+'% heavy minerals by weight of raw sand')+
     table([['Of heavy fraction','By weight'],...['staurolite','kyanite','epidote','rutile','garnet','magnetite','ilmenite'].map(k=>[k,rat(r[k])])])+
     (r.station==='1'?p('Figure 25 places stations 1 and 2 at Poulziorec. The catalogue names that place too. Its list includes epidote and rutile. Here kyanite occurs in trace amounts.')+jump('lists/294777','Check Poulziorec'):p('Column '+r.column+' of 12 · H. Chevance analyses'))+
     warn('A dash means trace. A blank carries no number. Eight columns report both minerals, every kyanite entry at trace level. The station numbers cannot identify a catalogue specimen.')+
     p(pdf('groix',77,'Station map')+' · '+pdf('groix',78,'Table 5')+' · '+pdf('groix',81,'38 samples')+' · '+pdf('groix',82,'Transport interpretation')+' · '+csv('sands','Cells'))+jump('lists','Compare all 23 lists')
    })
 }else if(tab==='lists'){
  show(p('L38 and L39 reuse the same 23 lists. Staurolite and kyanite appear together at seven beaches and two creeks. Holding the alluvial label fixed leaves no reporting contrast.'),
   'List · original MED row',data('lists'),'med',r=>r.med+' · '+r.name.split(',')[0],'191504',r=>{
    const a=data('quarries').filter(t=>t.key===r.med)
    return title(r.name)+table([['Row · position',r.row+' · '+r.position],['Setting by name',r.setting],['L38 · staurolite',r.staurolite],['L39 · kyanite',r.kyanite],['Strict comparison',r.strict.split('|').join(', ')],['Closest new record',km(r.metres)]])+
     p('Distance to the three Ploemeur quarry edges')+table(a.map(t=>[t.name,t.edge_m+' m '+(+t.inside?'inside':'outside')]))+
     (r.med==='191504'?p('A regulatory point lies 19.63 m inside the same Kergantic outline. The mineral list supplies no face or sample date.')+globe('IGN-87159664')+globe('ICPE-0005503176'):'')+
     (r.med==='294777'?jump('sands/1','Poulziorec · Station 1'):'')+
     warn('A shared setting can reflect transport and sorting. Unlisted minerals may be present. No texture orders these two targets.')+
     p(csv('lists','Lists')+' · '+csv('quarries','75 polygon tests')+' · '+link(repo+'Overprint-records.csv','Original rows'))
   })
 }else if(tab==='cases'){
  show(p('No member of the 54 patterns lies within 5 km of a newly mapped underground quarry. This checks a single French inventory.'),'Pattern',data('cases'),'candidate',t=>t.candidate+' · '+t.mineral+' · '+caseEvidence(t.candidate).place,'L38',t=>{
   const c=caseEvidence(t.candidate)
   return title(c.place+' · '+c.n+' of '+c.total+' positions')+
   p('<a href="#mineral-layers/overprint/'+t.candidate+'">Open '+t.candidate+' in Mineral Layers ↗</a>')+
   table([['Shape',c.shape+' · '+c.span+' × '+c.width+' km'],['Pairs within 5 km','Different coordinates'],['Similar mapped lists',c.similar],['Identical mapped lists',c.strict],['Original fields',c.original]])+
   (c.shared.length?p('Same reporting positions')+c.shared.map(k=>jump('cases/'+k,k)).join(''):'')+
   p(esc(c.reading))+title('Next field test')+p(esc(c.ask))+
   warn('Each rule is evaluated separately. A pair contrasts a report with an omission. No pair establishes a time sequence.')+
   title('French underground quarry check')+table([['Positions',t.positions],['Closest position',t.closest],['Nearest point',km(t.metres)],['Within 1 / 5 km',t.km1+' / '+t.km5]])+
   t.nearest.split('|').map(globe).join('')+p(csv('cases','54 checks')+' · '+csv('positions','1,896 positions'))+jump('lists','Why the Brittany bands agree')
  })
 }else if(tab==='galleries'){
  const pts=data('decisions').filter(t=>t.material==='Lead | Barite')
  show(p('Ten records share a lead and barite name at Montdardier. One line runs close to a reported vein direction. Split at the largest connecting gap and the directions change.'),
   'Lambert II extended · grid north',data('angles'),'id',t=>t.id+' · '+(+t.deg).toFixed(1)+'° · '+t.n+' points','all',r=>{
    const x=a=>20+(a-701390)*.4,y=a=>25+(1882440-a)*.4
    const axis=(t,c)=>line(x(t.x0),y(t.y0),x(t.x1),y(t.y1),c)
    const a=data('angles')
    return svg('Quarry points with selected grid axis and two local axes',236,
     axis(a[2],blue)+axis(a[3],blue)+axis(r,amber)+pts.map(t=>{
      const h=x(t.east2),v=y(t.north2)
      return '<circle cx="'+h+'" cy="'+v+'" r="10" fill="#6ae8cc21"/>'+dot(h,v,r.members.split('|').includes(t.key.slice(-4))?mint:muted,3.5)
     }).join('')+txt(18,109,'100 m')+line(18,117,58,117,muted)+txt(18,155,'N ↑')+txt(18,221,'Selected',amber)+txt(93,221,'Local fits',blue)+txt(184,221,'25 m radii',mint))+
     table([['Direction',r.deg+'°'],['Along axis',r.span_m+' m'],['Across axis',r.width_m+' m'],['Narrowest strip',r.min_width_m+' m'],['Split at',r.bridge_m+' m']])+
     p('The full set needs a strip at least 206 m wide. Even 25 m on each side falls short. Local axes are 89.9° and 145.8°.')+
     warn('The BRGM notice gives N110°E for a local occurrence. The north reference and identity of the openings remain open. Grid 110° is a comparison only.')+
     p(link('https://boutique.brgm.fr/sites/default/files/media/documents/GEO050K_CART_0936_NOTICE.pdf#page=39','Sheet 936 · 8.4012')+' · '+csv('angles','Fits & omissions'))+
     pts.filter(t=>r.members.includes(t.key.slice(-4))).map(t=>globe(t.site)).join('')
   })
 }else if(tab==='inside'){
  show(p('80 new points fall inside 54 existing outlines. The location margin exceeds the stated accuracy at 45. A nearby underground opening and surface excavation can belong to different operations.'),
   'BRGM point · IGN or Grand Est outline',data('inside'),'site',t=>t.site+' · '+t.outline,'',r=>
     table([['Point',r.lon+', '+r.lat],['Inside edge',r.edge_m+' m'],['Reported accuracy',+r.precision?r.precision+' m':'Unknown'],['Records here',r.same_xy]])+
     globe(r.site)+globe(r.outline)+warn('The margin uses the point accuracy alone. Outline uncertainty and working depth remain open.')+p(csv('inside','All intersections')))
 }else if(tab==='borders'){
  show(p('50 BRGM records pass the detailed French commune check where the smaller world map gives another answer. Original coordinates remain in place.'),
   'Quarry · commune',data('borders'),'site',t=>t.name+' · '+t.site,'FQC-PAC0000446DI',r=>{
    const t=site(r.site)
    return table([['Simplified map',r.map||'No match'],['Commune',r.commune+' · '+r.name],['Inside by',r.distance_to_edge_m+' m'],['Reported accuracy',+r.precision?r.precision+' m':'Unknown'],['Department file',t.dep+' · record '+t.row]])+
     (r.map==='MC'?p('Two La Turbie records are 1.41 m apart in the published metre grid. Both plot on AB440 in 2023 and 2026. Both accuracy estimates extend past that parcel. Identity remains open.')+p(csv('turbie','Two cadastral editions')):'')+
     globe(r.site)+jump('departments/'+t.dep,'Survey')+p(csv('borders','Border checks'))
   })
 }else if(tab==='departments'){
  show(p('BRGM · Géorisques. From 91 files, 30,910 public underground quarry records map to 29,986 positions. We held 5,621 for location review and excluded 185 restricted entries.'),
   'Department · survey availability',data('departments'),'dep',t=>t.dep+' · '+t.name,'30',t=>
    title(t.name+' · '+t.state)+(t.state==='Downloaded'?table([['Cavity records',t.rows],['Quarry class',t.quarries],['Restricted',t.private],['Public',t.public],['Mapped',t.mapped],['Location review',t.held],['With material',t.materials],['Latest public quarry update',t.updated]])+p(link(t.link,'Department download')):'')+
    warn('Multiple records can describe one working. Zero precision leaves accuracy unspecified. A gap in this survey cannot establish a lack of quarries.')+
    p(link(u['inv.html'],'Géorisques')+' · '+csv('departments','Coverage')+' · '+csv('decisions','All public decisions')))
 }else if(tab==='growth'){
  show(p('Eastern Paris Basin · A later calcite fracture cuts both celestite and chalcedony in one sample. Other sections preserve the opposite order for early calcite.'),
   'Blaise · Figure V-2',data('growth'),'id',r=>r.site+' · '+r.earlier+' → '+r.later,'9',r=>
    title(r.earlier+' → '+r.later)+p(esc(r.evidence))+p(pdf('bl',197,'Figure '+r.figure)+' · '+pdf('bl',r.caption,'Caption')+' · '+pdf('bl',196,'Order in text')+' · '+csv('growth','10 observations'))+
    (r.site==='EST205'?p(pdf('bl',200,'Silica interpretation')):jump('fluids/'+({'PAX 324 m':'R14','PAX 380 m':'R16','EST413 376 m':'R15'})[r.site],'Same depth · Raman'))+
    warn('Depth links lead to a host and interval. The analysis may come from a different crystal.'))
 }else if(tab==='fluids'){
  show(p('Raman estimates of inclusion chloride in mmol/L. Sixteen numeric cells carry counts totaling 109. The Fe-calcite cell is unknown.'),
   'Range · reported host',data('fluids'),'id',rName,'R15',r=>
    title(r.sample+' · '+r.host)+table([['Table / row',r.locator],['Setting',r.texture],['Unit as printed',r.unit],['Chloride · mmol/L',r.n?r.low+' – '+r.high:r.Cl_mmol_L],['Count in brackets',r.n],['Table rows in group',r.rows]])+
    p('Raman water band · reported accuracy 10%. Mostly tiny single-phase inclusions. Standard heating gave no trapping temperatures here.')+
    warn('Zero is printed as reported. Repeated cells contribute one range. The origin of some inclusions is unresolved.')+
    (r.id==='R17'?warn('Table V-2 says Bajocian. The prose on PDF 198 says Bathonian.'):'')+
    (r.id==='R14'?warn('Table V-2 says Middle Oxfordian. V-3 carries forward Lower Oxfordian.'):'')+
    (r.id==='R16'?warn('Compaction crack here, vug in V-3. The matching depth cannot reconcile the settings.'):'')+
    data('assays').filter(t=>t.group===r.id).map(t=>jump('assays/'+t.id,t.locator)).join('')+
    (r.id==='R13'?jump('field','Locate SOM2'):['R14','R15','R16'].includes(r.id)?jump('growth/'+({R14:1,R15:9,R16:8})[r.id],'Section at depth'):'')+
    chemistry()+p(csv('fluids','Reported groups')))
 }else if(tab==='contrasts'){
  show(p('Half of the 120 range pairs remain separate after widening each endpoint by 10%. Only one pair has both hosts at the same borehole depth.'),
   'Raman chloride · mmol/L',data('contrasts'),'id',r=>r.a+' / '+r.b+' · '+(+r.gap_mmol_L>0?'apart':'overlap'),'75',r=>{
    const a=ref(r.a),b=ref(r.b),x=n=>17+n*.071
    return svg('Reported ranges, with lighter extensions at ten percent',142,
     [a,b].map((t,i)=>{
      const y=38+52*i,c=i?amber:mint
      return txt(17,y-16,rName(t),c)+line(x(t.low*.9),y,x(t.high*1.1),y,muted,2)+line(x(t.low),y,x(t.high),y,c,6)+dot(x(t.low),y,c)+dot(x(t.high),y,c)
     }).join('')+line(17,111,x(4200),111,muted,1)+[0,1000,2000,3000,4000].map(n=>txt(x(n)-6,129,String(n))).join(''))+
     table([[r.a+' · mmol/L',a.low+' – '+a.high],[r.b+' · mmol/L',b.low+' – '+b.high],['Signed gap',r.gap_mmol_L],['After widening',r.expanded_gap]])+
     p('Positive means separated. Negative means shared interval. Thin extensions illustrate sensitivity to the stated accuracy. No confidence level is implied.')+
     (r.id==='75'?warn('The two EST433 ranges overlap. Neither the extremes nor the shared depth establish a single fluid or a sequence.'):r.id==='71'?warn('Same host and listed unit, different sites. The 409 mmol/L remaining gap cannot date a change.'):warn('Different sample references. The table cannot order these fluids.'))+
     jump('fluids/'+r.a,r.a)+jump('fluids/'+r.b,r.b)+jump('contrasts/71','Compare Sommerécourt')+jump('contrasts/75','Same depth')+p(csv('contrasts','All comparisons'))
    })
 }else if(tab==='assays'){
  show(p('Calcite δD measures bulk water released under vacuum. Mineral oxygen and calculated water oxygen are separate columns.'),
   'Printed row · V-1 or V-2',data('assays'),'id',r=>r.locator+' · '+r.sample,'V-1-23',r=>
    title(r.sample+' · '+r.host)+table([['Chloride cell',r.Cl_cell],['Raman group',r.group],...(r.mg?[['Mass · mg',r.mg],['Water · µmol',r.umol],['Water δD · ‰',r.dD],['Solid δ¹⁸O · ‰',r.O18_solid],['Water δ¹⁸O at 35 °C · ‰',r.O18_water35]]:[])])+
    warn('SMOW scale. The table marks repeated and duplicate entries with id. and dup. The authors excluded first extractions for memory effects. Row suffixes alone cannot identify those runs.')+
    jump('fluids/'+r.group,'Chloride context')+chemistry()+p(csv('assays','All 28 rows')))
 }else if(tab==='isotopes'){
  show(p('V-3 · Isotopic measurements on solids. Parent water oxygen is calculated at an assumed 35 °C.'),
   'Host and mineral',data('isotopes'),'id',r=>r.locator+' · '+r.hole+' '+r.depth+' · '+r.host,'I5',r=>
    table([['Stratigraphy',r.unit],['Setting',r.texture],['δ¹³C as labelled',r.d13C],['Solid δ¹⁸O · ‰',r.O18_solid],['Water δ¹⁸O · ‰',r.O18_water35],['⁸⁷Sr/⁸⁶Sr',r.Sr87_86],['Repeated fields',r.inherited.split('|').join(', ')]])+
    warn('Slashes are preserved as missing. Values carried down from id. remain provisional. V-2 differs at PAX 324 m on unit and 380 m on setting.')+chemistry()+p(csv('isotopes','All nine rows')))
 }else if(tab==='field'){
  show(p('Sommerécourt · The thesis describes a quarry near the Vittel fault. Which working supplied the SOM2 calcite?'),
   'Four positions · two cadastral editions',data('field'),'id',r=>r.year+' · '+r.key,'ORAGE-2026',r=>{
    const plan=craieData.plan,x=e=>9+(e-895780)*.17,y=n=>18+(6795790-n)*.17
    const ring=(a,c)=>'<polygon points="'+a.map(([e,n])=>x(e)+','+y(n)).join(' ')+'" fill="'+c+'" fill-opacity=".08" stroke="'+c+'" stroke-width="1.3"/>'
    const labels={'FGE-0005702937':'DREAL',ORAGE:'Cover',Guide:'Grid?',ICPE:'ICPE'}
    return svg('2026 whole parcels, DREAL polygon, rounding boxes and four positions',211,
     Object.values(plan.parcels).map(v=>ring(v,blue)).join('')+ring(plan.dreal,mint)+ring(plan.rounding,amber)+ring(plan.grid,amber)+
     data('field').filter(t=>t.year==='2026').map(t=>dot(x(t.east),y(t.north),t.key===r.key?amber:'#fff',t.key===r.key?5:3)+txt(x(t.east)-18,y(t.north)+(t.key==='Guide'?-14:22),labels[t.key])).join('')+
     txt(184,38,'N ↑     250 m')+line(225,47,267.5,47,muted)+txt(16,193,'Whole parcels',blue)+txt(121,193,'DREAL',mint)+txt(192,193,'Guide rounding',amber))+
     p('Map uses 2026 geometry. Both editions give the same four parcel assignments.')+
     table([['Parcel',r.parcel],['To DREAL area',r.dreal_m+' m'],['To full parcels',r.full_m+' m'],['To DREAL edge',r.dreal_edge_m+' m'],...(r.box_dreal_pct?[['Rounding box inside DREAL',r.box_dreal_pct+'%']]:[]),['DREAL within lots',r.percent_inside+'%'],...data('orders').map(t=>[t.date,t.authorized_m2+' m² · max '+t.maximum_t_y+' t/y'])])+
     p('The ORAGE cover point falls outside all eight lots. Page 2 prints a second pair. Reading it as Lambert Nord kilometres puts the centre 478 m away on C609, inside the mapped quarry.')+
     warn('The original grid is unconfirmed. Its rounding box straddles the quarry edge. The orders authorize only parts of some lots in 2021. The SOM2 location remains open.')+
     jump('field/Guide-2026','Check the grid hypothesis')+jump('field/ORAGE-2026','Compare the cover')+p(pdf('orage',2,'Original pair')+' · '+csv('field','Distances'))+
     p(pdf('orage',1,'Field guide')+' · '+link(u['se.html'],'Facility')+' · '+pdf('se',4,'2007')+' · '+pdf('se21',3,'2021')+' · '+pdf('se21',8,'Annex')+' · '+pdf('bl',191,'Sampling')+' · '+csv('parcels','Parcels'))+
     globe('FGE-0005702937')+jump('fluids/R13','SOM2 chemistry')
    })
 }
}
