// L16 records remain in Austria. Hungarian plots, route directions and
// district fluid populations are deliberately separate evidence units.
function matraView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['koralpe']
 const u=matraData.urls,cache={}
 function data(k){
  const [fields,values]=matraData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={koralpe:'L16 · Zoisite',modes:'Rock comparison',recsk:'Two Recsk II plots',events:'Growth order',fluids:'Fluid populations',balance:'Salt test',gps:'GPS vs plot',links:'USGS links',record:'All records',windows:'54 patterns'}
 const jump=(k,l,on=false)=>go('matra/'+k,l,on)
 const csv=(k,l)=>link(repo+'Matra-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('record/'+id,id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const back=()=>link('#mineral-layers/overprint/L16','Open the original band')
 const plots=data('records'),plot=k=>plots.find(v=>v.plot===k)
 const source=k=>data('links').find(t=>t.site===k)
 const srcLink=t=>t?jump('links/'+t.facility,t.facility+' · '+t.name):''
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='record'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="matraPanel"><h3>Mátra · Plots & mineral history</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 754 plots and 13 route entries<input type="search" id="mtFilter" placeholder="Name, holder, rock or ID"></label><p id="mtHits" aria-live="polite">Selected record and 99 others</p>':'')+
   '<div class="irSelect">'+pick('mtPick',label,options(list),current[key])+'</div><div id="mtRead"></div>'+p(link(repo+'Matra.md','Evidence guide')+' · '+csv('sources','Source files & hashes'))+'</section>'
  const sel=$('mtPick')
  const paint=()=>{
   $('mtRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/matra/'+tab+'/'+sel.value,'Direct link'))
   if(tab==='balance'){
    const r=$('mtLoss')
    r.oninput=()=>{
     const c=100/(100-Number(r.value))
     $('mtResult').textContent=r.value+'% loss → '+c.toFixed(2)+' wt% · '+(c<7?'below':c>14?'above':'inside')+' the reported cool range'
    }
    r.oninput()
   }
  }
  sel.onchange=paint
  if(filter)$('mtFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.holder,t.raw,t.material,t.primary,t.secondary,t.key,t.id,t.plot].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('mtHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 function plan(ids,row){
  const a=ids.map(k=>JSON.parse(data('plans').find(t=>t.plot===k).rings))
  const stop=data('stops').find(t=>t.row===row)
  const pts=a.flat(2),c=[mint,amber,blue]
  if(stop)pts.push([+stop.east,+stop.north])
  const x=pts.map(q=>q[0]),y=pts.map(q=>q[1])
  const mid=v=>(Math.min(...v)+Math.max(...v))/2
  const w=v=>Math.max(...v)-Math.min(...v)
  const scale=Math.min(294/w(x),165/w(y)),mx=mid(x),my=mid(y)
  const X=n=>(170+(n-mx)*scale).toFixed(2),Y=n=>(98+(my-n)*scale).toFixed(2)
  const path=lines=>lines.map(q=>'M'+q.map(([i,j])=>X(i)+' '+Y(j)).join('L')+'Z').join('')
  const bar=[2000,1000,500,200,100,50,20,10,5,1].find(n=>n*scale<87)
  return svg('North up. Plot outlines '+ids.join(', ')+(stop?' and GPS point in white':''),242,
    a.map((g,i)=>'<path fill-rule="evenodd" d="'+path(g)+'" stroke="'+c[i]+'" stroke-width="1.6" fill="'+c[i]+'" fill-opacity=".17"/>').join('')+
    (stop?'<circle cx="'+X(stop.east)+'" cy="'+Y(stop.north)+'" r="5" stroke="#081626" stroke-width="2" fill="white"/>':'')+
    txt(290,19,'N ↑')+'<path d="M14 195v5h'+(scale*bar)+'v-5" stroke="#dcecf5"/>'+txt(20+scale*bar,204,bar+' m')+
    (stop?txt(218,204,'●  Route GPS'):'')+ids.map((k,i)=>txt(14+108*i,229,'▰ '+k,c[i])).join(''))
 }
 if(tab==='koralpe')return show(p('Austria · Seven of 15 lists include zoisite. Three quarry accounts put it in different settings. Can the same event explain all three?')+p(back()),'L16 source list',data('koralpe'),'code',t=>(t.state==='listed'?'＋ ':'· ')+(t.working||t.name.split(',')[0]),'42330',t=>
  title(t.name)+p('MED '+t.code+' · row '+t.row+' · zoisite '+t.state)+
  (t.text?title(t.context)+p(esc(t.text))+warn(t.note)+p(link(t.url,t.locator)+' · '+link(t.second,'Cross-check')):warn('No specific host or stage resolved here. A missing name does not establish absence.'))+
  table([['Other mapped terms',t.companions.split('|').join(', ')]])+p(jump('modes/'+(t.code==='247509'?'2':'4'),'Compare the rock table')+' · '+csv('koralpe','All 15 readings'))+
  p('Next test · follow the zoisite from wall rock into a fracture. Look for a cut grain, a rim or growth into the opening.'))
 if(tab==='modes')return show(p('Koralpe · The four columns each sum to 100. Mauthnereck has two columns under one heading. L and R mark their order on the page.'),'Inspect column',data('modes'),'column',t=>t.heading,'4',t=>{
  const fields=['omphacite_plus_symplectite','garnet','hornblende','zoisite','quartz','accessories']
  const labels=['Omphacite + symplectite','Garnet','Hornblende','Zoisite','Quartz','Accessories']
  const cols=['#7593b6','#d08d8d','#4eb4a8','#ffd080','#c7d9ea','#aaa2db']
  const bar=(v,i)=>{
   let x=12
   return txt(x,23+i*49,v.heading+(t===v?'  ◂':''))+txt(249,23+i*49,'Zoi  '+v.zoisite,amber)+fields.map((f,j)=>{
    const w=3.15*v[f];x+=w
    return '<rect x="'+(x-w)+'" y="'+(31+i*49)+'" height="17" width="'+w+'" fill="'+cols[j]+'"/>'
   }).join('')
  }
  return svg('Zoisite in printed column order, 7, 2, 2, 18 of 100',211,data('modes').map(bar).join(''))+
    title(t.heading+' · parts per 100')+table(fields.map((k,i)=>[labels[i],t[k]]))+
    warn('The yellow band is zoisite. The columns compare rock compositions. They give no elapsed time or amount of replacement.')+
    p(link(t.url,t.locator)+' · '+csv('modes','All 24 cells'))+p(t.compare?jump('koralpe/'+t.compare,'Check the locality match'):'Hohl is a comparison outside L16.')
 })
 if(tab==='recsk')return show(p('Hungary · Two mining plots share the name Recsk II. The USGS entry names Colas and andesite. See how the work changes when you choose the other polygon.'),'Compare plot', ['600820','200480','200020'].map(plot),'plot',t=>t.plot+' · '+t.name,'600820',t=>
  plan([t.plot,...['600820','200480','200020'].filter(k=>k!==t.plot)])+
  title(t.name)+table([['Selected in green',t.plot],['Method',t.kind],['Material',t.raw],['Holder',t.holder]])+
  p(file(t.site)+' · '+globe(t.site))+p(srcLink(source('HUP-600820'))+' · '+pdf('cola',1,'Colas register'))+
  warn('These are legal plan boundaries. The Lahóca inclusion study has no sample-to-plot join here.')+p(jump('events/4','What grew on quartz?')))
 if(tab==='events')return show(p('Recsk district · Each claim has its own evidence. The breccia sequence, enargite zones and fault quartz do not form one dated ladder.'),'Relationship',data('events'),'step',t=>t.area+' · '+t.late,'4',t=>
  title(t.area+' · '+t.basis)+p(esc(t.early)+' → '+esc(t.late))+warn(t.limit)+
  p(link(t.url,'Molnár et al. · p. '+t.page)+' · '+csv('events','Event register'))+
  (t.step==='7'?p(pdf('zones',16,'North slope · p. 114')):'')+p(jump('fluids/'+({4:1,5:3,6:4,8:9}[t.step]||2),'Compare populations')))
 if(tab==='fluids')return show(p('Lahóca and Parád South · Thermal ranges and salinity trends are population summaries. A common interval is only part of the observed range.'),'Reported population',data('fluids'),'id',t=>t.report.split(' · ')[1]+' · '+t.host_or_population,'11',t=>{
  const chart=[['Early quartz',240,310],['Enargite I',190,230],['Enargite II',160,190],['Enargite III',130,160]]
  const x=n=>120+(n-100)*.92
  return title(t.area+' · '+t.host_or_population)+table([['Report',t.report],['Method',t.method],['Th range °C',t.Th_C],['Common Th °C',t.common_Th_C],['Trend or stage °C',t.trend_or_stage_C],['wt% NaCl eq.',t.wt_pct_NaCl_eq]])+
    p(esc(t.limit))+p(link(t.url,t.locator)+' · '+csv('fluids','All readings'))+
    title('Lahóca · common Th intervals in 2008')+
    svg('Common homogenization temperature falls from quartz to three enargite zones',165,
      chart.map(([s,a,b],i)=>txt(11,26+i*31,s)+'<path stroke="'+(i?amber:mint)+'" stroke-width="10" d="M'+x(a)+' '+(21+i*31)+'H'+x(b)+'"/>').join('')+
      txt(10,150,'Th · °C')+[100,150,200,250,300].map(n=>txt(x(n)-11,150,String(n))).join(''))+
    p(pdf('zones',18,'Figure 6')+' · '+pdf('zones',6,'Instruments')+' · '+pdf('zones',7,'Reproducibility'))+
    warn('The 2014 abstract gives a main-stage enargite trend. Do not assign its values to the three 2008 zones. Equivalent salinity leaves the ions unresolved.')+
    p(link('https://doi.org/10.5382/econgeo.2017.4517','2017 interpretation · abstract')+' · '+jump('balance','Could evaporation alone explain it?'))
 })
 if(tab==='balance')return show(p('Lahóca · Start with one unit of salt in 100 units of solution. Let only water escape. How much mass must leave to reach the cooler range?'),'Reference',data('balance').map((v,i)=>({...v,id:String(i+1)})),'id',t=>t.target,'3',t=>
   title('Cool population · about 7–14 wt% NaCl equivalent')+
   '<label for="mtLoss">Initial solution mass lost</label><input id="mtLoss" type="range" min="0" max="95" step="0.1" value="'+t.mass_loss_pct+'"><output id="mtResult" for="mtLoss"></output>'+
   p('Final wt% = 100 ÷ (100 − loss in percent). The slider rounds to 0.1%.')+
   table([['Reference',t.target],['wt%',t.wt_pct],['Loss %',t.mass_loss_pct],['Source or calculation',t.basis]])+
   p('The paper illustrates 33% loss and 1.67 wt%. In this calculation 33% gives 1.49 wt%. Even 1.67 falls well below 7. The authors suggest a greater contribution of chloride-rich water.')+
   warn('An equivalent salinity is treated as literal salt here to test scale. This is neither a boiling model nor evidence of a unique fluid source.')+
   p(link(t.url,'p. 117 · stated example')+' · '+csv('balance','Check the arithmetic')+' · '+jump('fluids/9','Compare Parád South')))
 if(tab==='gps')return show(p('Thirteen GPS instructions, eleven quarry references. Green is the named plot when known, otherwise the nearest. White is the route point. Select the end of pit II to see why the nearest plot can be wrong.'),'Route',data('gps'),'row',t=>t.row+' · '+t.name,'3',t=>{
  const ids=[...new Set([t.plot,t.nearest,t.next].filter(Boolean))]
  return plan(ids,t.row)+title(t.name)+table([['GPS',t.latitude+', '+t.longitude],['Inside',t.inside||'None'],['Named plot',t.plot],['To named area',t.plot?t.offset_m+' m':''],['Nearest',t.nearest+' · '+t.distance_m+' m'],['Second',t.next+' · '+t.next_m+' m']])+
    (t.site?p(globe(t.site)):warn(t.reason+' · kept off the globe'))+
    (t.row==='3'?warn('This is the end of II. III is 30.1 m away, but the named plot is 81.3 m away. The route label takes priority.'):t.row==='8'?warn('Bazalt is the gravel pit name. A nearby plot with no holder does not identify it.'):'')+
    p(ids.map(k=>file(plot(k).site||k)).join(' · '))+
    p(link(u['lb.html'],'Operator GPS list')+' · '+link(u[t.page],'Quarry page')+' · '+csv('gps','All offsets'))
 })
 if(tab==='links')return show(p('Hungary · All 49 facility IDs and 58 commodity entries now have working references. Forty-eight use plots. Bazalt uses operator directions.'),'USGS facility',data('links'),'facility',t=>t.facility+' · '+t.name,'HUN0052',t=>
   title(t.name)+table([['USGS records',t.records],['Place',t.place],['Operator',t.operator],['Listed outputs',t.commodities],['Alias',t.alias],['Link',t.basis],['Company',t.company],['Other same title',t.other_titles]])+
   (t.note?warn(t.note):'')+p(file(t.site)+' · '+globe(t.site))+
   p(t.gps?t.gps.split(' ').map(k=>jump('gps/'+k,'GPS '+k)).join(' · '):'')+
   p(link(t.url,'USGS source')+' · '+csv('links','All joins'))+
   (t.source?p(link(u[t.source]+(t.source.endsWith('.pdf')?'#page='+t.locator.match(/\d+/)[0]:''),t.locator)):'')+
   (t.facility==='HUN0065'?p(link(u['du.html'],'Town notice')+' · '+pdf('tak',1,'Earlier decision')):'')+
   (t.facility==='HUN0052'?p(jump('recsk','Compare the two plots')):''))
 if(tab==='windows')return show(p('All 2,851 memberships were compared with the 734 Hungarian point references. None is within 5 km. Distances use markers, not the nearest legal boundary.'),'Candidate',data('windows'),'candidate',t=>t.candidate+' · '+t.region+' · '+t.mineral,'L16',t=>
   title(t.name)+table([['Memberships',t.members],['Closest record',t.ids],['Distance',(+t.nearest_m/1000).toFixed(2)+' km'],['Pairs tested',t.trials]])+
   p(link('#mineral-layers/overprint/'+t.candidate,'Open candidate')+' · '+csv('nearest','Distances')+' · '+csv('pairs','159 comparisons'))+
   (t.candidate==='L16'?p(jump('koralpe','Check Austrian quarry sources')):''))
 const rows=[...plots.map(v=>({...v,id:v.site||v.plot})),...data('gps').map(t=>({...t,id:t.site||'GPS-'+t.row}))]
 return show(p('1 December 2026 · SZTFH mining plots and an independent operator route list. Includes 31 plots without a holder kept off the globe.'),'Record',rows,'id',t=>t.name+' · '+t.id,'HUP-600820',t=>{
  const edge=data('borders').find(r=>r.site===t.site)
  const ss=source(t.site),gps=data('gps').filter(v=>v.plot===t.plot&&t.plot)
  return title(t.name)+(t.site?p(globe(t.site)):warn(t.reason))+(edge?warn('The world outline places this position in '+edge.other+', '+edge.to_HU_m+' m from mapped Hungary. The reference remains inside the Hungarian mining plot.')+p(csv('borders','All ten border checks')):'')+(ss?p(srcLink(ss)):'')+
   (t.row?p(jump('gps/'+t.row,'Check the GPS location')):table([['BATER',t.plot],['Holder field',t.holder],['Status',t.status],['Start field',t.start],['Mining method',t.kind],['Materials',t.raw],['English',[t.primary,t.secondary].filter(Boolean).join(', ')],['Codes as filed',t.codes],['Plot km²',t.km2],['Computed m²',t.area_m2],['Components',t.parts],['Holes',t.holes],['Reference to edge',t.edge_m+' m'],['KML ID',t.key]])+
    warn(t.plot==='200500'?'Historical yearbook reference only. No holder listed.':'A point inside the largest polygon locates the plot. It need not mark an entrance or active excavation.')+
    p(gps.map(v=>jump('gps/'+v.row,'GPS '+v.row)).join(' · '))+
    (t.name.startsWith('Recsk II.')?p(jump('recsk/'+t.plot,'See the other Recsk II')):'')+
    p(link(u['hu.html'],'SZTFH')+' · '+link(u['hu.kmz'],'Hungarian KMZ')+' · '+link(u['en.kmz'],'English KMZ')+' · '+csv('records','Full records')))
 })
}
