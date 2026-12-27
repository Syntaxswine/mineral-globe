// The yearbook has no geographic coordinates. Only explicit site links can jump to pins.
const yearbookView=(()=>{
 const docs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const norm=s=>String(s).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
 const fmt=n=>n.toLocaleString('en-US')
 const one=(id,t)=>'<button class="inlineButton" id="'+id+'">'+esc(t)+'</button>'
 const join=xs=>esc([...new Set(xs.filter(Boolean))].join(' · '))
 let cache
 function facilities(data){
  if(cache)return cache
  const byId=new Map()
  for(const row of data.yearbook.rows){
   const d=Object.fromEntries(data.yearbook.keys.map((k,i)=>[k,row[i]]))
   if(!byId.has(d.facility))byId.set(d.facility,[])
   byId.get(d.facility).push(d)
  }
  cache=[...byId.values()].map(list=>({list,d:list[0],text:norm(list.map(r=>[...Object.values(r),data.latvia[r.facility],data.regional[r.site]?.lv?.local_name].join(' ')).join(' '))}))
  return cache
 }
 function islandReview(v){
  return '<p>'+esc(v.note)+'</p>'+link(v.url,'Compare report · p. '+v.page)+' · '+
   link(docs+'Vugg-Island-review.csv','Review decisions')+
   (v.candidate?'<button class="mineAction" data-yearsite="'+v.candidate+'">Candidate property only ↗</button>':'')
 }
 function open(data,back,area='',query=''){
  const all=facilities(data), size=25
  display('Mines · 2024 yearbook','<div class="mineDirectory atlasAudit">'+
   '<div class="mineActions">'+one('ybBack','← Coverage')+one('ybMine','Mine search')+link(data.yearbook.source,'USGS release')+'</div>'+
   '<h3>Locations in the source’s own words</h3><p>'+fmt(all.length)+' facility IDs · '+fmt(data.yearbook.rows.length)+' commodity entries. One ID can describe several workings. The yearbook supplies no coordinates. Status refers to the cited edition. Product listings alone do not prove output.</p>'+
   '<input type="search" id="ybText" aria-label="Find a facility, place, operator or product" placeholder="Name, ID, locality, operator or product">'+
   '<div class="mineSelectors"><select aria-label="Yearbook area" id="ybArea"></select><select aria-label="Location evidence" id="ybFilter">'+
   '<option value="">All facilities</option><option value="open">Awaiting position review</option><option value="placed">Reviewed positions</option><option value="split">Status varies by entry</option></select></div>'+
   '<div class="mineActions">'+one('ybPrev','← Previous')+one('ybNext','Next →')+'<small id="ybCount"></small></div>'+
   '<div id="ybList"></div>'+link(docs+'Vugg-Yearbook.csv','Source row register')+'</div>')
  $('ybBack').onclick=()=>mineResearch.countries(data,back)
  $('ybMine').onclick=()=>back()
  $('ybArea').add(new Option('All reporting areas',''))
  for(const r of data.world)if(r.yearbook_ids)$('ybArea').add(new Option(r.name+' · '+fmt(r.yearbook_ids),r.code))
  $('ybArea').value=area
  $('ybText').value=query
  let page=0
  function draw(){
   const f=$('ybFilter').value,code=$('ybArea').value,terms=norm($('ybText').value).trim().split(/\s+/)
   const rows=all.filter(({d,list,text})=>(!code||code===d.code)&&terms.every(t=>text.includes(t))&&
     (!f||(f==='split'?new Set(list.map(r=>norm(r.status))).size>1:!!d.site===(f==='placed'))))
   const pages=Math.max(1,Math.ceil(rows.length/size))
   $('ybPrev').disabled=!page
   $('ybNext').disabled=page+1>=pages
   $('ybCount').textContent=fmt(rows.length)+(rows.length===1?' facility ID · ':' facility IDs · ')+fmt(rows.reduce((n,r)=>n+r.list.length,0))+(rows.length===1&&rows[0].list.length===1?' entry · ':' entries · ')+(page+1)+' / '+pages
   $('ybList').innerHTML=rows.slice(page*size,(page+1)*size).map(({d,list})=>
    '<article><small>'+join([d.country,d.facility])+'</small><strong>'+esc(d.name)+'</strong>'+
    '<p>'+join(list.flatMap(r=>[r.commodity,r.type,r.phase,r.form,r.descriptor]))+'</p>'+
    '<small>'+esc(d.place)+'</small>'+
    (data.islandReviews[d.facility]?islandReview(data.islandReviews[d.facility]):'')+
    (data.forge.facilities.some(v=>v.facility===d.facility)?link('#registers/forge/facilities/'+d.facility,'Compare iron operations'):'')+
    (d.code==='JP'?link('#registers/naito/facilities/'+d.facility,'Review Japanese map evidence'):d.code==='MN'?link('#registers/anas/facilities/'+d.facility,'Review Mongolian licence evidence'):d.code==='BT'?link('#registers/paro/facilities/'+d.facility,'Check Bhutan portal and leases'):d.code==='CN'?link('#registers/qin/facilities/'+d.facility,'Inspect Chinese editions'):d.code==='ZA'?link('#registers/veld/facilities/'+d.facility,'Compare South African surveys'):d.site?.startsWith('KML-')?link('#registers/veld/sites/'+d.site,'Inspect mining license'):d.site?.startsWith('KBA-')?link('#registers/kalba/sites/'+d.site,'Inspect Kazakhstan plans'):d.site?.startsWith('KTG-')?link('#registers/turgai/sites/'+d.site,'Inspect Turgai evidence'):d.code==='KZ'?'<p>'+esc(data.sary.facilities.find(r=>r.facility===d.facility).note)+'</p>'+link('#registers/sary/facilities/'+d.facility,'Review Kazakhstan evidence'):d.code==='RO'?'<p>'+esc(data.carpath.facilities.find(r=>r.facility===d.facility).reason)+'</p>'+link('#registers/carpath/facilities/'+d.facility,'Review Romanian sources'):d.code==='SK'?'<p>'+esc(data.tatry.facilities.find(r=>r.facility===d.facility).reason)+'</p>'+link('#registers/tatry/facilities/'+d.facility,'Review Slovak sources'):d.code==='HR'?'<p>'+esc(data.adria.facilities.find(r=>r.facility===d.facility).reason)+'</p>'+link('#registers/adria/facilities/'+d.facility,'Compare Croatian register'):d.code==='SI'?'<p>'+esc(data.sava.facilities.find(r=>r.facility===d.facility).reason)+'</p>'+link('#registers/sava/facilities/'+d.facility,'Check concession evidence'):'')+
    (d.code==='LV'?'<p>'+esc(data.latvia[d.facility])+'</p>'+link(docs+'Vugg-Latvia.csv','Latvia review'):'')+
    (d.site==='PAC-7'?'<p>Property centre from the 2024 technical report · no pit or sample coordinates</p>':'')+
    (d.site==='SB-1'?'<p>Plant reference only · separate from the pit locations</p>':'')+
    (d.site?'<button class="mineAction" data-yearsite="'+d.site+'">Reviewed area on globe ↗</button>':'<small>'+(d.code==='MN'||d.code==='BT'?'Reviewed · unplaced':d.code==='CN'?'Compared · unplaced':data.islandReviews[d.facility]?'Reviewed · unplaced':d.code==='GB'?esc(data.british.book[d.facility].decision):d.code==='LV'?'Reviewed · unresolved':'Position unreviewed')+' · no pin from this listing</small>')+
    '<details><summary>Source entries · '+list.length+'</summary>'+list.map(r=>
     '<div class="ybReceipt"><strong>'+join([r.entry,'CSV record '+r.record])+'</strong>'+
     '<p>'+join([r.group,r.commodity,r.type,r.phase,r.form,r.descriptor])+'</p>'+
     '<small>'+join([r.note])+'</small><small>'+join([r.status,'as of '+r.currentness,r.operator])+'</small>'+
     '<p>'+join([r.name,r.place,r.division_type,r.division])+'</p><small>'+join([r.location_notes,r.location_footnote])+'</small></div>').join('')+
    '<small>Header counts as record 1. Follow Global Entry to check the source citations, units and capacity notes.</small></details></article>').join('')||'<p>No matching facilities in this edition.</p>'
  }
  $('ybText').oninput=$('ybArea').onchange=$('ybFilter').onchange=()=>{page=0;draw()}
  $('ybNext').onclick=()=>{page++;draw()}
  $('ybPrev').onclick=()=>{page--;draw()}
  $('ybList').onclick=e=>{if(e.target.dataset.yearsite)mineLayer.jump(e.target.dataset.yearsite)}
  draw()
 }
 function fluids(data,back){
  const m=data.regional['GL-3'].gl
  const fields=['F','Cl','Br','NO3','SO4','Na','K','Li','Mg','Sr','Ba','Ca']
  display('Ivigtut · vanished waters','<div class="mineDirectory atlasAudit"><div class="mineActions">'+one('ivBack','← Coverage')+one('ivMap','Deposit area')+one('ivGrowth','Growth evidence ↗')+'</div>'+
   '<h3>Two published positions</h3><p>'+esc(m.position)+'</p>'+link(m.url,'1999 host granite')+' · '+link(m.related,'1991 open pit')+
   '<h3>Crush leach · 17 samples</h3><p>Crushing releases fluid from many inclusions together. Köhler’s team used ion chromatography, then estimated absolute ppm from salinity. Sodium and chloride are part of that calculation. The values cannot independently validate a starting broth.</p>'+
   '<p>Table 3 includes surrounding rocks and two stages. The samples have no verified link to the 1999 growth textures. Six cryolite samples remain here because the simulator has no cryolite host.</p>'+
   '<small>Read from the indexed dissertation text. The PDF page image remains unchecked. x means below detection. n.a. marks host interference. The &lt; sign is a limit. Check the unusually high fluoride in Bre_1 Qz and the charge ratio of IV 32 against the original.</small>'+
   '<div class="mineActions">'+link(data.ivigtut[0].source,'Köhler 2007 · Chapter 5, Table 3')+link(docs+'Vugg-Ivigtut.csv','Cell register')+'</div>'+
   '<div id="ivList">'+data.ivigtut.map(r=>'<details><summary>'+esc(r.row+' · '+r.sample+' · '+r.host)+'</summary>'+
    '<p>'+esc(r.origin)+' · '+esc(r.salinity)+' wt% NaCl equivalent</p><small>Estimated ppm · mixed inclusions</small>'+
    '<div class="ivIons">'+fields.map(k=>'<span>'+esc(k)+' <b>'+esc(r[k])+'</b></span>').join('')+'</div>'+
    '<p>Cl/Br '+esc(r.Cl_Br)+' · molar charge ratio '+esc(r.charge_ratio)+'</p></details>').join('')+'</div></div>')
  $('ivBack').onclick=()=>mineResearch.countries(data,back)
  $('ivGrowth').onclick=()=>associations.inspectClaim('Paper/Ivigtut/01')
  $('ivMap').onclick=()=>mineLayer.jump('GL-3')
 }
 return {open,fluids}
})()
