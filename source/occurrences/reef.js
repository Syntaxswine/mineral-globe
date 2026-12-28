// Keep the collection, report, workings register and analytical populations distinct.
const reefView=(()=>{
 const s=Object.fromEntries(Object.entries(reefData).map(([key,[cols,...rows]])=>
  [key,rows.map(row=>Object.fromEntries(cols.map((col,k)=>[col,row[k]])))]))
 const titles={udu:'Udu pit · Fiji',diamond:'Letšeng diamonds',gases:'Olivine gases',audit:'Calculation checks',links:'Facility matches'}
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Reef'
 const csv=(name,title)=>link(repo+'-'+name+'.csv',title)
 const cite=(file,title,page)=>link(s.sources.find(r=>r.file===file).url+(page?'#page='+page:''),title)
 const button=(attr,key,label)=>'<button class="inlineButton" data-'+attr+'="'+esc(key)+'">'+esc(label)+' ↗</button>'
 const btn=(key,text)=>button('reef-view',key,text||titles[key])
 const nav=key=>Object.keys(titles).filter(k=>k!==key).map(k=>btn(k)).join(' ')
 const jump=id=>button('arctic-mine',id,id+' on Earth')
 const ct=row=>button('cabinet-view','catalogue/'+row,'CTMS '+row)
 const specimen=row=>[6120,6121].includes(row)?btn('udu'):[1898,1899].includes(row)?btn('diamond'):row===4445?btn('links','Kao mine'):''
 const details=(title,body,attr='')=>'<details class="waterMore" '+attr+'><summary>'+esc(title)+'</summary>'+body+'</details>'
 const table=(cols,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+cols.map(v=>'<th>'+esc(v)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(v??'—')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 const distances=key=>s.distances.filter(r=>r.site===key).map(r=>'<p>'+link(r.source,r.record)+' · '+fmt(r.distance_m)+' m<br>'+
   esc(r.latitude)+'°, '+esc(r.longitude)+'°<br>'+esc(r.scope)+'</p>').join('')
 const story=place=>s.growth.filter(r=>r.place===place).map(r=>'<p><small>'+esc(r.context+' · '+r.basis)+'</small><br><b>'+
   esc(r.first)+(r.basis==='Association'?' + ':' → ')+esc(r.second)+'</b><br>'+esc(r.scope)+' '+link(r.source,r.locator)+'</p>').join('')
 function plan(){
  const p=s.pit[0]
  const xy=(e,n)=>[e-816590,8210550-n].map(x=>x.toFixed(1))
  const pts=s.vertices.map(v=>xy(v.easting,v.northing).join(',')).join(' ')
  const [x,y]=xy(p.centroid_e,p.centroid_n)
  return '<svg viewBox="0 0 700 460" role="img" aria-label="Udu pit trace and 24 surveyed collars in UTM zone 60 south. North up." style="width:100%;background:#11212c;border-radius:12px">'+
   '<path d="M110 0v460M210 0v460M310 0v460M410 0v460M510 0v460M610 0v460M0 50h700M0 150h700M0 250h700M0 350h700" stroke="#28404c" fill="none"/>'+
   '<polygon points="'+pts+'" stroke="#f9c481" fill="#a16a3c" fill-opacity=".52" stroke-width="3"/>'+
   s.collars.filter(c=>c.x!=null).map(c=>{
    const [cx,cy]=xy(c.easting,c.northing),check=c.use!=='Fit'
    return '<g transform="translate('+cx+' '+cy+')"><title>'+esc(c.collar+' · '+c.use)+'</title>'+
     (check?'<path d="M0-8L8 0 0 8-8 0Z" stroke="#e6b3ff" fill="#342042" stroke-width="3"/>':'<circle r="6" fill="#8fe8de"/>')+'</g>'
   }).join('')+
   '<path d="M'+x+' '+y+'m-10 0h20m-10-10v20M538 392v8h100v-8M54 91V42l-8 14m8-14 8 14" stroke="white" stroke-width="3" fill="none"/>'+
   '<g font-size="24" font-family="system-ui" fill="white"><text x="44" y="32">N</text><text x="552" y="432">100 m</text><text x="314" y="353">1968–69 pit</text></g>'+
   '<path d="M298 345 230 306" stroke="white" fill="none"/></svg>'
 }
 function udu(){
  const p=s.pit[0]
  return '<h3>Where did the shovel cut?</h3>'+plan()+
   '<p>Gold outline · approximate pit. White cross · centre. Teal circles · 17 survey controls. Purple diamonds · 7 independent checks. Grid north up, 100 m spacing.</p>'+
   '<p>'+jump(p.site)+' '+link(p.source,'Figure 4')+' · '+fmt(p.area_m2)+' m² on the drawing. The dump locality is rounded to whole minutes. Its catalogue point lies '+p.catalogue_edge_m+' m beyond the outline. '+ct(6120)+' '+ct(6121)+'</p>'+
   '<p><b>97.5% of the pit trace</b> falls inside satellite polygon TW-49653, but the pit fills just 26.3% of that polygon. The rest may include other uses. '+link('https://doi.org/10.5281/zenodo.7894216','Tang and Werner')+' · '+link(repo+'.md','Area calculation')+'</p>'+
   details('How the position was fitted','<p>Matched borehole symbols to Tables 1–2. The largest fit residual is 1.22 m. Separate Table 3–4 checks reach 15.71 m. Their printed easting and northing headings appear reversed. The trace and its centre are approximate.</p>'+
    table(['Collar','Table','Role','Offset m','Omit m'],s.collars.map(c=>[c.collar,c.table,c.use,c.residual_m,c.omit_m]))+
    '<p>Omit shows how far the centre moves when one control is removed. '+csv('collars','Both axis readings')+' · '+csv('vertices','Trace vertices')+'</p>'+distances('FJP-1'))+
   '<h3>Two accounts of one production period</h3>'+
   table(['Material','Tonnes','Cu %','Zn %','Au g/t','Ag g/t'],s.production.slice(0,2).map(r=>[r.material,fmt(r.tonnes),r.Cu_pct,r.Zn_pct,r.Au_g_per_t,r.Ag_g_per_t]))+
   '<p>'+link(s.production[0].source,'September update')+' · '+link(s.production[2].source,'Prospectus')+' · Missing assays stay blank. Gold and silver refer to concentrate.</p>'+
   '<h3>Why the arrows point both ways</h3><p>The reported replacements belong to different textures. Rice et al. were checked through indexed text only. The original images remain unchecked.</p>'+story('Udu')
 }
 function earlier(){
  return '<p><b>A location clue from 2018.</b> '+link('https://doi.org/10.1007/s00410-018-1502-1','Stamm et al.')+
   ' describe an adjacent intrusion at Letšeng. Their '+link('https://www.researchgate.net/figure/Intrusive-kimberlite-blow-sample-KB14-01-a-Macroscopic-texture-with-subangular-to_fig2_327188378','Fig. 2 caption')+
   ' gives the code KB14-01 and describes overgrowth rims on olivine. This supports a local origin. We still need the sample transfer record to tie the gas aliquot to that rock. Abstract and caption only.</p>'
 }
 function diamond(){
  return '<h3>Two diamonds, three observations</h3><p>'+jump('AFR-LSO006')+' '+ct(1898)+' '+ct(1899)+'</p>'+
   s.diamond.map(r=>'<p><small>'+esc(r.sample+' · '+r.method)+'</small><br><b>'+esc(r.position+' · '+r.result)+'</b><br>'+esc(r.scope)+' '+link(r.source,r.locator)+'</p>').join('')+
   story('Letšeng')+'<h3>Where was the olivine collected?</h3><p>The sample labelled Letseng lies 58.85 km from the report reference point. We keep its gas measurements separate from both diamonds and leave its mine assignment open. '+btn('gases/8','Inspect KB14-01')+'</p>'+earlier()+
   '<p>Distances below use the technical report as origin. A reference point can differ from a mine boundary.</p>'+distances('AFR-LSO006')
 }
 function links(){
  return '<h3>Four accepted, four still open</h3><p>Compare each older survey with the yearbook. Only the accepted pairs carry a facility link. Survey coordinates stay unchanged.</p>'+
   s.links.map(r=>details((r.placed?'Linked':'Open')+' · '+r.facility+' · '+r.new_name,
    '<p>'+esc(r.reason)+'</p>'+table(['Field','Survey','Yearbook'],['name','operator','place','status'].map(k=>[k,r['old_'+k],r['new_'+k]]))+
    '<p>'+link(r.survey,r.candidate)+' · '+link(r.yearbook,r.facility)+' '+jump(r.candidate)+'</p>','data-reef-pair="'+r.facility+'"')).join('')+
   '<p>'+ct(4445)+' '+cite('kn.pdf','Kao type locality')+' · '+csv('links','Crosswalk')+'</p>'
 }
 const value=(v,d=6)=>v==null?'—':Number(v.toPrecision(d)).toString()
 function population(r){
  const steps=s.steps.filter(t=>t.s1===r.row)
  const method=steps.some(t=>t.lab==='Woods Hole')?'Woods Hole used magnetic crushing in vacuum, a MAP 215-50 for He and Ne, and a quadrupole mass spectrometer for Ar. ':''
  return '<article data-reef-sample="'+r.row+'"><h3>'+esc(r.sample+' · '+r.locality)+'</h3><p>'+esc([r.region,r.craton,r.material,r.age_Ma+' Ma'].join(' · '))+
   '<br>Table S1 row '+r.row+' · '+esc(r.latitude)+', '+esc(r.longitude)+' · outline '+esc(r.outline||'unresolved')+
   '<br>Contamination flag '+esc(r.contaminated??'blank')+' · '+esc(r.comment||'no comment')+'</p>'+
   (r.review?'<p><b>'+esc(r.review)+'</b></p>':'')+
   (r.row===8?'<p>One usable neon isotope measurement. The authors caution against extrapolation. '+btn('diamond','Check the location')+'</p>'+earlier():'')+
   '<p>'+method+(steps.some(t=>t.lab==='SUERC')?'SUERC used hydraulic crushing and a Helix SFT for helium. ':'')+cite('prim.pdf','Methods',9)+'</p>'+
   steps.map(t=>{
    const fields=s.cells.filter(c=>c.row===t.row)
    const get=k=>fields.find(c=>c.cell===k+t.row)?.value
    const norm=s.normalization.filter(n=>n.row===t.row)
    return details('S2 · '+t.row+' · '+t.lab+' · '+t.kind+' · ³He/⁴He '+value(get('L'))+' R/Ra',
     '<p>'+esc(t.label)+' · block '+t.first+' · groundmass flag '+esc(t.groundmass??'blank')+'</p>'+
     (t.row===65?'<p><b>P65 includes a previous run.</b> '+btn('audit','Inspect the subtotal')+'</p>':'')+
     table(['Cell','Reading','Unit','Value','Formula'],fields.map(c=>[c.cell,c.header+(c.uncertainty?' ± '+c.uncertainty:''),c.unit,c.value,c.formula||'—']))+
     (norm.length?'<p>Amount ÷ (mass × reported per gram). A simple division gives one.</p>'+
      table(['Gas','Cells','Ratio'],norm.map(n=>[n.isotope,n.amount_cell+' / (G'+t.row+' × '+n.per_g_cell+')',value(n.amount_over_mass_per_g)])):''),
     'data-reef-row="'+t.row+'"'+(t===steps[0]||t.row===65?' open':''))
   }).join('')+'</article>'
 }
 function gases(focus){
  const chosen=s.samples.find(t=>t.row===Number(focus))||s.samples.find(t=>t.row===8)
  return '<p>Olivine grains released gases from many inclusions during crushing. Amounts per gram refer to the host aliquot. They cannot give the dissolved concentrations of one fluid.</p>'+
   '<label>Choose a sample <select style="max-width:100%" data-reef-picker>'+s.samples.map(t=>'<option value="'+t.row+'"'+(t===chosen?' selected':'')+'>'+esc(t.sample+' · '+t.locality)+'</option>').join('')+'</select></label>'+
   population(chosen)+'<p>Only populated cells appear. Totals belong to the source. A blank flag remains unknown. '+cite('ne4.xlsx','Table S1')+' · '+cite('ne5.xlsx','Table S2')+' · '+csv('cells','All fields')+'</p>'+story('Kimberlites')
 }
 function audit(){
  const p=s.totals.find(t=>!t.agrees)
  return '<h3>BV1 · a subtotal counted twice</h3><p>103 of 104 gas totals agree with the individual crush steps of their run. P65 reads <b>'+esc(p.formula)+'</b>. It includes P58–60 and their subtotal P61, then P63–64 from the current run.</p>'+
   table(['²⁰Ne cc STP/g','Value'],[['Published P65',p.published],['P63 + P64',p.step_sum]])+
   '<p>Both results remain visible. '+btn('gases/14','BV1 rows')+' '+csv('totals','104 sums')+'</p>'+
   '<h3>Why is helium different?</h3><p>Dividing gas amount by mass reproduces 56 of 56 neon and argon values, and 1 of 56 helium values. The methods mention gas splitting. The workbook alone cannot establish the correction factors. '+csv('normalization','168 comparisons')+'</p>'+
   '<h3>Two neon cutoffs</h3><p>43 Woods Hole steps report neon isotope ratios. All have ²⁰Ne above 6 × 10⁻¹² cc (Q2). Only four exceed 10⁻¹⁰ cc (A146). KB14-01 row 27 falls between the two. '+btn('gases/8','Row 27')+' '+cite('ne5.xlsx','Original workbook')+'</p>'
 }
 function card(id){
  const review=s.links.find(r=>r.candidate===id)
  if(id!=='FJP-1'&&!review)return ''
  return '<p>'+ (id==='FJP-1'?btn('udu','Pit plan, production and growth'):id==='AFR-LSO006'?btn('diamond','Diamond spectra and sample locations'):'')+
   (review?btn('links',review.facility+(review.placed?' · linked':' · possible only')):'')+'</p>'
 }
 function open(key,focus){
  display(titles[key],'<div class="mineDirectory atlasAudit" data-reef="'+key+'" style="overflow-wrap:anywhere"><nav>'+pipesView.start+nav(key)+'</nav>'+
   ({udu,diamond,gases,audit,links})[key](focus)+'<p>'+csv('sources','Source fingerprints')+' · '+link(repo+'.md','Methods and limits')+'</p></div>')
 }
 function navigate(key){
  if(location.hash==='#reef/'+key)open(...key.split('/'))
  else location.hash='reef/'+key
 }
 document.addEventListener('click',e=>{
  const t=e.target.closest('[data-reef-view]')
  if(t)navigate(t.dataset.reefView)
 })
 document.addEventListener('change',e=>{
  if(e.target.hasAttribute('data-reef-picker'))navigate('gases/'+e.target.value)
 })
 return {nav,open,card,specimen}
})()
