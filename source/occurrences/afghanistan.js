// Afghan ASM observations are areas. Nothing here feeds a cell count back into the point inventory.
const afghanView=(()=>{
 const git='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const press=(id,t)=>'<button class="inlineButton" id="'+id+'">'+esc(t)+'</button>'
 const docs=()=>link('https://doi.org/10.5066/P9CCXO7R','USGS satellite survey')+' · '+link(git+'Vugg-Afghanistan-grid.csv','Cell register')+' · '+link(git+'Vugg-Afghanistan.csv','Historical decisions')
 const sky='#6ad9dd',ochre='#ffbb70',rose='#f7909b'
 const colors=g=>g.length===1?sky:g[0][12]==='same attributes'?ochre:rose
 const cache=new WeakMap()
 function group(data){
  if(!cache.has(data)){
   const map=new Map()
   for(const r of data.afghan.grid){
    if(!map.has(r[1]))map.set(r[1],[])
    map.get(r[1]).push(r)
   }
   cache.set(data,map)
  }
  return cache.get(data)
 }
 function card(data,entry,back,show,go){
  const map=group(data)
  const start=map.has(entry)?entry:'ASM-545'
  const areas=[...new Set(data.afghan.grid.map(r=>r[7]))].sort()
  display('Afghanistan · mining evidence','<div class="mineDirectory atlasAudit afAtlas">'+
   '<div class="mineActions">'+press('afHome','← Mine search')+press('afFluid','Kulam & Nilaw · fluids')+press('afHistorical','Kulam vein ↗')+'</div>'+
   '<h3>What can a square kilometre tell us?</h3>'+
   '<p>USGS interpreted imagery from selected areas in 2014 and 2017–2020. Each square covers one km². Counts refer to interpreted mine sites in that cell. Commodity confidence runs from 1 to 3, highest at 3. Empty areas have no entry here.</p>'+
   '<div class="afFilters"><input type="search" id="afQ" aria-label="Search Afghan survey" placeholder="District, commodity or row">'+
   '<select id="afArea" aria-label="Reported province"><option value="">All province labels</option>'+areas.map(v=>'<option>'+esc(v)+'</option>').join('')+'</select>'+
   '<select id="afMode" aria-label="Compare repeated squares"><option value="">All cells</option><option value="repeat">Repeated footprint</option><option value="diff">Different attributes</option><option value="counts">Different site counts</option></select></div>'+
   '<div class="mineActions">'+press('afPrev','← Previous')+'<span id="afN" aria-live="polite"></span>'+press('afNext','Next →')+'</div>'+
   '<div class="afTwo"><div><div id="afMap"></div><small>Grid north up · 1 km spacing · 8 km window. Select a coloured square. Outlined in white is the selected area.</small>'+
   '<small><b style="color:'+sky+'">■</b> Single &nbsp; <b style="color:'+ochre+'">■</b> Same attributes &nbsp; <b style="color:'+rose+'">■</b> Differing reports</small></div>'+
   '<div id="afObs" aria-live="polite"></div></div><details><summary>1,069 rows · 1,013 distinct footprints</summary>'+
   '<p>56 pairs have matching corners within 1 mm. In 35 pairs all attributes agree. 21 differ, three even in the number of sites. Counts from repeated rows are never added. No cell is assigned to a named mine. Province spellings are retained.</p>'+
   '<p>One-based USGS file rows correspond to the feature suffix in the WFS. OBJECTID repeats. Cell IDs use the first row of each group.</p>'+docs()+'</details>'+
   '<details><summary>2002 register · 91 regional references</summary><p>Of 1,079 entries, 91 have working evidence and usable positions. Two report mined mica only in the comments. Survey commodities include materials present at the site and may differ from the product. The historical positions are imprecise, for use at 1:1,000,000 or smaller scale.</p>'+
   Object.entries(data.afghan.decisions).map(([k,v])=>'<small>'+esc(k)+' · '+v+'</small>').join('')+
   link('https://pubs.usgs.gov/of/2002/0110/index.html','Orris & Bliss · report and workbook')+'</details></div>')
  $('afHome').onclick=back
  $('afHistorical').onclick=()=>go('AFG-425')
  let selected=start,rows=[]
  $('afFluid').onclick=()=>fluids(data,()=>card(data,selected,back,show,go),go)
  function list(choose){
   const area=$('afArea').value,mode=$('afMode').value,query=$('afQ').value.trim().toLowerCase()
   rows=[...map.values()].filter(group=>{
    const changes=group[0][12]
    if(mode==='repeat'&&!changes||mode==='diff'&&(!changes||changes==='same attributes')||mode==='counts'&&!changes.includes('Mine_Count'))return false
    return group.some(r=>(!area||area===r[7])&&(!query||[String(r[0]),'asm-'+r[0]].includes(query)||[r[4],r[7],r[8],r[9],r[6]].join(' ').toLowerCase().includes(query)))
   })
   if(choose||!rows.some(g=>g[0][1]===selected))selected=rows[0]?.[0][1]
   draw()
  }
  function move(step){
   const n=rows.findIndex(g=>g[0][1]===selected)
   selected=rows[(n+step+rows.length)%rows.length]?.[0][1]
   draw()
  }
  function draw(){
   const g=map.get(selected)
   $('afN').textContent=g?(rows.findIndex(v=>v===g)+1).toLocaleString('en-US')+' of '+rows.length.toLocaleString('en-US')+' cells':'No matching cell'
   $('afPrev').disabled=$('afNext').disabled=rows.length<2
   if(!g){$('afMap').innerHTML=$('afObs').innerHTML='';return}
   const r=g[0]
   let tiles='',label=''
   for(const set of rows){
    const v=set[0],x=140+(v[2]-r[2])*.04,y=140-(v[3]-r[3])*.04
    if(x>320||x< -40||y>320||y< -40)continue
    const key=v[1],active=g===set
    const counts=new Set(set.map(s=>s[11]))
    const quantity=counts.size>1?'≠':v[11]
    const tag='<g data-cell="'+key+'" style="cursor:pointer"><title>'+key+' · '+esc(v[8])+'</title><rect x="'+x+'" y="'+y+'" width="40" height="40" rx="4" fill="'+colors(set)+'" fill-opacity="'+(active?1:.72)+'" stroke="'+(active?'white':'#0a1c2b')+'" stroke-width="'+(active?3:1.5)+'"/><text x="'+(x+20)+'" y="'+(y+25)+'" text-anchor="middle" fill="#091526" font-size="15" font-weight="600">'+quantity+'</text></g>'
    if(active)label=tag
    else tiles+=tag
   }
   $('afMap').innerHTML='<svg viewBox="0 0 320 320" role="img" aria-label="Local mining survey squares around '+selected+'"><defs><pattern width="40" height="40" id="afLines" x="20" y="20" patternUnits="userSpaceOnUse"><path d="M0 40V0H40" fill="none" stroke="#32505c"/></pattern></defs><rect width="320" height="320" fill="#081a25"/><rect width="320" height="320" fill="url(#afLines)"/>'+tiles+label+'</svg>'
   $('afObs').innerHTML='<h3>'+esc(r[8])+' · '+esc(r[7])+'</h3><small>'+selected+' · '+(r[12]==='same attributes'?'Repeated, identical attributes':r[12]?'Differs in '+esc(r[12]):'Single survey row')+'</small>'+
    g.map(v=>'<article><strong>'+v[11]+' interpreted site'+(v[11]===1?'':'s')+'</strong> '+v[6]+' imagery<p>'+esc(v[4])+' · confidence '+v[5]+'/3'+(v[9]?'<br>'+esc(v[9])+' · confidence '+v[10]+'/3':'')+'</p><small>File row '+v[0]+' · WFS suffix .'+v[0]+'</small></article>').join('')+
    '<small>UTM 42N · centre '+Math.round(r[2])+' E, '+Math.round(r[3])+' N. This is the centre of a survey square.</small>'+
    '<div class="mineActions">'+press('afEarth','Locate on globe')+link('https://syntaxswine.github.io/mineral-globe/#afghanistan/'+r[0],'Cell link')+'</div>'+
    '<p>'+docs()+'</p>'
   $('afEarth').onclick=()=>show(g)
  }
  $('afPrev').onclick=()=>move(-1)
  $('afNext').onclick=()=>move(1)
  $('afArea').onchange=$('afMode').onchange=$('afQ').oninput=()=>list(true)
  $('afMap').onclick=e=>{const k=e.target.closest('[data-cell]')?.dataset.cell;if(k){selected=k;draw()}}
  list(false)
 }
 function paint(g){
  const ring=g[0][13].map(xyz)
  if(dot(ring[0],Z)<0)return
  const px=ring.map(p=>[x0+R*dot(p,X),y0-R*dot(p,Y)])
  const x=px.reduce((a,p)=>a+p[0]/4,0),y=px.reduce((a,p)=>a+p[1]/4,0)
  ctx.save()
  ctx.beginPath()
  for(const p of px)ctx.lineTo(...p)
  ctx.closePath()
  ctx.fillStyle=colors(g)+'88';ctx.fill()
  ctx.strokeStyle=colors(g);ctx.lineWidth=1.5;ctx.stroke()
  ctx.beginPath();ctx.arc(x,y,13,0,Math.PI*2);ctx.stroke()
  ctx.fillStyle='#081724ed';ctx.fillRect(x+16,y-11,104,24)
  ctx.fillStyle='#f5f9fb';ctx.font='12px system-ui';ctx.fillText(g[0][1]+' · 1 km²',x+21,y+5)
  ctx.restore()
 }

 function fluids(data,back,go){
  const {events,fluids}=data.afghan
  const record=t=>'<article><strong>'+esc(t.method)+'</strong><p>'+esc(t.finding)+'</p><small>'+esc(t.qualification)+'</small>'+link(t.url,t.locator)+'</article>'
  display('Afghanistan · pocket minerals & fluids','<div class="mineDirectory atlasAudit afAtlas">'+
   '<div class="mineActions">'+press('afGrid','← Imagery')+press('afKulam','Kulam vein ↗')+link(git+'Vugg-Kulam-Nilaw.csv','Sources & limits')+'</div>'+
   '<h3>Two localities, separate fluid histories</h3><p>Kulam vein has a historical production reference. Nilaw has a deposit extent and several field references. Neither supplies coordinates for these samples.</p>'+
   '<details id="afGrowth"><summary>Kulam · early spodumene, kunzite and overgrowths</summary><p>London (1986) discusses a reported Soviet growth sequence and a separate inference from inclusion contents. The sample collection spans unknown pockets.</p>'+
   events.filter(t=>t.locality==='Kulam').map(record).join('')+'</details>'+
   '<h3>Nilaw · trapped fluids in spodumene</h3><p>Natkaniec-Nowak & Słowakiewicz (2010) group inclusions into six assemblages. A number identifies a group within a host, not its place in a sequence. The first two tables separate homogenization from corrected crystallization conditions.</p>'+
   '<div class="afWarn">Tables 3 and 4 label the components mol%, yet each triplet sums to about 1. Values retain the original scale. No conversion to a recipe.</div>'+
   '<div class="mineActions"><select id="afHost" aria-label="Host and assemblage">'+fluids.filter(t=>t.column===2&&t.table<3).map((t,i)=>'<option value="'+i+'">'+esc(t.host+' · FIA '+t.FIA+' ('+t.inclusions+')')+'</option>').join('')+'</select>'+link(git+'Vugg-Nilaw.csv','67 cells')+'</div>'+
   '<div id="afDetail" aria-live="polite"></div>'+
   '<p>Sources reviewed through indexed text and captions. Check the original page images before relying on a transcription. The Polish paper calls the locality Laghman. The Raman paper uses Nuristan. No shared specimen numbers established.</p>'+
   link('https://geojournals.pgi.gov.pl/pg/article/view/29903','Polish Geological Institute')+
   '<details><summary>Nilaw · methods, fractures and Raman assignments</summary><p>Raman assignments are from the separate article’s abstract. No individual spectrum or concentration inferred.</p>'+
   events.filter(t=>t.locality==='Nilaw').map(record).join('')+'</details></div>')
  $('afGrid').onclick=back
  $('afKulam').onclick=()=>go('AFG-425')
  const show=()=>{
   const f=fluids.filter(t=>t.column===2&&t.table<3)[+$('afHost').value]
   const batch=fluids.filter(t=>t.host===f.host&&t.FIA===f.FIA)
   $('afDetail').innerHTML=[f.table,f.table+2].map(n=>{
    const list=batch.filter(t=>t.table===n)
    if(!list.length)return '<p>No component row for kunzite II in the indexed Table 4. Abstract ranges cannot fill it.</p>'
    return '<article>'+link(list[0].url,'Table '+n+' · p. '+list[0].page)+'<dl>'+list.map(t=>'<dt>'+esc(t.field)+'<small>'+esc(t.kind+' · column '+t.column)+'</small></dt><dd>'+esc(t.value)+'</dd>').join('')+'</dl>'+
     (n>2?'<strong>Component sum '+esc(list[0].component_sum)+'</strong>':'')+
     [...new Set(list.map(t=>t.note).filter(Boolean))].map(t=>'<small>'+esc(t)+'</small>').join('')+'</article>'
   }).join('')
  }
  $('afHost').onchange=show
  show()
 }
 return {card,group,paint,fluids}
})()
