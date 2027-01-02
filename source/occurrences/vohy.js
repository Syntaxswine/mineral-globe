// Opt-in edition references. A point alone cannot establish current production.
const vohyLayer=(()=>{
 const shown=[]
 function add(dest,rows){
  shown.length=0
  const more=new Map(vohyData.africa.map(t=>[t.key,t]))
  for(const t of vohyData.sites){
   if(!t.site)continue
   const a=more.get(t.key),status=a?.status||''
   const kind=t.edition+(status?' · '+status:'')
   const words=[t.key,t.site,t.source_country,t.name,t.commodity,kind,a?.division,a?.alt,a?.owner,a?.id].join(' ')
   const v={...t,words,status,source_country:t.source_country.replace("'\x92","’")}
   shown.push(v);dest.set(t.site,v)
   rows.push([+t.lon,+t.lat,t.name,v.source_country,t.commodity,'',kind,t.site])
  }
 }
 function passes(t,v){
  if(!t?.site?.startsWith('VOH-'))return false
  if(v==='dVOall')return true
  if(v==='dVOp')return t.status==='Production'
  return ({dVOx:'Project',dVOd:'Deposit',dVOe:'Table 2',dVOc:'Asia Pacific'})[v]===t.edition
 }
 function countries(k){
  const list=new Set(shown.filter(t=>passes(t,k)).map(t=>t.code))
  return [['','All areas'],...vohyData.countries.filter(t=>list.has(t.key)).map(t=>['@'+t.key,t.name])]
 }
 function card(t){
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.source_country+' · '+t.commodity)+'</p><p>'+esc('USGS · '+t.edition+(t.status?' · '+t.status:''))+'</p>'+
   '<p>Historical reference. Operating identity and current status need separate evidence.</p>'+
   (t.warning?'<p>'+esc(t.warning)+'</p>':'')+
   '<button class="mineAction" data-sh="vohy/sites/'+t.key+'">Inspect source and neighbours ↗</button>'
 }
 return {add,countries,passes,card}
})()

function vohyView(focus,{go,pick,repo}){
 const d=vohyData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('vohy/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Vohy-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="group" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const to=(k,id,s)=>anchor('registers/vohy/'+k+'/'+id,s)
 const nav=a=>a.length?'<nav>'+a.join(' · ')+'</nav>':''
 const site=k=>to('sites',k,k+' · '+find('sites',k).name)
 const pos=t=>t.lat+', '+t.lon
 const jumpList=()=>nav([['afdeposits','Deposits'],['afprojects','Projects'],['afproduction','Production labels'],['ofre','Table 2'],['ofrc','Asia Pacific']].map(([k,s])=>anchor(k,s)))
 function sites(t){
  const a=find('africa',t.key),x=find('asia',t.key),r=find('paper',t.key),b=d.borders.find(v=>v.id===t.key)
  const pair=d.pairs.find(v=>v.key===t.key||v.paper===t.key)
  const near=d.near.filter(v=>v.source===t.key)
  const country=find('countries',t.code)
  return h(t.name)+p(esc(t.key+' · '+t.edition)+' · '+to('countries',t.code,country.name))+
   (t.site?p(anchor('mine/'+t.site,'Locate this reference ↗')):warn('Held off the globe · '+t.hold))+
   (t.warning?warn(t.warning):'')+
   grid([['Source country',t.source_country.replace("'\x92","’")],['Commodity',t.commodity],['Type',a?.kind||r?.kind||x?.kind],['Lat, lon',pos(t)],
    ['Natural Earth',b?[b.reason,b.units].filter(Boolean).join(' · '):'Country agrees']])+
   (a?grid([['Feature / Object',t.key+' / '+a.objectid],['Division',a.division],['Other name',a.alt],['Map label',a.label],
    ['Boundary in release',a.polygon||'No interior match'],['Lat, lon fields',a.field_lat+', '+a.field_lon],['Geometry offset',a.difference_m+' m'],['Location note',a.location],
    [t.edition==='Project'?'WMED ID':'MRData ID',a.id],['Reported source',a.source]])+
     (t.edition==='Project'?grid([['Published status',a.status],['Project Active',a.active],['Owner',a.owner],['Role / share',[a.role,a.share].filter(Boolean).join(' · ')]])+
     warn('Project Active is a source field. It does not date production. The underlying WMED record is unpublished.'):'')+
    p(link('https://doi.org/10.5066/P97EQWXP','USGS database')+' · '+file('africa','Attributes')+' · '+file('fields','Field names')):'')+
   (x?grid([['DBF row',x.row],['DBF / SHP bytes',x.dbf_offset+' / '+x.shape_offset],['Citation',x.citation]])+
    p(src('data-asia.zip','USGS shapefile')+' · '+file('asia','Original row hashes')):'')+
   (r?p(page('ofre',r.page,'Table 2 · PDF '+r.page+' row '+r.row)+' · '+page('ofre',r.reference_page,'Reference column · '+(r.citation_words==='0'?'blank':r.citation_words+' words'))+' · '+file('paper','Page positions')):'')+
   (pair?p(to('pairs',pair.key,'Compare editions · '+(+pair.m/1000).toFixed(2)+' km apart')):'')+
   (t.site?h('Within 1 km')+p(near.length?near.length+' core references. Proximity alone leaves identity open.':'No reference in the frozen core inventory within 1 km.')+
   nav(near.map(v=>anchor('mine/'+v.record,v.name+' · '+v.m+' m')))+p(file('near','All distances')):'')+
   p(file('sites','All survey rows')+' · '+file('borders','Boundary exceptions'))+jumpList()
 }
 const line=(x,y,a,b,c='#355668',w=1)=>'<path d="M'+x+' '+y+'L'+a+' '+b+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'
 const bars=(a,b)=>svg('Map status by source',a.length*38+12,a.map(([s,v,w],i)=>{
  const y=i*38+15
  return txt(10,y,s)+txt(307,y,v+' / '+w,teal,'end')+line(12,y+10,306,y+10,'#274359',6)+
   (+v?line(12,y+10,12+294*v/Math.max(+w,1),y+10,b,6):'')
 }).join(''))
 function countries(t){
  const a=d.sites.filter(v=>v.code===t.key),withheld=a.filter(v=>v.hold),x=a.filter(v=>v.site)
  const rows=['Deposit','Project','Table 2','Asia Pacific'].map(k=>[k,x.filter(v=>v.edition===k).length,a.filter(v=>v.edition===k).length]).filter(r=>r[2])
  return h(t.name)+p('Mapped / listed in each source')+bars(rows,teal)+
   grid([['Held',t.held],['Production label',t.production],['Core rows',t.existing],['Unplaced core IDs',t.unplaced],['Within 1 km of core',t.near],['No core row within 1 km',t.no_core_near],['Edition shifts > 1 km',t.moved]])+
   p('Inventory counts include repeated localities. Distance measures overlap with the core only. Survey gaps and activity today remain open.')+
   (t.key==='MZ'?p(to('census','P5','Artisanal census · Tete')+' · '+to('pairs','MGd039','Pebane country conflict')):'')+
   (t.key==='MG'?p(to('gas','EQ9-13','Ianapera Raman measurements')+' · '+anchor('registers/bary/mines/A2','Other emerald workings')):'')+
   jumpList()+(withheld.length?h('Check before mapping')+nav(withheld.map(v=>site(v.key))):'')+
   (x.length?h('Mapped references')+nav(x.map(v=>site(v.key))):'')+p(file('countries','All country checks'))
 }
 function pairs(t){
  const a=find('sites',t.paper),b=find('sites',t.key)
  return h(a.name+' · '+(+t.m/1000).toFixed(2)+' km shift')+
   p('MRData ID '+esc(t.mrdata)+' minus 2,084 suggests row '+Number(t.paper.slice(1))+' in Table 2. This is an inferred sequence. Operating identity remains open.')+
   grid([['Name comparison',t.comparison],['Country label changed',+t.country_change?'Yes':'No']])+
   [a,b].map(v=>p(site(v.key))+grid([['Country',v.source_country.replace("'\x92","’")],['Lat, lon',pos(v)],['Materials',v.commodity],['Map',v.hold||'Shown']])).join('')+
   (+t.longitude_reversal?warn('Reversing the printed longitude sign would bring the positions within 100 m. Both originals are preserved.'):'')+
   (t.key==='MGd039'?h('Which Pebane?')+p('Both say Madagascar. The database also gives Zambezia and its polygon puts the point in Mozambique. Natural Earth gives no interior match for either position.')+
    p(page('pebane',43,'District profile')+' places Quichanga in Pebane. '+page('pebane',66,'Mineral resources')+' covers Moebase. The '+src('pebane.html','2023 export report')+' links ilmenite to Quichanga. None ties either coordinate to a particular mine.')+
    p(to('countries','MZ','Mozambique')+' · '+to('census','P4','Zambézia census')):'')+
   h('Check other shifts')+nav(['ERd001','MRd003','MAd001','MAd002','CDd056','MGd039'].filter(k=>k!==t.key).map(k=>to('pairs',k,find('sites',k).name)))+
   p(file('pairs','943 comparisons'))
 }
 function census(t){
  return h('Mozambique · '+t.province)+p('2021 census of artisanal mining sites. These province totals do not locate individual workings.')+
   bars([['Active / total',t.active,t.total],...(t.primary?[['Primary / gold',t.primary,t.gold]]:[])],gold)+
   grid([['Inactive',t.inactive],['Gold',t.gold],['Primary / secondary',t.primary?t.primary+' / '+t.secondary:''],['Gems',t.gems],['Tantalite',t.tantalite],['Clay',t.clay],['Stone',t.stone],['Sand',t.sand],['Coal',t.coal]])+
   p('Dashes reproduce the table. Gold categories appear for seven provinces.')+
   h('Two national totals need caution')+
   p(page('moz',11,'Summary')+' gives 583 inactive sites. '+page('moz',17,'Table 3.1')+' gives 585. The provincial sums give 1,577 active and 585 inactive, or 2,162 total.')+
   p(page('moz',18,'Tables 3.3–3.4')+' give the provincial materials and gold types. Clay sums to 297, agreeing with Table 3.2. The total line in 3.3 prints 295.')+
   p(to('countries','MZ','Survey coverage')+' · '+file('census','Province rows'))
 }
 const thesis=(n,s)=>page('toulouse',n,s||'Thesis p. '+(n-2))
 function gas(t){
  const eq=t.sample==='EQ9',rows=d.gas.filter(v=>v.sample===t.sample)
  const cells=d.cells.filter(v=>v.reading===t.key)
  const panel=svg('Raman rows in printed order. Select an inclusion number.',Math.ceil(rows.length/6)*33+9,rows.map((v,i)=>{
   const x=i%6*52+7,y=Math.floor(i/6)*33+5
   return '<a href="#registers/vohy/gas/'+v.key+'" aria-label="'+v.key+'"><rect x="'+x+'" y="'+y+'" width="46" height="28" rx="6" fill="'+(v.key===t.key?'#58452d':v.spectrum?'#124342':'#1c3146')+'" stroke="'+(v.key===t.key?gold:'none')+'"/>'+txt(x+23,y+19,v.number,v.key===t.key?gold:v.spectrum?teal:'#bdd3e1','middle')+'</a>'
  }).join(''))
  return h('Ianapera · '+t.sample+' · FI '+t.number+(eq?' · face '+t.face:''))+
   warn(t.host_note)+p(thesis(188,'2009 sample list')+' · '+thesis(192,'Thesis discussion')+' · '+link('https://doi.org/10.3749/canmin.1700017','2017 article, Table 5'))+
   panel+p('Gold selects a row. Green has a candidate in both tables. Blue has only a thesis row. Asterisks follow the table.')+
   nav([to('gas','EQ9-13','EQ9 · 23 rows'),to('gas','S2-4','S2 · 15 rows')])+
   h('Raman · carbonic phase · mol%')+
   '<table><thead><tr><th>Gas</th><th>2009</th><th>2017</th></tr></thead><tbody>'+cells.map(r=>'<tr><th scope="row">'+esc(r.analyte)+'</th><td>'+esc(r.thesis||'Blank')+'</td><td>'+esc(r.paper||'No pair')+'</td></tr>').join('')+'</tbody></table>'+
   p(thesis(193,'Table 4-3')+' · y '+esc(t.y_pt)+' pt'+(t.spectrum?' · spectrum '+esc(t.spectrum):''))+
   p('Rows are paired by sample and printed inclusion number. Of 88 paired fields, 83 agree. Five blank N₂ cells became nd (undetected). A blank and an undetected value each differ from a measured zero.')+
   (eq?warn('EQ9 13 and 14 give 0.06 and 0.05 mol% H₂S. Both tables differ from the later prose limit of less than 0.05. The sample host remains disputed.'):'')+
   p('Carbonic phase only. These values cannot establish dissolved concentrations in a starting fluid.')+
   p(to('growth','G5','Emerald growth and quarry evidence')+' · '+file('gas','Rows')+' · '+file('cells','All gas fields'))
 }
 function growth(t){
  return h(t.earlier+' → '+t.later)+p(esc(t.texture))+
   warn(t.limit)+p(thesis(t.page)+' · '+file('growth','All observations'))+
   h('Two workings at Ianapera')+
   svg('Relative positions on the quarry sketch. No geographic pins.',180,
   line(143,25,117,153,'#4b6477',1)+
   [[143,25,'Grand',teal],[117,153,'Benato',gold]].map(([x,y,s,c])=>'<circle cx="'+x+'" cy="'+y+'" r="5" fill="'+c+'"/>'+txt(x+12,y+4,s,c)).join('')+
   line(21,149,32,149,teal,3)+txt(21,168,'~100 m')+txt(18,22,'Fig. 3-1b'))+
   p('Grand and Benato are distinct marks on the district map. Benato is described with a 10–20 m shaft. Neither gas sample is tied to one of these excavations.')+
   p(thesis(137,'Working history')+' · '+thesis(138,'Quarry map')+' · '+to('gas','EQ9-13','Raman inclusions'))
 }
 const tabs={
  sites:['Records',d.sites,t=>t.name,sites,'MGd039'],
  countries:['Coverage',d.countries,t=>t.name,countries,'MZ'],
  pairs:['Editions',d.pairs,t=>find('sites',t.key).name,pairs,'MRd003'],
  census:['Census',d.census,t=>t.province,census,'P5'],
  gas:['Raman',d.gas,t=>t.sample+' · '+t.number,gas,'EQ9-13'],
  growth:['Growth',d.growth,t=>t.earlier+' → '+t.later,growth,'G5']
 }
 const [tab='sites',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.sites
 $('shBook').innerHTML='<style>#voPanel{overflow-wrap:anywhere}#voPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#voPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#voPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#voPanel table{table-layout:fixed;width:100%;min-width:0}#voPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#voPanel th{width:39%}#voPanel svg a{cursor:pointer}#voPanel svg a:hover text,#voPanel svg a:focus text{fill:white;text-decoration:underline}#voPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="voPanel"><h3>USGS surveys & Ianapera</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="voFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="voChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="voPrev">← Previous</button><button class="inlineButton" id="voNext">Next →</button></nav><div id="voRead"></div>'+
  p(link(repo+'Vohy.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('voPrev'),next=$('voNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('voChoose').innerHTML='No matching record';$('voRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('voChoose').innerHTML=pick('voPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('voPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('voRead').innerHTML=render(t)+p(anchor('registers/vohy/'+tab+'/'+t.key,'Link to this record'))
 }
 $('voFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
