// Two archives share one reader. Map numbers and source dates survive every view.
const bissauView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const sheet=k=>link(repo+'Vugg-Bissau-'+k+'.csv',k+' CSV')
 const n=v=>Number(v).toLocaleString('en-US')
 const btn=(path,label,on=false)=>'<button class="inlineButton" data-gw="'+esc(path)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(label)+'</button>'
 const card=path=>btn(path,'Guinea-Bissau · survey evidence ↗')
 const css=`<style>
 #gwPanel{overflow-wrap:anywhere;font-size:14px;line-height:1.48}
 #gwPanel nav{display:flex;flex-wrap:wrap;gap:3px 13px;padding:7px 0 12px}
 #gwPanel .inlineButton{padding:5px 0}
 #gwPanel [aria-pressed=true]{color:#ffda97;border-color:#efbd73}
 #gwPanel [hidden]{display:none!important}
 #gwPanel strong,#gwPanel summary{color:#f0d7a8}
 #gwPanel a{color:#99dcd4}
 #gwPanel p{margin:6px 0 10px}
 #gwPanel small{display:block;color:#b3c3cc;margin:6px 0 12px}
 #gwPanel summary{cursor:pointer;padding:7px 0}
 #gwPanel input,#gwPanel select{box-sizing:border-box;width:100%;max-width:100%;margin:3px 0 8px}
 #gwPanel article{border-top:1px solid #344652;padding:9px 0}
 #gwPanel h3{font-size:17px;letter-spacing:0;text-transform:none;color:#f9dca7}
 #gwPanel svg{width:100%;max-width:610px;height:auto;display:block;background:#0b1821;border-radius:9px;margin:8px auto 12px}
 #gwPanel svg text{font:12px system-ui;stroke:none;letter-spacing:0;fill:#d8e4e5}
 #coverage #gwPanel table{min-width:0;table-layout:fixed;width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums;margin-bottom:12px}
 #coverage #gwPanel td,#coverage #gwPanel th{padding:6px 2px;border-bottom:1px solid #334550;text-align:right}
 #gwPanel td:first-child,#gwPanel th:first-child{width:42%;text-align:left}
 #gwPanel tr[data-limit]{color:#f7ce8c}
 #gwPanel .gwLine{display:flex;justify-content:space-between;gap:10px}
 #gwPanel .gwLine b{color:#8fdbd4}
 </style>`
 const pages={farim:'Farim',sites:'1990 map',output:'Output',water:'Water',growth:'Rock history',surrire:'Surrire'}
 const citations=(d,scope)=>d.notes.filter(r=>r.scope===scope).map(r=>
   '<article>'+link(r.url,r.locator+' ↗')+'<p>'+esc(r.note)+'</p></article>').join('')
 function plan(d){
  const point=([e,y])=>[(e-470180)*.7,17+(1380830-y)*.7].map(f=>+f.toFixed(2))
  const poly=(k,c)=>'<polygon points="'+d.paths[k].map(v=>point(v).join(',')).join(' ')+'" stroke="'+c+'" stroke-width="1.6" fill="'+c+'" fill-opacity=".16"/>'
  const [pit,air]=d.points
  const spot=(r,c)=>{const [x,y]=point([r.e_m,r.n_m]);return '<circle cx="'+x+'" cy="'+y+'" r="3.7" fill="'+c+'" stroke="#0b1821"/>'}
  return '<svg viewBox="0 0 380 218" role="img" aria-label="North up. Most of the trial cut symbol fits in the western part of the satellite outline. The air station lies farther east.">'+
    '<path d="M 14 101 H 366 M 154 12 V 171" stroke="#304351" stroke-dasharray="3 5"/>'+
    poly('tw','#56cfcb')+poly('pit','#f7c675')+spot(pit,'#ffd083')+spot(air,'#f6f4ec')+
    '<text x="121" y="86" text-anchor="middle">Trial cut</text><text x="274" y="62" text-anchor="middle">Air · GB 2</text>'+
    '<path d="M 341 36 V 12 l-4 8 m4 -8 l4 8 M 30 182 v5 h70 v-5" stroke="#cfdde2" fill="none"/>'+
    '<text x="350" y="25">N</text><text x="65" y="204" text-anchor="middle">100 m</text>'+
    '<rect x="162" y="185" width="10" height="10" fill="#56cfcb"/><text x="178" y="195">TW-57521</text>'+
    '<rect x="264" y="185" width="10" height="10" fill="#f7c675"/><text x="280" y="195">Fig. 11.1</text></svg>'
 }
 function farim(d){
  const c=d.comparison[0]
  return '<h3>How much of this land was the pit?</h3><p>Farim · Guinea-Bissau. A trial excavation at a phosphate project was already water-filled in the 2015 assessment. Commercial extraction here remains unproved.</p>'+
   plan(d)+'<p><strong>'+c.symbol_pct+'% of the mapped box</strong> falls inside the satellite outline. The overlap covers <strong>'+c.outline_pct+'% of the outline</strong>. The eastern extension includes an air station about '+Math.round(c.separation_m)+' m from the centre.</p>'+
   '<small>The gold box is a map symbol about 178 × 148 m across. It approximates the reported 175 × 150 m cut. The shoreline and excavation boundary were never traced here. The photographed water level cannot establish conditions today.</small>'+
   btn('point/GW-F','Find the trial cut ↗')+' · '+btn('point/TW-57521','Open satellite record ↗')+
   '<p>'+d.points.slice(0,2).map(p=>link(p.url,p.locator)).join(' · ')+'</p>'+
   '<details><summary>Reconstruct the overlay</summary><p>Read the rotated PDF drawing in WGS84 / UTM zone 28N. Fit each axis to the printed grid and transform the original satellite geometry. The intersection is '+n(c.intersection_m2)+' m² in this grid. Decimal places describe the calculation only.</p>'+
   d.points.slice(0,2).map(r=>'<p>'+esc(r.read_at)+'<br>'+r.e_m+' E · '+r.n_m+' N</p>').join('')+
   '<p>'+sheet('controls')+' · '+sheet('comparison')+' · '+sheet('points')+'</p>'+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner v2')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</details>'+
   '<h3>One cut or two?</h3>'+citations(d,'Farim')+btn('water','Read the three shoreline samples ↗')
 }
 function sites(d,key){
  const r=d.sites.find(v=>v.number&&String(v.number)===key)
  if(r)return btn('sites','← All entries')+'<h3>'+esc(r.site+' · '+r.name)+'</h3>'+
   '<strong>'+esc(r.commodity+' · '+r.decision)+'</strong><p>'+esc(r.note)+'</p>'+
   '<p>'+link(r.url,r.table+' · '+r.listed)+'<br>'+link(r.caption_url,'Map entry '+r.number+' · PDF '+r.caption)+
   ' · '+link(r.location_url,'Location sheet '+r.location_sheet)+'</p>'+
   '<small>'+esc(r.anchor)+' · '+r.pixel_x+', '+r.pixel_y+' px from top left at 4,000 px long side. Approximate graticule reading. Allow several kilometres, especially near shore. Datum unconfirmed.</small>'+
   ([42,65].includes(r.number)?'<p><strong>Boundary review</strong> · This point falls outside the simplified coastline. Check the original survey before using the position.</p>':'')+
   btn('point/'+r.site,'Find this record ↗')+individual(d,r.site)+(r.number===86?'<p>'+link(d.notes.find(k=>k.page===49).url,'Read the split caption')+'</p>':'')
  return '<h3>Where did people dig?</h3><p>Guinea-Bissau’s mineral map distinguishes pits, quarries and deposits. Compare it with the 1991 UN report. A deposit alone stays off the mine layer.</p>'+
   '<small>24 mapped records · two Catió locations open · 32 deposits or prospects held. Map references are approximate. The national archive extends beyond these lists. Prainha and N’Hacra fall outside the simplified shoreline.</small>'+
   '<input id="gwFind" aria-label="Search inventory" placeholder="Name, material or map number">'+
   '<select id="gwFilter" aria-label="Evidence filter"><option value="">All entries</option><option value="site">Mapped records</option><option value="diff">Conflicting classifications</option><option value="open">Missing locations</option><option value="hold">Held deposits and prospects</option></select>'+
   '<small id="gwCount"></small><div id="gwEntries">'+d.sites.map(r=>'<article data-case="'+(r.site?r.decision.startsWith('Class')?'diff':'site':r.decision==='Hold location'?'open':'hold')+'">'+
    (r.site?btn('sites/'+r.number,r.number+' · '+r.name+' ↗'):'<b>'+esc(r.name)+'</b>')+
    '<div>'+esc(r.commodity+' · '+r.decision)+'</div><small>'+link(r.url,r.table+' · '+r.listed)+(r.site?' · '+link(r.caption_url,'Map '+r.number):'')+'</small></article>').join('')+'</div>'+
    sheet('sites')+' · '+sheet('controls')+citations(d,'Archive')
 }
 function individual(d,k){
  return d.output.filter(o=>o.site===k).map(o=>'<article>'+link(o.url,o.period)+' · '+esc(o.product)+' · <b>'+n(o.m3)+' m³</b></article>').join('')
 }
 function output(d){
  return '<h3>January 1989 – June 1990</h3><p>Estimated output by region, in cubic metres. Each sum matches the printed national subtotal. Open a material to check its contributing rows.</p>'+
   d.totals.map(t=>'<details><summary>'+esc(t.commodity)+' · '+n(t.sum_m3)+' m³</summary>'+
    d.production.filter(r=>r.commodity===t.commodity).map(r=>'<div class="gwLine"><span>'+esc(r.region+' · '+r.product)+'</span><b>'+n(r.m3)+'</b></div>').join('')+
    '<p>'+link(t.url,'Table 6 · '+n(t.printed_m3)+' m³')+'</p></details>').join('')+
   '<small>'+sheet('production')+' · '+sheet('totals')+'</small><h3>Individual workings</h3>'+
   '<p>The map captions cover different periods. Avoid adding these volumes to the regional figures or comparing them as annual rates.</p>'+
   [...new Set(d.output.map(o=>o.site))].map(k=>{const r=d.sites.find(s=>s.site===k);return btn('sites/'+r.number,k+' · '+r.name+' ↗')+individual(d,k)}).join('')+sheet('output')
 }
 function water(d){
  return '<h3>Farim · July 2015</h3><p>Three shoreline grabs in the rainy season. These samples describe surface water in a trial pit. They cannot identify the ancient fluid that formed the deposit.</p>'+
    '<p><strong>Mercury was below detection.</strong> The table prints the method limit. Detection flags for other repeated values remain unresolved.</p>'+
    '<small>Columns 01–03 follow BC-SW-15-01 through BC-SW-15-03. Metals follow the table headings. The narrative instead calls the results dissolved.</small>'+
    '<table><thead><tr><th>Field</th><th>01</th><th>02</th><th>03</th></tr></thead><tbody>'+
    d.water.filter(r=>r.column===1).map((r,i)=>'<tr'+(r.field==='Mercury'?' data-limit':'')+'><th>'+link(r.url,r.field)+'<br>'+esc(r.unit)+'</th>'+
      d.water.slice(i*3,i*3+3).map(v=>'<td>'+(v.field==='Mercury'?'ND<br>':'')+esc(v.printed)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'+
    '<p>'+link(d.water[0].url,'Table 11.4')+' · '+sheet('water')+'</p>'+citations(d,'Water')
 }
 function growth(d){
  return '<h3>How the rocks changed</h3><p>These are local relationships and interpretations. They come from different units and cannot be joined into a single growth sequence. None is a direct fluid-inclusion measurement.</p>'+
    d.growth.map(r=>'<article><small>'+esc(r.unit+' · '+r.basis)+'</small><strong>'+esc(r.earlier)+'</strong><p>↳ '+esc(r.relation)+' · '+esc(r.later)+'</p>'+link(r.url,'PDF '+r.page)+'</article>').join('')+
    sheet('growth')+citations(d,'Farim geology')+btn('surrire','Inspect the dolerite quarry ↗')
 }
 function surrire(d){
  const q=d.points[2]
  return '<h3>Surrire · airport aggregate</h3><p>A 2025 assessment records a working quarry. Its site diagram separates the blasting area from the rest of the site. The reference point marks the northern part of the mapped area.</p>'+
    btn('point/GW-S','Find the quarry ↗')+' · '+link(q.url,q.locator)+
    '<small>'+esc(q.read_at)+' · WGS84 / UTM 28N. The nearby water-sampling points do not mark the face.</small>'+
    citations(d,'Surrire')+'<h3>Did it supply Farim?</h3><p>The proposed source predates this quarry’s reported opening. The 1990 Surir deposit, the Saltinho supply proposal and Surrire stay separate.</p>'+citations(d,'Supply question')
 }
 function open(data,route,jump,back){
  const [tab,k]=route.split('/'),d=data.bissau
  const part={farim,sites,water,growth,surrire,output}
  display('Guinea-Bissau',css+'<section id="gwPanel">'+btn('back','← Mine directory')+
    '<nav aria-label="Guinea-Bissau evidence">'+Object.entries(pages).map(([t,label])=>btn(t,label,t===tab)).join('')+'</nav>'+
    part[tab](d,k)+'<small>'+link(repo+'Vugg-methods.md#guinea-bissau','Sources and limitations')+' · '+sheet('notes')+'</small></section>')
  $('gwPanel').onclick=e=>{
   const v=e.target.closest('[data-gw]')?.dataset.gw
   if(!v)return
   if(v==='back')return back()
   if(v.startsWith('point/'))return jump(v.slice(6))
   open(data,v,jump,back)
  }
  if($('gwFind')){
   const clean=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
   const update=()=>{
    const term=clean($('gwFind').value.trim()),mode=$('gwFilter').value
    let shown=0
    for(const v of $('gwEntries').children){
     const key=v.dataset.case
     v.hidden=!(clean(v.textContent).includes(term)&&(!mode||key===mode||mode==='site'&&key==='diff'))
     if(!v.hidden)shown++
    }
    $('gwCount').textContent=shown+' of '+d.sites.length+' entries'
   }
   $('gwFind').oninput=$('gwFilter').onchange=update
   update()
  }
 }
 return {open,card}
})()
