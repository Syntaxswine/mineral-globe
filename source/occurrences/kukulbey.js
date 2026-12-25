// The coverage denominator is public source records. Coordinates never join samples.
const mineResearch=(()=>{
 const docs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const button=(id,name)=>'<button class="inlineButton" id="'+id+'">'+esc(name)+'</button>'
 const num=n=>n.toLocaleString('en-US')
 function countries(data,back){
  const all=data.world,zero=all.filter(r=>!r.public_records).length
  display('Mine coverage','<div class="mineDirectory atlasAudit">'+button('gapBack','← Mine search')+
   '<h3>Public inventories</h3><strong>'+num(all.length-zero)+' of '+all.length+' countries and territories have records</strong>'+
   '<p>Counts follow the country label in each source. A zero means no indexed records under that label. Inventories overlap, and some territories sit under a parent country. No country is certified complete.</p>'+
   '<div class="mineSelectors"><input id="gapFind" aria-label="Find country or territory" placeholder="Country, territory or code"><select aria-label="Coverage" id="gapFilter"><option value="">All areas</option>'+
   ['No rows','Single inventory','Multiple inventories'].map(t=>'<option value="'+t+'">'+t+' · '+all.filter(r=>r.gap===t).length+'</option>').join('')+
   '<option value="missing">Missing commodities</option></select></div><small id="gapCount"></small>'+
   '<p>Opening a country searches the current globe edition. One blank and one joint Russia–Kazakhstan record remain unassigned. Separate mine openings are excluded. MRDS covers historical records, WU covers annual production. Other codes identify survey and publication sources. '+
   link(docs+'Vugg-country-coverage.csv','Coverage CSV')+'</p><div id="gapRows"></div></div>')
  $('gapBack').onclick=()=>back()
  const norm=t=>t.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
  const update=()=>{
   const q=norm($('gapFind').value.trim()),f=$('gapFilter').value
   const rows=all.filter(r=>norm([r.name,r.source_label,r.code].join(' ')).includes(q)&&
    (!f||(f==='missing'?r.no_commodity:r.gap===f))).sort((a,b)=>a.public_records-b.public_records||a.name.localeCompare(b.name))
   $('gapCount').textContent=rows.length+' areas · '+num(rows.reduce((n,r)=>n+r.public_records,0))+' records · fewest first'
   $('gapRows').innerHTML=rows.map(r=>'<article><strong>'+esc(r.name)+' · '+r.code+'</strong>'+
     (r.public_records?'<button class="inlineButton" data-iso="'+r.code+'">'+num(r.public_records)+' records ↗</button><small>'+esc(r.by_inventory)+
      (r.no_commodity?' · '+num(r.no_commodity)+' without commodity labels':'')+'</small>':'<small>No rows under this label</small>')+'</article>').join('')
  }
  $('gapRows').onclick=e=>{const r=all.find(r=>r.code===e.target.dataset.iso);if(r)back(r.source_label)}
  $('gapFilter').onchange=$('gapFind').oninput=update
  update()
 }
 const comparisons={'KUK-2':['10255453','NEU-612'],'KUK-3':['10304442','NEU-611']}
 function overlaps(data,m){
  const ids=comparisons[m.site]
  if(!ids)return ''
  const rad=Math.PI/180
  return '<h3>Possible overlaps · identity unresolved</h3><small>Similar names and tungsten records. Distances are to the rounded study centre. Inspect the original positions separately.</small>'+
    ids.map(id=>{
     const [x,y,name]=data.rows.find(r=>r[7]===id)
     const d=Math.sin((y-m.latitude)*rad/2)**2+Math.cos(y*rad)*Math.cos(m.latitude*rad)*Math.sin((x-m.longitude)*rad/2)**2
     const km=Math.round(12742*Math.asin(Math.sqrt(d)))
     return button('compare-'+id,name+' · '+id+' · ≈'+num(km)+' km ↗')
    }).join('')+'<br>'+link(docs+'Vugg-methods.md#kukulbey-name-checks','Check these distances')
 }
 function view(data,code,back){
  const keys={'KUK-1':'Bukuka','KUK-2':'Belukha-East','KUK-3':'Antonovogora'}
  const m=data.regional[code].kuk, rows=data.kuk.filter(r=>r.site_context===code)
  const sample=code==='KUK-1'
  const cite=d=>'<article><strong>'+esc(d.item)+'</strong> · '+link(d.page_url,d.locator)+
    '<p>'+esc(d.evidence)+'</p><small>'+esc(d.limit)+'</small></article>'
  const readings=rows.map(r=>'<details><summary>'+esc('Row '+r.table_row+' · '+r.sample+' · '+r.timing+' '+r.host+' · '+r.phase)+'</summary>'+
    '<p>'+esc(r.assemblage)+' · table '+r.association_table+(r.association_prose?' · prose '+esc(r.association_prose):'')+'</p>'+
    '<strong>Raman · '+esc(r.Raman_gas)+'</strong><p>'+esc([['Th_C','Th','°C'],['wt_pct_NaCl_eq','Salinity','wt% NaCl eq.'],['Teu_minus_C','Eutectic','−°C'],['Tice_minus_C','Ice melt','−°C'],['Th_CO2_C','CO₂ Th','°C'],['pressure_bar_estimate','Estimated pressure','bar']].filter(([k])=>r[k]!=='н.о.').map(([k,t,u])=>t+' '+r[k]+' '+u).join(' · '))+'</p>'+
    '<small>'+esc(r.qualification)+'</small><div class="mineActions">'+link(r.table_url,'Table p. 96')+link(r.context_url,'Context p. '+r.context_page)+'</div></details>').join('')
  display(m.name+' · Kukulbey','<div class="mineDirectory atlasAudit"><div class="mineActions">'+
   button('kukBack','← Mine search')+Object.keys(keys).filter(k=>k!==code).map(k=>button(k,data.regional[k].name)).join('')+'</div>'+
   '<h3>Historical tungsten working</h3><strong>'+esc(m.aliases)+'</strong><p>'+esc(m.evidence)+'</p><small>'+esc(m.position)+'</small>'+
   '<div class="mineActions">'+button('kukMap','Show study area')+link(m.url,'Mining p. 37')+link(m.map_url,'Fig. 1')+'</div>'+
   overlaps(data,m)+(sample?'<h3>Pit 18 · sample link unresolved</h3><p>Ontoev ties bismuthinite sample <b>3/56</b> to pit 18. Buk-4 has bismuthinite too, but its fluids were measured in vein quartz. The 1964 account describes stockwork stringers. Neither mineral nor deposit fixes the location.</p>'+
    data.trace.filter(r=>['Bukuka • pits 18 and 19','3/56','56077 • 1953','Buk-4','Bukuka'].includes(r.item)&&r.locator!=='p. 93 • Fig. 1 II').map(cite).join('')+
    '<details><summary>All '+data.trace.length+' archival entries</summary>'+data.trace.map(cite).join('')+'</details>'+
    link(docs+'Vugg-Bukuka-trace.csv','Archive register'):'')+
   '<h3>2019 · '+rows.length+' inclusion groups</h3><p>Each line is a group, sometimes spanning two specimens. Ranges use decimal commas. Ice and eutectic columns use the printed minus-degree convention. Undetermined fields are omitted. Raman gases are qualitative, ± marks qualified presence.</p>'+
   button('kukGrowth',sample?'Open Buk-4 growth evidence ↗':'Open growth evidence ↗')+readings+link(docs+'Vugg-Kukulbey.csv','All readings and source fingerprints')+'</div>')
  $('kukBack').onclick=()=>back()
  $('kukGrowth').onclick=()=>associations.inspectClaim('Paper/'+keys[code]+(sample?'/04':'/01'))
  for(const id of comparisons[code]||[])$('compare-'+id).onclick=()=>mineLayer.jump(id)
  $('kukMap').onclick=()=>mineLayer.jump(code)
  for(const k of Object.keys(keys))if(k!==code)$(k).onclick=()=>view(data,k,back)
 }
 return {view,countries}
})()
