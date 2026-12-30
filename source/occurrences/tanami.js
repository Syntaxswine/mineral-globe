// Source record links and hand-marked CL zones have different scopes.
function tanamiView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['contrast']
 const u=tanamiData.urls,cache={}
 function data(k){
  const [fields,values]=tanamiData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={contrast:'Bright quartz',groups:'Assemblages',fluids:'70 inclusions',callie:'Callie stages',pairs:'Seven pairs',binghi:'Binghi',windows:'54 patterns',events:'Alteration',record:'Survey',conflicts:'Conflicts'}
 const jump=(k,l,on=false)=>go('tanami/'+k,l,on)
 const csv=(k,l)=>link(repo+'Tanami-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('record/'+id,id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='record'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="tanamiPanel"><h3>Tanami · Reading later events</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 3,440 survey entries<input type="search" id="tnFilter" placeholder="Name, alias, commodity or ID"></label><p id="tnHits" aria-live="polite">Selected record and 99 others</p>':'')+
   '<div class="irSelect">'+pick('tnPick',label,options(list),current[key])+'</div><div id="tnRead"></div>'+p(link(repo+'Tanami.md','Evidence guide')+' · '+csv('sources','Source files & hashes'))+'</section>'
  const sel=$('tnPick')
  const paint=()=>{
   $('tnRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/tanami/'+tab+'/'+sel.value,'Direct link'))

  }
  sel.onchange=paint
  if(filter)$('tnFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.other,t.stage,t.major,t.minor,t.id,t.site,t.district].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('tnHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 const fmt=x=>x===''?'—':Number(Number(x).toPrecision(4)).toString()
 const raw='µg/g',ratio='1000 × element/Na'
 const book=()=>link(u['s1.xlsx'],'Open Sheet1 (.xlsx)')
 const survey=data('records')
 const record=id=>survey.find(t=>t.id===id)
 const site=id=>id?jump('record/NTG-'+id,record(id).name+' · '+id):'Coyote · Western Australia'
 const fia=t=>t.deposit+' · '+t.sample+' · FIA '+t.fia
 const group=s=>data('groups').find(t=>t.start===s)
 const groupLink=t=>jump('groups/'+t.start,fia(t))
 const single=t=>jump('fluids/'+t.row,'FI '+t.fi+' · row '+t.row)
 const chart=(a,unit)=>{
  const span=t=>t.low===t.high?fmt(t.low):fmt(t.low)+'–'+fmt(t.high)
  const max=Math.max(0,...a.map(t=>+t.high))||1
  return title(unit)+svg('Means with detection limit bounds in '+unit,145,a.map((t,i)=>{
   const y=23+i*46,c=i===2?amber:mint
   return txt(12,y,'FIA '+(i+1)+' · n='+t.n,c)+txt(150,y,t.bad!=='0'?'Unreliable':span(t))+
    '<rect x="12" y="'+(y+8)+'" width="'+316*t.low/max+'" height="7" fill="'+c+'"/>'+
    '<rect x="'+(12+316*t.low/max)+'" y="'+(y+8)+'" width="'+316*(t.high-t.low)/max+'" height="7" fill="'+c+'" opacity=".4"/>'
  }).join(''))+p(({unreliable:'At least one unreliable analysis. No comparison.',overlap:'The bright mean does not separate from both comparison means.'})[a[0].direction]||
    'Bright mean '+a[0].direction+' than both. '+(a[0].each==='1'?'Holds with either bright inclusion alone.':'Depends on retaining both bright inclusions.'))
 }
 if(tab==='contrast'){
  const elems=data('bounds').filter(t=>t.unit===raw&&t.start==='49')
  show(p('Groundrush · 12249. Early dark quartz fractured. Lighter quartz filled the cracks. Thin black quartz cuts both. Do these zones also preserve different fluids?')+
    p(pdf('laser',8,'See the cuts in Fig. 6')+' · '+site('2609')),'Element and isotope',elems,'analyte',t=>t.analyte,'Sr88',t=>{
    const comp=data('bounds').filter(v=>v.analyte===t.analyte)
    const col=String.fromCharCode(68+elems.indexOf(t))
    return p('Gold marks the two explicitly starred bright-zone inclusions. Green marks two unstarred groups. Pale tails span zero to each detection limit.')+
     chart(comp.slice(0,3),raw)+(t.analyte==='Na23'?p('Sodium is the internal standard. Dividing it by itself gives no contrast.'):chart(comp.slice(3),ratio))+
     warn('Only two bright inclusions. A group mean can separate even when individual values overlap. The unstarred groups have no individual zone labels.')+
     p('The second comparison averages ratios within inclusions. Sodium helped calibrate these measurements. Neither scale by itself identifies a later fluid source.')+
     ['31','40','49'].map(s=>title(fia(group(s)))+p(data('fluids').filter(v=>v.start===s).map(v=>jump('fluids/'+v.row,col+v.row+' · '+(/^(<|--)/.test(v[t.analyte])?v[t.analyte]:fmt(v[t.analyte])))).join(' · '))+
       p(groupLink(group(s)))).join('')+p(book()+' · '+csv('bounds','All bounds')+' · '+pdf('laser',6,'Analytical method'))
   })
 }
 if(tab==='groups')show(p('Zhou et al. (2019) · Quartz-hosted fluid inclusion assemblages (FIAs). Each temperature here belongs to a group.'),'Deposit and sample',data('groups'),'start',fia,'49',t=>
  title(fia(t))+table([['Individual analyses',t.n],['Average row','Sheet1 · '+t.average],['X · Ice melting °C',fmt(t.tm)],['Y · Total homogenization °C',t.th],['Z · Salinity wt%',fmt(t.salinity)]])+
  p(data('fluids').filter(v=>v.start===t.start).map(single).join(' · '))+p(site(t.id))+
  (t.id==='2609'?p(jump('contrast','Compare the bright zone')):t.id==='911'?p(jump('callie','Try the older stage assignments')):'')+
  p(book()+' · '+csv('checks','Recalculate the averages')+' · '+pdf('laser',8,'Quartz textures'))+
  warn('Deposit link only. The survey marker does not locate a sample. Temperatures measure homogenization, with no pressure correction here.'))
 if(tab==='fluids')show(p('LA-ICP-MS · µg/g. The < sign marks a detection limit. A double dash flags an unreliable analysis.'),'Sample and individual inclusion',data('fluids'),'row',t=>fia(t)+' · FI '+t.fi,'49',t=>
   title('Sheet1 · '+t.row+' · '+t.sample+' / '+t.fi)+p(t.fi.includes('*')?'Bright zone in cathodoluminescence (CL) · note A123.':'No individual bright-zone flag.')+
   table([['X · Ice melting °C',t.tm],['Y · Homogenization °C','Group only'],['Z · Salinity wt%',t.salinity]])+p(groupLink(t))+
   table(Object.entries(t).slice(10).map(([k,v],i)=>[String.fromCharCode(i+68)+t.row+' · '+k,v]))+p(book()+' · '+csv('assays','1,400 cells')+' · '+pdf('laser',6,'Instrument & calibration')))
 if(tab==='callie'){
  const stages=[['Pre-ore quartz',200,400,6,8],['Ore-stage quartz',310,330,7,9],['Post-ore quartz',200,230,12,20],['Late carbonate',90,130,13,26]]
  show(p('Does either group in DBD0431 fit a published Callie stage? Compare the two measurements together.'),'Callie group',data('groups').filter(t=>t.id==='911'),'start',fia,'9',t=>{
   const X=x=>29+(x-70)*.84,Y=y=>183-y*6
   return title('Th '+t.th+' °C · '+fmt(t.salinity)+' wt%')+
    svg('Callie stage ranges for temperature and salinity. White dot marks the selected group.',223,
     stages.map((v,i)=>'<rect x="'+X(v[1])+'" y="'+Y(v[4])+'" width="'+(.84*(v[2]-v[1]))+'" height="'+(6*(v[4]-v[3]))+'" stroke="'+[mint,amber,blue,'#db99ea'][i]+'" fill="'+[mint,amber,blue,'#db99ea'][i]+'" fill-opacity=".22"/>'+txt(X(v[1]),Y(v[4])-4,['Pre','Ore','Post','Late'][i])).join('')+
     '<path d="M29 16V183H317" stroke="#67828b"/>'+[5,15,25].map(n=>txt(6,Y(n)+4,n)).join('')+[100,200,300,400].map(n=>txt(X(n)-12,201,n)).join('')+txt(145,218,'Th °C')+txt(264,23,'wt%')+
     '<circle cx="'+X(t.th)+'" cy="'+Y(t.salinity)+'" r="5" stroke="#101e29" fill="white"/>')+
    p('White dot · selected group mean. Its salinity fits both later ranges. Its homogenization temperature exceeds both.')+
    table(stages.map(v=>[v[0],v[1]+'–'+v[2]+' °C · '+v[3]+'–'+v[4]+' wt%']))+
    warn('No joint match to these four boxes. The separate AGSO report does describe coexisting aqueous inclusions spanning both values.')+table([['AGSO · gas-rich','310–330 °C · 7–9 wt%'],['AGSO · aqueous','220–360 °C · 8–22 wt%']])+p('Both group means fit the aqueous ranges. That is a possible population match, with no direct sample tie.')+p(pdf('ga',6,'AGSO p. 7')+' · '+pdf('front',44,'NTGS Table 1')+' · '+groupLink(t)+' · '+site(t.id))
  })
 }
 if(tab==='pairs')show(p('Seven comparisons in six of the 54 patterns share the same remaining catalogue minerals. What could explain the difference?'),'Original pair',data('pairs'),'row',t=>t.candidate+' · '+t.row+' · '+t.mineral,'137',t=>
  title(t.issue)+p(esc(t.shared.replaceAll('|',' · '))+' · '+t.km+' km apart in the original search.')+
  data('sides').filter(v=>v.row===t.row).map(v=>title((v.side==='listed'?'Lists ':'Omits ')+t.mineral+' · '+v.name)+p(esc(v.text))+
   p(esc(v.locator)+(v.gap_m?' · '+v.gap_m+' m · '+jump('binghi/'+v.code,'Survey'):'')+' · '+link(v.url,'Source'))).join('')+
  warn(t.test)+p(link('#mineral-layers/overprint/'+t.candidate,'Back to '+t.candidate)+' · '+csv('sides','Sources')+(t.row==='110'?' · '+csv('utah','MRDS rows'):'')))
 if(tab==='binghi'){
  const a=data('binghi')
  show(p('L45 · 101 reports compared with 30,710 NSW mineral occurrences. At 21 locations more than one record falls within 100 m. Ties stay visible.'),
    'Locality',Array.from(new Map(a.map(t=>[t.code,t])).values()),'code',t=>t.code+' · '+t.name,'242916',t=>
     title(t.name)+p('Muscovite · '+(t.evidence==='listed'?'listed':'unlisted'))+
     a.filter(v=>v.code===t.code).map(v=>table([['GSNSW '+v.key,v.label],['Listed commodity',v.commodity],['Offset',v.distance_m+' m'],['Within 100 m',v.within100],['Accuracy',v.accuracy],['Source',v.source],['Mine status',v.mine]])+p(link(v.url,'GSNSW occurrence'))).join('')+
     warn('Nearest occurrence only. A blank mine field cannot rule out a working.')+p(jump('pairs/137','Check the two tin records')+' · '+csv('binghi','All matches')))
 }
 if(tab==='windows')show(p('All 2,851 memberships tested against 1,218 Northern Territory references. None falls within 5 km. Binghi is in New South Wales.'),'Pattern',data('windows'),'candidate',t=>t.candidate+' · '+t.region,'L45',t=>
   title(t.mineral+' · '+t.region)+table([['Memberships',t.members],['Nearest report',t.name],['To NT reference',fmt(t.nearest_m/1000)+' km'],['Within 5 km',t.within5000]])+
   p(link('#mineral-layers/overprint/'+t.candidate,'See the pattern')+' · '+csv('nearest','All distances'))+p(jump('binghi','Compare the NSW survey')))
 const alters=id=>data('alteration').filter(v=>v.id===id)
 const ages=id=>new Set(alters(id).map(v=>v.age))
 const history=id=>alters(id).map(t=>table([['Alteration '+t.alteration,t.style],['Relative to ore',t.relative],['Timing',t.age],['Minerals',t.minerals]])).join('')
 if(tab==='events'){
  const ids=Array.from(new Set(data('alteration').map(v=>v.id))).filter(id=>ages(id).has('SYN')&&ages(id).has('POST')).map(record)
  show(p('NTGS identifies alteration during and after mineralization at 23 deposits. A timing code gives relative order. A crosscutting texture would locate the change in the rock.'),'Deposit',ids,'id',t=>t.id+' · '+t.name,'2018',t=>
   title(t.name)+history(t.id)+p('SYN · during mineralization. POST · later. Mixed codes remain separate.')+
   p(site(t.id)+' · '+csv('alteration','All 1,614 observations')))
 }
 if(tab==='record')show(p('Northern Territory Geological Survey · Includes 2,222 entries held off the map. Search ore, workings and prospects by name or ID.'),'MODAT entry',survey.map(t=>({...t,key:'NTG-'+t.id})),'key',t=>t.id+' · '+t.name,'NTG-2609',t=>{
  const id=t.id,terms=data('terms').filter(v=>v.id===id),periods=data('production').filter(v=>v.id===id)
  const list=(k,origin)=>terms.filter(v=>v.source===k&&(!origin||v.origin===origin)).map(v=>v.term).join(', ')
  const links=data('groups').filter(v=>v.id===id).map(groupLink)
  return title(t.name+' · '+id)+
   (t.site?p(globe(t.site)+' · '+esc(t.basis)):warn('Held · '+t.held))+
   (id==='911'||id==='5948'?warn('Callie and Tanami Operations share this reference. The USGS open-pit entry links at operation scale only.')+p(site(id==='911'?'5948':'911')+' · '+link(u['callie.html'],'2004 operations')):'')+
   (id==='811'?warn('Outside the land polygon used in the point audit. Survey position retained.'):'')+
   (data('conflicts').some(v=>v.id===id)?p(jump('conflicts/'+id,'Survey disagreement')):'')+
   (links.length?p('Deposit-level fluid evidence · '+links.join(' · ')):'')+
   table([['Other names',t.other],['Status at source',t.stage],['Major',t.major],['Minor',t.minor],['Method',t.method],['Workings',t.working],['Keyed periods',periods.length],['Positive with unit',periods.filter(v=>v.qualifies==='1').length],['Region',t.region],['District',t.district],['Model',t.model],['Style',t.styles],['Primary ore',list('Ore_Minerals','Primary')],['Secondary ore',list('Ore_Minerals','Secondary')],['Gangue',list('Gangue_Minerals')],['Textures',list('Ore_Textures')]])+
   history(id)+table([['MGA94',t.zone+' · '+t.east+' E · '+t.north+' N'],['Latitude',t.latitude],['Longitude',t.longitude],['Accuracy at source',t.accuracy],['Location method',t.location],['Excel row',t.excel],['STRIKE record',t.strike]])+
   p(link(u['mod.html'],'MODAT 2023')+' · '+link(u['mines.html'],'STRIKE')+' · '+csv('production','Period keys')+' · '+csv('terms','Mineral lists'))
 })
 if(tab==='conflicts')show(p('Check the discrepancies before using a marker.'),'Source fields',data('conflicts'),'id',t=>record(t.id).name+' · '+t.field,'6193',t=>
   title(record(t.id).name)+table([['MODAT Access',t.database],[t.source,t.other],['Separation, m',t.gap_m]])+p(site(t.id)+' · '+csv('conflicts','All differences')))
}
