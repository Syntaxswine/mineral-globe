// The two maps use the paper's own framing. No imagery or surveyed vertices.
const polarView=(()=>{
 const button=(k,title,on=false)=>'<button class="inlineButton" data-aq="'+esc(k)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(title)+'</button>'
 const csv=k=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Polar-'+k+'.csv',k+' CSV')
 const card=(d,id)=>{
  const a=d.sites.find(q=>q.site===id)
  return '<p class="gold">'+esc(a.commodity)+' · '+esc(a.status)+'</p>'+esc(a.note)+
    '<p>'+button(a.area==='Casey'?'casey':'field/'+id,'Compare Antarctic records ↗')+'</p>'
 }
 function open(data,route,jump,back){
  const d=data.polar,[section,id]=route.split('/')
  const tabs={field:'McMurdo',casey:'Casey',pending:'Open questions',fluids:'Austhovde fluids',growth:'Growth textures'}
  const mode=section==='older'?'field':section
  const nav=Object.keys(tabs).map(k=>button(k,tabs[k],mode===k)).join('')
  const focus=a=>'<article id="aqFocus"><b>'+esc(a.code)+' · '+esc(a.name)+'</b><br>'+esc(a.commodity)+' · '+esc(a.status)+
   '<p>'+esc(a.note)+'</p><small>'+esc(a.position)+' · '+a.lat+'°, '+a.lon+'°</small>'+
   '<p>'+button('point/'+a.site,'On globe ↗')+link(a.map,'Original map')+' · '+link(a.source,a.area==='Casey'?'§2.3':'Table 4-1')+'</p></article>'
  const page=n=>d.sites[0].source.split('#')[0]+'#page='+n
  const source=r=>link(r.source,r.locator)
  let body=''
  if(mode==='field'){
   const older=section==='older',key=older?'earlier':'revised',group=d.sites.slice(0,10)
   const selected=group.find(a=>a.site===id)||group[6]
   const draw=(points,k)=>{
    if(!points)return ''
    const a=group[k],on=selected===a
    const coords=points.split(' ').map(p=>p.split(',').map(Number))
    const centre=j=>Math.round(coords.reduce((n,p)=>n+p[j],0)/coords.length)
    const label=a?a.code:'Twin Lake'
    return '<g data-aq="'+(a?section+'/'+a.site:'pending')+'" class="'+(on?'lit':a?'':'lead')+'"><title>'+esc(a?a.name:label)+'</title>'+
     '<polygon points="'+points+'"/><text x="'+centre(0)+'" y="'+(centre(1)+12)+'">'+label+'</text></g>'
   }
   const outline=group.map((a,i)=>draw(a[key],i)).join('')+(older?draw(d.pending[0].sketch,10):'')
   body='<p>Ten collection areas in the 2021 review. Select a name, then switch maps to see where the outline changes or disappears.</p>'+
    '<div class="awTabs">'+button('older/'+selected.site,'Earlier · 11 labels',older)+button('field/'+selected.site,'Field review · 9',!older)+'</div>'+
    '<div class="aqSpread"><div><svg id="aqSketch" role="img" aria-label="McMurdo collection areas, schematic" viewBox="0 0 '+(older?'1075 1202':'1179 1317')+'">'+outline+
    '<path d="M60 1150h'+(older?'389':'428')+'" stroke="#c6dfeb" stroke-width="7"/><text x="170" y="1119">500 m</text></svg>'+
    '<small>Traced for comparison · '+link(page(older?9:10),older?'Fig. 5-1':'Fig. 5-2')+'</small></div><div>'+
    (!selected[key]?'<p class="gold">GR-6 has no revised label. Switch to the earlier map for its position.</p>':'')+focus(selected)+'</div></div>'+
    '<div class="awTabs">'+group.map(a=>button(section+'/'+a.site,a.code,a===selected)).join('')+'</div>'+
    '<p>Three areas were reported used in the two years before the review. Seven have historical use. These include a rubble pile. Neither a count of distinct pits nor a current status survey.</p>'+
    '<details><summary>Check the alternatives and positions</summary><p>Table 4-1 lists A for all ten. B and C each list four. '+link(page(11),'Fig. 5-3')+' switches names. '+link(page(12),'Fig. 5-4')+' shows five green outlines without names. One entry may span several shapes.</p>'+
    '<p>Selected entry · '+esc(selected.alternatives.split('').join(' / '))+' · '+esc(selected.material)+'</p>'+
    '<p>Three dates give positions within 10 m for the same reference pixel. Four USGS tank comparisons give '+d.controls.slice(3,7).map(c=>c.residual_m).join(', ')+' m offsets. These checks cannot establish boundary accuracy.</p>'+
    '<small>NSF MCST2101.IEE · Contains modified Copernicus Sentinel data 2021 · '+csv('controls')+' · '+csv('sites')+'</small></details>'
  }else if(mode==='casey'){
   const b=d.pending[2]
   body='<p>Five marks on a single 1998 plan. Only two identify the working face.</p>'+focus(d.sites[10])+
    d.controls.filter(c=>c.kind==='Casey map').map(c=>'<p><b>'+c.key+'</b> · '+esc(c.basis)+'<small>UTM 49S · ≈ '+Math.round(c.east)+' E, '+Math.round(c.north)+' N</small></p>').join('')+
    '<article>'+esc(b.limit)+' The older Q1 lies inside this box. That does not show how far the face moved.</article>'+source(b)+' · '+csv('controls')
  }else if(mode==='pending'){
   const plans=d.pending.slice(3)
   body='<p>Two unresolved positions and six planned sources stay off the globe.</p>'+d.pending.slice(0,2).map(a=>'<article><b>'+esc(a.label)+'</b><p>'+esc(a.limit)+'</p>'+source(a)+'</article>').join('')+
    '<article><b>Boulder Clay · runway fill</b><p>The six rows total 288,000 m² and 252,000 m³. The text gives 285,000 m² and about 250,000 m³. Neither establishes extraction at an individual site.</p>'+
    plans.map(a=>'<small>'+esc(a.label)+' · '+a.area_m2.toLocaleString('en-US')+' m² / '+a.volume_m3.toLocaleString('en-US')+' m³</small>').join('')+
    '<p>'+link(plans[0].source,'Table 2.6')+' · '+csv('pending')+'</p></article>'
  }else{
   const paper=link('https://doi.org/10.2465/jmps.161103','Takahashi & Tsunogae (2017)')
   body='<b>Austhovde · East Antarctica</b><p>A separate granulite study, far from these quarries. '+paper+'</p>'
   if(mode==='growth'){
    body+='<p>Two samples about 25 m apart. Each arrow records a local textural relationship. The order between rows is unknown.</p>'+
     d.growth.map(a=>'<article><small>'+esc(a.sample)+' · '+esc(a.coordinates)+'</small><b>'+esc(a.earlier)+' → '+esc(a.later)+'</b><p>'+esc(a.limit)+'</p>'+source(a)+'</article>').join('')+csv('growth')
   }else{
    const melt=id==='melt',bins=d.bins.filter(b=>b.measure===(melt?'Tm':'Th'))
    const colors=['#ffd485','#82c6de','#dca8ed','#81e0bc']
    const bars=bins.map((b,i)=>{
     let y=124
     const x=13+i*304/bins.length,w=304/bins.length-4
     return ['primary_garnet','secondary_garnet','secondary_plagioclase','primary_quartz'].map((k,j)=>{
      const h=b[k]*4
      y-=h
      return h?'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+colors[j]+'"/>':''
     }).join('')+'<text x="'+(x+w/2)+'" y="'+(y-6)+'">'+b.n+'</text><text x="'+(x+w/2)+'" y="140">'+(melt?b.tick_C.toFixed(1):b.tick_C)+'</text>'
    }).join('')
    body+='<p>Ts11011601M · 65 measurements per panel. Changing the measurement preserves the four population counts. The paper does not pair individual readings.</p>'+
     '<div class="awTabs">'+button('fluids','Homogenization',!melt)+button('fluids/melt','Melting',melt)+'</div>'+
     '<svg id="aqBars" viewBox="0 0 326 150" role="img" aria-label="Histogram counts by host and generation">'+bars+'</svg>'+
     '<small>Count per bin · '+(melt?'0.1 °C centres':'2 °C bins, left edges')+' · '+link(bins[0].source,melt?'Fig. 3a':'Fig. 3b')+'</small>'+
     d.fluids.map((a,i)=>'<article><b style="color:'+colors[i]+'">'+esc(a.host)+' · '+esc(a.stage)+' · '+a.n+'</b>'+
       (melt?'':'<br>Th '+a.Th_low_C+'–'+a.Th_high_C+' °C → liquid')+'<small>'+esc(a.texture)+'</small></article>').join('')+
     '<p>Linkam heating and freezing. Melting from −57.2 to −56.4 °C suggests a CO₂-rich fluid. Minor N₂ or CH₄ remains a hypothesis. No gas assay, salinity or recipe follows from these temperatures.</p>'+
     csv('fluids')+' · '+csv('bins')+' · '+button('growth','Inspect textures ↗')
   }
  }
  display('Antarctica · field notes','<section id="aqPanel">'+button('back','← Mine directory')+'<div class="awTabs">'+nav+'</div>'+body+'</section>')
  $('aqPanel').onclick=e=>{
   const k=e.target.closest('[data-aq]')?.dataset.aq
   if(!k)return
   if(k==='back')return back()
   if(k.startsWith('point/'))return jump(k.slice(6))
   open(data,k,jump,back)
  }
 }
 return {open,card}
})()
