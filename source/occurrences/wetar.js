// Geographic references, licensed areas and drill collars are separate evidence.
const wetarLayer=(()=>{
 let source
 const material={'-':'Unspecified',BATUBARA:'Coal',ANDESIT:'Andesite','TANAH URUG':'Fill soil',NIKEL:'Nickel',TIMAH:'Tin',TEMBAGA:'Copper',EMAS:'Gold',
  'BATU GAMPING':'Limestone','BATU KAPUR':'Limestone',BATUGAMPING:'Limestone',GAMPING:'Limestone','PASIR KUARSA':'Quartz sand',PASIR:'Sand',
  'PASIR URUG':'Fill sand','BIJIH BESI':'Iron ore','BIJIH NIKEL':'Nickel ore',MARMER:'Marble',GRANIT:'Granite',SIRTU:'Sand and gravel',
  'KERIKIL BERPASIR ALAMI (SIRTU)':'Natural sandy gravel',MANGAN:'Manganese',BAUKSIT:'Bauxite','TANAH LIAT':'Clay',DOLOMIT:'Dolomite',
  KAOLIN:'Kaolin',ZIRKON:'Zircon',KALSIT:'Calcite','BATU GUNUNG QUARRY BESAR':'Quarry stone',PERIDOTIT:'Peridotite'}
 function prepare(){
  const d=wetarData
  if(source===d)return d
  for(const k of ['permits','land']){
   const [cols,...rows]=d[k]
   d[k]=rows.map(a=>Object.fromEntries(cols.map((v,i)=>[v,a[i]])))
  }
  const groups=new Map()
  function group(t){
   const k=t.lon+','+t.lat
   if(!groups.has(k))groups.set(k,[])
   groups.get(k).push(t.key)
   t.shared=groups.get(k)
  }
  const holders=new Map(d.holders.map(t=>[t.key,t]))
  const byArea=new Map(d.overlap.map(q=>[q.key,q]))
  d.permits.forEach((t,i)=>{
   const a=d.land[i]
   t.land=a;t.area=byArea.get(t.key)
   t.code='ID';t.tab='permits';t.type='Permit area'
   t.quarry=t.material.includes('QUARRY')
   t.lead=!!(a.maus&&a.tang&&!a.core&&!a.november)
   t.commodity=material[t.material]||t.material
   t.name=t.district+' · '+t.commodity
   const record=holders.get(t.key)
   if(record){t.holder=record.form+' '+record.holder;t.decision=record.decision}
   t.description=[t.holder,t.decision,t.block,t.prov,t.material,t.kind,a.maus,a.tang,a.core,a.november,t.key==='P709'?'Wetar':''].join(' ')
   group(t)
  })
  d.collars.forEach((t,i)=>{
   Object.assign(t,d.positions[i])
   t.code='ID';t.tab='drilling';t.type='Drill collar'
   t.name=t.deposit+' · '+t.key;t.commodity='Copper'
   t.segments=d.assays.filter(v=>v.key===t.key)
   t.description='Wetar P709 '+t.result
   group(t)
  })
  Object.assign(d.wetar[0],{tab:'wetar',type:'Reviewed mine reference',description:'ICMM08937 Maluku P709'})
  d.mapped=[...d.wetar,...d.permits,...d.collars]
  source=d
  return d
 }
 function passes(t,v){
  return t.tab==='wetar'?v==='dNIwet':t.tab==='drilling'?v==='dNIhole':
    v==='dNIid'||v==='dNIquarry'&&t.quarry||v==='dNIlead'&&t.lead||v==='dNIhalf'&&t.lead&&+t.area.shared_pct>=50
 }
 function card(t){
  const note=t.tab==='wetar'?'ICMM © 2026 · CC BY 4.0 · Reviewed under Indonesia. The source label changed while the point stayed fixed.':
   t.tab==='drilling'?'Merdeka · Borehole start. Rock grades describe downhole intervals.':
   'BIG · '+t.key+' · '+t.material+'. Marker inside a permit area. Extraction and current status unknown.'
  return '<h3>'+esc(t.name)+'</h3><p>Indonesia · '+esc(t.type)+'</p><p>'+esc(note)+'</p>'+
   '<button class="mineAction" data-sh="nile/'+t.tab+'/'+t.key+'">Trace this record ↗</button>'
 }
 return {prepare,passes,card}
})()

function wetarView({anchor,go,p,h,grid,warn,svg,txt,line,teal,gold,to,nav,bars,repo}){
 const d=wetarLayer.prepare(),url=k=>d.sources.find(r=>r.key===k).url
 const file=(k,s)=>link(repo+'Wetar-'+k+'.csv',s)
 const pdf=(f,i,n)=>link(url(f)+'#page='+i,n||'PDF '+i)
 const permit=k=>to('permits',k,k),hole=k=>to('drilling',k,k),bar=k=>to('barite',k,k)
 const home=()=>to('wetar','Wetar','Wetar review'),region=()=>to('regions','I0','Indonesia')
 const asList=s=>s?s.split(' '):[]
 const sources=()=>p(link(repo+'Wetar.md','Sources and replay')+' · '+file('sources','File hashes')+' · '+file('pages','Page hashes'))+
  p(link(url('leg.json'),'BIG · Satu Peta')+' · '+link('https://www.icmm.com/en-gb/research/data/2025/global-mining-dataset','ICMM © 2025–26')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+
   '. Footprint overlaps adapted from '+link('https://doi.org/10.1594/PANGAEA.942325','Maus et al.')+' and '+link('https://doi.org/10.5281/zenodo.7894216','Tang & Werner')+' · '+link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0'))
 const common=t=>nav([anchor('mine/'+t.site,'Locate on globe ↗'),...(t.shared||[]).filter(k=>k!==t.key).map(k=>to(t.tab,k,'Same position · '+k))])
 const coverage=k=>k==='ID'?h('Indonesia · evidence beyond the country label')+p(region()+' · 4,608 permit areas. '+home()+' places ICMM08937 here in a separate layer. The original November counts stay intact.'):
  k==='TL'?h('One disputed country label')+p(home()+' · The only November listing labeled Timor-Leste falls inside an Indonesian permit. Timor-Leste still needs independent coverage.'):''
 function regions(t){
  const all=t.key==='I0'
  const links=asList(t.examples).map(permit)
  return h(t.place)+p('Mining permit snapshot · 2019–22 record timestamps. Each feature is counted once under its supplied province field. Some labels span provinces or refer to the sea.')+
   grid([['Permit areas',t.permits],['Quarry wording',t.quarry],['Core point inside',t.core],['Nov ICMM inside',t.icmm],['Either footprint set',t.either],['Both sets',t.both],['Leads',t.leads],['Shared ground',t.common],['At least half',t.half]])+
   p('A lead overlaps both mining footprint inventories and contains no core or November ICMM point. Shared ground counts leads where the two footprints also overlap each other inside the permit. The last row requires that overlap to cover at least half the permit.')+
   (links.length?nav(['Highest shared fractions',...links]):'')+nav(['First permit',permit(t.first),...asList(t.example_q).map(permit)])+
   h('Country layers')+nav([anchor('idpermits','All 4,608'),anchor('idleads','293 leads'),anchor('idhalf','37 with ≥50% shared'),anchor('idquarries','89 quarry labels'),home()])+
   (all?p('The '+file('holders','company and cooperative search')+' returned 66 of the 89 quarry entries, 32 of the 37 leads above the area threshold and three Wetar permits.'):'')+
   (all?p('Compare '+permit('P3161')+' · quarry wording, '+permit('P3533')+' · andesite, and '+permit('P637')+' · two inventories on separate ground.'):'')+
   warn('A permit can cover several workings, a former site or unworked ground. There is no count of operating mines here.')+
   (all?h('Browse source areas')+nav(d.regions.slice(1).map(r=>to('regions',r.key,r.place+' · '+r.permits))):p(region()))+
   p(file('regions','Regional counts')+' · '+file('permits','Permit facts')+' · '+file('land','Full intersections'))
 }
 function shares(t){
  if(!t.area)return ''
  const a=t.area
  const rows=[['Maus',100*a.maus_m2/a.area_m2],['Tang & Werner',100*a.tang_m2/a.area_m2],['Shared',+a.shared_pct]]
  return h('Share of the permit')+svg('Permit area inside each set of footprints and their intersection',100,rows.map(([name,v],i)=>{
    const y=20+30*i,c=i===2?gold:teal
    return txt(8,y+4,name)+line(105,y,241,y,'#375164',6)+(v>0?line(105,y,105+1.36*v,y,c,6):'')+txt(312,y+4,v>0&&v<.01?'<0.01%':v.toFixed(2)+'%',c,'end')
   }).join(''))+
   p(+a.shared_m2?file('overlap','Shared ground')+' · '+(+a.shared_m2/10000).toLocaleString('en-US',{maximumFractionDigits:4})+' ha. The two surveys can cover different years.':
   t.land.maus&&t.land.tang?'Both inventories touch the permit on separate ground.':'Only one footprint inventory intersects this permit.')
 }
 function permits(t){
  const a=t.land
  const src=url(t.source).split('?')[0]+'?where=objectid%3D'+t.key.slice(1)+'&outFields=objectid,prov,kab,tiptmb,status,commdt,idblok,datstr,datend&returnGeometry=false&f=pjson'
  const r=d.regions.find(r=>r.place===t.prov)
  return h(t.key+' · '+t.name)+common(t)+
   warn('The marker is inside the largest part of the permit. It gives no pit location or evidence of current operation.')+
   (t.key==='P709'?p(home()+' · All 184 reported drill collars fall inside this permit. '+anchor('wetardrills','Map drill collars')):'')+
   grid([['Area',t.prov],['Material',t.material],['Block',t.block.slice(3)],['Type · status code',t.kind+' · '+t.status],
    ['Start · UTC',t.start.slice(0,10)],['End · UTC',t.end.slice(0,10)],['Computed area',t.area_ha+' ha'],['Parts · holes',t.parts+' · '+t.holes]])+
   (t.holder?grid([['Listed holder',t.holder],['Decision',t.decision]])+
    p(file('holders','Register details')+(t.key==='P3161'?' · '+link(url('shi.html'),'PROMINING')+' agrees on the block and decision.':'')+' A permit does not prove output.'):
    t.quarry||t.lead&&+t.area.shared_pct>=50?p('No holder returned by the limited company and cooperative query.'):'')+
   (!t.end||t.start===t.end?warn(!t.end?'End date missing.':'Start and end timestamps are identical. Check the register.'):'')+
   (t.block==='ID-1233025192021001'?p('Same block identifier in a different district. Keep both rows. '+permit(t.key==='P3970'?'P4022':'P3970')):'')+
   h(t.lead?'Follow-up lead':'Inside the original polygon')+
   p('Core · '+(asList(a.core).map(k=>go('map/'+k,k)).join(' · ')||'No point')+'<br>November ICMM · '+(asList(a.november).map(k=>to('facilities',k,k)).join(' · ')||'No point'))+
   shares(t)+
   p('Footprint overlaps · '+esc([a.maus,a.tang].filter(Boolean).join(' ')||'None'))+
   p('These are spatial comparisons. A shared footprint does not establish identity, material or ownership.')+
   p(to('regions',r.key,r.place)+' · '+region()+' · '+link(src,'Check object '+t.key.slice(1))+' · '+link(url(t.source),'Saved query')+' · feature '+t.row)+p(file('land','Spatial joins')+' · '+file('permits','Raw labels and geometry hashes'))
 }
 function wetar(t){
  return h('Wetar · one position, two countries')+common(t)+
   p('Indonesia · Southwest Maluku. The point is unchanged across three editions. The November country field switched to Timor-Leste.')+
   grid([['Sep 2025','Indonesia · row 3506'],['Jul 2026','Indonesia · row 2604'],['Nov 2026','Timor-Leste · row 2375'],['Latitude',t.lat],['Longitude',t.lon]])+
   p(to('facilities',t.record,'ICMM08937 · compare editions')+' · '+file('review','Separate review'))+
   h('Why Indonesia?')+
   p('The location is '+d.review[0].edge_utm_m+' m inside the edge of Indonesian copper permit '+permit('P709')+'. '+link(url('prod.html'),'Merdeka')+' places the operation in Lurang, North Wetar. Both drill campaigns also fall within that permit.')+
   p('PT Batutua Kharisma Permai is also listed for limestone '+permit('P3954')+' and fill sand '+permit('P4123')+'. All three decisions are distinct.')+
   p('The original ICMM screen still holds the listing. This separate marker represents the operation. It does not identify a specific pit.')+
   h('Two deposits, different cutoffs')+
   p(pdf('drill.pdf',1,'Lerokis · 2024')+' · 148 holes. '+hole('LKDR0222')+' includes a 4.3 m interval at 10.57% copper.')+
   p(pdf('d26.pdf',1,'Kali Kuning · 2025')+' · 36 holes. '+hole('KKDR0107')+' starts 122.5 m from the ICMM point.')+
   nav([anchor('wetardrills','Map 184 collars'),region(),to('countries','TL','Timor-Leste')])+
   h('What filled the cavities?')+p('Earlier barite samples preserve fluids in sulphide cavities. Compare '+bar('097024')+' with a later vein, '+bar('099938')+'. The old sample sites cannot be assigned to these modern holes.')
 }
 function drilling(t){
  const ler=t.deposit==='Lerokis',s=t.segments
  const group=d.collars.filter(r=>r.deposit===t.deposit)
  const e=group.map(q=>+q.east),n=group.map(q=>+q.north)
  const w=Math.max(...e)-Math.min(...e),height=Math.max(...n)-Math.min(...n)
  const z=Math.min(284/w,181/height)
  const x=q=>160+(q.east-Math.min(...e)-w/2)*z,y=q=>112-(q.north-Math.min(...n)-height/2)*z
  const dots=group.map(q=>'<a aria-label="'+q.key+'" href="#registers/nile/drilling/'+q.key+'"><circle cx="'+x(q)+'" cy="'+y(q)+'" r="3" fill="'+(q.segments.length?teal:q.result==='unavailable'?'#cf91be':'#7793ac')+'"/></a>').join('')
  const xx=v=>20+280*v/t.eoh_m
  return h(t.deposit+' · '+t.key)+common(t)+
   svg('Collars in UTM metres, north up',239,
    txt(12,17,'N ↑')+txt(308,17,group.length+' holes',teal,'end')+dots+
    '<circle cx="'+x(t)+'" cy="'+y(t)+'" r="6" stroke="'+gold+'" stroke-width="2" fill="none" pointer-events="none"/>'+
    line(13,222,13+200*z,222,gold,2)+txt(23+200*z,226,'200 m',gold))+
   p('Teal · reported interval. Blue · no interval listed. Pink · assay unavailable. Gold ring · selected collar. Some holes share a position.')+
   p(home()+' · '+permit('P709')+' · '+hole(ler?'KKDR0093':'LKDR0222'))+
   grid([['Campaign',ler?'2024':'2025'],['E / N · m',t.east+' / '+t.north],['Elevation · m',t.elev],['Azimuth / dip',t.az+'° / '+t.dip+'°'],['Hole length',t.eoh_m+' m'],['To ICMM point',t.distance_m+' m']])+
   p(pdf(t.source,t.page,'Merdeka · Table 2 · row '+t.row+' on PDF '+t.page)+' · '+pdf(t.source,ler?25:17,'UTM 52S · WGS84'))+
   h('Along the hole')+
   (s.length?svg('Reported copper intervals along the drill hole',61,
    line(20,21,300,21,'#355168',8)+s.map(v=>line(xx(v.from_m),21,xx(v.to_m),21,gold,6)).join('')+
    txt(15,48,'0 m')+txt(305,48,t.eoh_m+' m',teal,'end')):
    warn(t.result==='unavailable'?'Assay unavailable in this release.':'No significant interval listed. The copper grade is unknown here.'))+
   s.map(v=>h(v.from_m+'–'+v.to_m+' m · '+v.Cu_pct+'% Cu')+
    grid([['Interval',v.length_m+' m'],['Au / Ag · g/t',v.Au_gt+' / '+v.Ag_gt],['Zn / Pb · %',v.Zn_pct+' / '+v.Pb_pct],['Fe · %',v.Fe_pct],['S total · %',v.S_total_pct],['Sulphide S · %',v.S_sulphide_pct||'Blank in table']])+
    p(pdf(t.source,v.page,'PDF '+v.page+' · row '+v.row)+(v.label?'':' · Hole ID spans the previous row and this one.'))).join('')+
   p('Downhole lengths can differ from true widths. Rock assays are length-weighted. Cutoff '+t.cut_pct+'% Cu, minimum 2 m, up to 2 m internal dilution. These are not fluid concentrations.')+
   p(pdf(t.source,ler?24:16,'Fire assay and ICP-OES')+' · '+pdf(t.source,ler?29:21,'Compositing')+' · '+file('assays','All intervals'))
 }
 function barite(t){
  const x=v=>81+(+v-135)*1.16
  const plot=d.barite.map((v,i)=>{
   const y=39+i*25,c=v===t?gold:teal
   return '<a href="#registers/nile/barite/'+v.key+'" aria-label="'+v.key+'"><rect x="1" y="'+(y-12)+'" width="318" height="24" rx="4" fill="'+(v===t?'#213e59':'transparent')+'"/>'+
    txt(9,y+4,v.key,c)+line(x(v.Th_low),y,x(v.Th_high),y,c,2)+
    '<circle cx="'+x(v.Th_mean)+'" cy="'+y+'" r="4" fill="'+c+'"/></a>'
  }).join('')
  return h('Wetar · '+t.setting+' · '+t.key)+
   warn('Provisional · Indexed thesis text only. Original pages and individual inclusion data in Appendix E remain unchecked.')+
   p(esc(t.place)+' · '+esc(t.evidence))+
   (t.key==='097024'?h('One inclusion, four heating cycles')+p(d.heating.map(v=>v.Th_C).join(' → ')+' °C. The author attributes the rise to leakage. Count this as one inclusion.'):'')+
   svg('Barite homogenisation ranges with sample means',307,
    [150,200,250,300].map(v=>line(x(v),23,x(v),301)+txt(x(v),16,v+'°C',undefined,'middle')).join('')+plot)+
   p('Select a barite sample. Each line spans reported homogenisation temperatures. Dots are means. Trapping temperatures need a pressure correction.')+
   grid([['Th · °C',t.Th_low+'–'+t.Th_high+' · n '+t.Th_n],['Mean / mode',t.Th_mean+' / '+t.Th_mode],['SD · °C',t.Th_sd],['First melt mean',t.first_n?t.first_mean+' °C · n '+t.first_n:'Unreported'],
    ['Final ice · °C',t.ice_far+' to '+t.ice_near+' · n '+t.ice_n],['Reported wt% NaCl',t.reported],['Recalculated wt% eq.',t.eq_low+'–'+t.eq_high]])+
   (t.salt_check==='1'?warn('The reported range and ice endpoints disagree beyond rounding. Check the scan before using this value.'):'')+
   p('Bodnar’s '+link('https://doi.org/10.1016/0016-7037(93)90378-A','NaCl–water calculation')+' uses the magnitude of final ice depression. This estimates salinity without identifying individual dissolved salts.')+
   h('Same sample number · solid barite')+
   grid([['Table 8.2',t.locator_8_2],['⁸⁷Sr/⁸⁶Sr',t.Sr87_Sr86],['2SE as printed',t.printed_2SE]])+
   (t.locator_conflict==='1'?warn('Site 63 versus 215. Do not combine the measurements until the locality is resolved.'):'')+
   h('Growth and later fluids')+
   p('Pyrite predates the coating in '+bar('099917')+'. Compare the cavity fill in '+bar('097024')+' with the post-ore vein '+bar('099938')+'. Secondary and pseudosecondary trails are common. Host growth alone cannot date these fluids.')+
   p('The table sums to 206 Th results, consistent with 253 attempts and 47 ruptures. First and final melting counts differ from the figure labels. No paired rows or modern drill assignments are inferred.')+
   p(link(url('soton.html'),'Scotney · 2002')+' · Table 6.1 row '+t.row+' · Linkam THM600 · '+file('barite','All sample fields')+' · '+file('heating','Leakage test')+' · '+home())
 }
 return {coverage,sources,tabs:{
  wetar:['Wetar',d.wetar,t=>t.name,wetar,'Wetar'],
  regions:['Indonesia',d.regions,t=>t.place,regions,'I0'],
  permits:['Permits',d.permits,t=>t.name,permits,'P709'],
  drilling:['Drilling',d.collars,t=>t.deposit,drilling,'LKDR0222'],
  barite:['Barite',d.barite,t=>t.setting,barite,'097024']
 }}
}
