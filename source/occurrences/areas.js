// Published survey references are independent of the community outline layer.
const areaView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const pages={surveys:'Quarries',fluids:'Fluid inclusions',history:'Growth & gold',matrix:'Solid quartz'}
 const button=(k,title,on=false)=>'<button class="inlineButton" data-as="'+esc(k)+'" aria-pressed="'+on+'">'+esc(title)+'</button>'
 const cite=(f,n,title)=>link(urals.sources[f].url+'#page='+n,title)
 const pick=(id,label,items,sel)=>'<label>'+esc(label)+'<select id="'+id+'">'+items.map(([v,t])=>'<option value="'+esc(v)+'"'+(sel===v?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label>'
 const evidence=r=>'<p class="gold">'+esc(r.position)+'</p><p>'+esc(r.evidence)+'</p><p>'+link(r.url,r.locator)+' '+
   r.also.split(' | ').filter(Boolean).map((u,j)=>link(u,({PN:['UN map'],NF:['2019 report','2022 proposal'],KM:['Place controls']})[r.code][j])).join(' ')+'</p>'
 function card(data,k){
  return evidence(data.areas.sites.find(r=>r.key===k))+'<button class="mineAction" data-area-study="'+k+'">Map controls and other leads ↗</button>'
 }
 function surveys(data,k){
  const {sites,pt,km,airport_m,maqwa_m}=data.areas
  const checks={
    PN:'Seven paired coastal landmarks. The worst held-out miss is '+Math.max(...pt.map(r=>r.held_out_m))+' m. Using the alternative scale bar moves Tautama '+data.areas.refs[0].change_m+' m.',
    KM:'Six village labels anchor the map. Largest residual '+Math.max(...km.map(r=>r.residual_m))+' m. Separate check against the airport reference gives '+airport_m+' m. These are diagnostics, not bounds.',
    KW:'The national 1990 table counts 45 aggregate and 47 natural sand quarries. Five representative areas are shown. The Maqwa area pick is '+(maqwa_m/1000).toFixed(1)+' km from the GeoNames locality. Do not use it to identify a quarry.',
    NF:'The locality point and the two council reports have separate sources. Only the GeoNames control was downloadable for hashing.'}
  $('asBody').innerHTML='<h3>How close to the working?</h3><p>Five quarry references and five broad districts. Six more leads stay off the globe.</p>'+
   pick('asSite','Survey reference',sites.map(r=>[r.key,r.code+' · '+r.name+(r.status?'':' · held')]),k)+'<div id="asEntry"></div>'
  function render(){
   const r=sites.find(t=>t.key===$('asSite').value)
   $('asEntry').innerHTML='<article><b>'+esc(r.area+' · '+r.material)+'</b><small>'+esc((r.status||'Held')+' · '+r.dated)+'</small>'+
     (r.status?button('map/'+r.key,'Show '+r.key+' on Earth ↗'):'')+evidence(r)+
     '<details open><summary>Position check</summary>'+esc(checks[r.code])+
     '<small>Source reference '+esc(r.raw)+'</small></details></article>'
  }
  $('asSite').onchange=render
  render()
 }
 function fluids(){
  const {marks,thermal,gases}=urals
  $('asBody').innerHTML='<h3>Nikolaevskoe · South Urals</h3><p>Quartz preserves gas chemistry. Late calcite cuts quartz grains and contains a less saline population. Does the figure agree with the text?</p>'+
    pick('asHost','Show', [['all','Both hosts'],['Q','Quartz · 73 marks'],['C','Calcite · 24 marks'],['high','Calcite above printed maximum']])+
    '<div id="asPlot"></div><p>Figure 5c · approximate centres. A half symbol spans 0.08 wt% and 2.9 °C. Five calcite centres exceed the stated 227 °C. Two exceed it by more than that half-height. Keep both readings available.</p>'+
    cite('nik',4,'English plot')+' · '+cite('nikru',5,'Russian plot')+
    '<h3>Gas in quartz inclusions</h3><p>Raman · Horiba LabRam HR800 Evolution. Table 1 reports calculated mol% with ± terms. No links to individual plotted marks or dissolved-ion concentrations.</p>'+
    gases.map(r=>'<article><b>'+r.sample+' · sum '+r.total.toFixed(1)+' mol%</b>'+
      Object.entries(r.cells).map(([gas,v])=>'<p>'+gas+' &nbsp; '+v.join(' ± ')+'</p><div class="asTrack"><i style="width:'+v[0]+'%"></i></div>').join('')+'</article>').join('')+
    '<p class="gold">N-7 falls 1.6 points short in all three versions. Last-place rounding alone allows 0.15. No missing component assigned. These versions report the same study.</p>'+
    cite('nik',5,'Table 1')+' · '+cite('nikru',5,'Russian')+' · '+cite('nikpre',14,'Preprint')+
    '<h3>Heating and freezing</h3><p>Linkam stage. Homogenization to liquid, salinity from final melting. Eutectics suggest salt families. No concentrations for individual salts.</p>'+
    thermal.map(r=>'<article><b>'+r.host+' · '+r.size+'</b><p>'+r.salt.join('–')+' wt% NaCl eq. · peak '+r.mode.join('–')+'<br>'+r.th.join('–')+' °C · peak '+r.peak.join('–')+'</p>'+
     r.eutectic.map(([lo,hi,n,t])=>'<small>'+lo+' to '+hi+' °C · n = '+n+' · interpreted as '+t+'</small>').join('')+'</article>').join('')+
    '<p>Primary and pseudosecondary quartz groups are pooled. Separate counts for eutectics and plot marks cannot be added.</p>'+cite('nik',3,'Methods and host descriptions')
  const x=a=>36+(a-4)*43,y=t=>15+(300-t)*1.15
  function render(){
   const host=$('asHost').value
   const shown=marks.filter(r=>host==='all'||r.id.startsWith(host)||(host==='high'&&r.id.startsWith('C')&&r.en.th>227))
   const line=(v,t)=>'<path d="M36 '+y(v)+'H294" stroke="#c6e8f3" opacity=".25"/><text x="2" y="'+(y(v)+4)+'">'+t+'</text>'
   $('asPlot').innerHTML='<svg viewBox="0 0 314 229" role="img" aria-label="Salinity against homogenization temperature" style="width:100%;display:block;font-size:11px;fill:currentColor"><text x="3" y="10">°C</text>'+
    [150,200,250,300].map(v=>line(v,v)).join('')+'<path d="M36 '+y(227)+'H294" stroke="#ffc274" stroke-dasharray="3 4"/>'+
    [4,5,6,7,8,9,10].map(v=>'<text x="'+x(v)+'" y="204" text-anchor="middle">'+v+'</text>').join('')+
    '<text x="165" y="223" text-anchor="middle">wt% NaCl equivalent</text>'+
    shown.map(({id,en:a})=>'<circle cx="'+x(a.salt)+'" cy="'+y(a.th)+'" r="3.8" opacity=".77" fill="'+(id[0]==='Q'?'#7bdfda':'#ffc274')+'" data-mark="'+id+'"><title>'+id+'</title></circle>').join('')+
    '<circle id="asCursor" fill="none" stroke="white" r="7" pointer-events="none"/></svg><small><span style="color:#7bdfda">● Quartz</span> · <span style="color:#ffc274">● Calcite · dashed 227 °C</span></small>'+
    pick('asMark','Inspect a figure mark',shown.map(r=>[r.id,r.id+' · '+r.en.salt.toFixed(1)+' wt% · '+Math.round(r.en.th)+' °C']))+'<small id="asRead"></small>'
   const m=$('asMark')
   function inspect(){
    const r=shown.find(t=>t.id===m.value)
    $('asCursor').setAttribute('cx',x(r.en.salt))
    $('asCursor').setAttribute('cy',y(r.en.th))
    $('asRead').textContent='Reconstructed '+r.id+' · PDF paths (zero-based) EN '+r.en.paths.join('/')+', RU '+r.ru.paths.join('/')+'. No published sample ID.'
   }
   m.onchange=inspect
   $('asPlot').onclick=e=>{if(e.target.dataset.mark){m.value=e.target.dataset.mark;inspect()}}
   inspect()
  }
  $('asHost').onchange=render
  render()
 }
 function history(){
  $('asBody').innerHTML='<h3>South Urals · one deposit</h3><p>Read the textures before applying the chemistry. Only one contact here ties two mineral generations directly.</p>'+
   urals.growth.map(([n,t,why],i)=>'<article><b>'+(i+1)+' · '+esc(t)+'</b><p>'+esc(why)+'</p>'+cite('nik',n,'Znamenskii et al. · p. '+(827+n))+'</article>').join('')+
   '<h3>Transbaikalia · another Nikolaevskoe</h3><p>Chubarov (1971) places Nikolaevskaya-2 on the eastern flank of the Lyubavinskoe field. Width varies from 0.05 to 4 m. Three gold shoots plunge gently west across swells in the vein.</p>'+
   '<p>The author links enrichment to fractures within quartz and abrupt thickness changes. Figure 1 gives relative grade classes. No assay values inferred, no link to the Urals fluid table or to Bukuka pit 18.</p>'+
   cite('nik71',1,'Location · p. 228')+' · '+cite('nik71',2,'Grade plan · p. 229')+' · '+cite('nik71',3,'Interpretation · pp. 230–231')
 }
 function matrix(){
  const m=urals.matrix_ppm
  $('asBody').innerHTML='<h3>What did the quartz contain?</h3><p>Table 2 reports trace elements in solid quartz, in ppm. Sample prefixes recur in the gas table. There is no inclusion-by-inclusion match. Less-than signs, printed zero and decimal commas are retained.</p>'+
   pick('asCol','Table column',Object.keys(m).map(k=>[k,k]))+'<div id="asValues"></div>'+cite('nik',5,'Table 2 · p. 832')
  function render(){
   $('asValues').innerHTML='<table style="width:100%;text-align:left"><thead><tr><th>Element</th><th>Quartz · ppm</th></tr></thead><tbody>'+
     Object.entries(m[$('asCol').value]).map(([el,v])=>'<tr><td>'+esc(el)+'</td><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
  }
  $('asCol').onchange=render
  render()
 }
 function open(data,k,jump,back){
  const main=Object.hasOwn(pages,k)?k:'surveys'
  display('Survey maps and fluid evidence','<style>#asBook{overflow-wrap:anywhere}#asBook article{border-top:1px solid #8dcabc52;padding:10px 0;margin-top:10px}#asBook small,#asBook select{display:block;margin:6px 0}#asBook select{padding:6px;width:100%}#asBook summary,#asBook [data-mark]{cursor:pointer}#asBook nav{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}#asBook button[aria-pressed=true]{color:#ffd888;border-color:#ffd888}#asBook .asTrack{height:5px;background:#86b6bb2a}#asBook i{display:block;height:100%;background:#7bdfda}</style><section id="asBook">'+
    button('back','← Mine directory')+'<nav>'+Object.entries(pages).map(([id,t])=>button(id,t,id===main)).join('')+'</nav><div id="asBody"></div><p>'+
    link(repo+'Area-surveys.csv','Survey ledger')+' · '+link(repo+'Urals.json','Urals data')+' · '+link(repo+'Areas.md','Methods and sources')+'</p></section>')
  if(main==='surveys')surveys(data,k)
  if(main==='fluids')fluids()
  if(main==='history')history()
  if(main==='matrix')matrix()
  $('asBook').onclick=e=>{
   const to=e.target.closest('[data-as]')?.dataset.as
   if(!to)return
   if(to==='back')return back()
   if(to.startsWith('map/'))return jump(to.slice(4))
   open(data,to,jump,back)
  }
 }
 return {open,card}
})()
