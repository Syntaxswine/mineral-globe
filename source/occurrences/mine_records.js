// One geographical reference, a map sheet, a licence and a reporting unit are different things.
const recordView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const titles={kg:'Kyrgyz licences',kumtor:'Kumtor',fluid:'Inclusion gas',growth:'Gold textures',us:'MSHA'}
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
 function open(data,key,jump,back,sheet){
  const [area,...tail]=key.split('/')
  const focus=tail.join('/')
  display('Mines, licences and analytical records','<style>#shBook{overflow-wrap:anywhere}#shBook article{border-top:1px solid #8dcabc52;padding:10px 0;margin-top:10px}#shBook small,#shBook select,#shBook input{display:block;margin:6px 0}#shBook input,#shBook select{padding:7px;width:100%;min-width:0}#shBook summary{cursor:pointer}#shBook nav{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}#shBook button[aria-pressed=true]{color:#ffd888;border-color:#ffd888}#shBook table{font-size:12px;width:100%;text-align:left;margin:10px 0;border-collapse:collapse}#shBook tr{border-bottom:1px solid #92acb73b}#shBook td,#shBook th{padding:5px 2px}#shBook th{color:#a1ddd6}</style><section id="shBook">'+go('back','← Mine directory')+
   '<nav>'+Object.entries(titles).map(([k,t])=>go(k,t,k===area)).join('')+'</nav><div id="shBody"></div><p>'+link(repo+'Registers.md','Methods and limits')+'</p></section>')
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
