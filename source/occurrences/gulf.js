// Area references, concession text and fluid populations stay independently navigable.
const gulfView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const csv=(...keys)=>'<small>'+keys.map(k=>link(repo+'Vugg-Gulf-'+k+'.csv',k+' CSV')).join(' · ')+'</small>'
 const btn=(k,t,on=false)=>'<button class="inlineButton" data-gulf="'+esc(k)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(t)+'</button>'
 const card=k=>btn(k,'Inspect the field evidence ↗')
 const ref=r=>link(r.url,'PDF '+r.page+' ↗')
 const pages={island:'São Tomé',bioko:'Bioko',fluids:'Trapped fluids',textures:'Mineral history'}
 const css=`<style>
 #gulfPanel{font-size:14px;line-height:1.45;overflow-wrap:anywhere}
 #gulfPanel nav,#gulfPanel .gfRow{display:flex;flex-wrap:wrap;gap:0 15px;margin:5px 0}
 #gulfPanel .inlineButton{padding:7px 0;text-align:left}
 #gulfPanel h3{font-size:18px;letter-spacing:0;color:#f8e0b7;text-transform:none;margin:12px 0 6px}
 #gulfPanel [aria-pressed=true],#gulfPanel strong,#gulfPanel summary{color:#ffd393}
 #gulfPanel summary{cursor:pointer;padding:7px 0}
 #gulfPanel small{display:block;color:#bbced6;margin:4px 0 9px;font-size:12px}
 #gulfPanel a{color:#9ae0d4}
 #gulfPanel p{margin:5px 0 9px}
 #gulfPanel article{padding:8px 0 3px;border-top:1px solid #3a515b}
 #gulfPanel svg{stroke:none;display:block;width:100%;height:auto;max-width:512px;margin:9px auto;background:#091921;border-radius:9px}
 #gulfPanel svg text{font:11px system-ui;fill:#d3e1e7;stroke:none;letter-spacing:0}
 #gulfPanel .gfVal{color:#99dfce;font-variant-numeric:tabular-nums}
 #gulfPanel input{width:100%;box-sizing:border-box;padding:9px;background:#10202b;color:#f1f6f7;border:1px solid #47616c;border-radius:6px}
 #gulfPanel .gfNote{border-left:2px solid #65a396;padding:0 11px;margin:9px 0}
 </style>`
 const notes=(d,area)=>d.evidence.filter(r=>r.area===area).map(r=>'<article><strong>'+esc(r.locator)+'</strong> · '+ref(r)+
  '<p>'+esc(r.claim)+'</p><small>'+esc(r.caution)+'</small></article>').join('')
 const detail=(label,body)=>'<details><summary>'+esc(label)+'</summary>'+body+'</details>'
 function selection(d,st,k){
  const all=d.markers.filter(r=>r.site.startsWith(st?'INEA':'BKO'))
  const code=all.find(r=>r.site===k)?.site||(st?'INEA-2':'BKO-2')
  const picks=all.filter(r=>r.site===code)
  const menu='<div class="gfRow">'+[...new Map(all.map(r=>[r.site,btn(r.site,r.name,r.site===code)])).values()].join('')+'</div>'
  const text='<h3>'+esc(picks[0].name)+' · '+esc(picks[0].material||'material unknown')+'</h3>'+
   picks.map((r,i)=>'<article><strong>'+esc(r.locator)+'</strong> · '+ref(r)+'<p>'+esc(r.scope)+'</p>'+
    '<span class="gfVal">'+r.lat+'° N · '+r.lon+'° E</span><div class="gfRow">'+btn('point/'+code+'/'+(i+1),'Show on globe ↗')+
    (r.nearest_osm?btn('point/'+r.nearest_osm,'Compare outline · '+r.offset_m+' m ↗'):'')+'</div></article>').join('')+
    '<small>Distances to the nearest eligible community label point within 750 m. Proximity alone cannot establish identity. © '+link('https://www.openstreetmap.org/copyright','OpenStreetMap contributors')+' · ODbL.</small>'
  return {all,code,menu,text}
 }
 function island(d,k){
  const {all,code,menu,text}=selection(d,true,k)
  const xy=r=>[Math.round(53+r.x*.126),Math.round(4+r.y*.126)]
  const graph='<svg viewBox="0 0 340 220" role="img" aria-label="North-up survey symbols relative to the 24 map controls. Two JAA markers are adjacent.">'+
    '<text x="15" y="22">N ↑</text><path d="M266 187v5h45v-5" stroke="#c8dad9" fill="none"/><text x="271" y="207">5 km</text>'+
    d.controls.filter(r=>r.choice==='fit').map(r=>'<circle cx="'+xy(r)[0]+'" cy="'+xy(r)[1]+'" r="1.7" fill="#516b77"/>').join('')+
    all.map((r,i)=>{
     const [x,y]=xy(r),[a,b]=[[80,20],[182,63],[0,0],[227,114],[224,157],[200,200],[64,163]][i]
     const color=r.site===code?'#ffd088':'#7dd4c3'
     return (a?'<path d="M'+x+' '+y+' L'+(i===6?a+73:a-5)+' '+(b-4)+'" stroke="'+color+'" opacity=".6"/><text x="'+a+'" y="'+b+'">'+esc(i===1?'JAA × 2':r.name.replace('Pedreira ',''))+'</text>':'')+
      '<circle cx="'+x+'" cy="'+y+'" r="3" fill="'+color+'"/>'+(r.site===code?'<circle cx="'+x+'" cy="'+y+'" r="7" fill="none" stroke="'+color+'"/>':'')
    }).join('')+'</svg>'
  return '<h3>Seven symbols, six labels</h3><p>Two symbols sit under JAA on the INEA map. Table 26 gives one row at 1 km. The unnamed basalt quarry P-1 is 5 km away in the text. Which face supplied the stone remains open.</p>'+
   graph+'<small>São Tomé · Figure 51 · approximate positions. Grey dots mark map controls. Allow hundreds of metres.</small>'+menu+text+
   detail('How the map was positioned','<p>24 of 28 candidate landmarks fit the map. The largest error when refitting without one accepted landmark is 165 m. A quarry face may lie farther from its marker.</p>'+
   '<small>'+link('https://www.geonames.org/','GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · selected and transformed.</small>'+
   d.controls.map(r=>'<div>'+link(r.reference,r.name)+' · '+(r.choice==='fit'?r.refit_m+' m omitted':esc(r.choice)+' · '+r.residual_m+' m')+'</div>').join(''))+
   '<h3>Survey and later records</h3><p>The 2022 assessment lists six quarries. No authenticated symbol ties SAMULIN to the northwest site. Príncipe has quarry visits without a named location here.</p>'+
   notes(d,'São Tomé')+csv('markers','controls','evidence')
 }
 function bioko(d,k){
  const {menu,text}=selection(d,false,k)
  return '<h3>Which Baney?</h3><p>Three concessions use Baney in 2010. The later field study gives three sectors, with no concession number. The sectors span a 2.32 ha triangle and the study reports 79 ha. The boundary remains unknown.</p>'+
   menu+text+detail('Inspect 13 field positions',d.stations.map(s=>'<article><strong>'+esc(s.station)+'</strong> · '+ref(s)+
    '<p>'+esc(s.locality+' · '+s.material)+'</p><small>'+esc(s.north+' N · '+s.east+' E · '+s.locator)+'</small></article>').join(''))+
   '<h3>Concessions on Bioko · 2010</h3><p>MMIE via Costafreda et al., Table 1 · '+ref(d.concessions[0])+'. A partial list. Numbers 2 and 4 each split day and night. No mainland coverage here.</p>'+
   '<input id="gulfSearch" type="search" aria-label="Search concession register" placeholder="Operator, number or quarry">'+
   '<small id="gulfCount" aria-live="polite"></small><div id="gulfResults"></div><h3>Locations and open questions</h3>'+notes(d,'Bioko')+csv('concessions','stations','markers','evidence')
 }

 function fluids(d,k){
  const slide=k.startsWith('slide/')?k.slice(6):''
  const rows=d.thermal.filter(r=>!slide||r.slide===slide)
  const graph='<svg viewBox="0 0 340 210" role="img" aria-label="Melting and homogenization temperatures in Celsius, selected inclusion rows">'+
   '<text x="7" y="15">Th °C</text><text x="64" y="15" style="fill:#ffd393">● Barombi-Mbo</text><text x="178" y="15" style="fill:#80dece">● Nyos</text>'+
   [-40,-20,0,20].map(t=>'<g transform="translate(36 '+(82-1.7*t)+')"><text x="-6" y="4" text-anchor="end">'+t+'</text><path d="M0 0h289" stroke="#354953"/></g>').join('')+
   [-63,-61,-59,-57].map(t=>'<g transform="translate('+(50+40*(t+63))+' 178)"><text text-anchor="middle">'+t+'</text><path d="M0 -12v-135" stroke="#253e4a"/></g>').join('')+
   rows.map(r=>'<circle r="3" opacity=".76" cx="'+(50+40*(+r.Tm_CO2_C+63))+'" cy="'+(82-1.7*r.Th_CO2_C)+'" fill="'+(r.table===12?'#ffd393':'#80dece')+'"><title>'+esc(r.locator)+'</title></circle>').join('')+
   '<text x="153" y="201">Tm °C</text></svg>'
  return '<h3>What was trapped in mantle crystals?</h3><p>Tene Djoukam (2020) · Cameroon. CO₂ appears in all four illustrated Raman spectra. The thesis reports eleven spectra in total. The panels have no individual link to the temperature table.</p>'+
   d.raman.map(r=>'<article><strong>'+esc(r.locator+' · '+r.place+' · '+r.host)+'</strong> · '+ref(r)+
   '<p class="gfVal">CO₂ · '+r.CO2_low_cm1+' and '+r.CO2_high_cm1+' cm⁻¹'+(r.other_cm1?' · Other labels '+esc(r.other_cm1.split(' ').join(' and '))+' cm⁻¹':'')+'</p><small>'+esc(r.interpretation)+'</small></article>').join('')+
   '<h3>97 thermal readings · Tables 12–13</h3><p>Compare CO₂ melting (Tm) and homogenization (Th). Seven printed Th values exceed 31 °C. Densities are calculated. Pure CO₂ is a modelling assumption.</p>'+
   '<div class="gfRow">'+['',...new Set(d.thermal.map(r=>r.slide))].map(s=>btn('slide/'+s,s||'All slides',s===slide)).join('')+'</div>'+
   '<div id="gfPlot" tabindex="-1">'+graph+'<small>'+rows.length+' rows · identical values overlap. These are laboratory transitions, with no direct conversion to salinity or growth temperature.</small></div>'+
   detail('Read the '+rows.length+' printed rows', '<p>Orthopyroxene (Opx), clinopyroxene (Cpx), olivine (Ol). Size appears only where printed. The rich phase and homogenization mode are separate columns.</p>'+
    rows.map(r=>'<article><strong>'+esc(r.locator)+'</strong> · '+ref(r)+'<p class="gfVal">Tm '+r.Tm_CO2_C+' °C · Th '+r.Th_CO2_C+' °C</p>'+
    '<small>'+esc([r.host_basis,r.shape,r.size_cell_um?r.size_cell_um+' µm':'',r.rich?'rich column '+r.rich:'rich column blank',r.mode,'density '+(r.density_cell_g_cm3||'blank')+' g/cm³'].filter(Boolean).join(' · '))+'</small></article>').join(''))+
   '<h3>Methods and limits</h3>'+notes(d,'Cameroon')+csv('raman','thermal','evidence')
 }
 function textures(d){
  return '<h3>Crystals inside crystals</h3><p>In both Cameroon localities, orthopyroxene can host clinopyroxene lamellae and the converse also occurs. Each texture orders a host and its exsolution products. They do not define one sequence for all grains.</p>'+
   d.phases.map(r=>'<article><strong>'+esc(r.place+' · '+r.locator)+'</strong> · '+ref(r)+'<p class="gfVal">'+esc(r.early+' → '+r.late)+'</p><small>'+esc(r.relation)+'</small></article>').join('')+
   '<h3>São Tomé · helium in mineral separates</h3><p>Barfod et al. (1999), Table 1 · '+ref(d.helium[0])+'. M. Kurz, WHOI. Crushing can release gas from both melt and fluid inclusions. No link to a particular quarry or growth stage.</p>'+
   d.helium.map(r=>'<article><strong>'+esc(r.sample+' '+r.phase+' '+r.run)+'</strong> · '+r.mass_g+' g<p class="gfVal">⁴He '+r.he4_cm3_STP_g+' cm³ STP/g · R/Ra '+r.R_Ra+' ± '+r.sigma1+' (1σ)</p></article>').join('')+
   csv('phases','helium')
 }
 function open(data,k,jump,back){
  const tab=k.startsWith('slide/')?'fluids':k.startsWith('BKO-')?'bioko':pages[k]?k:'island'
  display('Gulf of Guinea',css+'<section id="gulfPanel">'+btn('back','← Mine directory')+
   '<nav aria-label="Gulf evidence">'+Object.entries(pages).map(([key,t])=>btn(key,t,key===tab)).join('')+'</nav>'+
   ({island,bioko,fluids,textures})[tab](data.gulf,k)+'<small>'+link(repo+'Vugg-methods.md#gulf-of-guinea','Sources and methods')+'</small></section>')
  if(tab==='bioko'){
   const q=$('gulfSearch')
   const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'')
   q.oninput=()=>{
    const a=data.gulf.concessions.filter(r=>[r.operator,r.label,String(r.number)].some(s=>fold(s).includes(fold(q.value))))
    $('gulfCount').textContent=a.length+' listings · '+new Set(a.map(r=>r.number)).size+' concession numbers'
    $('gulfResults').innerHTML=a.map(r=>'<article><strong>'+r.number+' · '+esc(r.label)+'</strong> · '+esc(r.operator)+'</article>').join('')
   }
   q.oninput()
  }
  if(k.startsWith('slide/'))$('gfPlot').scrollIntoView({block:'center'})
  $('gulfPanel').onclick=e=>{
   const v=e.target.closest('[data-gulf]')?.dataset.gulf
   if(!v)return
   if(v==='back')return back()
   if(v.startsWith('point/')){
    const [,id,n]=v.split('/')
    return jump(id,false,Number(n)||1)
   }
   open(data,v,jump,back)
  }
 }
 return {open,card}
})()
