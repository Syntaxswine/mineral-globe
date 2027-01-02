// One geographical reference, a map sheet, a licence and a reporting unit are different things.
const recordView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const titles={cananea:'Mexico · field checks',plata:'Mexico · mines & fluids',nemunas:'Baltic · quarry records',belgium:'Belgium · quarry histories',namur:'Iceland · quarries & fluid evidence',gravel:'Japan · gravel & vein evidence',naito:'Japan & Khajuu Ulaan',eruu:'Mongolia · archive & Modoto',anas:'Mongolia · licences & fluids',paro:'Bhutan · Mongolia · fluids',qin:'China · mines & inclusions',kalba:'Kazakhstan · plans & fluids',azzer:'African mine checks & brines',kafubu:'Americas, Africa & emeralds',erz:'Germany & Asian fluids',fjord:'Norway, Bukuka & Kola',kachin:'Asian mines & Mawchi',waikato:'NZ quarries & Kalguty',forge:'Iron & coal',baksan:'Asia-Pacific & Tyrnyauz',taiga:'Mine identities & fluorite',veld:'South Africa',turgai:'Turgai',sary:'Kazakhstan',carpath:'Romania',tatry:'Slovakia',adria:'Croatia & Ljubija',sava:'Slovenia',druk:'Bhutan',chita:'Transbaikalia',iris:'Austria · Quartz & mines',scarp:'Mineral patterns · Seabed & brines',terrace:'Argentina · Veins and surveys',pamir:'Central Asia · Hidden stages',ghat:'India · Quarry surveys',rift:'Mines · Tracing overprints',grove:'Quarries · Veins & fluids',pine:'Pine · Quarry maps & fluids',sud:'Sudbury & Italian quarries',lode:'Mole Granite & Ontario',facet:'Growth & mine histories',bellevue:'South Africa · quarry land & BV-1',suyoc:'Philippines · workings & Suyoc',vohy:'USGS surveys & Ianapera',nile:'World mine names & Imonga',bary:'Madagascar · Emerald workings',kian:'Global gems & Madagascar emeralds',qadisha:'Lebanon · quarry groups & cave water',ish:'Afghanistan · coal surveys & emeralds',aynak:'Afghanistan · workings & fluids',tagu:'Myanmar · Tagu & Cambodia surveys',mekong:'Cambodia · quarries & fluids',ranong:'Thailand · rights & Chatree',lampang:'Thailand · quarries & vein fluids',jilau:'Tajikistan · mine locations & fluids',faces:'Brazil · working faces & topaz',artigas:'Uruguay & Brazil · inside the geode',koryak:'Russia · parcels & quartz',creeks:'Pacific · district outlines',far:'Far East · placers and veins',taimyr:'Norilsk · mines and fluids',disc:'World · 2000 records and later editions',hijaz:'Saudi Arabia · workings & trapped waters',drin:'Albania & Lebanon · areas and waters',lake:'Tanzania · from map to microscope',temir:'Kazakhstan · mine fields & emeralds',cairn:'Names & Bikita fluids',parana:'Paraguay & Brazilian veins',marble:'Marble & mineral growth',jetty:'Quarry grids & trapped fluids',harbour:'Jamaica & German brines',landing:'Barbados & Pit 18',manto:'Peru & fluid history',orebody:'Colombia & overprints',lavra:'Field checks & Brazil',tarn:'Overprint comparisons',rutile:'Veins & mine records',karoo:'Quarry comparisons',emirates:'Overprints · Rainy Creek & UAE',suomi:'Finland · Luumäki & permits',agder:'Norway · Quarry outlines & fluids',knipan:'Norway · Quartz & workings',craie:'France · Beach sands & quarries',attica:'Lavrion · Overprints & ancient places',reefmap:'Southern Africa · Reefs & fluids',tanami:'Australia · Alteration & fluids',matra:'Hungary · Recsk & Koralpe',berg:'Sweden · ore & later veins',ngu:'Norway · workings & vein growth',gemma:'Italy · mines & trapped brines',oam:'Canada · mines & overprints',yukon:'Yukon · traces & fluids',langdon:'Langdon · test a mixture',fells:'Britain · coast & brines',pripyat:'Starobin · brines & quarries',cyprus:'Cyprus · mines and fluids',moldova:'Moldova · quarry registers',armenia:'Armenia · mine passports',ireland:'Ireland · pits and fluids',matapu:'Matapu · Futuna',qmap:'New Zealand',hauraki:'Hauraki fluids',former:'Czech district review',bytiz:'Bytíz · shaft 19',czech:'Czech deposits',trebic:'Třebíč fluids',diego:'Diego Garcia',islands:'Island surveys',sayan:'Sayan and Kultuma',lombardy:'Lombardy plans',gorno:'Gorno fluids',latvia:'Baltic records',tin:'Vysokogorskoe',kola:'Kola and Tuva',macao:'Macao',maldives:'Maldives',brunei:'Brunei',malaysia:'Malaysia',hebron:'West Bank',halite:'Halite brines',askar:'Bahrain',oman:'Oman and Cyprus',kg:'Kyrgyz licences',kumtor:'Kumtor',fluid:'Inclusion gas',growth:'Gold textures',us:'MSHA',nc:'New Caledonia',cagou:'Cagou growth',dzhida:'Dzhida fluids',gb:'UK yearbook',pennines:'Pennine fluids',coasts:'Quarry histories'}
 const go=(k,l,on=false)=>'<button class="inlineButton" data-shelf="'+esc(k)+'" aria-pressed="'+on+'">'+esc(l)+'</button>'
 const pick=(id,label,pairs,v='')=>'<label>'+label+'<select id="'+id+'">'+pairs.map(([key,t])=>'<option value="'+esc(key)+'"'+(v===key?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label>'
 const options=v=>[...new Set(v)].sort().map(t=>[t,t])
 const all=(name,v)=>[['',name],...options(v)]
 const normalize=x=>x.normalize('NFKC').toLowerCase().replace(/ё/g,'е').replace(/\s+/g,' ').trim()
 const query=label=>'<label>'+label+'<input id="shSearch" type="search" autocomplete="off"></label>'
 // Reuse the same list for every filter, rendering only one detail and up to 100 options.
 function list(rows,filter,name,detail,current,after){
  const o=$('shList')
  let page=0,found=[]
  function render(){
   const start=page*100
   $('shCount').textContent=fmt(found.length)+' records'+(found.length?' · '+fmt(start+1)+'–'+fmt(Math.min(found.length,start+100)):'')
   o.innerHTML=found.length?pick('shItem','Record',found.slice(start,start+100).map((r,i)=>[String(i+start),name(r)]),String(found.indexOf(current)))+
    (found.length>100?'<nav>'+go('prev','← 100')+go('more','100 →')+'</nav>':'')+'<div id="shDetail"></div>':'<p>No matching records. Clear a filter or try part of the name.</p>'
   if(!found.length)return
   const sel=$('shItem')
   sel.onchange=()=>{$('shDetail').innerHTML=detail(found[+sel.value]);if(after)after()}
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
   '<p>264,550 service entries reduce to 258,700 BGS references. The mine directory maps 143,944 with working names or reviewed links. '+fmt(d.stats['context only'])+' names need more context, '+fmt(d.stats['other use'])+' suggest other uses and '+fmt(d.stats['check jurisdiction or shoreline'])+' need a shoreline or jurisdiction check.</p>'+
   '<small>'+esc(d.credit)+' · '+link('https://www.bgs.ac.uk/datasets/britpits/','Open index')+' · '+link('https://github.com/Syntaxswine/mineral-globe/raw/main/Vugg-BritPits.csv.gz','All references · CSV.gz')+'</small>'+
   '<p>Check all 449 UK yearbook IDs. The 245 placements match a name, town, administrative area, operator or group, and directory grid. Status can change.</p>'+go('fells/locations/GBR0481','Review five withdrawn links')+' · '+go('fells/coast','Check coastal records')+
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
      go('fells/locations/'+r.facility,'Check the directory and county')+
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
  $('shBody').innerHTML='<h3>North Pennines · trapped fluids</h3>'+go('fells/mix','Test both broth ratios')+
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
  const switcher='<nav>'+go('oman','Bani Umar North',!calc&&!thermal)+go('oman/thermal','Oman and Cyprus · 37 rows',thermal)+go('oman/calcite','Wadi Bani Awf · calcite',calc)+go('cyprus/thermal/S97','Individual thermal rows')+'</nav>'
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
   n===2?'<p class="gold">Li, B, Ca, Br and Ba each have just one detection among four vapour inclusions. All five numeric signals occur on row 15 in File 4. The analysis and Info columns use different labels. '+go('cyprus/laser/V15','Inspect the vapour row')+'</p>':'')+
   link(t.source,'Table 4 ↗')+' · '+link(a.source,'Table 5 ↗')+' · '+link(repo+'Oman-chemistry.csv','Cell register')+'</div>'+
   '<p>The recovered supplement lists 116 analysis rows. One has no ion values. Limits, excluded entries and blanks stay distinct. '+go('cyprus/chem/'+['BCl','VNa','SBr','EFe'][n-1],'Compare workbook and Table 5')+'</p>'+
   '<h3>Quartz generations</h3>'+seq('Bani Umar North')+sources)
 }
 const reviewNames={reserve:'Point inside reserve',passport:'Dated deposit passport',licence:'Licence and passport',limit:'Operator and limit',sector:'Named sector',renamed:'Renamed company'}
 function reserveSketch(d,v){
  const plan=d.plans[v.deposit]
  if(!plan||!reviewNames[v.status])return ''
  const legend={krajumi:['Reserve','#60d9bd'],pases:['Passport','#ffca74'],limitu:['Limit','#dda1ff'],licencu:['Licence','#dda1ff']}
  const drawings=new Set(),keys=new Set()
  const details=v.features.map(fid=>{
   const [kind,index,gap,start,end]=plan.keys[fid]
   keys.add(kind)
   drawings.add('<path fill-rule="evenodd" d="'+plan.paths[index]+'" fill="'+legend[kind][1]+'" fill-opacity=".13" stroke="'+legend[kind][1]+'" stroke-width="1.5" '+(kind==='pases'?'stroke-dasharray="4 3"':'')+'/>')
   return '<li>'+esc(legend[kind][0])+' '+esc(fid.split('.').at(-1))+(start?' · '+esc(start)+' – '+esc(end):'')+' · '+(gap>0?fmt(gap)+' m outside':'point within or touching area')+'</li>'
  }).join('')
  const points=Object.entries(plan.points).map(([code,[x,y]])=>{
   const c=code===v.deposit?'#fff':'#ff956f',side=x>234
   return '<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+c+'" stroke="#0a1d26" stroke-width="1.6"/>'+
    '<text x="'+(x+(side?-7:7))+'" y="'+(y+4)+'" text-anchor="'+(side?'end':'start')+'" fill="'+c+'" stroke="#07171f" stroke-width="3" paint-order="stroke">'+esc(code)+'</text>'
  }).join('')
  const [w,m]=plan.bar
  return '<figure class="lvPlan"><svg viewBox="0 0 320 190" role="img" aria-label="Deposit reference points and registered areas, north up">'+
   [...drawings].join('')+points+'<path d="M14 166v6h'+w+'v-6" stroke="#bed6db" fill="none"/><text x="14" y="186" fill="#bed6db">'+m+' m</text><text x="304" y="181" text-anchor="end" fill="#bed6db">Grid N ↑</text></svg>'+
   '<figcaption>'+[...keys].map(key=>'<span style="color:'+legend[key][1]+'">'+legend[key][0]+'</span>').join(' · ')+' · simplified, EPSG:3059</figcaption></figure>'+
   '<small>Shapes can coincide. These outlines describe registered areas. The quarry face can move within a deposit.</small>'+
   '<details><summary>View '+v.features.length+' area records</summary><ul>'+details+'</ul>'+link(repo+'Baltic-areas.csv','Feature IDs, geometry tests and sources')+'</details>'
 }
 function whyHere(d,k,v){
  const review=d.reviews[k]
  if(!review)return ''
  const [first,all,near,result]=review,src=d.sources,n=v.deposit
  const how={
   reserve:'The reference point lies inside a reserve area for each debited material and category. The reserve file gives no historical permit date.',
   passport:'Each debited material and category has intersecting reserve and passport areas in the reported jurisdiction. The passport dates overlap this year. A deposit passport describes reserves and gives no authority to extract.',
   licence:'The account and state licence 8/63P name Gneiss. The company and dates link its deposit passport to B21. The B1865 point lies inside the B21 grade A area. B21’s own marker is 862 m outside. The 2021 municipal decision concerns proposed reclamation. It does not establish flooding.',
   sector:'The account specifies sector 2, SANDRS and licence CS09ZD0164. B2109 has the same operator and start date. The licence and passport overlap. The report gives a 2019 expiry and the register gives 2020. Reserve 332249 has invalid geometry and is excluded.',
   limit:'The spelling changes from Deviņzieda to Deviņziedu. Latvijas valsts meži, the parish, both grade A materials and the 17 June 2018 expiry agree. The limit and permit start dates differ.',
   renamed:'Mazie Kangari II appears as Mazie Kangari 2. The Ministry connects the old company name to LAU Infra Grupa. Reserve and passport polygons overlap. A separate sector VI retains its own code.'
  }
  const receipts=n==='B21'?link(src['vvd.html'],'State register · search 8/63P if pages shift')+' · '+link(src['jelgava.pdf']+'#page=37','Jelgava §28 · parcel 54860010401'):
    n==='B809'?link(src['rename.html'],'Ministry · company name change'):
    ['B2298','B2164','B2330','B2730'].includes(n)?link(src['ogre.pdf']+'#page=36','Ogre · page 36, deposit '+n.slice(1)):''
  const intro=first==='good'?'Other same-name points exist here. The original licence or limit test selected this code.':'Original gap · '+esc(first)+'.'
  return '<section class="lvEvidence"><strong>'+esc(reviewNames[v.status]||'Point register review')+'</strong><p>'+intro+' '+esc(how[v.status]||result)+'</p>'+
   (receipts?'<p>'+receipts+'</p>':'')+reserveSketch(d,v)+
   '<small>Name candidates · '+esc(all.join(', ')||'none')+'<br>In the historical jurisdiction · '+esc(near.join(', ')||'none')+'</small></section>'
 }
 function tinStudy(d,mode){
  const target=$('shBody')
  const nav='<nav>'+go('tin','Three quartz extracts',mode!=='growth')+go('tin/growth','Geological sequence',mode==='growth')+
   go('map/NEA-654','Deposit on globe ↗')+'</nav>'
  const head=nav+'<h3>Vysokogorskoe · tin in quartz-hosted fluids</h3><p>Russian Far East · '+link('https://doi.org/'+d.doi,'Sokolova et al. (2023)')+
   '. The map uses the regional tin deposit in record L654. Individual specimens have no coordinates here.</p>'
  if(mode==='growth'){
   target.innerHTML=head+'<p>Reported relations can overlap. The last two entries describe competing interpretations of fluid history.</p>'+
    d.growth.map((t,i)=>'<article class="ltStage"><small>'+esc(t.basis)+'</small><strong>'+esc(t.subject)+(i<6?' → ':' · ')+esc(t.related)+'</strong><p>'+esc(t.qualification)+'</p>'+link(t.source,'p. '+t.page+' · '+t.locator)+'</article>').join('')+link(repo+'Vysokogorskoe-growth.csv','Timing evidence')
   return
  }
  target.innerHTML=head+'<p>One gram of quartz per extraction. Heating opened inclusions together. The table cannot place a concentration in a single fluid generation.</p>'+
   pick('snElement','Compare a component',d.rows.map(([name])=>[name,name]),'Sn')+'<article id="snPlot"></article>'+
   '<p class="gold">Identity conflict · Table 2 prints 3а/ВС. The sample description and melt table use 3б/ВС. The third extract remains unassigned.</p>'+
   '<p>'+link(d.url+'#page=4','Sample description')+' · '+link(d.url+'#page=11','Table 1 · melts')+' · '+link(d.url+'#page=14','Table 2 · fluids')+'</p>'+
   '<details><summary>From quartz to a concentration</summary><p>The laboratory opened inclusions at 500 °C under helium. That temperature describes preparation. A gas chromatograph measured the water released. Analysts used 7 mL of water and 15 minutes of ultrasound, subtracted blanks and normalised to released water.</p><p>HCO₃ is a calculated deficit. The major rows use g/kg H₂O and the traces use mg/kg H₂O. Neither is ppm of whole fluid. The table separates no daughters, alteration or trapping events.</p>'+link(d.url+'#page=7','Methods · pp. 706–707')+'</details>'+
   '<details><summary>All 105 table cells</summary><div class="lvScroll"><table><thead><tr><th>Row</th>'+d.samples.map(k=>'<th>'+esc(k)+'</th>').join('')+'</tr></thead><tbody>'+
   d.rows.map(([name,unit,,values],i)=>((i===0||i===8)?'<tr><th colspan="4">'+esc(unit)+'</th></tr>':'')+'<tr><td>'+esc(name)+'</td>'+values.map(x=>'<td>'+esc(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><small>н.п.о. · below detection. Less-than signs mark upper limits.</small></details><p>'+link(repo+'Vysokogorskoe-cells.csv','Cell register and methods')+'</p>'
  const plot=()=>{
   const i=d.rows.findIndex(t=>t[0]===$('snElement').value)
   const [name,unit,method,values]=d.rows[i],max=Math.max(0,...values.filter(x=>Number.isFinite(+x)).map(Number))
   $('snPlot').innerHTML='<strong>'+esc(name)+' · '+unit+'</strong><small>'+esc(method)+' · Table 2, row '+(i+1)+'</small>'+
    values.map((value,j)=>'<p>'+esc(d.samples[j])+' · '+['Phase II','Phase I tentative','Suffix unresolved'][j]+'<br><b>'+esc(value)+'</b>'+
    (Number.isFinite(+value)?'<span class="snMeter"><span style="width:'+100*(+value)/max+'%"></span></span>':value[0]==='<'?' · upper bound':' · below detection')+'</p>').join('')+
    '<small>Linear bars use the largest reported number for this component. Limits have no bar.</small>'
  }
  $('snElement').onchange=plot
  plot()
 }
 function baltic(data,mode){
  const d=data.baltic,b=balticStudy,view=$('shBody')
  const nav='<nav>'+go('latvia','Site accounts',!['totals','calcite','growth'].includes(mode))+
   go('latvia/totals','National totals',mode==='totals')+go('latvia/calcite','Lithuanian fluids',mode==='calcite')+
   go('latvia/growth','Calcite growth',mode==='growth')+'</nav>'
  const lt='<p>Silurian carbonates in Lithuania · '+link('https://doi.org/'+b.doi,'Kaminskaite-Baranauskiene et al. (2025)')+'. The study has no sample link to the Latvian quarries.</p>'
  if(mode==='growth'){
   view.innerHTML=nav+'<h3>How did a cavity fill?</h3>'+lt+
    '<p>The study describes two spar habits and two temperature peaks. A link between them is a hypothesis. Salinity remains pooled across the vug population.</p>'+
    b.growth.map((e,i)=>'<article class="ltStage"><small>'+esc(e.evidence)+'</small><strong>'+esc(e.earlier)+' → '+esc(e.later)+'</strong><p>'+esc(e.scope)+'</p>'+
     link(e.source,'p. '+e.page+' · '+e.locator)+'</article>').join('')+link(repo+'Baltic-growth.csv','Growth register')
   return
  }
  if(mode==='calcite'){
   view.innerHTML=nav+'<h3>Calcite · three trapping settings</h3>'+lt+
    '<p>Read the bars against the authors’ 70–140 °C summary. The three panels imply 288 counts. <b>24 fall in bins wholly clear of that range</b>, even setting aside bins that touch its ends.</p>'+
    pick('ltType','Trapping setting',b.groups.map(g=>[g.panel,g.setting]),'b')+
    '<article id="ltRead"></article><p>'+link(b.source+'#page=3','Fig. 4 · histograms')+' · '+link(b.source+'#page=9','§5.1 · reported ranges')+'</p>'+
    '<details><summary>From ice melting to salinity</summary><p>Fourteen sections. Leica DM4P and LINKAM THMS600, cycling each transition about two or three times. Melting data are converted with the Bodnar (1993) NaCl–H₂O model. These are inferred NaCl-equivalent mass fractions. Individual ion concentrations and pairings with temperature are unavailable.</p>'+
    '<p>The authors interpret these inclusions as primary. Their general vapour/liquid range of 5–20% conflicts with the grain-cement description below 5%. The paper supplies no individual measurement file here.</p>'+
    link(b.source+'#page=6','Methods · §2.5')+' · '+link(repo+'Baltic-bins.csv','Bar measurements')+' · '+link(repo+'Baltic-groups.csv','Group data')+'</details>'
   const redraw=()=>{
    const g=b.groups.find(t=>t.panel===$('ltType').value)
    const bars=b.bins.filter(t=>t.panel===g.panel),max=Math.max(...bars.map(t=>t.frequency))
    const count=bars.filter(t=>t.clear_of_text_range).reduce((a,t)=>a+t.frequency,0)
    const w=296/bars.length
    const chart=bars.map((t,i)=>{
     const h=t.frequency*95/max,x=12+w*i
     return '<g><title>'+t.low_C+'–'+t.high_C+' °C · '+t.frequency+'</title><rect x="'+(x+1)+'" y="'+(117-h)+'" width="'+(w-2)+'" height="'+h+'" fill="'+(t.clear_of_text_range?'#ffbb66':'#77cbbb')+'"/>'+
      '<text x="'+(x+w/2)+'" y="'+(111-h)+'">'+t.frequency+'</text>'+
      (i%2===0?'<text x="'+x+'" y="134">'+t.low_C+'</text>':'')+'</g>'
    }).join('')
    $('ltRead').innerHTML='<strong>'+esc(g.setting)+' · '+g.sections+' sections</strong><p>Salinity <b>'+g.salinity_min+'–'+g.salinity_max+' wt% NaCl equivalent</b><br>Reported peaks '+esc(g.reported_peaks_C)+' °C</p>'+
     '<small>Size '+g.size_um+' μm · vapour/liquid '+esc(g.vapour_liquid_pct)+'%</small>'+
     '<svg class="ltBars" viewBox="0 0 320 146" role="img" aria-label="Inclusion frequency by temperature. Exact bins in table below"><g fill="#d5ebe7" font-size="10" text-anchor="middle">'+chart+
     '<path d="M12 117H308" stroke="#92acb7"/><text x="308" y="134">'+bars.at(-1).high_C+'</text></g></svg>'+
     '<small>Homogenization temperature (°C) · '+(bars[0].high_C-bars[0].low_C)+' °C bins. Each panel has its own scale.</small>'+
     '<p>Fig. 4'+g.panel+' · '+g.figure_sum+' counts · <b class="gold">'+count+' outside the text range</b> in amber. Frequencies come from bar heights, with no invented inclusion IDs.</p>'+
     '<details><summary>Check all '+bars.length+' bins</summary><table><thead><tr><th>°C</th><th>Count</th><th>From pixels</th></tr></thead><tbody>'+
     bars.map(t=>'<tr><td>'+t.low_C+'–'+t.high_C+'</td><td>'+t.frequency+'</td><td>'+t.estimated_frequency+'</td></tr>').join('')+'</tbody></table></details>'
   }
   $('ltType').onchange=redraw
   redraw();return
  }
  if(mode==='totals'){
   view.innerHTML=nav+'<h3>Does the national comparison add up?</h3><p>37 of 38 material totals agree. The 2017 limestone comparison differs by <b>30,000 m³</b>.</p>'+
    '<article><strong>Kūmas · 2017 · thousand m³</strong><p>57,149.57 opening − 588.75 extraction = 56,560.82 closing. The 2018 account opens at 56,560.82. Both national comparison pages print 558.75 for 2017.</p>'+
    go('latvia/2017-25-3','Read the site row')+' '+link(d.reports[2017]+'#page=175','2017 p. 175')+' · '+link(d.reports[2018]+'#page=166','2018 p. 166')+'</article>'+
    '<p>Thousand m³ for rock and sediment. Thousand tonnes for peat, mud and sapropel at the stated moisture. The site sum includes held rows.</p>'+
    [2016,2017,2018].map(y=>{
     const a=d.totals.filter(t=>t.year===y)
     return '<details '+(y===2017?'open':'')+'><summary>'+y+' · '+a.length+' materials</summary><table><thead><tr><th>Material</th><th>Site sum</th><th>Summary</th></tr></thead><tbody>'+
      a.map(t=>'<tr class="'+(+t.difference?'gold':'')+'"><td>'+esc(t.material)+(t.unit.startsWith('kt')?'<small>'+esc(t.unit)+'</small>':'')+'</td><td>'+t.site_debits+'</td><td>'+t.national_comparison+'</td></tr>').join('')+
      '</tbody></table>'+link(a[0].source,'Comparison table · '+y)+'</details>'
    }).join('')+link(repo+'Baltic-totals.csv','Comparison register')
   return
  }
  const stages={good:'Original licence or limit',added:'All new links',held:'Still held',...reviewNames,name:'Initial name gap',place:'Location unresolved','date or material':'Year or material unresolved',zero:'Zero extraction'}
  const entries=Object.entries(d.accounts)
  const current=entries.find(([k])=>k===(mode||'2017-25-3'))||entries[0]
  view.innerHTML=nav+'<h3>Latvia · what left the ground?</h3><p>1,450 site accounts · 589 deposit points · 70 held accounts. A second review linked 86 accounts. The agency reports reserve geometry for about 40% of its records. A debit records extraction in a balance year. Corrections and late reports can shift the year. Positions represent deposits, with no claim about individual faces.</p>'+
   '<nav>'+go('latvia/2017-34-6','Kalnciems II · two points')+go('latvia/2017-35-6','Lauciņi · two namesakes')+'</nav>'+
   '<div id="shFilters">'+query('Deposit, parish, account or code')+pick('lbYear','Report',[['','All years'],['2016','2016'],['2017','2017'],['2018','2018']])+
   pick('lbCheck','Decision',[['','All decisions'],...Object.entries(stages)])+
   pick('lbKind','Material debited',[['','All materials'],...Object.entries(d.labels)])+'</div><small id="shCount"></small><div id="shList"></div>'+
   '<p>'+link(repo+'Baltic-accounts.csv','Decisions')+' · '+link(repo+'Baltic-cells.csv','4,400 lines')+' · '+link(repo+'Baltic-deposits.csv','Positions')+' · '+link(repo+'Baltic-review.csv','156 follow-ups')+'</p>'
  const fold=x=>normalize(x).normalize('NFD').replace(/[\u0300-\u036f]/g,'')
  list(entries,([k,v],q)=>fold([k,v.label,v.deposit,...(d.reviews[k]?.[1]||[])].join(' ')).includes(fold(q))&&(!$('lbYear').value||k.startsWith($('lbYear').value))&&
   (!$('lbCheck').value||$('lbCheck').value===v.status||($('lbCheck').value==='held'&&!v.deposit)||($('lbCheck').value==='added'&&reviewNames[v.status]))&&(!$('lbKind').value||v.data.some(t=>t[0]===$('lbKind').value&&+t[2]<0)),
   ([k,v])=>k.slice(0,4)+' · '+v.label+' · '+k.slice(5),([k,v])=>{
    const site=data.regional['LVB-'+v.deposit],year=k.slice(0,4)
    const pages=v.loc.map(([p,i])=>link(d.reports[year]+'#page='+p,'p. '+p+' · grid row '+i)).join(' + ')
    const detail=v.data.map(([c,a,b,l,z,e],j)=>'<tr><td>'+esc(d.labels[c])+' · '+'AN'[j%2]+'</td><td>'+a+'</td><td class="'+(+b<0?'gold':'')+'">'+b+'</td><td>'+z+'</td><td>'+e+'</td></tr>').join('')
    return '<article><strong>'+esc(v.label)+'</strong><p>'+year+' · no. '+esc(v.no)+' · '+pages+'</p>'+
     '<small>'+esc(d.units[v.data[0][0]])+' · A explored, N estimated</small>'+
     '<div class="lvScroll"><table><thead><tr><th>Material</th><th>Open</th><th>Debit</th><th>Other</th><th>Close</th></tr></thead><tbody>'+detail+'</tbody></table></div>'+
     '<small>Signed values. Opening + debit + other = closing. Losses are included and zero here.</small>'+
     (v.note?'<p class="gold">'+esc(v.note)+' '+link(d.reports[v.see[0]]+'#page='+v.see[1],v.see[0]+' p. '+v.see[1])+'</p>':'')+
     whyHere(d,k,v)+
     (site?'<p>'+esc(site.name)+' · '+esc(v.deposit)+' · '+esc(v.basis)+'</p><nav>'+go('map/LVB-'+v.deposit,'Find the deposit ↗')+
      (site.lvOther?go('map/'+site.lvOther,'Related yearbook area ↗'):'')+'</nav>'+
      '<details><summary>Check the location</summary><p>'+esc(site.locator)+' · '+site.lat+'° N, '+site.lon+'° E</p><small>'+esc(v.features.join(', '))+'</small>'+
      (reviewNames[v.status]?'<p>Evidence for the deposit as a whole. This does not locate the working face.</p>'+link(repo+'Baltic-review.csv','Second review'):'<p>The deposit name and historical jurisdiction agree. The register shows overlapping dates for the material. This cannot identify an operator or working face.</p>'+link(repo+'Latvia-areas.csv','Area register'))+'</details>'+
      '<p>Accounts for this deposit</p><nav>'+site.lvb.map(x=>go('latvia/'+x,x,x===k)).join('')+'</nav>':'<p class="gold">Held · '+esc(stages[v.status])+'. See the decision table for candidates.</p>')+'</article>'
   },current)
 }
 function kola(d,mode){
  const nav='<nav class="bnTabs">'+go('kola','Kola assays',!mode)+go('kola/totals','Salinity',mode==='totals')+go('kola/growth','Growth',mode==='growth')+go('kola/tuva','Tuva ranges',mode==='tuva')+'</nav>'
  const head='<h3>Russia · what did the inclusions preserve?</h3>'+nav
  const ref=(file,p,label)=>link(d.sources.find(v=>v.file===file).url+'#page='+p,label)
  const caution='<p class="gold">Five bulk quartz extracts. The analyses combine inclusions and cannot isolate a growth generation. No simulator settings changed.</p>'
  if(mode==='tuva'){
   $('shBody').innerHTML=head+'<h3>Biche-Kadyr-Oos · Tuva</h3><p>Three quartz groups span 151 analyses. The authors pooled primary and pseudosecondary observations in the report. Table ranges are preserved in printed order.</p>'+
    '<div id="shFilters">'+query('Sample or generation')+'</div>'+box+
    '<p>Figure 7 labels CO₂ in both vein families. The text reports Raman CO₂ for the late veins. BKO-5 lacks CO₂ in the table entry. No code is assigned to either photograph here.</p>'+
    ref('tuva.pdf',13,'Fig. 7 and Table 3')+' · '+link(repo+'Kola-tuva.csv','Range register')
   list(d.tuva,(r,q)=>normalize(r.sample+' '+r.generation).includes(q),r=>r.sample+' · '+r.generation,r=>'<h3>'+r.sample+' · '+r.generation+' · n = '+r.n+'</h3><p>Quartz · '+r.phase+' · '+esc(r.fluid)+'</p>'+
    '<table><thead><tr><th>Measurement</th><th>Table</th><th>Vein text</th></tr></thead><tbody>'+
    '<tr><td>Th °C</td><td>'+r.Th_C+'</td><td>'+r.text_Th_C+'</td></tr><tr><td>wt% NaCl eq.</td><td>'+r.wt_NaCl_eq+'</td><td>'+r.text_salinity+'</td></tr>'+
    '<tr><td>First melt °C</td><td>'+r.Teut_C+'</td><td>—</td></tr><tr><td>Ice melt °C</td><td>'+r.Tice_C+'</td><td>—</td></tr></tbody></table>'+
    '<small>Text ranges refer to the vein family. Dashes indicate fields outside this comparison. Salt species are interpretations of melting behavior.</small><p>'+link(r.source,r.locator)+'</p>')
   return
  }
  if(mode==='growth'){
   $('shBody').innerHTML=head+'<h3>Three kinds of timing evidence</h3><p>Mineral replacement, deposition along cleavage and vein generations constrain different events. None of the bulk assays fixes an individual event.</p>'+
    d.growth.map(r=>'<article class="klStep"><small>'+esc(r.site+' · '+r.relation)+'</small><p><strong>'+esc(r.earlier)+' → '+esc(r.later)+'</strong></p><p>'+esc(r.limit)+'</p>'+link(r.source,'Printed p. '+r.page)+'</article>').join('')+
    '<p>The proposed pyrite to pyrrhotite reaction at Oleninskoe is discussed as one possible explanation. It is excluded from these six observations.</p>'+link(repo+'Kola-growth.csv','Evidence register')
   return
  }
  if(mode==='totals'){
   $('shBody').innerHTML=head+'<h3>Kola · eight-ion sum</h3>'+caution+'<p>Each entry uses grams per kilogram of water. These numbers cannot be read directly as wt% NaCl equivalent.</p>'+
    '<table><thead><tr><th>Quartz</th><th>Ions</th><th>Printed</th><th>Δ</th></tr></thead><tbody id="klSums">'+d.checks.map(r=>'<tr><td>'+r.sample+'</td><td>'+r.ions+'</td><td>'+r.salinity+'</td><td>'+r.residual+'</td></tr>').join('')+'</tbody></table>'+
    '<small>Δ = Cl + SO₄ + HCO₃ + F + Na + K + Ca + Mg − printed salinity. The largest absolute difference is 0.05 g/kg water. Gases and trace elements are outside this sum.</small>'+
    '<h3>An unusual arsenic result</h3><p>AK-707 has 408,308 mg As/kg water in Table 7. Both Russian editions give the same number and the monograph discusses more than 400 g/kg. The source rock contains arsenopyrite. A bulk result alone cannot distinguish dissolved arsenic from other contributions.</p>'+
    ref('ksc.pdf',91,'Discussion · p. 90')+' · '+ref('igem.pdf',130,'IGEM · p. 129')+' · '+link(repo+'Kola-checks.csv','Arithmetic')
   return
  }
  $('shBody').innerHTML=head+caution+'<p>Oleninskoe, Pellapahk and Nyalm-1 · 190 fields across two Russian editions. The journal repeats 44 cells. Repeated values count once.</p>'+
   '<div id="shFilters">'+pick('klSample','Quartz sample',all('All samples',d.cells.map(r=>r.sample)))+
   pick('klField','Component',all('All 38 fields',d.cells.map(r=>r.field)))+query('Deposit, rock or sample')+'</div>'+box+
   '<details><summary>Method and sample identity</summary><p>0.5 g quartz fractions, 0.25–0.5 mm, opened at 500 °C. This is the laboratory treatment temperature. Water was measured by gas chromatography. The extraction and instrument details cannot resolve mixing.</p>'+
   '<p>AK-721 has three rock descriptions. The Russian tables give kyanite–muscovite schist. The prose names muscovite–quartz schist. The journal also uses AK-721 for slightly altered granite porphyry in Fig. 7. The assay stays with its printed column. The rock assignment is unresolved.</p>'+
   ref('ksc.pdf',10,'Method · p. 9')+' · '+ref('ksc.pdf',88,'Samples · p. 87')+' · '+ref('kola.pdf',9,'Fig. 7')+'</details><p>'+link(repo+'Kola-cells.csv','Cell register')+'</p>'
  list(d.cells,(r,q)=>(!$('klSample').value||r.sample===$('klSample').value)&&(!$('klField').value||r.field===$('klField').value)&&normalize([r.sample,r.printed_column,r.site,r.rock,r.field].join(' ')).includes(q),
   r=>r.sample+' · '+r.field+' · '+r.printed+' '+r.unit,r=>'<h3>'+r.sample+' · '+r.site+'</h3><p>'+esc(r.rock)+'</p><p><strong>'+r.field+' · '+r.printed+' '+r.unit+'</strong></p><small>Decimal comma · '+r.method+'. '+(Number(r.printed.replace(',','.'))===0?'Printed zero. Detection status unknown.':'')+'</small>'+
   (r.sample==='AK-721'?'<p class="gold">Conflicting rock labels. See sample identity below.</p>':'')+
   '<p>'+link(r.book,'Table '+r.table+' · p. '+r.page+', row '+r.row+', column '+r.column)+'<br>'+link(r.proceedings,'IGEM · rock column '+r.column+', row '+r.proceedings_row)+' · '+r.proceedings_value+
   (r.journal?'<br>'+link(r.journal,'Table 8 · row '+r.journal_row+', column '+r.column)+' · '+r.journal_value:'')+'</p>',d.cells.find(r=>r.field==='As'&&r.sample==='AK-707'))
 }
 function littoral(d,area,focus){
  const url=(file,label,page)=>link(d.urls[file]+(page?'#page='+page:''),label)
  const notes=link(repo+'Littoral-sites.csv','Five area records')
  if(area==='macao'){
   const m=d.mo
   const g=d.grid.filter(r=>r.used)
   const point=(x,y)=>[(x-22120)*2.5+6,(11161-y)*2.5+14]
   const screen=g.map(r=>point(r.M_m,r.P_m))
   const [cx,cy]=point(m.M,m.P)
   const map='<svg viewBox="0 0 326 254" role="img" aria-label="Three survey coordinates bound an interior triangle used to place one symbol. The triangle does not trace the quarry.">'+
    '<path fill="#6ac4bf20" stroke="#71cac3" stroke-dasharray="5 4" d="M'+screen.join('L')+'Z"/>'+
    screen.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="3" fill="#8ae5de"/><text x="'+(x+7)+'" y="'+(y+4)+'">'+g[i].label+'</text>').join('')+
    '<circle cx="'+cx+'" cy="'+cy+'" r="6" fill="#ffd888"/><text x="'+(cx-12)+'" y="'+(cy+5)+'" text-anchor="end">A1</text>'+
    '<path d="M196 223v5h100v-5" fill="none" stroke="#b7d3df"/><text x="246" y="217" text-anchor="middle">40 m</text><text x="18" y="27">N ↑</text></svg>'
   $('shBody').innerHTML='<h3>Empimac · Seac Pai Van, Coloane</h3><p>The 1984 contract describes two adjoining areas. The public marker locates the quarry complex. The extraction face remains unplaced.</p>'+
    go('map/MOQ-22603','Find the complex ↗')+
    '<table><thead><tr><th>1984 terms</th><th>Area</th></tr></thead><tbody><tr><td>Industrial concession</td><td>33,814 m²</td></tr><tr><td>Adjoining extraction licence</td><td>≈100,000 m²</td></tr></tbody></table>'+
    '<small>Stone and crushed aggregate. The contract includes processing, concrete and asphalt. Production and bedrock type remain unknown.</small>'+
    '<p>'+url('old.pdf','93/84 · p. 723',5)+' · '+url('old.pdf','Special licence · p. 724',6)+'</p>'+
    '<h3>Which land was registered?</h3><p>Registry 22603 links the 1972 deed and 1984 revision to the 2011 survey. Plan 715/1989 separates the old concession from later additions.</p>'+
    '<table><thead><tr><th>Parcel</th><th>m²</th><th>Original land</th></tr></thead><tbody>'+Object.entries(m.lots).map(([k,v])=>'<tr><td>'+k+'</td><td>'+fmt(v)+'</td><td>'+(['A2','B3'].includes(k)?'Excluded':'Included')+'</td></tr>').join('')+'</tbody></table>'+
    '<p>Five parcels total 33,814 m². The deed figure of 33,635 m² was revised after measurement.</p>'+
    '<figure class="bnPlot ltPlan">'+map+'<figcaption>Enlargement of A1 · north up. The dashed triangle joins three numbered points inside or on the parcel. It is a construction for the marker, with no claim about the size of a working.</figcaption></figure>'+
    '<p>Macao Grid · '+m.M+' m east, '+m.P+' m north. The mean converts to '+m.lon+'° E, '+m.lat+'° N after rounding.</p>'+
    url('gaz.pdf','Registry and areas · p. 37',2)+' · '+url('gaz.pdf','Plan · p. 45',10)+' · '+url('gaz.pdf','Coordinate table · p. 46',11)+' · '+url('mp.html','EPSG:8433')+
    '<details><summary>Inspect all 30 grid entries</summary><table><thead><tr><th>No.</th><th>M (m)</th><th>P (m)</th></tr></thead><tbody id="ltGrid">'+d.grid.map(r=>'<tr class="'+(r.used?'gold':'')+'"><td>'+r.label+'</td><td>'+r.M_m.toFixed(1)+'</td><td>'+r.P_m.toFixed(1)+'</td></tr>').join('')+'</tbody></table><small>Gold marks the three points used. C labels include centres of curvature. The rows cannot be connected in sequence as a perimeter.</small>'+link(repo+'Littoral-grid.csv','Grid and conversions')+'</details><p>'+notes+'</p>'
   return
  }
  const ac=focus||'Galu',q=d.check
  const head='<h3>North Malé · coral stone and sand</h3><nav class="bnTabs">'+go('maldives','Galu Falhu',ac==='Galu')+go('maldives/stations','Survey A–W',ac!=='Galu')+'</nav>'
  const credit='<p><small>Selected modern outlines adapted from '+link('https://readme.onemap.mv/','OneMap')+' · '+esc(d.credit)+' · '+url('license.pdf','Data Usage License')+'</small></p>'
  // Rounded UTM 43N positions of the four display symbols. The browser test
  // checks the displayed labels. check_littoral reprojects each reference.
  const pins={A:[336399,463615],C:[331510,461302],E:[333954,462071],Galu:[333404,464947]}
  const xy=([x,y])=>[(x-330500)/25,(466900-y)/25].map(t=>+t.toFixed(2))
  const base=d.outlines.slice().sort((a,b)=>b.id.localeCompare(a.id)).map(r=>'<path d="M'+r.xy.map(xy).join('L')+'Z" class="'+(r.id.startsWith('RF')?'ltReef':'ltLand')+'"><title>'+esc(r.id+' · '+(r.name||'Unnamed reef'))+'</title></path>').join('')
  function map(k){
   const marks=Object.entries(pins).map(([id,p])=>{
    const [x,y]=xy(p)
    return '<g data-pin="'+id+'" data-utm="'+p.join(',')+'"><circle cx="'+x+'" cy="'+y+'" r="4" fill="'+(id===k?'#ffd888':'#fff')+'"/>'+
     (id===k?'<circle cx="'+x+'" cy="'+y+'" r="10" fill="none" stroke="#ffd888" stroke-width="2"/>':'')+
     '<text x="'+(x+(id==='Galu'?21:-15))+'" y="'+(y-9)+'" text-anchor="'+(id==='Galu'?'start':'end')+'">'+(id==='Galu'?'Galu ?':id)+'</text></g>'
   }).join('')
   return '<figure class="bnPlot ltPlan"><svg viewBox="0 0 336 280" role="img" aria-label="North Malé. Galu Falhu candidate northwest of Malé. C west of Villingili, E northwest of Malé, A west of Hulhulé.">'+base+
    '<text x="160" y="271">Malé</text><text x="20" y="260">Villingili</text><text x="9" y="101">Feydhoofinolhu</text>'+
    '<text x="278" y="104" transform="rotate(74 278 104)">Hulhulé</text><text x="177" y="24">N ↑</text>'+
    '<path d="M23 163v5h80v-5" fill="none" stroke="#b7d3df"/><text x="63" y="158" text-anchor="middle">2 km</text>'+marks+
    '</svg><figcaption>Blue outlines show selected reefs. Pale green shows land. Dots represent broad localities. Modern coastlines have changed since the fieldwork.</figcaption></figure>'
  }
  if(ac==='Galu'){
   $('shBody').innerHTML=head+map(ac)+go('map/MVR-Galu','Find the candidate reef ↗')+
    '<p>Clark and Edwards describe coral and sand extraction for construction on Galu Falhu, 2.4 km northwest of Malé. Their 4 ha figure describes a rehabilitation experiment.</p>'+
    url('art.pdf','1999 field report · p. 9',5)+' · '+url('art.pdf','Fig. 1 · map',3)+
    '<h3>Where the names disagree</h3><p>The Coral Trait Database places Galu Falhu inside '+q.ref+' · '+q.label+'. OneMap gives that reef a different name. The survey’s nearby unmined comparison reef is a separate locality.</p>'+
    '<table><tbody><tr><td>Malé reef to candidate · closest edges</td><td>'+fmt(q.shore_gap)+' m</td></tr><tr><td>Malé reef to database point</td><td>'+fmt(q.point_gap)+' m</td></tr><tr><td>Point inside reef edge</td><td>'+q.inset+' m</td></tr></tbody></table>'+
    '<p class="gold">The paper gives no distance endpoints. Agreement at the edges supports the identification but cannot establish it. The map label and its leader in Fig. 1 also need checking.</p>'+
    url('coral.html','Location 175')+' · '+url('coralref.html','Observation 118838')+' · '+url('clark95.html','1995 study')+' · '+notes+credit
   return
  }
  $('shBody').innerHTML=head+'<p>11 mined flats and 12 unmined comparisons. Three area symbols use an island name and direction. Eight mined stations remain unplaced. Letters describe sampling areas, and several can share one working.</p>'+
   '<div id="shFilters">'+pick('ltGate','Survey status',[['','All 23 stations'],['mined','Mined'],['Area only','Area symbol'],['Unplaced','Mined · unplaced'],['Comparison only','Unmined comparison']])+query('Station or locality')+'</div>'+box+
   '<details><summary>How the symbols were placed</summary><p>For A, C and E, test a 0.001° grid on the named side of the island within 22.5° of the stated bearing. Keep points on the mapped reef outside the main land polygon. Use the candidate nearest their mean. The rule picks a display point. It cannot recover the historical reef edge or a sampling transect.</p>'+
   '<p>The separate eight-site table in the FAO review uses numbers. No shared key links it to these letters.</p>'+url('faoc.html','Naseer · Table 1')+' · '+link(repo+'Littoral-stations.csv','Station register')+'</details>'+credit
  list(d.stations,(r,s)=>{
   const gate=$('ltGate').value
   return (!gate||gate===r.decision||gate==='mined'&&r.mined)&&normalize(r.station+' '+r.locality+' '+r.reef).includes(s)
  },r=>r.station+' · '+r.locality,r=>'<h3>'+r.station+' · '+esc(r.locality)+'</h3><p class="gold">'+(r.mined?'Mined (+)':'Unmined (−)')+' · '+r.decision+'</p>'+
    '<p>'+esc(r.reason||'No mining marker. The comparison applies to the surveyed reef flat at the time of fieldwork.')+'</p>'+
    (r.site?map(r.station)+go('map/'+r.site,'Show approximate area ↗')+'<small>'+r.island+' / '+r.reef+' · '+r.choices+' eligible grid '+(r.choices===1?'point':'points')+'</small>':'')+
    '<p>'+url('fish.pdf','1992 · Table 1, p. 368',2)+' · '+url('fish.pdf','Fig. 1 · atoll groups',3)+'</p>',d.stations.find(r=>r.station===ac))
 }
 function brunei(mode){
  const d=borneoStudy,a=d.area
  const nav='<nav class="bnTabs">'+go('brunei','Area',!mode)+go('brunei/coal','Solid coal',mode==='coal')+go('brunei/trade','Trade',mode==='trade')+'</nav>'
  const url=(f,t,p='')=>link(d.links[f]+(p?'#page='+p:''),t)
  const head='<h3>Brunei · locating Brooketon</h3>'+nav
  if(mode==='trade'){
   const total=(rows,key)=>rows.reduce((t,r)=>t+(parseInt(r[key].replaceAll(',',''))||0),0)
   $('shBody').innerHTML=head+'<p>Sales, exports and production measure different things. This table includes other workings. The atlas keeps it separate from mine output.</p>'+
    '<small>Ooi (1995), Table 10 after Wilford (1961) p. 161. Indexed text only. Two column totals need a scan check.</small>'+
    '<table><tr><th>1883–1941</th><th>Rows¹</th><th>Table total</th></tr>'+
    [['Sales · long tons','sales_long_tons','597,575'],['Exports · long tons','exports_long_tons','315,396'],['Straits dollars','export_Straits_dollars','2,683,100']].map(([k,f,t])=>'<tr><td>'+k+'</td><td>'+fmt(total(d.trade,f))+'</td><td>'+t+'</td></tr>').join('')+
    '</table><small>¹ Sum of numeric cells across the full period. Missing or dashed entries contribute no measurement. A mismatch could arise in the indexed text.</small>'+
    '<div id="shFilters">'+query('Year')+pick('bnExport','Export series',[['','All entries'],['joint','Both collieries named'],['late','After 1924']])+'</div>'+box
   list(d.trade,(r,q)=>r.year.includes(q)&&(!$('bnExport').value||($('bnExport').value==='joint'?r.exports_long_tons.includes('(a)'):+r.year>1924)),
    r=>r.year+' · '+r.half+' half · row '+r.row,r=>'<h3>'+r.year+' · Brunei</h3><p>Sales · '+r.sales_long_tons+' long tons<br>Exports · '+r.exports_long_tons+' long tons<br>Export value · '+r.export_Straits_dollars+' Straits dollars</p>'+
    (r.exports_long_tons.includes('(a)')?'<p class="gold">(a) Brooketon and Buang Tawar together. No split given.</p>':'')+
    (r.year==='1893'?'<p>(c) The two listed destinations add to 10,759, short of the sales entry by 106. The note need not cover all sales.</p>':r.year==='1909'?'<p>(d) Approximate sales, incomplete records.</p>':r.year==='1938'?'<p>(b) Production of 464 tons is reported separately.</p>':+r.year>1924?'<p>A later export cannot establish which mine operated that year.</p>':'')+
    '<small>N.A. means unavailable. Dashes are preserved. The 1883 export fields are unclear in the merged block.</small>'+link(r.source,'Table 10 · '+r.half+' row '+r.row)+' · '+link(repo+'Brunei-trade.csv','Values and footnote marks'),d.trade.find(r=>r.year==='1906'))
   return
  }
  if(mode==='coal'){
   $('shBody').innerHTML=head+'<p>As-received coal analyses. The four components should sum to about 100%. Sulfur is separate. None is fluid chemistry.</p>'+
    '<div id="shFilters">'+query('Field or zone')+pick('bnCheck','Sum',all('Any result',d.coal.map(v=>v.check)))+'</div>'+box
   list(d.coal,(r,q)=>normalize(r.field+' '+r.zone).includes(q)&&(!$('bnCheck').value||r.check===$('bnCheck').value),r=>r.row+' · '+r.field+' · '+r.check,
   r=>'<h3>'+esc(r.field)+' · '+esc(r.zone)+'</h3><table>'+['Moisture','Ash','Volatile matter','Fixed carbon','Total sulfur'].map((s,i)=>'<tr><td>'+s+' · %</td><td>'+r[['moisture_ar_pct','ash_ar_pct','volatile_ar_pct','fixed_c_ar_pct','total_s_ar_pct'][i]]+'</td></tr>').join('')+
    '</table><p>Four-part sum · '+(r.proximate_sum_pct?r.proximate_sum_pct+'%':'incomplete')+'<br>Heating value · '+r.heat_ar_kcal_kg+' kcal/kg</p>'+
    (r.row==='1'?'<small>The text gives sulfur at 0.36% on an unknown basis. No sample key connects it to this row.</small>':'')+
    (r.row==='6'?'<small>Ingei has zone B here but D on the preceding map.</small>':'')+
    url('jogmec.pdf','Fig. 3.6-5 · row '+r.row,170)+' · '+link(repo+'Brunei.csv','All ten assays'))
   return
  }
  $('shBody').innerHTML=head+'<p>Why place a coal mine here? The '+url('str.pdf','Muara visitor map',1)+' puts a mine cart northeast of the roundabout. A '+url('tunnel.html','2009 report')+' describes a tunnel nearby. A '+url('er.html','2011 field visit')+' describes ruins north of the junction. The explorers were unsure whether an opening was a shaft.</p>'+
   '<p class="gold">Approximate area only. The marker uses the rounded centre of candidate reserve 6057. No entrance, workings boundary or surviving structure is verified.</p>'+go('map/'+a.site,'Open Brooketon on the globe ↗')+
   '<article><h3>Which reserve fits?</h3><p>Two of '+a.window_features+' gazette features in the Muara search window list the Museums Department. Compare their nearest distance to the roundabout road line.</p>'+
   '<table><tr><th>Reserve</th><th>Area · ha</th><th>Gap · m</th></tr>'+
   [['6057',a.candidate_m2,a.gap_m],['2066',a.other_m2,a.other_gap_m]].map(([id,area,gap])=>'<tr><td>'+id+'</td><td>'+(area/10000).toFixed(3)+'</td><td>'+gap+'</td></tr>').join('')+
   '</table><figure class="bnPlot"><figcaption>Distance to roundabout line · metres</figcaption>'+
   [['6057',a.gap_m],['2066',a.other_gap_m]].map(([k,gap])=>'<div><span>'+k+'</span><span class="bnBar"><b style="width:'+100*gap/1300+'%"></b></span><span>'+fmt(Math.round(gap))+' m</span></div>').join('')+
   '</figure><p>The '+url('ms.pdf','2006 order',3)+' lists 62.205 acres or 25.173 ha. GR 6057 is '+Math.abs(a.relative_pct).toFixed(2)+'% smaller. Its plan field is blank. The '+url('mmn18.pdf','minister’s reply',210)+' gives 62 acres and 25.7 ha, which are not equivalent.</p>'+
   '<small>Road geometry checks the landmark. The two sources locate its centre '+a.junction_check_m.toFixed(1)+' m apart. That is not mine accuracy. The farthest candidate vertex is '+a.farthest_vertex_m+' m from the marker.</small>'+
   link('https://geoportal.survey.gov.bn/map','Survey Department · search Gazette 6057')+' · '+link('https://www.openstreetmap.org/way/157482417/history/13','© OpenStreetMap contributors')+' · '+link(repo+'Brunei-area.csv','Calculation')+
   '</article><article><h3>Still unplaced</h3><p>Buang Tawar on Berambang Island supplied steam launches. The published locality does not locate a pit. Buli Hill and Kianggeh are separate leads.</p>'+url('jogmec.pdf','JOGMEC pp. 144–146',166)+' · '+link(repo+'Brunei-sources.csv','Queries and fingerprints')+'</article>'
 }
 function malaysia(mode){
  const d=borneoStudy,m=d.meta
  const nav='<nav class="bnTabs">'+go('malaysia','Raman',!mode)+go('malaysia/heat','Thermal',mode==='heat')+go('malaysia/growth','Growth',mode==='growth')+go('malaysia/bau','Bau fluids',mode==='bau')+'</nav>'
  const head='<h3>Malaysia · quartz and trapped fluids</h3>'+nav
  const sites=(rows)=>pick('mySite','Locality',all('All localities',rows.map(r=>r.site)))
  const site=r=>!$('mySite').value||r.site===$('mySite').value
  const ref=(p,label)=>link(d.links['pen.pdf']+'#page='+p,label)
  if(mode==='bau'){
   $('shBody').innerHTML=head+'<p>Bau district · Sarawak, Borneo. These preliminary ranges apply to different materials. They do not describe a single inclusion cooling.</p>'+
    '<article><h3>Calcic skarn and Type 2 veins</h3><p>Primary inclusions in quartz contain liquid, vapour and daughter minerals. Cubes were identified as halite. The paper leaves the needle-like phase unnamed here.</p><strong>Thᵥ 280–315 °C · Thₛ 185–190 °C</strong><p>The authors suggest some magmatic input. They found no KCl or K–Fe–Cl daughter phases to establish a large contribution.</p></article>'+
    '<article><h3>Crosscutting quartz</h3><p>The later quartz contains submicron liquid and vapour inclusions. No temperature is assigned to this generation.</p></article>'+
    '<article><h3>Carbonate replacement</h3><strong>Th 210–240 °C · ice melting −2.6 to −1.0 °C</strong><p>The authors describe low salinity. The NaCl equivalents discussed for US analogues are excluded.</p></article>'+
    link(d.links['bau.pdf']+'#page=13','Percival et al. (1990) · p. 13, both columns')+' · '+go('malaysia/growth','Check the order ↗')
   return
  }
  if(mode==='growth'){
   $('shBody').innerHTML=head+'<p>Read each pair locally. Coexisting minerals have no implied order. A vein type at Bau is unrelated to an inclusion type in Penjom.</p>'+
    '<div id="shFilters">'+sites(d.growth)+query('Mineral, texture or sample')+'</div>'+box
   list(d.growth,(r,q)=>site(r)&&normalize([r.earlier,r.later,r.observation,r.locator].join(' ')).includes(q),
    r=>r.id+' · '+r.site+' · '+r.later,r=>'<h3>'+esc(r.site)+' · '+r.id+'</h3><p><strong>'+esc(r.earlier)+' → '+esc(r.later)+'</strong></p><p>'+esc(r.observation)+'</p><small class="gold">'+esc(r.limit)+'</small>'+link(r.source,r.locator)+' · '+link(repo+'Malaysia-growth.csv','Growth register'))
   return
  }
  if(mode==='heat'){
   $('shBody').innerHTML=head+'<p>Tables 1 and 2 give 58 rows without Raman identifiers. Tersang repeats ten Th values. At Penjom, §5 says only Type III underwent freezing tests. Table 2 puts nine salinities under Type I.</p>'+
    '<div id="shFilters">'+sites(d.heating)+pick('myType','Inclusion type',all('Any type',d.heating.map(r=>r.type)))+query('Table row or note')+'</div>'+box
   list(d.heating,(r,q)=>site(r)&&(!$('myType').value||r.type===$('myType').value)&&(String(r.row)===q||normalize(r.caution).includes(q)),
    r=>r.site+' · '+r.type+' · row '+r.row,r=>'<h3>'+r.site+' · type '+r.type+'</h3><p>First melt · '+r.Tf_C+' °C<br>Freezing point depression as printed · '+r.FPD_C+' °C<br>Homogenisation · '+r.Th_C+' °C</p>'+
    '<p>Salinity · wt% NaCl equivalent<br>Printed · '+r.reported_wt_pct+'<br>Calculated · '+(r.calculated_wt_pct||'unavailable')+'</p>'+
    '<small>nd means no data here. The calculation uses the absolute freezing depression in the Table 1 polynomial. Extra digits show the arithmetic.</small>'+
    (r.caution?'<p class="gold">'+r.caution+'</p>':'')+
    (r.site==='Penjom'?'<small>Type I values span 4.30–8.68 in Table 2. §5 reports 4.34–9.34.</small>':r.site==='Tersang'?'<small>Table 1 reaches 9.21. §5 stops at 8.95.</small>':'')+
    link(r.source,'Table '+r.table+' · row '+r.row)+' · '+link(repo+'Malaysia-thermal.csv','Calculation register'),d.heating.find(r=>r.table===2&&r.row===19))
   return
  }
  const colors=['#90dfd1','#e2b96a','#bcabf2']
  const mix=[1,2,5]
  const bars=['Tersang','Selinsing','Penjom'].map(place=>{
   const rows=d.samples.filter(r=>r.site===place)
   return '<div><span>'+place+'</span><span class="bnGroup">'+rows.map(r=>'<span class="bnBar" title="'+esc(r.sample)+'">'+
    mix.map((j,k)=>'<b style="background:'+colors[k]+';height:'+r.printed[j]+'%"></b>').join('')+'</span>').join('')+'</span><span>'+rows.length+'</span></div>'
  }).join('')
  $('shBody').innerHTML=head+'<p>Type I inclusions in quartz. Gas-phase mole percentages omit the water and dissolved salts needed for a broth. Sample codes join the two sources. Neither assigns a growth band to each analysis.</p>'+
   '<figure class="bnPlot" id="bnMix"><figcaption>Each bar is one analysis · Table 3 order</figcaption>'+bars+
   '<small>'+mix.map((g,i)=>'<span style="color:'+colors[i]+'">'+m.gases[g]+'</span>').join(' · ')+'　Full gas composition</small></figure>'+
   '<div id="shFilters">'+sites(d.samples)+pick('myGas','Reported composition',[['','All gas mixtures'],['CH4','Includes methane'],['N2','Includes nitrogen'],['nd','Workbook non-detection']])+query('Raman sample code')+'</div>'+box
  list(d.samples,(r,q)=>{
   const g=$('myGas').value
   return site(r)&&normalize(r.sample).includes(q)&&(!g||(g==='nd'?r.workbook.includes('nd'):r.printed[m.gases.indexOf(g)]>0))
  },r=>r.sample+' · '+r.site,r=>{
   const col=i=>String.fromCharCode(65+i)+r.xls
   const portion=mix.map((i,k)=>r.printed[i]?'<span style="color:'+colors[k]+'">'+m.gases[i]+' '+r.printed[i]+'%</span>':'').filter(Boolean)
   return '<h3>'+r.sample+' · '+r.site+'</h3><strong>'+portion.join(' · ')+'</strong><p>Dilor SuperLabram · 514.5 nm · Geoscience Australia</p>'+
    (r.workbook.includes('nd')?'<p class="gold">CO₂ at O27 is nd, meaning not detected. The article prints 0. E27 contains 635 at the 1285 cm⁻¹ band. F27 is blank. Keep the lab result as reported.</p>':'')+
    '<small>Both composition columns use mol%. GASRATIO · 16 November 2010.</small><table><tr><th>Gas</th><th>Table 3</th><th>S1</th><th>Cell</th></tr>'+
    m.gases.map((g,i)=>'<tr><td>'+g+'</td><td>'+r.printed[i]+'</td><td>'+(r.workbook[i]==='nd'?'nd':Number(r.workbook[i].toFixed(6)))+'</td><td>'+col(13+i)+'</td></tr>').join('')+'</table>'+
    '<details><summary>Raman bands · '+r.signals.filter(v=>v!=='').length+' entries</summary><small>Column labels give the shift in cm⁻¹. The sheet does not specify a unit for the entries below. A blank is not a zero.</small>'+
    '<table><tr><th>Gas</th><th>cm⁻¹</th><th>Entry</th><th>Cell</th></tr>'+m.channels.map((g,i)=>'<tr><td>'+g+'</td><td>'+m.shifts[i]+'</td><td>'+(r.signals[i]===''?'blank':r.signals[i])+'</td><td>'+col(i+3)+'</td></tr>').join('')+'</table></details>'+
    '<p>'+ref(13,'Table 3 · row '+r.row)+' · '+link(m.archive,'Lab workbook (ZIP)')+' · '+link(repo+'Malaysia-Raman.csv','Cell register')+'</p>'+
    (r.site==='Penjom'?'<small>COM00973.00 is a Penjom processing reference. No sample position is inferred from the plant.</small>':'')
  },d.samples.find(r=>r.sample==='PEN-1'))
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
 function lombardy(data,focus){
  const types={ATT:'Active quarry',CES:'Closed quarry',PUB:'Public works',ULT:'Extraction complete',FAL:'Extraction in groundwater',REC:'Reclaimed',LAG:'Reclaimed as lake',AUT:'Authorisation',ATE:'Planning area',SOS:'SOS',XXX:'Other'}
  const land={ATT:'#edc182',CES:'#dfac82',PUB:'#efd3aa',ULT:'#f0b886',FAL:'#ada6e6',REC:'#78c99e',LAG:'#53cef7',AUT:'#adb5bf',ATE:'#a3a6bb'}
  const rows=data.rows.filter(r=>r[7].startsWith('LOM-'))
  const current=rows.find(r=>r[7]==='LOM-'+focus)||rows.find(r=>r[7]==='LOM-1862')
  const group=r=>data.regional[r[7]].lom
  const theme=(r,gate)=>gate==='flags'?group(r)[2]:gate==='equal'?group(r)[3]:
    gate==='archive'?r[6]==='Archived quarry':group(r)[6].some(([i,,t])=>i!==11&&t===gate)
  const base='https://www.cartografia.servizirl.it/arcgis4/rest/services/CATMC/Cave_Miniere_Read/MapServer/'
  $('shBody').innerHTML='<h3>Where did the quarry lake form?</h3><p>3,234 Lombardy quarry IDs. The region mapped lake reclamation under 26 IDs. Nine still carry an active status. A lake polygon describes a particular area, and water levels today remain unknown.</p>'+
   '<div id="shFilters">'+pick('loGate','Show',[['','All quarry IDs'],['LAG','Reclaimed as lake'],['FAL','Extraction in groundwater'],['flags','Layer and status disagree'],['equal','Shared geometry'],['archive','Archived working only']])+
   query('Code, material, province or municipality')+'</div>'+box+
   '<p>Regione Lombardia · '+link('https://geodati.gov.it/geoportale/visualizzazione-metadati/scheda-metadati?metadataid=r_lombar:c3967615-07dc-4dc2-9048-e0756084234c','Catasto cave')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Translated, grouped and simplified. 83 permit or planning IDs are held in the '+link(repo+'Lombardy-quarries.csv','decision table')+'.</p>'+
   go('gorno','Gorno · a separate fluid study ↗')+go('map/CKI-9','Cocos · beach extraction ↗')
  list(rows,(r,q)=>(!$('loGate').value||theme(r,$('loGate').value))&&normalize([r[2],r[4],r[7],r[9],data.regional[r[7]].place35?.[0],data.regional[r[7]].raw].join(' ')).includes(q),
   r=>r[2]+' · '+r[9],r=>{
    const id=r[7],v=data.regional[id],[state,start,warning,shared,xy,scale,marks]=group(r)
    const ordered=marks.slice().sort((a,b)=>b[3]-a[3])
    const colour=t=>land[t]||'#bab9bd'
    const lake=marks.some(([i])=>i===7)
    return '<h3>'+esc(r[2])+'</h3><small>'+esc(r[9])+' · '+esc(v.raw||'Material unknown')+' · '+esc(r[4]||'No specific product')+'</small>'+
     '<p>STATO · '+esc(state)+' ('+(state==='Attiva'?'active':'closed')+')'+(start?' · '+esc(start):'')+'</p>'+
     (v.place35?'<p>Marker · '+esc(v.place35[0])+' · '+v.place35[2]+' m from its boundary</p>'+
      '<small>Municipal areas within the selected polygon · m²<br>'+esc(v.place35[1]).split(' | ').join('<br>')+'<br>'+link(repo+'Lombardy-municipal.csv','Istat · January 2026')+'</small>'+
      (v.place35[3]==='CH'?'<p class="gold">Swiss on the coarse map, Italian on the municipal map.</p>':'')+
      (id==='LOM-4071'?'<p class="gold">Romagnese is in Lombardy. The marker falls across the regional boundary in Emilia-Romagna.</p>':''):'')+
     (warning?'<p class="gold">Layer and status disagree. The map class and STATO give opposite answers. Current activity is unresolved.</p>':'')+
     (shared?'<p class="gold">At least one identical geometry with CAVA '+esc(shared)+'. Site identity is open.</p>':'')+
     (lake?'<p>Blue marks land classified as reclaimed as lake. The gold point locates the quarry record. The two can be separated.</p>':'')+
     '<div id="loPlan"><svg class="study35" viewBox="0 0 320 228" role="img" aria-label="Quarry plans, north up. Highlight individual features using the buttons below.">'+
     ordered.map(([i,oid,t,a,date,path])=>'<path data-oid="'+oid+'" fill-rule="evenodd" fill="'+colour(t)+'" fill-opacity="'+(t==='LAG'?'.74':'.15')+'" stroke="'+colour(t)+'" stroke-width="1.3" '+(i===11?'stroke-dasharray="4 3"':'')+' d="'+path+'"/>').join('')+
     '<circle cx="'+xy[0]+'" cy="'+xy[1]+'" r="4" stroke="#162a36" fill="#ffda74"/><path d="M12 209v5h100v-5" stroke="#badadb" fill="none"/><text x="119" y="217">'+scale+' m</text><text x="285" y="217">N ↑</text></svg>'+
     '<small>North up · dashed outlines are archived. Select any object to isolate it. The scale and outlines are approximate.</small>'+
     '<button class="inlineButton" data-lo="all" aria-pressed="true">All outlines</button>'+
     marks.map(([i,oid,t,a,date])=>'<article><button class="inlineButton" data-lo="'+oid+'" aria-pressed="false"><span style="color:'+colour(t)+'">■</span> '+(types[t]||'Unclassified')+' · '+oid+'</button>'+
      '<small>'+a.toLocaleString('en-US')+' m² · '+link(base+i+'/query?objectIds='+oid+'&outFields=*&f=pjson','Layer '+i+' · '+(t||'no theme'))+(date?' · archived '+date:'')+'</small></article>').join('')+
     '</div><p>'+esc(v.locator)+' · interior marker. Overlapping areas cannot be summed.</p>'+go('map/'+id,'Show on globe ↗')+
     link('https://syntaxswine.github.io/mineral-globe/#registers/lombardy/'+id.slice(4),'Link to this plan')
   },current)
  $('shDetail')?.closest('#shList').addEventListener('click',e=>{
   const button=e.target.closest('[data-lo]')
   if(!button)return
   const k=button.dataset.lo
   $('loPlan').querySelectorAll('[data-oid]').forEach(p=>p.style.display=k==='all'||k===p.dataset.oid?'':'none')
   $('loPlan').querySelectorAll('[data-lo]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)))
  })
 }
 function gorno(d,mode){
  const nav='<nav>'+go('gorno','111 inclusions',!mode)+go('gorno/raman','Raman bands',mode==='raman')+go('gorno/growth','Growth',mode==='growth')+go('lombardy','Quarry plans')+'</nav>'
  const head=nav+'<h3>Gorno · fluids in two hosts</h3><p>'+link('https://doi.org/10.1016/j.oregeorev.2025.106737','Giorno et al. (2025)')+' · Lombardian Alps. District samples have no established link to the quarry IDs.</p>'
  if(mode==='growth'){
   $('shBody').innerHTML=head+'<p>Four stages across several mineralized areas. Local textures can overlap. Stage 3 and stage 4 both belong to the ore story. No stage number is assigned to a particular inclusion here.</p>'+
    d.stages.map(r=>'<article><b>Stage '+r.stage+' · '+r.kind+'</b><p>'+esc(r.claim)+'</p>'+link(r.source,r.locator)+'</article>').join('')
   return
  }
  if(mode==='raman'){
   $('shBody').innerHTML=head+'<p>Micro-Raman detected methane in 11 of 20 primary inclusions tested. The spectra have no individual A3 key here. Band positions give evidence of presence, without concentrations.</p>'+
    '<table><tr><th>Species</th><th>cm⁻¹</th><th>Panel</th></tr>'+d.bands.map(b=>'<tr><td>'+b.species+'</td><td>'+b.shift_cm_inverse+'</td><td>'+link(b.source,b.panel)+'</td></tr>').join('')+
    '</table><p class="gold">Figure B1a describes a vapour spectrum. The main text discusses water bands in liquid. Phase attribution stays open.</p>'+link(d.paper+'#page=15','§4.2.3')+' · '+link(d.methods+'#page=6','Appendix §1.5')
   return
  }
  const domains={p:'Primary',s:'Secondary',uc:'Undetermined cluster',isoc:'Isolated cluster',pr:'Undefined code'}
  const match=(r,q)=>!q||normalize([r.sign,r.sample,r.area,r.row].join(' ')).includes(q)
  const host=r=>r.host==='Sphalerite'
  const filter=(r,q)=>match(r,q)&&(!$('goHost').value||r.host===$('goHost').value)&&(!$('goDomain').value||r.domain===$('goDomain').value)
  $('shBody').innerHTML=head+'<p>111 of 370 inclusions yielded usable results. Table A3 contains 41 labelled blocks. The paper reports 42 assemblages. Six rows use an undefined “pr” code.</p>'+
   '<div id="shFilters">'+pick('goHost','Host',all('Both hosts',d.values.map(r=>r.host)))+pick('goDomain','Texture',[['','All domains'],...Object.entries(domains).map(([k,v])=>[k,k+' · '+v])])+query('Area, sample, sign or row')+'</div>'+
   '<div id="goPlot"></div>'+box+'<p>Salt systems differ across populations. The authors give a combined NaCl + CaCl₂ equivalent for ore fluids and a NaCl equivalent for later fluids. Table A3 lacks a per-row model column. No value here verifies a precursor broth.</p>'+
   link(d.paper+'#page=14','Study §4.2')+' · '+link(d.methods+'#page=6','Methods §1.4')+' · '+link(d.book,'Original A1 + A3 workbook')
  function plot(){
   const rows=d.values.filter(r=>filter(r,normalize($('shSearch').value)))
   const y=a=>172-a*5.6,x=t=>36+(t-50)*2.62
   $('goPlot').innerHTML='<svg class="study35" viewBox="0 0 320 207" role="img" aria-label="Homogenization temperature against tabulated salinity. Gold circles are sphalerite, turquoise squares fluorite.">'+
    '<text x="36" y="15">Salinity · reported value</text>'+
    [0,5,10,15,20,25].map(a=>'<path d="M36 '+y(a)+'h262" stroke="#43606b"/><text x="9" y="'+(y(a)+4)+'">'+a+'</text>').join('')+
    [50,75,100,125,150].map(t=>'<text x="'+x(t)+'" y="187" text-anchor="middle">'+t+'</text>').join('')+
    '<text x="37" y="202">Homogenization temperature · °C</text>'+
    rows.map(r=>'<g data-go="'+r.row+'" transform="translate('+x(r.th_C)+' '+y(r.salinity)+')"><title>'+esc(r.sign)+'</title>'+
     (host(r)?'<circle r="3.4" fill="#ffc879"/>':'<rect x="-3" y="-3" width="6" height="6" fill="#6de4dc"/>')+'</g>').join('')+
    '</svg><small><span style="color:#ffc879">● Sphalerite</span> · <span style="color:#6de4dc">■ Fluorite</span> · click a symbol to inspect its row. Some values overlap.</small>'
   $('goPlot').onclick=e=>{
    const key=e.target.closest('[data-go]')?.dataset.go
    if(!key)return
    $('shSearch').value=rows.find(r=>String(r.row)===key).sign
    $('shSearch').dispatchEvent(new Event('input',{bubbles:true}))
   }
  }
  list(d.values,filter,r=>'A3 · '+r.row+' · '+r.sign,r=>{
   const label=r.table_A1?'A1 row '+r.table_A1+' · '+esc(r.sampling_point):'No exact A1 label for AC37A (2). AC37A is a candidate only.'
   return '<h3>'+esc(r.sample)+' · '+esc(r.area)+'</h3><p>'+r.host+' · '+r.domain+' · '+domains[r.domain]+'</p>'+
    '<small>'+label+'<br>Chip '+esc(r.chip??'unlisted')+' · FIA '+esc(r.fia)+' · inclusion '+r.inclusion+' · A3 header row '+r.block+'</small>'+
    '<table>'+[['I','Freeze °C',r.freeze_C],['J','Eutectic °C',r.te_C],['K','Hydrohalite °C',r.hh_C],['L','Ice °C',r.ice_C],['M','Salinity',r.salinity],['N','Homogenization °C',r.th_C]].map(([c,l,a])=>'<tr><th>'+c+r.row+'</th><td>'+l+'</td><td>'+(a==null?'—':+a.toFixed(5))+'</td></tr>').join('')+'</table>'+
    '<small>— means unreported. M is rounded here.</small><p>Ice-only test · '+r.binary_test.toFixed(5)+' wt% NaCl equivalent. '+(r.same_to_1e_7?'Matches M to 10⁻⁷.':'Differs from M.')+' Agreement cannot establish the actual fluid composition.</p>'+link(d.formula,'IODP Eq. 2')+' · '+link(repo+'Gorno-values.csv','Full rows')
  })
  $('shFilters').addEventListener('input',plot)
  plot()
 }
 function former(f,focus){
  const groups=new Map()
  for(const r of f.audit){
   if(!groups.has(r.district))groups.set(r.district,[])
   groups.get(r.district).push(r)
  }
  const options=[...groups.values()],cur=groups.get(focus)||groups.get('7-0199')
  const byId=new Map(f.cards.map(t=>[t.site,t]))
  const isOld=g=>g[0].review.startsWith('54')
  $('shBody').innerHTML='<h3>Where did extraction take place?</h3><p>The last comparison found 54 districts without a B deposit. Testing in the original Czech grid adds five small B contacts. Thirty of the 54 intersect a former object in the U register. One object can cross several districts.</p>'+
   '<nav>'+go('former/7-0199','Poděbrady · flooded pits')+go('former/1-0033','Bytíz · shaft 19')+go('former/7-0966','Stéblová · two districts')+go('czech','B deposits')+'</nav>'+
   '<div id="shFilters">'+query('District, material, deposit or number')+pick('oldGate','Show',[['0','All 195 earlier gaps'],['1','Original 54 leads'],['2','Among 54 · former objects'],['3','Among 54 · no geometry found'],['4','Among 54 · new B contact'],['5','Touches a mapped former deposit']],isOld(cur)?'1':'0')+'</div>'+box+
   '<details><summary>How to read these intersections</summary><p>The deposits, survey points and districts now use their original S-JTSK grid. Testing every B deposit again at the same 1 m² threshold kept 988 intersections, removed 74 and added 48. Tiny contacts can reflect the different dates and scales of the maps.</p>'+
   '<p>ČGS subregister U covers former objects. B covers exclusive deposits. Other registers can include cancelled or forecast resources, boreholes or negative exploration. Every comparison below is geographic. Check the original geometry and field history before treating two records as a single excavation.</p>'+
   link(repo+'Czech-grid.csv','Earlier and current areas')+' · '+link(repo+'Czech-followup.csv','All 195 decisions')+' · '+link(repo+'Czech-former.csv','20 former references')+'</details>'
  function kluk(){
   const w=f.wet,ratio=v=>100*v/w.area
   const v=[['U3004000 only',w.first-w.common,'#70cabd'],['Both',w.common,'#fff3c9'],['U3004001 only',w.second-w.common,'#edbc73'],['Neither',w.area-w.union,'#38546b']]
   return '<article id="klukArea"><b>Four pits worked out, a fifth nearing exhaustion</b><p>The February 2010 filing describes dredging below the water table. Earlier excavations formed lakes. The proposed extension and projected tonnages do not establish later output.</p>'+
    link(f.urls['kluk38.pdf']+'#page=7','Lakes and decision DP-188/77')+' · '+link(f.urls['kluk38.pdf']+'#page=10','Working method and pit count')+
    '<p>The 1977 district covered 98 ha. The current outline measures '+(w.area/10000).toFixed(2)+' ha. The reason for the change is open.</p>'+
    '<svg viewBox="0 0 320 21" style="display:block;width:100%;height:auto;stroke:none" aria-label="Shares of the present district">'+v.map(([name,n,color],i)=>'<rect y="0" height="20" x="'+(3.2*ratio(v.slice(0,i).reduce((s,t)=>s+t[1],0)))+'" width="'+3.2*ratio(n)+'" fill="'+color+'"/>').join('')+'</svg>'+
    '<table>'+v.map(([name,n,color])=>'<tr><td style="color:'+(color==='#38546b'?'#9eb7cc':color)+'">'+name+'</td><td>'+n.toFixed(2)+' m²</td><td>'+ratio(n).toFixed(3)+'%</td></tr>').join('')+'</table>'+
    '<p class="gold">Combined coverage '+ratio(w.union).toFixed(1)+'%. No numbered pit is assigned to a U polygon.</p>'+link(f.urls['kluke38.html'],'CENIA filing STC1232')+' · '+link(f.urls['dp38.html'],'District register')+'</article>'
  }
  function detail(rows){
   const d=rows[0]
   const mapped=d.linked_refs?d.linked_refs.split(' | '):[]
   return '<h3>'+esc(d.name)+' · '+esc(d.district)+'</h3><small>'+esc(d.resource)+' · '+link(d.district_url,'District file')+'</small>'+
    (d.district==='7-0199'?kluk():'')+(d.district==='1-0033'?go('bytiz','Go below ground · level 20 ↗'):'')+
    (d.native_B?'<p class="gold">B contact in the original grid. Check the share before inferring identity.</p>':'')+
    (d.deposit?'<table><thead><tr><th>Source ID</th><th>District</th><th>Deposit</th></tr></thead><tbody>'+rows.map(t=>'<tr><td>'+link(t.reference,t.deposit)+'<small>'+esc(t.decision)+'</small></td><td>'+t.district_pct+'%</td><td>'+t.deposit_pct+'%</td></tr>').join('')+'</tbody></table><small>Columns give the common area as a share of each whole geometry. Shares can overlap.</small>':'<p>No register polygon reaches the 1 m² reporting floor. The district listing cannot establish extraction.</p>')+
    mapped.map(k=>{const m=byId.get(k)
     return '<article><b>'+esc(m.area)+'</b><p>'+esc(m.limit)+'</p><small>'+esc(m.point)+(m.inside_district?'':' · marker outside district '+esc(m.district))+'</small>'+go('map/'+k,'Open '+m.deposit+' ↗')+' · '+link(m.source,'Survey drawing')+'</article>'
    }).join('')+(!mapped.length&&d.deposit?'<p>No new mine marker assigned from this comparison.</p>':'')
  }
  list(options,(g,q)=>{
   const d=g[0],old=isOld(g)
   return [true,old,old&&d.registers.includes('U'),old&&!d.registers,old&&d.native_B,d.linked_refs][+$('oldGate').value]&&normalize([d.district,d.resource,d.name,g.map(t=>t.deposit).join(' ')].join(' ')).includes(q)
  },g=>g[0].district+' · '+g[0].name,detail,cur)
 }
 function bytiz(f,focus){
  const b=f.bt,p=n=>f.urls['bt38.pdf']+'#page='+n
  const header='<h3>Bytíz · level 20</h3><p>Vein Bt23C cuts the gold-bearing vein 900–950 m down. The Prague National Museum holds the studied material. Shaft 19 locates the surface, and the underground sample coordinates remain unknown.</p>'+
   '<nav>'+go('map/CZU-5213600','Shaft on globe')+go('map/CZO-5944','Survey DD 5944')+go('former/1-0033','District')+'</nav>'+
   '<nav>'+[['','Raman gas'],['thermal','Thermal groups'],['bulk','Individual models'],['isotopes','Isotopes'],['growth','Growth order'],['archive','Archive']].map(([k,t])=>go('bytiz'+(k?'/'+k:''),t,k===focus)).join('')+'</nav>'
  const end='<article>'+link(p(5),'Ulmanová et al. · samples')+' · '+link(p(6),'Methods')+' · '+link(f.urls['d38.pdf']+'#page=2','Dubenec · shaft 19 dump')+'<small>The dump and the sampled vein are separate evidence. No simulator recipe has been assigned.</small></article>'
  const tr=(a,z)=>'<tr><th>'+esc(a)+'</th><td>'+esc(z||'—')+'</td></tr>'
  const cite=r=>link(r.url,'Table '+r.table+' · row '+r.row)+' · '+link(repo+'Bytiz-table'+r.table+'.csv','Export')
  function gas(){
   const colors=['#7dcfc6','#f0bc70','#cd99cf']
   const single=b.gas.filter(v=>v.reported_n===1)
   return '<article id="btGas"><b>One quartz crystal, two different bubbles</b><p>In the centre, nitrogen dominates. At the edge, methane does. Each bar represents one analysis of gas in a growth zone. Two bubbles cannot define a deposit-wide trend.</p>'+
    '<small>Raman · mol% of the gas phase</small>'+
    single.slice(1).map(t=>'<p>'+esc(t.context)+'</p><svg viewBox="0 0 300 24" style="display:block;stroke:none;width:100%;height:auto">'+[t.CO2,t.N2,t.CH4].map((x,j,v)=>'<rect x="'+3*v.slice(0,j).reduce((s,i)=>s+Number(i),0)+'" width="'+3*x+'" height="24" fill="'+colors[j]+'"/>').join('')+'</svg><table><tr>'+['CO₂','N₂','CH₄'].map((x,i)=>'<td style="color:'+colors[i]+'">'+x+' '+[t.CO2,t.N2,t.CH4][i]+'%</td>').join('')+'</tr></table>').join('')+
    link(p(17),'§4.2.3 · crystal and Figure 7')+'</article><p>Calibrated Raman peak areas give non-aqueous proportions. Ranges below span observations. Their endpoints need not occur together.</p>'+
    b.gas.filter(t=>!single.slice(1).includes(t)).map(t=>'<article><b>'+esc(t.host+' · '+t.type+' · '+t.context)+'</b><p>CO₂ '+esc(t.CO2)+' · N₂ '+esc(t.N2)+' · CH₄ '+esc(t.CH4)+' mol%</p><small>'+esc(t.limit)+'</small>'+link(t.url,'§4.2.3')+'</article>').join('')+link(repo+'Bytiz-Raman.csv','Raman comparisons')
  }
  function bulk(t){
   const a=b.thermal[+t.candidate_rows-1]
   return '<article id="btModel"><b>FI '+t.inclusion+' · trail '+t.trail+'</b><p>Carbonic homogenization '+t.Th_carbonic+' °C · CO₂ melting '+t.Tm_CO2+' °C</p>'+
    '<table>'+tr('X(H₂O)',t.X_H2O)+tr('X(CO₂)',t.X_CO2)+tr('X(CH₄)',t.X_CH4)+tr('X(N₂)',t.X_N2)+tr('Sum',t.sum_X)+tr('Density',t.density+' g/cm³')+'</table>'+
    '<p>These are calculated bulk mole fractions. Raman constrained the non-aqueous phase. The authors estimated an invisible water film ('+t.vol_H2O+' vol%).</p>'+cite(t)+' · '+link(p(20),'Water correction')+
    '<p>Candidate by trail and type C · '+a.sample+' · '+a.host+' · '+a.generation+' · '+a.Th_carbonic+' °C. Table 6 gives no sample code.</p>'+cite(a)+
    (t.trail==='3'?'<p class="gold">Trail 3 · Table 3 gives two measurements up to 29.1 °C. The two entries in Table 6 reach 28.8 °C. No value corrected.</p>':'')+'</article>'
  }
  function thermal(t){
   return '<article><b>'+esc([t.sample,t.host,t.type,t.generation].join(' · '))+'</b><p>'+t.n+' measurements · '+(t.trail?'trail '+t.trail:'no trail column')+'</p>'+
    '<table>'+[['Total Th',t.Th_total],['Carbonic Th',t.Th_carbonic],['CO₂ melting',t.Tm_CO2],['Initial melting',t.Ti],['Hydrohalite',t.Tm_hydrohalite],['Ice',t.Tm_ice],['Clathrate',t.Tm_clathrate],['Fill fraction',t.F],['Salinity',t.salinity]].map(a=>tr(...a)).join('')+'</table><small>Temperatures in °C · salinity in wt% NaCl equivalent · dashes indicate blank or unavailable fields. P primary, PS pseudosecondary, S secondary. A question mark preserves uncertainty.</small>'+cite(t)+'</article>'
  }
  if(focus==='archive'){
   $('shBody').innerHTML=header+'<h3>Where to look for the level plan</h3><p>DIAMO archive 640000010 · Start with fonds 47 for JD Bytíz in Dubenec, then Příbram fonds 5. Compare the block maps and surveying drawings against the original museum labels. The catalogue lists the files. The plans and accession cards remain unseen.</p>'+
    '<small>Collection and finding-aid numbers are different systems. Dates describe archive coverage. They do not date the extraction of a particular sample.</small>'+
    f.archive.map(x=>'<article class="btArchive"><small>'+esc(x.series)+'</small><b>'+link(x.source,x.number+' · '+x.subject)+'</b><p>'+esc(x.span)+(x.aid_year?' · aid prepared '+x.aid_year:'')+'</p></article>').join('')+
    link(repo+'Bytiz-archive.csv','Archive locators')+' · '+link('https://www.diamo.cz/archiv-diamo/fondy-sbirky','DIAMO collections')+end
   return
  }
  if(focus==='thermal'||focus==='bulk'){
   const model=focus==='bulk',items=model?b.bulk:b.thermal
   $('shBody').innerHTML=header+(model?'<p>15 carbonic inclusion models. These overlap the grouped thermal evidence.</p>':'<p>130 plus 431 measurements across 67 groups reconcile to the 561 inclusions in the methods. Ac and AC are different reported classes.</p>')+
    '<div id="shFilters">'+query(model?'Inclusion ID or trail':'Sample or mineral')+(!model?pick('btHost','Reported class',[['','All classes'],...options(items.map(r=>r.type))]):'')+'</div>'+box+end
   list(items,(r,q)=>(model||!$('btHost').value||r.type===$('btHost').value)&&normalize([r.inclusion,r.sample,r.host,r.trail].join(' ')).includes(q),
    r=>model?'FI '+r.inclusion+' · trail '+r.trail:r.table+'.'+r.row+' · '+[r.sample,r.host,r.type,r.generation].join(' · '),model?bulk:thermal,items[0])
   return
  }
  $('shBody').innerHTML=header+(focus==='growth'?'<p>Replacement, overgrowth and crosscutting constrain local order. The minerals on one side of an arrow need not be ordered. The final three examples come from other veins.</p>'+
   b.growth.map(t=>'<article class="btEvent"><small>'+esc(t.locality+' · '+t.sample)+'</small><b>'+esc(t.earlier)+' → '+esc(t.later)+'</b><p>'+esc(t.process)+'</p>'+link(t.url,t.locator)+'</article>').join('')+link(repo+'Bytiz-growth.csv','Growth evidence'):
   focus==='isotopes'?'<p>Mineral measurements and calculated fluid ranges in ‰. Carbon uses V-PDB and oxygen uses V-SMOW. A dash is an absent value. The authors excluded one rim outlier.</p>'+
   b.stable.map(t=>'<article><b>'+esc(t.sample+' · '+t.mineral+' · stage '+t.stage)+'</b><table>'+tr('Mineral δ¹³C',t.d13C_mineral)+tr('Mineral δ¹⁸O',t.d18O_mineral)+tr('Temperature',t.temp+' °C')+tr('Fluid δ¹³C',t.d13C_fluid_calc)+tr('Fluid δ¹⁸O',t.d18O_fluid_calc)+'</table>'+cite(t)+'</article>').join(''):gas())+end
 }
 function czech(data,focus){
  const {deposits,districts,services}=data.czech
  const site=k=>data.regional['CZB-'+k]
  const dds=k=>data.regional['CZO-'+k].dd
  const lookup=(feed,oid)=>services[feed]+'/query?where='+ (feed==='cs'?'OBJECTID':'objectid')+'%3D'+oid+'&outFields=*&returnGeometry=false&f=pjson'
  const keys=Object.keys(deposits).sort((a,b)=>site(a).name.localeCompare(site(b).name,'cs'))
  const here=deposits[focus]?focus:'3071221'
  $('shBody').innerHTML='<style>#czPlan{display:block;width:100%;height:auto;pointer-events:auto;stroke:none;background:#092129;border:1px solid #345760;border-radius:8px}#czPlan circle{cursor:pointer}#czPlan circle:hover{fill:white}#czPlan text{font:12px system-ui;fill:#badbd3}#shBook #czPick button{float:none;transform:none}</style>'+
   '<h3>What lies inside a Czech deposit?</h3><p>1,012 deposit IDs with a history of extraction. A deposit can span several workings. Different IDs can cover the same ground.</p>'+
   '<nav>'+go('former','Follow 54 district leads')+go('bytiz','Bytíz · level 20')+go('czech/3071221','Odra · shared ground',here==='3071221')+go('czech/3240500','Hamr · four districts',here==='3240500')+'</nav>'+
   '<div id="shFilters">'+query('Deposit, material, number or archive reference')+
   pick('czGate','Compare',['All deposits','Fourteen border conflicts','Overlapping deposit IDs at DD points','No DD points','Marker outside intersecting districts','No district intersection'].map((t,i)=>[String(i),t]),'0')+'</div>'+box+
   '<small>Česká geologická služba · B and DD · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Adapted geometry and English search terms. ČÚZK · RÚIAN state and mining districts.</small>'+
   '<details><summary>Read the selection rules</summary><p>All 2,245 drawings agree across two ČGS services on drawing number and nine other fields. Excluded 414 unmined and 97 borehole deposit IDs. The separate DD layer covers 30,966 entries, including exploratory works and non-workings. 89 positions are withheld. Choose the separate DD source in the mine directory to search the other 30,877.</p><p>District intersections start at 1 m². Tiny slivers can result from projection or drawing precision. 188 of the 969 districts lack an overlap with a selected deposit. Permitted ground and deposit geometry alone give no extraction volume.</p>'+
   link(repo+'Czech-deposits.csv','Drawings')+' · '+link(repo+'Czech-observations.csv','All DD rows')+' · '+link(repo+'Czech-districts.csv','Districts')+' · '+link(repo+'Czech-intersections.csv','Intersections')+'</details>'
  function detail(k){
   const s=site(k), z=deposits[k], [world,edge,inside,hits]=z.comparison
   const points=z.dd.map(dds), rings=z.rings, coords=rings.flat(), cs=Math.cos(s.lat*Math.PI/180)
   const bounds=j=>[Math.min(...coords.map(p=>p[j])),Math.max(...coords.map(p=>p[j]))]
   const [w,e]=bounds(0),[a,b]=bounds(1), scale=Math.min(368/((e-w)*cs),208/(b-a))
   const X=x=>(200+(x-(w+e)/2)*cs*scale).toFixed(2),Y=y=>(122-(y-(a+b)/2)*scale).toFixed(2)
   const trace=rs=>rs.map(r=>'M'+r.map(([x,y])=>X(x)+' '+Y(y)).join('L')+'Z').join('')
   const overlaps=[...new Set(points.flatMap(r=>r[14]))].filter(v=>v!==k)
   const paths=hits.map(([n])=>'<path d="'+trace(districts[n].outline)+'" fill="none" stroke="#f6c976" stroke-dasharray="5 3" stroke-width="1.6"/>').join('')
   const map='<svg id="czPlan" viewBox="0 0 400 246" aria-label="Deposit, district edges and survey points. North up.">'+
    '<path d="'+trace(rings)+'" fill-rule="evenodd" fill="#205457" stroke="#8de0cf" stroke-width="1.8"/>'+paths+
    points.map(d=>'<circle data-dd="'+d[0]+'" cx="'+X(d[1])+'" cy="'+Y(d[2])+'" r="3.1" stroke="#092129" stroke-width=".7" fill="'+(d[14].length>1?'#ffa796':'#def8ff')+'"><title>'+esc(d[3])+'</title></circle>').join('')+
    '<path pointer-events="none" transform="translate('+X(s.lon)+' '+Y(s.lat)+')" d="M-6 0L0 -6L6 0L0 6Z" fill="#f5da85" stroke="#08212b"/><text x="12" y="19">↑ N</text></svg>'
   return '<section id="czPick"><h3>'+esc(s.name)+'</h3><p>B '+k+' · '+esc(s.status)+' · '+esc(s.method)+'</p>'+
    '<small>'+esc(s.raw)+' · '+esc(z.minerals||'No mineral field')+'</small>'+map+
    '<small>Teal deposit · gold district edges · diamond reference point. White dots lie in one deposit, coral dots in several. Simplified outlines, north up.</small>'+
    '<p>'+z.dd.length+' DD points inside · '+hits.length+' intersecting districts. '+(inside.length?'Reference point inside '+inside.join(', ')+'.':'Reference point outside all districts.')+'</p>'+
    (world==='CZ'?'':'<p class="gold">World map · '+esc(data.areaName(world))+'. RÚIAN places the point '+fmt(edge)+' m inside Czechia.</p>')+
    (points.length?pick('czPoint','Choose a dot or a DD observation',points.map(d=>[String(d[0]),d[0]+' · '+d[3]]))+'<div id="czObs"></div>':'')+
    (overlaps.length?'<p>The same observation can appear inside other B outlines. This does not identify a shared operation.</p><nav>'+overlaps.map(n=>go('czech/'+n,n)).join('')+'</nav>':'')+
    go('map/CZB-'+k,'Deposit on globe ↗')+
    (hits.length?'<h4>District shares</h4><small>Percentages use each entire area as denominator. Values rounded to 0% can represent slivers.</small>'+
     [...hits].sort((a,b)=>b[1]-a[1]).map(([n,m,p,q])=>'<article>'+link(districts[n].url,n+' · '+districts[n].name)+'<small>'+esc(districts[n].mineral||'Unlisted')+' · '+fmt(m)+' m² · '+p+'% of deposit · '+q+'% of district</small></article>').join(''):'')+
    '<h4>Drawing numbers · cross-check</h4>'+z.drawings.map(([gf,id,archive,other])=>'<p>'+link(lookup('ca',id),gf)+' · '+link(lookup('cs',other),'Second service')+'<small>'+esc(archive||'No archive code')+'</small></p>').join('')+'</section>'
  }
  const gate=k=>{
   const z=deposits[k],[world,,inside,hits]=z.comparison
   return [true,world!=='CZ',z.dd.some(n=>dds(n)[14].length>1),!z.dd.length,!inside.length&&hits.length>0,!hits.length][+$('czGate').value]
  }
  const body=$('shBody')
  function choose(){
   const t=$('czPoint')
   if(!t)return
   const d=dds(t.value)
   body.querySelectorAll('[data-dd]').forEach(el=>{const on=el.dataset.dd===t.value;el.setAttribute('r',on?6:3.1);el.setAttribute('stroke',on?'#ffdf7b':'#092129');el.setAttribute('stroke-width',on?2:.7);if(on)el.parentNode.appendChild(el)})
   $('czObs').innerHTML='<p>'+esc(d[6])+' · '+esc(d[4])+' · '+esc(d[7]||'Unlisted')+'</p><small>'+esc(d[12]||'No archive code')+'</small>'+go('map/CZO-'+d[0],'DD '+d[0]+' on globe ↗')+' · '+link(lookup('cd',d[11]),'ČGS record')
  }
  body.onclick=e=>{if(e.target.dataset.dd){$('czPoint').value=e.target.dataset.dd;choose()}}
  body.onchange=e=>{if(e.target.id==='czPoint')choose()}
  list(keys,(k,q)=>gate(k)&&normalize([k,site(k).name,site(k).raw,site(k).primary,site(k).secondary,deposits[k].minerals,deposits[k].drawings.flat()].join(' ')).includes(q),
   k=>site(k).name+' · '+k,detail,here,choose)
 }
 function trebic(d,focus){
  const row=d.readings[+focus-1]||d.readings[0]
  const bars=d.readings.map(r=>{
   const [lo,hi]=r.Th_tot_C?r.Th_tot_C.split('–').map(Number):[317,317]
   const active=r===row
   return '<button data-shelf="trebic/'+r.row+'" aria-pressed="'+active+'"><strong>'+r.sample+' · '+r.host+' · '+r.origin+'</strong><small style="margin:3px 0">'+(r.Th_tot_C||'317 · decrepitation')+' °C</small><i style="display:block;border-radius:3px;height:6px;margin-left:'+((lo-150)/2.5)+'%;width:'+Math.max(1,(hi-lo)/2.5)+'%;background:'+(r.Th_tot_C?active?'#f6d68e':'#77cfc5':'#ff9485')+'"></i></button>'
  }).join('')
  $('shBody').innerHTML='<style>#czThermal button{display:block;float:none;transform:none;text-align:left;padding:7px 10px;width:100%;height:auto;border-radius:6px;margin:3px 0;font-size:12px}#czThermal i{position:static;transform:none;float:none;border:none;min-width:0}</style>'+
   '<h3>Svatoslav · what was trapped?</h3><p>Buriánek, Dolníček & Novák (2016) · Třebíč Pluton. Raman analysis detected methane in bubbles. The composition ranges below come from modeling.</p>'+
   '<small>Choose a Table 6 row · total homogenization from 150 to 400 °C. The coral tick marks decrepitation. P primary · PS pseudosecondary · S secondary · ? uncertain.</small>'+
   '<div id="czThermal">'+bars+'</div><article id="czReading">'+link(row.url,row.locator)+'<p>'+row.sample+' · '+row.rock+' · '+row.host+' · '+row.phase+'</p>'+
   '<p>'+(row.Th_tot_C?'Th '+row.Th_tot_C:'Decrepitation 317 · no Th')+' °C · freezing '+row.Tf_C+' · eutectic '+row.Te_C+' · ice melt '+row.Tm_ice_C+' · clathrate melt '+row.Tm_clathrate_C+'</p>'+
   '<small>'+row.method+' · all temperatures in °C. n.d. undetermined · n.a. authors report no clathrate-forming gas.</small><p class="gold">'+row.identity+'</p>'+
   link(row.url.replace('page=17','page=4'),'Table 1 and methods')+' · '+link(row.url.replace('page=17','page=16'),'§4.4 and Figure 10')+'</article>'+
   d.evidence.map(r=>'<article><b>'+esc(r.kind)+' · '+esc(r.group)+'</b><p>'+esc(r.observation)+'</p><small>'+esc(r.limit)+'</small>'+link(r.url,r.locator)+'</article>').join('')+
   link(repo+'Trebic-inclusions.csv','All measurements')+' · '+link(repo+'Trebic-evidence.csv','Gas and growth evidence')
 }
 function diego(d){
  $('shBody').innerHTML='<h3>Diego Garcia · which excavation?</h3><p>'+esc(d.observation)+'</p>'+
   link(d.url,d.locator)+' · '+link(d.transcript,'Transcript and photographs')+
   '<p class="gold">'+esc(d.position)+'</p>'+go('map/IOR-1','Show atoll ↗')+'<p>'+esc(d.limit)+'</p>'+
   '<article><b>Three different kinds of ground</b><p>The '+link(d.construction,'construction history')+' describes land borrow pits, shelf material and dredge fill. '+link(d.lagoon,'Hamylton and East (2012)')+' compare lagoon depths. Neither ties a particular photographed pit or a lagoon channel to the road works described in the letter.</p>'+
   link('https://www.geonames.org/1282575/','GeoNames · CC BY 4.0')+' · '+link(repo+'Diego-Garcia.csv','Source record')+'</article>'
 }
 function islands(d,focus){
  const r=d.find(t=>t.site===focus)||d[0]
  const tk=r.country==='TK'
  $('shBody').innerHTML='<h3>Where did people dig?</h3><p>Six locality references. One marker may cover several places where material was taken.</p>'+
   '<nav>'+d.map(t=>go('islands/'+t.site,t.name.split(' · ')[0],r===t)).join('')+'</nav>'+
   '<article id="islandProof"><small>'+r.site+' · '+esc(r.area)+'</small><strong>'+esc(r.name)+'</strong>'+
   '<p>'+esc(r.material)+' · '+esc(r.period)+'</p><p>'+esc(r.evidence)+'</p><small class="gold">'+esc(r.limit)+'</small>'+
   link(r.url,r.locator)+'<h3>How to read the marker</h3><p>'+esc(r.control)+'</p>'+
   '<table><tr><th>Anchor</th><td>'+esc(r.anchor)+'</td></tr><tr><th>Reference</th><td>'+r.latitude+'°, '+r.longitude+'°</td></tr>'+
   '<tr><th>GeoNames</th><td>'+link('https://www.geonames.org/'+r.gazetteer+'/',r.label+' · '+r.gazetteer)+'</td></tr>'+
   '<tr><th>Island polygon</th><td>'+link(r.geometry_url,(r.island_name||'Unnamed')+' · '+r.island_id)+'</td></tr></table>'+
   (r.inside_island?'<small>Inside the finer island polygon. This supports the locality only.</small>':
    '<p class="gold">NN2 falls '+r.outside_m+' m outside the finer polygon. The field coordinate stays where it was reported.</p>')+
   '<small>'+link(r.control_page,tk?'Survey cross-check':'TAAF account')+' · '+esc(r.linework)+' · '+link('https://creativecommons.org/licenses/by/4.0/','GeoNames CC BY 4.0')+'</small>'+
   go('map/'+r.site,'Locate '+r.site+' ↗')+'</article><p>'+link(repo+'Island-workings.csv','Six location checks')+'</p>'
 }
 function sayan(d,mode){
  const el=$('shBody')
  const nav='<nav>'+go('sayan','15 inclusions',!mode)+go('sayan/growth','Growth diagram',mode==='growth')+
   go('sayan/positions','Three positions',mode==='positions')+go('sayan/kultuma','Kultuma gases',mode==='kultuma')+'</nav>'
  const zun='<h3>Zun-Kholba · Eastern Sayan</h3>'
  if(mode==='positions'){
   el.innerHTML=nav+zun+'<p>Underground gold extraction is documented. The operator dates industrial production at Kholbinsky to 1986. The study dates mining at this deposit to 1992. The two accounts may cover different operations.</p>'+
    link(d.operator,'Z.GOLD')+' · '+link(d.mine.replace('page=5','page=3'),'Discovery in 1955')+' · '+link(d.mine,'Underground samples')+
    '<p class="gold">The MRDS name is a candidate. No position has been used to place the samples.</p>'+
    d.pairs.map(r=>'<article>'+link(r.first_url,r.first)+'<small>'+r.lat1.toFixed(5)+'°, '+r.lon1.toFixed(5)+'°</small>'+
     link(r.second_url,r.second)+'<small>'+r.lat2.toFixed(5)+'°, '+r.lon2.toFixed(5)+'°</small><strong>'+r.distance_km+' km apart</strong></article>').join('')+
    '<p>'+go('map/10304328','See the original MRDS point ↗')+'</p>'+link(repo+'Sayan-positions.csv','All coordinate pairs')
   return
  }
  if(mode==='growth'){
   const groups=Array.from({length:19},(_,i)=>d.bars.filter(t=>t.row===i+1))
   el.innerHTML=nav+zun+'<p>Read across each row to see where the authors placed its mineral in Table 2. Select a row to check the original marks.</p>'+
    '<div id="syBars"><div><b>Mineral</b><span>Pre-ore</span><span>Ore stage</span></div>'+
    groups.map((g,i)=>'<button data-sy="'+i+'" aria-pressed="false"><b>'+esc(g[0].mineral)+'</b><span>'+
      g.map(r=>'<i class="'+(r.stage==='Pre-ore'?'syPre':'syOre')+'" style="left:'+((r.left_pt-149)/4)+'%;width:'+((r.right_pt-r.left_pt)/4)+'%"></i>').join('')+
      '<em>'+g.map(r=>r.stage).join(', ')+'</em></span></button>').join('')+'</div>'+
    '<p id="syRead" aria-live="polite"></p><small>Horizontal extent follows the printed graphic. No calibrated dates or durations.</small>'+
    '<p class="gold">The text calls the third, Bi–Te assemblage the oldest. The diagram places its minerals to the right of the base-metal group. Their relative timing remains open.</p>'+
    link(d.prose,'Compare p. 13')+' · '+link(d.bars[0].url,'Table 2')+' · '+link(repo+'Sayan-bars.csv','23 bar positions')
   const choose=j=>{
    for(const b of $('syBars').querySelectorAll('button'))b.setAttribute('aria-pressed',String(+b.dataset.sy===j))
    const g=groups[j]
    $('syRead').textContent='Row '+g[0].row+' · '+g[0].printed+' · '+g.map(t=>t.stage+' '+t.left_pt+'–'+t.right_pt).join(' / ')+' PDF points from left'
   }
   $('syBars').onclick=e=>{const b=e.target.closest('button');if(b)choose(+b.dataset.sy)}
   choose(13)
   return
  }
  if(mode==='kultuma'){
   el.innerHTML=nav+'<h3>Kultuma · Eastern Transbaikalia</h3><p>Separate district. Fourteen groups in quartz from five samples, summarized by microthermometry and Raman spectroscopy.</p>'+
    '<p class="gold">Four pressure ranges differ by 1,000× between Table 3 and the text. Both say bar. Neither is converted here.</p>'+
    pick('syGroup','Table 3 · data column',d.groups.map(r=>[String(r.column),r.column+' · '+r.sample+' · '+r.type+' · '+r.origin]),'5')+
    '<article id="syGas"></article><small>± marks a variable component. A dash is the paper’s non-detection symbol. No concentration or zero is inferred. Solid identifications can be tentative or foreign to the fluid.</small>'+
    link(repo+'Sayan-Kultuma.csv','All 14 columns')
   const show=()=>{
    const r=d.groups[+$('syGroup').value-1]
    $('syGas').innerHTML='<strong>'+esc(r.assemblage)+'</strong><p>'+r.origin+' · '+r.type+' in quartz</p>'+
     '<table>'+[['Gas',r.gas],['Solid',r.solid],['Th · °C',r.Th_C],['Table · bar',r.printed_bar],['Prose · bar',r.prose_bar||'—']].map(([k,v])=>'<tr><th>'+k+'</th><td>'+esc(v)+'</td></tr>').join('')+'</table>'+
     '<p>'+esc(r.note)+'</p>'+link(r.url,r.locator)+' · '+link(r.context,'Read the text')
   }
   $('syGroup').onchange=show;show()
   return
  }
  el.innerHTML=nav+zun+'<p>Only 15 inclusions survived in a condition suitable for these measurements. They came from grey quartz on the 1,490 m level.</p>'+
   '<small>Each dot is one inclusion. Temperature is homogenization. Salinity is wt% NaCl equivalent. Select a dot or table row.</small>'+
   '<div id="syCloud"></div>'+pick('syNumber','Table 6 · inclusion',d.readings.map(t=>[String(t.number),t.number+' · '+t.sample+' · '+t.homogenization_C+' °C']),'9')+
   '<article id="syDetail"></article><p>Reported low group · 168–275 °C in the table, 168–280 °C in the text. Deformation may have affected it. The authors excluded this group from pressure calculations.</p>'+
   '<small>The eutectic temperatures suggest iron chloride to the authors. The NaCl equivalent does not measure sodium. No recipe match is implied.</small>'+
   link(d.readings[0].url.replace('page=21','page=22'),'Interpretation')+' · '+link(d.readings[0].url.replace('page=21','page=25'),'Pressure model')+' · '+link(repo+'Sayan-fluids.csv','Full table')
  const plot=()=>{
   const r=d.readings[+$('syNumber').value-1]
   $('syCloud').innerHTML='<svg viewBox="0 0 320 211" role="img" aria-label="NaCl equivalent versus homogenization temperature. Salinity overlaps between four hotter and eleven cooler inclusions.">'+
    '<rect width="320" height="211" rx="12" fill="#091d27"/>'+
    [0,2,4,6,8,10].map(v=>'<path d="M32 '+(170-14*v)+'h269" stroke="#22414e"/><text x="10" y="'+(174-14*v)+'">'+v+'</text>').join('')+
    [160,220,280,340].map(v=>'<text text-anchor="middle" x="'+(32+1.44*(v-160))+'" y="190">'+v+'°</text>').join('')+
    '<text x="11" y="16">wt%</text><text x="101" y="16" fill="#8ee5d6">● Low · 11</text><text x="213" y="16" fill="#ffc777">● High · 4</text>'+
    d.readings.map(t=>'<circle data-fi="'+t.number+'" cx="'+(32+1.44*(t.homogenization_C-160))+'" cy="'+(170-14*t.NaCl_eq_wt_pct)+'" r="'+(t===r?6:4.6)+'" fill="'+(t.mode==='High'?'#ffc777':'#8ee5d6')+'" stroke="'+(t===r?'white':'#163a42')+'" stroke-width="'+(t===r?2.6:1)+'"><title>'+t.sample+' · '+t.homogenization_C+' °C · '+t.NaCl_eq_wt_pct+' wt%</title></circle>').join('')+'</svg>'
   $('syDetail').innerHTML='<strong>'+r.sample+' · '+r.mode+' group</strong><p>'+r.homogenization_C+' °C · '+r.NaCl_eq_wt_pct+' wt% NaCl equivalent</p>'+
    '<small>Ice melting '+r.ice_C+' °C · eutectic '+(r.eutectic_C==null?'unreported':r.eutectic_C+' °C')+'</small>'+
    (r.calculated_kbar?'<p>'+r.calculated_kbar+' kbar calculated using 388 °C and an H₂O–NaCl model.</p>':'<p>No pressure calculated.</p>')+
    link(r.url,r.locator)+' · '+link(d.mine,'Linkam THMSG-600')
  }
  $('syNumber').onchange=plot
  $('syCloud').onclick=e=>{const t=e.target.closest('circle');if(t){$('syNumber').value=t.dataset.fi;plot()}}
  plot()
 }
 function matapu(m,focus){
  const {zones,stats,events,names,ties}=m
  const ring=(z,top)=>JSON.parse(top?z.upper_pixels:z.lower_pixels).map(p=>p.join(',')).join(' ')
  const key=focus==='plan'
  const graph=(top)=>{
   const cs=top?'200 168 1060 510':'699 220 500 205'
   const road=top?'M206 350L484 285L759 250L969 258L1070 307L1203 487':'M690 297L954 252L1010 249L1090 292L1189 390'
   return '<svg role="img" aria-label="The two planned zones on the inland side of RT1" style="width:100%;height:auto;display:block;stroke:none;background:#0d1d2a;border-radius:6px" viewBox="'+cs+'">'+
    '<path d="'+road+'" stroke="#657987" stroke-width="'+(top?30:12)+'" fill="none"/>'+
    zones.map((z,i)=>'<polygon points="'+ring(z,top)+'" fill="'+(i?'#77d4c8':'#efbd72')+'" stroke="#f4eddc" stroke-width="2"/>').join('')+
    '<g fill="#0b2330" font-size="'+(top?37:17)+'" font-weight="700">'+(top?'<text x="389" y="412">2</text><text x="934" y="365">1</text>':'<text x="798" y="329">2</text><text x="1020" y="308">1</text>')+'</g>'+
    (top?'<path d="M396 595v16m0 -8h582m0 -8v16" stroke="#fff" stroke-width="3"/><text x="686" y="650" fill="white" text-anchor="middle" font-size="31">150 m</text>':'')+'</svg>'
  }
  $('shBody').innerHTML='<h3>Pointe de Matapu · Futuna</h3><p>One basalt quarry for the Leava wharf, two zones on the 2022 plan. The operator appears as ETMF and Eiffage. Orders using Makapu refer back to the same permit.</p>'+
   '<nav>'+go('matapu','Inspection & orders',!key)+go('matapu/plan','Compare plans',key)+go('map/WFM-853','Locate on globe')+'</nav>'+
   graph(!key)+'<small>RT1 in grey · amber Matapu 1 · teal Matapu 2. Redrawn from the '+(key?'lower':'upper')+' panel of '+link(events[6].url,'order 2022-108, p. 22691')+'. Road schematic.</small>'+
   '<p class="gold">The 2021 notice orders work outside the approved limits to stop. These later plans cannot tell us the shape of the excavation.</p>'+
   (key?'<h4>Same zones, different outlines</h4>'+graph(true)+
    '<table><thead><tr><th>Area estimate</th><th>Upper scale</th><th>Lower fit</th></tr></thead><tbody>'+zones.map(z=>'<tr><th>'+z.zone+'</th><td>'+fmt(z.upper_m2)+' m²</td><td>'+fmt(z.lower_m2)+' m²</td></tr>').join('')+'</tbody></table>'+
    '<p>The upper panel has a 150 m scale. The lower one uses a fit to French aerial photography. The two estimates for zone 2 disagree. Neither measures extraction.</p>'+
    '<p>Marker at the approximate centre of zone 1. The 12 controls give '+stats.rms+' m RMS error, up to '+stats.maximum+' m. Omitting one control moves the marker by up to '+zones[0].max_shift_m+' m. These checks measure how the images align. Survey accuracy is unknown.</p>'+
    '<details><summary>Check the control points</summary><small>'+link(zones[0].control,'IGN aerial reference')+' · '+link(repo+'Matapu-controls.csv','Pixel pairs')+'</small><table><tr><th>Feature</th><th>Fit</th><th>Omitted</th></tr>'+ties.map(t=>'<tr><td>'+esc(t.feature)+'</td><td>'+t.residual_m+' m</td><td>'+t.omit_one_residual_m+' m</td></tr>').join('')+'</table></details>'+
    '<h4>Two headlands share the name</h4><p>The permit names Tavai. The road bend and rocky bay match the northern headland. Distances are from the marker.</p>'+
    names.map(t=>'<small>'+link(t.url,'GeoNames '+t.id)+' · '+t.lat+', '+t.lon+' · '+fmt(t.metres)+' m</small>').join('')+
    '<p>Tuatafa in Alo has a separate operator and two permits. Its trial coordinates stay outside the inventory.</p>'+link(repo+'Coasts.md#tuatafa-on-futuna','Review Tuatafa'):
    '<h4>How the evidence changed</h4>'+events.map(r=>'<article><strong>'+esc(r.date)+'</strong><p>'+esc(r.evidence)+'</p>'+link(r.url,r.locator)+'</article>').join(''))
 }
 function qmap(data,focus){
  const n=data.nz,rows=Object.entries(data.regional).filter(([id,v])=>v.qmap).map(([id,v])=>({id,...v,shore:n.shore[id]}))
  const current=rows.find(v=>v.id==='NZQ-'+(focus||'M1777'))
  const hits=id=>n.near.filter(t=>[t.site,t.candidate].includes(id))
  const nearby=new Set(n.near.flatMap(t=>[t.site,t.candidate]))
  const detail=v=>{
   const [uuid,source,rock,sym,date,unit]=v.qmap,[coast,island,num,dist]=v.shore
   const others=hits(v.id)
   return '<article><h3>'+esc(v.name)+'</h3><p>'+esc(v.raw)+' · '+esc([v.primary,v.secondary].filter(Boolean).join(', '))+'</p>'+
    '<nav>'+go('map/'+v.id,'Show on globe')+go('hauraki','Hauraki fluids ↗')+'</nav>'+
    '<p>GNS lists a positional accuracy of 500 m. '+(date?'Map capture year '+new Date(date).getUTCFullYear()+'. ':'')+'The symbol records a map classification. Present activity and the individual mine name are unknown.</p>'+
    '<p><strong>Geological context</strong> · '+esc(rock||'unknown')+' · '+esc(sym||'')+'</p><small>Inferred from the geological map. A rock unit is not a measured ore assemblage.</small>'+
    '<p>World map · '+esc(data.pointChanges[v.id]===undefined?'New Zealand':'no interior hit')+'</p><p class="'+(dist?'gold':'')+'">Topo50 · '+(dist?fmt(Math.round(dist))+' m outside':'inside')+' · '+esc(island||'unnamed island')+' · '+num+'</p>'+
    (v.id==='NZQ-M1549'?'<small>The survey calls this a former sand dredge. An offshore position is plausible. No name has been assigned.</small>':'')+
    '<h4>Within 500 m</h4>'+(others.length?'<small>First positions only. Proximity alone cannot establish identity.</small>'+others.map(t=>{
     const same=t.site===v.id,k=same?t.candidate:t.site
     return '<nav>'+go('map/'+k,(same?t.other_label:k)+' · '+t.metres+' m')+'</nav>'
    }).join(''):'<p>No other New Zealand inventory point in this test.</p>')+
    '<small>'+esc(source)+'</small><small>'+esc(uuid)+'</small>'+link(v.url,'GNS feature')+' · '+link(repo+'QMAP-resources.csv','Source table')+'</article>'
  }
  $('shBody').innerHTML='<h3>New Zealand · 1,117 working symbols</h3>'+
   '<p>GNS Science mapped 1,857 resources. We excluded 740, including 44 mineral localities classified broadly as mines. The 2023 edition includes one Chatham Islands quarry.</p>'+
   '<nav>'+go('qmap/M1777','Waihi vicinity')+go('qmap/C3','Chatham Islands')+go('qmap/M1549','Offshore dredge')+go('hauraki','Veins & fluids')+'</nav>'+
   '<div id="shFilters">'+query('ID, rock, code, commodity or source')+pick('nztype','Working class',all('All types',rows.map(x=>x.method)))+
   pick('nzgate','Location review',[['','All positions'],['coast','Outside Topo50'],['world','Outside world map'],['near','Within 500 m of another record']])+'</div>'+box+
   '<small>GNS Science · Crown copyright · 1:250,000 Geological Map of New Zealand, 4th edition · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · LINZ coastlines. Coordinates transformed and source codes grouped here.</small>'
  list(rows,(v,q)=>{
   const g=$('nzgate').value,t=$('nztype').value
   return (!t||v.method===t)&&(!g||(g==='coast'?v.shore[0]==='outside':g==='world'?Object.hasOwn(data.pointChanges,v.id):nearby.has(v.id)))&&normalize([v.name,v.id,v.raw,v.primary,v.secondary,...v.qmap].join(' ')).includes(q)
  },v=>v.name+' · '+v.raw,detail,current)
 }
 function hauraki({chem,events},focus){
  const section=focus||'chem'
  const guide=chem.filter(t=>t.kind==='LA-ICP-MS')
  const bar=(t,l,h,color)=>'<div style="margin:10px 0">'+esc(t.population)+' · '+esc(t.value)+' ppm'+
    '<div style="background:#2c495b;margin-top:5px"><div style="height:12px;background:'+color+';margin-left:'+100*l/14000+'%;width:'+100*(h-l)/14000+'%"></div></div></div>'
  const main=section==='chem'?'<h4>How much sodium did the inclusions hold?</h4>'+
   bar(guide[0],260,10200,'#7bd0c8')+bar(guide[1],9700,13700,'#c69ee8')+
   '<small>0–14,000 ppm Na · individual inclusions measured by LA-ICP-MS, reported here as ranges. Amethyst is quartz. The authors report these host groups separately.</small>'+
   '<p class="gold">The ranges overlap. The abstract does not say which vein supplied either extreme or whether Na and Sb extremes occurred together.</p>'+
   guide.map(r=>'<article><strong>'+esc(r.measurement+' · '+r.population)+'</strong><p>'+esc(r.value+(r.value==='below detection'?'':' '+r.unit))+'</p><small>'+esc(r.limit)+' '+link(r.source,r.locator)+'</small></article>').join(''):
   section==='growth'?events.map(r=>'<article><strong>'+esc(r.kind)+'</strong><p>'+esc(r.observation)+'</p><small>'+esc(r.limit)+'</small>'+link(r.source,r.locator)+'</article>').join(''):
   section==='models'?'<p>Deep reservoir temperatures are geothermometer estimates. They cannot be substituted for individual homogenization readings.</p>'+
   chem.filter(t=>t.kind==='Derived').map(t=>'<article>'+esc(t.population+' · '+t.measurement)+'<p>'+esc(t.value+' '+t.unit+' · '+t.limit)+'</p>'+link(t.source,t.locator)+'</article>').join(''):
   '<p>Temperature in °C. Salinity in wt% NaCl equivalent. The Maria vein temperature assumes hydrostatic boiling. Martha quartz and amethyst preserve different populations.</p>'+
   chem.filter(t=>t.kind==='Thermal').map(t=>{
    const s=chem.find(a=>a.kind==='Salinity'&&a.population===t.population)
    return '<article><strong>'+esc(t.population)+'</strong><p>'+esc(t.measurement+' · '+t.value+' °C')+'</p>'+esc('Salinity · '+s.value+' wt%')+'<small>'+esc(t.limit)+'</small>'+link(t.source,t.locator)+'</article>'
   }).join('')
  $('shBody').innerHTML='<h3>Hauraki · quartz and amethyst</h3>'+
   '<nav>'+[['chem','Elements'],['thermal','Fluid populations'],['models','Models'],['growth','Growth evidence']].map(([k,t])=>go('hauraki/'+k,t,section===k)).join('')+'</nav>'+
   '<small>Southern Hauraki goldfield · New Zealand. Two published abstracts. No individual analyses, simulator inputs or mine identities have been reconstructed.</small>'+
   main+'<nav>'+go('qmap/M1777','Waihi vicinity')+go('map/COM01350.00','Waihi operation')+'</nav><small>Nearby map records give regional context. Neither position locates a fluid sample.</small>'
 }
 function open(data,key,jump,back,sheet){
  const [area,...tail]=key.split('/')
  const focus=tail.join('/')
  display('Mines, licences and analytical records','<style>#shBook{overflow-wrap:anywhere}#shBook article{border-top:1px solid #8dcabc52;padding:10px 0;margin-top:10px}#shBook small,#shBook select,#shBook input{display:block;margin:6px 0}#shBook input,#shBook select{padding:7px;width:100%;min-width:0}#shBook summary{cursor:pointer}#shBook nav{display:flex;flex-wrap:wrap;gap:4px;margin:10px 0}#shBook button[aria-pressed=true]{color:#ffd888;border-color:#ffd888}#shBook table{font-size:12px;width:100%;text-align:left;margin:10px 0;border-collapse:collapse}#shBook tr{border-bottom:1px solid #92acb73b}#shBook td,#shBook th{padding:5px 2px}#shBook th{color:#a1ddd6}</style><section id="shBook">'+go('back','← Mine directory')+
   '<nav>'+Object.entries(titles).map(([k,t])=>go(k,t,k===area)).join('')+'</nav><div id="shBody"></div><p>'+link(repo+(area==='cananea'?'Cananea':area==='plata'?'Plata':area==='nemunas'?'Nemunas':area==='belgium'?'Belgium':area==='namur'?'Namur':area==='gravel'?'Gravel':area==='naito'?'Naito':area==='eruu'?'Eruu':area==='anas'?'Anas':area==='paro'?'Paro':area==='qin'?'Qin':area==='kalba'?'Kalba':area==='azzer'?'Azzer':area==='kafubu'?'Kafubu':area==='erz'?'Erz':area==='fjord'?'Fjord':area==='kachin'?'Kachin':area==='waikato'?'Waikato':area==='baksan'?'Baksan':area==='taiga'?'Taiga':area==='forge'?'Forge':area==='veld'?'Veld':area==='turgai'?'Turgai':area==='sary'?'Sary':area==='carpath'?'Carpath':area==='tatry'?'Tatry':area==='adria'?'Adria':area==='sava'?'Sava':area==='druk'?'Druk':area==='chita'?'Chita':area==='iris'?'Austria':area==='scarp'?'Scarp':area==='terrace'?'Terrace':area==='pamir'?'Pamir':area==='ghat'?'Ghat':area==='rift'?'Rift':area==='grove'?'Grove':area==='pine'?'Pine':area==='sud'?'Sud':area==='lode'?'Lode':area==='facet'?'Facet':area==='disc'?'Disc':area==='hijaz'?'Hijaz':area==='drin'?'Drin':area==='lake'?'Lake':area==='temir'?'Temir':area==='cairn'?'Cairn':area==='parana'?'Parana':area==='marble'?'Marble':area==='jetty'?'Jetty':area==='harbour'?'Harbour':area==='landing'?'Landing':area==='manto'?'Manto':area==='orebody'?'Orebody':area==='lavra'?'Lavra':area==='tarn'?'Tarn':area==='rutile'?'Rutile':area==='karoo'?'Karoo':area==='emirates'?'Emirates':area==='suomi'?'Suomi':area==='agder'?'Agder':area==='knipan'?'Iveland':area==='craie'?'France':area==='attica'?'Lavrion':area==='reefmap'?'Southern Africa':area==='tanami'?'Tanami':area==='matra'?'Mátra':area==='berg'?'Sweden':area==='ngu'?'NGU':area==='gemma'?'GeMMA':area==='oam'?'OAM':area==='yukon'?'Yukon':area==='langdon'?'Langdon':area==='fells'?'Fells':area==='pripyat'?'Pripyat':area==='cyprus'?'Cyprus':area==='moldova'?'Moldova':area==='armenia'?'Armenia':area==='ireland'?'Irish':['matapu','qmap','hauraki'].includes(area)?'Matapu':['bytiz','former'].includes(area)?'Bytiz':['czech','trebic','diego'].includes(area)?'Czech':['islands','sayan'].includes(area)?'Island-histories':['lombardy','gorno'].includes(area)?'Lombardy':['latvia','tin'].includes(area)?'Baltic':['kola','macao','maldives'].includes(area)?'Littoral':['brunei','malaysia'].includes(area)?'Brunei':['hebron','halite'].includes(area)?'Hebron':['askar','oman'].includes(area)?'From-Askar':['gb','pennines'].includes(area)?'BritPits':['nc','cagou','coasts','dzhida'].includes(area)?'Coasts':'Registers')+'.md','Methods and limits')+'</p></section>')
  if(area==='cananea')cananeaView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='plata')plataView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='nemunas')nemunasView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='belgium')belgiumView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='namur')namurView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='gravel')gravelView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='naito')naitoView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='eruu')eruuView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='anas')anasView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='paro')paroView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='qin')qinView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='kalba')kalbaView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='azzer')azzerView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='kafubu')kafubuView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='erz')erzView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='fjord')fjordView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='kachin')kachinView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='waikato')waikatoView(data,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='baksan')baksanView(data.baksan,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='taiga')taigaView(data.taiga,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='forge')forgeView(data.forge,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='veld')veldView(data.veld,focus,{go,repo,pick,list,normalize,query,all,box})
  if(area==='turgai')turgaiView(data.turgai,focus,{go,repo,pick,list,normalize,query,all,box})
  if(area==='sary')saryView(data.sary,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='carpath')carpathView(data.carpath,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='tatry')tatryView(data.tatry,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='adria')adriaView(data.adria,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='sava')savaView(data.sava,focus,{go,repo,pick,list,normalize,query,all,box})
  else if(area==='druk')drukView(data.druk,focus,{go,repo,pick,list,normalize,query,all,box})
  if(area==='iris')irisView(focus,{go,repo,pick})
  if(area==='scarp')scarpView(focus,{go,repo,pick})
  if(area==='terrace')terraceView(focus,{go,repo,pick})
  if(area==='pamir')pamirView(focus,{go,repo,pick})
  if(area==='ghat')ghatView(focus,{go,repo,pick})
  if(area==='rift')riftView(focus,{go,repo,pick})
  if(area==='grove')groveView(focus,{go,repo,pick})
  if(area==='pine')pineView(focus,{go,repo,pick})
  if(area==='sud')sudView(focus,{go,repo,pick})
  if(area==='lode')lodeView(focus,{go,repo,pick})
  if(area==='facet')facetView(focus,{go,repo,pick})
  if(area==='bellevue')bellevueView(focus,{go,repo,pick})
  if(area==='suyoc')suyocView(focus,{go,repo,pick})
  if(area==='jilau')jilauView(focus,{go,repo,pick})
  if(area==='vohy')vohyView(focus,{go,repo,pick})
  if(area==='nile')nileView(focus,{go,repo,pick})
  if(area==='bary')baryView(focus,{go,repo,pick})
  if(area==='kian')kianView(focus,{go,repo,pick})
  if(area==='qadisha')qadishaView(focus,{go,repo,pick})
  if(area==='ish')ishView(focus,{go,repo,pick})
  if(area==='aynak')aynakView(focus,{go,repo,pick})
  if(area==='tagu')taguView(focus,{go,repo,pick})
  if(area==='mekong')mekongView(focus,{go,repo,pick})
  if(area==='ranong')ranongView(focus,{go,repo,pick})
  if(area==='lampang')lampangView(focus,{go,repo,pick})
  if(area==='faces')facesView(focus,{go,repo,pick})
  if(area==='artigas')artigasView(focus,{go,repo,pick})
  if(area==='koryak')koryakView(focus,{go,repo,pick})
  if(area==='creeks')creeksView(focus,{go,repo,pick})
  if(area==='far')farView(focus,{go,repo,pick})
  if(area==='taimyr')taimyrView(focus,{go,repo,pick})
  if(area==='disc')discView(focus,{go,repo,pick})
  if(area==='hijaz')hijazView(focus,{go,repo,pick})
  if(area==='drin')drinView(focus,{go,repo,pick})
  if(area==='lake')lakeView(focus,{go,repo,pick})
  if(area==='temir')temirView(focus,{go,repo,pick})
  if(area==='cairn')cairnView(focus,{go,repo,pick})
  if(area==='parana')paranaView(focus,{go,repo,pick})
  if(area==='marble')marbleView(focus,{go,repo,pick})
  if(area==='jetty')jettyView(focus,{go,repo,pick})
  if(area==='harbour')harbourView(focus,{go,repo,pick})
  if(area==='landing')landingView(focus,{go,repo,pick})
  if(area==='manto')mantoView(focus,{go,repo,pick})
  if(area==='orebody')orebodyView(focus,{go,repo,pick})
  if(area==='lavra')lavraView(focus,{go,repo,pick})
  if(area==='tarn')tarnView(focus,{go,repo,pick})
  if(area==='rutile')rutileView(focus,{go,repo,pick})
  if(area==='karoo')karooView(focus,{go,repo,pick})
  if(area==='emirates')emiratesView(focus,{go,repo,pick})
  if(area==='suomi')suomiView(focus,{go,repo,pick})
  if(area==='agder')agderView(focus,{go,repo,pick,caseEvidence:mineralLayers.caseEvidence})
  if(area==='knipan')knipanView(focus,{go,repo,pick,caseEvidence:mineralLayers.caseEvidence})
  if(area==='craie')craieView(focus,{go,repo,pick,caseEvidence:mineralLayers.caseEvidence})
  if(area==='attica')atticaView(focus,{go,repo,pick})
  if(area==='reefmap')reefmapView(focus,{go,repo,pick})
  if(area==='tanami')tanamiView(focus,{go,repo,pick})
  if(area==='matra')matraView(focus,{go,repo,pick})
  if(area==='berg')bergView(focus,{go,repo,pick})
  if(area==='ngu')nguView(focus,{go,repo,pick})
  if(area==='gemma')gemmaView(focus,{go,repo,pick})
  if(area==='oam')orphanView(focus,{go,repo,pick})
  if(area==='yukon')yukonView(focus,{go,repo,pick})
  if(area==='langdon')langdonView(focus,{go,repo,pick})
  else if(area==='fells')fellsView(focus,{go,repo,pick,book:data.british.book})
  else if(area==='pripyat')pripyatView(focus,{go,repo,pick})
  else if(area==='cyprus')cyprusView(focus,{go,repo,pick})
  if(area==='moldova')moldovaView(focus,{go,repo,pick})
  if(area==='armenia')armeniaView(focus,{go,repo,pick})
  if(area==='ireland')irishView(focus,{go,repo,pick,list,normalize,query,box})
  if(area==='chita')chitaView(data.chita,focus,{go,repo,pick,list,normalize,query,all,box})
  if(area==='matapu')matapu(data.matapu,focus)
  if(area==='qmap')qmap(data,focus)
  if(area==='hauraki')hauraki(data.nz.study,focus)
  if(area==='former')former(data.former,focus)
  if(area==='bytiz')bytiz(data.former,focus)
  if(area==='czech')czech(data,focus)
  if(area==='diego')diego(data.czech.diego)
  if(area==='trebic')trebic(data.czech.trebic,focus)
  if(area==='sayan')sayan(data.sayan,focus)
  if(area==='islands')islands(data.island36,focus)
  if(area==='lombardy')lombardy(data,focus)
  if(area==='gorno')gorno(data.gorno,focus)
  if(area==='tin')tinStudy(data.tin,focus)
  if(area==='latvia')baltic(data,focus)
  if(area==='kola')kola(northernStudy,focus)
  if(area==='macao'||area==='maldives')littoral(data.littoral,area,focus)
  if(area==='brunei')brunei(focus)
  if(area==='malaysia')malaysia(focus)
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
   if(to.startsWith('kzpoint/')){const [,record,n]=to.split('/');return jump(record,false,+n)}
   if(to.startsWith('map/'))return jump(to.slice(4))
   if(to.startsWith('sheet/'))return sheet(to.slice(6))
   open(data,to,jump,back,sheet)
  }
 }
 return {open,paint}
})()
