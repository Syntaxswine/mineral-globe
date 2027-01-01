// Display survey and web-map geometry independently. Only released sites route to Earth.
function marbleView(focus,{go,repo,pick}){
 const d=marbleData,[tab='quarries',id]=focus?focus.split('/'):[]
 const at=(a,k)=>d[a].find(r=>r.key===k)
 const jump=(k,l,on=false)=>go('marble/'+k,l,on)
 const file=(k,l)=>link(repo+'Marble-'+k+'.csv',l)
 const source=(f,l)=>link(d.urls[f],l)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const join=(...a)=>a.filter(Boolean).join(' · ')
 const title=s=>'<article><b>'+esc(s)+'</b></article>'
 const table=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const keys=(a,ks)=>ks?ks.split(' ').map(k=>jump(a+'/'+k,k)).join(' '):'—'
 const plots=['inside','other_outline','map_point','map_both']
 const stable=t=>plots.every(k=>t[k]===t.inside)
 const subject=t=>join(t.district,t.name||'Unnamed',t.key)
 const survey=t=>p(link(t.url,'Feature '+t.layer+' / '+t.oid)+' · '+link('https://arcg.is/vyviO','Project map')+' · FID '+t.fid)
 const coords=t=>table([['Latitude, longitude',t.lat+'°, '+t.lon+'°'],['Point separation',t.map_difference_m+' m']])+survey(t)
 const map=t=>p(go('map/'+t.key,'Show '+t.key+' on Earth'))
 const svg=(desc,h,body)=>'<svg role="img" aria-label="'+esc(desc)+'" viewBox="0 0 316 '+h+'" style="width:100%;display:block;background:#071720;border-radius:10px;font:11px system-ui;fill:#bdcfd7">'+body+'</svg>'
 const draw=(x,y,z)=>'<text x="'+x+'" y="'+y+'">'+esc(z)+'</text>'
 const pt=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="#0a1d29"/>'
 function plan(t,spot){
  const q=d.quarries.filter(r=>r.inside===t.key)
  const s=d.samples.filter(r=>plots.some(k=>r[k]===t.key))
  const dots=[...q,...s],verts=[...t.utm35.flat(),...t.map_utm35.flat(),...dots.flatMap(v=>[[+v.e,+v.n],[+v.map_e,+v.map_n]])]
  const xx=verts.map(v=>v[0]),yy=verts.map(v=>v[1])
  const west=Math.min(...xx),east=Math.max(...xx),lo=Math.min(...yy),hi=Math.max(...yy)
  const scale=Math.min(282/(east-west),158/(hi-lo)),X=x=>(158+(x-(west+east)/2)*scale).toFixed(2),Y=y=>(93-(y-(lo+hi)/2)*scale).toFixed(2)
  const ring=r=>r.map(a=>'M'+a.map(([x,y])=>X(x)+','+Y(y)).join('L')+'Z').join('')
  let g='<path fill-rule="evenodd" fill="#294b4a" stroke="#58e1c7" d="'+ring(t.utm35)+'"/><path fill="none" stroke="#eeb965" stroke-dasharray="4 2" d="'+ring(t.map_utm35)+'"/>'
  const dot=v=>{
   const x=X(v.e),y=Y(v.n),u=X(v.map_e),w=Y(v.map_n)
   return '<path stroke="#eeb965" opacity=".65" d="M'+x+','+y+' L'+u+','+w+'"/>'+pt(u,w,'#efb962')+pt(x,y,v.key.startsWith('MAQ')?'#fff':'#58e1c7',v===spot?5:3)+(v===spot?'<circle cx="'+x+'" cy="'+y+'" r="8" fill="none" stroke="white"/>':'')
  }
  const size=10**Math.floor(Math.log10(64/scale))
  g+=dots.filter(v=>v!==spot).map(dot).join('')+(spot?dot(spot):'')+
   '<path stroke="#cce6e8" d="M14 185v4h'+(size*scale)+'v-4"/>'+draw(14,204,size+' m')+draw(272,201,'N ↑')
  return svg('North up · '+t.key+' · service and web map, '+q.length+' quarry and '+s.length+' sample references',210,g)+p('Teal shows the feature service. Gold shows the project map. White centres mark quarries. Grid north is up.'+(spot?' The ring marks your selection.':''))
 }
 function quarry(t){
  const repeats=d.quarries.filter(r=>r.key!==t.key&&t.name===r.name&&t.district===r.district)
  let out=title(subject(t))+p(esc(t.status))+map(t)+p(esc(t.relation))
  if(t.name==='PR60')out+=warn('The country polygons miss this position. Its Türkiye label comes from the survey.')
  if(repeats.length)out+=warn('This code occurs twice. Compare the other position before assigning an identity.')+p(repeats.map(r=>jump('quarries/'+r.key,join(r.key,r.status))).join(' '))
  const z=at('outlines',t.inside)
  if(z)out+=plan(z,t)
  for(const u of d.tests.filter(r=>r.quarry===t.key))out+=p(jump('outlines/'+u.outline,join(u.outline,at('outlines',u.outline).name||'Unnamed'))+' · '+(u.inside==='1'?'inside':'outside')+' · '+u.edge_m+' m to edge')
  return out+coords(t)+p(file('tests','Containment tests')+' · '+source('uw.html','Warsaw fieldwork'))
 }
 function outline(t){
  const q=d.quarries.filter(r=>r.inside===t.key),s=d.samples.filter(r=>plots.some(k=>r[k]===t.key))
  return title(subject(t))+plan(t)+table([['Service area',t.area_m2+' m²'],['Boundary comparison',t.map_difference_m+' m'],['Samples inside service',String(s.filter(v=>v.inside===t.key).length)],['Inside all four ways',String(s.filter(stable).length)]])+
   p(q.map(r=>jump('quarries/'+r.key,subject(r))).join(' ')||'No quarry point inside the service outline.')+
   p(s.map(r=>jump('samples/'+r.key,(r.name||r.key)+(stable(r)?'':' *'))).join(' ')||'No sample inside in any test.')+p('* Containment depends on which points and outlines are used.')+survey(t)
 }
 function sample(t){
  const z=at('outlines',plots.map(k=>t[k]).find(Boolean))
  const names=['Service / service','Service / map','Map / service','Map / map']
  return title(subject(t))+(stable(t)?p(t.inside?'Inside in all four tests.':'Outside in all four tests.'):warn('Containment changes with the representation. No specimen assignment.'))+
   (z?plan(z,t):'')+p('Point / outline')+plots.map((k,i)=>p(names[i]+' · '+(t[k]?keys('outlines',t[k]):'outside'))).join('')+
   p('Method flags as filed · '+esc(t.methods||'None marked'))+p('These flags carry no numerical analyses. A position alone cannot identify the source working.')+coords(t)+p(source('meth.html','Laboratory methods'))
 }
 function form(t){
  return title(join('RGF '+t.id,t.name,t.region))+table([['Map material',t.map_class],['Cover',t.cover],['Date',t.year],['Field 009',t.field009],['Map N, E',t.lat+', '+t.lon],['Map minus scan, arcsec',t.page?'N '+t.north_arcsec+' · E '+t.east_arcsec:'']])+
   (t.verdict==='Released'?map(t):warn('Held · '+t.verdict))+
   (t.id==='130'?p('The operator describes salt extraction at Avan. The map and printed positions differ by exactly 30″ per axis. '+source('avan.html','Operator history')):'')+
   p(link(t.url+'#page=1','Original cover')+(t.page?' · '+link(t.url+'#page='+t.page,'Field 009'):'')+' · '+source('geofund.html','Fund map'))
 }
 function fluid(t){
  const tes=t.file==='tes.pdf',cells=d.cells.filter(v=>v.sample===t.key)
  const other=d.offsets.filter(v=>v.sample===t.key&&v.test==='overlap')
  const initial=d.marks.find(v=>v.sample===t.key)
  let out=title(join(tes?'Tesbihdere district':'Koru',t.key,'LA-ICP-MS'))+p('Table 3 · sample statistics. Host '+esc(t.host)+'. '+esc(t.salinity)+(tes?' wt% NaCl equivalent assumed in the calculation. Small groups may be included.':' wt% NaCl in the table. Authors excluded the higher K* ratios from the ppm calculation.'))+
   p('Table 2 · '+esc(t.context)+' '+keys('thermal',t.thermal))+warn('Same sample does not identify the same inclusion or assign a growth generation.')+
   (initial?p(jump('marks/'+initial.key,'Explore plotted ratios')):'')+p(link(t.url,'Read Table 3')+' · '+link(d.urls[t.file]+'#page='+(tes?12:20),'Calculation notes'))
  if(other.length)out+=warn('Alternate column test only. A different column gives a numerical match. The printed assignment stays in place.')+table(other.map(v=>[v.element+' → '+v.neighbour,v.calc_ppm+' vs '+v.ppm+' ppm']))+p(file('offsets','All neighbouring tests'))
  out+=p('Element / Na by mass, then standard deviation. Below each pair are the printed ppm and the check using '+(cells[0].ppm||'unreported')+' ppm Na. A dash means blank. The ¡ glyph is unresolved.')
  return out+table(cells.flatMap(v=>[[v.element+' / Na',(v.ratio||'—')+' · SD '+(v.sd||'—')],['ppm · '+(v.ppm||'—'),join(v.calc_ppm,v.test)]]))+p(file('cells','Printed cells and calculations'))
 }
 function thermal(t){
  const row=(...v)=>v.map(x=>x||'—').join(' / ')
  return title(join(t.sample,t.host,t.kind))+p('Microthermometry · minimum / maximum / mean. Temperatures in °C.')+
   table([['Te',t.Te_C],['Ice melting',row(t.Tm_ice_min,t.Tm_ice_max,t.Tm_ice_mean)],['Homogenization',row(t.Th_min,t.Th_max,t.Th_mean)],['NaCl equiv. wt%',row(t.sal_min,t.sal_max,t.sal_mean)]])+
   (t.Tm_ice_min==='-201'?warn('The source prints −201. Verify the original record before using this value.'):'')+
   p(link(t.url,'Table 2 · PDF '+t.page)+(at('fluids',t.sample)?' · '+jump('fluids/'+t.sample,'Compare host in Table 3'):''))
 }
 function stage(t){
  return title(join('Kışladağ · INT#'+t.intrusion,t.vein,t.generation,t.type_n))+
   (t.generation==='Q2–Q4'?warn('The authors could not decide between Q2 and Q4 for these inclusions.'):'')+
   table([['Te',t.Te],['CO₂ melting',t.Tm_CO2],['Ice melting',t.Tm_ice],['Clathrate melting',t.Tm_clathrate],['CO₂ homogenization',t.Th_CO2],['Halite melting',t.Tm_halite],['NaCl equiv. wt%',t.salinity],['Th',t.Th],['Mode',t.mode]])+
   p('Temperatures in °C. Descending intervals, blanks and undetermined entries follow the print.')+p(link(t.url,'Table 1 · PDF 11')+' · '+jump('growth/Q5','Quartz textures'))
 }
 function mark(t){
  const points=d.marks.filter(r=>r.panel===t.panel)
  const px=v=>42+249*v.x_ratio/t.x_max,py=v=>173-147*v.y_ratio/t.y_max
  const g='<path d="M42 26v147h249" fill="none" stroke="#809ca7"/>'+draw(6,19,t.y_element+'/Na')+draw(5,36,t.y_max)+draw(202,196,t.x_element+'/Na')+draw(275,190,t.x_max)+draw(30,184,'0')+
   points.map(v=>pt(px(v),py(v),t===v?'white':v.warning?'#f7c76c':t.sample===v.sample?'#6fe3d0':'#6387a1',3.5)).join('')+
   '<circle r="7" fill="none" stroke="white" cx="'+px(t)+'" cy="'+py(t)+'"/>'
  return title(join('Fig. '+t.fig,t.sample,t.key))+svg(t.y_element+' versus '+t.x_element+' ratios to sodium, selected mark circled',206,g)+
   p('Ring · selected. Teal · same sample. Gold · possible solids. Only isolated, legible symbols are shown.')+
   table([['Source pixel',t.x+', '+t.y],...[ 'x','y' ].map(a=>[t[a+'_element']+' / Na',t[a+'_ratio']+' ± '+t[a+'_tol']])])+
   (t.warning?warn('K/Na exceeds 1. Trapped solids may affect this reading.'):'')+
   p('Approximate mass ratios. ± spans two source pixels only. Several plots may show the same analysis.')+
   d.triangles.filter(v=>[v.first,v.ZnFe,v.third].includes(t.key)).map(v=>p('Three plots agree to '+v.max_pixels+' pixels · '+keys('marks',join(v.first,v.ZnFe,v.third).split(' · ').join(' '))+' · identity unknown.')).join('')+
   p(link(t.url,'Original plot')+' · '+jump('fluids/'+t.sample,'Sample statistics')+' · '+file('triangles','Cross-plot tests'))
 }
 function growth(t){
  return title(t.place)+p('<b>'+esc(t.earlier)+' → '+esc(t.later)+'</b>')+p(esc(t.basis))+warn(t.limit)+p(link(t.url,t.locator+' · PDF '+t.page))+
   p(t.file==='oz.pdf'?go('jetty/growth/B18','Pit 18 in the original text'):t.file==='kis.pdf'?jump('stages/Q6','An ambiguous generation'):t.file==='kor.pdf'?jump('growth/'+(t.key==='K1'?'K2':'K1'),'Compare the other texture'):jump('fluids/BSM-54B','District chemistry'))
 }
 const tabs={
  quarries:['Quarries','363 positions in six Turkish districts. '+jump('quarries/MAQ-21-126','Country outline gap')+' · '+jump('quarries/MAQ-48-22','Compare AL1T'),t=>join(t.district,t.name),quarry,'MAQ-21-98'],
  outlines:['Outlines','316 outlines. Compare the published geometry with the project map.',t=>join(t.district,t.name),outline,'P50-14'],
  samples:['Samples','1,036 samples. Just 372 fall inside the same outline in all four tests. '+jump('samples/S49-48','Another 27 m difference'),t=>join(t.district,t.name),sample,'S49-47'],
  forms:['Armenia','47 passports reviewed. Five pass the working, material and 30″ per axis checks. '+jump('forms/HAP-145','Material conflict'),t=>join(t.map_class,t.name,t.verdict),form,'HAP-130'],
  fluids:['Chemistry','14 sample summaries. 16 discrepancies beyond printed rounding. '+jump('fluids/TK-53','Host conflict')+' · '+jump('fluids/TK-21','Silver'),t=>t.host,fluid,'TK-61'],
  thermal:['Thermal','37 reported populations. '+jump('thermal/T9','Suspect minimum'),t=>join(t.sample,t.host,t.kind),thermal,'T35'],
  stages:['Quartz','Kışladağ · 16 populations by intrusion, vein and growth generation.',t=>join('INT#'+t.intrusion,t.vein,t.generation,t.type_n),stage,'Q6'],
  marks:['Plots','197 readings from 10 panels. '+jump('marks/M92','Check three axes'),t=>join(t.sample,t.panel),mark,'M2'],
  growth:['Growth','23 observations and interpretations. '+jump('growth/B4','Bukuka')+' · '+jump('growth/Q1','Kışladağ'),t=>join(t.place,t.later),growth,'K1']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,name,fn,start]=tabs[tab],rows=d[tab],chosen=at(tab,id)||at(tab,start)||rows[0]
 $('shBody').innerHTML='<section id="marblePanel" style="overflow-wrap:anywhere"><h3>Marble & mineral growth</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('maEntry',label,rows.map(t=>[t.key,t.key+' · '+name(t)]),chosen.key)+'<div id="maReading"></div>'+
  p(link(repo+'Marble.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('maEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('maReading').innerHTML=fn(t)+p(file(tab,'All rows')+' · <a href="#registers/marble/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
