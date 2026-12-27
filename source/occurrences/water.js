// Cell frequencies and laboratory values have different locations and denominators.
const waterView=(()=>{
 const s=waterStudy
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Water-'
 const report=link(repo+'screen.md','Methods and sources')
 const csv=(name,label)=>link(repo+name+'.csv',label)
 const source=(name,label,n)=>link(s.refs[name]+(n?'#page='+n:''),label)
 const table=(cols,rows)=>'<div class="waterScroll" tabindex="0"><table><thead><tr>'+cols.map(v=>'<th>'+esc(v)+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(String(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 const details=(title,body)=>'<details class="waterMore"><summary>'+title+'</summary>'+body+'</details>'
 const sample=id=>s.water[id==='KUK-1'?'Bukuka':id.slice(3)]
 function passes(id,filter){
  if(!id.startsWith('MV-'))return false
  const r=sample(id)
  if(filter==='waterUnknown')return !r||r[1]<25
  if(filter==='waterPilot')return !!r
  if(!r||r[1]<25)return false
  if(filter==='waterHalf')return 2*r[3]>=r[1]
  if(filter==='waterNone')return r[2]===0
  return false
 }
 function water(id){
  const r=sample(id)
  if(!r)return '<small>Outside the twelve complete-tile tests. Water coverage here is unknown.</small>'
  const [tile,n,positive,half,high,missing,ties]=r
  const num=x=>x.toLocaleString('en-US')
  const entry=(label,count)=>{
   const width=count*100/n
   const display=count===0?'0':count===n?'100':width<.01?'&lt;0.01':width>99.99?'&gt;99.99':width.toFixed(2)
   return '<div class="wetRow"><small>'+label+' · '+num(count)+'</small><b>'+display+'%</b></div><div class="wetBar"><i style="width:'+width+'%"></i></div>'
  }
  const file=s.tiles[tile]
  return '<div class="twNote wetResult"><h3>Surface water · 1984–2024</h3>'+
   (n?'<p>Water occurrence at '+num(n)+' valid cell centres</p>'+
    entry('Above zero',positive)+entry('At least 50%',half)+entry('At least 90%',high):'<p>No cell centre inside this outline.</p>')+
   (n<25?'<small class="gold">Under 25 cells. Excluded from the comparison filters.</small>':'')+
   '<small>Nested thresholds. These shares describe the long-term satellite record. They cannot date flooding or distinguish a river from a salt pond.'+
   (ties?' '+num(ties)+' boundary decisions differ by rasterization method.':'')+(missing?' '+num(missing)+' cells excluded.':'')+'</small>'+
   '<p>Source: EC JRC/Google · '+link(s.base+'occurrence/occurrence_'+file+'_v1_5_2024.tif',file+' GeoTIFF')+' · '+report+'</p></div>'
 }
 function plate(i,label){
  const src='data:image/svg+xml;base64,'+surveyMaps[i]
  return '<details class="wetPlate"><summary><img src="'+src+'" alt="'+esc(label)+'"><span>Enlarge map</span></summary>'+
   '<div tabindex="0"><img src="'+src+'" width="720" alt="'+esc(label)+'"></div><small>Scroll across the enlarged map. '+link('https://syntaxswine.github.io/mineral-globe/Vugg-'+(i?'Qarhan':'Koro')+'.svg','Full plate')+'</small></details>'
 }
 function lake(){
  const chart=s.lab.map(r=>'<div class="wetRow"><span>'+r[0]+' · '+r[1]+' m</span><b>'+r[9]+'</b></div><div class="wetBar"><i style="width:'+Number(r[9])/2+'%"></i></div>').join('')
  return '<h3>Qarhan · salt ponds and ancient brine</h3>'+plate(1,'ISL1A northwest of MV-44749')+'<p>'+source('kcl.pdf','Song et al. · Figure 1',3)+
   ' traces Bieletan brine to evaporation ponds about 28 km away. The authors describe changes during transport. The exact operator and limits of this outline remain unresolved.</p>'+
   '<p>ISL1A · Bieletan · 37.06389° N, 94.72806° E. The published borehole position falls outside both surveys. The measurements below are regional evidence.</p>'+
   details('Halite inclusions · 171 analyses in 12 means','<h3>Mean lithium · mg/L</h3><small>Shallow to deep · common scale 0–200</small>'+chart+
   '<p>Primary halite · LA-ICP-MS. Sample means cannot recover individual inclusions. Sodium was fixed at 141.62 g/L for calibration. Three Br entries print as 0.00. Detection limits remain unclear.</p>'+
   '<small>Mg, K, Ca in g/L. Br, Sr, Li, B, Rb in mg/L. Depth in metres and age in thousands of years. Q-3 retains the printed 12.64 ka despite a small regression discrepancy.</small>'+
   table(['Sample','m','ka','n','Mg','K','Ca','Br','Sr','Li','B','Rb'],s.lab)+
   source('fe.pdf','Li et al. · Table 1',6)+' · '+source('fe.xml','Publisher XML')+' · '+csv('inclusions','96 cells'))+
   details('Modern brine · 13 regional entries','<p>Surface, interstitial and subsurface brines. Salinity and Mg in g/L, Li in mg/L. Ratio as printed. Preserve ranges and missing values.</p>'+
   table(['Lake','Type','pH','Salt','Mg','Li','Mg/Li'],s.pools)+source('kcl.pdf','Table 1 · after Zheng et al.',3)+' · '+csv('pools','Regional table'))+
   details('Evaporation · solids and solution','<p>X-ray diffraction · solid percentages in published row order. Carnallite first appears in row 3. Bischofite is present in the first two rows and dominates late. The final densities reverse order. These snapshots do not establish individual crystal growth order.</p>'+
   table(['Row','g/cm³','Halite','Bischofite','Carnallite'],s.solids)+source('kcl.pdf','Table 2',5)+
   '<p>Original (O) and residual (R) brines at 25 °C. Activity coefficients are calculated. Charge sums over these ions agree to 0.0002 equivalents per kilogram. This checks the transcription and units only.</p>'+
   table(['State','Ion','mol/kg','Coefficient'],s.ions)+source('kcl.pdf','Table 5',8)+' · '+csv('ions','Ion ledger'))+
   '<p>Neither USGS lithium entry CHN0492 nor CHN0499 can be placed from a lake name. Both identifiers conflict across editions.</p>'
 }
 function sakha(){
  const d=s.tests.filter(t=>!t[4]&&!t[5])
  return '<h3>Allakh-Yun · placer gold</h3>'+plate(0,'Koro-Samyr parcel and three district controls')+'<p>'+source('tpu.pdf','Churakova · pp. 19–20',19)+
   ' reports dredging and open working at Koro-Samyr from 1965. Figure 2.3 maps a different question. Its eight corners delimit a parcel outside the older licence.</p>'+
   '<p>96.16% of that parcel intersects this outline under nominal WGS84. It accounts for only 1.38% of the satellite area. The datum is unspecified. Moving the parcel by up to 250 m per axis gives 72.79–100% across nine tests.</p>'+
   details('Compare three parcels · 31 corners','<p>Parcel and footprint percentages use their own denominators. The two 2023 notices concern auctions. They cannot establish where extraction occurred.</p>'+
   table(['Parcel','km²','Parcel %','MV %'],d.map(t=>[t[0],t[1],t[7],t[8]]))+
   table(['Parcel','No.','N · DMS','E · DMS'],s.corners.map(r=>r.slice(0,4)))+
   source('tpu.pdf','Figure 2.3',20)+' · '+source('bulletin.html','2018 bulletin')+' · '+source('mar.pdf','Mar')+' · '+source('kav.pdf','Kaverzny')+' · '+csv('tests','27 tests'))+
   details('Dredges, gold grains and archive leads',s.history.map(t=>'<p><b>'+esc(t.place)+'</b> · '+esc(t.time)+'<br>'+esc(t.event)+'<br><small>'+esc(t.limit)+' · '+link(t.source,'p. '+t.page)+'</small></p>').join('')+
   source('dredges.html','Separate holdings')+' · '+source('a09.html','Most · 2009 notice')+' · '+csv('history','History'))
 }
 function card(id){
  if(id==='KUK-1')return '<h3>Bukuka · 2019 study box II</h3><p>Neither survey intersects the calibrated study rectangle. Eleven cells have a positive water value. The box is too coarse to locate a pit or identify the 2019 samples. Pit 18 remains unresolved.</p>'+water(id)+csv('controls','Box and borehole')
  if(!id.startsWith('MV-'))return ''
  return water(id)+(id==='MV-44749'?lake():id==='MV-44818'?sakha():id==='MV-31804'?'<p>Water occupies few sampled cells at high frequency. The commodity and operation remain open.</p>':'')
 }
 return {passes,card}
})()
