function ghatView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['traverse']
 const arg=route
 const u=ghatData.urls,cache={}
 function data(k){
  const [fields,values]=ghatData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={traverse:'Across a contact',windows:'54 candidates',contrasts:'One product',marks:'Quarry codes',stops:'Field stops',field:'Survey',links:'Code checks',lists:'District lists',map:'State map',waters:'Water',leases:'Leases',growth:'Growth',fluids:'Inclusions',profiles:'Carbon release',oxygen:'Muruntau'}
 const jump=(k,l,on=false)=>go('ghat/'+k,l,on)
 const csv=(k,l)=>link(repo+'Ghat-'+k+'.csv',l)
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
  const searchable=rows.length>50
  const search=searchable?'<label class="ghFind">Find a record<input id="ghQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="ghCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="ghatPanel"><h3>India · Quarry surveys</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('ghPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="ghRead"></div>'+p(link(repo+'Ghat.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('ghPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('ghQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.values(r)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('ghCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('ghPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('ghPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('ghRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('ghRead'),permalink=s=>p(link('#registers/ghat/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
   if(tab==='traverse'){
    $('ghMode').onchange=event=>{
     mineral=event.target.value
     $('ghSection').innerHTML=transect(r)
    }
   }
  }
  sel.onchange=paint
  paint()
 }
 const multi=(k,ids,f)=>ids?ids.split('|').map(id=>jump(k+'/'+id,f(id))).join(' '):''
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
 const source=(r,label='Open source')=>link(u[r.file]+'#page='+r.page,label+' · p. '+r.page)
 const pos=t=>t.lat+'° N · '+t.lon+'° E'
 const where=t=>t.site?p(globe(t.site)):warn('Off globe · '+t.hold)
 const browse=(intro,label,name,def,render)=>show(intro,label,data(tab),'key',name,def,t=>render(t)+details(t,tab))
 const rowLink=(r,k)=>jump(k+'/'+r.key,r.key)
 const dx=t=>t.key+' · '+t.name
 const field=t=>t.district+' · '+t.taluk+' · '+t.location
 const listed=t=>t.key+' · '+(t.locality||t.village)+' · '+(t.rock||t.material)
 const loc=t=>t.locality+' · '+t.method
 const notice='A repeated symbol can represent multiple pits. The draw order cannot identify a quarry.'
 const steps=()=>data('traverse')
 const modes=['Quartz','Plagioclase','K-feldspar','Garnet','Biotite','Orthopyroxene','Graphite','Ilmenite']
 let mineral='Biotite'
 function transect(t){
  const x=v=>25+(v-140)*.7
  const a=x(t.x_px)
  const top=Math.max(...steps().map(r=>Number(r[mineral])||0))
  return svg('Schematic positions at Mannantala, with percent '+mineral+' and approximate carbon yield per sample',218,
   '<rect x="97" y="6" width="51" height="204" rx="5" fill="#1f4946"/>'+
   txt(9,19,'Gneiss',muted)+txt(161,19,'Charnockite band at M4',mint)+line(150,15,122,15,mint,1)+
   line(a,45,a,64,amber,1)+line(15,53,322,53,muted,1)+
   txt(9,83,mineral+' · modal %',amber)+txt(249,83,'Max '+top+'%',amber)+txt(9,162,'Carbon · ppm, from Fig. 13D',mint)+
   steps().map(r=>{
    const z=x(r.x_px)
    return dot(z,53,t.key===r.key?amber:blue,4)+txt(z-9+(r.key==='M4'?5:r.key==='M3'?-2:0),39,r.key,r.key===t.key?amber:'#deebee')+
     (r[mineral]==='—'?txt(z-5,131,'–',muted):line(z,135,z,135-r[mineral]*39/top,amber,7))+
     (r.carbon_ppm?line(z,208,z,208-32*r.carbon_ppm,mint,7):txt(z-6,204,'–',muted))
   }).join('')+line(12,136,322,136,muted,1)+line(12,209,322,209,muted,1))
 }
 if(tab==='traverse')browse(p('A dark band cuts through pale gneiss at Mannantala quarry in Kerala. Which changes survive a list of mineral names?'),'Sample across the contact',r=>r.key+' · '+r.lithology,'M4',r=>{
  const base=steps()[1],m4=steps()[3]
  return '<div class="irSelect">'+pick('ghMode','Compare a mineral with carbon release',modes.map(m=>[m,m]),mineral)+'</div>'+
   title(r.key+' · '+r.lithology)+'<div id="ghSection">'+transect(r)+'</div>'+
   p('The study compares M2 with M4. Seven minerals persist. Biotite drops by 6.5 percentage points and orthopyroxene appears. The author estimates that biotite alone could supply only 1.8 of the observed 4.6 volume units of pyroxene.')+
   p(jump('growth/2','Test the reaction')+' '+jump('windows/L01','Try the 54 lists'))+
   table([['Modal %',r===m4||r===base?'M2  /  M4':'M2  /  M4  /  '+r.key],...modes.map(k=>[k,(r===m4||r===base?[base[k],m4[k]]:[base[k],m4[k],r[k]]).join('  /  ')]),['Column total',r.total+'%'],['From M4',r.key==='M4'?'Reference':'≈ '+r.cm_from_M4+' cm'],['Carbon yield',r.carbon_ppm?'≈ '+r.carbon_ppm+' ppm C':'No Fig. 13D point'],['δ¹³C',r.delta13C_permil?'≈ '+r.delta13C_permil+'‰':'No Fig. 13D point']])+
   p('Positions follow Fig. 3. Table 1 gives modal percentages. A dash preserves the printed entry. Carbon estimates come from the two marker series in Fig. 13D. They describe gas released from quartz during heating.')+
   warn('The text gives −8.2‰ for charnockite and −9.8 to −12.1‰ for gneiss. The plotted M11 point is near −16‰. Keep the discrepancy visible. These samples are spatial neighbours, not a time series.')+
   p([pdf('osa',15,'Traverse'),pdf('osa',17,'Table 1'),pdf('osa',35,'Carbon plot'),pdf('osa',36,'Interpretation'),pdf('osa',37,'Transport models')].join(' · '))+
   p(jump('fluids/1','Check the Raman spectrum')+' '+jump('contrasts/KQF-2','Look for a field lead'))
 })
 if(tab==='windows')browse(p('All six Mannantala samples shrink to “quartz” when we keep only exact names found anywhere in the 54 candidate lists. What else would look the same?'),'Candidate',t=>t.key+' · '+t.place,'L01',t=>
  title(t.place+' · '+t.mineral)+table([['Candidate records',t.listings],['Include quartz',t.contains],['With target listed',t.yes],['Target unlisted',t.no],['Only quartz',t.exact]])+
  p('Across 2,851 entries, 331 have only quartz on the filtered list. In 36 windows both sides include quartz somewhere.')+
  p('Field check · '+esc(t.test))+warn('This tests vocabulary loss. No species aliases were forced. It does not identify a Kerala reaction in another district.')+
  p(jump('traverse/M4','See all eight rows')+' '+go('pamir/windows/'+t.key,'Inspect the original pairs'))+p(csv('windows','Counts and exact record IDs')+' · '+link(repo+'Overprint-records.csv','Candidate lists')))
 if(tab==='contrasts')browse(p('Of 178 survey rows linked to multiple building-stone codes with rock names, 37 include different rock names. Keep one village and codes mentioned once and 33 of 159 still differ.'),'Survey group',t=>t.key+' · '+t.village+' · '+t.different+' rock labels','KQF-2',t=>
  title(t.village+' · '+t.area)+p(esc(t.labels))+
  table([['Codes',t.count],['Single village, codes used once',t.single_village||'No'],['Only charnockite and garnet biotite gneiss',t.pair||'No']])+
  p(multi('links',t.links,id=>related('links','key',id)[0].code+' · '+related('links','key',id)[0].rock))+
  p(rowLink(t,'field')+' '+jump('traverse/M4','Compare a measured contact'))+
  warn('These are grouped reports. Check whether the rock types touch. Look for a cut fabric, reaction rims or relict grains before interpreting an overprint.'))
 if(tab==='marks')browse(p('Three detailed maps preserve five labels. On two sheets, two quarry codes occupy the same printed position. The state map loses that distinction.'),'Printed code',t=>t.key+' · '+t.name,'242',t=>
  title('DMG '+t.key+' · '+t.name)+
  table([['Red marks here',t.red],['Label x / top (pt)',t.label_left+' / '+t.label_top],['Other control positions',t.controls],['Median / max residual',t.median_m+' / '+t.max_m+' m'],['Held-out symbol gap',t.gap_m+' m'],['Detail to guide stop',t.guide_m+' m']])+
  p('The fit excludes this symbol. Residuals compare the two maps, which may share the same underlying survey.')+
  p(jump('lists/'+t.listed,t.listed)+' '+jump('map/'+t.near,t.near)+' '+jump('stops/'+t.stop+'-field-1','Field stop')+' '+jumpTo('links','listed',t.listed,r=>r.field))+
  warn(t.key==='242'?'The district name and rock are a lead. A kilometre separates the mapped symbol and the guide stop. The published slab has no DMG number.':'A single point can hide multiple codes. Proximity to the guide stop leaves sample identity open.')+
  p(source({...t,page:1},'Detail map')+' · '+link(u[t.legend],'Legend')+' · '+csv('fit','Control points')))
 if(tab==='stops')browse(p('The 2016 excursion guide gives GPS stops. Compare each with the nearest three field records and state symbols using WGS84 distances.'),'Stop and inventory',t=>t.name+' · '+t.register+' · '+t.rank,'3-field-1',t=>
  title(t.name)+p(esc(t.latitude+' N · '+t.longitude+' E (DMS)'))+
  table(related('stops','stop',t.stop).map(q=>[q.neighbour+(q.key===t.key?' ◀':''),q.metres+' m']))+
  p(jump(t.register+'/'+t.neighbour,'Open '+t.neighbour)+' '+jumpTo('marks','stop',t.stop,r=>'Code '+r.key))+
  p(esc(t.lead))+warn('A stop may be near an entrance or on the approach. These distances cannot identify a sample face.')+
  p(link(ghatData.guide,'Shaji et al. · itinerary')+(t.stop==='3'?' · '+jump('growth/6','Read the slab'):''))
 )
 if(tab==='field')browse(p('813 rows from the 2020–21 field programme. Some places have several sublocations and some rows refer to groups.'),'Field location',t=>t.key+' · '+field(t),'KQF-89',t=>
  title(field(t))+where(t)+table([['Status',t.status],['Survey code on row',t.code],['Group anchor',t.anchor_row+' · '+t.group_code],['DMG as read',t.dmg],['Printed latitude',t.latitude],['Printed longitude',t.longitude],['Area · ha',t.area_ha],['Wall · ft',t.wall_ft]])+
  p(jumpTo('links','field',t.key,r=>r.code||r.decision)+' '+jumpTo('contrasts','key',t.key,()=>'Compare rocks')+' '+jump('waters/'+t.key,'Water status')+' '+jumpTo('stops','neighbour',t.key,r=>r.name))+
  p(source({...t,file:t.report+'.pdf'},'Field table')+' · grid '+t.grid+' · row '+t.row+(t.continued?' · continued p. '+t.continued:''))+
  (t.key==='KQF-612'?warn('The other copy prints the same longitude. No leading digit removed.')+p(pdf('path2',46,'Compare copy')):''))
 if(tab==='links')browse(p('Only complete cells of comma-separated integers enter this comparison. A single list row matched 1,036 mentions of 1,018 different entries.'),'Code mention',t=>t.key+' · '+(t.code||t.decision)+' · '+t.rock,'KQF-89-1',t=>
  title(t.district+' · '+t.decision)+table([['DMG cell',t.cell],['Token',t.code],['Other register',t.listed],['Mentions',t.mentions],['Product',t.material],['Rock',t.rock],['Village',t.village],['Locality',t.locality]])+
  p(jump('field/'+t.field,'Survey row')+' '+multi('lists',t.candidates,x=>x)+' '+jumpTo('contrasts','key',t.field,()=>'Full group'))+
  warn(t.material==='Ordinary Sand'?'The old list says ordinary sand and the survey concerns crystalline quarries. Check the identifier before using this link.':'The code belongs to the printed row. Do not transfer status or lithology between points.'))
 if(tab==='lists')browse(p('Seven district lists and six Malappuram taluk lists. These entries retain source names for rocks. They have no independently assigned coordinates.'),'List row',listed,'D1-242',t=>
  title(t.key+' · '+(t.locality||t.village))+table([['District',t.district],['Taluk',t.taluk],['Village',t.village],['Code',t.code],['Product',t.material],['Rock',t.rock],['Inventory date',t.date],['Status',t.status]])+
  p(source(t,'District register')+' · grid '+t.grid+' · row '+t.row)+
  p(jumpTo('links','listed',t.key,r=>r.field)+' '+jumpTo('marks','listed',t.key,r=>r.name)+' '+jumpTo('waters','key',t.key,()=>'Water record'))+
  (t.key.startsWith('D1-644-')?warn('The district register repeats this identifier. Both rows are retained.'):warn(notice)))
 if(tab==='map')browse(p('The state mosaic has 4,769 quarry symbols across eight districts. Of those, 3,680 enter the globe. Treat positions as approximate to a kilometre or coarser.'),'State symbol',t=>dx(t)+' · '+(t.material||t.hold),'KQM-1349',t=>
  title(t.name)+where(t)+table([['Type',t.material],['Approximate',pos(t)],['Layer / ordinal',t.layer+' / '+t.ordinal],['Glyph / RGB',t.marker+' / '+t.colour],['Origin x / y',t.x+' / '+t.y],['Two fits differ by',t.check_m+' m'],['Outside district',t.outside_m+' m']])+
  p(jumpTo('marks','near',t.key,r=>'Code '+r.key)+' '+(t.first?jump('map/'+t.first,'First mark'):jumpTo('map','first',t.key,r=>r.key)))+
  warn(notice+' Agreement between fits measures internal consistency only.')+p(pdf('state',1,'State mosaic')+' · '+pdf('loc1',1,'Kollam key')+' · '+pdf('loc2',1,'Second key')))
 if(tab==='waters')browse(p('449 of 813 survey rows mention water, including 22 mixed entries. The older Malappuram lists mention water in 239 of 1,789 entries. Different places and dates prevent a trend comparison.'),'Water statement',t=>t.key+' · '+t.taluk+' · '+t.reading,'KQF-89',t=>
  title(t.reading)+table([['District',t.district],['Taluk',t.taluk],['Source status',t.status],['When',t.dated],['Location / code',t.location]])+
  p(jump(t.source+'/'+t.key,'Open original row')+' '+(t.site?globe(t.site):''))+
  warn('A water-filled report concerns the survey date. It cannot identify the water source, current depth or cause. Silence does not mean dry.'))
 if(tab==='leases')browse(p('Five mine references from filings. The globe shows the midpoint of each pair of latitude and longitude limits.'),'Lease',dx,'GHM-2',t=>
  title(t.name)+where(t)+table([['Area',t.district],['Materials',t.material],['Latitude N · DMS',t.lat1+' to '+t.lat2],['Longitude E · DMS',t.lon1+' to '+t.lon2],['Diagonal',km(t.diagonal_m)],['Midpoint',pos(t)],['Status',t.status],['Document',t.dated],['Yearbook',t.fid]])+
  p(esc(t.decision))+warn('The midpoint can fall outside the mine.')+p(esc(t.locator))+p(source(t)+(t.key==='GHM-2'?' · '+pdf('sd0',66,'Operating history')+' · '+pdf('sd2',167,'Follow-up'):t.key==='GHM-1'?' · '+pdf('siv',63,'Second report'):''))
 )
 if(tab==='growth')browse(p('A rim, a replacement and an association make different claims. Read each observation with its limit.'),'Observation',t=>t.locality+' · '+t.second,'6',t=>
  title(t.locality)+table([['Feature A',t.first],['Feature B',t.second],['Basis',t.evidence]])+warn(t.limit)+p(source(t)+' · '+esc(t.locator))+
  p(jumpTo('fluids','locality',t.locality,r=>r.method)+(t.locality==='Mannantala'?jump('traverse/M4','See traverse'):t.locality.startsWith('Kottavat')?jump('marks/242','Check code 242'):'')))
 if(tab==='fluids')browse(p('Observations, comparisons and calculations are shown separately. A reported range may cover many inclusions.'),'Fluid evidence',loc,'13',t=>
  title(t.locality)+table([['Host / setting',t.host],['Method',t.method],['Reported',t.reported],['Scope',t.scope]])+warn(t.caution)+
  (t.trial_low?p('If these endpoints represent final ice melting in H₂O–NaCl without clathrates, the range implies <b>'+t.trial_low+'–'+t.trial_high+' wt% NaCl equivalent</b>. No other salt system has been fitted.')+p('For depression d in °C, calculate 1.78d − 0.0442d² + 0.000557d³. '+link('https://publications.iodp.org/proceedings/376/102/376_102.html','Eq. 2')):'')+
  p(source(t)+' · '+esc(t.locator))+p(jumpTo('growth','locality',t.locality,r=>r.second)+(t.locality==='Ponmudi'?jump('profiles/C700','Heating curves'):'')))
 if(tab==='profiles')browse(p('At Ponmudi, quartz from gneiss and incipient charnockite released the most carbon near the same heating step.'),'Figure 2 marker',t=>t.rock+' · '+t.step_C+' °C','C700',t=>{
  const all=data('profiles'),g=all.filter(r=>r.step_C===t.step_C)
  let s=''
  for(let i=0;i<8;i++){
   const x=27+i*40
   for(const j of [0,1]){
    const r=all[i+8*j],c=j?mint:amber
    s+=line(x+j*10,126,x+j*10,126-159*r.yield_ppm_C,c,7)
   }
   s+=txt(x-8,145,all[i].step_C,all[i].step_C===t.step_C?'#ffffff':muted)
  }
  return svg('Approximate carbon release per degree, steps spaced equally',163,txt(9,16,'Gneiss',amber)+txt(120,16,'Incipient charnockite',mint)+s+line(9,127,329,127,muted,1))+
   title(t.step_C+' °C · estimated from the plot')+table(g.map(q=>[q.rock,q.yield_ppm_C+' ppm/°C · δ¹³C '+q.delta13C_permil+'‰']))+
   warn('The bars show heating steps in °C at equal spacing. These are laboratory release temperatures. They do not give trapping temperatures. The plotted markers are approximate.')+
   p(pdf('nasa77',2,'Figure 2 and methods')+' · '+jump('fluids/5','Check plagioclase'))
 })
 if(tab==='oxygen')browse(p('Muruntau · Table 39 separates quartz oxygen measurements from calculated water. Three of five printed sample totals disagree with the sum of the rows.'),'Table row',t=>t.phase+' · '+t.location,'36',t=>
  title('Quartz '+t.phase)+table([['Locality',t.location],['Quartz δ¹⁸O · ‰',t.quartz_permil],['Formation °C',t.temp_C],['Model water δ¹⁸O · ‰',t.model_water_permil],['Printed n',t.n],...(t.subtotal?[['Row sum',t.subtotal],['Printed minus sum',t.difference]]:[])])+
  p(esc(t.note))+warn('Oxygen in water is an equilibrium calculation. The table preserves uncertain temperatures and endpoint order. No discrepancy was redistributed.')+
  p(pdf('dis',183,'Table 39')+' · '+pdf('dis',167,'Vein ages')+' · '+pdf('dis',164,'Sample key'))+
  p((t.bulk?go('pamir/bulk/'+t.bulk,'Bulk chemistry')+' ':'')+['26','33','39','46','54'].map(k=>jump('oxygen/'+k,related('oxygen','key',k)[0].phase)).join(' ')))
}
