// Island register points, lease history and field observations use different spatial scales.
const christmasView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const csv=k=>link(repo+'Vugg-Christmas-'+k+'.csv',k+' CSV')
 const btn=(to,s,on=false)=>'<button class="inlineButton" data-cx="'+esc(to)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(s)+'</button>'
 const card=k=>btn(k,'Christmas Island · compare plans ↗')
 const style=`<style>
 #cxPanel{font-size:14px;line-height:1.48;overflow-wrap:anywhere}
 #cxPanel [hidden]{display:none!important}
 #cxPanel small{display:block;color:#aec1cb;margin:5px 0 11px}
 #cxPanel p{margin:7px 0 12px}
 #cxPanel summary{cursor:pointer;color:#dfc891;padding:8px 0}
 #cxPanel article{padding:10px 0;border-top:1px solid #354451}
 #cxPanel a{color:#a4d9d1}
 #cxPanel strong{color:#f0dcad}
 #cxPanel select{max-width:100%;width:100%;margin:4px 0 9px}
 #cxPanel .inlineButton[aria-pressed=true]{border-color:#f5d296;color:#ffe3af}
 #cxPanel svg text{stroke:none;font:11px system-ui,sans-serif;letter-spacing:0}
 #cxPanel .awTabs{display:flex;flex-wrap:wrap;gap:5px 14px;padding:6px 0 9px}
 #cxPanel .awTabs .inlineButton{padding:5px 0}
 #cxPanel svg{width:100%;height:auto;display:block;border-radius:8px;margin-top:10px;background:#0b1720}
 #cxPanel .cxGrid{display:grid;grid-template-columns:1fr 1fr;gap:6px}
 #cxPanel .cxGrid div{background:#1d303a;padding:6px 10px}
 #cxPanel .cxGrid b{float:right;color:#f0dcad}
 #cxPanel .cxLegend{display:flex;gap:8px 14px;flex-wrap:wrap;padding-top:8px;font-size:12px}
 #cxPanel .cxLegend span:before{content:"";width:10px;height:10px;display:inline-block;background:currentColor;margin-right:5px}
 </style>`
 const colours=['#67cfb7','#f5c379','#c2a3df','#f0f7f6']
 const svg=(h,s,title,legend)=>'<svg viewBox="0 0 380 '+h+'" role="img" aria-label="'+esc(title)+'">'+s+
  '</svg><div class="cxLegend">'+legend.map((k,i)=>!k?'':'<span style="color:'+colours[i]+'">'+esc(k)+'</span>').join('')+'</div>'
 const dot=(x,y)=>'<circle cx="'+x+'" cy="'+y+'" r="6" fill="#0b1720" stroke="#fff" stroke-width="1.7"/><circle cx="'+x+'" cy="'+y+'" r="2.3" fill="#fff"/>'
 const label=(x,y,t,c='#c6d5df')=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+c+'">'+esc(t)+'</text>'
 const bar=(x,y,len,t)=>'<path stroke="#c6d5df" stroke-width="2" d="M'+x+' '+(y-4)+'v4h'+len+'v-4"/>'+label(x,y-8,t)
 const poly=(rings,project,c,opacity=.21,extra='')=>'<path d="'+rings.map(v=>'M'+v.map(xy=>project(...xy).map(t=>t.toFixed(2)).join(',')).join('L')+'Z').join('')+'" fill-rule="evenodd" fill="'+c+'" fill-opacity="'+opacity+'" stroke="'+c+'" stroke-width="1.3" '+extra+'/>'
 const note=t=>'<article><strong>'+esc(t.area)+'</strong><p>'+esc(t.observation)+'</p>'+link(t.page_url,t.locator+' · PDF '+t.pdf_page)+'</article>'
 function older(d){
  const q=d.sites.find(r=>r.commodity==='Limestone')
  const project=(x,y)=>[173+(x-6000)*1.25,126-(y-17850)*1.25]
  // Selected bends of the outer historical-face line, read on Fig. 2 rendered
  // at 1700 px. A schematic chord spans the haul access. Never used for tenure distances.
  const rim=[[542,345],[589,326],[601,329],[638,305],[651,309],[671,301],[682,311],[694,312],
   [716,345],[732,360],[749,360],[767,344],[818,344],[854,365],[844,385],[842,416],[848,463],
   [879,486],[841,494],[841,511],[826,523],[803,517],[786,530],[786,551],[730,544],[715,535],
   [677,545],[654,544],[640,539],[631,523],[617,522],[557,505],[558,500],[546,495],[546,484],
   [525,466],[526,454],[534,437],[549,424],[539,400],[554,388],[539,377],[551,367]]
  const pixel=(x,y)=>project(5900+(x-244)*300/979,17700+(868-y)*200/549)
  const pin=d.controls.filter(v=>v.role==='projected register point')
  const pt=pixel(...pin.map(v=>v.pixel))
  const drawing=poly(d.map['MCI 70/2'],project,colours[0])+poly(d.map['TW-16810'],project,colours[2],.15)+
   poly([rim],pixel,colours[1],.19,'stroke-dasharray="4 2"')+dot(...pt)+
   label(12,20,'N ↑   Phosphate Hill')+label(14,64,'Lot 111')+label(201,209,'Lot 3039 · MCI 70/2',colours[0])+bar(90,229,62.5,'50 m')
  const gap=d.comparisons.find(v=>v.subject===q.site&&v.comparison==='MCI 70/2')
  return '<h3>Phosphate Hill · limestone</h3><p>The name can mislead. This quarry supplied limestone. The register point is <strong>'+gap.gap_m.toFixed(2)+' m outside</strong> the unsurveyed lease line and falls inside the historical quarry on the older plan.</p>'+
    svg(244,drawing,'Earlier open cut north of the expansion parcel, with the MINEDEX point inside the earlier cut.',['MCI 70/2','Earlier face, approximate','TW-16810', 'Register point'])+
    '<small>The global coastline misses both the point and the satellite marker. The 2019 proposal describes an extension to the south. The dashed outline samples the old face and bridges the haul entrance. It cannot establish a cadastral boundary.</small>'+
    btn('point/'+q.site,'On globe ↗')+btn('mine/TW-16810','Compare satellite outline ↗')+'<br>'+link(d.notes[1].page_url,'Excavation plan')+' · '+link(d.notes[2].page_url,'Aerial view')+
    '<details><summary>Recheck the map position</summary><p>'+q.lon+'°, '+q.lat+'° · MGA94 zone 48 inferred · '+q.mga_e+' E, '+q.mga_n+' N. In the 1,700 px rendering of Fig. 2 the marker falls at x '+pin[0].pixel+', y '+pin[1].pixel+' from the upper left.</p>'+
    '<small>The x and y scales differ. Four outer grid lines set the transform. Three internal lines check it to within 0.6 m on paper. That residual measures the grid fit only.</small>'+
    csv('controls')+' · '+link(q.query,'MINEDEX query')+'</details>'+d.notes.filter(t=>t.section==='Quarry').map(note).join('')
 }
 function field(d,id){
  const keys=Object.keys(d.labels)
  if(!keys.includes(id))id='TW-16786'
  const selected=d.comparisons.filter(v=>v.subject===id)
  const pair=key=>selected.find(v=>v.comparison===key)
  const lease=id==='TW-16810'?'MCI 70/2':'MCI 70/1A',past='MCI 70/1'
  const pts=d.map[id].flat()
  const [x,y,r]=[0,1].map(i=>pts.map(pt=>pt[i])).reduce(([x,y,r],v,i)=>{
   const lo=Math.min(...v),hi=Math.max(...v)
   return [i?x:(lo+hi)/2,i?(lo+hi)/2:y,Math.max(r,hi-lo)]
  },[0,0,410])
  const scale=210/r,proj=(a,b)=>[190+(a-x)*scale,164-(b-y)*scale]
  const live=d.tenures.filter(v=>v.status==='LIVE'&&v.tenure.startsWith('MCI')).map(v=>v.tenure)
  const pins=d.sites.filter(t=>t.site)
  const chart=poly(d.map[past],proj,colours[2],.08,'stroke-dasharray="5 3"')+
   live.map(k=>poly(d.map[k],proj,colours[0],.14)).join('')+
   keys.filter(k=>k!==id).map(k=>poly(d.map[k],proj,'#819aa9',.15)).join('')+poly(d.map[id],proj,colours[1],.52)+
   pins.map(p=>dot(...proj(p.mga_e-570000,p.mga_n-8830000))).join('')+
   label(14,22,'N ↑   '+id)+bar(14,306,scale*(r>800?500:100),r>800?'500 m':'100 m')
  const shares=[lease,past,...live.filter(k=>k!==lease&&pair(k).share_pct)].map(k=>'<div>'+k+'<b>'+pair(k).share_pct.toFixed(2)+'%</b></div>').join('')
  return '<h3>26 satellite outlines</h3><p>The world map labels 14 of these outlines. Checking the full island area finds another 12, including Phosphate Hill. One self-crossing outline, TW-16790, stays off the map.</p>'+
   '<label for="cxFoot">Compare an outline</label><select id="cxFoot">'+keys.map(k=>'<option '+(id===k?'selected ':'')+'value="'+k+'">'+k+(k==='TW-16786'?' · phosphate point':k==='TW-16810'?' · limestone point':k==='TW-16794'?' · earlier lease only':d.labels[k]?' · island label':' · no world label')+'</option>').join('')+'</select>'+
   svg(321,chart,'Selected satellite outline against unsurveyed lease lines',['Live MCI',id,'Surrendered 70/1','Mine point'])+
   '<small>'+(d.labels[id]?'Christmas Island on the world map.':'No single interior on the world map.')+' Grey outlines are neighbouring land uses. The percentages below show the share of this footprint in each lease. Dates differ and areas can overlap.</small><div class="cxGrid">'+shares+'</div>'+
   '<p>'+pins.map(p=>{
    const loc=d.comparisons.find(v=>v.subject===p.site&&v.comparison===id)
    return esc(p.commodity)+(loc.relation==='inside'?' point inside':' point '+loc.gap_m.toFixed(1)+' m away')
   }).join(' · ')+'. Satellite outlines may include stockpiles, processing and waste land.</p>'+
   btn('point/'+id,'View footprint ↗')+btn('point/'+pins.find(t=>t.commodity==='Phosphate').site,'Phosphate mine ↗')+'<br>'+csv('comparisons')+' · '+csv('tenures')+
   '<details><summary>Tenure and rehabilitation records</summary>'+d.notes.filter(t=>t.section==='Phosphate').map(note).join('')+'</details>'
 }
 function archive(d){
  return '<h3>Names without fixed positions</h3><p>The 1965 field descriptions, quarry photographs and shire plan document workings at different scales. Each name remains searchable here. None has been assigned to a modern lease by proximity.</p>'+
   '<label for="cxSearch">Filter the archive</label><input id="cxSearch" type="search" placeholder="Field 5A, South Point, SP4…">'+
   '<div id="cxEntries">'+d.notes.filter(t=>t.section==='Archive').map(note).join('')+'</div><small id="cxEmpty" hidden>No matching entry</small>'+csv('notes')
 }
 function minerals(d){
  return '<h3>How the phosphate arrived</h3><p>At the old South Point limestone quarry, apatite veins replaced dolomite. At No. 8, the author describes cement around dolomite fragments. The same minerals record different processes.</p>'+
   '<small>Trueman, 1965 · original mineral names retained. Each sequence belongs to its own sample or caption. The thesis provides no fluid-inclusion analysis for these comparisons.</small>'+
   d.growth.map(t=>'<article><small>'+esc(t.sample+' · '+t.area)+'</small><strong>'+esc(t.phase_a+(t.relation==='Same event'?' + ':' → ')+t.phase_b)+'</strong><p>'+esc(t.relation+' · '+t.note)+'</p>'+link(t.page_url,t.locator)+(t.compare?' · '+link(t.compare,'Compare'):'')+'</article>').join('')+csv('growth')
 }
 function solid(d){
  const cells=d.assay
  const total=(cells.slice(0,17).reduce((a,v)=>a+(v.printed==='nd'?0:Number(v.printed)),0)).toFixed(2)
  return '<h3>North-West Quarry · 12 ft</h3><p>Trueman’s sample NW is solid phosphate. The chemical analysis below cannot establish a dissolved broth.</p>'+
   '<p>Listed amounts add to <strong>'+total+'%</strong>. The table gives <strong>101.11%</strong> before subtracting 1.07 for fluorine and 100.04% afterward. The 0.06 percentage-point difference remains unexplained.</p>'+
   '<div class="cxGrid">'+cells.map(t=>'<div>'+esc(t.field)+'<b>'+esc(t.printed)+'</b></div>').join('')+'</div>'+
   '<small>Table 9 · Chemical Analysis % column only. nd means undetermined. The total, correction and corrected total are excluded from the sum.</small>'+
   link(cells[0].page_url,'Table 9')+' · '+link(cells[0].context,'Sampling context')+' · '+csv('assay')
 }
 function records(d){
  return '<h3>Two mine points, three older references</h3><p>We label the two MINEDEX sites by their island names and locations. Two USGS records and one Geoscience Australia record retain the parent label Australia. Their positions can represent large operations.</p>'+
   d.sites.filter(v=>v.site).map(t=>'<article><strong>'+esc(t.title)+'</strong><p>'+esc(t.code+' · '+t.listed+' · '+t.commodity+' · '+t.stage+' at '+t.extract)+'</p>'+
    btn('point/'+t.site,'On globe ↗')+link(t.register_url,'Register')+'</article>').join('')+
   '<small>Two other rows at the limestone point describe environmental groups. Neither adds a mine. The register’s operating category is dated and cannot confirm present activity.</small>'+
   d.identity.filter(t=>t.country_a!==t.country_b).map(t=>{
    const a=t.country_a==='Australia',k=a?t.record_a:t.record_b
    return '<article><strong>'+esc(k+' · '+(a?t.name_a:t.name_b))+'</strong><p>'+esc((a?t.commodity_a:t.commodity_b)+' · '+t.distance_m.toLocaleString('en-US')+' m from the '+(a?t.commodity_b:t.commodity_a).toLowerCase()+' point')+'</p>'+
     '<small>'+esc(t.decision)+'</small>'+btn('point/'+k,'Inspect older record ↗')+'</article>'
   }).join('')+csv('sites')+' · '+csv('identity')
 }
 const tabs={quarry:'Quarry plan',mine:'Satellite',records:'Identity',archive:'Field notes',growth:'Growth',assay:'Rock chemistry'}
 function open(data,route,jump,back){
  const [tab,key]=route.split('/'),d=data.christmas
  const pages={quarry:older,mine:field,archive,growth:minerals,assay:solid,records}
  display('Christmas Island',style+'<section id="cxPanel">'+btn('back','← Mine directory')+
    '<div class="awTabs">'+Object.keys(tabs).map(k=>btn(k,tabs[k],k===tab)).join('')+'</div>'+pages[tab](d,key)+
    '<small>Derived from State of Western Australia · MINEDEX and SLIP tenements, and '+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner v2')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. '+link(repo+'Vugg-methods.md#christmas-island','Methods and limitations')+'</small></section>')
  const show=k=>open(data,k,jump,back)
  $('cxPanel').onclick=e=>{
   const k=e.target.closest('[data-cx]')?.dataset.cx
   if(!k)return
   if(k==='back')return back()
   if(k.startsWith('point/'))return jump(k.slice(6))
   show(k)
  }
  if(tab==='mine')$('cxFoot').onchange=()=>{show('mine/'+$('cxFoot').value);$('cxFoot').focus()}
  if(tab==='archive')$('cxSearch').oninput=e=>{
   const s=e.target.value.trim().toLowerCase()
   let count=0
   for(const el of $('cxEntries').children){
    el.hidden=!el.textContent.toLowerCase().includes(s)
    if(!el.hidden)count++
   }
   $('cxEmpty').hidden=count>0
  }
 }
 return {open,card}
})()
