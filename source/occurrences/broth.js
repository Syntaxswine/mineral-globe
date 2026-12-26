// Study assignments and row IDs are generated from the same pinned catalog as the inclusion browser.
const reviewBroths=(()=>{
 const {recipes,units,revision}=supplement.broth
 const priorities=['naica_geothermal','grimsel_alpine_cleft','reactivated_fluorite_vein','deccan_zeolite','supergene_oxidation']
 const names=['Naica · Mexico','Grimsel · Switzerland','North Pennines · England','Deccan · India','Tsumeb · Namibia']
 const fieldName=k=>({T_C:'Temperature',pressure_kbar:'Pressure',salinity:'Salinity'}[k]||k)
 const short=n=>Number(n.toPrecision(4))
 const model=r=>String(r.model)+({T_C:' °C',pressure_kbar:' kbar',salinity:' ‰'}[r.field]||'')
 const finding=s=>({'Ratio outside':'Ratio outside sample range','Ratio inside':'Ratio within sample range','Measured label':'Element measured','Consistent':'Within reported range','Excluded':'Excluded','Other sites':'Other studies only'}[s]||s)
 const level=s=>s==='Consistent'||s==='Opening supported'?'good':s==='Unit conflict'||s==='Ratio outside'||s==='Outside range'||s==='Review zero'?'warning':s==='Measured label'||s==='Ratio inside'?'measured':s==='Mine water'||s==='Indirect'?'indirect':'neutral'
 const audit='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-broth-'
 const back=(text,run)=>{
  const b=document.createElement('button')
  b.className='inlineButton netBack';b.textContent='← '+text
  b.onclick=run;$('modalBody').prepend(b)
 }
 function compare(r,initial){
  if(!r.ratios.length)return ''
  const values=r.ratios.map(t=>t[1]),lo=Math.min(...values),hi=Math.max(...values)
  const n=r.model/initial.fluid[r.denominator],max=Math.max(n,hi)*1.04
  const pos=x=>100*x/max+'%'
  return '<div class="ratio"><strong>'+esc(r.field+'/'+r.denominator)+' · mass ratio</strong><div class="netActions"><span class="gold">◆ Model '+short(n)+'</span><span>● Reported '+short(lo)+' – '+short(hi)+'</span></div>'+
    '<div class="ratioTrack" aria-hidden="true">'+values.map(x=>'<i style="left:'+pos(x)+'"></i>').join('')+'<b style="left:'+pos(n)+'"></b></div>'+
    '<small>'+values.length+' paired rows · linear scale from zero. Each ratio uses one host analysis with both fields. The sample range is descriptive. '+link(audit+'ratios.csv','Check the arithmetic')+'</small></div>'
 }
 function open(id='naica_geothermal',field='',filter=''){
  const current=recipes[id],s=scenarios[id],all=current.rows
  const priority=r=>({'Consistent':0,'Ratio outside':1,'Ratio inside':2,'Measured label':3,'Indirect':4,'Mine water':5,'Excluded':6,'Other sites':7,'Unknown':8,'Control':9}[r.status]??0)
  const list=[...all].sort((a,b)=>priority(a)-priority(b))
  const scoped=all.filter(r=>r.hits.length).length
  const sal=salinityAudit.rows.find(v=>v.id===id)
  const route={deccan_zeolite:'Savda',grimsel_alpine_cleft:'A'}[id]
  display('Precursor broths','<div id="netView"><div id="brothView">'+
   '<div class="reviewTop"><select id="recipeChoice" aria-label="Vugg scenario"></select><select id="recipeFilter" aria-label="Filter findings"></select></div>'+
   '<div class="netActions"><strong>'+esc(current.scope)+'</strong><span>'+scoped+' of '+all.length+' fields with local or regional inclusion data</span></div>'+
   '<div class="netActions"><button id="saltOpen" class="inlineButton">Salinity units · all 41 scenarios ↗</button><span>'+(!sal.explicit?'Inherited · ':'')+sal.baseline.ppt+'‰ → '+sal.baseline.wt+' wt% · '+esc(sal.finding)+'</span></div>'+
   (id==='reactivated_fluorite_vein'?'<p>New regional evidence supplements this archived audit. Compare eight fluorite analyses before reading the older field classifications.</p><button class="cleftOpen" id="pnBroth">North Pennines · compare metals to K ↗</button>':'')+
   (id==='grimsel_alpine_cleft'?'<button class="cleftOpen" id="grimselOpen">Compare the three clefts · chemistry, pressure and salinity →</button>':'')+
   '<details><summary>Model anchor · '+esc(id)+'</summary><p>'+esc(s.anchor)+'</p><small>Target hosts · '+esc(s.expects_species?.map(label).join(', ')||'None specified')+'</small></details>'+
   '<div class="recipeLayout"><section id="recipeList" aria-label="Initial fields"></section><section id="recipeDetail" aria-live="polite"></section></div>'+
   '<div class="netActions">'+(route?'<button class="inlineButton" id="brothPath">Step through the sequence ↗</button>':'')+
   current.mines.map(([code,name])=>'<button class="inlineButton" data-mine-ref="'+esc(code)+'">'+esc(name+' · '+code)+' ↗</button>').join('')+
   link(registry.Vugg.url,'Vugg '+revision.slice(0,8))+' '+link(audit+'audit.csv','All 41 audits')+'</div>'+
   '<small>Initial model values only. A matching name or ratio does not establish a dose or growth fluid. Unknown fields include zero settings. Mine references are for orientation only.</small></div></div>')
  const choice=$('recipeChoice'),select=$('recipeFilter'),buttons=$('recipeList'),detail=$('recipeDetail')
  for(const k of [...priorities,...Object.keys(recipes).filter(k=>!priorities.includes(k)).sort()]){
   choice.add(new Option(names[priorities.indexOf(k)]||label(k),k))
  }
  choice.value=id
  choice.onchange=()=>open(choice.value)
  select.add(new Option('All settings · '+all.length,''))
  for(const flag of new Set(list.map(v=>v.status)))select.add(new Option(finding(flag)+' · '+all.filter(r=>r.status===flag).length,flag))
  select.value=filter
  select.onchange=()=>open(id,'',select.value)
  const shown=list.filter(r=>!filter||r.status===filter)
  buttons.innerHTML=shown.map(r=>'<button data-field="'+esc(r.field)+'"><strong>'+esc(fieldName(r.field))+'</strong><span>'+esc(model(r))+'</span><small class="'+level(r.status)+'">'+esc(finding(r.status))+'</small></button>').join('')
  function render(r){
   field=r.field
   const restore=()=>open(id,field,filter)
   let selected
   for(const b of buttons.children){
    b.setAttribute('aria-pressed',String(b.dataset.field===field))
    if(b.dataset.field===field)selected=b
   }
   if(selected.offsetTop<buttons.scrollTop||selected.offsetTop+selected.offsetHeight>buttons.scrollTop+buttons.clientHeight)buttons.scrollTop=selected.offsetTop-15
   const matches=r.hits.length?r.hits:r.example?[r.example]:[]
   const sourceKey=r.hits.length?trapped[r.hits[0][0]][1]:current.source
   const src=registry[sourceKey]
   const row=([i,v,u,role])=>{
    const [k,source,locator,sample,timing]=trapped[i]
    const ratio=r.ratios.find(a=>a[0]===i)
    return '<button data-trace="'+i+'"><strong>'+esc(v+' '+(String(v).includes('°')||String(v).includes('mass %')?'':u))+'</strong> · '+esc(label(k))+(ratio?' · '+esc(field+'/'+r.denominator)+' '+short(ratio[1]):'')+
     '<small>'+esc([registry[source].place,sample,timing,source,locator].join(' · '))+' ↗</small></button>'
   }
   detail.innerHTML='<div class="netActions"><strong>'+esc(fieldName(field))+' · '+esc(model(r))+'</strong><span class="'+level(r.status)+'">'+esc(finding(r.status))+'</span></div>'+
    '<p>'+esc(r.ratios.length?r.note.replace('Label presence only. ',''):r.note)+'</p>'+
    (r.converted!==''?'<small>Vugg water activity uses '+esc(r.model)+' ‰ ÷ 10 = '+esc(r.converted)+' wt% NaCl equivalent. Scenario notes can use different conventions. '+link(units,'Conversion code')+'</small>':'')+
    compare(r,s.initial)+
    (r.water.length?'<div class="waterSamples">'+r.water.map(([sample,v,u])=>'<div>'+esc(sample.split('-').join(' m · '))+'<strong>'+esc(v+' '+u)+'</strong></div>').join('')+'</div><small>Table DR4 · p. 11</small>':'')+
    (src&&r.status!=='Other sites'&&r.status!=='Unknown'?'<div class="netActions">'+link(src.url,sourceKey)+(src.download?link(src.download,'Original tables'):'')+'</div>':'')+
    (matches.length?'<div class="netActions">'+(r.hits.length?matches.length+' linked '+(matches.length===1?'row':'rows'):'One example from '+fmt(r.context)+' other readings')+' · select to inspect</div><div class="brothSamples">'+matches.map(row).join('')+'</div>':'')+
    (r.hits.length&&r.context?'<small>'+fmt(r.context)+' analogues outside this study omitted.</small>':'')
   detail.scrollTop=0
   for(const b of detail.querySelectorAll('[data-trace]'))b.onclick=()=>{
    const [host,source,locator]=trapped[Number(b.dataset.trace)]
    openStudies(host,source,new Set([locator]));back('Precursor broths',restore)
   }
  }
  for(const [i,b] of Array.from(buttons.children).entries())b.onclick=()=>render(shown[i])
  render(shown.find(r=>r.field===field)||shown[0])
  for(const b of document.querySelectorAll('[data-mine-ref]'))b.onclick=()=>mineLayer.jump(b.dataset.mineRef)
  $('saltOpen').onclick=()=>showSalinity(id,()=>open(id,field,filter))
  if($('pnBroth'))$('pnBroth').onclick=()=>mineLayer.openRegisters('pennines/18')
  if($('grimselOpen'))$('grimselOpen').onclick=()=>grimselView(['T_C','pressure_kbar'].includes(field)?'path':field==='salinity'?'salt':'ratio','all','Z1',()=>open(id,field,filter))
  if(route)$('brothPath').onclick=()=>walk(route,0,()=>open(id,field,filter))
 }
 // Hand-reviewed partial sequences. An edge can be visited from both ends.
 // The order is independent of the claim listing and never inferred from co-occurrence.
 const tracks={
  Savda:['Savda · India','General cavity sequence, §4.2.7. Individual cavities vary. Hosts in the same step have no assigned internal order.',[
   ['Early calcite I',[1,3]],['First heulandite and stilbite',[1,2,3,4]],['Chalcedony overgrowth',[2,4,5]],['Calcite II',[5,6,8]],['Second heulandite and stilbite',[6,7,8,9]],['Late calcite III and powellite',[7,9,10]],['Terminal apophyllite',[11,12]]]],
  Koka:['Koka · Eritrea','Two vein stages. The published fluid extracts pool inclusions.',[['Gold-bearing quartz and sulfides',[1,2,3,4,5]],['Milky quartz with minor sulfides',[6,7,8,9,10]]]],
  Taymet:['Taymet · Russia','One replacement texture. The tentative malachite interpretation is separate.',[['Cuprite',[7]],['Replacement by chrysocolla',[7]]]],
  Gerstenegg:['Gerstenegg · Switzerland','Table 3.1 summarizes the fissure. The quartz trails have a separate relative order. Pink fluorite overgrows quartz.',[['Quartz and adularia',[1,6]],['Calcite',[6,7]],['Fluorite',[7,1]]]],
  Zingg25:['Zinggenstock · Switzerland','Fluid populations in Table 5 order. Associated minerals share a row. The paper assigns no deformation event to Z2a in this table.',[['Z1 · D1',[1,2,3]],['Z2a',[4,5]],['Z2b · D2',[6,7,8]],['Z3a · D3',[9,10]],['Z3b1 · D3',[11,12]],['Z3b2 · D3',[13,14]]]]
 }
 for(const [letter,chip] of Object.entries({A:'KM-GE-6 core',B:'KM-GE-6 rim',C:'KM-GE-11 west',D:'KM-GE 20.1 centre'})){
  tracks[letter]=['Grimsel · '+chip,'Quartz inclusion trails from older to younger within this series only. B occurs on both menus. No correlation to fluorite growth.',Array.from({length:letter==='D'?6:3},(_,i)=>[letter+(i+1),[]])]
 }
 async function walk(track='Savda',step=0,restore=null){
  const [name,note,steps]=tracks[track], [title,edges]=steps[step]
  const repeat=()=>walk(track,step,restore),go=(i)=>walk(track,i,restore)
  const observations=edges.length?await associations.claims(track,edges):[]
  const trail=edges.length?[]:trapped.map((row,i)=>[row,i]).filter(([r])=>r[1]==='Gerstenegg'&&r[2].endsWith(' · '+title))
  display('Growth sequences','<div id="netView"><div id="walk">'+
    '<div class="netActions"><button id="walkBack" class="inlineButton">← '+(restore?'Return':'All observations')+'</button><span>Step '+(step+1)+' of '+steps.length+'</span></div>'+
    '<select id="track" aria-label="Reviewed sequence"></select><p>'+esc(note)+'</p>'+
    (['A','B','C','D','Gerstenegg','Zingg25'].includes(track)?'<button id="walkClefts" class="inlineButton">Compare Grimsel samples ↗</button>':'')+
    '<div class="stepRail">'+steps.map(([t],i)=>'<button data-step="'+i+'" aria-pressed="'+(step===i)+'">'+(i+1)+' · '+esc(t)+'</button>').join('')+'</div>'+
    '<div class="netActions"><button id="earlier" '+(step?'':'disabled')+'>← Earlier</button><strong>'+esc(title)+'</strong><button id="later" '+(step+1<steps.length?'':'disabled')+'>Later →</button></div>'+
    '<div id="walkDetail">'+observations.map(e=>'<article><strong>'+esc(label(e.a)+(e.order==='unordered'?' + ':' → ')+label(e.b))+'</strong> · '+esc(e.kind)+'<p>'+esc(e.context)+'</p>'+
       '<div class="netActions">'+link(e.url,e.pin)+'<button class="inlineButton" data-open-edge="'+esc(e.id)+'">Inspect '+esc(e.id)+(e.chemistry?' · host rows '+e.chemistry.length:'')+' ↗</button></div></article>').join('')+
    trail.map(([[k,source,locator,sample],i])=>'<article><strong>'+esc(sample)+'</strong><p>'+esc(catalog.analytes[i].filter(c=>c[3]==='reported').map(c=>c[0]+' '+c[2]).join(' · '))+' ppm</p><div class="netActions">'+link(registry[source].download,locator)+'<button class="inlineButton" data-trail="'+i+'">All fields and flags ↗</button></div></article>').join('')+'</div></div></div>')
  for(const [id,[t]] of Object.entries(tracks))$('track').add(new Option(t,id))
  $('track').value=track;$('track').onchange=()=>walk($('track').value,0,restore)
  if($('walkClefts'))$('walkClefts').onclick=()=>grimselView(track==='Zingg25'?'path':'ratio',({A:'core',B:'rim',C:'west'})[track]||'all',track==='Zingg25'?title.split(' ')[0]:'Z1',repeat)
  $('walkBack').onclick=restore||(()=>associations.inspectClaim())
  $('earlier').onclick=()=>go(step-1);$('later').onclick=()=>go(step+1)
  for(const b of document.querySelectorAll('[data-step]'))b.onclick=()=>go(Number(b.dataset.step))
  for(const b of document.querySelectorAll('[data-open-edge]'))b.onclick=async()=>{await associations.inspectClaim(b.dataset.openEdge);back('Sequence',repeat)}
  for(const b of document.querySelectorAll('[data-trail]'))b.onclick=()=>{openStudies('quartz','Gerstenegg',new Set([trapped[b.dataset.trail][2]]));back('Sequence',repeat)}
 }
 function machow(mode='held'){
  const study=registry.Machow25
  display('Machów · Poland','<div id="netView"><div class="netActions"><strong>Former sulfur mine · closed 1992</strong><button id="locateMachow" class="inlineButton">View mine ↗</button></div>'+
   '<p>Tables 1 and 2 name celestine. Figure 13 shows strontianite intergrowths in MG-6, MG-7 and MG-8. Those 20 measurements remain unassigned to either host. The authors describe the strontianite as older.</p>'+
   '<div class="netActions">'+link(study.download+'#page=7','Table 1 · p. 7')+link(study.download+'#page=9','Fig. 13 and Table 2 · p. 9')+
   '<button class="inlineButton" data-paper="Machow">Growth evidence ↗</button>'+link(study.url,'Parafiniuk et al. (2025)')+'</div>'+
   '<select id="machowFilter" aria-label="Machów sample selection"><option value="held">Intergrowths held for review · 20</option><option value="celestine">Celestine · 60</option><option value="gas">With gas determinations · 20</option><option value="all">All 80 inclusions</option></select>'+
   '<div class="scroll"><table><thead><tr><th>Sample / no.</th><th>Salt wt% eq.</th><th>NaCl %</th><th>CaCl₂ %</th><th>CH₄ vol%</th><th>N₂ vol%*</th><th>Decision</th></tr></thead><tbody id="machowList"></tbody></table></div>'+
   '<small>Salt concentrations are NaCl equivalents. Both chloride percentages are fractions of modeled salt. MG-9 no. 5 sums to 110% and is excluded from salt comparisons. *Residual gas assumed to be N₂. Dashes mean no gas value published.</small></div>')
  const filter=$('machowFilter')
  filter.value=mode
  function render(){
   mode=filter.value
   $('machowList').innerHTML=supplement.machow.filter(r=>mode==='all'||(mode==='gas'?r.gas_locator:r.host_decision===mode)).map(r=>{
    const name=esc(r.sample+' / '+r.inclusion)
    const held=r.host_decision==='held',flagged=r.fraction_status==='check column sum'
    return '<tr><td>'+(held?name:'<button class="inlineButton" data-mg="'+esc(r.locator)+'">'+name+' ↗</button>')+'</td>'+
     [r.salt_wt_pct_NaCl_eq,r.NaCl_pct_of_salt,r.CaCl2_pct_of_salt,r.CH4_vol_pct,r.assumed_N2_vol_pct].map(v=>'<td>'+esc(v||'—')+'</td>').join('')+
     '<td class="'+(held||flagged?'gold':'')+'">'+(flagged?'Check sum':held?'Held':'Celestine')+'</td></tr>'
   }).join('')
   for(const b of $('machowList').querySelectorAll('[data-mg]'))b.onclick=()=>{
    openStudies('celestine','Machow25',new Set([b.dataset.mg]));back('Machów samples',()=>machow(mode))
   }
  }
  filter.onchange=render;render()
  $('locateMachow').onclick=()=>mineLayer.jump('PL-Machow')
 }
 $('brothReview').onclick=()=>open()
 document.addEventListener('click',e=>{
  if(e.target.closest('[data-machow]'))return machow()
  const id=e.target.closest('button')?.dataset.recipe
  if(id)open(id)
 })
 return {open,walk}
})()
