// One geographical reference, a map sheet, a licence and a reporting unit are different things.
const recordView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const titles={hebron:'West Bank',halite:'Halite brines',askar:'Bahrain',oman:'Oman and Cyprus',kg:'Kyrgyz licences',kumtor:'Kumtor',fluid:'Inclusion gas',growth:'Gold textures',us:'MSHA',nc:'New Caledonia',cagou:'Cagou growth',dzhida:'Dzhida fluids',gb:'UK yearbook',pennines:'Pennine fluids',coasts:'Quarry histories'}
 const go=(k,l,on=false)=>'<button class="inlineButton" data-shelf="'+esc(k)+'" aria-pressed="'+on+'">'+esc(l)+'</button>'
 const pick=(id,label,pairs,v='')=>'<label>'+label+'<select id="'+id+'">'+pairs.map(([key,t])=>'<option value="'+esc(key)+'"'+(v===key?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label>'
 const options=v=>[...new Set(v)].sort().map(t=>[t,t])
 const all=(name,v)=>[['',name],...options(v)]
 const normalize=x=>x.normalize('NFKC').toLowerCase().replace(/ё/g,'е').replace(/\s+/g,' ').trim()
 const query=label=>'<label>'+label+'<input id="shSearch" type="search" autocomplete="off"></label>'
 // Reuse the same list for every filter, rendering only one detail and up to 100 options.
 function list(rows,filter,name,detail,current){
  const o=$('shList')
  let page=0,found=[]
  function render(){
   const start=page*100
   $('shCount').textContent=fmt(found.length)+' records'+(found.length?' · '+fmt(start+1)+'–'+fmt(Math.min(found.length,start+100)):'')
   o.innerHTML=found.length?pick('shItem','Record',found.slice(start,start+100).map((r,i)=>[String(i+start),name(r)]),String(found.indexOf(current)))+
    (found.length>100?'<nav>'+go('prev','← 100')+go('more','100 →')+'</nav>':'')+'<div id="shDetail"></div>':'<p>No matching records. Clear a filter or try part of the name.</p>'
   if(!found.length)return
   const sel=$('shItem')
   sel.onchange=()=>{$('shDetail').innerHTML=detail(found[+sel.value])}
   sel.onchange()
  }
  function update(){
   const q=normalize($('shSearch').value)
   found=rows.filter(r=>filter(r,q))
   page=Math.max(0,Math.floor(found.indexOf(current)/100))
   render();current=null
  }
  o.onclick=e=>{
   const k=e.target.closest('[data-shelf]')?.dataset.shelf
   if(!['prev','more'].includes(k))return
   e.stopPropagation()
   page=Math.max(0,Math.min(Math.ceil(found.length/100)-1,page+(k==='more'?1:-1)))
   render()
  }
  $('shFilters').oninput=()=>{current=null;update()}
  update()
 }
 const box='<p id="shCount" aria-live="polite"></p><div id="shList"></div>'
 function kg(d,focus){
  const {rows,editions,sheets}=d
  const row=rows.find(r=>r[0]+'/'+r[1]===focus)
  $('shBody').innerHTML='<h3>What does the licence locate?</h3><p>Five ministry lists, including older editions and cancellations. A sheet spans 30′ by 20′. It can contain many operations. Water and exploration entries are included. A listing alone does not show production.</p>'+
   '<div id="shFilters">'+pick('shEdition','Ministry workbook',Object.entries(editions).map(([k,t])=>[k,t[0]]),row?.[0]||'26')+
   query('Site, licence or map sheet · Russian text')+pick('shGood','Material search aid',all('All materials',rows.map(r=>r[6])))+
   pick('shGate','Evidence',[['','All decisions'],['shared','Also in cancellation list'],['prior','Same text in 2025 list'],...options(rows.map(r=>r[10]))])+'</div>'+box+
   '<details><summary>How dates and locations were compared</summary><p>A link requires the same licence text, object name and raw material, unique in each list after whitespace cleanup. Matching text cannot establish present status or a common mine. Related filings can differ. Date belongs to the list.</p><p>One whole 1:100,000 sheet must overlap the stated region. Split references and finer grids stay unresolved. Search classes group text by a keyword. Read the original commodity below.</p>'+
   link(d.ministry,'Ministry lists')+' · '+link(d.grid+'#page=37','Lebedev §3.8')+' · '+link(repo+'Kyrgyzstan.csv','All rows')+'</details>'
  list(rows,(r,q)=>{
   const g=$('shGate').value
   return r[0]===$('shEdition').value&&(!$('shGood').value||r[6]===$('shGood').value)&&
    (!g||g===r[10]||g==='shared'&&r[12].cancel||g==='prior'&&r[12]['25'])&&
    (!q||normalize([r[2],r[3],r[4],r[5],r[8],r[9]].join(' ')).includes(q))
  },r=>'#'+r[1]+' · '+(r[3]||r[2]),r=>{
   const [ed,n,lic,name,area,mat,cat,work,raw,key,why,code,ties]=r
   const rect=sheets[key]
   return '<article><b>'+esc(name||'Unnamed object')+'</b><p>'+esc(area)+'<br>'+esc(lic||"Licence cell missing")+'</p><p>'+esc(mat||'Material missing')+
    (work?' · work code '+esc(work):'')+'</p><small>Printed sheet '+esc(raw||'—')+' · '+esc(why)+'</small>'+
    (rect?'<p>'+esc(key)+' · '+rect.map(x=>x.toFixed(3)+'°').join(' / ')+'</p>'+go('sheet/'+ed+'/'+n,'View full sheet on globe ↗'):'')+
    '<p>'+link(editions[ed][2],editions[ed][1]+' · row '+n)+'</p>'+
    (Object.keys(ties).length?'<p>Same text in other editions</p>'+Object.entries(ties).map(([id,v])=>go('kg/'+id+'/'+v,editions[id][0]+' · '+v)).join(' '):'')+
    (ties.cancel?'<p class="gold">Also listed among cancellations. Current rights unresolved.</p>':'')+'</article>'
  },row)
 }
 function paint(d,k){
  const [a,b,c,e]=d.sheets[k],ring=[[a,b],[c,b],[c,e],[a,e]].map(xyz)
  if(ring.some(p=>dot(p,Z)<0))return
  const points=ring.map(p=>[x0+R*dot(p,X),y0-R*dot(p,Y)])
  ctx.save()
  ctx.beginPath();for(const p of points)ctx.lineTo(...p)
  ctx.closePath();ctx.fillStyle='#ffc57855';ctx.fill();ctx.strokeStyle='#ffc578';ctx.lineWidth=2;ctx.stroke()
  const [x,y]=points[2]
  ctx.fillStyle='#0e1b26';ctx.fillRect(x+5,y-12,110,24)
  ctx.fillStyle='#ffdc99';ctx.font='13px system-ui';ctx.fillText(k,x+12,y+5)
  ctx.restore()
 }
 function kumtor(d){
  const a=d.location
  const report='https://minedocs.com/21/Kumtor_TR_02242021.pdf'
  $('shBody').innerHTML='<h3>Two points, one concession</h3><p>Centerra places Kumtor at 41°52′ N, 78°11′ E. The USGS position 258 is '+fmt(a.apart_m/1000)+' km away. Its raw point, 42.78° N, 76.68° E, remains in the review file.</p>'+
    '<p>Table 4.1 gives the boundary in Pulkovo 1942, zone 14. The published mine reference falls about '+(a.inside_m/1000).toFixed(1)+' km inside it. NEU-258 is '+(a.outside_m/1000).toFixed(1)+' km outside.</p>'+
    go('map/KTR-1','Show mine area ↗')+'<details><summary>Recheck the five corners</summary><p>Northing / easting · metres</p>'+a.corners_NE.map(v=>'<small>'+v.join(' / ')+'</small>').join('')+
    '<p>Convert the rounded location to EPSG:28414. Approximate N / E is '+a.grid_EN.slice().reverse().join(' / ')+'. Datum choice at the arcminute reference is approximate.</p></details>'+
    link(report+'#page=63','Centerra §4')+' · '+link(report+'#page=67','Concession corners')+' · '+link(repo+'facilities.csv','Old position')+
    '<p>USGS KGZ0018 lists gold and silver at Kumtor. Name, operator, district and commodity context support a mine-area link. The “Кичи Кумтор” coal filing is a different lead.</p>'+
    '<h3>3,994 m bench</h3><p>Two pyrite separates from the same reported elevation have different helium ratios. Only Kt3994-3 has a southern ore body label. The technical report cannot locate the individual samples.</p>'+go('fluid/10','Inspect Kt3994-3')+' '+go('fluid/11','Inspect Kt3994-7')
 }
 function fluid(d,focus){
  const {gas,units,source}=d.study
  const menu=gas.map(t=>[String(t.row),t.site+' · '+t.sample+' · '+t.host])
  $('shBody').innerHTML='<h3>Gas liberated from sulphides</h3><p>Graupner et al. (2010) crushed 0.2–1.5 g mineral separates in vacuum after 24 h at 100 °C. VG5400 mass spectrometry, 95% error limits. Crushing efficiency estimated at 50–100%.</p>'+
   pick('shGas','Table 3 · select a separate',menu,focus)+'<div id="shGasRecord"></div>'+
   '<p>The five yields use cm³ at STP per gram of mineral. These are bulk releases from inclusions. Neither individual bubble compositions nor dissolved concentrations can be read off this table.</p>'+
   link(source+'#page=10','Table 3 · p. 676')+' · '+link(source+'#page=5','Procedure')+' · '+link(source+'#page=6','Laboratory standard')+' · '+link(repo+'Tien-Shan.json','Data')+
   '<details><summary>Do the ratios close?</summary><p>Compute ³He/³⁶Ar from ⁴He × (³He/⁴He in Ra) × Ra × (⁴⁰Ar/³⁶Ar) ÷ ⁴⁰Ar. Multiply by 10,000 to compare printed numbers. For ⁴⁰Ar*/⁴He subtract atmospheric argon using 295.5 (p. 678).</p><p>The footnote uses Ra = 1.4 × 10⁻⁶. The GFZ standard on p. 672 gives 21.66 × 10⁻⁶ / 15.58. Substitution lowers the median absolute relative difference from 0.72% to 0.09% over 12 rows. It does not improve every row. This is a rounding test, not an inferred calibration change.</p></details>'
  function render(){
   const t=gas[+$('shGas').value-1]
   $('shGasRecord').innerHTML='<article><b>'+esc(t.sample+' · '+t.host)+'</b><p>'+esc(t.location)+' · '+(t.stage?'stage '+t.stage:'no stage assigned')+'<br>'+esc(t.context)+'</p>'+
    '<table><tbody>'+t.cells.map((v,j)=>'<tr><th>'+units[j]+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'+
    '<p class="gold">³He / ³⁶Ar · 10⁻⁴</p>'+[['Printed',t.cells[7]],['Footnote Ra',t.helium_check],['GFZ implied Ra',t.lab_check]].map(([label,v])=>'<small>'+label+' · '+v+'</small>').join('')+
    '<small>⁴⁰Ar* / ⁴He · recalculated '+t.argon_check+'</small>'+
    (t.row<=9?go('growth','Charmitan textures ↗'):t.row<=11?go('kumtor','Check Kumtor location ↗'):'<small>Pyrite attribution from comparison text, p. 675. NEU-832 groups multiple deposits. No shaft position assigned.</small>')+'</article>'
  }
  $('shGas').onchange=render
  render()
 }
 function growth(d){
  const {source,stages,alloys}=d.study
  $('shBody').innerHTML='<h3>Charmitan · Uzbekistan</h3><p>The authors distinguish four hydrothermal stages. An association within a stage cannot order all its minerals.</p>'+
   go('map/10206904','Open the MRDS deposit reference ↗')+'<small>The deposit pin does not locate either pit or the shaft.</small>'+
   stages.map(([n,title,story,page])=>'<article><b>'+n+' · '+title+'</b><p>'+story+'</p>'+link(source+'#page='+page,'p. '+(666+page))+' '+
    (n===2?link(source+'#page=7','Scheelite replacement'):n===4?link(source+'#page=3','Stage model'):'')+
    '<nav>'+d.study.gas.filter(t=>t.stage===n).map(t=>go('fluid/'+t.row,t.sample+' · '+t.host)).join('')+'</nav></article>').join('')+
   '<h3>Solid inclusions in ore</h3><p>Table 2 · gold and electrum in wt%. Preserve printed limits, uncertain readings, parentheses and missing values. These are solid analyses.</p>'+
   pick('shAlloy','Column',alloys.map((a,i)=>[String(i),a.stage+' · '+a.name]))+'<div id="shSolid"></div>'+link(source+'#page=9','Table 2 · p. 675')
  function render(){
   const r=alloys[+$('shAlloy').value]
   $('shSolid').innerHTML='<table>'+r.cells.map((v,i)=>'<tr><th>'+['Au','Ag','Hg','Bi','Sb','Cu','Fe','As','Analyses / grains'][i]+'</th><td>'+esc(v)+'</td></tr>').join('')+'</table>'
  }
  $('shAlloy').onchange=render
  render()
 }
 const dates=v=>{
  const yrs=Array.from({length:27},(_,i)=>i).filter(i=>v&(1<<i))
  const runs=[]
  for(const i of yrs){
   if(runs.length&&runs.at(-1)[1]===1999+i)runs.at(-1)[1]++
   else runs.push([2000+i,2000+i])
  }
  return runs.map(([a,b])=>a===b?a:a+'–'+b).join(', ')||'none listed'
 }
 function ms(d,focus){
  const {records,islands,reverse}=d
  const current=records.find(r=>r[0]===focus)
  $('shBody').innerHTML='<h3>US mine safety register</h3><p>92,173 operation IDs including historic mines, plants and portable operations. Only fixed-site candidates passing the county check appear on Earth. A name or SIC class alone cannot verify extraction.</p>'+
   '<div id="shFilters">'+query('Mine name, ID, product or county')+
   pick('shState','State or territory',all('All states and territories',records.map(r=>r[2])),current?.[2]||'VI')+
   pick('shGate','Map decision',all('Mapped and held',records.map(r=>r[15])))+
   pick('shActivity','Reporting evidence',[['','All operations'],['strip','Strip, quarry or open pit hours'],['below','Underground hours'],['coal','Positive coal return'],['empty','No annual reports']])+'</div>'+box+
   '<details><summary>Annual reporting limits</summary><p>Subunit 03 includes strip mines, quarries and open pits. 01 is underground. The combined work series also accepts 04 auger and 06 dredge hours. Excludes standalone offices, shops, mills and other subunits. Hours measure labour, not tonnage. All-subunit hours are shown separately. Null coal fields remain blank. Non-coal output need not be reported. 2026 may be partial.</p></details>'+
   '<p>'+link('https://arlweb.msha.gov/opengovernmentdata/ogimsha.asp','MSHA definitions and downloads')+' · '+link(repo+'MSHA.csv','Decisions')+' · '+link(repo+'MSHA-years.csv.gz','Annual rows · gzip')+' · '+link(repo+'MSHA-longitudes.csv','Longitude checks')+'</p>'
  list(records,(r,q)=>{
   const f=$('shActivity').value
   return (!$('shState').value||r[2]===$('shState').value)&&(!$('shGate').value||r[15]===$('shGate').value)&&
    (!f||f==='empty'&&!r[16]||f==='strip'&&r[22]||f==='below'&&r[23]||f==='coal'&&r[21])&&
    (!q||normalize([r[0],r[4],r[5],r[9],r[10]].join(' ')).includes(q))
  },r=>r[0]+' · '+r[5],r=>{
   const [id,n,state,county,area,name,type,status,since,first,other,sic,sic2,x,y,flag,num,hours,years,work,filled,coal,strip,below]=r
   const test=reverse.find(t=>t.id===id)
   const reports=islands.filter(t=>t[0]===id)
   return '<article><b>'+esc(name)+'</b><p>'+esc([type,area,state,status,since].filter(Boolean).join(' · '))+'</p>'+
    '<small>'+esc([sic,first,sic2,other].filter(Boolean).join(' · ')||'No commodity class')+'</small>'+
    '<small>MSHA '+id+' · Mines.txt line '+n+' · county '+esc(county)+'</small><p class="gold">'+esc(flag)+(x&&y?' · '+esc(y+'°, '+x+'°'):'')+'</p>'+
    (flag==='mapped'?go('map/MSH-'+id,'Show reported position ↗'):'')+
    (test?'<p>Testing east longitude only. County '+(test.inside_county?'passes':'misses')+', generalized land '+(test.inside_land?'passes':'misses')+'. Withheld pending independent evidence.</p>':'')+
    '<h3>Reporting history</h3><small>'+fmt(num)+' subunit rows · '+fmt(hours)+' hours across all units</small>'+
    (num?[['All reports',years],['Mining unit hours',work],['Strip / quarry / open pit',strip],['Underground',below],['Coal field present',filled],['Positive coal',coal]].map(([l,v])=>'<p>'+l+'<br><b>'+dates(v)+'</b></p>').join(''):'<p>Absence from this return does not establish inactivity.</p>')+
    (reports.length?'<details><summary>Annual source lines · '+reports.length+'</summary><table><tr><th>Line</th><th>Year</th><th>Unit</th><th>Hours</th><th>Coal</th></tr>'+reports.map(a=>'<tr>'+a.slice(1).map(v=>'<td>'+esc(String(v))+'</td>').join('')+'</tr>').join('')+'</table></details>':'')+'</article>'
  },current)
 }
 function ncView(d,focus){
  const {items,area,links,paths,sources}=d
  const isTitle=id=>/^C[12]-/.test(id)
  const dataset=id=>isTitle(id)?id.slice(0,2):({NCM:'M0',NCP:'M1',NCQ:'Q0',NCR:'R0'})[id.slice(0,3)]
  const group={M0:'Mining centres',Q0:'Quarry permits',R0:'Historical and rehabilitation sites',M1:'Metallurgical plants',C1:'Expired titles',C2:'Concessions'}
  const idKey=k=>k==='R0'?'objectid':k[0]==='C'?'OBJECTID_1':'FID'
  const geo=new Map(paths),allIDs=[...Object.keys(items),...Object.keys(area)]
  const code=allIDs.includes(focus)?focus:'NCM-26'
  const label=id=>id+' · '+(items[id]||area[id])[0]
  const choice=id=>go('nc/'+id,label(id))
  const status=id=>items[id]?.[9]||area[id][6]
  const relations=id=>isTitle(id)?area[id][7]:(links[id]||[])
  const endBefore=id=>items[id]?.[6]&&items[id][6]<'2026-12-26'
  function sketch(id){
   const v=items[id],poly=geo.get(id)
   if(!v&&!poly)return '<p>Outline withheld pending geometry review. No spatial comparisons.</p>'
   const a=poly?.flat()||[],xs=a.map(x=>x[0]),ys=a.map(x=>x[1])
   const cx=v?v[10]:(Math.min(...xs)+Math.max(...xs))/2
   const cy=v?v[11]:(Math.min(...ys)+Math.max(...ys))/2
   const metres=v?6500:Math.max(350,Math.max(...xs)-Math.min(...xs),(Math.max(...ys)-Math.min(...ys))*1.5)*1.19
   const px=x=>+(164+(x-cx)*328/metres).toFixed(2)
   const py=y=>+(110-(y-cy)*328/metres).toFixed(2)
   const matches=new Set(relations(id))
   const visible=(x,y)=>Math.abs(x-cx)<metres*.5&&Math.abs(y-cy)<metres*.334
   let land='',hit='',dots=''
   for(const [key,rings] of paths){
    const main=key===id||matches.has(key)
    if(!main&&!rings.some(r=>r.some(p=>visible(...p))))continue
    const path=rings.map(r=>'M'+r.map(p=>px(p[0])+','+py(p[1])).join('L')+'Z').join('')
    const paint=main?'#ffd286':key.startsWith('C2')?'#64ded6':'#918eb7'
    const tag='<path d="'+path+'" stroke="'+paint+'" fill="'+paint+'" fill-rule="evenodd" fill-opacity="'+(main?.18:.055)+'" stroke-width="'+(main?1.45:.63)+'"><title>'+esc(label(key))+'</title></path>'
    if(main)hit+=tag
    else land+=tag
   }
   for(const [key,t] of Object.entries(items)){
    const x=t[10],y=t[11]
    if(!visible(x,y)||key===id)continue
    dots+='<circle cx="'+px(x)+'" cy="'+py(y)+'" r="'+(matches.has(key)?3:1.8)+'" fill="'+(matches.has(key)?'#ffd286':'#b7cadb')+'"><title>'+esc(label(key))+'</title></circle>'
   }
   const ruler=metres>5500?1000:metres>1900?500:metres>650?100:50
   return '<svg viewBox="0 0 328 220" aria-label="Survey plan, north up" role="img" style="display:block;margin:.6em 0;background:#091823;width:100%;border:1px solid #386071">'+
    '<path d="M0 55H328M0 110H328M0 165H328M82 0V220M164 0V220M246 0V220" stroke="#84aaaf20"/>'+land+hit+dots+
    (v?'<circle cx="164" cy="110" r="8" stroke="white" fill="none"/><circle cx="164" cy="110" r="4" fill="#ffc65b"/>':'')+
    '<path d="M306 40V18l-4 8m4-8l4 8M13 200v5h'+Math.round(ruler*328/metres)+'v-5" stroke="white" fill="none"/>'+
    '<g font-family="sans-serif" font-size="10" fill="white"><text x="302" y="14">N</text><text x="13" y="195">'+ruler+' m</text></g></svg>'+
    '<small>Lambert NC · gold shows selection and containment. Teal shows concessions, violet expired titles. Dots include context sites. Metre-rounded sketch. A title boundary does not locate the excavation.</small>'
  }
  $('shBody').innerHTML='<h3>New Caledonia · sites and titles</h3><p>Compare reported locations with the cadastre. An overlap can suggest what to check next. It cannot establish a shared identity or date.</p><div id="shFilters">'+
   pick('shKind','Inventory',[['','All six layers'],...Object.entries(group)],dataset(code))+
   query('Name, commune, reference or ID')+
   pick('shGate','Check',[['','All decisions'],['join','Spatial matches'],['yb','Yearbook links'],['old','Quarry end before 26 Dec 2026'],['mapped','On globe'],['check shoreline','Check shoreline'],['review','Check title geometry'],['context only','Historical context only']])+
   '</div>'+box+'<p>Gouvernement de la Nouvelle-Calédonie · DIMENC / SMC, Cadastre minier de Nouvelle-Calédonie and Fonds Nickel, 2018. '+link(repo+'NC-sites.csv','Sites')+' · '+link(repo+'NC-titles.csv','Title ledger')+'</p>'
  list(allIDs,(id,q)=>{
   const r=$('shGate').value,s=$('shKind').value
   if(s&&s!==dataset(id))return false
   if(r&&!(r==='join'?relations(id).length:r==='yb'?items[id]?.[8]:r==='old'?endBefore(id):r===status(id)))return false
   return !q||normalize(id+' '+(items[id]||area[id]).join(' ')).includes(q)
  },label,id=>{
   const k=dataset(id),v=items[id],pair=relations(id)
   const src=sources[k]+'/query?where='+idKey(k)+'%3D'+id.split('-')[1]+'&outFields=*&outSR=4326&f=pjson'
   const ref='<small>'+esc(group[k])+' · '+esc(idKey(k))+' '+id.split('-')[1]+' · '+esc(status(id))+'</small>'
   const edges=isTitle(id)?Object.keys(d.edges).filter(ref=>d.edges[ref].includes(id)):(d.edges[id]||[])
   const nearby=(edges.length?'<h3>Boundary review</h3><p>Within one metre of a title edge. Excluded from containment. Both adjacent titles stay open for review.</p>'+edges.map(choice).join(' '):'')+'<h3>'+(isTitle(id)?'Reported points inside':'Title polygons containing this point')+'</h3>'+(pair.length?pair.map(choice).join(' '):'<p>No confirmed containment among the accepted polygons.</p>')
   if(!v){
    const [name,kind,no,place,start,end]=area[id]
    return '<h3>'+esc(name||id)+'</h3>'+ref+'<p>'+esc([place,kind,no].filter(Boolean).join(' · '))+'</p><p>'+esc([start,end].filter(Boolean).join(' to '))+'</p>'+link(src,'Source polygon')+sketch(id)+(geo.has(id)?nearby:'')
   }
   const [name,place,state,material,num,begin,end,note,facility,flag]=v
   return '<h3>'+esc(name)+'</h3>'+ref+'<p>'+esc([place,state,material,facility?'Cobalt':''].filter(Boolean).join(' · '))+'</p><p>'+esc([num,begin,end].filter(Boolean).join(' · '))+'</p>'+
    (endBefore(id)?'<p class="gold">Listed end precedes 26 Dec 2026. Renewal and current extraction are unknown.</p>':'')+
    '<small>'+esc(note)+'</small>'+
    (facility?'<p>'+esc(facility)+' · 2024 USGS report · '+(id==='NCM-26'?'inactive':'assumed active')+'</p>':'')+
    (flag==='mapped'?go('map/'+id,'Open on globe ↗'):flag==='check shoreline'?'<p>Held outside the generalized coastline pending confirmation.</p>':flag==='context only'?'<p>The name does not explicitly identify a mine or quarry. These records can include prospecting tracks, access routes and erosion sites.</p>':'<p>Processing location, excluded from extraction points.</p>')+
    (id==='NCM-26'?go('cagou','Cagou pit · growth sequence ↗'):'')+link(src,'Service row')+sketch(id)+nearby
  },code)
 }
 function coasts(d){
  $('shBody').innerHTML='<h3>Which quarries can we place?</h3><p>San Marino · historic stone extraction. Modern uses help locate two sites. No working boundary is known.</p>'+
   d.titano.map(r=>'<article><b>'+esc(r.name)+'</b><p>'+esc(r.work)+' · '+esc(r.point)+'</p>'+link(r.guide,r.locator)+' · '+link(r.source,'Site reference')+(r.lat?'<p>'+go('map/'+r.id,'Open '+r.id+' ↗')+'</p>':'')+'</article>').join('')+
   '<article><b>Wallis and Futuna</b><p>The 2010 review used earlier maps and territorial feedback. Its coordinate note and the published X and Y fields disagree. Under a trial UTM 1S conversion, all 12 positions fall on the detailed island map. Two basalt records sit just 3.6 m apart and a third ID describes crushing. The original grid and two site identities still need verification. No pins added.</p>'+link('https://infoterre.brgm.fr/rapports/RP-59237-FR.pdf#page=113','BRGM · Tables 19–20')+' · '+link(repo+'Wallis-review.csv','12 leads · indexed text only')+'</article>'
 }
 function stages(d,site){
  return d.growth.filter(r=>r.deposit===site).map(r=>'<article><small>'+esc(r.id+' · '+r.evidence)+'</small><b>'+esc(r.earlier)+' → '+esc(r.later)+'</b><p>'+esc(r.observation)+'</p>'+link(r.url,'PDF '+r.page+' · '+r.anchor)+'</article>').join('')
 }
 function britain(d,focus){
  const rows=Object.values(d.book),current=d.book[focus]||d.book.GBR0030
  const risk=r=>r.site&&r.status==='Assumed active'&&r.bgs_status!=='Active'
  const book='https://www.bgs.ac.uk/mineralsuk/download/directory-of-mines-and-quarries-2020/?wpdmdl=486'
  $('shBody').innerHTML='<h3>BritPits · does the yearbook identify the working?</h3>'+
   '<p>264,550 service entries reduce to 258,700 BGS references. The mine directory maps 142,650 with working names or reviewed links. '+fmt(d.stats['context only'])+' names need more context, '+fmt(d.stats['other use'])+' suggest other uses and '+fmt(d.stats['check jurisdiction or shoreline'])+' need a shoreline or jurisdiction check.</p>'+
   '<small>'+esc(d.credit)+' · '+link('https://www.bgs.ac.uk/datasets/britpits/','Open index')+' · '+link('https://github.com/Syntaxswine/mineral-globe/raw/main/Vugg-BritPits.csv.gz','All references · CSV.gz')+'</small>'+
   '<p>Check all 449 UK yearbook IDs. The 84 placements match a name, settlement, operator and directory grid. A change of status does not erase a location.</p>'+
   '<div id="shFilters">'+query('Name, operator, product, BGS or USGS ID')+
   pick('shGate','Link evidence',[['','All decisions'],['risk','Assumed active but index differs'],...options(rows.map(r=>r.decision))])+'</div>'+box+
   '<p>'+link(repo+'British-yearbook.csv','Review table')+'</p>'
  list(rows,(r,q)=>normalize(Object.values(r).join(' ')).includes(q)&&(!$('shGate').value||($('shGate').value==='risk'?risk(r):$('shGate').value===r.decision)),
    r=>r.yearbook_name+' · '+r.facility,r=>{
     const ids=r.grid_references.split('|').filter(Boolean)
     const page=r.pdf_page||r.directory_checks.split('.')[0]
     return '<h3>'+esc(r.yearbook_name)+'</h3><p>'+esc(r.operator)+'<br>'+esc(r.commodity.replaceAll('|',' · '))+'</p>'+
      '<p>'+esc(r.facility+' · '+r.status)+' · '+link('https://doi.org/10.5066/P1KEQASH','USGS 2024')+'</p>'+
      '<small>'+esc(r.entry_ids.replaceAll('|',' · '))+'</small>'+
      '<h3>'+esc(r.decision)+'</h3><p>'+fmt(r.index_name_count)+' normalized index name matches · '+ids.length+' candidate references in printed grid cells</p>'+
      (ids.length?'<p>BGS '+esc(ids.join(' · '))+'</p>':'')+
      (page?link(book+'#page='+page,'2020 directory · PDF page.column '+r.directory_checks.replaceAll('|',', ')):'')+
      (r.site?'<p>'+esc(r.operator_check)+' · '+(r.grid_cell_m===1?'Irish grid pair agrees exactly':'Inside the printed 100 m grid square')+'</p>'+
          '<p class="'+(risk(r)?'gold':'')+'">BGS · '+esc(r.bgs_status)+'<br>USGS · '+esc(r.status)+'</p>'+
          (risk(r)?'<small>Check the dates and operating reports before inferring activity.</small>':'')+go('map/'+r.site,'Open '+r.site+' ↗'):'<p>Location held. A missing exact match can reflect another spelling or edition.</p>')+
      (r.facility==='GBR0030'?go('pennines/17','Compare Rogerley inclusions ↗'):'')
    },current)
 }
 function pennineChart(d,site){
  const pts=d.ratios.filter(r=>!site||r.sample===site)
  const colors={NQ1011:'#82d7cb',NQ1040:'#acbcff'}
  const px=v=>v===0?51:85+50*Math.log10(v/.001)
  const txt=(x,y,t,c='#c4d5df')=>'<text x="'+x+'" y="'+y+'" font-size="10" fill="'+c+'" text-anchor="middle">'+esc(t)+'</text>'
  const groups=['Mg','Mn','Fe','Cu','Zn','Sr','Ba','Pb']
  const keys=[0,.001,.01,.1,1,10]
  let svg=keys.map(v=>txt(px(v),16,String(v))+'<path d="M'+px(v)+' 23v200" stroke="#97b8c14a"/>').join('')
  let rows='',inside=[],high=[],low=[]
  groups.forEach((element,j)=>{
   const y=37+24*j,A=pts.filter(t=>t.element===element),v=A.map(r=>r.observed_ratio),x=A[0]?.model_ratio
   svg+=txt(19,y+3,element+'/K')+'<path d="M43 '+y+'H292" stroke="#97b8c126"/>'
   if(!v.length)return
   const a=Math.min(...v),b=Math.max(...v)
   ;(x<a?low:x>b?high:inside).push(element)
   svg+='<path d="M'+px(a)+' '+y+'H'+px(b)+'" stroke="#badacf" stroke-width="1.8"/>'+
    A.map(r=>'<circle cx="'+px(r.observed_ratio)+'" cy="'+(y+(r.sample==='NQ1011'?3:-3))+'" r="2.8" fill="'+colors[r.sample]+'"><title>Row '+r.row+' · '+r.observed_ratio+'</title></circle>').join('')+
    '<path d="M'+px(x)+' '+(y-5)+'l5 5-5 5-5-5Z" fill="#ffcf62"><title>Model · '+x+'</title></path>'
   const f=n=>Number(n.toPrecision(3))
   rows+='<tr><th>'+element+'/K</th><td>'+v.length+'</td><td>'+f(a)+(a===b?'':'–'+f(b))+'</td><td>'+f(x)+'</td></tr>'
  })
  return '<p><span style="color:#acbcff">● Hilton</span> · <span style="color:#82d7cb">● Rogerley</span> · <span style="color:#ffcf62">◆ Vugg</span></p>'+
    '<svg viewBox="0 0 310 224" role="img" aria-label="Fluorite inclusion mass ratios relative to potassium and model values. See the table for values." style="width:100%;display:block;background:#11232e">'+svg+'</svg>'+
    '<small>Log scale with zero shown separately. Each dot uses two numbers from one analysis. Lines span the observations, without error bars.</small>'+
    '<table><tr><th>Ratio</th><th>n</th><th>Observed</th><th>Vugg</th></tr>'+rows+'</table>'+
    (inside.length?'<p>Model inside the observed span · '+inside.join(', ')+'</p>':'')+
    '<p>Model above · '+high.join(', ')+'<br>Model below · '+low.join(', ')+'</p>'+
    '<small>All relative to K. Non-detections and interference are omitted. A range can span a model value without a close individual match. The analyses do not identify the initial fluid or a reaction path.</small>'
 }
 function pennines(focus){
  const d=pennineStudy,rows=d.samples
  const cite=(page,text)=>link(d.pdf+'#page='+page,text)
  const tr=(key,val)=>'<tr><th>'+esc(key)+'</th><td>'+esc(String(val))+'</td></tr>'
  const amount=v=>v==='n.d.'?'not detected':v==='n.a.'?'not analysed':v.startsWith('m.i')?'matrix interference':v+' ppm'
  $('shBody').innerHTML='<h3>North Pennines · trapped fluids</h3>'+
   '<p>Bouch et al. · 29 laser ablation analyses. Select a table row to compare its sodium conversion and trace metals. An ordinal identifies the printed row. No crystal generation or individual droplet ID is supplied.</p>'+
   '<div id="shFilters">'+query('Sample, host or mine')+pick('shGate','Evidence',[['','All rows'],['problem','Sodium basis differs'],['Fluorite','Fluorite · compare recipe'],['Quartz','Quartz'],['Barite','Barite']])+'</div>'+box+
   '<h3>Does the recipe fit either mine?</h3>'+pick('pnSite','Fluorite population',[['','Both mines · eight rows'],['NQ1040','Hilton · five rows'],['NQ1011','Rogerley · three rows']])+'<div id="pnChart"></div>'+
   '<p>Next test · measure potassium and metals in growth zones with known order at each mine. This could distinguish an earlier fluid from later mixing.</p>'+
   '<h3>Growth textures at separate sites</h3><p>Repeated cycles can reverse a local order. The images have no demonstrated link to the individual analytical rows.</p>'+
   [...new Set(d.growth.map(g=>g.site))].map(name=>'<details><summary>'+esc(name)+'</summary>'+d.growth.filter(g=>g.site===name).map(g=>'<article><b>'+esc(g.previous+' → '+g.next)+'</b><p>'+esc(g.note)+'</p>'+cite(g.caption,'Caption '+g.figure)+' · '+cite(g.plate,'Plate '+g.figure)+'</article>').join('')+'</details>').join('')+
   '<p>'+link(repo+'Pennine-fluids.csv','Measurements')+' · '+link(repo+'Pennine-growth.csv','Textures')+' · '+link(repo+'Pennine-ratios.csv','Ratios')+'</p>'
  $('pnSite').onchange=()=>{$('pnChart').innerHTML=pennineChart(d,$('pnSite').value)}
  $('pnSite').onchange()
  list(rows,(r,q)=>normalize([r.sample,r.host,r.locality,r.sample==='NQ1011'?'Rogerley':''].join(' ')).includes(q)&&(!$('shGate').value||($('shGate').value==='problem'?r.basis_conflict:r.host===$('shGate').value)),
    r=>'Row '+r.row+' · '+r.sample+' · '+r.host,r=>{
     const ratios=d.ratios.filter(t=>t.row===r.row)
     return '<h3>'+esc(r.locality+' · '+r.host)+'</h3>'+cite(22,'Table 3 · row '+r.row)+' · '+cite(6,'Method')+
     '<p>193 nm laser · Agilent 7500c ICP-MS'+(r.reaction_cell?' · starred reaction cell run':'')+'. The authors estimated sodium by microthermometry and used it to calibrate the other elements.</p>'+
     (r.sample==='NQ1011'?'<p>Table 1 spells this Rogerley. The study grid is about 376 m from the mine index point and 85 m from a quarry point. Neither locates the specimen.</p>'+cite(20,'Table 1')+go('gb/GBR0030','Rogerley yearbook ↗')+go('map/BGP-5940','Nearby quarry ↗'):'')+
     '<h3>Check the Na/K mass ratio</h3><table>'+tr('Sodium wt%',r.Na_wt_pct)+tr('Printed estimate',fmt(r.Na_ppm)+' ppm')+tr('wt% × 10,000',fmt(r.from_wt_ppm)+' ppm')+tr('Printed Na/K',r.Na_K)+tr('From printed ppm',r.printed_ppm_over_K)+tr('From wt%',r.wt_ppm_over_K)+'</table>'+
     (r.basis_conflict?'<p class="gold">All eight Small Cleugh rows agree with 77,500 ppm within ratio rounding. Each printed estimate is 75,000 ppm. Calibration remains uncertain. No values rescaled.</p>':'')+
     '<table>'+d.elements.map(k=>tr(k,amount(r[k]))).join('')+'</table>'+
     (r.host==='Fluorite'?'<h3>Reactivated fluorite vein</h3><p>A regional comparison to the archived Vugg starting values. Same-row ratios to K cancel a shared concentration scale. Timing, evolution and trapping remain unresolved.</p>'+
       '<table><tr><th>Ratio</th><th>Inclusion</th><th>Model</th></tr>'+ratios.map(t=>'<tr><th>'+t.element+'/K</th><td>'+Number(t.observed_ratio.toPrecision(4))+'</td><td>'+Number(t.model_ratio.toPrecision(4))+'</td></tr>').join('')+'</table>'+
       '<small>Numerical pairs only. '+link(repo+'broth-audit.csv','Initial values · '+d.revision.slice(0,7))+'</small>':'<p>This host is outside the fluorite comparison.</p>')
    },rows[(+focus||17)-1])
 }
 function cagou(d){
  $('shBody').innerHTML='<h3>Cagou · formerly pit 207</h3><p>The authors locate a collapse breccia at this pit on Koniambo. The centre marker is a reference for the mining operation only.</p>'+go('nc/NCM-26','Koniambo centre and title ↗')+
   link(d.cagouURL+'#page=7','Figure 3 · pit and former number')+stages(d,'Cagou')+
   '<h3>Why there is no broth here</h3><p>The authors describe tiny single-phase inclusions. The temperature discussion uses this texture and oxygen isotopes. No directly measured inclusion salinity or dissolved composition follows.</p>'+link(d.cagouURL+'#page=17','Interpretation · PDF 17')
 }
 function dzhida(d,focus){
  const rows=d.dzhida,thermal=d.thermal
  $('shBody').innerHTML='<h3>Dzhida · what does Ca/Na mean?</h3><p>Each line averages two water extractions from quartz. The Agilent 4100 MP-AES measured the bulk extract. No single trapped droplet or growth stage is identified.</p>'+
   '<div id="shFilters">'+query('Sample, specimen or deposit')+'</div>'+box+'<p>'+link(repo+'Dzhida-extracts.csv','Ratio audit')+' · '+link(repo+'Dzhida-thermal.csv','Thermal table')+'</p>'
  list(rows,(r,q)=>normalize([r.sample,r.specimen,r.deposit].join(' ').replace(/[‐−]/g,'-')).includes(q.replace(/[‐−]/g,'-')),r=>r.deposit+' · '+r.specimen+' / '+r.sample,r=>{
   const cite=(p,l)=>link(d.dzhidaURL+'#page='+p,l)
   const form=(v,k)=>'<tr><th>'+v+'</th><td>'+esc(String(k))+'</td></tr>'
   const matches=thermal.filter(t=>t.deposit===r.deposit)
   return '<h3>'+esc(r.specimen)+' · '+esc(r.sample)+'</h3>'+cite(22,'Table 7 · row '+r.row)+' · '+cite(5,'Method')+
    (r.row>=8?'<p class="gold">Khol-25 appears twice with different sample numbers and compositions. Keep both.</p>':'')+
    '<p>Mean reported wt.%</p><table>'+['Fe','Ca','Mg','Na','K'].map(k=>form(k,r[k])).join('')+'</table>'+
    '<h3>Three readings of one ratio</h3><table>'+form('Printed Ca/Na',r.Ca_Na_printed)+form('Mass',r.mass)+form('Moles',r.moles)+form('Charge equivalents',r.equivalents)+'</table>'+
    '<p>Equivalent ratio range '+r.eq_low+'–'+r.eq_high+' if Ca and Na were rounded to 0.01. This is a rounding test, not analytical uncertainty.</p>'+
    '<small>Ca ÷ Na × (22.98976928 ÷ 40.078) × 2, assuming Ca²⁺ and Na⁺. All nine fit this convention within rounding. None fit mass or mole ratios. The authors do not define the ratio basis here.</small>'+
    '<h3>'+r.deposit+' · separate trapping groups</h3><p>Table 6 does not assign a specimen number. Keep these groups separate from the bulk reading.</p>'+
    matches.map(t=>'<details><summary>'+esc(t.host+' · '+t.type+' · '+(t.NaCl_eq_wt_pct?t.NaCl_eq_wt_pct+' wt.% NaCl eq.':'salinity absent'))+'</summary><p>'+esc('Th '+t.Th_C+' °C · ice '+(t.ice_C||'–')+' · eutectic '+(t.eutectic_C||'–')+' · solid '+(t.solid_C||'–')+' °C')+'</p><small>'+esc(t.salt_systems||'Salt system not assigned')+'</small></details>').join('')+
    '<p>Preserve the printed signs and bounds. Several salt formulas and endpoints look incomplete. No silent correction.</p>'+cite(18,'Table 6 · read the original')+
    '<h3>Local growth evidence</h3>'+stages(d,r.deposit)+'<p>Across deposits, the earlier ordering on page 2 differs from the authors’ near-simultaneous interpretation on page 22.</p>'+cite(2,'Earlier scheme')+' · '+cite(22,'Discussion')
  },rows[Number(focus)-1]||rows[0])
 }
 function askar(d){
  const [q,l]=d.labels
  const offset=Math.round(Math.hypot(q.easting-l.easting,q.northing-l.northing))
  const x=e=>125+(e-460000)/16,y=n=>28+(2880000-n)/16
  const point=(a,name,color)=>'<circle cx="'+x(a.easting)+'" cy="'+y(a.northing)+'" r="4" fill="'+color+'"/><text x="'+(x(a.easting)+10)+'" y="'+(y(a.northing)+3)+'">'+name+'</text>'
  $('shBody').innerHTML='<h3>When a quarry becomes a landfill</h3><p>The Askar landfill occupies quarry ground. A 2017 survey labels another quarry about '+fmt(offset)+' m south of the landfill label. The two references may cover more than one pit or parts of the same operation.</p>'+
   '<svg id="bhDiagram" viewBox="0 0 310 257" role="img" aria-label="The landfill label lies north of the quarry. The company marker lies 308 metres from the southern label.">'+
    '<path d="M0 28H310M0 90.5H310M0 153H310M0 215.5H310M125 0V253" stroke="#597080" opacity=".5"/>'+
    '<text x="10" y="15">North ↑</text><text x="9" y="87">2879 km N</text><text x="126" y="247">460 km E</text>'+
    d.labels.map(a=>'<rect x="'+(x(a.easting)-a.text_width_m/32)+'" y="'+(y(a.northing)-a.text_height_m/32)+'" width="'+a.text_width_m/16+'" height="'+a.text_height_m/16+'" fill="#7edacc33"/>').join('')+
    point(l,'Askar landfill','#88e7d9')+point(q,'Quarry','#88e7d9')+point({easting:459824,northing:2876864},'Company pin','#ffcd60')+
    '<path d="M12 229h62.5" stroke="#fff" stroke-width="2"/><text x="13" y="244">1 km</text></svg>'+
    '<small>UTM 39N · The shading is the space occupied by the printed words. No lease, face or landfill perimeter is implied.</small>'+
    d.labels.map(a=>'<article><b>'+a.label+' · '+a.site+'</b><p>'+a.easting+' E · '+a.northing+' N<br>'+fmt(a.marker_offset_m)+' m to the company marker</p>'+go('map/'+a.site,'Find on globe ↗')+'</article>').join('')+
    link(q.url,'Environment Arabia · Fig. 3.2 ↗')+' · '+link(repo+'Bahrain-controls.csv','16 grid checks')+
    '<h3>Follow the records</h3>'+d.events.map(r=>'<article><b>'+esc(r.event)+' · '+esc(r.scope)+'</b><p>'+esc(r.note)+'</p>'+link(r.url,r.locator+' ↗')+'</article>').join('')+
    '<p>One source label now has coverage. The island-wide quarry count remains unknown.</p>'
 }
 function oman(focus){
  const d=omanStudy,calc=focus==='calcite',thermal=focus==='thermal',n=Number(focus)||1
  const groups=[...new Set(d.chemistry.map(r=>r.group))]
  const selected=groups[n-1],rows=d.chemistry.filter(r=>r.group===selected)
  const a=rows[0],t=d.thermal[a.thermal_context-1]
  const sources='<p>'+link(d.reference,'Richter & Diamond (2022)')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+link(d.archive,'Supplement 4 ↗')+'</p>'
  const switcher='<nav>'+go('oman','Bani Umar North',!calc&&!thermal)+go('oman/thermal','Oman and Cyprus · 37 rows',thermal)+go('oman/calcite','Wadi Bani Awf · calcite',calc)+'</nav>'
  const seq=site=>d.growth.filter(r=>r.site===site).map(r=>'<article><b>'+esc(r.earlier)+' → '+esc(r.later)+'</b><p>'+esc(r.limit)+'</p><small>'+esc(r.sample)+' · '+link(r.source,r.locator)+'</small></article>').join('')
  const th=v=>String(v).replace('^{1}','¹').replace('^{2}','²')
  const wrap=body=>{$('shBody').innerHTML=switcher+'<section id="omPane">'+body+'</section>'}
  if(calc){
   wrap('<h3>Why is the later water hotter?</h3><p>Wadi Bani Awf, Oman · a different study and host. Primary inclusions formed with calcite. Secondary inclusions follow fractures. Compare their homogenization temperatures.</p>'+
    pick('omSample','Show sample',[['','All three samples'],...[15,17,20].map(i=>['AS_20_'+i,'AS_20_'+i])])+'<div id="omBins"></div>'+
    '<small>Ten-degree bins read from Fig. 8. Summary temperatures are the authors’ values across all samples. Endpoints and individual readings cannot be recovered exactly from the bars.</small>'+
    '<p>One final ice melt at −1 °C gives 1.7 wt% NaCl equivalent in a binary model. A eutectic observation at −58 to −55 °C suggests calcium chloride too. Neither observation is assigned here to a specific sample, bin or event.</p>'+
    '<p>Linkam THMS 600 · accuracy ±0.2 °C below zero, ±2 °C above. The individual table S4 remains unchecked.</p>'+
    link(d.paper+'#page=11','Scharf et al. (2025) · §4.7')+' · '+link(d.paper+'#page=12','Histogram ↗')+' · '+link(repo+'Oman-bins.csv','Counts')+
    '<h3>Veins cutting veins</h3>'+seq('Wadi Bani Awf'))
   $('omSample').onchange=()=>{
    const hits=d.bins.filter(r=>!$('omSample').value||r.sample===$('omSample').value)
    const colors={AS_20_15:'#ee9b9d',AS_20_17:'#ffd971',AS_20_20:'#7fd9d4'}
    let boxes=''
    const sum=rs=>rs.reduce((s,r)=>s+r.count,0)
    for(const lo of new Set(hits.map(r=>r.bin_start_C))){
     let j=0
     for(const r of hits.filter(z=>z.bin_start_C===lo)){
      boxes+='<rect x="'+(19+(lo-120)*1.83)+'" y="'+(100-32*(j+r.count))+'" width="16" height="'+32*r.count+'" fill="'+colors[r.sample]+'"><title>'+r.sample+' · '+lo+'–'+(lo+10)+' °C · '+r.count+'</title></rect>'
      j+=r.count
     }
    }
    $('omBins').innerHTML='<p>'+['Primary','Secondary'].map(s=>s+' · '+sum(hits.filter(z=>z.origin===s))).join('　')+'</p>'+
     '<svg viewBox="0 0 310 133" role="img" aria-label="Th by sample. Values below."><text x="20" y="16">Primary · 142 °C</text><text x="162" y="16">Secondary · 225 °C</text>'+
      '<path d="M15 36H302M15 68H302M15 100H302M145 26V109" stroke="#516776"/><text x="3" y="40">2</text><text x="3" y="72">1</text>'+boxes+
      [120,150,180,210,240,270].map(v=>'<text text-anchor="middle" x="'+(18+(v-120)*1.83)+'" y="119">'+v+'</text>').join('')+'</svg>'+
     '<table><tr><th>Sample</th><th>Th bin °C</th><th>Count</th></tr>'+hits.map(r=>'<tr><th style="color:'+colors[r.sample]+'">'+r.sample+'</th><td>'+r.bin_start_C+'–'+r.bin_end_C+'</td><td>'+r.count+'</td></tr>').join('')+'</table>'
   }
   $('omSample').onchange()
   return
  }
  if(thermal){
   wrap('<h3>Which generation trapped it?</h3><p>Table 4 · reported thermal ranges. A row can summarize multiple inclusions. A star on a sample marks Cyprus.</p>'+
    '<div id="shFilters">'+query('Sample, host or stage')+pick('omPlace','Region',[['','Both'],['Oman','Oman'],['Cyprus','Cyprus']])+
    pick('omHost','Inclusion host',[['','Any'],...options(['Epidote','Quartz','Calcite'])])+'</div>'+box+
    '<p>NaCl equivalent comes from phase changes. A dash remains unreported. P, PS and S mean primary, pseudosecondary and secondary. Hom and Het describe trapping. PEM indicates possible change after trapping.</p>'+
    '<h3>Read the mineral sequence</h3><small>Regional columns in publication order. They do not place every mineral at the same outcrop. Quartz tones refer to cathodoluminescence. Blank cells carry no inference of absence.</small>'+
    ['Oman','Cyprus'].map(area=>{
     const p=d.stages.filter(r=>r.region===area)
     return '<details><summary>'+area+' · '+(area==='Oman'?'Semail':'Troodos')+'</summary>'+
      [...new Set(p.map(r=>r.order_column))].sort().map(j=>{
       const subset=p.filter(r=>r.order_column===j)
       return '<p><b>'+j+' · '+esc(subset[0].stage)+'</b><br>'+subset.map(r=>esc(r.mineral)+(r.mark==='present'?'':' ('+r.mark+')')).join(', ')+'</p>'
      }).join('')+seq(area==='Oman'?'Semail':'Troodos')+link(p[0].source,'Table '+(area==='Oman'?2:3))+'</details>'
    }).join('')+sources)
   list(d.thermal,(r,q)=>normalize([r.sample,r.stage,r.host].join(' ')).includes(q)&&
      (!$('omPlace').value||r.region===$('omPlace').value)&&(!$('omHost').value||r.host===$('omHost').value),
    r=>r.row+' · '+r.sample+' · '+r.host,
    r=>'<h3>'+esc(r.region+' · '+r.stage)+'</h3><p>'+esc(r.context+' · '+r.host+' · '+r.origin+' · '+r.trapping)+'</p>'+
     '<table>'+[['Phases',r.phases],['Vapour fraction',r.vapour_fraction],['Melting °C · '+r.transition,th(r.melting_C)],['wt% NaCl eq.',r.salinity_wt_NaCl_eq],['Th °C · '+r.mode,th(r.Th_C)]].map(([k,v])=>'<tr><th>'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</table>'+
     (r.note?'<p class="gold">'+esc(r.note)+'</p>':'')+link(r.source,r.locator+' ↗')+' · '+link(repo+'Oman-thermal.csv','Thermal rows'),d.thermal[1])
   return
  }
  const ratio=group=>{
   const read=el=>Number(d.chemistry.find(r=>r.group===group&&r.element===el).central)
   return read('K')/read('Na')
  }
  wrap('<h3>Four fluids in one quartz sample</h3><p>Bani Umar North, Oman · LR17-BUN-Ta. The early brine and vapour coexist. Spilite and epidosite alteration follow. Choose a population to inspect its chemistry.</p>'+
   '<nav>'+groups.map((s,i)=>go('oman/'+(i+1),s,i===n-1)).join('')+'</nav>'+
   '<div id="omPanel"><h3>'+selected+' · '+a.count+' inclusions</h3>'+
   '<table><tr><th>Table 4 · wt% NaCl equivalent</th><td>'+t.salinity_wt_NaCl_eq+'</td></tr><tr><th>Table 5 · wt% total dissolved solids</th><td>'+a.TDS_wt_pct+'</td></tr>'+
   '<tr><th>Table 4 · transition °C</th><td>'+(t.mode==='unset'?'Unreported':th(t.Th_C)+' '+t.mode)+'</td></tr><tr><th>Table 5 · temperature °C</th><td>'+a.temperature_C+'</td></tr></table>'+
   '<small>Compare populations only. Thermal row '+t.row+' cannot be paired inclusion by inclusion with Table 5. The authors mark the later two temperature ranges as pressure-based trapping estimates. ² marks partial homogenization with halite left over.</small>'+
   '<h3>Potassium relative to sodium</h3>'+groups.map(g=>'<div class="omRate"><span>'+g+'</span><span style="width:'+Math.round(230*ratio(g))+'%;background:'+(g===selected?'#ffcd67':'#6fc4c4')+'"></span><b>'+ratio(g).toFixed(3)+'</b></div>').join('')+
   '<small>K ÷ Na in mol/kg water. Each bar divides the two reported group values. These are molar ratios, unsuitable for direct comparisons with mass ratios.</small>'+
   '<h3>What was measured?</h3><p>LA-ICP-MS determined element ratios. The authors reconstructed concentrations using thermal and salt models. Raman supplied the CO₂ observations. Values below are group summaries.</p>'+
   '<table><tr><th>Field</th><th>mol/kg H₂O</th><th>1 SD</th></tr>'+rows.map(r=>'<tr><th>'+r.element+'</th><td>'+esc(r.central.replace(' ^{(Calc.)}',' (calc.)'))+'</td><td>'+esc(r.one_sd)+'</td></tr>').join('')+'</table>'+
   '<small>Dashes are unavailable. CO₂ is qualitative. Starred chloride uses charge balance. The authors discuss chloride balancing for brines too.</small>'+
   (n===4?'<p class="gold">Fe was below detection. The best reported limit is 7.0 × 10⁻⁴ mol/kg. The tabulated 4.0 × 10⁻⁶ is an equilibrium estimate at 300 °C. The Mg exponent is malformed in the HTML. Both are excluded from measured values. CO₂ was not detected.</p>':
   n===2?'<p class="gold">Li, B, Ca, Br and Ba each have just one detection among four vapour inclusions. Their individual identities are unavailable.</p>':'')+
   link(t.source,'Table 4 ↗')+' · '+link(a.source,'Table 5 ↗')+' · '+link(repo+'Oman-chemistry.csv','Cell register')+'</div>'+
   '<p>116 inclusions underlie the summaries. Individual signals and detection limits in the research supplement remain unchecked.</p>'+
   '<h3>Quartz generations</h3>'+seq('Bani Umar North')+sources)
 }
 function hebron(data,focus){
  const rows=data.rows, initial=rows.find(r=>r.site===focus)||rows.find(r=>r.site==='HBQ-63-096')
  const sheet='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Hebron-'
  const badge=r=>r.proposal|| (r.page===37?'Overview only':'No single plan match')
  function diagram(site){
   const all=site.page===37,local=all?rows:rows.filter(r=>r.page===site.page)
   const W=306,H=all?290:209
   const bounds=k=>[Math.min(...local.map(r=>r[k])),Math.max(...local.map(r=>r[k]))]
   const [x,X]=bounds('easting_m'),[y,Y]=bounds('northing_m')
   const scale=Math.min((W-40)/(X-x),(H-50)/(Y-y))
   const xx=r=>(W/2+(r.easting_m-(x+X)/2)*scale).toFixed(1)
   const yy=r=>((H-16)/2-(r.northing_m-(y+Y)/2)*scale).toFixed(1)
   const bar=all?2000:X-x>2100?500:250
   const palette={'Open space':'#74d8bd',Development:'#81afff','Overview only':'#bf9ce5','No single plan match':'#ff975f'}
   return '<svg id="hbPlot" role="img" aria-label="Quarry symbols in their relative UTM positions, north up. Selected point ringed in gold." viewBox="0 0 '+W+' '+H+'" style="display:block;width:100%;background:#0d1c27;border-radius:6px">'+
    [1,2,3,4,5].map(i=>'<path stroke="#24414b" stroke-dasharray="2 4" d="M'+i*51+' 0V'+(H-25)+'"/>').join('')+
    local.map(r=>'<circle fill="'+palette[badge(r)]+'" r="'+(all?1.55:3.1)+'" cx="'+xx(r)+'" cy="'+yy(r)+'"><title>'+r.site+' · '+badge(r)+'</title></circle>').join('')+
    '<circle fill="none" stroke="#ffd168" stroke-width="2" r="7" cx="'+xx(site)+'" cy="'+yy(site)+'"/>'+
    '<path stroke="#bce0e2" d="M13 '+(H-17)+'v4h'+(bar*scale).toFixed(1)+'v-4M286 26V9l-4 7m4-7 4 7" fill="none"/>'+
    '<g fill="#cbe6ea" font-size="11"><text x="'+(18+bar*scale)+'" y="'+(H-10)+'">'+bar+' m</text><text x="282" y="40">N</text></g></svg>'+
    '<small>Gold ring · selection. <span style="color:#74d8bd">Green · open space</span> and <span style="color:#81afff">blue · development</span> are proposals. Orange · unresolved. '+(all?'Purple · outside clusters. All 305 shown.':local.length+' symbols in this map, including any filtered out.')+'</small>'
  }
  $('shBody').innerHTML='<h3>Southern West Bank · limestone quarries</h3>'+
   '<p>305 symbols in a 2009/10 study. Two satellite dates place each map frame within 10 m of the other fit. The original symbol positions and their accuracy on the ground remain uncertain.</p>'+
   '<div id="shFilters">'+pick('hbArea','Area',all('All mapped areas',rows.map(r=>r.area)))+
   pick('hbProposal','Rehabilitation plan',all('Any proposal or gap',rows.map(badge)))+query('Area, HBQ reference or exact plan number')+'</div>'+box+
   '<details><summary>Why do the Injas counts differ?</summary><p>The text counts 97 within three clusters. Fig. 4.13.b has 110 symbols and Fig. 7.5.b describes 97 open-space and 13 development proposals inside. Its caption separately identifies 13 outside. Table 6.1 reports 292 across the whole study, 13 fewer than our count. Keep the disagreement visible.</p>'+
   '<p>Labels can repeat. Search 107 to compare Irbea and Beit Fajjar. The plan match uses the arrangement of symbols across each pair of maps. The survey does not establish operator identity, legal status or implementation.</p>'+
   link(data.source+'#page=148','Injas plan')+' · '+link(data.source+'#page=134','Table 6.1')+'</details><p>'+
   link(sheet+'quarries.csv','Map and plan matches')+' · '+link(sheet+'fit.csv','Seven map fits')+'</p>'
  list(rows,(r,q)=>(!$('hbArea').value||r.area===$('hbArea').value)&&(!$('hbProposal').value||badge(r)===$('hbProposal').value)&&
    (!q||normalize(r.area+' '+r.site).includes(q)&&!/^[0-9]+$/.test(q)||r.plan_label===q),
   r=>r.area+' · '+r.site,r=>{
    const m=data.controls.find(a=>a.map_page===r.page)
    return '<h3>'+r.site+' · '+r.area+'</h3>'+diagram(r)+
     '<p class="gold">'+badge(r)+(r.plan_label?' · label '+r.plan_label:'')+'</p>'+
     (r.plan_page?'<p>Candidate plan dot at ('+r.plan_x+', '+r.plan_y+'). Offset after alignment '+r.residual_px+' plan px. '+(r.plan_label?'Labels only identify a place on this plan.':'Label reading withheld.')+' '+link(data.source+'#page='+r.plan_page,'Plan · PDF '+r.plan_page)+'</p>':
       '<p>'+(r.page===37?'The overview is coarser. No individual rehabilitation decision was assigned.':'No one-to-one plan match. The quarry symbol also appears in the contour map.')+'</p>')+
     '<nav>'+go('map/'+r.site,'Locate on globe')+link(r.url,'Fig. '+r.figure+' · PDF '+r.page)+'</nav>'+
     '<small>Map pixel '+r.x+', '+r.y+' · from upper left. '+(r.page===37?'Photo on PDF page 35 shares this outline. ':'')+'UTM 36N · '+Math.round(r.easting_m)+' E, '+Math.round(r.northing_m)+' N. Frame shift '+Math.round(10*Math.hypot(m.oct_x-m.feb_x,m.oct_y-m.feb_y))+' m. Contains modified Copernicus Sentinel data (2017).</small>'
   },initial)
 }
 function halite(focus){
  const d=brineStudy,lake=focus==='core',i=(Number(focus)||1)-1
  const nav='<nav>'+d.groups.map((g,k)=>go('halite/'+(k+1),g.key,k===i&&!lake)).join('')+go('halite/core','Core 5017-1-A',lake)+'</nav>'
  const source=link(repo+'Halite-cells.csv','Cell register')+' · '+link(d.doi,'Weldeghebriel et al. 2020')
  if(lake){
   const rows=d.core.map((v,j)=>[j+1,...v]),stages=['MIS 7c','MIS 7a','MIS 5e','MIS 5c']
   const pairs=stages.map(stage=>[stage,rows.filter(t=>t[1]===stage)])
   $('shBody').innerHTML=nav+'<h3>Dead Sea · 1,745 inclusion rows</h3>'+
    '<p class="gold">Sound speed was measured. Density was derived at 25 °C and 1 atm. Sodium and magnesium are reconstructions using pore water and evaporation modelling.</p>'+
    '<table><tr><th>Stage</th><th>Rows</th><th>Sound speed · m/s</th></tr>'+
    pairs.map(([stage,rr])=>{const v=rr.map(t=>+t[4]);return '<tr><td>'+stage+'</td><td>'+rr.length+'</td><td>'+Math.min(...v)+'–'+Math.max(...v)+'</td></tr>'}).join('')+
    '</table><div id="shFilters">'+pick('hlStage','Marine isotope stage',[['','All stages'],...stages.map(s=>[s,s])])+query('Data row or exact depth in metres')+'</div>'+box+
    '<small>Guillerm et al. (2024) · PANGAEA 969418 · CC BY 4.0. Data rows preserve repeats. Core water is separate from the modern laser study.</small>'+
    '<p>'+link(d.pangaea,'Source data')+' · '+link(d.paper,'2023 reconstruction')+' · '+link(repo+'Halite-core.csv','Row register')+'</p>'
   list(rows,(r,q)=>(!$('hlStage').value||r[1]===$('hlStage').value)&&(!q||q===String(r[0])||q===r[2]),
     r=>'Row '+r[0]+' · '+r[1]+' · '+r[2]+' m',r=>'<h3>'+r[3]+' ka BP · '+r[2]+' m</h3><p>Measured '+r[4]+' m/s → density '+r[5]+' g/cm³</p>'+
      '<p>Modelled Na '+r[6]+' and Mg '+r[7]+' mmol/L. Relative volume '+r[8]+'.</p><p>Observed halite thickness '+r[12]+' m. Model '+r[9]+' m (−'+r[10]+', +'+r[11]+' m at 1σ).</p>'+
      '<small>Signed model outputs retained. Negative computed thickness is not an observed negative layer. Age and depth can repeat across rows.</small>')
   return
  }
  const g=d.groups[i],rows=d.laser.filter(t=>t[0]===g.key)
  $('shBody').innerHTML=nav+'<h3>'+g.site+'</h3><p>'+g.period+' · '+rows.length+' laser rows</p><p>'+g.growth+' '+g.locator+'</p>'+
   (i===3?'<p class="gold">23 stated, 22 transcribed. Both available readings jump from 15 to 17. Inclusion 16 is unresolved.</p>':'')+
   '<div id="shFilters">'+query('Inclusion number')+pick('hlDepth','Depth below halite surface',[['','All depth classes'],['S','Shallow'],['I','Intermediate'],['D','Deep']])+'</div>'+box+
   '<small>Mg is the internal standard. Sulfate is calculated from sulfur. Less-than signs preserve detection limits. The host contributes Na and K. Table 3 does not provide a sodium result.</small><p>'+source+'</p>'
  list(rows,(r,q)=>(!q||r[1]===q)&&(!$('hlDepth').value||r[3]===$('hlDepth').value),r=>r[0]+'_'+r[1]+' · '+r[2]+' µm',r=>{
   return '<h3>'+r[0]+'_'+r[1]+'</h3><small>'+r[2]+' µm · depth class '+r[3]+' · laser quality '+(r[4]?r[4]+' / 5':'4 or 5 stars, unresolved')+'</small>'+
   '<p class="gold">Mg fixed at '+r[5]+' mmol/kg H₂O · '+g.calibration+'</p>'+
   '<table><tr><th>Analyte</th><th>Inclusion</th>'+(i?'':'<th>Brine</th>')+'<th>Per kg H₂O</th></tr>'+
   d.columns.slice(1).map((field,j)=>{
    const [name,unit]=field.split('_')
    return '<tr><td>'+name+'</td><td>'+esc(r[j+6])+'</td>'+(i?'':'<td>'+(d.ICP[name]??'—')+'</td>')+'<td>'+(unit==='umol'?'µmol':'mmol')+'</td></tr>'
   }).join('')+'</table>'+
   (i?'':'<p>Brine shows selected same-site ICP-OES results. Dashes omit comparisons. K in the 12 rounded inclusion rows averages 210.8 vs 180 mmol/kg in water. Table 3 gives 12% error, §4.5 gives 15%. The rounded rows imply +17.1%.</p>')+
   link(d.pdf+'#page='+(i<2?41:42),'Table 3 · '+r[0]+'_'+r[1])
  })
 }
 function open(data,key,jump,back,sheet){
  const [area,...tail]=key.split('/')
  const focus=tail.join('/')
  display('Mines, licences and analytical records','<style>#shBook{overflow-wrap:anywhere}#shBook article{border-top:1px solid #8dcabc52;padding:10px 0;margin-top:10px}#shBook small,#shBook select,#shBook input{display:block;margin:6px 0}#shBook input,#shBook select{padding:7px;width:100%;min-width:0}#shBook summary{cursor:pointer}#shBook nav{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}#shBook button[aria-pressed=true]{color:#ffd888;border-color:#ffd888}#shBook table{font-size:12px;width:100%;text-align:left;margin:10px 0;border-collapse:collapse}#shBook tr{border-bottom:1px solid #92acb73b}#shBook td,#shBook th{padding:5px 2px}#shBook th{color:#a1ddd6}</style><section id="shBook">'+go('back','← Mine directory')+
   '<nav>'+Object.entries(titles).map(([k,t])=>go(k,t,k===area)).join('')+'</nav><div id="shBody"></div><p>'+link(repo+(['hebron','halite'].includes(area)?'Hebron':['askar','oman'].includes(area)?'From-Askar':['gb','pennines'].includes(area)?'BritPits':['nc','cagou','coasts','dzhida'].includes(area)?'Coasts':'Registers')+'.md','Methods and limits')+'</p></section>')
  if(area==='hebron')hebron(data.hebron,focus)
  if(area==='halite')halite(focus)
  if(area==='askar')askar(data.askar)
  if(area==='oman')oman(focus)
  if(area==='gb')britain(data.british,focus)
  if(area==='pennines')pennines(focus)
  if(area==='nc')ncView(data.coasts.nc,focus)
  if(area==='cagou')cagou(data.coasts)
  if(area==='coasts')coasts(data.coasts)
  if(area==='dzhida')dzhida(data.coasts,focus)
  if(area==='us')ms(data.msha,focus)
  if(area==='kg')kg(data.tien,focus)
  if(area==='growth')growth(data.tien)
  if(area==='fluid')fluid(data.tien,focus)
  if(area==='kumtor')kumtor(data.tien)
  $('shBook').onclick=e=>{
   const to=e.target.closest('[data-shelf]')?.dataset.shelf
   if(!to)return
   if(to==='back')return back()
   if(to.startsWith('map/'))return jump(to.slice(4))
   if(to.startsWith('sheet/'))return sheet(to.slice(6))
   open(data,to,jump,back,sheet)
  }
 }
 return {open,paint}
})()
