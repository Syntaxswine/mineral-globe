// OSM area references and SRK project centres are separate selections.
const jilauLayer=(()=>{
 const credit=()=>link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')+' · Geofabrik'
 const name=r=>r.english||r.name||(r.kind==='quarry'?'Unnamed quarry':'Unnamed mine area')
 function add(dest,rows){
  function mark(k,t,tab,title,detail,kind,kinds,words){
   dest.set(k,{code:'TJ',tab,key:t.key,title,detail,kind,kinds,words:[k,title,detail,kind,words,'Tajikistan'].join(' ')})
   rows.push([+t.lon,+t.lat,title,'Tajikistan',detail,'',kind,k])
  }
  for(const t of jilauData.centres)mark(t.key,t,'centres',t.name,'Gold','Project centre · SRK 2025',['dTJcentre'],t.facility+' '+t.way+' '+t.rights+' JV Zeravshan LLC')
  for(const t of jilauData.osm)if(!t.hold)mark('TJO-'+t.object,t,'areas',name(t),t.resource||t.product||'Material unspecified',
   (t.kind==='quarry'?'Quarry':'Mine area')+' · OSM 2027',['dTJmap',t.kind==='quarry'?'dTJquarry':'dTJmine',...(t.change==='Stable'?[]:['dTJedit'])],
   [t.object,t.operator,t.name,t.english,t.status,t.change].join(' '))
 }
 function card(t){
  return '<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>'+
   (t.tab==='areas'?esc(t.detail)+' · polygon interior. Operating status unknown.<br>'+credit():'Approximate position. Older records disagree.')+
   '</p><button class="mineAction" data-sh="jilau/'+t.tab+'/'+t.key+'">Inspect the evidence ↗</button>'
 }
 return {add,credit,name,card,passes:(t,k)=>t?.code==='TJ'&&t.kinds.includes(k)}
})()

function jilauView(focus,{go,pick,repo}){
 const d=jilauData
 const jump=(k,s,on)=>go('jilau/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Jilau-'+k+'.csv',s)
 const src=(f,s,i)=>link(d.sources.find(t=>t.key===f).url+(i?'#page='+i:''),s)
 const page=(f,n,s)=>src(f,s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#d8e6f4',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470',blue='#9fbdff'
 const pin=k=>anchor('mine/'+k,'Locate on globe ↗')
 const ref=(t,k)=>jump(t+'/'+k,k)
 const centre=k=>jump('centres/'+k,d.centres.find(t=>t.key===k).name)
 const group=k=>jump('fluids/F'+k,'Type '+k)
 const osm=d.osm.filter(t=>t.change!=='Baseline')
 const old=k=>d.osm.find(t=>t.object===k&&t.change==='Baseline')
 const areas=k=>osm.find(t=>t.object===k)
 function plan(rows,focus,mark){
  const lines=rows.map(a=>JSON.parse(a.sketch).flat())
  const pts=lines.flat(2)
  const sx=111.195*Math.cos(+rows[0].lat*Math.PI/180),sy=111.195
  const [x,y]=[0,1].map(i=>Math.min(...pts.map(t=>t[i])))
  const dx=sx*(Math.max(...pts.map(t=>t[0]))-x),dy=sy*(Math.max(...pts.map(t=>t[1]))-y)
  const z=Math.min(292/dx,181/dy)
  const X=v=>+(163+(sx*(v-x)-dx/2)*z).toFixed(2),Y=v=>+(119-(sy*(v-y)-dy/2)*z).toFixed(2)
  const bar=[.001,.002,.005,.01,.02,.05,.1,.2,.5,1,2,5,10].filter(t=>t*z<=64).pop()||.001
  let body=txt(14,19,mark?'SRK centres · OSM areas':'Mapped outlines',teal)+txt(311,19,'N ↑',blue,'end')
  for(let i=0;i<rows.length;i++){
   const active=rows[i].key===focus.key,c=active?teal:blue
   body+='<path fill-rule="evenodd" stroke="'+c+'" fill="'+c+'" fill-opacity="'+(active ? .17 : .05)+'" stroke-width="1.4" '+(active||mark?'':'stroke-dasharray="3 2"')+' d="'+lines[i].map(r=>'M'+r.map(p=>X(p[0])+' '+Y(p[1])).join('L')+'Z').join('')+'"/>'
   const t=mark?d.centres.find(m=>m.way===rows[i].object):rows[i]
   if(mark||active)body+='<circle cx="'+X(t.lon)+'" cy="'+Y(t.lat)+'" r="4.2" fill="'+gold+'" stroke="#081b2b"/>'
   if(mark)body+='<g style="paint-order:stroke;stroke:#081b2b;stroke-width:3px;stroke-linejoin:round">'+txt(X(t.lon)+(i?31:-11),Y(t.lat)+4,t.name,'white',i?'start':'end')+'</g>'
  }
  return svg('North up · '+(mark?'Jilau and Taror centres':'approximate map outlines'),326,245,body+
   '<path d="M14 228h'+(bar*z)+'" stroke="white" stroke-width="2"/>'+txt(21+bar*z,232,bar<1?bar*1000+' m':bar+' km')+
   txt(312,232,mark?d.gap+' km apart':(rows.length>1?'2026 dashed · ':'')+'2027 solid',teal,'end'))
 }
 function centres(t){
  const j=t.key==='TJA-1',r=areas(t.way)
  return h(t.name+' · approximate project centre')+plan(d.centres.map(v=>areas(v.way)),r,true)+
   p(pin(t.key)+' · '+jilauLayer.credit())+
   warn('Taror lies southeast of Jilau using the printed coordinates. SRK’s summary says 13 km northwest. Both centres fall inside their named outlines in both snapshots.')+
   grid([['SRK §4.1',t.north+' N · '+t.east+' E'],['Reference only',t.lat+'°, '+t.lon+'°'],['Map way',t.way]])+
   p(page('pros',813,'Coordinates')+' · '+page('pros',790,'Conflicting summary')+' · '+ref('areas',r.key))+
   p('SRK describes WGS 84 for topography. Section 4.1 gives no separate datum or survey accuracy. No pit face or sample position is implied.')+
   p(ref('rights',t.rights)+' · '+ref('yearbook',t.facility)+' · '+centre(j?'TJA-2':'TJA-1'))+
   h('Why retire the old pins?')+p('The two MRDS entries share one position. The catalogue offsets below use the printed centre for '+t.name+'.')+
   d.conflicts.filter(v=>v.centre===t.key).map(v=>p(jump('conflicts/'+v.key,v.record+' · '+v.km+' km')+' · '+esc(v.decision))).join('')+
   h('Earlier work')+p(j?'A placer survey found Jilau in 1949. Tungsten and skarn scheelite investigations preceded the 1969–73 trenches, adit and drilling. SRK lists a 1985 report. The Jilau project also includes Olympic and Khirshona.':'SRK reports arsenic extraction in 1937–46, detailed exploration in 1958–61 and further surveys through 1978. The gold mineralisation is in skarn between limestone and granodiorite.')+
   p(page('pros',822,'Exploration history')+' · '+page('pros',819,'Geology')+' · '+page('pros',838,'Terrain datum'))+
   p(j?jump('fluids/F3a','Compare nine inclusion groups'):jump('evidence/T3','Inspect the quartz inclusions'))+
   p(file('centres','Centre table')+' · '+file('conflicts','Distances'))
 }
 function conflicts(t){
  const held=t.decision==='Disputed position'
  return h(t.name+' · '+t.record)+warn(held?'Position withheld. The original catalogue value is preserved below. No replacement coordinate was written into that source.':'One operating group. The aggregate point and its production cannot be allocated to either mine by distance.')+
   grid([['Source longitude',t.lon],['Source latitude',t.lat],['To selected centre',t.km+' km']])+
   p(centre(t.centre)+' · '+file('conflicts','Compare all six distances'))+
   p('MRDS 10255568 and 10182194 have identical coordinates. The two NEU positions also disagree with the later project centres. A matching name alone cannot identify an old working.')+
   p((/^\d/.test(t.record)?link('https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+t.record,'MRDS source')+' · ':'')+link(repo+'Jilau.md','Sources and calculation'))
 }
 function outline(t){
  const prev=old(t.object),c=d.centres.find(v=>v.way===t.object)
  return h(jilauLayer.name(t))+(t.hold?warn(t.hold+' · outside the Tajik selection. No pin.'):p(pin('TJO-'+t.object)))+
   plan(prev?[prev,t]:[t],t,false)+p(jilauLayer.credit())+
   p('Dot at the polygon interior. A map edit cannot date excavation. These references can recur in earlier inventories.')+
   grid([['Object',t.object],['Change',t.change],['OSM classification',t.kind+(t.industrial?' · '+t.industrial:'')],['Local label',t.name],['Operator',t.operator],['Resource / product',[t.resource,t.product].filter(Boolean).join(' · ')],['Other tags',t.status],['2026 area · m²',prev?.square_m],['2027 area · m²',t.square_m]])+
   (c?p(centre(c.key)+' · compare project centre'):'')+
   p(link('https://www.openstreetmap.org/'+(t.object[0]==='W'?'way/':'relation/')+t.object.slice(1)+'/history','Object history')+' · '+file('osm','Both snapshots'))+
   p(anchor('tjareas','66 references')+' · '+anchor('tjedits','7 edits and additions'))
 }
 function rights(t){
  const c=d.centres.find(v=>v.rights===t.key)
  return h(t.name+' · '+t.product)+p('Extraction right · no production or current status inferred.')+
   grid([['Source name',t.original],['Holder',t.operator],['Issued',t.issued],['Expiry as printed',t.expires],['List position','PDF '+t.pdf+' · extraction bullet '+t.ordinal]])+
   (t.warning?warn(t.warning+'. No revised expiry assumed.'):'')+
   p(page(t.source,t.pdf,'Tajikistan EITI · printed p. '+t.printed)+' · '+file('rights','All 40 rights'))+
   (t.prospectus_number?h('Prospectus cross-check')+p(esc(t.alias+' · '+t.prospectus_number)+' · '+page('pros',811,'Table 3–1')+' · '+page('pros',c?954:955,'Scans'))+
     p('Number from SRK. Names, dates and joint venture compared across sources.'+(t.key==='P26-2'?' Northern qualifier appears in EITI. Scope may differ.':'')):'')+
   (c?p(centre(c.key)):'')+d.yearbook.filter(a=>a.targets.split(' ').includes(t.key)).map(a=>p(ref('yearbook',a.key)+' · '+esc(a.assessment))).join('')
 }
 function yearbook(t){
  return h(t.name)+p(esc(t.assessment+' · '+t.note))+
   grid([['USGS',t.key],['Commodity lines',t.products],['Operator',t.operator],['Place',t.place],['Entries',t.entry]])+
   p(t.targets.split(' ').filter(Boolean).map(k=>ref(k.startsWith('TJA-')?'centres':k==='P5'?'evidence':'rights',k)).join(' · '))+
   p('59 facility IDs on 74 rows lack a core position. Two now have project centres. The other 57 remain unplaced in this review.')+
   p(link(repo+'Yearbook.csv','USGS rows')+' · '+file('yearbook','Placement decisions')+' · '+anchor('tjwork','Project centres'))
 }
 function fluids(t){
  let body=txt(13,20,'Type')+txt(64,20,'Total Th · °C',teal)+txt(314,20,'Salt†',gold,'end')
  const x=a=>54+(a-100)*.385
  for(let i=100;i<=600;i+=100)body+='<path stroke="#234056" d="M'+x(i)+' 28v219"/>'+txt(x(i),265,i,blue,'middle')
  for(const [i,r]of d.fluids.entries()){
   const y=41+i*24,c=t===r?gold:r.phase==='Aqueous'?blue:teal
   if(t===r)body+='<rect x="4" y="'+(y-11)+'" width="318" height="22" rx="4" fill="#61482a" opacity=".55"/>'
   body+=txt(16,y+4,r.type,c)+'<path stroke="'+c+'" stroke-width="3" d="M'+x(r.Th_min_C)+' '+y+'H'+x(r.Th_max_C)+'"/><circle fill="#fff" cx="'+x(r.Th_mean_C)+'" cy="'+y+'" r="3.6"/>'+txt(314,y+4,r.salt_wt_pct_NaCl_equiv?(r.type.startsWith('3')?'≥ ':'')+r.salt_wt_pct_NaCl_equiv:'—',c,'end')
  }
  return h('Jilau · type '+t.type)+svg('Homogenization ranges with means and salinity estimates',326,278,body)+
   p('White dots show mean total homogenization temperature. † Salinity in wt% NaCl equivalent. Dashes mean undetermined.')+
   grid([['Fluid',t.phase],['Group n',t.n],['Total Th · °C',t.Th_min_C+'–'+t.Th_max_C+' · mean '+t.Th_mean_C],['Clathrate melt · mean °C',t.clathrate_melt_mean_C],['Salt · wt% equivalent',t.salt_wt_pct_NaCl_equiv||'Undetermined'],['Bulk density · g/cm³',t.bulk_density_g_cm3]])+
   warn(t.interpretation)+p('Type 2 was too small for this analysis. Types 4b and 4c follow 4a. Type 7 is mostly secondary. The rows cannot be joined into one cooling history.')+
   p(group('3a')+' · '+group('5')+' · '+group('6')+' · '+group('7'))+
   p('Cole et al. (2000) · quartz veins and stockwork · Table 1, p. 608, population column '+t.population_column+'. Microthermometry. Values transcribed from indexed text. Original table layout awaits confirmation.')+
   p('The nine groups sum to n = 254. Individual readings, sample positions and ion balances are unavailable here.')+
   p(src('article','Paper DOI')+' · '+src('text','Text view')+' · '+file('fluids','Group values')+' · '+centre('TJA-1'))
 }
 function evidence(t){
  const pak=t.key.startsWith('P')
  return h(t.area+' · '+t.host)+p(esc(t.observation))+warn(t.limit)+
    p(page(t.source,t.pdf,t.locator)+' · '+file('evidence','Observation table'))+
    (pak?p('Nabiev & Faysiev (2016) · pp. 29–32. The arrows describe successive associations. Minerals within each group can overlap.')+
      p(['I','II','III','IV'].map((a,i)=>jump('evidence/P'+(i+1),'Stage '+a)).join(' → '))+p(jump('evidence/P5','Pooled fluid evidence')+' · '+ref('yearbook','TJK0054')+' · '+page('pak',1,'Stage text')):
      p('Alidodov (2014) · the figure numbers identify populations. They give no sequence between gas-rich and aqueous cavities.')+
      p(['T1','T2','T3','D1','D2'].map((k,i)=>jump('evidence/'+k,['Gas','Two phases','Solid phases','Overprint','Salt caveat'][i])).join(' · '))+
      p(centre('TJA-2')+' · '+page('tnu',150,'District context')))+p(jump('evidence/'+(pak?'T3':'P1'),pak?'Look at Taror':'Compare Pakrut stages'))
 }
 const tabs={
  centres:['Mine centres',d.centres,t=>t.name,centres],
  conflicts:['Old positions',d.conflicts,t=>t.name,conflicts],
  areas:['Mapped areas',osm,t=>jilauLayer.name(t)+(t.hold?' · held':''),outline,'W218495148-2027'],
  rights:['Rights',d.rights,t=>t.name,rights,'P27-1'],
  yearbook:['USGS',d.yearbook,t=>t.name,yearbook,'TJK0033'],
  fluids:['Inclusions',d.fluids,t=>'Type '+t.type+' · '+t.phase,fluids,'F3a'],
  evidence:['Growth & phases',d.evidence,t=>t.area+' · '+t.host,evidence,'T3']
 }
 const [tab='centres',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.centres
 $('shBook').innerHTML='<style>#tjPanel{overflow-wrap:anywhere}#tjPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#tjPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#tjPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#tjPanel table{table-layout:fixed;width:100%;min-width:0}#tjPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#tjPanel th{width:43%}#tjPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="tjPanel"><h3>Tajikistan · Mines and trapped fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (list.length>30?'<label>Find a record<input type="search" id="tjFind" placeholder="ID, place, permit or value"></label>':'')+
  '<div id="tjChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="tjPrev">← Previous</button><button class="inlineButton" id="tjNext">Next →</button></nav><div id="tjRead"></div>'+
  p(link(repo+'Jilau.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('tjPrev'),next=$('tjNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('tjChoose').innerHTML='No matching record';$('tjRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('tjChoose').innerHTML=pick('tjPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('tjPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('tjRead').innerHTML=render(t)+p(anchor('registers/jilau/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('tjFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>Object.values(t).join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
