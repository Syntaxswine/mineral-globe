function pineView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['areas']
 const arg=route
 const u=pineData.urls,cache={}
 function data(k){
  const [fields,values]=pineData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"areas":"54 candidates","pools":"Shared points","hits":"Mineral lists","labels":"Pine Lodes","growth":"Growth evidence","groups":"Fluid populations","quartz":"Pietrapica","datolite":"Datolite","water":"Hydrogen","helium":"Helium","carrara":"Carrara","tuscany":"Quarries","sheets":"70 maps"}
 const jump=(k,l,on=false)=>go('pine/'+k,l,on)
 const csv=(k,l)=>link(repo+'Pine-'+k+'.csv',l)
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
  const search=searchable?'<label class="pnFind">Find a record<input id="pnQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="pnCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="pinePanel"><h3>Pine · Quarry maps & fluids</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('pnPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="pnRead"></div>'+p(link(repo+'Pine.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('pnPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('pnQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('pnCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('pnPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('pnPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('pnRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('pnRead'),permalink=s=>p(link('#registers/pine/'+tab+'/'+sel.value+s,'Direct link'))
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

 const fmt=s=>String(s).replaceAll('|',', ')
 const med=(source,code,label)=>link(source==='MED'?'https://www.mindat.org/loc-'+code+'.html':'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+code,label)
 function pooled(t){
  const members=related('members','pool',t.key),letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
  const rows=members.map((r,i)=>title(letters[i]+' · '+r.name)+p(esc(fmt(r.names)||'No mapped names in this selection'))+p(med(r.source,r.code,r.source+' '+r.code)+' · row '+r.line)).join('')
  const split=t.pairs?t.pairs.split('|'):[]
  function matrix(){
   if(!split.length)return p('Every pair in the pooled list already occurs in at least one eligible record here.')
   const names=[...new Set(split.flatMap(s=>s.split(' + ')))].sort()
   const w=Math.min(25,164/members.length),h=55+names.length*19
   const top=members.map((r,i)=>txt(152+i*w,24,letters[i],mint)).join('')
   const grid=names.map((s,j)=>txt(10,46+19*j,s.slice(0,21))+members.map((r,i)=>dot(156+i*w,42+19*j,r.names.split('|').includes(s)?mint:'#355060',Math.min(4.4,w*.32))).join('')).join('')
   return svg('Rows show minerals involved in extra pairs. Columns are source records. Mint dots indicate listed minerals.',h,txt(10,24,'Mineral',muted)+top+grid)+
    p('Mint means listed. Grey means unlisted in the selected fields. Only names involved in extra pairs appear here.')+
    '<details><summary>'+split.length+' pairs introduced by pooling</summary>'+split.map(s=>p(esc(s))).join('')+'</details>'
  }
  return title(t.area+' · '+t.extra+' extra pairs')+p(esc(pos(t))+' · position '+t.position)+matrix()+rows+
   (t.position==='63090'?p(jump('labels/18813','Check the Pine name')+' '+jump('growth/N4','Read the pit description')):'')+
   p(jump('areas/'+t.area,'Back to '+t.area)+' · '+csv('members','Record lists'))
 }
 if(tab==='areas')browse(p('Could a shared coordinate create a mineral association? In 5 of 54 areas it would. The test combines lists temporarily, leaving the atlas records separate.'),'Area',t=>t.key+' · '+t.focus+' · '+t.extra+' extra pairs','L45',t=>{
  const a=related('pools','area',t.key).sort((a,b)=>+b.extra-+a.extra)
  const x=related('hits','area',t.key)
  return title(t.key+' · '+t.focus)+table([['Records',t.records],['Held out',t.held],['Eligible positions',t.positions],['Shared positions',t.shared],['With extra pairs',t.affected],['Extra pairs across positions',t.extra]])+
   p(a.map(v=>jump('pools/'+v.key,v.position+' · +'+v.extra)).join(' '))+
   (t.key==='L45'?warn('At one position the Pine copper minerals and Burtons epidote appear together only after pooling. Inspect the reports before inferring alteration.')+p('Six of 36 quartz–cassiterite lists include muscovite at five places. Set aside Pine 18813 and five of 35 still include it at those same five places.')+p(jump('labels/18813','Check the Pine position')):'')+
   table([['Pine copper pair',t.pine],['Burtons quartet',t.burtons],['Both in one list',t.both],['Both only after pooling · positions',t.fused]])+
   p('Search lists for malachite + chalcanthite and for magnetite + cassiterite + pyrite + epidote. These are comparison sets, not unique signatures.')+
   p(x.map(r=>jump('hits/'+r.key,r.source+' '+r.code)).join(' '))+
   p('<a href="#mineral-layers/overprint/'+esc(t.key)+'">View candidate on globe</a>'+' · '+link(repo+'Overprint-records.csv','Candidate rows'))
 })
 if(tab==='pools')browse(p('One dot can stand for several records. Inspect which pairs appear only when you combine their lists.'),'Shared position',t=>t.area+' · '+t.position+' · +'+t.extra+' · '+related('members','pool',t.key)[0].name,'L45-63090',pooled)
 if(tab==='hits')browse(p('32 window hits refer to 18 source records. The same record can appear in several areas.'),'List',t=>t.area+' · '+t.name,'L45-MED-18813',t=>
  title(t.name)+p(t.pine?'Both Pine copper minerals listed':'All four Burtons minerals listed')+p(esc(fmt(t.names)))+
  p(med(t.source,t.code,t.source+' '+t.code)+' · row '+t.row)+
  p(jump('areas/'+t.area,t.area)+' '+jumpTo('pools','key',t.area+'-'+t.position,()=> 'Shared position')+' '+jumpTo('labels','key',t.code,()=> 'Compare survey')))
 function plan(){
  const pins=['GS162142','GS162141','GS162140','GS162116','242918','18813','242921','242922']
  const point=t=>[75+(+t.lon-151.593)*23800,40+(-29.1544-t.lat)*27050]
  const locations=pins.map(k=>point(get('labels',k)))
  const [w,a,,,d,e]=locations
  return svg('Binghi locality comparison. The two Pine labels are separated. One coincides with the MED Burtons point.',400,
   line(...w,...a,'#486d85',1)+line(...d,...e,'#c99655',1)+
   locations.map(([x,y],i)=>i<4?dot(x,y,mint,5):'<circle cx="'+x+'" cy="'+y+'" r="6" fill="none" stroke="'+amber+'" stroke-width="2"/>').join('')+
   txt(91,43,'Warrens')+txt(210,172,'Pine survey',mint)+txt(86,198,'Pine 242918',amber)+
   txt(57,302,'Ring Bung')+txt(67,336,'Burtons',mint)+txt(184,358,'Pine 18813',amber)+txt(184,374,'+ Burtons 242920',amber)+
   line(23,52,23,24,muted)+txt(18,17,'N')+line(24,379,85,379,mint)+txt(24,371,'250 m'))
 }
 if(tab==='labels')browse(p('Two Pine names, one Burtons coordinate. Compare catalogue lists and field references without moving a point.'),'Record',t=>t.source+' · '+t.key+' · '+t.name,'18813',t=>{
  const m=get('lists',t.key),gs=get('survey',t.key.slice(2)),id=t.key==='GS162141'?'BPL-1':gs?.site
  return title(t.name)+warn(t.note)+plan()+p('Mint · NSW survey. Amber rings · MED. North up. The more distant Burtons tin lode 162439 is outside this inset.')+
   p(esc(pos(t)))+table(related('offsets','point',t.key).map(r=>[get('survey',r.origin).name+' '+r.origin,r.gap_m+' m · '+r.bearing+'°']))+
   p('Distance and bearing from each NSW reference to the selected position. The report puts Pine about half a mile southeast of Warrens.')+
   (m?p(esc(m.minerals.replaceAll(',',', ')))+p(link(m.url,'MED '+m.key)+' · line '+m.line+' · '+csv('lists','Full L45 lists'))+p(go('grove/localities/'+m.key,'Other survey neighbours')):
    p(link(gs.url,'Geological Survey of NSW · CC BY 4.0')+' · row '+gs.row)+(id?p(globe(id)):p('No mine pin for this occurrence.')))+
   p(jump('pools/L45-63090','Eight added pairs')+' '+jump('growth/N4','Pit C')+' '+jump('growth/N6','Burtons'))+p(csv('survey','Survey extract')+' · '+csv('offsets','Offsets'))
 })
 if(tab==='growth')browse(p('Read the relationship before inferring order. Distances, mineral associations and crosscuts carry different evidence.'),'Observation',t=>t.key+' · '+t.area+' · '+t.subject,'Q3',t=>
  title(t.area)+table([['Observation',t.subject],['Relationship',t.relation],['Compared with',t.object]])+
  warn(t.limit)+p(esc(t.locator))+p(source(t,t.file==='report'?'Indexed report · PDF':'Source PDF'))+
  p(t.file==='report'?jump('labels/18813','Binghi survey'):t.key[0]==='Q'?jump('groups/'+({Vigonzano:'K4',Boccassuolo:'K5'}[t.area]||'K1'),'Inclusion groups'):t.key==='D1'?jump('datolite','Datolite inclusions'):jump('quartz','Quartz inclusions')))

 function th(t){
  const x=v=>55+v*.72
  const series=(s,m,y,l,c)=>{
   const [a,b]=s.split('–').map(Number)
   return txt(5,y+4,l)+line(x(a),y,x(b),y,c,7)+(m?dot(x(m),y,'white',3):'')
  }
  return svg('Homogenization temperature in °C, ranges and published means',103,[0,100,200,300].map(v=>line(x(v),18,x(v),79,'#365267',1)+txt(x(v)-4,96,v+'°',muted)).join('')+
   series(t.Th,t.mean,t.rim?30:48,t.rim?'Core':'Th',mint)+(t.rim?series(t.rim,t.rim_mean,66,'Rim',amber):''))
 }
 if(tab==='groups')browse(p('Northern Apennines · primary inclusions. Each row describes a population. Read the temperatures by growth zone before using any pooled chemistry.'),'Population',t=>t.area+' · '+t.host+' · n '+t.n,'K5',t=>
  title(t.area+' · '+t.host)+th(t)+p('Th · °C. White dots mark reported means when available.')+
  table([[t.rim?'Core Th':'Th',t.Th+(t.mean?' · mean '+t.mean:'')],...(t.rim?[['Rim Th',t.rim+' · mean '+t.rim_mean],['Mean drop',(+t.mean-t.rim_mean)+' °C']]:[]),['Salinity · wt% NaCl eq.',t.salt],['CH₄ · mol/kg',t.CH4==='x'?'Raman detection only':t.CH4==='?'?'Could not test':t.CH4],['Reported n',t.n]])+
  (t.note?warn(t.note):'')+p('Microthermometry and Raman. Blank fields are unreported. The salt and methane ranges cannot be split by core and rim.')+
  p(source(t,t.repeat?'2021 Table A2':'2023 Table A1'))+(t.repeat?p(pdf('m8',14,t.repeat)+' · counted once'):p(pdf('m8',t.area.includes('Corchia')||t.area.includes('massive')?7:9,'Compare discussion')))+
  p(jump('growth/'+({Vigonzano:'Q3',Boccassuolo:'Q6',Bargone:'Q9'}[t.area]||'Q4'),'Growth textures')+' '+jump('water','Quartz δD')+' '+jump('helium','Helium checks')))
 if(tab==='quartz')browse(p('Pietrapica quarry · quartz in a quartz–carbonate vein. Recalculate salinity from the printed ice melting point.'),'Table 8 inclusion',t=>t.key+' · '+t.origin,'SpPP34.4_27v',t=>{
  const items=related('salt','record',t.key)
  return title(t.key)+table([['Table row',t.row],['Association',t.fia],['Origin',({P:'P · primary',S:'S · secondary'})[t.origin]||t.origin],['Th · °C',t.Th_C],['Ice melting · °C',t.Tm_ice_C||'Blank'],['Nucleation · °C',t.Tn_C],['Size · µm',t.um],['Liquid / vapour',t.LV],['wt% NaCl eq.',t.salinity]])+
   (t.Tn_C==='32'?warn('32 is printed without a minus sign. Retained as printed.'):t.LV==='90/5'?warn('The two printed fractions total 95. No normalization.'):p('n.d. · not detected. + · positive value. Paired endpoints remain in source order.'))+
   (items.length?p('Bodnar (1993) · D is the ice depression in °C. Compute 1.78D − 0.0442D² + 0.000557D³.')+items.map(r=>table([['D',r.delta],['Calculated',r.calc],['Rounded directly',Number(r.calc).toFixed(2)],['Via three decimals',r.staged],['Printed',r.printed]])).join('')+warn('Staged rounding explains all 21 printed endpoints. The authors’ rounding procedure is unknown.'):warn('No numerical ice depression. No inferred salinity.'))+
   p(pdf('m127',22,'Rizzo et al. · Table 8')+' · '+csv('salt','Recalculate')+' · '+jump('growth/P1','Trapping evidence'))
 })
 if(tab==='datolite')browse(p('Campotrera · four preliminary salinity estimates from the shape of the Raman OH band.'),'Sample 3',t=>'Inclusion '+t.key,'01',t=>
  title('Datolite · inclusion '+t.key)+table([['Salinity · Na equivalent',t.salinity+' ± '+t.error+' %'],['OH band','2800–3800 cm⁻¹'],['Relative error','about 15%']])+
  warn('The 10–16% literature comparison is separate. The authors discuss another origin. Table 5 gives no generation for this inclusion.')+p(pdf('m1057',14,'Marinoni et al. · Table 5')+' · '+jump('growth/D1','Growth or fracture?')))
 if(tab==='water')browse(p('Northern Apennines · quartz-hosted inclusion water. Keep repeat determinations separate.'),'Table 4',t=>t.area+' · '+t.value+'‰','D4',t=>
  title(t.area)+table([['Row',t.row],['δD',t.value+'‰']])+p('Hydrogen isotope composition · laser spectrometry described in §3. Table 4 specifies quartz. The methods paragraph also discusses carbonates.')+
  warn('No shared analysis ID with the microthermometric or helium rows. A shared place name cannot pair them.')+
  p(pdf('m8',8,'Kiss et al. · Table 4')+' · '+pdf('m8',5,'Methods')+' · '+jump('helium','Compare helium')))
 if(tab==='helium')browse(p('Gas released by crushing mineral separates · isotope mass spectrometry. These are bulk samples.'),'Table A2',t=>t.area+' · '+t.mass+' g · '+t.RRa,'He3',t=>
  title(t.area+' · '+t.setting)+table([['Row',t.row],['Mass',t.mass+' g'],['³He',t.He3+' ± '+t.sd3],['⁴He',t.He4+' ± '+t.sd4],['R/Ra',t.RRa+' ± '+t.sd],['Simple quotient',t.check]])+
  p('Helium in ccSTP/g ± standard deviation. Check = (³He / ⁴He) / 0.000001382, using rounded table values. The authors discuss air corrections.')+
  warn(t.setting==='stockwork'?'Section 4.2.3 quotes 0.097–0.173. The appendix has values outside that range. The table alone does not explain the subset or identify the host for each mass.':'Massive sulfide lens. Keep separate from stockwork samples.')+
  p(pdf('m8',15,'Kiss et al. · Table A2')+' · '+pdf('m8',9,'Compare §4.2.3')+' · '+pdf('m8',5,'Methods')))
 if(tab==='carrara')browse(p('Carrara Marble · quartz in extension veins. Three fluid groups from the district.'),'Table 1',t=>'Fluid '+t.key+' · '+t.salt+' wt%','C',t=>
  title('Group '+t.key)+table([['Quartz',t.quartz],['Texture',t.texture],['Th · °C',t.Th],['wt% NaCl eq.',t.salt]])+
  p('Microthermometry. Fluid A is a representative endpoint. The other rows include trends. No sample-level link to a named quarry.')+
  p(link(u.carrara+'#page=4','Costagliola et al. · p. 114')+' · '+jump('tuscany','Quarry register')))

 const credit=p('Fonte dei dati: Regione Toscana – “Pietre Ornamentali e marmi (BD_PIOR)” · CC BY 4.0. Atlas grouping and map comparisons. '+link(u.region,'Regional catalogue'))
 const mapsrc=()=>p(link(u['pior.zip'],'Download original archive · about 500 MB')+' · '+csv('archive','Member hashes'))
 function mask(r){
  let blocks=''
  for(let i=0;i<975;i++){
   if(parseInt(r.mask[Math.floor(i/4)],16)&(8>>(i%4)))blocks+='M'+(i%39)+' '+Math.floor(i/39)+'h1v1h-1Z'
  }
  return svg('Red pixels near the registered point on map '+r.sheet,126,'<rect x="73" y="1" width="195" height="125" fill="#132737"/><path d="'+blocks+'" transform="translate(73 1) scale(5)" fill="#ff997e"/>')
 }
 function quarry(t){
  const ctx=get('context',t.key),im=get('images',t.key),marks=related('marks','point',t.key)
  const scans=im?im.sheets.split('|').map(n=>get('scans',n+'-'+t.key)):[]
  const activity=c=>c==='1110'?'active':c==='1120'?'inactive':'unclear'
  return title(t.key+' · '+t.name)+where(t)+p(esc(t.status)+' · survey date only')+
   (im?title(im.result)+mask(get('scans',im.best))+p('Red pixels · strongest sheet '+im.best.split('-')[0]+'. A drawing can obscure an earlier symbol.')+
     scans.map(r=>p(jump('sheets/'+r.sheet,'Map '+r.sheet)+' · '+activity(r.choice)+' · PDF '+r.x+', '+r.y+' pt')+table([['Active overlap',r.active],['Inactive overlap',r.inactive]])).join('')+
     (t.key==='TPQ-25'||t.key==='TPQ-262'?warn('Two positions 6.9 m apart share the same visible symbol.')+p(jump('tuscany/'+(t.key==='TPQ-25'?'TPQ-262':'TPQ-25'),'Compare other position')):'')+
     warn('Symbol comparisons cannot settle conflicting codes or establish current activity.')+p(csv('scans','Masks')+' · '+csv('images','Screen')):
     marks.map(r=>p(jump('sheets/'+r.sheet,'Map '+r.sheet)+' · '+esc(r.token)+(r.part?' part '+r.part:'')+' · code '+r.symbol)+table([['PDF x, y · pt',r.x+', '+r.y],['Point offset',r.gap_m+' m'],['Next point',r.second+' · '+r.second_m+' m']])).join('')+p(csv('marks','Symbol checks')))+
   table([['Cave · CA_ID',fmt(t.ids)],['Activity codes',fmt(t.code)],['EPSG 3003',t.east+', '+t.north],['WGS 84',pos(t)]])+
   title('Mapped rock at this point')+p(esc(ctx.legend)+(ctx.page?' · legend PDF p. '+ctx.page:''))+
   table([['Polygon',ctx.units],['Codes',ctx.sigla+' '+ctx.geology],['PRAER',fmt(ctx.registered)],['Deposit',fmt(ctx.deposit)],['Resource',fmt(ctx.resource)],['Code check',ctx.comparison]])+
   warn('A rock polygon gives geological context. The quarry may have worked a different bed.')+
   p(csv('points','Original rows')+' · '+csv('context','Polygon checks')+' · '+jump('carrara','Regional fluids'))+credit+mapsrc()
 }
 if(tab==='tuscany'){
  const items=data('tuscany').map(t=>({...t,rock:get('context',t.key).legend}))
  show(p('916 quarry positions and 124 trial sites. Search a number, name or rock unit.'),'Position',items,'key',t=>t.key+' · '+(t.number?'No. '+t.number:t.name)+' · '+t.rock,'TPQ-25',t=>quarry(t)+details(t,tab))
 }
 if(tab==='sheets')browse(p('Each PDF has its own fitted grid. Offsets measure agreement within the archive, not field accuracy.'),'Map sheet',t=>t.file.slice(7,-4),'52',t=>{
  const a=related('marks','sheet',t.key),b=related('scans','sheet',t.key).filter(r=>get('images',r.point))
  const h=240
  const marks=[...a,...b].map(r=>dot(8+324*r.x/t.width,5+324*r.y/t.width,r.symbol?mint:amber,3)).join('')
  return title(t.file.slice(7))+svg('Sheet locations. Mint vector symbols and amber raster checks.',h,'<rect x="8" y="5" width="324" height="229" fill="#122b3e"/>'+marks)+
   p('Mint · numbered symbols. Amber · positions checked for a red mark. Sheets overlap.')+
   table([['Grid labels',t.controls],['Scale · m/pt',t.scale],['Max grid residual',t.max_m+' m'],['Numbered marks',a.length],['Unnumbered checks',b.length]])+
   p([...a,...b].map(r=>jump('tuscany/'+r.point,r.point)).join(' '))+p(csv('ticks','Grid labels')+' · '+csv('sheets','Transforms'))+credit+mapsrc()
 })
}
