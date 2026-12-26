// A mark, a vein, a shipment and a laboratory lot have different keys.
const arubaView=(()=>{
 const button=(key,text)=>'<button class="inlineButton" data-aw="'+esc(key)+'">'+esc(text)+' ↗</button>'
 const csv=k=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Aruba-'+k+'.csv','Download '+k+' register')
 const clean=x=>x.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
 function includes(range,n){
  if(!range)return false
  const [a,b=a]=range.split('-').map(Number)
  return n>=a&&n<=b
 }
 const caption=r=>'<small>Blad '+r.sheet+' · pixel '+r.x+', '+r.y+' · '+esc(r.site)+'</small>'
 function card(d,id){
  const r=d.marks.find(a=>a.site===id)
  return '<p class="gold">'+esc(r.reading)+'</p>'+caption(r)+
   '<p>Estimated from 11 hills. Exact working unknown.'+(r.interior==='no'?' Outside the generalized coastline.':'')+'</p>'+
   button('marks/'+id,'Compare maps and survey')+button('lots','Gold assays')
 }
 const tabs={marks:'1912 map',survey:'1872 survey',lots:'Gold assays',controls:'Position checks'}
 function open(data,route,jump,back){
  const [tab,focus]=route.split('/'),d=data.aruba
  const {marks,survey,lots,controls,shipments}=d
  let mode=tab in tabs?tab:'marks'
  const locate=a=>button('point/'+a.site,'On globe')
  const related=(name,items,label,key)=>items.map(a=>button(name+'/'+key(a),label(a))).join('')
  const veins=range=>related('survey',survey.filter(a=>includes(range,a.number)),a=>'§'+a.number+' '+a.name,a=>a.number)
  const gold=r=>'<div class="awAssay"><span><strong>'+esc(r.lot)+'</strong> · '+esc(r.printed)+'<small>'+r.bags+' bags</small></span>'+
   [r.gold_oz,r.gold_dwt,r.gold_gr].map((n,i)=>'<span><small>'+['oz','dwt','gr'][i]+'</small>'+esc(n||'—')+'</span>').join('')+'</div>'
  const trail=a=>'<p>'+button('survey/'+a.number,'§'+a.number)+' '+link(a.url,'p. '+a.page)+' · '+a.reported+' bags reported · '+esc(a.comparison)+' in certificate</p>'+esc(a.reading)
  const guide='<p>Compare names across 40 years. A nearby name is a lead. No vein has been assigned to a specific 1912 mark.</p>'
  let intro='',render,rows
  if(mode==='marks'){
   const r=marks.find(a=>a.site===focus)||marks[7]
   const crop=[...new Set(marks.map(a=>a.sheet))].map(s=>button('marks/'+marks.find(a=>a.sheet===s).site,'Blad '+s)).join('')
   const peers=marks.filter(a=>a.sheet===r.sheet)
   const bounds=k=>[Math.min(...peers.map(a=>a[k])),Math.max(...peers.map(a=>a[k]))]
   const [x0,x1]=bounds('x'),[y0,y1]=bounds('y'),span=Math.max(x1-x0,y1-y0)*1.27
   const sx=x=>50+(x-(x1+x0)/2)*100/span,sy=y=>50+(y-(y1+y0)/2)*100/span
   const draw=a=>{
    const x=sx(a.x),y=sy(a.y)
    // The original reference is the tool or text centre. The number is only a catalogue ID.
    const style='left:'+x+'%;top:'+y+'%'
    return '<button title="'+esc(a.name)+'" aria-label="'+esc(a.name)+'" aria-pressed="'+(a===r)+'" data-aw="marks/'+a.site+'" style="'+style+'"></button>'
   }
   const anchors=controls.filter(a=>a.sheet===r.sheet&&[sx(a.x),sy(a.y)].every(n=>n>6&&n<94)&&
     peers.every(b=>Math.hypot(a.x-b.x,a.y-b.y)/span>.073))
   const pointLayer=anchors.map(a=>'<span title="'+esc(a.label)+'" style="left:'+sx(a.x)+'%;top:'+sy(a.y)+'%">△</span>').join('')+
    peers.map(draw).join('')
   intro='<p>Werbata–Jonckheer · 21 crossed-tool marks and two phosphate labels. These are historical references. Workings may share a symbol or appear under several.</p>'+
    '<div class="awFocus"><div><div class="awFrame" aria-label="Relative positions within sheet '+r.sheet+'">'+
    pointLayer+
    '</div><small>Sheet '+r.sheet+' · north up · detail<br>'+peers.length+' marks · '+Math.round(span)+' px across'+(anchors.length?'<br>△ comparison landmarks':'')+'</small></div><div><strong>'+esc(r.name)+'</strong>'+caption(r)+
    '<p>'+esc([r.lettering,r.reading].filter(Boolean).join(' · '))+'</p>'+
    '<small>Printed grid · '+r.grid_lat+'°, '+r.grid_lon+'°<br>Estimate · '+r.lat+'°, '+r.lon+'°</small>'+
    (r.interior==='no'?'<p class="gold">Outside generalized coast. Preserved at the historical estimate.</p>':'')+
    '<p>'+locate(r)+' '+link(r.url,'Full scan')+'</p>'+button('controls','Why it moved')+'</div></div>'+
    (r.compare?'<div class="awLead">1872 leads · identity unresolved<p>'+esc(r.warning)+'</p>'+veins(r.compare)+'</div>':'<p>No specific 1872 lead assigned.</p>')+
    '<p>'+crop+'</p>'+guide+link('https://coleccion.aw/show/BNA-DIG-ARUBIANA-1872-GOLD-MAP','1872 gold map')+' · '+csv(mode)
   rows=marks
   render=a=>caption(a)+button('marks/'+a.site,a.name)+' '+esc(a.lettering||'Material unlisted')+' '+locate(a)
  }else if(mode==='survey'){
   intro='<p>Frank Taylor · 158 numbered entries in 16 sections. Some are unworked prospects. Shared descriptions keep their printed ranges. No modern status inferred.</p>'+guide+csv(mode)
   rows=survey
   render=a=>{
    const m=marks.filter(r=>includes(r.compare,a.number)),l=lots.filter(r=>includes(r.compare,a.number))
    return '<strong>§'+a.number+' · '+esc(a.name)+'</strong> · '+esc(a.district)+'<p class="gold">'+esc(a.evidence)+'</p>'+esc(a.note)+
     '<p>'+link(a.url,'p. '+a.page)+' · Passage '+a.passage+' · OCR lines '+a.ocr_lines+'</p>'+
     (m.length?'<small>Nearby labels</small>'+related('marks',m,r=>r.name,r=>r.site):'')+
     (l.length?'<small>Certificate leads</small>'+related('lots',l,r=>'Lot '+r.lot,r=>r.lot):'')
   }
  }else if(mode==='lots'){
   const pair=shipments[0]
   intro='<p>June 1872 · Fred. Claudet · London. Gold columns in ounces, pennyweights and grains. A dash preserves a blank. Sample assays alone cannot establish mine grade or fluid chemistry.</p>'+
    '<div class="awLead"><strong>Sombrero · one shipment, two lots</strong>'+lots.filter(a=>pair.lots.split(',').includes(a.lot)).map(gold).join('')+trail(pair)+'</div><p>'+
    link(lots[0].url,'Certificate · printed p. 70')+' · '+csv(mode)+' · '+csv('shipments')+'</p>'
   rows=lots
   render=a=>{
    const match=shipments.find(b=>b.lots.split(',').includes(a.lot))
    return gold(a)+(match?trail(match):'<p>Shipment comparison open.</p>')+
     (a.compare?'<small>Survey leads · custody unconfirmed</small>'+veins(a.compare):'<small>No unique survey heading.</small>')+
     '<p>'+link(a.url,'Certificate · row '+a.row)+'</p>'
   }
  }else{
   intro='<p>The printed grid places the lighthouse and smelter ruins west of their modern references. The map uses a single median shift from 11 named hills. Both landmarks were kept out of the fit.</p>'+
    '<div class="awLead">Estimated shift · +'+marks[0].shift_lon+'° east · +'+marks[0].shift_lat+'° north<p>Hill checks omit the tested hill each time. Differences include place-name and landmark uncertainty. They do not bound individual mine errors.</p></div>'+
    '<p>'+link('https://www.geonames.org/','GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+csv(mode)+'</p>'
   rows=[...controls].reverse()
   render=a=>'<strong>'+esc(a.label)+'</strong> · '+esc(a.role)+'<p>Grid '+a.raw_m+' m → test '+a.test_m+' m</p>Sheet '+a.sheet+' · '+a.x+', '+a.y+' · '+link(a.url,a.reference)
  }
  display('Aruba · archive', '<section id="awPanel">'+button('back','Mine directory')+'<div class="awTabs">'+
   Object.entries(tabs).map(([key,text])=>'<button class="inlineButton" aria-pressed="'+(key===mode)+'" data-aw="'+key+'">'+text+'</button>').join('')+
   '</div>'+intro+'<div class="mineActions"><input id="awQuery" type="search" placeholder="Find a name or reference" aria-label="Filter '+tabs[mode]+'"><output id="awCount"></output></div><div id="awRows"></div></section>')
  const field=$('awQuery')
  const renderList=()=>{
   const q=clean(field.value.trim()),hits=rows.filter(r=>{
    if(q.startsWith('§'))return String(r.number)===q.slice(1)
    if(q.startsWith('#'))return clean(r.lot||'')===q.slice(1)
    return q.split(/\s+/).every(token=>clean([r.name,r.site,r.number,r.district,r.evidence,r.note,r.lettering,r.commodity,r.printed,r.lot,r.label,r.reference,r.role].join(' ')).includes(token))
   })
   $('awCount').textContent=hits.length+' of '+rows.length
   $('awRows').innerHTML=hits.map(a=>'<article>'+render(a)+'</article>').join('')||'<p>No matching records.</p>'
  }
  if(focus&&mode==='survey')field.value='§'+focus
  if(focus&&mode==='lots')field.value='#'+focus
  field.oninput=renderList
  renderList()
  $('awPanel').onclick=e=>{
   const action=e.target.closest('[data-aw]')?.dataset.aw
   if(!action)return
   if(action==='back')return back()
   if(action.startsWith('point/'))return jump(action.slice(6))
   open(data,action,jump,back)
  }
 }
 return {open,card}
})()
