// Chilean working IDs and the deposit-scale record at Escondida.
const chileView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Chile'
 const pages={survey:'Survey',access:'Access review',escondida:'Escondida',chemistry:'Trapped fluids',plot:'Read the plots'}
 const go=(to,label,on=false)=>'<button class="inlineButton" data-cl="'+esc(to)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(label)+'</button>'
 const count=x=>x.toLocaleString('en-US')
 const openPit=()=>go('map/CLM-210100070','Locate the main pit ↗')
 function card(v,id){
  const c=v.clm,[east,north,datum,zone]=c.utm
  return '<p class="gold">'+esc(c.kind)+' · '+esc(v.status)+'</p><small>GIS update '+esc(v.dated)+' · parent flag '+esc(c.flag)+' (S = yes, N = no). The flag applies to the operation as a whole.</small>'+
   '<p>'+esc(datum)+' · UTM '+zone+'S · '+east+' E, '+north+' N</p><small>DPA commune '+esc(c.code)+' · EPSG transformation '+c.epsg+' · nominal '+c.accuracy+' m. Replay differs by '+c.delta+' mm. Survey precision unknown.</small>'+
   (c.here>1?'<small>'+c.here+' installations share this position. Identity open.</small>':'')+
   go('FAENA-'+c.op,'Faena '+c.op+' · '+c.n+' of '+c.total+' mapped')+(id==='CLM-210100070'?go('escondida','Quartz and trapped fluids ↗'):'')+go('survey','Review the survey')
 }
 function survey(b,data){
  const regions=new Map()
  for(const v of Object.values(data.regional))if(v.clm)regions.set(v.area.split(' · ').pop(),v.clm.code.slice(0,2))
  return '<h3>One operation, many workings</h3><p>SERNAGEOMIN lists 37,635 facilities. Six types yield 17,098 candidates. We can place 11,234 installations under 8,496 operation IDs at 10,987 positions. The register includes abandoned workings.</p>'+
   '<div class="clBar"><i></i></div><p>7,799 underground · 3,389 open pits · 34 quarries · 12 placer workings</p>'+
   go('dir/','Browse 11,234 installations ↗')+' '+go('dir/CANTERA','Find quarries ↗')+
   '<p>5,856 abandoned installations belong to operations marked active in the system. The parent flag alone cannot establish production. Materials are reported resources.</p>'+
   '<h3>Explore a region</h3><div class="clRegions">'+Object.entries(b.states).sort((a,c)=>c[1]-a[1]).map(([region,n])=>go('dir/ZONE-'+regions.get(region),region+' · '+count(n))).join('')+'</div>'+
   '<p>No qualifying points in Ñuble or Aysén. All mapped points fall within the named commune and region on the 2023 DPA map. A matching commune cannot identify the exact pit.</p>'+
   '<details><summary>5,864 held · first reason per record</summary>'+Object.entries(b.outcomes).filter(([k])=>k!=='mapped').sort((a,c)=>c[1]-a[1]).map(([k,n])=>'<p>'+esc(k)+' · '+count(n)+'</p>').join('')+'</details>'+
   '<h3>Why hold Escondida Norte?</h3>'+go('escondida','Compare the pits and follow the quartz →')
 }
 function access(b){
  return '<h3>Does the name identify an entrance?</h3><p>911 held records belong to 528 operation IDs. Of these records, 481 share a parent with a mapped working. Twenty are at exactly the same coordinates. These are leads for comparing mine plans.</p>'+
   '<p>Eight open pits or quarries contain Pozo or Portal. The word may belong to a place name. Check the working plan before counting a separate excavation.</p>'+
   '<p><label>Show <select id="clSet"><option value="names">Eight possible place names</option><option value="same">Exact position</option><option value="parent">Mapped parent group</option><option value="none">No mapped sibling</option><option value="all">All 911</option></select></label></p>'+
   '<label>Find by name, ID or commune <input id="clFind" type="search"></label><div id="clHits"></div>'+link(repo+'-access.csv','All component links and source queries')
 }
 function matches(b,offset){
  const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
  const query=norm($('clFind').value.trim()),filter=$('clSet').value
  const rows=b.access.filter(a=>(filter==='all'||(filter==='names'?a[5].startsWith('open'):filter==='same'?a[11]:filter==='parent'?a[9]>0:!a[9]))&&norm(a.join(' ')).includes(query))
  $('clHits').innerHTML='<p>'+rows.length+(rows.length===1?' record':' records')+'</p>'+rows.slice(offset,offset+12).map(([id,op,kind,name,term,,status,resource,commune,n,metres,same])=>
   '<article><b>'+esc(name)+'</b><small>'+esc(kind+' · '+status+' · '+commune+' · '+resource)+'</small><p>'+esc(id+' · '+term+' · faena '+op)+'</p>'+
   (n?'<p>'+esc(n+' mapped in group · nearest '+metres+' m'+(same?' · same position as '+same:''))+'</p>'+go('FAENA-'+op,'View mapped group'):'<p>No mapped working under this parent.</p>')+
   link('https://arcgisawa.sernageomin.cl/server/rest/services/Instalaciones_WGS84/FeatureServer/2/query?where=id_instalacion%3D%27'+id+'%27&outFields=id_instalacion,nombre_instalacion,id_faena,tipo_instalacion,estado_instalacion&f=html','Installation query')+'</article>').join('')+
   (offset>0?go('offset/'+(offset-12),'← Previous'):'')+(rows.length>offset+12?go('offset/'+(offset+12),'Next →'):'')
 }
 function family(data,k){
  const op=k.slice(6),members=Object.entries(data.regional).filter(([,v])=>v.clm?.op===op)
  if(!members.length)return '<p>No mapped installation for this operation ID.</p>'
  const c=members[0][1].clm
  return '<h3>'+esc(c.name)+'</h3><p>Faena '+esc(op)+' · '+c.n+' of '+c.total+' candidate installations mapped. Records share a parent. Their individual statuses can differ.</p>'+
   members.map(([id,v])=>'<p>'+go('map/'+id,v.name+' ↗')+'<br>'+esc(id+' · '+v.method+' · '+v.primary+' · '+v.status)+'</p>').join('')+
   (op==='140010'?go('escondida','Why is Norte missing?'):'')
 }
 function study(b){
  const p=b.pits
  return '<h3>Two names under faena 140010</h3><p>The register puts Norte '+p.metres+' m west-southwest of the main pit ('+p.bearing+'°). Williams describes the deposit roughly 5 km north of the mine. The original grid already has the discrepancy.</p>'+
   '<p class="gold">PSAD56 · 19S · '+p.easting_delta+' m east · '+p.northing_delta+' m north</p>'+
   '<p>We hold installation '+esc(p.norte)+' pending a pit-specific survey tie. Both points lie inside the same mapped mining footprint (TW-7054). That footprint cannot distinguish pits. '+link(p.url,'Williams 2003 · opening paragraph')+'</p>'+openPit()+' '+go('FAENA-140010','Operation file')+
   '<h3>Three generations of quartz</h3><p>Riveros and colleagues collected 120 samples from outcrops and drill cores in the central mine area. They give no pit-specific sample coordinates here. '+link(b.material[0].url.replace('#page=2','#page=1'),'Sampling and methods')+'</p>'+
   b.textures.map(t=>'<article><small>'+esc(t.relation)+' · '+(t.ordered==='yes'?'relative order':'order open')+'</small><b>'+esc(t.a+(t.ordered==='yes'?' → ':' · ')+t.b)+'</b><p>'+esc(t.reading)+'</p>'+link(t.url,t.locator)+'</article>').join('')+
   go('chemistry','Which fluids did the quartz trap? →')
 }
 function chemistry(b){
  const groups=[...new Set(b.material.map(a=>a.family))]
  return '<h3>Five inclusion populations</h3><p>20 polished sections · 143 inclusions studied by microthermometry · 80 analyzed by LA-ICP-MS in London. The authors give concentrations by population. Individual analyses and sample IDs remain unavailable here.</p>'+
   groups.map(k=>{
    const values=b.material.filter(a=>a.family===k)
    return '<article><b>'+esc(k)+'</b><p>'+esc(values[0].host)+'</p>'+[...new Set(values.map(a=>a.scope))].map(scope=>'<small>'+esc(scope)+'</small><div class="clCells">'+values.filter(a=>a.scope===scope).map(a=>'<span>'+esc(a.element+' '+(a.flag||a.printed+' '+a.unit))+'</span>').join('')+'</div>').join('')+link(values[0].url,values[0].locator)+'</article>'
   }).join('')+'<p>The two Mo flags carry no numerical value. A group summary cannot recover a whole starting fluid.</p>'+go('plot','Check the copper marks →')
 }
 const variables={Cu:'Copper',Mo:'Molybdenum',Fe:'Iron',Mn:'Manganese',Zn:'Zinc',Pb:'Lead',salinity:'Salinity',homogenization:'Homogenization'}
 function plot(b){
  const k=$('clVariable').value,marks=b.figures.filter(a=>a.variable===k),m=marks[0],log=m.axis==='log10'
  const unit=' '+m.unit,axis=x=>100*(x-m.axis_x0)/(m.axis_x1-m.axis_x0),tick=x=>count(log?10**x:x)
  $('clGraph').innerHTML='<p>'+esc(log?'Logarithmic scale · ppm · two different marks per population':'Linear scale · '+m.unit+' · black marks only')+'</p>'+
   [...new Set(marks.map(a=>a.family))].map(f=>{
    const rows=marks.filter(a=>a.family===f),printed=b.material.find(a=>a.family===f&&a.element===k)
    return '<article><b>'+esc(f+(f==='IF90'?' · vapor':f==='IF20H'?' · brine':''))+'</b>'+
     '<div class="clTrack" aria-hidden="true">'+rows.map(a=>'<i class="'+a.mark+'" style="left:'+axis(a.x_px)+'%"></i>').join('')+'</div><div class="clEnds"><span>'+tick(m.axis_v0)+'</span><span>'+tick(m.axis_v1)+'</span></div>'+
     rows.map(a=>'<p>'+esc(a.mark+' ≈ '+count(a.estimate)+unit)+'</p><small>x = '+a.x_px+' px · ±2 px gives '+count(a.minus2px)+' to '+count(a.plus2px)+unit+'</small>').join('')+
     (printed?'<p class="gold">Text · '+esc(printed.printed+' '+printed.unit)+(printed.unit==='%'?' ('+count(printed.ppm_if_mass_basis)+' ppm on a mass basis)':'')+'</p>':'')+'</article>'
   }).join('')+link(m.url,'Riveros et al. · figure '+m.figure)+' · '+link(b.material[0].url,'§3.3 concentrations')+
   '<p>Native image width '+m.width_px+' px · horizontal scale '+m.axis_x0+' to '+m.axis_x1+' px. Moving a pick by two pixels tests reading sensitivity only. The caption leaves mark statistics unspecified. These estimates stay separate from the reported chemistry.</p>'
 }
 const css='<style>#clBook nav,.clCells,.clRegions,.clEnds{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}#clBook [aria-pressed=true]{color:#ffda93;border-color:#cca357}#clBook article{border-left:2px solid #569899;padding:5px 0 6px 12px;margin:16px 0}#clBook article b,#clBook small{display:block;margin:5px 0}#clBook article p{margin:5px 0}.clCells span{padding:5px 8px;border-radius:4px;background:#83b7b421}.clBar,.clTrack{height:6px;background:#559b98;position:relative;margin:14px 0}.clBar i{display:block;width:69.42%;height:6px;background:#dbb577}.clTrack{margin:20px 6px 0;background:#9bbece}.clTrack i{position:absolute;top:-6px;width:4px;height:18px;transform:translateX(-50%);background:#111;border:1px solid #fff}.clTrack .red{background:#ff5656;top:-2px}.clEnds{justify-content:space-between;font-size:12px}#clVariable{max-width:100%;padding:6px}</style>'
 function open(data,k,jump,back){
  const b=data.chile
  const body=k==='survey'?survey(b,data):k==='access'?access(b):k==='escondida'?study(b):k==='chemistry'?chemistry(b):k==='plot'?
   '<h3>What do the lines mean?</h3><label>Figure variable <select id="clVariable">'+Object.entries(variables).map(([v,label])=>'<option value="'+v+'">'+esc(label)+'</option>').join('')+'</select></label><div id="clGraph"></div>':family(data,k)
  display('Chile · the Escondida record',css+'<section id="clBook">'+go('back','← Mine directory')+'<nav>'+Object.entries(pages).map(([key,title])=>go(key,title,key===k)).join('')+'</nav>'+body+'<p>'+link(repo+'.md','Methods and sources')+' · '+['installations','pits','growth','fluids','plots'].map(n=>link(repo+'-'+n+'.csv',n+' CSV')).join(' · ')+'</p></section>')
  if(k==='plot'){$('clVariable').onchange=()=>plot(b);plot(b)}
  if(k==='access'){$('clFind').oninput=$('clSet').onchange=()=>matches(b,0);matches(b,0)}
  $('clBook').onclick=e=>{
   const to=e.target.closest('[data-cl]')?.dataset.cl
   if(!to)return
   if(to.startsWith('offset/')){matches(b,Number(to.slice(7)));$('clFind').scrollIntoView({block:'center'});return}
   if(to==='back')return back()
   if(to.startsWith('dir/'))return back(to.slice(4),'CLM')
   if(to.startsWith('map/'))return jump(to.slice(4))
   open(data,to,jump,back)
  }
 }
 return {open,card}
})()
