// Thai map objects, operators and industry counts have different units of observation.
const lampangLayer=(()=>{
 const credit=()=>link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')+' via Geofabrik · '+link('https://data.humdata.org/dataset/cod-ab-tha','Royal Thai Survey Department / OCHA')+' · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY 3.0 IGO')
 const name=t=>t.english||t.name||(t.landuse==='quarry'?'Unnamed quarry':'Unnamed mine area')
 function add(dest,rows){
  for(const t of lampangData.osm)if(t.site){
   const title=name(t),detail=t.resource||t.product||'Material unspecified',kind=(t.landuse==='quarry'?'Quarry':'Mine area')+' · OSM 2027'
   const kinds=['dTHmap',t.landuse==='quarry'?'dTHquarry':'dTHmine']
   if(t.resource)kinds.push('dTHgoods')
   if(t.province_all.includes(' '))kinds.push('dTHedge')
   const words=[t.site,t.name,t.english,t.operator,t.prov,t.amphoe,t.tambon,t.thai,kind,detail,title,'Thailand',
    t.key==='W1525860894'?'Akara Chatree':t.key==='W475846688'?'Silachai':''].join(' ')
   dest.set(t.site,{code:'TH',key:t.key,title,detail,kind,kinds,words,where:[t.tambon,t.amphoe,t.prov].join(' · ')})
   rows.push([+t.lon,+t.lat,title,'Thailand',detail,'',kind,t.site])
  }
 }
 function card(t){
  return '<h3>'+esc(t.title)+'</h3><p>'+esc(t.where)+'</p><p>'+esc(t.kind)+' · '+esc(t.detail)+
   '<br>Polygon interior. Activity unknown.<br>'+credit()+'</p><button class="mineAction" data-sh="lampang/areas/'+t.key+'">Inspect the outline and sources ↗</button>'
 }
 return {add,credit,name,card,passes:(t,k)=>t?.code==='TH'&&t.kinds.includes(k)}
})()

function lampangView(focus,{go,pick,repo}){
 const d=lampangData
 const jump=(k,s,on)=>go('lampang/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Lampang-'+k+'.csv',s)
 const src=(f,s,i)=>link(d.sources.find(t=>t.key===f+(f.includes('.')?'':'.pdf')).url+(i?'#page='+i:''),s)
 const page=(f,n,s)=>src(f,s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#d8e6f4',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470',blue='#9fbdff'
 const pin=k=>anchor('mine/'+k,'Locate on globe ↗')
 const ref=(t,k)=>jump(t+'/'+k,k)
 function plan(rows,focus){
  const lines=rows.map(a=>JSON.parse(a.sketch).flat())
  const pts=lines.flat(2)
  const sx=111.195*Math.cos(+rows[0].lat*Math.PI/180),sy=111.195
  const [x,y]=[0,1].map(i=>Math.min(...pts.map(t=>t[i])))
  const dx=sx*(Math.max(...pts.map(t=>t[0]))-x),dy=sy*(Math.max(...pts.map(t=>t[1]))-y)
  const z=Math.min(292/dx,181/dy)
  const X=v=>+(163+(sx*(v-x)-dx/2)*z).toFixed(2),Y=v=>+(119-(sy*(v-y)-dy/2)*z).toFixed(2)
  const bar=[.001,.002,.005,.01,.02,.05,.1,.2,.5,1,2,5,10].filter(t=>t*z<=64).pop()||.001
  let body=txt(14,19,'Mapped outlines',teal)+txt(311,19,'N ↑',blue,'end')
  for(let i=0;i<rows.length;i++){
   const active=rows[i].key===focus.key,c=active?teal:blue
   body+='<path fill-rule="evenodd" stroke="'+c+'" fill="'+c+'" fill-opacity="'+(active ? .17 : .05)+'" stroke-width="1.4" '+(active?'':'stroke-dasharray="3 2"')+' d="'+lines[i].map(r=>'M'+r.map(p=>X(p[0])+' '+Y(p[1])).join('L')+'Z').join('')+'"/>'
   const t=rows[i]
   if(active)body+='<circle cx="'+X(t.lon)+'" cy="'+Y(t.lat)+'" r="4.2" fill="'+gold+'" stroke="#081b2b"/>'
  }
  return svg('North up · '+'approximate map outlines',326,245,body+
   '<path d="M14 228h'+(bar*z)+'" stroke="white" stroke-width="2"/>'+txt(21+bar*z,232,bar<1?bar*1000+' m':bar+' km')+
   txt(312,232,rows.length>1?'Dashed · nearby':'OSM · Jan 2027',teal,'end'))
 }
 const province=k=>d.ledger.find(t=>k===t.province)
 const ledger=k=>jump('ledger/'+province(k).key,province(k).name)
 const links=(arr,fn)=>arr.length?p(arr.map(fn).join(' · ')):''
 const split=s=>s?s.split(' '):[]
 const sil='W475846688',chat='W1525860894',ban='THA.068.008.008'
 const silRefs=()=>p(jump('directory/M068-30','Holder 30')+' · '+jump('directory/C068-2','Crusher 2')+' · '+jump('directory/D068-2','Dressing 2')+' · '+ref('facilities','THA0175'))
 function silachai(){
  return h('One name, three activities')+p(go('ranong/rights/F2875','Read concession 30160/16062 ↗'))+p('Silachai appears under all three roles at Ban Thamniap. '+page('eia',3,'ONEP · renewal request 2/2563')+
   ' names 30160/16062, construction limestone and dolomite. This establishes an application only. '+page('usgs',9,'USGS 2024')+' lists capacity.')+silRefs()+
   warn('Three outlines intersect this subdistrict. Only one carries the company name. Its function and lease limits remain open.')
 }
 function chatree(){
  return h('Chatree · where the records diverge')+p(go('ranong/inclusions/T9-1','Read 117 secondary inclusions ↗')+' · '+go('ranong/rights/F2228','Akara concessions'))+p(ref('positions','ASI-1408')+' lies '+d.chatree_km.toFixed(1)+' km from '+ref('positions','SWA-THA022')+'. '+page('kings',15,'Kingsgate, 2023')+
    ' names Phichit, Phetchabun and Phitsanulok. The outline spans the first two. The southern USGS point is in Chon Buri.')+
   p(page('lease',16,'May 2024 · tenure')+' reports 16 mining and 8 waste dump leases totalling 11.85 km². A single mapped outline spans about 6.16 km². Their boundaries are not interchangeable.')+
   p(src('mine.html','Operating history')+' · The March 2023 restart followed the 2021 count. '+ref('facilities','THA0043')+' groups gold and silver.')+
   p(jump('areas/'+chat,'Inspect Akara outline')+' · '+jump('ledger/THA-054','Phichit counts'))
 }
 function areas(t){
  const isBan=split(t.subdistrict_all).includes(ban)
  const set=isBan?d.osm.filter(a=>split(a.subdistrict_all).includes(ban)):[t]
  return h(lampangLayer.name(t))+(t.site?p(pin(t.site)):warn('Off map · '+t.hold))+
   plan(set,t)+p('North up · simplified. Orange dot marks the interior used for screening. '+lampangLayer.credit())+
   links(set.length>1?set:[],r=>ref('areas',r.key))+
   grid([['Name tag',t.name],['English tag',t.english],['Land use',t.landuse],['Industrial',t.industrial],['Resource',t.resource||'Unknown'],['Operator',t.operator],['Area · m²',(+t.area_m2).toLocaleString('en-US')],['Latitude, longitude',t.lat+', '+t.lon],['Subdistrict',t.tambon+' '+t.thai],['District',t.amphoe],['Province',t.prov],['Subdistricts touched',split(t.subdistrict_all).length]])+
   p('Province intersections · '+(split(t.province_all).map(ledger).join(' · ')||'None'))+
   p(link('https://www.openstreetmap.org/'+(t.key[0]==='W'?'way/':'relation/')+t.key.slice(1)+'/history',t.key+' · history')+' · '+file('osm','Frozen geometry record'))+
   warn('An outline can include plant or spoil. Activity, operator and material require separate evidence.')+
   (t.key===chat?chatree():isBan?silachai():'')+
   h('Directory entries in intersected subdistricts')+
   (links(d.directory.filter(a=>split(a.subdistricts).some(k=>split(t.subdistrict_all).includes(k))),r=>jump('directory/'+r.key,r.key+' · '+r.role))||p('No overlap in this regional directory.'))+
   p('Locality overlap alone cannot identify the working.')
 }
 function positions(t){
  return h(t.name)+(t.decision==='Disputed'?warn('Position disputed · removed from map. Original coordinates retained.'):p(esc(t.decision)+' · '+pin(t.key)))+
   grid([['Inventory',t.key],['Source year',t.source_year],['Material',t.commodity],['Stated place',t.location],['Point province',t.prov],['Latitude, longitude',t.lat+', '+t.lon],
    ['Source angles',[t.dms_lat,t.dms_lon].filter(Boolean).join(' · ')],['Angular vs decimal · km',t.dms_offset_km],['Precision code',t.precision]])+
   p('Point falls in '+ledger(t.province)+' · '+lampangLayer.credit())+
   p((t.key.startsWith('ASI')?src('asia22.zip','USGS Asia · POSITION '+t.key.slice(4)):file('positions','Core position screen'))+' · '+file('positions','Review CSV'))+
   (['ASI-1408','SWA-THA022'].includes(t.key)?chatree():t.key==='ASI-1414'?p('Compare '+ref('facilities','THA0066')+' in Loei. No coordinate transfer.'):'')
 }
 function ledgerPage(t){
  const records=tab=>d[tab].filter(a=>a.province===t.province)
  const q=records('operating')
  return h(t.name+' · '+t.thai)+p(go('ranong/provinces/'+t.key,'Inspect rights and 2012 directory ↗'))+grid([['Operating tally · 2021',t.reported||'No row'],['Commodity rows',t.materials],['USGS facilities',t.yearbook],['Without a placement',t.unplaced],['Directory · holders',t.holders],['Crushing / dressing',t.crushing+' / '+t.dressing],['Outline interiors',t.interiors],['Outlines touching',t.touching],['Resource tags at interiors',t.resources]])+
   warn(t.reported&&t.interiors==='0'?'Survey lead · reported operations, no mapped interior.':'Partial, differently dated sources. Missing rows do not establish absence. Counts can overlap.')+
   p(lampangLayer.credit())+h('Operating counts · BE 2564')+
   (q.length?grid(q.map(r=>[r.kind,r.count+' · row '+r.key.slice(1)])):p('No row in this table.'))+
   p(src('sector.csv','DPIM original CSV')+' · '+file('operating','Crosswalk')+' · '+file('ledger','77 provinces'))+
   h('11 provinces with reported operations and no mapped interior')+
   links(d.ledger.filter(r=>r.reported&&r.interiors==='0'),r=>ledger(r.province))+
   h('USGS yearbook')+(links(records('facilities'),r=>jump('facilities/'+r.key,r.key+' · '+r.operator))||p('No entry.'))+
   h('Upper South directory')+(links(records('directory'),r=>ref('directory',r.key))||p('No listing in this selection.'))+
   h('Overlapping footprints')+(links(d.osm.filter(a=>a.site&&split(a.province_all).includes(t.province)),r=>ref('areas',r.key))||p('None mapped.'))+
   h('Positions checked here')+(links(records('positions'),r=>ref('positions',r.key))||p('No position checked.'))
 }
 function directory(t){
  const local=d.osm.filter(a=>a.site&&split(t.subdistricts).some(k=>split(a.subdistrict_all).includes(k)))
  return h(t.role+' · '+t.prov)+grid([['Row in province',t.ordinal],['Licence as printed',t.licence],['Subdistrict / district',t.places],['Materials',t.materials]])+
   p(page('sil',t.pdf,'DPIM · printed p. '+t.printed+', PDF '+t.pdf)+' · '+ledger(t.province))+
   warn(t.role==='Holder / contractor'?'A listing can cover several workings or localities. Products are pooled within the row.':'A processing licence does not locate an extraction site.')+
   (t.note?p(esc(t.note)+' '+ref('facilities',t.candidate)):'')+
   (t.candidate==='THA0175'?silachai():'')+h('Same subdistrict · leads only')+
   (links(local,r=>jump('areas/'+r.key,r.key+' · '+lampangLayer.name(r)))||p('No outline in this selection.'))+p(file('directory','Directory transcription'))
 }
 function facilities(t){
  const leads=d.directory.filter(a=>a.candidate===t.key)
  return h(t.name)+grid([['Operator',t.operator],['Commodity / form',t.goods],['Source locality',t.place],['Inventory status',t.status],['As of',t.as_of],['Source records',t.records]])+
   p(ledger(t.province)+' · '+link(t.source,'USGS inventory')+' · '+file('facilities','Facility crosswalk'))+
   (t.site?p(pin(t.site)):warn('Unplaced in the yearbook layer. Leads below do not transfer coordinates.'))+
   links(leads,r=>jump('directory/'+r.key,r.key+' · '+r.note))+
   (t.key==='THA0175'?silachai()+p(jump('areas/'+sil,'Named outline')):t.key==='THA0043'?chatree():t.key==='THA0066'?p(ref('positions','ASI-1414')):'')
 }
 const paper=()=>link('https://doi.org/10.1111/rge.12246','Journal abstract')
 const report=()=>p(page('hk',55,'Methods')+' · '+page('hk',87,'Discussion of inclusion types')+' · '+paper())+
   warn('Huai Kham On remains unplaced. The two vertical scales on the report map run in opposite directions. No Chatree measurements are assigned here.')
 function plot(t){
  let body=''
  for(const [i,title,lo,hi,min,max]of [[0,'Homogenization · °C','total_Th_low_C','total_Th_high_C',100,350],[1,'Salinity · wt% NaCl equivalent','salt_low_wt_pct_NaCl_equiv','salt_high_wt_pct_NaCl_equiv',0,15]]){
   const y=22+126*i,x=v=>55+241*(v-min)/(max-min)
   body+=txt(14,y,title,teal)
   for(const [j,r]of d.fluids.slice(0,3).entries()){
    const c=r.key===t.key?gold:blue,v=y+22+23*j
    body+=txt(17,v+4,r.key,c)+'<path d="M'+x(r[lo])+' '+v+'H'+x(r[hi])+'" fill="none" stroke="'+c+'" stroke-width="6" stroke-linecap="round"/>'
    if(!i&&r.mode_C)body+='<circle cx="'+x(r.mode_C)+'" cy="'+v+'" r="3.7" fill="white" stroke="#061926"/>'
   }
   for(let j=0;j<=5;j++){
    const v=min+(max-min)*j/5
    body+=txt(x(v),y+92,v,blue,'middle')
   }
  }
  return svg('Reported intervals for IA, II and IB. White dots show temperature modes.',326,242,body)
 }
 function histogram(t){
  if(!t.table_row)return ''
  let body='',totals=[]
  for(const [i,axis]of ['Total Th °C','wt% NaCl equivalent'].entries()){
   const bins=d.bins.filter(r=>r.population===t.key&&r.axis===axis)
   const n=bins.reduce((s,r)=>s+(+r.count),0)
   totals.push(n)
   const y=103+135*i,step=282/bins.length,c=i?teal:blue
   body+=txt(15,y-82,bins[0].panel+' · '+axis,c)+txt(310,y-82,'n = '+n,c,'end')
   body+='<path stroke="#536577" d="M22 '+y+'h282"/>'
   bins.forEach((r,j)=>{
    const x=22+step*j,h=+r.count*5
    if(h)body+='<rect x="'+(x+1)+'" y="'+(y-h)+'" width="'+(step-1)+'" height="'+h+'" fill="'+c+'"><title>'+esc(r.bin_from+'–'+r.bin_to+' · '+r.count)+'</title></rect>'+txt(x+step/2,y-h-4,r.count,'white','middle')
    if(j%(bins.length/5)===0)body+=txt(x,y+16,r.bin_from,blue,'middle')
   })
   body+=txt(304,y+16,bins.at(-1).bin_to,blue,'middle')
  }
  return h('Type '+t.key+' · counts in Figure 6')+svg('Figure 6 counts. '+totals[0]+' temperatures and '+totals[1]+' salinities.',326,265,body)+
   p((totals[0]===totals[1]?'Equal totals do not establish pairing.':'One fewer salinity than temperature. The cause is unknown.')+
    ' Bin edges are read from the axes. Some end bins differ from the reported ranges.')+
   p(page('hk',44,'Figure 6')+' · '+page('hk',107,'Second copy')+' · '+file('bins','All bin counts'))
 }
 function fluids(t){
  const pair=s=>s?s.split(' ').join(' to '):''
  const binary=t.final_ice_C
  return h('Huai Kham On · type '+t.key)+p(esc(t.phase)+' · quartz · '+esc(t.stage))+plot(t)+
   p('White dots show modes. Ranges are independent. No temperature–salinity pair for an individual inclusion can be recovered here.')+
   (t.table_row?grid([['Total Th · °C',t.total_Th_low_C+' to '+t.total_Th_high_C],['Mode · °C',t.mode_C],['wt% NaCl equiv.',t.salt_low_wt_pct_NaCl_equiv+' to '+t.salt_high_wt_pct_NaCl_equiv],
     ...(binary?[['First ice · °C, table',pair(t.first_ice_C)],['First ice · °C, text',pair(t.prose_first_ice_C)],['Final ice · °C, table',pair(t.final_ice_C)],['Final ice · °C, text',pair(t.prose_final_ice_C)],
      ['Binary wt% · table ice',pair(t.binary_from_table_wt_pct)],['Binary wt% · text ice',pair(t.binary_from_prose_wt_pct)]]:
      [['Clathrate · °C',pair(t.clathrate_C)],['CO₂ melt · °C, table',pair(t.CO2_melt_C)],['CO₂ melt · °C, text',pair(t.prose_CO2_melt_C)],['CO₂ Th · °C',pair(t.CO2_Th_C)]])])+
    warn(binary?'Final ice differs between text and table. Neither binary recalculation recovers the published interval. The authors infer Ca and Mg from first melting. No ion assay is reported here.':
     'The CO₂ melting endpoint differs. Salinity comes from clathrate melting. The binary ice formula does not apply.')+
    p(page('hk',37,'Table 1 · row '+t.table_row)+' · '+file('fluids','Transcription and sensitivity')):
    warn('Type III is qualitative. No Table 1 range.'))+
   p('The study used 20 samples from stages I–III and a Linkam 10002L stage at Akita. Reported uncertainties are ±0.2 °C for Th and ±0.1 °C for ice melting.')+
   histogram(t)+p('For gold-related IA and II the '+page('hk',3,'report abstract')+' gives 260–280 °C. The '+paper()+' gives 240–280 °C. Neither describes the full populations.')+
   links(d.fluids,r=>jump('fluids/'+r.key,'Type '+r.key))+p(jump('growth/III','Inspect stage III'))+report()
 }
 function growth(t){
  return h('Huai Kham On · stage '+t.key)+p(esc(t.description))+warn(t.limit)+
   links(d.growth,r=>jump('growth/'+r.key,'Stage '+r.key,r.key===t.key))+
   p('Crosscutting and assemblage sequence · '+page('hk',t.key==='I'?54:55,'lines '+t.lines)+' · '+page('hk',105,'Fig. 4')+' · '+file('growth','Stage register'))+
   h('Mineral isotopes')+links(d.isotopes.filter(r=>r.stage===t.key),r=>jump('isotopes/'+r.key,r.sample+' · '+r.phase))+
   (['I','II','III'].includes(t.key)?p('Inclusion populations spanning I–III · '+ref('fluids','IA')+' · '+ref('fluids','II')+(t.key==='III'?' · fractures '+ref('fluids','IB'):'')):p('No stage-specific inclusion range assigned.'))+report()
 }
 function isotopes(t){
  return h('Huai Kham On · '+t.sample)+grid([['Material',t.phase],['Stage',t.stage],['δ¹⁸O · ‰ SMOW',t.d18O_SMOW_permil],['δ¹³C · ‰ PDB',t.d13C_PDB_permil]])+
   p(page('hk',35+Number(t.table),'Table '+t.table+' · row '+t.row)+' · '+file('isotopes','Stable isotopes'))+
   (t.stage==='-'?'':p(jump('growth/'+t.stage,'Return to stage '+t.stage)))+
   warn('These are solid measurements. Sample punctuation is preserved. No pairing with an individual inclusion is implied.')+
   p('The '+paper()+' calculates water δ¹⁸O of +3.2 to +3.7‰ at an assumed 280 °C and interprets a metamorphic source.')+report()
 }
 const tabs={
  areas:['Outlines',d.osm,t=>lampangLayer.name(t)+' · '+(t.hold?'Held':t.tambon),areas,chat],
  positions:['Positions',d.positions,t=>t.name+' · '+t.decision,positions,'ASI-1408'],
  ledger:['Provinces',d.ledger,t=>t.name+' · '+t.thai,ledgerPage,'THA-068'],
  directory:['Directory',d.directory,t=>t.role+' · '+t.places,directory,'M068-30'],
  facilities:['USGS',d.facilities,t=>t.name,facilities,'THA0175'],
  fluids:['Inclusions',d.fluids,t=>t.phase,fluids],
  growth:['Growth',d.growth,t=>'Stage '+t.key,growth,'III'],
  isotopes:['Isotopes',d.isotopes,t=>t.sample+' · '+t.phase,isotopes]
 }
 const [tab='areas',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.areas
 $('shBook').innerHTML='<style>#thPanel{overflow-wrap:anywhere}#thPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#thPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#thPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#thPanel table{table-layout:fixed;width:100%;min-width:0}#thPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#thPanel th{width:43%}#thPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="thPanel"><h3>Thailand · Quarries and vein fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  p(go('ranong/plans/25361','Kaolin plan')+' · '+go('ranong/rights','Concessions')+' · '+go('ranong/growth','Chatree growth'))+
  (list.length>30?'<label>Find a record<input type="search" id="thFind" placeholder="Record ID, name or locality"></label>':'')+
  '<div id="thChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="thPrev">← Previous</button><button class="inlineButton" id="thNext">Next →</button></nav><div id="thRead"></div>'+
  p(link(repo+'Lampang.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('thPrev'),next=$('thNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('thChoose').innerHTML='No matching record';$('thRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('thChoose').innerHTML=pick('thPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('thPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('thRead').innerHTML=render(t)+p(anchor('registers/lampang/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('thFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>Object.values(t).join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
