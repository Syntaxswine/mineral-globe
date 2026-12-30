// An exact grid cell is useful evidence of location. Site identity requires another test.
function fellsCard(ref){
 const c=fellsStudy.coast.find(r=>r.ref===ref)
 const button=(k,t)=>'<button class="inlineButton" data-sh="fells/'+k+'">'+esc(t)+' ↗</button>'
 const notes=[]
 if(c?.extension==='1')notes.push('<p>Outside the common shoreline. Both grid tests place this point inside '+esc(c.area)+'.</p>'+button('coast/'+ref,'Check the ONS boundary'))
 else if(c&&(!c.unit||c.unit!==c.reprojected))notes.push(button('coast/'+ref,'Check a boundary disagreement'))
 if(ref==='829')notes.push(button('samples/20','Yew Tree · compare three names'))
 const change=fellsStudy.links.find(t=>t.old_ref===ref&&t.change==='Withdrawn')
 if(change)notes.push(button('locations/'+change.facility,'Why the yearbook link was withdrawn'))
 return notes.join('')
}
function fellsView(focus,{go,repo,pick,book}){
 const s=fellsStudy,u=s.urls,[tab='mix',arg='']=focus?focus.split('/'):['mix']
 const tabs={mix:'Mixing test',omit:'Remove a row',samples:'85 extracts',events:'Growth order',history:'Historic grids',locations:'UK links',coast:'Coastline'}
 const jump=(k,l,on=false)=>go('fells/'+k,l,on),csv=(k,l)=>link(repo+'Fells-'+k+'.csv',l)
 const direct=k=>link('#registers/fells/'+tab+'/'+k,'Direct link')
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const item=(title,t)=>'<article><b>'+esc(title)+'</b><p>'+t+'</p></article>'
 const table=rows=>'<table><tbody>'+rows.map(([a,b])=>'<tr><th scope="row">'+esc(String(a))+'</th><td>'+esc(String(b))+'</td></tr>').join('')+'</tbody></table>'
 const field=(label,values,def)=>'<div class="irSelect">'+pick('flPick',label,values,values.some(t=>t[0]===arg)?arg:def)+'</div><div id="flRead"></div>'
 const doc=(pg,t)=>link(u.article+'#page='+pg,t)
 const point=(i)=>s.ratios[+i-1]
 const tag=i=>point(i).site+' · '+point(i).host+' · '+point(i).sample
 const sample=(i,label=tag(i))=>jump('samples/'+i,label)
 const marks=t=>t.volume[0]+t.number
 const bgs=link('https://www.bgs.ac.uk/datasets/britpits/','Contains British Geological Survey materials © UKRI 2026')
 const ons=link(u.ons,'Source: Office for National Statistics licensed under the Open Government Licence v.3.0')+' · Contains OS data © Crown copyright and database right 2024'
 const locate=ids=>ids?ids.split('|').map(k=>go('map/'+k,'Locate '+k)).join(' · '):'No mapped BritPits point in this cell'
 const paths={all:'Alston · all 34 eligible rows',fluorite:'Alston · 22 fluorite extracts',without39:'Omit Langdon barite',without45:'Omit Settlingstones barite',noBarite:'Omit all barite',askrigg:'Askrigg · 12 fluorites outside the audit'}
 function show(content,fn){
  $('shBody').innerHTML='<section id="fellsPanel"><h3>Britain · from a mine to its fluids</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+content+'</section>'
  const sel=$('flPick'),box=$('flRead')
  if(!sel)return
  const paint=()=>{box.innerHTML=fn(sel.value)}
  sel.onchange=paint
  box.onclick=ev=>{
   const dot=ev.target.closest('[data-leach]')
   if(dot)jumpRow(dot.dataset.leach)
  }
  function jumpRow(id){box.querySelector('[data-shelf="fells/samples/'+id+'"]')?.click()}
  paint()
 }
 function chart(rows){
  const a=rows.map(t=>({x:+t.mass_ClNa,y:+t.mass_KNa,t})).sort((p,q)=>p.x-q.x)
  const maxX=Math.max(3,...a.map(t=>Math.ceil(t.x))),maxY=Math.max(.22,...a.map(t=>Math.ceil(t.y*10)/10))
  const px=x=>43+292*x/maxX,py=y=>211-174*y/maxY
  function edge(p){
   const b=[]
   for(const r of p){
    while(b.length>1){
     const [l,m]=b.slice(-2)
     if((m.x-l.x)*(r.y-l.y)-(m.y-l.y)*(r.x-l.x)>0)break
     b.pop()
    }
    b.push(r)
   }
   return b.slice(0,-1)
  }
  const shape=edge(a).concat(edge([...a].reverse())).map(t=>px(t.x)+','+py(t.y)).join(' ')
  const label=(x,y,t,color='#bcd4d9',anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+color+'">'+esc(String(t))+'</text>'
  const y0=py(.1875),x0=px(2.5)
  return '<svg viewBox="0 0 354 252" class="mdFig" role="img" aria-label="Mass ratios. Shading covers hypothetical mixtures of selected rows. The gold cross marks the scenario.">'+
    label(7,17,'K/Na','#d7ebee','start')+label(344,17,'+ Vugg · 2.5, 0.1875','#ffcb79','end')+
    [0,.25,.5,.75,1].map(f=>'<path stroke="#243e50" d="M43 '+py(f*maxY)+'h292 M'+px(f*maxX)+' 37v174"/>'+label(37,py(f*maxY)+4,+((maxY*f).toFixed(3)),'#bcd4d9','end')+label(px(f*maxX),228,maxX*f)).join('')+
    '<polygon points="'+shape+'" fill="#58c4c1" fill-opacity=".14" stroke="#559caa"/>'+
    '<path d="M'+x0+' 37V211 M43 '+y0+'H335" stroke="#b1915f" stroke-dasharray="3 4"/>'+
    a.map(({x,y,t})=>'<circle data-leach="'+t.id+'" cx="'+px(x)+'" cy="'+py(y)+'" r="4.7" fill="'+(t.host==='barite'?'#d399fa':t.host==='fluorite'?'#6ce6ca':'#abc4dc')+'" stroke="#102537"><title>'+esc(tag(t.id))+'</title></circle>').join('')+
    '<path d="M'+(x0-7)+' '+y0+'h14 M'+x0+' '+(y0-7)+'v14" stroke="#ffcb79" stroke-width="2.7"/>'+label(188,246,'Cl/Na')+'</svg>'
 }
 if(tab==='mix'||tab==='omit'){
  const omit=tab==='omit',all=s.mixtures[0].ids.split(' ')
  show('<h3>Can a mixture reach both ratios?</h3><p>Vugg starts its reactivated fluorite vein with K 15, Cl 200 and Na 80. Test those mass ratios together. Each dot represents a bulk inclusion extract.</p>'+
   (omit?field('One Alston row to leave out',s.omissions.map(o=>[o.omitted,tag(o.omitted)]),'39'):field('Select the evidence',Object.entries(paths),'fluorite'))+
   warn('The shading allows any combination weighted by sodium mass. It ignores reactions, sampling bias and whether these waters ever met. It tests arithmetic feasibility only.')+
   item('A second method','Eight fluorite analyses by laser ablation at Hilton and Rogerley give K/Na from 0.0585 to 0.1200. Sodium was estimated. No paired chloride measurement enters this comparison. '+go('pennines/12','Read the individual analyses'))+
   '<p>'+jump(omit?'mix':'omit',omit?'Compare host groups':'Try all 34 omissions')+' · '+sample(39,'Why Langdon matters')+' · '+link('https://github.com/Syntaxswine/vugg-simulator/commit/'+s.revision,'Vugg '+s.revision.slice(0,7))+'</p>'+
   csv('mixtures','Bounds')+' · '+csv('omissions','Sensitivity')+' · '+link(u.supplement,'Tables 1–3'),k=>{
    const t=omit?s.omissions.find(x=>x.omitted===k):s.mixtures.find(x=>x.scope===k)
    const ids=omit?all.filter(x=>x!==k):t.ids.split(' ')
    const hi=omit?t.high:t.at_high,lo=omit?t.low:t.at_low
    const result=hi?(t.reaches==='1'?'Inside the mixing range':'Above the mixing range'):'No extract or mixture reaches Cl/Na 2.5'
    return chart(ids.map(point))+'<p class="flKey">● Fluorite &nbsp; <span>● Barite</span> &nbsp; <em>● Other hosts</em></p>'+
     item(result,hi?'At Cl/Na 2.5, the possible K/Na range is <b>'+Number(lo).toFixed(5)+'–'+Number(hi).toFixed(5)+'</b>. The recipe calls for 0.18750.':'Askrigg is shown separately from the Alston comparison.')+
     (!omit&&hi?'<p>Upper limit from '+sample(t.left)+' and '+sample(t.right)+'.</p>':'')+
     '<p>'+direct(k)+' · '+ids.length+' rows · '+(omit?sample(k,'Inspect the omitted sample'):csv('ratios','Calculations'))+'</p>'+
     '<details><summary>Inspect plotted rows</summary>'+ids.map(i=>sample(i)).join(' · ')+'</details>'+
     '<p>'+go('langdon','Test quartz and the detection limits')+'</p>'+item('Only one omission changes the result','Across 34 Alston trials, only removing Langdon barite takes the target outside the range. The two Langdon hosts share a label and grid cell. The paper gives no trapping order for those extracts. No single locality in the screen spans both target ratios.')
   })
 }else if(tab==='samples'){
  show('<p>Bulk crush and leach · Kraemer and colleagues. The concentrations describe the analysed extract. A row can include several trapped fluids.</p>'+field('Sample and host',s.ratios.map(t=>[t.id,t.id+' · '+tag(t.id)]),'39')+
   '<p>'+link(u.supplement,'Original Word tables')+' · '+doc(10,'Preparation')+' · '+csv('ratios','Ratios')+' · '+csv('figure','Plot checks')+'</p>',k=>{
    const r=point(k),p=s.positions[+k-1],f=s.figure.find(q=>q.id===k),near=s.ratios.filter(q=>q.id!==k&&q.grid===r.grid)
    return item(tag(k),esc(r.locator)+' · original Word row including headings · '+direct(k))+
     table([['Na · µg/kg',r.Na],['K · µg/kg',r.K],['Cl · µg/kg',r.Cl],['Br · µg/kg',r.Br],['K/Na · mass',r.mass_KNa],['Cl/Na · mass',r.mass_ClNa],['Table Na/Br, Cl/Br · mass',r.table_NaBr+', '+r.table_ClBr],['Plot Na/Br, Cl/Br · molar',r.molar_NaBr+', '+r.molar_ClBr]])+
     (f?item('Plot check',doc(f.pdf,'PDF page '+f.pdf)+' · the calculated molar position is '+f.molar_error_px+' pixels from the selected centre. Using mass ratios gives '+f.mass_error_px+' pixels.'):'')+
     (r.eligible==='1'?jump('omit/'+k,'Remove this extract from the mixing test'):'<p>Outside the Alston comparison.</p>')+
     (near.length?item('Other rows in this grid cell',near.map(z=>sample(z.id)).join(' · ')):'')+
     '<p>'+go('langdon/records/'+k,'Check laboratory limits')+' · '+go('langdon/grid/'+k,'Compare protected areas')+'</p>'+item(r.grid+' · 100 m cell','SW corner E '+p.e+' N '+p.n+' m · '+locate(p.sites)+(p.memoir?'<br>'+p.memoir.split('|').map(v=>jump('history/'+v,'Memoir '+v)).join(' · '):''))+
     (r.grid===point(39).grid?warn('The two Langdon extracts have different host minerals and the same sample label. Their relative age is unknown. Neither historic working tested falls in this cell.')+jump('events/10','Read the Langdon references'):
     k==='20'?jump('events/9','Yew Tree and Bollihope L21'):r.grid===point(10).grid?jump('events/12','What separates the fluorite bands?'):'')+
     '<p>'+csv('positions','Cell checks')+' · '+bgs+'</p>'
   })
 }else if(tab==='events'){
  let region=''
  const thermal=s.thermal.map(r=>{
   region=r.region||region
   return [region+' · '+r.mineral+' · row '+r.tr,r.Th+' · '+r.wt_pct+' wt%']
  })
  show('<p>Read the observations separately. Some are cross-cutting relationships, others describe associations or the history of mining.</p>'+
   field('Evidence passage',s.events.map((t,i)=>[String(i+1),t.site+' · '+t.first]),'7')+
   '<details><summary>Regional inclusion temperatures and salinities</summary><p>Homogenisation temperature and NaCl equivalent by host. No row or generation link.</p>'+table(thermal)+link(u.supplement,'ESM 3')+' · '+csv('thermal','Thermal fields')+'</details>'+
   '<p>'+csv('events','Passage fingerprints')+' · '+jump('history/n900','Frazer’s Hush incline')+' · '+sample(10,'Frazer’s extracts')+'</p>',k=>{
    const t=s.events[+k-1]
    return item(t.site,esc(t.first)+' · '+esc(t.second))+warn(t.note)+
     (t.file==='penn'?doc(t.locator,'Kraemer et al. · PDF p. '+t.locator):link(u.north,'Dunham · HTML paragraph '+t.locator))+' · '+direct(k)
   })
 }else if(tab==='history'){
  show('<p>Two BGS memoirs contain 2,615 grid references. These entries have a working term nearby, a shared grid cell or both. A shared cell alone cannot establish identity.</p>'+
   field('Historic reference',s.marks.map(t=>[marks(t),t.grid+' · '+marks(t)+' '+t.before]),'n900')+
   '<p>'+csv('memoirs','All mentions')+' · '+csv('positions','Sample cells')+' · '+jump('history/n1010','Yew Tree')+' · '+jump('history/n900','Frazer’s Hush')+'</p><p>'+bgs+'</p>',k=>{
    const t=s.marks.find(t=>marks(t)===k)
    return item(t.grid,link(u[t.volume]+'#:~:text='+encodeURIComponent(t.grid),t.volume==='north'?'Dunham · 1990':'Dunham and Wilson · 1985')+' · mention '+t.number+' · offset '+t.offset+' · '+direct(k))+
     item('Index points',locate(t.sites))+(t.sample_cells?item('Samples sharing this area',t.sample_cells.split('|').map(i=>sample(i)).join(' · ')):'')+
     (k==='n900'?jump('events/2','What was worked here?'):k==='n1010'?jump('events/9','Compare the names'):'')
   })
 }else if(tab==='locations'){
  const decisions=s.links.filter(t=>t.change==='Withdrawn')
  show('<p>245 UK yearbook locations pass this review. Five earlier links were withdrawn. Select a facility to see the directory cells and the decision.</p>'+
   field('Yearbook name and ID',s.links.map(r=>[r.facility,book[r.facility].yearbook_name+' · '+r.facility]),'GBR0481')+
   item('Withdrawn',decisions.map(r=>jump('locations/'+r.facility,book[r.facility].yearbook_name)).join(' · '))+
   warn('The evidence concerns location. A company group can span several operators. Operating status and legal continuity require separate checks.')+
   '<p>'+csv('links','Decisions')+' · '+csv('trials','Directory checks')+' · '+bgs+' · '+ons+'</p>',k=>{
    const q=book[k],r=s.links.find(t=>t.facility===k),trials=s.trials.filter(t=>t.facility===k)
    return item(q.yearbook_name,esc(q.decision)+' · '+(r.change?r.change+' · ':'')+direct(k))+
     table([['Yearbook',k+' · '+q.operator],['Reported area',r.division||'Unknown'],['ONS area tested',r.ons||'No single match'],['Previous BGS reference',r.old_ref||'None'],['Current link',r.ref||'Held'],['Status · USGS / BGS',q.status+' / '+(q.bgs_status||'—')]])+
     (q.site?go('map/'+q.site,'Locate '+q.site)+' · ':'')+go('gb/'+k,'Open yearbook review')+
     (trials.length?trials.map(t=>item(t.grid+' · '+t.label,link(u.directory+'#page='+t.page,'Directory p. '+t.page+' · column '+t.column)+' · '+(t.ref?'BGS '+esc(t.ref):'No common index point')+' · '+(t.town_match==='1'?'town agrees':'town unconfirmed')+' · '+esc(t.operator||'operator unconfirmed')+(s.coast.some(x=>x.ref===t.ref)?' · '+jump('coast/'+t.ref,'Boundary'):''))).join(''):'<p>No matching directory trial.</p>')
   })
 }else if(tab==='coast'){
  show('<p>1,293 newly mapped working names clear a second shoreline check. This register also shows held and previously mapped points. Coordinates stay as supplied.</p>'+
   field('BGS reference and name',s.coast.map(r=>[r.ref,r.name+' · '+r.ref]),'1512')+
   '<p>'+csv('coast','Grid positions and margins')+' · '+bgs+'</p><p>'+ons+'</p>',k=>{
    const r=s.coast.find(x=>x.ref===k)
    return item(r.name,r.extension==='1'?(r.shown?'Added under the Great Britain shoreline test':'Inside both boundaries · held from the map'):r.shown?'Already mapped · retained for comparison':'Held outside the map')+
     table([['Common boundary',r.common||'No interior'],['County or unitary authority',r.area||'Outside'],['Native grid',r.unit||'No interior'],['Geographic replay',r.reprojected||'No interior'],['Boundary margin',r.margin_m?r.margin_m+' m':'—']])+
     (r.shown?go('map/BGP-'+k,'Locate BGP-'+k)+' · ':'')+direct(k)+' · '+link('https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0/query?where=BGS_REFERENCE%3D'+k+'&outFields=*&f=pjson','BGS record')+
     warn('A new shoreline exception needs the same authority in both tests, more than 15 m of clearance in the native grid and a working name or a reviewed directory link. A point cannot define the footprint.')
   })
 }
}
