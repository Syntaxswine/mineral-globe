// Opt-in mapped land use. Never expand the mine census with polygon markers.
const footprintView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const href='https://syntaxswine.github.io/mineral-globe/#mine/'
 const survey='https://doi.org/10.5281/zenodo.7894216'
 const licence='https://creativecommons.org/licenses/by/4.0/'
 const num=x=>x.toLocaleString('en-US')
 const area=n=>n>=1e6?(n/1e6).toLocaleString('en-US',{maximumFractionDigits:3})+' km²':num(Math.round(n))+' m²'
 const btn=(key,title,n=1)=>'<button class="inlineButton" data-footkey="'+esc(key)+'" data-footpos="'+n+'">'+esc(title)+' ↗</button>'
 const browse='<button class="inlineButton" id="viewFootprints">Tang & Werner ↗</button><button class="inlineButton" id="viewMaus">Maus 2019 ↗</button>'
 const intro='Tang & Werner (2023) · CC BY 4.0 · derived points. One footprint can include a dump, pond, plant or several pits. Multiple outlines can belong to one operation.'
 const credit=source=>source==='MV'?'Maus et al. v2 · 2019 Sentinel-2 mosaic · CC BY-SA 4.0 · derived points. Industrial land may include pits, dumps, plants and ponds.':intro
 function index(data){
  const stats=new Map(),byKey=new Map(),reverse=new Map(),mv=new Map(),cross=new Map()
  for(const [key,rows,counts]of [['TW-',data.foot,stats],['MV-',data.maus,mv]])for(const entry of rows){
   const [no,x,y,unit,m2,links]=entry,id=key+no
   if(key==='MV-'){
    cross.set(id,entry[7])
    for(const [other,a,b,half]of entry[7]||[]){
     const k='TW-'+other
     if(!cross.has(k))cross.set(k,[])
     cross.get(k).push([no,b,a,half])
    }
   }
   const s=counts.get(unit)||{all:0,empty:0}
   s.all++
   if(!links.length)s.empty++
   counts.set(unit,s)
   byKey.set(id,entry)
   for(const [key,n] of links){
    if(!reverse.has(key))reverse.set(key,[])
    reverse.get(key).push([id,n])
   }
   const title=area(m2)+' · '+(links.length?num(links.length)+' inside':'No point inside')
   data.rows.push([x,y,title,unit?data.areaName(unit):'', '', '', 'Satellite footprint',id])
  }
  return {stats,byKey,reverse,mv,cross}
 }
 function sketch(t){
  if(!t[6])return '<small>Outline omitted at this resolution. The original geometry was used for containment.</small>'
  const a=Array.from(atob(t[6]),s=>s.charCodeAt(0))
  const points=[]
  for(let i=2;i<a.length;i+=2)points.push(a[i]+','+(255-a[i+1]))
  return '<svg class="twShape" viewBox="-12 -12 279 279" role="img" aria-label="Simplified mining land outline with one interior reference marker">'+
    '<polygon points="'+points.join(' ')+'" fill="#67d5d530" stroke="#84eceb" stroke-width="2.5" stroke-linejoin="round"/>'+
    '<circle cx="'+a[0]+'" cy="'+(255-a[1])+'" r="5" fill="#ffc768" stroke="#142737" stroke-width="2"/></svg>'+
    '<small>Gold dot · reference marker. Simplified in an equal-area grid. North up. Shapes can be stretched.</small>'
 }
 function notes(data,id){
  return data.footnotes.filter(d=>d.site===id).map(d=>
    '<article class="twNote"><strong>'+esc(d.theme)+'</strong><p>'+esc(d.observation)+'</p><small>'+esc(d.qualification)+'</small>'+link(d.url,d.locator)+'</article>').join('')
 }
 function cases(data,id){
  let h=''
  if(id==='COM00104.00'){
   h+='<h3>Batu Hijau · skarn fluids</h3><p>Primary inclusions in vein quartz. Microthermometry with heating and freezing stages. Two populations, each described twice.</p>'+
    data.batu.map(d=>'<div class="twNote"><b>'+d.stage+' · '+d.Th_min_C+'–'+d.Th_max_C+' °C Th</b><p>'+d.wt_pct_NaCl_eq_min+'–'+d.wt_pct_NaCl_eq_max+' wt% NaCl equivalent</p>'+link(d.url,d.locator)+'</div>').join('')+
    '<small class="gold">The prograde maximum differs by one percentage point. These ranges cannot pair a temperature with a salinity or specify a complete fluid.</small>'+
    link(repo+'Vugg-Batu-Hijau.csv','Methods and ranges')
  }
  h+=notes(data,id)
  if(id==='SB-1')h+=btn('TW-17386','Inspect the separate nearby outline')+btn('IPP-SLB002','Compare USGS mine reference · 2.75 km away')
  if(id==='IPP-SLB002')h+='<p class="gold">This position is inside TW-17386. The independently reported plant is 2.75 km away, outside that outline. Neither identifies a particular pit.</p>'+btn('SB-1','Gold Ridge plant and growth sequence')
  if(id==='TW-17386')h+=btn('SB-1','Gold Ridge plant and growth sequence')
  if(h)h+=link(repo+'Vugg-footprint-studies.csv','Observation register')
  return h
 }
 function lake(data){
  const rows=data.lakes.slice(0,24).map((d,j)=>'<tr><th scope="row">'+esc(d.field)+' '+esc(d.units)+'</th><td>'+esc(d.printed)+'</td><td>'+esc(data.lakes[24+j].printed)+'</td></tr>').join('')
  return '<details id="bukukaLakes"><summary>Two flooded pits · 2018 water and 2021 map</summary>'+
   notes(data,'KUK-1')+'<h3>Pit water after mining</h3><p>These waters are separate from the fluid inclusions below. Sample suffixes are Cyrillic. A dash means no determination. Decimal commas follow the original.</p>'+
   '<table class="twLake"><thead><tr><th>Field</th><th>1-В · east</th><th>1-С · north</th></tr></thead><tbody>'+rows+'</tbody></table>'+
   link(data.lakes[0].image,'Original table')+' · '+link(repo+'Vugg-Bukuka-lakes.csv','48 cells with locators')+'</details>'
 }
 function card(data,id){
  const t=data.tw.byKey.get(id),[no,x,y,unit,m2,links]=t
  const maus=id.startsWith('MV-')
  const distinct=new Set(links.map(v=>v[0])).size
  return '<h3 class="mineRegional">Satellite footprint · '+id+'</h3><strong>'+esc(unit?data.areaName(unit):'No single map interior')+' · '+area(m2)+'</strong>'+
   '<p>'+y+'°, '+x+'°</p><small>'+credit(id.slice(0,2))+'</small>'+sketch(t)+waterView.card(id)+tanzaniaView.card(id)+pipesView.card(id)+reefView.card(id)+cabinetView.card(id)+arcticView.card(id)+mausView.compare(data,id,btn,repo)+
   '<h3>'+num(links.length)+(links.length===1?' position':' positions')+' inside</h3>'+
   (links.length?'<p>'+num(distinct)+' inventory '+(distinct===1?'ID':'IDs')+'. Location alone cannot tell us which operations made this footprint.</p>':
   '<p>No public position falls strictly inside. A mine may be listed elsewhere, or this could be ancillary land.</p>')+
   (id==='TW-57521'?bissauView.card('farim'):'')+
   (Object.hasOwn(data.christmas.labels,id)?christmasView.card('mine/'+id):'')+
   cases(data,id)+
   links.map(([key,n])=>{
    const r=data.rows[data.tw.rowIndex.get(key)]
    return '<div class="twNote">'+btn(key,(r[2]||'Unnamed')+' · '+key,n)+'<small>Position '+n+' · '+esc((data.details[key]?r[5]||r[4]:[r[4],r[5]].filter(Boolean).join(' · '))||'No listed material')+'</small></div>'
   }).join('')+
   (maus?'<p>GeoPackage FID '+no+' · WGS84. Displayed area comes from the source. No land ownership inferred.</p>'+
   link('https://doi.org/10.1594/PANGAEA.942325','Maus et al. v2')+' · '+link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')+' · '+link(repo+'Vugg-Maus-areas.csv','Decisions'):
   '<p>OBJECTID '+no+' · source polygon in WGS84 EASE-Grid Global. Boundary, operation and date require separate checks.</p>'+
   link(survey,'Tang & Werner v2')+' · '+link(licence,'CC BY 4.0')+' · '+link(repo+'Vugg-footprints.csv','Decisions'))+
   '<br>'+link(href+id,'Link to footprint')+'<br><button id="mineReturn" class="inlineButton">Browse footprints ↗</button>'
 }
 function mine(data,id){
  const found=data.tw.reverse.get(id)||[]
  let h=cases(data,id)+mausView.related(id)+waterView.card(id)+tanzaniaView.card(id)+pipesView.card(id)+reefView.card(id)+cabinetView.card(id)+arcticView.card(id)
  if(found.length)h+='<h3>Satellite outlines</h3><small>Position strictly inside mapped land. Identity unresolved.</small>'+
   found.map(([key,n])=>'<div>'+btn(key,key+' · position '+n)+'</div>').join('')
  return h
 }
 return {index,browse,intro,card,mine,lake,credit}
})()
