// Positions describe present landscapes. Historical extent and identity are separate questions.
const straitsReport='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Straits'
function ubinMap(id,jump){
 const s=straitsStudy
 const x=e=>((e-40250)/10).toFixed(1),y=n=>((44730-n)/10).toFixed(1)
 const outline=s.shapes.map(([site,name,ring])=>'<polygon points="'+ring.map(([e,n])=>x(e)+','+y(n)).join(' ')+'" stroke="'+(!site?'#ffcc80':site===id?'#94ffdb':'#6dc2ef')+'" fill="'+(!site?'#563e2c':site===id?'#1c7569':'#174460')+'" '+(site?'':'stroke-dasharray="6 3"')+'/>')
 const labels=s.positions.map(([site,name,e,n],i)=>{
  const dy=[-34,-29,-34,-34,42,32][i]
  return '<text x="'+x(e)+'" y="'+(+y(n)+dy)+'">'+(i+1)+'</text>'
 })
 return '<h4>Pulau Ubin · water today</h4>'+
  '<svg id="sgMap" viewBox="0 -12 540 233" role="img" aria-label="Six water outlines, north up. Petai lies west of Balai. Numbers follow the list below.">'+
  '<g stroke-width="2.6">'+outline.join('')+'</g><g font-size="30" fill="#fff" text-anchor="middle" stroke="#072131" stroke-width="4" paint-order="stroke" dominant-baseline="central">'+labels.join('')+'</g>'+
  '<path d="M20 188v9h100v-9" stroke="#c9e8f3" fill="none" stroke-width="3"/><text x="21" y="181" fill="#c9e8f3" font-size="22">1 km</text></svg>'+
  '<div class="sgKeys">'+s.positions.map(([site,name],i)=>{
   const t=(i+1)+' · '+name
   return site&&site!==id?jump(site,t):'<strong>'+t+(site?'':' ?')+'</strong>'
  }).join('')+'</div>'+
  '<small>North up · simplified lake outlines. Petai (6) has no separate quarry pin.</small>'+
  '<details id="sgTest"><summary>One blue shape, two lakes?</summary>'+
  '<svg id="sgEast" viewBox="414 18 130 93" role="img" aria-label="Detail of separate modern outlines. Petai is west of Balai.">'+
  '<g stroke-width="1.1">'+outline.slice(4).join('')+'</g><g font-size="7" text-anchor="middle">'+
  '<text x="441" y="62" fill="#ffca84">6 · Petai</text><text x="496" y="87" fill="#b4eddc">5 · Balai</text>'+
  '<text x="441" y="99" fill="#bfdeed">200 m</text></g><path d="M431 100v3h20v-3" fill="none" stroke="#bfdeed"/></svg>'+
  '<p>Both eastern lake centres fall inside one water shape labelled Balai on the parks map. The modern mapped edges are 106.2 m apart. Generalization alone could explain this. Neither flooding nor two independent workings follows.</p>'+
  '<p>Four western lakes align the maps. Leaving one out at a time gives these misses.</p>'+
  s.positions.filter(p=>p[4]).map(([,name,,,m])=>'<div class="pyrValues"><span>'+name+'</span><b>'+m+' m</b></div>').join('')+
  link(s.urls['island.pdf'],'NParks map')+' · '+link(straitsReport+'-Ubin.csv','Fit and residuals')+
  '<p>The five pins fall on Ubin in the detailed island outline. The coarse world coast misses them.</p></details>'
}

function straitsCard(id,v){
 if(!v)return ''
 const s=straitsStudy
 const jump=(key,t)=>'<button type="button" class="mineAction" data-pyr="'+key+'">'+esc(t)+' ↗</button>'
 const related=s.offsets.filter(([a,b])=>a===id||b===id)
 if(id==='KUK-1')return '<section class="pyr"><b class="pyrLead">Which Bukuka specimen?</b><p>БК-22 and БК-16 record different ore generations. Their labels give no pit for Buk-4.</p>'+link('#registers/chita/archive','Compare the figures and mine plans')+'</section>'
 if(!v.sg&&!related.length)return ''
 const note={
  'SNG-2':'The mapped former name is Gammon Quarry. The guide describes exposed Gombak Norite. That does not identify every product sold.',
  'SNG-4':'The old name on the wetland is Sin Seng Quarry. '+link(s.urls['rifle.html'],'Rifle Range history'),
  'SNG-5':'Hindhede closed in 1990. Like Singapore Quarry, the excavation filled with rainwater.',
  'SNG-7':'Rainwater filled the excavation. Compare the neighbouring meadow below.',
  'SNG-8':'After closure in the 1970s this quarry was filled in. The mapped feature is now a meadow.',
  'SNG-11':'The heritage board dates Municipal Quarry No. 1 to 1947–1970. NParks also records the former name Ho Man Choo. '+link(s.urls['pekan.html'],'Heritage trail')+' · '+link(s.urls['ubin.html'],'Park account'),
  'SNG-12':'NParks links Ketam to Aik Hwa. Its 1964–1999 dates are company history, not a dated water record.',
  'SNG-21':'The sand excavation became a reservoir. Compare the lake on Avenue 10.',
  'SNG-22':'Rainwater filled the former sand excavation on Tampines Avenue 10. The guide gives only an approximate depth.',
  'SNG-31':'The lake and gazetteer agree on the name. The extracted material remains unknown.',
  'GAZ-1882320':'Two generic quarry features are '+related.map(r=>r[2]).sort((a,b)=>a-b).join(' and ')+' m away. Neither names Seng Kee. Both remain unassigned.'
 }
 const compare={'SNG-5':'SNG-8','SNG-7':'SNG-8','SNG-8':'SNG-7','SNG-21':'SNG-22','SNG-22':'SNG-21'}[id]
 let body='<b class="pyrLead">'+(v.sg?esc(v.sg[1])+' · '+fmt(v.sg[2])+' m²':'Cross-check the position')+'</b>'
 if(v.sg)body+='<small>Area and pin refer to the modern feature. The historical excavation limits are unknown.</small>'
 if(note[id])body+='<p>'+note[id]+'</p>'
 if(compare)body+=jump(compare,s.names[compare])
 if(s.positions.some(p=>p[0]===id))body+=ubinMap(id,jump)
 for(const [a,b,m] of related){
  if(!b)continue
  body+=a==='NHB'?'<p>The heritage marker lies '+m+' m from the water reference.</p>':
   '<p>Gazetteer to landscape · '+m+' m. Retain both source records.</p>'+jump(id===b?a:b,id===b?a:s.names[b])
 }
 if(v.sg)body+=link(v.sg[3],v.sg[0]+' · feature history')+' · '
 return '<section class="pyr" data-straits="'+id+'">'+body+link(straitsReport+'.md','Survey notes')+
  '<small>'+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')+'</small></section>'
}

function bukuka80(){
 const u=straitsStudy.urls
 const fig=(n,t)=>link(u['ree.pdf']+'#page='+n,t)
 return '<h3>Read the specimen labels</h3>'+
  '<article><b>БК-22 → БК-16 · two specimens</b><p>Yurgenson (2021) distinguishes early wolframite–sulfide–quartz from late fluorite–sulfide–mica–quartz. The images show separate specimens. Neither places Buk-4.</p>'+
  fig(7,'Fig. 6 · p. 96')+' · '+fig(3,'85 veins and stockworks')+
  '<small>The auction account counts about 120 veins. The two counts may cover different things.</small></article>'+
  '<article><b>БК-5-3 · enclosed grains</b><p>Early wolframite–hübnerite occurs inside a quartz–muscovite–sulfide aggregate. These are solid grains. The image gives no fluid composition or sequence among the enclosing minerals.</p>'+
  fig(11,'Fig. 14 · p. 100')+'<small>Fig. 11 has a different issue. Its fluorapatite identifier ends in an extra 2 in the English caption. Keep both readings.</small>'+fig(10,'Bilingual caption')+'</article>'+
  '<article><b>Barabanov · 1961, vol. 1</b><p>The bibliography points to descriptions of individual workings. The scan requires a login. Check its index for pit 18, then seek a collection register tying the pit to a specimen.</p>'+
  link(u['bib.html'],'Bibliography')+' · '+link(u['bar.html'],'Library record')+' · '+link(straitsReport+'-evidence.csv','Page evidence')+'</article>'
}
function lugokanView(key,route,jump){
 const s=straitsStudy,g=/^[1-4]$/.test(key)?Number(key):1
 const pdf=(n,t)=>link(s.urls['lugo.pdf']+'#page='+n,t)
 const settings=['Early sulfides','Polymetallic','Skarn','Limestone']
 const note=[
  'Early gold-bearing pyrite, chalcopyrite and arsenopyrite. Primary type III quartz inclusions show 86 and 100 vol% N₂. The primary type II rows show 20.7–26 vol% N₂.',
  'Gold-bearing polymetallic sulfides occupy cracks in the earlier assemblage. All seven rows give 100 vol% CO₂. Nitrogen was not determined.',
  'Late gold–bismuth mineralization in skarn overprints earlier assemblages. Quartz and calcite both have heating data. Only quartz appears in the gas table.',
  'Late gold–bismuth mineralization in limestone crush zones. Two quartz rows give 100 vol% H₂O. These are gas-phase readings.'
 ]
 const r=s.gas.map((row,i)=>[i+1,...row]).filter(row=>row[1]===g)
 const t=s.thermal.filter(row=>row[0]===g)
 return '<section id="lgStudy" data-group="'+g+'"><h3>Lugokanskoe · what changed in the quartz?</h3>'+
  '<p>Three ore generations. Four settings. The two late settings have no established order relative to each other.</p>'+
  '<nav class="lgSet" aria-label="Ore setting">'+settings.map((title,i)=>route('lugokan/'+(i+1),(i+1)+' · '+title,i+1===g)).join('')+'</nav>'+
  '<p>'+note[g-1]+'</p>'+pdf(12,'Overprinting · pp. 185–186')+
  '<h3>Quartz · Raman gas phase</h3><small>Vol% · P primary · P–S primary-secondary. N.d. means not determined. A trace is distinct from zero.</small>'+
  '<table id="lgGas" aria-label="Quartz inclusion gas phase by volume"><thead><tr><th>Row</th><th>Type</th><th>CO₂</th><th>N₂</th><th>H₂O</th></tr></thead><tbody>'+
  r.map(([n,,type,kind,c,a,w])=>'<tr><th scope="row">'+n+'</th><td>'+type+' '+kind+'</td>'+
   [c,a,w].map((v,j)=>'<td'+(Number(v)>0?' style="background:linear-gradient(to right,'+['#509de255','#edb05460','#48d2bf60'][j]+' '+v+'%,transparent '+v+'%) no-repeat left bottom / 100% 4px"':'')+'>'+esc(v)+'</td>').join('')+'</tr>').join('')+
  '</tbody></table><p>'+pdf(16,'Table 3 · p. 189')+' · '+link(straitsReport+'-gas.csv','All 26 rows')+'</p>'+
  '<small>The authors report no CH₄, NH₃ or H₂S detected. They give no key pairing these readings with individual heating runs.</small>'+
  '<h3>Heating and freezing · '+t.reduce((sum,a)=>sum+a[4],0)+' inclusions</h3>'+
  t.map(([,host,type,kind,n,th,eu,ice,sol,salt,solution])=>'<article><b>'+host+' · '+type+' '+kind+' · n = '+n+'</b><p>Homogenization (°C) · '+th+'<br>Salinity (wt% NaCl eq.) · '+salt+'</p><small>Inferred solution · '+solution+'</small></article>').join('')+
  (g===4?'<small>Table 2 gives (3.3)6.4–11.7 and an ice range ending at –4(2) °C. The text gives 3.3–11.7 and –4(–2) °C. Both readings remain visible.</small>':'')+
  pdf(13,'Table 2 · p. 186')+' · '+link(straitsReport+'-thermal.csv','Nine groups · 319 inclusions')+
  '<p>Redin et al. (2020) · Ramanor U-1000 and alpha300R · Linkam THMSG-600. The gas phase and inferred salt systems alone cannot establish a starting broth.</p>'+
  pdf(3,'Methods · p. 176')+' · '+link(straitsReport+'.md','Study notes')+
  '<nav>'+jump('1215')+'</nav><small>Deposit passport 1215 gives ±60′. No sample point or mine identity inferred.</small></section>'
}
