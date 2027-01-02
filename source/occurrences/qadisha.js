// Interior labels are only a way into the cadastres. Keep them out of mine counts.
const qadishaLayer=(()=>{
 const shapes=new Map()
 function add(dest,rows){
  shapes.clear()
  for(const t of [...qadishaData.zones,...qadishaData.cave]){
   const cave=t.site==='QDZ-CAVE',name=cave?'Qadisha Cave':t.name+' · locality area'
   const members=cave?[]:qadishaData.groups.filter(r=>t.groups.split(' ').includes(r.key))
   const material=cave?'Calcite':[...new Set(members.map(r=>r.member_types))].join(' · ')
   const words=[t.key,t.site,t.pcode,t.arabic,name,t.district,t.province,material,'Lebanon',...members.flatMap(r=>[r.name,r.label,r.key])].join(' ')
   dest.set(t.site,{...t,name,words,layer:cave?'dLBcave':'dLBzone'})
   if(!cave)shapes.set(t.site,JSON.parse(t.shape).map(r=>r.map(p=>xyz(p))))
   rows.push([+t.lon,+t.lat,name,'Lebanon',material,'',cave?'Cave study':members.length+' survey group'+(members.length>1?'s':''),t.site])
  }
 }
 function draw(result,rows,c,X,Y,Z,x0,y0,R){
  const dot=(p,v)=>p[0]*v[0]+p[1]*v[1]+p[2]*v[2]
  c.save();c.lineWidth=1.5;c.strokeStyle='#ffc470'
  for(const i of result){
   const rings=shapes.get(rows[i][7])
   if(!rings)continue
   c.beginPath()
   for(const ring of rings){
    let pen=false
    for(const p of ring){
     if(dot(p,Z)<=.005){pen=false;continue}
     const x=x0+R*dot(p,X),y=y0-R*dot(p,Y)
     if(pen)c.lineTo(x,y);else c.moveTo(x,y)
     pen=true
    }
   }
   c.stroke()
  }
  c.restore()
 }
 function card(t){
  const cave=t.site==='QDZ-CAVE'
  const note=cave?'Reported cave location · 1,720 m. Five water extracts from Qad-2.':'CDR via HDX · CC BY-IGO 3.0. Amber lines bound a candidate cadastral area. Exact quarry positions unknown.'
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.district)+' · Lebanon</p><p>'+note+'</p><button class="mineAction" data-sh="qadisha/'+(cave?'fluids/BQ-2-d':'zones/'+t.key)+'">'+(cave?'Inspect the inclusion water':'Read the quarry groups')+' ↗</button>'
 }
 return {add,card,draw,passes:(t,v)=>t?.site?.startsWith('QDZ-')&&t.layer===v||false}
})()

function qadishaView(focus,{go,pick,repo}){
 const d=qadishaData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('qadisha/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Qadisha-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const ref=(tab,id,title)=>jump(tab+'/'+id,title||id)
 const ids=s=>s?s.split(' '):[]
 const area=t=>d.zones.find(z=>z.pcode===t.pcode)
 const lines=t=>h('Trace the printed code')+[t.ref,...ids(t.repeats)].map(k=>{
  const a=find('lines',k),[n,row]=k.split('-')
  return p(page('memo',+n,'p. '+n+' · data row '+row)+' · '+esc(a.tenure+' · '+a.label+' · '+a.top_pt+' pt'))
 }).join('')+p(file('lines','Every printed field')+' · '+page('memo',1,'Survey context'))
 const links=a=>a.map(t=>ref('matches',t.key,'Compare '+t.key)).join(' · ')
 const zoneRef=t=>{
  const z=area(t)
  return z?p(ref('zones',z.key,z.name+' · '+z.district)+' · Candidate locality only. Parcel shapes unavailable.'+(t.reason?' '+esc(t.reason):'')):warn('Unmapped · '+t.reason)
 }
 function groups(t){
  const a=find('places',t.key),items=d.parcels.filter(r=>r.group===t.key)
  return h(t.label+' · group '+t.key)+p('The ministry annex lists 645 parcel entries in 143 groups. One group can cover multiple workings.')+
   zoneRef(a)+grid([['District',t.district],['Classification',t.kind],['Member types',t.member_types],['Ownership lists',t.tenure],['Area · m²',t.area_m2],['Sum of known areas',t.area_sum],['Area check',t.area_check],['Volume · m³',t.volume_m3],['Sum of known volumes',t.volume_sum],['Volume check',t.volume_check]])+
   (t.area_check==='conflict'?warn('The parcel areas disagree with the subtotal. Both figures are retained.'):'')+
   (+t.area_missing||+t.volume_missing?warn('Missing areas · '+t.area_missing+' / missing volumes · '+t.volume_missing+'. Dashes remain unknown.'):'')+
   (t.key==='414'?warn('Arsal 32 appears in both ownership lists. Its 398,386 m³ is counted once.'):'')+
   p(links(d.matches.filter(a=>a.group===t.key)))+h('Parcel entries · '+items.length)+
   items.map(r=>p(ref('parcels',r.key,r.key+' · lot '+(r.parcel||'—'))+' · '+esc(r.kind+' · '+r.volume_m3+' m³'))).join('')+
   lines(t)+p(file('groups','Group checks')+' · '+file('places','Location decisions'))+
   h('Review the exceptions')+p(['414','903','1515','1649'].map(k=>ref('groups',k,find('groups',k).label+' · '+k)).join(' · '))+
   p('Without a zone · '+d.places.filter(r=>!r.pcode).map(r=>ref('groups',r.key,r.key)).join(' · '))
 }
 function parcels(t){
  return h(t.name+' · lot '+t.parcel)+p(ref('groups',t.group,'Group '+t.group)+' · '+esc(t.kind))+
   grid([['Source code',t.key],['District',t.district],['Area · m²',t.area_m2],['Volume · m³',t.volume_m3],['Ownership lists',t.tenure]])+
   p('Parcel numbers can repeat. The source code identifies this row. Dashes leave a quantity unknown.')+
   zoneRef(find('places',t.group))+p(links(d.matches.filter(a=>a.parcel===t.key)))+lines(t)+p(file('parcels','All 645 entries'))
 }
 function zones(t){
  const rings=JSON.parse(t.shape),pts=rings.flat(),cos=Math.cos(+t.lat*Math.PI/180)
  const bounds=i=>[Math.min(...pts.map(v=>v[i])),Math.max(...pts.map(v=>v[i]))]
  const [l,r]=bounds(0),[b,u]=bounds(1),scale=Math.min(286/((r-l)*cos),139/(u-b))
  const xy=([x,y])=>[160+(x-(l+r)/2)*scale*cos,92-(y-(u+b)/2)*scale]
  const [x,y]=xy([+t.lon,+t.lat])
  return h(t.name+' · '+t.arabic)+p(esc(t.district+' · '+t.province+' · '+t.pcode))+
   svg('Cadastral extent with interior place label',196,txt(12,16,'Cadastral area',gold)+txt(306,16,'N ↑',teal,'end')+
   '<path d="'+rings.map(r=>'M'+r.map(xy).join('L')+'Z').join(' ')+'" stroke="'+gold+'" fill="#664d29" fill-rule="evenodd"/>'+
   '<circle cx="'+x+'" cy="'+y+'" r="3" fill="'+teal+'"/>'+txt(12,185,'●  Interior label · quarry positions unknown',teal))+
   p(anchor('mine/'+t.site,'See this area ↗')+' · '+anchor('lbzones','All 58 zones ↗'))+warn('Candidate from name and district. The boundary covers a whole locality. No parcel outlines were supplied.')+
   h('Possible groups')+ids(t.groups).map(k=>{const a=find('groups',k);return p(ref('groups',k,k+' · '+a.label)+' · '+esc(a.member_types))}).join('')+
   p(links(d.matches.filter(a=>a.pcode===t.pcode)))+p(src('cad.zip','CDR via HDX')+' · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY-IGO 3.0')+' · simplified outlines · '+file('zones','Feature '+t.feature))
 }
 function matches(t){
  const a=find('parcels',t.parcel)
  return h(t.name+' · '+t.key)+p(anchor('mine/'+t.key,'AUB polygon ↗')+' · '+ref('parcels',t.parcel,'Ministry '+a.key+' · lot '+a.parcel))+
   p('Unique volume among the annex parcel entries. The class and dominant locality also agree. The two sources may share a survey.')+
   grid([['Class',t.class_raw],['Volume · m³',t.volume_m3],['Listed area · m²',t.parcel_m2],['Polygon · m²',t.polygon_m2],['Area ratio',(+t.area_ratio*100).toFixed(2)+'%']])+
   warn(t.key==='DRQ-5'?'Kfour · the polygon is much smaller. Leave the link provisional.':'Likely the same record. No operator or parcel boundary confirms identity.')+
   h('Where the polygon falls')+grid(d.shares.filter(r=>r.source===t.key).map(r=>[r.name,r.percent+'%']))+
   zoneRef(t)+p(src('quarry.json','AUB feature '+t.object_id)+' · '+file('shares','All intersections')+' · '+file('matches','Area checks'))
 }
 function facilities(t){
  return h(t.name)+p(esc(t.operator))+grid([['USGS entry',t.entry],['Location',t.place],['Material',t.commodity],['Product',t.form],['Place candidate',t.zone],['District',t.district]])+
   warn(t.note+' No point assigned.')+p(page('yr',+t.pdf,'USGS Yearbook 2024')+' · '+file('facilities','Five entries'))+
   h('Gazetteer check')+p('Five names fall outside all 58 candidate zones. No link inferred.')+
   grid(d.names.map(a=>[a.name,a.zone+' · '+a.district]))+p(file('names','Name IDs and zone codes'))
 }
 const archive=(t,k='line')=>src('q'+t.stalagmite+'.txt','NOAA / SISALv3 · Qad-'+t.stalagmite+' · line '+t[k])
 const sets={above:'Strictly above 0.5 µL/g',unstarred:'Unstarred rows','except-E':'Levels A and B',all:'All five extracts'}
 const sample=k=>ref('fluids',k,find('fluids',k).id)
 function fluidPlot(t){
  const x=a=>45+(+a.d18O+8)*88,y=a=>37+(-18-a.d2H)*4
  return svg('Five pooled water extracts. A ring marks the selected sample.',186,
   txt(12,17,'Water δ²H (‰)')+txt(307,17,'× flagged',gold,'end')+
   [-20,-30,-40].map(h=>txt(8,y({d2H:h})+4,h)+'<path d="M40 '+y({d2H:h})+'h263" stroke="#23425d"/>').join('')+
   [-8,-7,-6].map(v=>txt(x({d18O:v}),162,v,teal,'middle')).join('')+txt(176,180,'Water δ¹⁸O (‰)',teal,'middle')+
   d.fluids.map(a=>{
    const v=x(a),w=y(a)
    return (t.key===a.key?'<circle cx="'+v+'" cy="'+w+'" r="8" fill="none" stroke="white"/>':'')+
     (a.star==='1'?'<path d="M'+(v-4)+' '+(w-4)+'l8 8m0 -8l-8 8" stroke="'+gold+'" stroke-width="2"/>':'<circle cx="'+v+'" cy="'+w+'" r="4" fill="'+teal+'"/>')+
     txt(v+(v>210?-10:11),w+(a.key==='BQ-2-d'?15:a.key==='BQ-2-b'||a.key==='AQ-1'?-19:-9),a.id,'#d1e5f5',v>210?'end':'start')
   }).join(''))
 }
 function fluids(t){
  const a=ids(t.age_overlap)
  return h('Qadisha Cave · '+t.id)+p(anchor('mine/QDZ-CAVE','Bcharreh · 1,720 m ↗')+' · Qad-2 · level '+esc(t.level)+' · ~'+esc(t.age_ka)+' ka before 1950')+
   fluidPlot(t)+p('Each mark represents water pooled by crushing calcite. Picarro L2130i cavity ring-down spectroscopy measured vapor isotopes.')+
   grid([['δ²H · water',t.d2H+' ‰'],['δ¹⁸O · water',t.d18O+' ‰'],['δ²H − 8δ¹⁸O',t.d_excess+' ‰'],['Volume / mass',t.volume_ul+' µL / '+t.mass_g+' g'],['Reported µL/g',t.printed_ul_g],['Calculated µL/g',t.computed_ul_g],['Rounding range',t.min_rounded+' – '+t.max_rounded],['Apparent Tfi',t.Tfi_C+' ± '+t.uncertainty_C+' °C']])+
   warn(t.star==='1'?'Starred outlier · low water yield.':t.check==='boundary'?'Exactly at the printed cutoff. Unstarred, but the text says strictly above 0.5 µL/g.':'Unstarred and above the yield cutoff.')+
   p('Rounding allows half a last digit in each input. Tfi comes from calcite–water fractionation (±1σ). Trapping temperature, salinity and solute concentrations remain unknown.')+
   p(ref('means','unstarred','Recalculate the published means')+' · '+d.fluids.map(r=>sample(r.key)).join(' · '))+
   h('Calcite context')+p(a.length?a.length+' Qad-2 points inside the printed age window, from '+ref('calcite',a[0])+' to '+ref('calcite',a.at(-1))+'. Shared age alone cannot identify a paired sample.':'No exact archive age at the rounded level. '+ref('breaks','D3','Inspect the recent break'))+
   p(page('lbnf',7,'Nehme et al. · methods')+' · '+page('lbnf',8,'Table 2 · row '+t.row)+' · '+page('lbnf',29,'Repeated table')+' · '+file('fluids','Extracts'))
 }
 function means(t){
  return h('Which samples make the average?')+p('Nehme et al. report −6.5‰ δ¹⁸O and −41.8‰ δ²H. The discussion mentions three retained extracts. Each row below gives a simple mean from the printed values.')+
   d.means.map(v=>p(jump('means/'+v.key,sets[v.key]+' · '+v.n,v.key===t.key)+'<br>'+esc(v.d18O+'‰ O · '+v.d2H+'‰ H')+(v.matches_printed==='1'?' · both round to print':''))).join('')+
   h(sets[t.key])+p(ids(t.samples).map(sample).join(' · '))+
   warn('The four A and B samples reproduce both averages but include starred BQ_2_a. The three unstarred rows include BQ_2_d at 0.50 µL/g. Only two exceed 0.50. The authors’ exact selection is unresolved.')+
   p(page('lbnf',8,'Outlier rule')+' · '+page('lbnf',9,'Means')+' · '+page('lbnf',11,'Retained set')+' · '+file('means','Recalculate'))
 }
 function curve(t){
  const x=r=>38+(9200-r.age_BP)*.029,y=r=>30+(-5.6-r.d18O_VPDB)*55
  const a=d.calcite.filter(v=>v.stalagmite===t.stalagmite)
  return svg('Qad-'+t.stalagmite+' calcite oxygen through time. Three growth intervals with two gaps.',182,
   txt(12,18,'Calcite δ¹⁸O (‰ VPDB)')+txt(305,18,'Qad-'+t.stalagmite,teal,'end')+
   [-6,-7].map(k=>txt(10,y({d18O_VPDB:k})+4,k)+'<path d="M36 '+y({d18O_VPDB:k})+'h273" stroke="#28435a"/>').join('')+
   [9000,6000,3000,0].map(k=>txt(x({age_BP:k}),155,k/1000,teal,'middle')).join('')+txt(168,174,'ka before 1950 →',teal,'middle')+
   ['1','2','3'].map(k=>'<polyline stroke="'+teal+'" stroke-width="1.25" fill="none" points="'+a.filter(r=>r.segment===k).map(r=>x(r)+','+y(r)).join(' ')+'"/>').join('')+
   a.map(r=>'<circle cx="'+x(r)+'" cy="'+y(r)+'" r="'+(t.key===r.key?4:1.4)+'" fill="'+(t.key===r.key?gold:teal)+'"/>').join(''))
 }
 const gapLinks=t=>p(d.breaks.filter(r=>r.stalagmite===t.stalagmite).map(a=>ref('breaks',a.key,a.key+' · '+a.depth_mm+' mm')).join(' · '))
 function calcite(t){
  const nearby=d.fluids.filter(r=>ids(r.age_overlap).includes(t.key))
  return h('Qad-'+t.stalagmite+' · '+t.depth_mm+' mm')+curve(t)+p('Gold marks the selected calcite sample. Gaps separate growth intervals.')+
   grid([['Age · years BP',t.age_BP],['Age error + / −',t.error_plus?t.error_plus+' / '+t.error_minus:''],['δ¹⁸O · VPDB',t.d18O_VPDB+' ‰'],['δ¹³C · VPDB',t.d13C_VPDB+' ‰'],['Interval',t.segment+' of 3']])+
   gapLinks(t)+(nearby.length?p('Inclusion age window only · '+nearby.map(a=>sample(a.key)).join(' · ')):'')+
   p(archive(t)+' · '+file('calcite','All 228 pairs')+' · '+ref('dates','T16','Compare dating tables'))
 }
 function breaks(t){
  return h(t.key+' · Qad-'+t.stalagmite+' · '+t.depth_mm+' mm')+curve(t)+
   p('The manuscript estimates the hiatus at '+esc(t.author_old+' to '+t.author_young)+' years BP. The nearest analyzed calcite samples can lie away from those limits.')+
   p(ref('calcite',t.after,'Older · '+t.age_deep+' BP')+' · '+ref('calcite',t.before,'Younger · '+t.age_shallow+' BP'))+
   gapLinks(t)+p(page('lbnf',8,'Reported intervals')+' · '+archive(t,'notice')+' · '+archive(t)+' · '+file('breaks','Hiatus checks'))
 }
 function dates(t){
  return h('U–Th · Qad-'+t.stalagmite+' · '+t.depth_mm+' mm')+
   grid([['Table 1 ID',t.sample],['Age BP · 2σ',t.age_BP+' ± '+t.error_BP],['Archive ID',t.archived_sample],['Archive BP · 2σ',t.archive_BP+' ± '+t.archive_error],['Archive used',t.used],['²³⁰Th/²³⁸U',t.ratio],['Archive ratio',t.archive_ratio]])+
   (t.label_match==='0'?warn('Same depth, different sample ID and age. No identity assumed.'):p('The sample label, corrected age and error agree.')+
   (+t.factor>1?warn('The archived ratio is '+Number(t.factor)+' times the printed value. No decimal shift applied.'):''))
   +(t.key==='T16'?warn('The authors describe using all Qad-2 dates. The archive excludes its differently named 36 mm date. Neither source identifies a replacement.'):t.key==='T10'?p('The asterisk flags a date near the edge of the growth axis, out of stratigraphic sequence.'):'')+
   p(page('lbnf',8,'Age model discussion'))+p('Table 1 lists 20 rows. Nineteen sample labels and ages agree. '+ref('dates','T16','Inspect the exception'))+
   p(page('lbnf',27,'Table 1 · row '+t.row)+' · '+page('lbnf',28,'Ages')+' · '+archive(t)+' · '+file('dates','All dating checks'))
 }
 const tabs={
  groups:['Groups',d.groups,t=>t.label,groups,'1450'],
  parcels:['Parcels',d.parcels,t=>t.name+' · '+t.parcel,parcels,'1449'],
  zones:['Localities',d.zones,t=>t.name,zones,'LBN-004-004-048'],
  matches:['Outlines',d.matches,t=>t.name,matches,'DRQ-5'],
  facilities:['Operators',d.facilities,t=>t.operator,facilities,'LBN0021'],
  fluids:['Water',d.fluids,t=>t.id,fluids,'BQ-2-d'],
  means:['Averages',d.means,t=>sets[t.key],means,'unstarred'],
  calcite:['Calcite',d.calcite,t=>'Qad-'+t.stalagmite+' · '+t.depth_mm+' mm',calcite,'Q2-281'],
  breaks:['Hiatuses',d.breaks,t=>'Qad-'+t.stalagmite+' · '+t.depth_mm+' mm',breaks,'D3'],
  dates:['U–Th',d.dates,t=>t.sample,dates,'T16']
 }
 const [tab='groups',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.groups
 $('shBook').innerHTML='<style>#qdPanel{overflow-wrap:anywhere}#qdPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#qdPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#qdPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#qdPanel table{table-layout:fixed;width:100%;min-width:0}#qdPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#qdPanel th{width:39%}#qdPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="qdPanel"><h3>Lebanon · Quarries & cave water</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="qdFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="qdChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="qdPrev">← Previous</button><button class="inlineButton" id="qdNext">Next →</button></nav><div id="qdRead"></div>'+
  p(link(repo+'Qadisha.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('qdPrev'),next=$('qdNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('qdChoose').innerHTML='No matching record';$('qdRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('qdChoose').innerHTML=pick('qdPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('qdPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('qdRead').innerHTML=render(t)+p(anchor('registers/qadisha/'+tab+'/'+t.key,'Link to this record'))
 }
 $('qdFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
