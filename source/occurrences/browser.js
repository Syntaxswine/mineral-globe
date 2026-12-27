const {items,sites,fluids,trapped,scenarios,fields,cases}=catalog
const fmt=n=>n.toLocaleString('en-US'), esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const label=k=>({HMC:'High-Mg calcite',tigers_eye:"Tiger’s eye"}[k]||k[0].toUpperCase()+k.slice(1).replaceAll('_',' '))
const link=(u,t)=>'<a href="'+esc(u)+'" target="_blank" rel="noopener noreferrer">'+esc(t)+' ↗</a>'
const title={Well:'Bemidji oil-spill study',Canyon:'Grand Canyon waters',MED:'MED localities',MRDS:'USGS MRDS',VMS:'Massive sulfides',pCu:'Porphyry copper',sedCu:'Sedimentary copper',ODP:'ODP drill samples',Case:'Individual reports',Vent:'Vent fluids',Brine:'US produced waters',Geo:'Geothermal compilation',Spring:'Spring areas',Pore:'Pore waters',Mine:'Colorado site-days'}
const ordered=Object.keys(items).sort((a,b)=>label(a).localeCompare(label(b)))
title.Paper='Field studies'
registry.Paper={url:'https://doi.org/10.1093/petrology/egs068',title:'Sims et al. · Erebus phonolite',lookup:'Study-level mineralogy · approximate locality. No extraction inferred.'}
const fieldRows=[]
const fieldHits=supplement.family.map(r=>[fieldRows.push(r.slice(0,6))-1,r[6]==='gangue'?1:0,r[7],true])
const erebusRow=supplement.papers.find(r=>r[5]==='Erebus')
const erebusHit=[fieldRows.push(erebusRow)-1,0,'Erebus crystal · anorthoclase · (Na,K)AlSi₃O₈',true]
const extended=[erebusHit,...items.feldspar.sites,...fieldHits]
const siteFor=s=>s[3]===true?fieldRows[s[0]]:sites[s[0]]
let polarOnly=false
$('credits').innerHTML=Object.values(registry).map(r=>'<p>'+link(r.url,r.title)+'</p><small>'+esc(r.lookup)+'</small>').join('')
for(const k of ordered)$('mineral').add(new Option(label(k),k))
let typeReports=[]
let key,active,minerals=[],waters=[],visible=[],inspected=null,stack=[],cursor=0
const cached=new WeakMap()
function make(row,type,info){
 if(!cached.has(row))cached.set(row,xyz(row))
 return {row,type,info,vec:cached.get(row)}
}
function choose(k){
 associations.change(k)
 key=k;active=items[k];$('mineral').value=k
 polarOnly=false
 $('feldsparOptions').hidden=k!=='feldspar'
 $('formula').textContent=active.formula+'  ·  '+active.family+(active.group?'  ·  broad label':'')
 $('needs').innerHTML=active.parent?'Transforms from <button class="inlineButton" data-key="'+active.parent+'">'+esc(label(active.parent))+' ↗</button>':esc(active.need.join('  +  '))
 $('chem').hidden=!!active.parent
 $('direct').textContent=active.trapped.length?fmt(active.trapped.length)+' inclusion rows ↗':'No host study here yet'
 $('machow').hidden=!['celestine','strontianite'].includes(k)
 $('direct').disabled=!active.trapped.length
 $('recipes').textContent=active.scenarios.length?active.scenarios.length+' scenarios ↗':'All scenarios ↗'
 $('source').replaceChildren();$('waterSource').replaceChildren()
 const mode=$('ingredient')
 mode.replaceChildren(new Option('All required fields','all'))
 if(active.partial.length)mode.add(new Option('Missing one field · partial','partial'))
 for(const i of active.need)mode.add(new Option('Single field · '+i,i))
 if(active.partial.length)mode.value='partial'
 filters()
}
function subset(id,head,list,source){
 const el=$(id),previous=el.value,count={}
 for(const i of list){const s=source(i);count[s]=(count[s]||0)+1}
 el.replaceChildren(new Option(head+' · '+fmt(list.length),''))
 for(const [s,n] of Object.entries(count).sort((a,b)=>b[1]-a[1]))el.add(new Option(title[s]+' · '+fmt(n),s))
 if(count[previous])el.value=previous
 return el.value?list.filter(v=>source(v)===el.value):list
}
function filters(){
 clearSelection()
 const family=key==='feldspar'&&$('feldsparGroup').value==='family'
 const all=family?extended:active.sites
 const polar=all.filter(s=>siteFor(s)[3]==='Antarctica')
 $('polarReports').hidden=!polar.length
 $('polarReports').textContent=polarOnly?'← Show worldwide occurrences':'Antarctica · '+polar.length+' reports ↗'
 const ids=subset('source','All reports',polarOnly?polar:all,s=>siteFor(s)[4])
 minerals=ids.map(s=>make(siteFor(s),0,s))
 const us=minerals.filter(m=>m.row[3]==='United States').length
 const places=new Set(minerals.map(m=>m.row[0]+','+m.row[1])).size
 $('occTitle').textContent=fmt(ids.length)+' mineral reports'
 $('scope').textContent=fmt(places)+' coordinates · '+fmt(us)+' US reports. '+(active.omitted?fmt(active.omitted)+' MED reports lack positions. ':'')+
 (key.startsWith('native_')?'Element labels may be ambiguous. ':active.group?'Includes broad names or group members. ':key==='HMC'?'Drill samples share positions. ':ids.length<10?'Very limited coverage. ':'')+'Sources can overlap.'
 if(family)$('scope').textContent=fmt(places)+' positions · includes named MED and USGS feldspars plus Erebus. Group map only. Formula, network and fluids retain simulator definitions.'
 if(polarOnly)$('scope').textContent='Antarctica · '+ids.length+' occurrence reports. No mine records in this inventory. Select a dot or cycle through reports.'
 const mode=$('ingredient').value
 const pool=mode==='all'?active.samples:mode==='partial'?active.partial:fluids.flatMap((f,i)=>f[7][mode]>0?[i]:[])
 const matched=subset('waterSource','All waters',pool,i=>fluids[i][6])
 waters=matched.map(s=>make(fluids[s],1,s))
 const restricted=waters.length>0&&waters.every(m=>m.row[6]==='Well')?'Only the Bemidji oil-spill study. ':'';const both=waters.filter(m=>m.row[4]!=null&&m.row[5]!=null).length
 $('waterTitle').textContent=fmt(matched.length)+(mode==='all'?' analogues':mode==='partial'?' partial records':' single-field records')
 $('waterNote').textContent=restricted+(mode==='partial'?'No full match. One field missing. ':!matched.length?'No matching water records. ':mode==='all'?fmt(both)+' with T and pH. ':'Only '+mode+' required. ')+'Independent chemistry, no proof of growth or shared locality.'
 $('visitWater').hidden=!waters.length
 $('summary').textContent=label(key)+' · '+[$('occ').checked?fmt(ids.length)+' reports':'',$('water').checked&&waters.length?fmt(matched.length)+' fluid rows':''].filter(Boolean).join(' + ') || label(key)
 if(!$('occ').checked&&(!$('water').checked||!waters.length))$('summary').textContent=label(key)+' · overlays off or empty'
 mineLayer.refresh()
 associations.summary()
 render()
}
function drawRecords(){
 visible=[]
 mineLayer.draw()
 for(const [list,on,paint] of [[minerals,$('occ').checked,'#ffbe59'],[waters,$('water').checked,'#4ae8fa'],[associations.points(),true,'#85f5bf'],[typeReports,$('typeOn').checked,'#f0a3d4']]){
  if(!on)continue
  const cells=new Set(),size=list.length>4000?3.6:2.7
  const a=Math.max(2.1,Math.min(4.3,2+Math.log2(zoom+1)*.6))+(list.length<100?1.6:0)
  ctx.beginPath()
  for(const rec of list){
   const v=rec.vec
   if(dot(v,Z)<=.005)continue
   const x=x0+R*dot(v,X), y=y0-R*dot(v,Y)
   if(x<0||x>w||y<0||y>h)continue
   rec.x=x;rec.y=y;visible.push(rec)
   const cell=Math.floor(x/size)*100000+Math.floor(y/size)
   if(cells.has(cell))continue
   cells.add(cell)
   if(rec.type===4){ctx.moveTo(x+a*1.3,y);ctx.arc(x,y,a*1.3,0,Math.PI*2);ctx.moveTo(x+a*.53,y);ctx.arc(x,y,a*.53,0,-Math.PI*2,true)}
   else if(rec.type===3){ctx.moveTo(x,y-a*1.3);ctx.lineTo(x+a*1.2,y+a);ctx.lineTo(x-a*1.2,y+a);ctx.closePath()}
   else if(rec.type){ctx.moveTo(x,y-a);ctx.lineTo(x+a,y);ctx.lineTo(x,y+a);ctx.lineTo(x-a,y);ctx.closePath()}
   else{ctx.moveTo(x+a,y);ctx.arc(x,y,a,0,Math.PI*2)}
  }
  ctx.fillStyle=paint;ctx.strokeStyle='#0a18288a';ctx.lineWidth=1;ctx.fill();ctx.stroke()
 }
 if(inspected&&dot(inspected.vec,Z)>0){
  ctx.beginPath();ctx.arc(x0+R*dot(inspected.vec,X),y0-R*dot(inspected.vec,Y),10,0,7)
  ctx.strokeStyle='#132435';ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle='#fffcf0';ctx.lineWidth=2;ctx.stroke()
 }
}
function clearSelection(){inspected=null;stack=[];$('detail').hidden=true;render()}
function pick(e){
 const ds=r=>(r.x-e.clientX)**2+(r.y-e.clientY)**2
 const radius=e.pointerType==='touch'?18:9
 const selected=visible.filter(r=>ds(r)<radius**2).concat(mineLayer.hits(e,radius)).sort((a,b)=>ds(a)-ds(b))
 if(!selected.length)return clearSelection()
 stack=selected;show(0)
}
function center(){orient(...inspected.row.slice(0,2));zoom=Math.max(2,zoom);render()}
function show(n,fly=false){
 cursor=(n+stack.length)%stack.length
 inspected=stack[cursor]
 if(small())fold(true)
 const {row,type,info}=inspected,[lon,lat,name]=row
 if(type===2||type===3||type===4){
  $('record').innerHTML=(type===4?cabinetView.marker(info):type===2?mineLayer.card(row,info):associations.card(info))+'<small>'+fmt(cursor+1)+' / '+fmt(stack.length)+' records in selection</small>'
 }else{
 const src=type?row[6]:row[4],ref=type?row[3]:row[5],r=registry[src]
 let url=r.url,extra='',note='',heading=type?'FLUID ANALOGUE':'MINERAL REPORT'
 if(type){
  const missing=active.need.filter(k=>!Object.hasOwn(row[7],k))
  if(missing.length){heading='PARTIAL CHEMISTRY';note='Missing '+missing.join(', ')}
  const vals=Object.keys(row[7]).sort((a,b)=>Number(active.need.includes(b))-Number(active.need.includes(a)))
  extra='<p>'+esc(row[4]??'—')+' °C  ·  pH '+esc(row[5]??'—')+'</p><div class="detailValues">'+vals.map(k=>'<span class="'+(active.need.includes(k)?'cyan':'')+'">'+esc(fields[src][k])+'</span><span>'+esc(row[7][k])+'</span>').join('')+'</div><small>Highlighted fields are Vugg proxies. Values retain source units. This water is independent of mapped mineral reports.</small>'
 }else{
  if(src==='MED')url='https://www.mindat.org/loc-'+ref+'.html'
  if(src==='MRDS')url='https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+ref
  note=(src==='MRDS'?(info[1]?'Gangue':'Ore')+' · ':'')+info[2]
  if(src==='Case'){
   const c=cases[ref];url=c.source
   extra='<p>'+esc(c.locator)+'</p>'+link('https://www.mindat.org/loc-'+c.mindat_id+'.html','Locality '+c.mindat_id)
  }else if(src==='MED'){
   extra='<small>Mineral occurrence. A locality list alone cannot establish mining.</small>'+link(r.url,'Archived research data')
   if(ref==='155834')extra+='<small>The list also names albite, microcline and sanidine.</small>'
   if(ref==='142692')extra+='<small>Combined historical label. Use Growth sequences → ZKN002 for the North Pulang study.</small>'
  }else if(src==='Paper'){
   url=row[6];heading='MAGMATIC FELDSPAR'
   extra='<small>'+esc(row[7])+'</small>'+link(row[8],'Volcano location')+link('https://en.wikipedia.org/wiki/Erebus_crystal','Erebus crystal')+'<p><button class="inlineButton" data-paper="Erebus">See included grains ↗</button></p>'
  }
 }
 $('record').innerHTML='<h3>'+heading+'</h3><strong>'+esc(name)+'</strong><p>'+esc(type?'':row[3]+' · ')+lat+'°, '+lon+'°</p><em>'+esc(note)+'</em><p>'+esc(title[src])+' · '+esc(ref)+'</p><small>'+esc(r.lookup)+'</small>'+link(url,'Original source')+extra+'<small>'+fmt(cursor+1)+' / '+fmt(stack.length)+' records in selection</small>'
 }
 $('back').hidden=$('forward').hidden=stack.length===1
 $('detail').hidden=false;$('detail').scrollTop=0
 if(fly)center()
 render()
}
function visit(fluid){
 const toggle=$(fluid?'water':'occ')
 if(!toggle.checked){toggle.checked=true;filters()}
 stack=fluid?waters:minerals
 if(stack.length)show(0,true)
}
$('dismiss').onclick=clearSelection;$('back').onclick=()=>show(cursor-1,true);$('forward').onclick=()=>show(cursor+1,true)
$('center').onclick=center;$('visit').onclick=()=>visit(false);$('visitWater').onclick=()=>visit(true)
$('feldsparGroup').onchange=()=>{polarOnly=false;$('source').value='';filters()}
$('polarReports').onclick=()=>{
 polarOnly=!polarOnly;$('source').value='';$('occ').checked=true;filters()
 if(polarOnly&&minerals.length){stack=minerals;zoom=2;show(0,true)}
}
$('erebus').onclick=()=>{
 $('feldsparGroup').value='family';$('source').value='';$('occ').checked=true;polarOnly=true;filters()
 stack=minerals;zoom=4;show(0,true)
}
$('mineral').onchange=e=>{if(!$('occ').checked&&!$('water').checked)$('occ').checked=true;choose(e.target.value)}
for(const id of ['source','occ','water','waterSource','ingredient'])$(id).onchange=()=>{
 if(id==='source')$('occ').checked=true
 if(id==='waterSource'||id==='ingredient')$('water').checked=true
 if(id==='ingredient')$('waterSource').value=''
 filters()
}
const modal=$('coverage')
function display(title,content){
 $('modalTitle').textContent=title;$('modalBody').innerHTML=content
 modal.showModal();modal.scrollTop=0
}
$('closeScope').onclick=()=>modal.close()
document.addEventListener('click',e=>{
 const k=e.target.closest('[data-key]')?.dataset.key
 if(!k)return
 modal.close();$('occ').checked=true;choose(k)
 if(small())fold(true)
 if(active.sites.length<20)visit(false)
})
$('all').onclick=()=>{
 display('184 Vugg minerals','<p>Search by mineral, formula, class, proxy or scenario. All counts are source rows. Coordinates can repeat. Choose a mineral to map it.</p><input type="search" id="find" placeholder="Try Zn, pyrite, porphyry or sulfate" aria-label="Find minerals"><div class="scroll"><table><thead><tr><th>Mineral</th><th>Reports</th><th>Unmapped MED</th><th>Full chemistry</th><th>Host rows</th><th>Required fields</th></tr></thead><tbody id="results"></tbody></table></div>')
 const search=()=>{
  const q=$('find').value.trim().toLowerCase()
  $('results').innerHTML=ordered.filter(k=>[k,label(k),items[k].formula,items[k].family,...items[k].need,...items[k].scenarios].join(' ').toLowerCase().includes(q)).map(k=>{
   const a=items[k];return '<tr><td><button class="inlineButton" data-key="'+k+'">'+esc(label(k))+'</button></td><td>'+fmt(a.sites.length)+'</td><td>'+fmt(a.omitted)+'</td><td>'+(a.parent?'—':fmt(a.samples.length))+'</td><td>'+fmt(a.trapped.length)+'</td><td>'+esc(a.parent?'From '+a.parent:a.need.join(' · '))+'</td></tr>'
  }).join('')||'<tr><td colspan="6">No matching entries</td></tr>'
 }
 $('find').oninput=search;search();$('find').focus()
}
$('recipes').onclick=()=>{
 const list=active.scenarios.length?active.scenarios:Object.keys(scenarios)
 display(label(key)+' · Vugg settings','<p>Simulator inputs at revision da1d0b9e. Values use the model’s scale. Literature references are transcribed from Vugg and may need verification.</p><p>'+esc(active.parent?'Transformation of '+active.parent:'Required inputs · '+Object.entries(active.requires).map(([k,v])=>k+' '+v).join(' · '))+'</p>'+
 (active.changes?'<p class="gold">This ingredient list differs from local revision d68839ba.</p>':'')+
 (active.scenarios.length?'<p>Scenarios listing this target</p>':'<p>No authored target for this entry. Browse all 41 scenarios below.</p>')+
 list.map((id,i)=>{
 const s=scenarios[id],r=s.initial
 return '<details '+(i===0?'open':'')+'><summary>'+esc(id)+'</summary><button class="inlineButton" data-recipe="'+esc(id)+'">Check this broth ↗</button><p>'+esc(s.anchor)+'</p><p>'+esc(r.temperature_C)+' °C · '+esc(r.pressure_kbar)+' kbar</p><p>'+esc(Object.entries(r.fluid).map(([k,v])=>k+' '+v).join(' · '))+'</p><ul>'+s.sources.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul></details>'
 }).join('')+link(registry.Vugg.url,'Pinned source files'))
}
