// Resource points, directory barangays and project references represent different evidence.
const suyocLayer=(()=>{
 function add(dest,rows){
  const d=suyocData
  function mark(t,tab,title,detail,kind,kinds,words){
   const k=t.site||t.key
   dest.set(k,{code:'PH',tab,key:t.key,title,detail,kind,kinds,words:[k,title,detail,kind,words,'Philippines'].join(' ')})
   rows.push([+t.lon,+t.lat,title,'Philippines',detail,'',kind,k])
  }
  for(const r of d.working)if(r.site)mark(r,'survey',r.mineral+' · '+r.municipality,r.listed+' · '+r.status,'MGB resource · date unknown',
   ['dPHmet',r.status==='Operating'?'dPHop':'dPHpast'],[r.key,r.oid,r.place,r.province,r.review].join(' '))
  for(const r of d.localities)if(r.site){
   const a=d.directory.filter(v=>v.matches.split(' ').includes(r.key)&&v.kind!=='MPP')
   const detail=Array.from(new Set(a.map(v=>v.product))).join(' · ')
   mark(r,'towns',r.place+' · '+r.municipality,detail,'Barangay · '+r.province,['dPHvii',...(+r.producing?['dPHout']:[])],
    [r.key,r.records,...a.map(v=>v.kind+' '+v.permit)].join(' '))
  }
  for(const r of d.projects)mark(r,'projects',r.name,r.commodity,r.kind,['dPHname'],r.municipality+' '+r.province+' '+r.place)
 }
 function card(t){
  return '<h3>'+esc(t.title)+'</h3><p>'+esc(t.detail)+'<br>'+esc(t.kind)+'</p><p>'+
   (t.tab==='survey'?'The symbol carries no mine name. The status may be historical.':t.tab==='towns'?'Locality marker only. Several permits can share it.':'The card identifies the scale and limits of this position.')+
   '</p><button class="mineAction" data-sh="suyoc/'+t.tab+'/'+t.key+'">Inspect the evidence ↗</button>'
 }
 return {add,card,passes:(t,k)=>!!t?.kinds&&t.code==='PH'&&(k==='dPHall'||t.kinds.includes(k))}
})()

function suyocView(focus,{go,pick,repo}){
 const d=suyocData
 const jump=(k,s,on)=>go('suyoc/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Suyoc-'+k+'.csv',s)
 const src=(f,s,i)=>link(d.sources.find(t=>t.file===f).url+(i?'#page='+i:''),s)
 const page=(f,n,s)=>src(f,s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#d8e6f4',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470',blue='#9fbdff'
 const address=r=>[r.place,r.municipality,r.province].join(' · ')
 const pin=k=>anchor('mine/'+k,'Locate on globe ↗')
 const permit=k=>jump('directory/'+k,k+' · '+d.directory.find(t=>t.key===k).product)
 const town=k=>jump('towns/'+k,d.localities.find(t=>t.key===k).place)
 const pickYear=k=>jump('yearbook/'+k,k)
 const core=t=>{
  const v=d.comparison.find(r=>r.key===t.key)
  return v?p('Closest core reference in the regional screen · '+anchor('mine/'+v.core,v.core)+' · '+esc(v.km)+' km. Check identity separately.'):''
 }
 function plan(id){
  const a=d.outlines[id]
  if(!a)return ''
  const P=a.rings.flat(),x=P.map(v=>v[0]),y=P.map(v=>v[1])
  const x0=Math.min(...x),x1=Math.max(...x),y0=Math.min(...y),y1=Math.max(...y)
  const scale=Math.min(264/(x1-x0),150/(y1-y0))
  const pos=([u,v])=>[155+scale*(u-(x0+x1)/2),91-scale*(v-(y0+y1)/2)].map(v=>v.toFixed(2))
  const [u,v]=pos(a.point)
  const bar=[10000,5000,2000,1000,500,200,100,50,20,10,1].find(v=>v*scale<=80)
  return svg('Simplified outline and interior marker. Grid north up.',310,204,
   '<path fill-rule="evenodd" d="'+a.rings.map(r=>'M'+r.map(pos).join('L')+'Z').join('')+'" fill="#18444f" stroke="'+teal+'" stroke-width="1.4"/>'+
   '<circle fill="'+gold+'" stroke="#061628" stroke-width="2" cx="'+u+'" cy="'+v+'" r="4.5"/>'+txt(295,24,'N ↑',teal,'end')+
   '<path stroke="white" d="M14 183v5h'+(scale*bar)+'v-5"/>'+txt(21+scale*bar,192,bar+' m')+txt(295,192,'UTM 51N',teal,'end'))+
   p(id==='PHX-3'?'Simplified agreement boundary · self-touch checked by two repairs.':'Barangay boundary · '+src('psgc.json','PSGC v1.0.1')+' · PSA / NAMRIA via OCHA · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY-IGO')+'. Simplified for display.')
 }
 function towns(t){
  const a=d.directory.filter(q=>t.records.split(' ').includes(q.key))
  return h(address(t))+(t.site?p(pin(t.site))+plan(t.site):warn(t.hold))+
   p('A barangay is a local administrative area. The dot is an interior point. The map cannot locate an excavation within it.')+
   grid([['PSGC',t.key],['Shape record',t.feature],['Area · km²',t.km2],['Directory records',a.length],['Producing entries¹',t.producing]])+
   p('¹ CY 2025 label, excluding processing permits. A single entry can name two places.')+
   a.map(q=>p(permit(q.key)+'<br>'+esc(q.kind+' '+q.permit+' · '+q.state))).join('')+
   (t.key==='0702251004'?h('Is this one mine?')+
    p('Two copper agreements name Biga. A third permit covers sand and gravel. In 2022 the sales sheet used Don Andreas Soriano for 264 and Biga for 210. In 2025 the directory lists both at Biga.')+
    p(page('sales.pdf',1,'2022 sales table')+' · '+src('car2.html','2025 operator profile')+' · '+pickYear('PHL0035')+' '+pickYear('PHL0140')):'')+
   p(anchor('phvii','114 mapped barangays')+' · '+anchor('phoutput','98 with reported production')+' · '+file('localities','Boundary checks'))
 }
 function directory(t){
  const links=t.matches?t.matches.split(' ').map(town).join(' '):''
  return h(t.product+' · '+t.city)+p(esc(t.locality))+
   (links?p(links):warn('Location review · '+t.review))+
   grid([['Authority',t.kind],['Permit',t.permit],['Directory label',t.state],['Effectivity',t.issued],['Expiration',t.expires],['Area · ha',t.ha],['Province',t.province]])+
   (t.kind==='MPP'?warn('Processing permit. Excluded from extraction markers.'):'')+
   (['R214','R215','R216'].includes(t.key)?warn('Amendment text ends at N on this PDF. No missing number supplied.'):'')+
   (['R13','R14','R17'].includes(t.key)?p('The '+src('car2.html','Carmen Copper profile')+' confirms the permit and status. Its approval field and the directory’s effectivity field report different date information.'):'')+
   p(page('reg7.pdf',t.pdf,'MGB Region VII · PDF '+t.pdf)+' · band '+esc(t.band)+' · '+esc(t.top)+'–'+esc(t.bottom)+' pt from top.')+
   p('CY 2025 covers Cebu and Bohol. 211 rows say producing, 48 say otherwise. A status in this edition does not establish current activity.')+
   p(file('directory','All 259 listings')+' · '+src('reg7.html','Publisher'))
 }
 const candidates=d.resources.map(a=>d.working.find(t=>t.key===a.key)||a)
 function survey(t){
  return h(t.mineral+' · '+t.listed)+p(esc(t.status)+' · '+esc(t.layer)+' · MGB '+esc(t.oid))+
   (t.site?p(pin(t.site))+p('Boundary check · '+esc(address(t)))+p(esc(t.review)+(t.review.includes('RA ')?' · '+src('ra'+t.review.slice(-4)+'.html','Province record'):''))+core(t):
   t.extent?warn('Off map · '+t.review+'. '+(t.key==='M479'?'No containing barangay. No snapping.':'Davao alone is ambiguous.')):
    p('This layer maps only operating or formerly worked labels. The resource is retained in the register.'))+
   (t.review?.endsWith('8470')?p('The name Davao applied to Davao del Norte. New Bataan and Maragusan became part of Compostela Valley, renamed Davao de Oro. This history fits the label without dating the survey. '+src('ra6430.html','RA 6430')+' · '+src('ra11297.html','RA 11297')):'')+
   (t.key==='M459'?p('RA 7228 prints Maasin. RA 5866 names Kablacan and Maasim together under South Cotabato. The point falls in Kablacan today. '+src('ra7228.html','Compare §1')):'')+
   (t.extent?p(src(t.extent,'Single-object extent')+' · '+src(t.batch,'Group check')+' · '+esc(t.psgc||'No boundary code')):'')+
   p('The public layer omits mine names and status dates. Coordinates come from its point extents. The digits returned by the service do not establish field precision.')+
   (t.key==='M390'?p(jump('projects/PHX-1','Compare the named Lepanto site')):t.key==='M622'?p(jump('projects/PHX-3','Compare the Taganito agreement')):'')+
   p(src(t.file,'Survey response')+' · result '+esc(t.ordinal)+' · '+file('resources','707 resources'))+
   p(anchor('phop','49 operating labels')+' · '+anchor('phstopped','45 stopped labels')+' · '+file('working','95 location checks'))
 }
 function projects(t){
  const ag=d.agreement[0]
  const describe={
   'PHX-1':()=>p('The prospectus gives a mine site in Mankayan. The later report labels longitude “south”. East is our explicit trial. '+page('mineco.pdf',56,'Prospectus · PDF 56')+' · '+page('le.pdf',16,'2017 limits'))+
    p('The Victoria veins have distinct evidence. Quartz Th is 180.9–218.0 °C and sphalerite 184.2–227.5 °C. Both accounts give a combined maximum of 227.8 °C. The readings needed to explain 0.3 °C are absent.')+
    p(page('mineco.pdf',63,'Prospectus · PDF 63')+' · '+page('le.pdf',37,'MGB-Petrolab attribution')+' · '+jump('growth/E10','Quartz and carbonate sequence'))+
    p(pickYear('PHL0036')+' '+pickYear('PHL0050')+' '+jump('survey/M390','Unnamed Cu–Au symbol'))+
    p('A separate study in the same district · '+jump('thermal/Q6','Suyoc quartz inclusions')),
   'PHX-2':()=>p('The technical report gives 12°28′ N, 123°24′ E at minute precision. A mine and its processing plant have separate entries. No transfer of the project point to the plant.')+
    p(page('mas.pdf',41,'2016 technical report · PDF 41')+' · '+pickYear('PHL0044')+' '+pickYear('PHL0045')),
   'PHX-3':()=>plan(t.key)+p(esc(ag.holder+' · '+ag.number))+
    grid([['Agreement list',ag.minerals],['Reported area · ha',ag.area],['WGS84 area · ha',ag.ellipsoid_ha],['Approval field · UTC',ag.approved],['Expiry field · UTC',ag.expiry]])+
    p('The issuer reports 4,863 ha, a grant on June 18, 2009 and 8.6 million wet metric tonnes of ore shipped or delivered in 2024. It describes saprolite and limonite. Keep the different agreement dates and commodity labels visible.')+
    p(src('taganito.json','MGB 507')+' · '+page('nickel.pdf',53,'Grant')+' · '+page('nickel.pdf',69,'Ore sales')+' · '+page('nickel.pdf',10,'HPAL link'))+
    p(pickYear('PHL0033')+' '+pickYear('PHL0028')+' '+jump('survey/M622','Unnamed Ni symbol'))
  }
  return h(t.name)+p(pin(t.key)) +p(esc(t.kind+' · '+address(t)))+describe[t.key]()+core(t)+p(file('projects','Project references'))
 }
 function annual(t){
  const target=t.target?(t.target.startsWith('PHX-')?jump('projects/'+t.target,'Open project evidence'):town(t.target)):''
  return h(t.name)+p(esc(t.operator+' · '+t.place))+grid([['Products',t.commodities],['USGS entries',t.entries],['Review',t.scope]])+
   (t.note?p(esc(t.note)):'')+p(target+(t.core?' '+anchor('mine/'+t.core,t.core):''))+
   h('Philippines · 84 facility IDs')+p('13 have core positions. Among the remaining 71, this review identifies a Lepanto site reference, a Taganito agreement, five related leads and 64 still open.')+
   p(['PHL0036','PHL0033','PHL0035','PHL0140','PHL0050','PHL0028','PHL0045','PHL0044'].map(pickYear).join(' '))+
   p('The 268 core records and 211 supplementary markers can overlap. '+anchor('phwork','Show the supplement')+' · '+file('yearbook','Identity checks')+' · '+link(repo+'Yearbook.csv','Facility entries'))
 }

 function plot(t){
  const k=t.key[0],a=d.thermal.filter(r=>r.key[0]===k),color=({Q:gold,S:teal,C:blue})[k]
  const x=v=>40+56*v,y=v=>169-(v-160)*.94
  let s=txt(11,17,'Th · °C')+txt(295,17,t.vein,color,'end')
  for(const v of [180,220,260,300])s+=txt(33,y(v)+4,v,'#bbd0df','end')+'<path stroke="#20394c" d="M40 '+y(v)+'H290"/>'
  for(let i=0;i<=4;i++)s+=txt(x(i),187,i,'#bbd0df','middle')
  s+='<path stroke="#547383" d="M40 29V169H292" fill="none"/>'+txt(161,207,'Salinity · wt% NaCl equivalent','#cce1eb','middle')
  const point=r=>'<circle cx="'+x(r.salt)+'" cy="'+y(r.th)+'" r="3.8" stroke="#071b28" fill="'+color+'"><title>'+esc(r.key+' · '+r.th+' °C · '+r.salt+' wt%')+'</title></circle>'
  s+=a.map(point).join('')+'<circle cx="'+x(t.salt)+'" cy="'+y(t.th)+'" r="7.4" stroke="white" fill="none" stroke-width="1.7"/>'
  return svg(t.vein+' inclusions. Selected '+t.key+' at '+t.th+' °C and '+t.salt+' wt% NaCl equivalent.',310,217,s)
 }
 function thermal(t){
  const k=t.key[0],a=d.contrast.find(v=>v.key===k),rows=d.thermal.filter(r=>r.key[0]===k&&r!==t)
  const avg=key=>rows.reduce((s,r)=>s+Number(r[key]),0)/rows.length
  const x=avg('salt'),y=avg('th')
  const sum=f=>rows.reduce((s,t)=>s+f(t.salt-x,t.th-y),0)
  const drop=sum((a,b)=>a*b)/Math.sqrt(sum(a=>a*a)*sum((a,b)=>b*b))
  return h('Suyoc · '+t.key+' · '+t.vein)+p(d.contrast.map(r=>jump('thermal/'+r.key+'1',r.vein,k===r.key)).join(' '))+
   plot(t)+p('White ring · row '+t.row+' in the '+esc(t.vein.toLowerCase())+' panel. A shared row number across panels carries no sample identity.')+
   grid([['Th · °C',t.th],['Final ice melt · °C',t.ice],['Printed wt% NaCl eq.',t.salt],['Recalculated',t.computed]])+
   p('Use the magnitude of the freezing depression θ in °C. The paper gives 1.78θ − 0.0442θ² + 0.000557θ³. All 56 rows agree at one decimal place.')+
   h('Does one inclusion drive the pattern?')+
   grid([['Observations',a.n],['Pearson r',a.pearson],['Without '+t.key,drop.toFixed(5)],['Any single omission',a.drop_min+' to '+a.drop_max],['Spearman ρ',a.spearman]])+
   p(jump('thermal/'+a.key_min,'Lowest r · omit '+a.key_min)+' '+jump('thermal/'+a.key_max,'Highest r · omit '+a.key_max))+
   p(k==='Q'?'The association stays positive. The authors propose dilution by meteoric water. The pattern alone cannot identify a mixing process.':'The sign depends on which row is omitted. No stable temperature–salinity trend in this check.')+
   p('The authors give a modal band of '+a.band_min+'–'+a.band_max+' wt%. It contains '+a.in_band+' of '+a.n+' printed salinities, counting both ends. The full range is '+a.low+'–'+a.high+'.')+
   p(page('suy.pdf',60,'Table 2 · row '+t.row)+' · '+page('suy.pdf',11,'Calculation')+' · '+page('suy.pdf',51,'Fig. 9')+' · '+page('suy.pdf',18,'Interpretation'))+
   p(jump('isotopes/'+k,'Compare isotope evidence')+' '+jump('growth/E2','See the vein crossing'))+
   p(file('thermal','56 readings')+' · '+file('contrast','Sensitivity checks'))
 }
 function isotopes(t){
  const q=d.isotopes.filter(v=>v.panel===t.key)
  return h(t.vein+' · isotope evidence')+p('Heating separated quartz above 700 °C released inclusion fluids for the hydrogen isotope measurement. Each group has one printed δD. These are bulk measurements.')+
   grid([['Fluid δD · ‰',q[0].fluid_dD],['Modal Th · °C',q[0].th_low+'–'+q[0].th_high],...q.flatMap((v,i)=>[
    ['Quartz δ¹⁸O · '+(i+1),v.quartz_d18O+'‰'],['Water δ¹⁸O · derived',v.water_low+' to '+v.water_high+'‰'],['Pyrite δ³⁴S',v.pyrite_d34S?v.pyrite_d34S+'‰':'No printed value']])])+
   p('No isotope value is assigned to an individual heating-stage row. '+page('suy.pdf',61,'Table 3')+' · '+page('suy.pdf',12,'Methods')+' · '+file('isotopes','Rows'))+
   p(jump('thermal/'+t.key+'1','Compare the '+t.n+' individual inclusions'))
 }
 function growth(t){
  return h(t.area+' · '+t.key)+p(esc(t.texture))+(t.earlier?p('<b>'+esc(t.earlier+' → '+t.later)+'</b>'):warn('No order assigned.'))+
   p(esc(t.limit))+
   p(page(t.file,t.pdf,t.locator)+(t.key==='E2'?' · '+page('suy.pdf',46,'Photograph · Fig. 4d'):['E1','E3','E4'].includes(t.key)?' · '+page('suy.pdf',48,'Fig. 6'):''))+
   (t.file==='suy.pdf'?p('The paper groups fluid readings by vein type. The crossing at Elizabeth does not date an individual inclusion.')+
    p(jump('thermal/S1','Quartz–sulfide')+' '+jump('thermal/C1','Quartz–carbonate')):
    p(jump('projects/PHX-1','Lepanto and Victoria references')))+p(file('growth','Texture and event checks'))
 }
 const tabs={
  towns:['Barangays',d.localities,address,towns,'0702251004'],
  directory:['Permits',d.directory,t=>t.city+' · '+t.kind+' '+t.permit,directory,'R13'],
  survey:['Survey',candidates,t=>t.listed+' · '+t.mineral+' · '+t.status,survey,'M390'],
  projects:['Projects',d.projects,t=>t.name,projects,'PHX-3'],
  yearbook:['Yearbook',d.yearbook,t=>t.name,annual,'PHL0036'],
  thermal:['Inclusions',d.thermal,t=>t.vein+' · '+t.th+' °C',thermal,'Q6'],
  isotopes:['Isotopes',d.contrast,t=>t.vein,isotopes],
  growth:['Growth',d.growth,t=>t.area+' · '+t.texture,growth,'E2']
 }
 const [tab='towns',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.towns
 $('shBook').innerHTML='<style>#suPanel{overflow-wrap:anywhere}#suPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#suPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#suPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#suPanel table{table-layout:fixed;width:100%;min-width:0}#suPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#suPanel th{width:43%}#suPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="suPanel"><h3>Philippines · Workings and vein fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (list.length>30?'<label>Find a record<input type="search" id="suFind" placeholder="ID, place, permit or value"></label>':'')+
  '<div id="suChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="suPrev">← Previous</button><button class="inlineButton" id="suNext">Next →</button></nav><div id="suRead"></div>'+
  p(link(repo+'Suyoc.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('suPrev'),next=$('suNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('suChoose').innerHTML='No matching record';$('suRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('suChoose').innerHTML=pick('suPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('suPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('suRead').innerHTML=render(t)+p(anchor('registers/suyoc/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('suFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>Object.values(t).join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
