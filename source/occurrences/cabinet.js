// Separate evidence layer. Records at matching coordinates remain independently addressable.
const cabinetView=(()=>{
 const s=Object.fromEntries(Object.entries(cabinetData).map(([key,[cols,...rows]])=>
  [key,rows.map(row=>Object.fromEntries(cols.map((col,k)=>[col,row[k]])))]))
 const titles={catalogue:'Type specimens',countries:'Country gaps',journal:'New descriptions',sites:'Luxembourg workings',borders:'Border review',growth:'Growth order',fluids:'Vein fluids'}
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Cabinet'
 const cite=(file,title,n)=>link(s.sources.find(r=>r.file===file).source+(n?'#page='+n:''),title)
 const csv=(key,title)=>link(repo+'-'+key+'.csv',title)
 const btn=(key,text)=>'<button class="inlineButton" data-cabinet-view="'+esc(key)+'">'+esc(text||titles[key])+' ↗</button>'
 const jump=(id,text)=>'<button class="inlineButton" data-arctic-mine="'+esc(id)+'">'+esc(text)+' ↗</button>'
 const details=(title,body,attr='')=>'<details class="waterMore" '+attr+'><summary>'+esc(title)+'</summary>'+body+'</details>'
 const table=(cols,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+cols.map(v=>'<th>'+esc(v)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(v??'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 const id=p=>p.key||p.ima
 const places=new Map(s.places.map(t=>[t.key,t]))
 const news=new Map(s.newsletter.filter(t=>t.sheet_row).map(t=>[t.sheet_row,t]))
 const rows=new Map(s.specimens.map(t=>[t.row,t]))
 const members=new Map()
 for(const r of s.specimens){
  if(!r.place)continue
  if(!members.has(r.place))members.set(r.place,[])
  members.get(r.place).push(r)
 }
 const marks=new Map()
 for(const p of [...s.places,...s.newsletter]){
  if(p.hold)continue
  const rec=make([p.longitude,p.latitude,p.locality],4,p)
  marks.set(String(id(p)),rec)
  typeReports.push(rec)
 }
 const point=p=>p.hold?'<small>Off map · '+esc(p.hold)+(p.inside?' · global outline '+esc(p.inside):'')+'</small>':
  '<button data-specimen-point="'+esc(id(p))+'" class="inlineButton">Locate '+p.latitude+'°, '+p.longitude+'° ↗</button>'
 const bivels=()=>'<p>Two parts of one type sample from tunnel spoil. FD040 supplied microprobe material and 21302 supplied the structure determination. No mine inferred.</p>'+cite('biv.pdf','Bivels · p. 450',2)
 function notice(p){
  return '<article data-notice="'+esc(p.ima)+'"><h4>'+esc(p.name+' · IMA '+p.ima)+'</h4><p>'+esc(p.code+' · '+p.locality)+'<br>'+esc(p.coordinates+' · '+p.catalogue)+'</p>'+
   '<small>'+esc(p.note)+'</small>'+point(p)+' · '+link(p.source,'CNMNC 93 · p. '+p.printed)+
   (p.sheet_row?' · '+btn('catalogue/'+p.sheet_row,'Sheet1 row '+p.sheet_row):'')+'</article>'
 }
 function marker(p){
  const group=members.get(p.key)||[]
  return '<h3>TYPE LOCALITY · '+esc(p.code)+'</h3><small>Collection provenance. No extraction or present access implied.</small>'+
   (p.key?'<p>'+esc(p.locality)+'</p><small>'+esc(p.review||'Country agrees at global map scale')+'</small>'+
    (p.review?bivels():'')+group.slice(0,15).map(r=>'<p>'+btn('catalogue/'+r.row,r.name+' · '+(r.accession??'row '+r.row))+'</p>').join('')+
    (group.length>15?btn('catalogue/'+p.key,'All '+group.length+' records'):''):notice(p))+'<p>'+btn('catalogue')+'</p>'
 }
 function specimen(r,expanded=false){
  const p=places.get(r.place)
  const j=news.get(r.row)
  const subject=r.name+' · '+(p?.code||'—')+' · row '+r.row
  const location=p?'<p>'+esc(p.locality)+'</p>'+point(p)+(p.review?'<p>'+esc(p.review)+'. Global outline gives '+esc(p.inside)+'.</p>'+bivels():''):
   '<p>Type locality blank in Sheet1.</p>'+(j?notice(j):'<small>No replacement identified.</small>')
  return details(subject,location+'<p>'+esc([r.kind,r.institution,r.institution_country,r.accession].filter(x=>x!=null).join(' · '))+'</p>'+
   '<p>'+esc([r.authors,r.publication].filter(Boolean).join(' · '))+'</p><small>'+esc(r.comments)+'</small>'+
   '<p>Catalogue '+esc(r.number)+' · Sheet1 '+r.row+' · IMA '+esc(r.ima??'—')+'<br>deposit letter '+r.letter_row+' · IMA '+esc(r.letter_ima??'—')+'</p>'+
   (r.conflict?'<small class="gold">Sheet identifiers differ. Both retained.</small>':'')+
   (r.row===7779?cite('ima84.pdf','Newsletter 84 · Simonellite · 24-F',6):'')+
   reefView.specimen(r.row)+btn('catalogue/'+r.row,'Open linked rows'),(expanded?'open ':'')+'data-sheet-row="'+r.row+'"')
 }
 const foldText=v=>String(v).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
 const indexed=s.specimens.map(r=>{
  const p=places.get(r.place)
  return [r,p,foldText([r.row,r.number,r.ima,r.name,r.authors,r.publication,p?.locality,r.institution,r.accession,r.letter_ima,r.comments].join(' '))]
 })
 function catalogue(focus){
  const one=rows.get(+focus)
  const links=one?(members.get(one.place)||[one]):[]
  const options=s.countries.filter(r=>r.references).map(r=>'<option value="'+(r.code||'XX')+'" '+((r.code||'XX')===focus?'selected':'')+'>'+esc(r.country)+'</option>').join('')
  return '<p>9,462 catalogue rows · 5,479 distinct locality descriptions. Pink rings mark 1,207 of those descriptions and 12 additional journal reports, often at the same coordinate. Independent of the selected mineral.</p>'+
   (one?'<h3>'+esc(one.name)+' · '+links.length+' linked by '+(one.place?'identical locality text':'row')+'</h3>'+specimen(one,true)+links.filter(r=>r!==one).map(r=>specimen(r)).join(''):'')+
   '<p>'+cite('ct.xlsx','CTMS 21b workbook')+' · '+csv('places','Location decisions')+' · '+btn('catalogue/5048','Bivels example')+'</p>'+
   '<label>Find a name, place, accession, author or row <input type="search" data-cab-search></label> '+
   '<label>Locality <select data-cab-country><option value="">All labels</option>'+options+'</select></label> '+
   '<label>Review <select data-cab-mode><option value="">All references</option><option value="working">Working words</option><option value="mapped">Mapped text</option><option value="hold">Held text</option><option value="missing">Missing locality</option><option value="conflict">Conflicting IMA numbers</option></select></label>'+
   '<div data-cab-list></div><small>Repository country never substitutes for locality. Working words include mine, pit, adit, colliery, shaft and quarry. The catalogue also contains meteorites, lunar material, obsolete names and unverified spellings.</small>'
 }
 function results(root,page=0){
  const q=foldText(root.querySelector('[data-cab-search]').value.trim())
  const c=root.querySelector('[data-cab-country]').value
  const m=root.querySelector('[data-cab-mode]').value
  const hits=indexed.filter(([r,p,t])=>(!q||t.includes(q))&&(!c||(p?.code||'XX')===c)&&
   (!m||({working:p?.working,mapped:p&&!p.hold,hold:p?.hold,missing:!p,conflict:r.conflict})[m]))
  const size=24,i=page*size
  const move=(n,title)=>'<button class="inlineButton" data-cab-page="'+n+'">'+title+'</button>'
  root.querySelector('[data-cab-list]').innerHTML='<p aria-live="polite">'+fmt(hits.length)+' references'+(hits.length?' · '+(i+1)+'–'+Math.min(hits.length,i+size):'')+' '+
    (page?move(page-1,'← Back'):'')+' '+(i+size<hits.length?move(page+1,'More →'):'')+'</p>'+hits.slice(i,i+size).map(([r])=>specimen(r)).join('')
 }
 function countries(){
  return '<p>250 atlas units · 110 have a catalogue locality label. Mine counts use the source country. Catalogue figures use the first country named in the type locality. Separate journal additions are excluded. Zero means no linked evidence here.</p>'+
   '<label>Filter countries <input type="search" data-cab-filter></label> <label><input type="checkbox" data-cab-zero> No public mine records</label>'+
   '<div data-cab-gaps></div>'+csv('countries','Countries and gaps')
 }
 function gaps(root){
  const q=foldText(root.querySelector('[data-cab-filter]').value)
  const zero=root.querySelector('[data-cab-zero]').checked
  root.querySelector('[data-cab-gaps]').innerHTML=s.countries.filter(t=>(!zero||t.mine_records===0)&&foldText(t.code+' '+t.country).includes(q)).map(t=>
   '<p data-gap="'+t.code+'"><b>'+esc(t.country)+'</b> · '+(t.mine_records===null?'—':fmt(t.mine_records))+' public mine records<br>'+
   t.descriptions+' descriptions · '+t.mapped+' mapped · '+t.working_words+' with working words ('+t.mapped_working+' mapped) '+
   (t.references?btn('catalogue/'+(t.code||'XX'),fmt(t.references)+' references'):'')+'</p>').join('')||'<p>No labels found.</p>'
 }
 function journal(){
  return '<p>12 blank locality cells have separate published evidence. One additional species has no matching catalogue row. The Japanese coordinate fails the minutes and seconds check. No repair assumed.</p>'+
   s.newsletter.map(notice).join('')+csv('newsletter','Journal crosswalk')
 }
 function sketch(r){
  const parts=s.outlines.filter(t=>t.site===r.site)
  if(!parts.length)return ''
  const shapes=parts.map(t=>JSON.parse(t.east_north_m))
  const pts=shapes.flat()
  const xx=pts.map(t=>t[0]),yy=pts.map(t=>t[1])
  const x=Math.min(...xx),y=Math.max(...yy),dx=Math.max(...xx)-x,dy=y-Math.min(...yy)
  const k=Math.min(272/dx,160/dy)
  const at=([e,n])=>[(150+k*(e-x-dx/2)).toFixed(2),(94+k*(y-n-dy/2)).toFixed(2)]
  const [a,b]=at([r.easting,r.northing])
  return '<svg viewBox="0 0 300 190" style="display:block;width:100%;max-width:360px;background:#102632" role="img" aria-label="North up. Survey point and published quarry boundaries">'+
   shapes.map(ring=>'<polygon fill="#40948d" stroke="#91edca" points="'+ring.map(q=>at(q).join(',')).join(' ')+'"/>').join('')+
   '<circle cx="'+a+'" cy="'+b+'" r="4" fill="#ffdf9c" stroke="#152834"/><text x="9" y="18" fill="white">N ↑</text></svg>'+
   '<p>'+r.area_ha+' ha · '+parts.length+' part'+(parts.length>1?'s':'')+' · gold survey point</p>'+
   (parts.length>1?'<small>The tiny second ring is below display scale. It is a separate polygon part in the same feature.</small>':'')+
   link(parts[0].source,'Survey area · '+parts[0].shape)
 }
 const plan=()=>'<p>The published lead mine point lies 270.7 m outside Luxembourg towards Belgium. The mine spans the border district. The point is preserved without snapping it to an entrance or to the historical plan.</p>'+
   cite('eis.pdf','1881–1898 plan · Fig. 49',71)+' · '+cite('eis.pdf','Lead and zinc · §9.5',70)
 function boundary(b){
  return '<p>Source '+esc(b.label)+' · global outline '+esc(b.world)+'<br>ACT · '+(b.national?esc(b.commune):'outside Luxembourg')+' · '+b.border_m+' m from border</p>'
 }
 function card(id){
  const b=s.boundary.find(t=>t.site===id)
  if(!b)return ''
  const r=s.sites.find(t=>t.site===id)
  return '<h3>Luxembourg · survey review</h3>'+boundary(b)+
   (!r?'':'<small>'+esc(r.scope)+'</small>'+sketch(r)+'<p>EPSG '+r.epsg+' · '+r.easting+' E · '+r.northing+' N</p>'+link(r.source,r.locator))+
   (id==='LUX-616'?plan():'')+s.growth.filter(t=>t.site===id).map(growthRow).join('')+
   '<p>'+btn('sites')+' · '+btn('borders')+'</p>'+btn('fluids')
 }
 function sites(){
  return '<p>11 active quarry polygons, six entries from the metallic minerals file and three published gallery entrances. Status belongs to the cited edition. Select a site to inspect the geometry, commodity and source.</p>'+
   s.sites.map(t=>'<p data-lux="'+t.site+'">'+jump(t.site,t.name)+' · '+esc(t.material)+'<br>'+esc(t.status)+(t.area_ha?' · '+t.area_ha+' ha':'')+'</p>').join('')+
   csv('sites','Source points')+' · '+csv('outlines','Polygon parts')
 }
 function borders(){
  return '<p>The world map counts 22 records in Luxembourg, but six come from France and six Luxembourg points fall in Germany on that outline. The ACT national and commune boundaries support the source label for all twelve. One further case falls outside.</p>'+
   plan()+'<p>'+cite('admin.zip','ACT boundaries')+' · '+csv('boundary','All 28 checks')+'</p>'+
   s.boundary.slice().sort((a,b)=>Number(a.national===(a.label==='LU'))-Number(b.national===(b.label==='LU'))).map(b=>
    details(b.site+' · '+b.name,boundary(b)+jump(b.site,'Open point'),'data-border="'+b.site+'"')).join('')
 }
 function growthRow(t){
  return '<article data-growth-place="'+esc(t.place)+'"><h4>'+esc(t.place+' · '+t.earlier+' → '+t.later)+'</h4><p>'+esc(t.basis+' · '+t.evidence)+'</p>'+link(t.source,t.locator)+'</article>'
 }
 function growth(){
  return '<p>A district model puts carbonates first. One vein at Fléssen preserves the opposite local order. The scale of each claim matters.</p>'+
   s.growth.map(t=>growthRow(t)+(t.site?jump(t.site,'Related working'):btn('catalogue/5048','Material at Bivels'))).join('')+csv('growth','Observations')
 }
 function readings(key){
  const same=r=>!key||r.sample===key
  const stations=s.stations.filter(t=>same(t)||t.sample.replace(/[AB]$/,'')===key)
  const gases=s.raman.filter(same),mix=s.mixed.filter(same),n=s.nitrogen.filter(same)
  return '<h4>Table 2 · locality references</h4>'+
    (['QS24','QS21'].includes(key)?'<small class="gold">Two subsites. Lowercase inclusion letters do not select uppercase locality A or B.</small>':'')+
    table(['Sample','Locality','Sheet','Lambert x','y'],stations.map(t=>[t.sample,t.locality,t.sheet,t.lambert_x||'—',t.lambert_y||'—']))+
    cite('ard.pdf','Table 2 · p. 591',5)+
    '<h4>Raman · gas phase · '+gases.length+' rows</h4><small>Z fractions. nd = undetected. n counts trials. Dh · P. Dhamelincourt, Lille. Bu · Burke, Amsterdam.</small>'+
    (gases.length?table(['Sample','CO₂','N₂','CH₄','n','Op.','Table 4'],gases.map(t=>[t.sample,t.Z_CO2,t.Z_N2,t.Z_CH4,t.trials,t.operator,t.column+' '+t.row])):'<p>No exact sample label here.</p>')+
    cite('ard.pdf','Table 4 · p. 594',8)+' · '+csv('raman','Gas readings')+
    '<h4>A₁ · reconstructed · '+mix.length+' rows</h4><small>X in mole percent, never wt% NaCl equivalent. CO₂ transitions in °C. L liquid, G gas, sub sublimation. A dash is blank. Δ is the sum of four printed X values minus 100.</small>'+
    (mix.length?table(['Label','Tf','Th','v H₂O','Z N₂','X H₂O','X NaCl','X CO₂','X N₂','Δ','d','D','v̄','V̄'],mix.map(t=>[t.sample+' '+t.letter,t.Tf_CO2_C,t.Th_CO2_C_phase,t.v_H2O,t.Z_N2,t.X_H2O_pct||'—',t.X_NaCl_pct||'—',t.X_CO2_pct,t.X_N2_pct||'—',t.X_sum_minus_100,t.d,t.D,t.vbar_cm3,t.Vbar_cm3])):'<p>No exact sample label here.</p>')+
    cite('ard.pdf','Table 5 · p. 595',9)+' · '+csv('mixed','All fields')+
    (!n.length?'':'<h4>QR12 · nitrogen-rich inclusions</h4>'+table(['Label','Th N₂ °C','Phase','Tf CO₂ °C','Z N₂','Z CO₂','Z CH₄'],n.map(t=>[t.letter,t.Th_N2_C,t.phase||'—',t.Tf_CO2_C,t.Z_N2,t.Z_CO2,t.Z_CH4]))+
    '<small>The table reaches 0.06 CO₂ and 0.02 CH₄. Keep the printed endpoints despite stricter prose.</small>'+cite('ard.pdf','Table 6 · p. 597',11))
 }
 function fluids(){
  const ids=new Set([...s.stations,...s.raman,...s.mixed].map(t=>t.sample))
  return '<h3>Ardennes · quartz veins</h3><p>Darimont reports gas measurements and modelled compositions. The same sample label does not prove the same inclusion. Switch between QS24 and QS24A to see why.</p>'+
    '<label>Sample <select data-cab-sample><option value="">All sample labels</option>'+[...ids].sort().map(k=>'<option>'+k+'</option>').join('')+'</select></label>'+
    '<div data-cab-readings>'+readings('')+'</div>'+
    '<h3>Stolzembourg · primary inclusions</h3><p>Staudt (1977), reproduced in Ferrantia 49. Leitz-Ortholux microscope and Leitz 350 stage. Three missing homogenizations. The authors infer other salts from low melting temperatures. No binary salinity calculation or recipe match.</p>'+
    table(['Row','Host','Final melting °C','Homogenization °C'],s.stolz.map(t=>[t.row,t.host,t.final_melting_C,t.homogenization_C]))+
    cite('n49.pdf','Table 9.1 · p. 91',93)+' · '+csv('stolz','Host readings')+' · '+jump('LUX-648','District record')
 }
 function open(key,focus){
  display(titles[key],'<div class="mineDirectory atlasAudit" data-cabinet="'+key+'" style="overflow-wrap:anywhere">'+
   '<nav>'+Object.keys(titles).filter(k=>k!==key).map(k=>btn(k)).join(' ')+' '+pipesView.start+reefView.nav()+'</nav>'+
   ({catalogue,countries,journal,sites,borders,growth,fluids})[key](focus)+
   '<p>'+csv('sources','Source fingerprints')+' · '+link(repo+'.md','Methods and source trail')+'</p></div>')
  const root=$('modalBody').querySelector('[data-cabinet]')
  if(key==='catalogue')results(root)
  if(key==='countries')gaps(root)
 }
 function navigate(view){
  if(location.hash==='#cabinet/'+view)open(...view.split('/'))
  else location.hash='cabinet/'+view
 }
 $('cabinetOpen').onclick=()=>navigate('catalogue')
 $('typeOn').onchange=()=>{if(!$('typeOn').checked&&inspected?.type===4)clearSelection();else render()}
 document.addEventListener('click',e=>{
  const t=e.target.closest('[data-cabinet-view],[data-specimen-point],[data-cab-page]')
  if(!t)return
  if(t.dataset.cabinetView)return navigate(t.dataset.cabinetView)
  if(t.dataset.cabPage)return results(t.closest('[data-cabinet]'),+t.dataset.cabPage)
  const mark=marks.get(t.dataset.specimenPoint)
  if(mark){
   $('typeOn').checked=true
   stack=[mark];modal.close();zoom=Math.max(zoom,5);show(0,true)
  }
 })
 document.addEventListener('input',e=>{
  const root=e.target.closest('[data-cabinet]')
  if(!root)return
  if(root.dataset.cabinet==='catalogue')results(root)
  if(root.dataset.cabinet==='countries')gaps(root)
  if(e.target.hasAttribute('data-cab-sample'))root.querySelector('[data-cab-readings]').innerHTML=readings(e.target.value)
 })
 return {marker,open,card}
})()
