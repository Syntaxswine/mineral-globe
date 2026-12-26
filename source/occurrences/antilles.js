// Disjoint chains of evidence. A quarry symbol, an operator and an
// analytical sample never share an identifier by spatial proximity.
const antillesView=(()=>{
 const button=(key,label,on=false)=>'<button class="inlineButton" data-dm="'+esc(key)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(label)+'</button>'
 const csv=k=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Antilles-'+k+'.csv',k+' CSV')
 const tabs={sites:'Dominica',operators:'Operators',survey:'Map checks',quartz:'Quartz',raman:'Raman',order:'Growth order',solid:'Chlorite'}
 const sample=(d,k)=>d.samples.find(r=>r.sample==='GEC '+k)
 const receipt=r=>link(r.paper,'2021 paper')+(r.thesis?' · '+link(r.thesis,'2019 thesis'):'')
 const specimen=r=>'<p>'+esc(r.context)+'<small>'+esc(r.north)+' N · '+esc(r.west)+' W · '+link(r.paper,'GPS, Fig. 2')+'</small></p>'
 const cross=r=>button('sites/'+r.site,r.label)
 function card(d,id){
  const s=d.sites.find(r=>r.site===id)
  return '<p>'+esc(s.note)+'</p>'+button('sites/'+id,'Compare quarry references ↗')+button('operators','Approvals ↗')
 }
 // Natural Earth 1:10m map unit DM, simplified at 0.001 degrees.
 const coast='106.2,320.7 98.6,318.6 97.3,313.0 99.5,296.0 99.5,272.5 95.8,264.6 87.2,254.6 84.5,228.8 81.4,216.2 71.8,195.6 68.9,177.8 66.8,171.7 51.2,156.2 44.4,136.6 40.5,131.0 32.4,125.0 30.9,116.6 30.3,99.6 27.5,94.2 21.0,87.0 21.0,80.5 24.3,75.9 35.6,67.9 39.1,60.9 26.2,57.0 21.0,56.5 26.6,48.3 34.5,18.3 55.9,19.2 63.6,22.1 71.8,28.3 82.8,44.4 91.5,50.1 101.6,44.8 110.0,43.2 143.5,56.5 149.0,72.0 159.5,90.0 170.9,106.5 177.3,131.2 178.5,156.8 173.8,176.5 183.0,181.3 178.8,206.8 180.0,234.7 178.0,262.3 164.1,286.8 159.3,290.6 156.0,291.5 146.4,292.2 140.7,290.8 136.4,291.6 132.8,295.0 129.3,304.1 119.9,308.2 114.4,318.4 106.2,320.7'
 function sitePage(data,d,key){
  const s=d.sites.find(r=>r.site===key)||d.sites[13],entrance=s.kind==='Entrance'
  const draw=r=>{
   const x=(r.lon+61.52)*676,y=(15.66-r.lat)*700,active=r===s
   const symbol=r.kind==='Entrance'?'<path d="M0 -5 L5 0 L0 5 L-5 0Z"/>':'<circle r="3.3"/>'
   return '<g transform="translate('+x+' '+y+')" data-dm="sites/'+r.site+'" class="'+(active?'lit':'')+'"><title>'+esc(r.label)+'</title>'+
    (active?'<circle r="7" fill="none" stroke="#ffd48b" stroke-width="1.5"/>':'')+symbol+'</g>'
  }
  const links=d.approvals.filter(a=>s.compare.split(' ').includes(String(a.row)))
  const related=entrance||s.site==='DMQ-7'?'<p>'+button('sites/DMQ-7','Pond Casse',!entrance)+button('sites/DMQ-14','Bois Diable',entrance)+'</p>':''
  return '<p>The national plan marks 13 quarries. A road study locates one entrance. Some references may describe the same working.</p>'+
   '<div class="dmSpread"><div><svg viewBox="0 0 208 343" id="dmMap" role="img" aria-label="Quarry references in Dominica">'+
   '<polygon fill="#235464" stroke="#59949c" points="'+coast+'"/><path d="M140 331h63 M140 328v6 M203 328v6" stroke="#acd5e0" stroke-width="1"/>'+
   '<text x="153" y="324" fill="#bfdaeb" font-size="11">10 km</text>'+d.sites.filter(a=>a!==s).map(draw).join('')+draw(s)+'</svg>'+
   '<small>North up · Natural Earth coast</small></div>'+
   '<div id="dmFocus"><small>'+s.site+' · '+esc(s.kind)+'</small><h3>'+esc(s.label)+'</h3><p>'+esc(s.note)+'</p>'+
   '<small>'+s.lat+'°, '+s.lon+'°'+(data.pointChanges[s.site]===''?' · Outside simplified coastline':'')+'</small>'+
   (entrance?'<p>Government tarish pit. The report describes road use and potential disposal. Project demand is not output.</p>'+
     link(s.source.replace('#page=56','#page=223'),'Water in one excavation')+' · '+link(s.source.replace('#page=56','#page=224'),'Working face'):
     '<p>'+esc(s.detail?'Detail sheets '+s.detail:'No matching symbol on detail sheets')+' · '+(s.prior_status==='partial'?'Earlier mark partly hidden':s.prior_check_m+' m earlier-map check')+'</p>')+
   related+'<p>'+button('point/'+s.site,'On globe ↗')+link(s.source,entrance?'Entrance, Table 5.8':'National plan, Fig. A')+'</p>'+
   (links.length?button('operators/'+s.site,'Compare '+links.length+' listing'+(links.length===1?'':'s')+' ↗'):'')+'</div></div>'+
   '<div class="dmGrid">'+d.sites.map(r=>button('sites/'+r.site,r.label,r===s)).join('')+'</div>'+
   '<small>One dot per plan symbol. The entrance diamond almost overlaps Pond Casse. Use the names to select either. '+csv('sites')+'</small>'
 }
 function operators(d,key){
  const focus=d.sites.find(s=>s.site===key)
  const rows=d.approvals.filter(a=>!focus||focus.compare.split(' ').includes(String(a.row)))
  return '<p>The '+link(d.approvals[0].source,'planning division')+' lists nine approvals including a plant. No date or shared permit ID is given. Compare names without assuming a match.</p>'+
   (focus?'<p>'+cross(focus)+button('operators','All nine listings')+'</p>':'')+
   rows.map(a=>'<article><b>'+a.row+' · '+esc(a.operator)+'</b><p>'+esc(a.material)+' · '+esc(a.place)+'</p>'+
    (a.attribution?'<p>'+link(a.operator_source,'Operator account')+' · '+esc(a.attribution)+'</p>':'')+
    (a.material==='Plant'?'<p class="gold">Processing entry. It cannot establish extraction at this mark.</p>':'')+
    '<small>Compare</small>'+d.sites.filter(s=>a.nearby.split(' ').includes(s.site)).map(cross).join('')+'</article>').join('')+csv('approvals')
 }
 function review(d){
  return '<p>On the '+link(d.sites[0].source,'national map')+' the two airports share a white backing symbol with the quarries. Only the brown crossed tools count. The larger sheets repeat nine locations, including one on two sheets.</p>'+
    '<p>Using the printed frame instead of rounded PDF bounds reduces the ten offsets from 24–33 m to 1.5–10 m. This checks mapping consistency within one plan.</p>'+
    '<details><summary>Compare all ten offsets</summary>'+d.maps.map(m=>'<p>'+cross(d.sites.find(r=>r.site===m.site))+link(m.source,'Sheet '+m.sheet)+' · '+m.literal_offset_m+' → '+m.offset_m+' m</p>').join('')+'</details>'+
    '<p>Eleven red triangles on the '+link(d.sites[0].earlier,'earlier map')+' support a position check. Fond Cole and Canefield are partly obscured. The maps do not establish present activity. '+csv('maps')+'</p>'+
    '<h3>Four sample leads</h3><p>Mitchell (2025), PDF 10. The search index preserved table text but the original URL returned 404. The entries below remain off the globe. Distances are to the nearest reference, without an identity assignment.</p>'+
    d.leads.map(r=>'<article><b>'+esc(r.samples)+' · '+esc(r.locality)+'</b><p>'+esc(r.description)+'</p><small>'+r.lat+'°, '+r.lon+'° · '+Math.round(r.separation_m).toLocaleString('en-US')+' m to '+r.closest_reference+'</small>'+cross(d.sites.find(a=>a.site===r.closest_reference))+'</article>').join('')+
    link(d.leads[0].source,'Original URL · unavailable at review')+' · '+csv('leads')
 }
 function quartz(d,key){
  const a=d.groups.find(g=>String(g.row)===key)||d.groups[7]
  const draw=(g,i)=>{
   const x=21+i*43,y=120-g.reported_wt_pct_NaCl_eq*60
   return '<g data-dm="quartz/'+g.row+'"><title>'+esc(g.locator)+'</title><rect x="'+x+'" y="'+y+'" width="32" height="'+(122-y)+'" fill="'+(g.row===8?'#e9a96c':i<5?'#98d7e3':'#99d7b4')+'" stroke="'+(a===g?'white':'none')+'" stroke-width="2"/>'+
     '<text x="'+(x+16)+'" y="'+(y-6)+'">'+g.reported_wt_pct_NaCl_eq+'</text><text x="'+(x+16)+'" y="139">'+g.fragment+'/'+g.fia+'</text></g>'
  }
  const conflict=a.row===8
  return '<h3>GEC 261 · quartz core and rim</h3>'+
   '<p>Ten fluid inclusion assemblages contain 98 inclusions. Each bar is a reported salinity, in wt% NaCl equivalent. Select a fragment and group below. Row order within a zone has no time meaning.</p>'+
   '<svg id="dmBars" viewBox="0 0 462 154" role="img" aria-label="Reported salinities by crystal fragment and assemblage"><path d="M15 122H449 M231 12V144" stroke="#5e7c85"/>'+d.groups.map(draw).join('')+'</svg>'+
   '<div class="dmChoices">'+['Core','Rim'].map(zone=>'<div><small>'+zone+' · fragment / group</small>'+d.groups.filter(g=>g.zone===zone).map(g=>button('quartz/'+g.row,g.fragment+'/'+g.fia,a===g)).join('')+'</div>').join('')+'</div>'+
   '<article id="dmGroup"><b>'+a.zone+' · fragment '+a.fragment+' · group '+a.fia+' · '+a.number_of_FI+' inclusions</b>'+
   '<p>Ice melting mean '+(conflict?'+':'')+a.Tmi_C+' °C'+(a.Tmi_sd_C==='-'?' · standard deviation unreported':' · SD '+a.Tmi_sd_C+' °C')+
   '<br>Homogenization '+(a.Th_C?a.Th_C+' °C · SD '+a.Th_sd_C+' °C':'unmeasured')+'</p>'+
   (conflict?'<p class="gold">Sign unresolved. Both tables print +0.7 °C, outside the stated −1 to 0 °C rim range. Testing −0.7 °C gives '+a.negative_sign_trial+' wt%, consistent with the printed 1.2. The sign stays as printed. Exclude from calculations.</p>':
    '<p>The '+link(a.equation,'ice-melting equation')+' gives '+a.from_rounded_mean+' wt% using the rounded mean. Allowing ±0.05 °C gives '+a.rounding_low+'–'+a.rounding_high+' wt%. '+esc(a.review)+'.</p>')+
   '<small>'+esc(a.method)+' · '+esc(a.limit)+'</small><p>'+receipt(a)+' · '+csv('groups')+'</p></article>'+specimen(sample(d,261))
 }
 function raman(d){
  const gas=d.gases
  return '<h3>GEC 285 · banded quartz</h3>'+specimen(sample(d,285))+
   '<p>Three groups occur in one band near hematite. Two freezing readings and the Raman gas observations have no published one-to-one key. They cannot be combined into one fluid recipe.</p>'+
   '<div class="dmTwo">'+gas.slice(0,2).map(a=>'<article><b>'+esc(a.value_as_reported)+' '+esc(a.unit)+'</b><small>Ice melting → wt% NaCl equivalent</small></article>').join('')+'</div>'+
   gas.slice(2).map(a=>'<article><small>'+esc(a.phase)+'</small><b>'+esc(a.analyte)+' · '+esc(a.value_as_reported+' '+a.unit)+'</b><p>'+esc(a.limit)+'</p>'+
    '<small>'+esc(a.method)+' · '+link(a.paper,'2021 · '+a.locator)+' · '+link(a.thesis,'2019')+'</small></article>').join('')+
   '<p>'+esc(gas[2].instrument)+' · '+csv('gases')+'</p>'
 }
 function order(d,key){
  const alt=key==='first',old=key==='2019',threshold=old?'70':'50'
  const steps=['Hot quartz core · about 240–270 °C','Chlorite · about 120 °C']
  if(alt)steps.reverse()
  return '<h3>Two veins, two possible histories</h3><p>Quartz from GEC 261 records an older core and a younger rim. The banded vein GEC 285 is about 176 m away. The order of the two cool events remains open.</p>'+
   '<div class="awTabs">'+button('order','2021 · cooling',!alt&&!old)+button('order/first','2021 · chlorite first',alt)+button('order/2019','2019 · thesis',old)+'</div>'+
   '<div id="dmPath"><small>'+(old?'Thesis interpretation':alt?'Alternative interpretation':'Preferred interpretation')+'</small>'+
    steps.map(a=>'<div>'+a+'</div>').join('<span>↓</span>')+'<span>↓</span>'+
    '<div>Two episodes inferred below '+threshold+' °C<div class="dmTwo"><b>GEC 261 · rim</b><b>GEC 285 · band</b></div></div></div>'+
    '<p>The reported limit changed. There is no new rim homogenization measurement in the later table. Changing chlorite’s place in the sequence leaves the observed core-to-rim order intact.</p>'+
    button('quartz/1','Inspect quartz')+button('solid','Compare solid analyses')+button('raman','Inspect gas evidence')+
    '<details><summary>Read eight observations and interpretations</summary>'+
    d.history.map(a=>'<article><b>'+esc(a.subject)+' · '+esc(a.evidence)+'</b><p>'+esc(a.interpretation_2019?a.interpretation_2019+' → ':'')+esc(a.interpretation_2021)+'. '+esc(a.limit)+'</p>'+
     '<small>'+esc(a.locator)+' · '+receipt(a)+'</small></article>').join('')+'</details>'+csv('history')
 }
 function solid(d,key){
  const a=d.chlorite.find(c=>c.spot===key)||d.chlorite[0]
  return '<h3>Chlorite · solid analyses</h3><p>The authors display six representative spots from three rocks. These are mineral compositions. They do not supply dissolved Mg or Fe in the quartz inclusions.</p>'+
   '<div class="awTabs">'+d.chlorite.map(c=>button('solid/'+c.spot,c.sample+' · '+c.spot,c===a)).join('')+'</div>'+
   '<article id="dmSolid"><b>'+a.sample+' · '+a.spot+' · weight %</b>'+
   ['SiO2','TiO2','Al2O3','FeO','MnO','MgO','CaO','Na2O','K2O'].map(k=>'<div class="dmOx"><span>'+k+'</span><span><i style="width:'+Number(a[k])*2.5+'%"></i></span>'+a[k]+'</div>').join('')+
   '<p>Printed total '+a.Total+' · rounded cells sum to '+a.sum_rounded.toFixed(2)+'. No normalization.</p>'+
   '<small>'+esc(a.method)+'</small>'+receipt(a)+' · '+csv('chlorite')+'</article>'+specimen(d.samples.find(s=>s.sample===a.sample))
 }
 function open(data,route,jump,back){
  const d=data.antilles,[tab,key]=route.split('/')
  const study=['quartz','raman','solid','order'].includes(tab)
  const page={sites:()=>sitePage(data,d,key),operators:()=>operators(d,key),survey:()=>review(d),
              quartz:()=>quartz(d,key),raman:()=>raman(d),order:()=>order(d,key),solid:()=>solid(d,key)}
  display('Lesser Antilles · field notes','<section id="dmPanel">'+button('back','← Mine directory')+
    '<div class="awTabs">'+Object.keys(tabs).map(k=>button(k,tabs[k],k===tab)).join('')+'</div>'+
    (study?'<small>Terre-de-Haut · Guadeloupe · independent of the Dominica quarries · '+csv('samples')+'</small>':'')+
    page[tab]()+'</section>')
  $('dmPanel').onclick=e=>{
   const k=e.target.closest('[data-dm]')?.dataset.dm
   if(!k)return
   if(k==='back')return back()
   if(k.startsWith('point/'))return jump(k.slice(6))
   open(data,k,jump,back)
  }
 }
 return {open,card}
})()
