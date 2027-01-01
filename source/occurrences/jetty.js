// Jetty. Only a released site can navigate to a marker. Statistical fits never assign an ID.
function jettyView(focus,{go,repo,pick}){
 const d=jettyData,[tab='sites',id]=focus?focus.split('/'):[]
 const at=(a,k)=>d[a].find(r=>r.key===k)
 const jump=(k,l,on=false)=>go('jetty/'+k,l,on)
 const file=(k,l)=>link(repo+'Jetty-'+k+'.csv',l)
 const source=(f,l)=>link(d.urls[f],l)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const join=(...a)=>a.filter(Boolean).join(' · ')
 const title=s=>'<article><b>'+esc(s)+'</b></article>'
 const n=x=>x!==''&&Number.isFinite(+x)?String(+Number(x).toPrecision(7)):x
 const table=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const keys=(a,ks)=>ks?ks.split(' ').map(k=>jump(a+'/'+k,k)).join(' '):'—'
 function site(t){
  const c=at('checks',t.key),g=at('grid',t.key)
  let out=title(join(t.name,t.area,t.country))+p(esc(join(t.edition,t.status)))+
   (t.hold?warn('Held · '+t.hold):p(go('map/'+t.key,'Show '+t.key+' on Earth')))+
   table([['Source wording',t.raw],['Material',t.commodity||'Unknown · setting only'],['Longitude, latitude',join(t.lon,t.lat)]])
  if(!c||c.x)out+=p(esc(t.position))
  if(!c)out+=p(jump('areas/'+t.key,'Inspect the polygon calculation'))
  if(c&&c.x){
   out+=table([['Source ID',c.source_id],['EPSG '+c.crs,join(c.x,c.y)],['Listed fields',join(c.listed_x,c.listed_y)],['Field difference',c.difference_m+' m'],['Projection check',c.check_m+' m'],['DEM centre',c.elevation_m+' m · '+c.positive+'/9 positive']])+p(file('checks','Coordinate checks')+' · Copernicus GLO-30, surface only')
   if(g)out+=title('Same angles, different grids')+p('Distance to the listed fields in UTM zone 18N. Clarke 1866 reproduces the arithmetic. The source datum remains open.')+
    table([['WGS 84',g.WGS84+' m'],['Clarke 1866',g.clrk66+' m'],['International 1924',g.intl+' m'],['Clarke 1880',g.clrk80+' m']])+p(file('grid','All 20 grid trials'))
  }
  for(const r of d.near.filter(r=>r.a===t.key||r.b===t.key)){
   const k=r.a===t.key?r.b:r.a
   out+=p(jump('sites/'+k,k)+' · '+esc(r.metres)+' m away · identity open')
  }
  return out+p(link(t.url,t.locator)+' · '+file('near','Close pairs'))
 }
 function area(t){
  let out=title(join(t.layer,t.governorate))+p(esc(join(t.raw,t.commodity)))+
   (at('sites',t.key)?p(jump('sites/'+t.key,'Read quarry record')):warn('Comparison only. No working inferred.'))+
   table([['Polygon area',t.area_m2+' m²'],['Interior · EPSG 28192',join(t.easting,t.northing)],['Nearest edge',t.edge_m+' m'],['Shape check',t.check_m+' m'],['Default shift',t.offset_m+' m']])+
   p('The service transformation is reproducible beyond its stated region of accuracy. The shape check measures agreement between computations.')
  for(const r of d.contacts.filter(v=>v.a===t.key||v.b===t.key)){
   const k=r.a===t.key?r.b:r.a
   out+=p(jump('areas/'+k,k)+' · '+(+r.intersection_m2?esc(r.intersection_m2)+' m² in common':'Edge or point contact'))
  }
  return out+p(link(t.url,t.locator)+' · '+file('contacts','All contacts'))
 }
 function malta(t){
  return title(t.grid)+p(esc(t.operation))+table([['QS55 boundary',t.boundary_m+' m '+t.position],['Operation accuracy',t.accuracy_m?t.accuracy_m+' m':'—']])+
   warn('Bianco gives 451481E, 3966547N without a datum. The Malta-specific operation has a larger stated uncertainty than the inside margin. The original map trial remains unchanged.')+
   p(link(d.urls['mb-quarry.pdf']+'#page=7','Bianco · p. 7')+' · '+source('mt-meta.xml','Service metadata')+' · '+link('https://epsg.io/1144','Malta operation'))
 }
 const head=t=>title(join(t.deposit,t.inclusion))+p(esc(join(t.stage,t.host,t.kind,t.group)))+p(source(t.file,t.sheet+' · row '+t.row)+' · '+esc(t.block))
 function fluid(t){
  const mog=t.deposit==='Mogutu'
  let out=head(t)+warn(t.link==='exact'?'Thermal ID, host, stage and group agree.':t.link==='group conflict'?'Same inclusion ID, different group. Inspect both before pairing.':mog?'Same assemblage only. Letter and number identifiers are not paired.':'No matching thermal ID in this stage and host.')
  if(t.thermal)out+=p('Thermal evidence '+keys('thermal',t.thermal))
  const summaries=mog?d.means.filter(r=>r.keys.split(' ').includes(t.key)&&r.test==='agrees'):d.ratios.filter(r=>r.cell[0]==='C'&&(r.group===t.group||r.alternative===t.group||r.run.split(' ').includes(t.key)))
  out+=p(summaries.map(r=>jump((mog?'means/':'ratios/')+r.key,mog?r.element+' mean':r.group+' · K/Na')).join(' '))
  return out+title('Single inclusion · LA-ICP-MS · ppm')+p('Less-than values are limits. NA and n.a. are retained as printed.'+(mog?' DL gives the adjacent detection limit. Salinity enters calibration.':''))+
   table(d.cells[t.key].map(([a,k,v,c,l])=>[a+' · '+k,v+(c?' · DL '+c+' '+l:'')]))+p(file('cells','Full analytical cells'))
 }
 function thermal(t){
  const mog=t.deposit==='Mogutu'
  const f=d.fluids.filter(q=>q.thermal.split(' ').includes(t.key))
  return head(t)+table([...(mog?[['E · Halite °C',t.halite]]:[]),[(mog?'F · Tmi':'D · Tm')+' °C',t.ice],[(mog?'G':'E')+' · Th °C',t.Th],
   [mog?'H · wt%':'F · wt% NaCl equiv.',t.salinity],...(!mog?[['G · bar',t.P_bar],['H · g/cm³',t.rho]]:[])])+
   (f.length?f.map(q=>p(jump('fluids/'+q.key,q.key+' · '+q.link))).join(''):p('No linked analysis in this comparison.'))+
   p('Th is a homogenization temperature. A blank retains the source gap.')
 }
 function ratio(t){
  const siblings=d.ratios.filter(r=>r.group===t.group)
  const line=(l,v,status,ids)=>p('<b>'+esc(l)+'</b> · '+esc(join(n(v),status))+' '+keys('fluids',ids))
  return title(join(t.group,t.stage,t.host))+p(siblings.map(r=>jump('ratios/'+r.key,r.ratio,t.key===r.key)).join(' '))+
   p(source('mahu3.xlsx','S3 · '+t.cell)+' · '+esc(t.ratio)+' · mean '+esc(t.mean)+' · 1σ '+esc(t.sigma))+
   (t.alternative?warn('S2 has no block with this name. First two tests use '+t.alternative+' as an explicit alternative.'): '')+
   title('Measured terms only')+line('S2 block',t.block_avg,t.block_test,t.block_keys)+line('Same group in S1',t.strict_avg,t.strict_test,t.strict_keys)+line('Group by S1',t.thermal_avg,t.thermal_test,t.thermal_keys)+
   title('Can the arithmetic be replayed?')+p('One of '+esc(t.windows)+' contiguous runs in this stage matches the K/Na population spread. '+keys('fluids',t.run))+
   warn('Diagnostic only. Missing or censored terms enter as zero here. This does not identify a sample or measure an absence.')+
   table([['Mean',join(n(t.diagnostic_avg),t.diagnostic_test)],['Nonzero mean',join(n(t.nonzero_avg),t.nonzero_test)],['Population spread',join(n(t.diagnostic_sigma),t.sigma_test)]])+
   (t.sensitivity?warn(t.sensitivity):'')+p(file('headings','Check group counts')+' · '+jump('ratios/RO16','Inspect row 16'))
 }
 function mean(t){
  return title(join(t.group,t.element))+p(source('mog.xlsx','Table S3 · '+t.cell)+' · ppm')+
   table([['Published mean',t.mean],['Published 1σ',t.sigma],['Numeric mean',t.computed],['Test',t.test]])+p('Group '+keys('fluids',t.keys))+p('Numeric inputs '+keys('fluids',t.numeric))+
   p(d.means.filter(r=>r.group===t.group).map(r=>jump('means/'+r.key,r.element,t.key===r.key)).join(' '))
 }
 function growth(t){
  return title(t.place)+p('<b>'+esc(t.relation)+'</b> · '+esc(t.evidence))+warn(t.limit)+p(link(t.url,t.locator+' · PDF '+t.page))+
   (t.key[0]==='B'?p(go('landing/section/14','Explore the historical section')):'')
 }
 const tabs={
  sites:['Quarries','209 mapped · 5 held for review. Activity labels belong to the survey. '+jump('sites/BHQ-6','Questioned site')+' '+jump('sites/FQY-54','179° W'),t=>join(t.name,t.area),site,'BHQ-3'],
  areas:['Jordan','124 quarry areas, 154 mining rights and 19 exploration areas. '+jump('areas/JMR-255','Inspect an overlap'),t=>join(t.layer,t.commodity),area,'JOQ-11'],
  malta:['Malta','One UTM pair, three readings. The comparison uses the matching quarry number. No new marker.',t=>t.operation,malta,'MT3'],
  fluids:['Chemistry','173 analyses in China. '+jump('fluids/M5','Group conflict')+' '+jump('fluids/M83','Unmatched ID')+' '+jump('fluids/G6','Mogutu'),t=>join(t.deposit,t.inclusion,t.link),fluid,'M5'],
  thermal:['Thermal','378 source rows. The beryl measurements have no individual chemical rows here.',t=>join(t.group,t.inclusion,t.host),thermal],
  ratios:['Mahuaping','Nine ratios in each of 40 groups. Follow the same sample through competing readings of the tables.',t=>join(t.group,t.ratio),ratio,'RC5'],
  means:['Mogutu','478 reported means agree. 266 have no numeric comparison. Only common analytes are tested.',t=>join(t.group,t.element),mean,'AH5'],
  growth:['Growth','Read the locality and the scope of each observation together.',t=>join(t.place,t.relation),growth]
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,name,fn,start]=tabs[tab],rows=d[tab],chosen=at(tab,id)||at(tab,start)||rows[0]
 $('shBody').innerHTML='<section id="jettyPanel" style="overflow-wrap:anywhere"><h3>Quarry grids & trapped fluids</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('jtEntry',label,rows.map(t=>[t.key,t.key+' · '+name(t)]),chosen.key)+'<div id="jtReading"></div>'+
  p(link(repo+'Jetty.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const sel=$('jtEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('jtReading').innerHTML=fn(t)+p(file(tab,'All rows')+' · <a href="#registers/jetty/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
