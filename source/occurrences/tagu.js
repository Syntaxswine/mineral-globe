// Source index points are independent of the three mapped workings and the USGS series.
const taguLayer=(()=>{
 function add(dest,rows){
  for(const t of [...taguData.atlas,...taguData.locations])if(t.site){
   const adit=!!t.pixel_x,hot=t.heading==='Hot Springs'
   const title=adit?t.title:t.locality+' · '+t.heading
   const kind=adit?'Tagu adit · map estimate':hot?'1978 · hot spring':t.activity||'1978 · mineral index'
   const words=[t.site,title,t.modern,t.division,t.keywords,t.review,t.reference,adit?'Kontapin tin tungsten wolfram':'','Myanmar Burma'].join(' ')
   dest.set(t.site,{title,kind,words,adit,hot,work:!!t.activity,path:(adit?'locations/':'atlas/')+t.key})
   rows.push([+t.lon,+t.lat,title,'Myanmar',adit?'Tin and tungsten':t.heading,'',kind,t.site])
  }
 }
 function passes(t,v){
  if(!t)return false
  if(t.adit)return v==='dTGadit'
  return v==='dTGindex'||(v==='dTGwork'&&t.work)||(v==='dTGhot'&&t.hot)
 }
 const card=t=>'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>'+(t.adit?'Approximate symbol from Fig. 2B. Scale conflict. No sample assignment.':t.hot?'Historical thermal feature. No extraction inferred.':'ESCAP · 1978 index. Historical locations may be approximate. Check which commodity was actually worked.')+'</p><button class="mineAction" data-sh="tagu/'+t.path+'">Inspect the evidence ↗</button>'
 return {add,passes,card}
})()

function taguView(focus,{go,pick,repo}){
 const d=taguData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('tagu/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Tagu-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const pin=t=>t.site?p(anchor('mine/'+t.site,'Locate '+t.site+' ↗')):warn('Off map · '+t.hold)
 const index=t=>t.site?anchor('mine/'+t.site,'Locate '+t.site+' ↗'):''
 const amt=t=>d.production.filter(x=>x.atlas===t.key)
 const km=t=>(+t.distance_m/1000).toFixed(3)+' km'
 function atlas(t){
  const q=amt(t),same=d.atlas.filter(u=>u!==t&&t.reference&&u.reference.replace(/\D/g,'')===t.reference.replace(/\D/g,''))
  const area=d.regions.find(v=>v.name===t.modern)
  return h((t.locality||'Unnamed')+' · '+t.heading)+p('ESCAP 1996 · '+page('mm52',t.pdf)+' · printed '+t.printed+', band '+t.band+' · '+page('mm52',199,'Index as of 1978'))+
   grid([['Index reference',t.reference],['Division',t.division],['Source N, E',[t.north,t.east].join(' / ')],...(t.read_n||t.read_e?[['Glyph review',[t.read_n||t.north,t.read_e||t.east].join(' / ')]]:[]),['Modern area',t.modern],['Activity',t.activity||'No signal extracted'],['Evidence',t.evidence],['Text hits',t.keywords]])+
   pin(t)+(t.review?p(esc(t.review)):'')+(t.heading==='Hot Springs'?warn('Thermal locality only. No mine or current activity implied.'):t.activity==='Activity review'?warn('An activity lead can refer to a different commodity or several sites. Check the passage before assigning production.'):!q.length?warn('This entry alone does not establish extraction. Absence of a hit leaves activity open.'):
   h('Reported tons · retain separately')+grid(q.map(r=>[r.period+' · '+r.sequence,r.tons_as_reported+' '+r.product]))+(q[0].review?warn(q[0].review):'')+p(file('production','Output ledger')))+
   (t.locality==='Tagu'?p(jump('locations/UN','Compare the three published positions and adits')):'')+
   (same.length?h('Same index number · check identity')+same.map(v=>jump('atlas/'+v.key,(v.locality||'Unnamed')+' · '+v.heading+' / '+v.key)).join(''):'')+
   p((area?jump('regions/'+area.key,area.name):'')+' '+file('atlas','Full index and row hashes'))+
   p(anchor('mmlist','428 index points')+' · '+anchor('mmwork','91 activity leads')+' · '+anchor('mmhot','23 springs'))
 }
 function regions(t){
  const keys=d.atlas.filter(v=>v.site&&v.modern===t.name)
  return h(t.name+' · 1978 index')+grid([['Mapped entries',t.entries],['Headings',t.headings],['With quantities',t.amounts],['Other reviews',t.other_reviews],['Hot springs',t.hot],['Held here',t.held]])+
   p('MIMU boundaries give 18 reporting areas. Of 536 entries, 428 pass the place check, 77 more intersect one area but remain held, and 31 lack a single modern placement.')+
   warn('This measures coverage of a historical index. Empty categories leave gaps in the evidence.')+
   [...new Set(keys.map(v=>v.heading))].map(name=>{const group=keys.filter(v=>v.heading===name);return h(name+' · '+group.length)+group.map(v=>jump('atlas/'+v.key,v.locality+' · '+v.key)).join('')}).join('')+
   p(file('regions','Area totals')+' · '+src('mmhdx52.json','MIMU / HDX'))
 }
 function locations(t){
  const v=d.locations,points=v.slice(0,3),xy=u=>[27+(+u.pixel_x-489)*.35,54+(+u.pixel_y-1844)*.35]
  return h(t.title)+p('Tagu / Kontapin · southern Myanmar · Sn–W')+
   svg('Tagu adits in the relative positions of Figure 2B',132,txt(12,19,'Figure 2B · relative positions',teal)+txt(303,19,'N ↑',teal,'end')+
    points.map(u=>{const [x,y]=xy(u),c=t===u?gold:teal;return '<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+c+'"/>'+txt(x,y+(u.key==='2'?21:-10),u.key,c,'middle')}).join('')+
    txt(12,118,'Granite')+txt(304,118,'Metasediments',undefined,'end'))+
   p(v.map(u=>jump('locations/'+u.key,u.site?'Adit '+u.key:u.key,u===t)).join(''))+
   grid([['Location check',t.region+' · '+t.country],['N, E',(+t.lat).toFixed(5)+'°, '+(+t.lon).toFixed(5)+'°'],['From Table 3',km(t)],...(t.pixel_x?[['Fig. pixel',t.pixel_x+', '+t.pixel_y]]:[])])+
   p(esc(t.detail))+(t.site?p(index(t)+' · '+anchor('tagu','Three adits')):'')+
   (t.source.endsWith('.pdf')?p(page(t.source.slice(0,-4),t.locator.split(' ')[0],t.locator)+' · '+page('maas52',12,'Phyo & Myint · pp. 322–324')):p(link(repo+t.source,t.source)+' · '+esc(t.locator)))+
   warn('The grid suggests about 82 m across the 50 m bar. Positions follow the ticks. The two map sketches differ in spacing. No adit is tied to an individual inclusion.')+
   h('Distance from the 2019 deposit coordinate')+grid(v.slice(4).map(u=>[u.key+' · '+u.country,km(u)]))+
   p(page('mm52',58,'ESCAP · printed p. 42')+' places the veins in granitoid. '+page('tag52',6,'Htun et al.')+' and the adit study also record mineralization in metasediments. The geographic differences remain unresolved.')+
   p(jump('atlas/192-5','1939 output')+jump('growth/G10','Vein offsets')+jump('fluids/GA','Quartz inclusions')+file('locations','Locations'))
 }
 function agreements(t){
  const a=mekongData.areas.find(v=>v.key===t.area),corners=d.vertices.filter(v=>v.agreement===t.key)
  let chart=''
  if(t.outline){
   const u=JSON.parse(t.outline),v=JSON.parse(a.outline)[0][0],all=u.concat(v)
   const xx=all.map(v=>v[0]),yy=all.map(v=>v[1]),x=Math.min(...xx),y=Math.max(...yy),w=Math.max(...xx)-x,b=y-Math.min(...yy)
   const k=Math.min(266/w,135/b)
   const point=([i,j])=>[160+k*(i-x-w/2),102+k*(y-j-b/2)]
   const shape=(poly,c,dash)=>'<polygon points="'+poly.map(p=>point(p).join(',')).join(' ')+'" fill="'+c+'" fill-opacity=".08" stroke="'+c+'" stroke-width="2" stroke-dasharray="'+dash+'"/>'
   chart=svg('Translated ministry test and ODC '+a.key+' outline',211,txt(12,18,'ODC '+a.key,teal)+txt(94,18,'Ministry · test',gold)+txt(304,18,'N ↑',teal,'end')+
    shape(v,teal,'none')+shape(u,gold,'5 4')+
    txt(12,197,'Maximum residual '+t.max_error+' m',t.max_error>2?gold:teal))
  }
  return h(t.name+' · '+t.material)+p(page('land51',t.pdf,'Ministry draft · item '+t.key)+' · '+esc(t.mode))+
   (t.review?warn(t.review):'')+chart+
   grid([['Listed party',t.party],['Comparison',t.method],['Test order',t.order],['Test ha',t.ha],['Shift E / N',t.outline?t.west_east+' / '+t.south_north+' m':''],['ODC cites list',a?(+t.odc_cites_list?'Yes':'No match in references'):'']])+
   warn('Translation tests outline agreement. The original datum remains unresolved. Agreements alone cannot confirm extraction or present tenure.')+
   (a?p(anchor('registers/mekong/areas/'+a.key,'Review ODC '+a.key+' ↗')):'')+
   ([39,40,41].includes(+t.key)?p('Items 39 and 40 give the same shift for ten corners. With that shift, reading C as 442900 in 41 fits all six, conditionally.')+['39','40','41'].map(k=>jump('agreements/'+k,'Khvav '+k,k===t.key)).join(''):'')+
   h('Coordinate text · E / N')+grid(corners.map(v=>[v.letter,v.printed_e+' / '+v.printed_n]))+
   p(file('agreements','53 parcels')+' · '+file('vertices','326 labels')+' · '+jump('agreements/31','Bos Dambang')+jump('agreements/33c','Phnom Bak'))
 }
 const news=()=>src('tn52.html','Angkor Resources · Tables 2–3')
 const caution=()=>warn('Thmei North · company summary only. The 300–415 °C interval is Early in the fluid table and Main in the vein table. Salt basis, sample links and primary data remain unresolved.')+p(news()+' · '+anchor('registers/mekong/areas/430','Andong Bor area'))
 function fluids(t){
  const mm=!!t.n,g=d.fluids.filter(u=>!!u.n===mm)
  const bars=svg('Temperature intervals in degrees Celsius',52+34*g.length,
   txt(12,18,mm?'Total homogenization · °C':'Reported temperatures · °C',teal)+
   g.map((u,i)=>{const y=42+34*i,c=u===t?gold:teal,x=a=>45+(a-120)*.81
    return txt(9,y+4,u.key,c)+'<line x1="'+x(u.low_C)+'" x2="'+x(u.high_C)+'" y1="'+y+'" y2="'+y+'" stroke="'+c+'" stroke-width="5"/>'+
     (u.peak_C?'<circle cx="'+x(u.peak_C)+'" cy="'+y+'" r="4" fill="#fff"/>':'')+
     txt(x(u.low_C),y+16,u.low_C,undefined,'middle')+txt(x(u.high_C),y+16,u.high_C,undefined,'middle')}).join('')+
     txt(12,40+34*g.length,mm?'White dot · reported peak':'Stage labels unresolved'))
  return h((mm?'Tagu · ':'')+t.quartz_in+' · '+t.population)+bars+
   p(g.map(u=>jump('fluids/'+u.key,u.key,u===t)).join(''))+
   grid([['Quartz population',t.population],['Count',t.n],[t.temperature,t.low_C+'–'+t.high_C+' °C'],['Salt',t.salt_min+'–'+t.salt_max+' '+t.unit],
    ...[['Peak',t.peak_C],['Ice melt',t.Tice_C],['Clathrate melt',t.Tm_clath_C],['CO₂ melt',t.Tm_CO2_C],['Partial Th CO₂',t.Th_CO2_C]].filter(r=>r[1]).map(([k,v])=>[k,v+' °C'])])+
   (mm?p(page('tag52',18,t.locator)+' · '+page('tag52',16,'§3.4, method'))+
    p('Linkam LK600 · Nikon Y-IM. Seven quartz samples, 297 inclusions interpreted as primary. The four groups are summaries. No per-adit chemistry or trapping pressure is inferred.')+
    h('Recalculate salt · wt% NaCl equivalent')+p(t.key==='GC'?'Clathrate melt T in °C. 15.52022 − 1.02342T − 0.05286T².':'Ice depression d = −T in °C. 1.78d − 0.0442d² + 0.000557d³.')+
    grid(d.replay.filter(u=>u.population===t.key).map(u=>[u.melt_C+' °C',u.replay+' → '+u.printed+' printed']))+
    p('All eight endpoints agree to one decimal. This checks the arithmetic of the publication. The ranges cannot establish a full fluid recipe.')+
    p(file('replay','Endpoint tests')+' · '+jump('locations/1','Adits')+jump('growth/G01','Growth')+jump('fluids/TE','Cambodia')):caution()+jump('growth/G12','Vein sequence')+jump('fluids/GA','Myanmar'))+
   p(file('fluids','Fluid groups'))
 }
 function growth(t){
  return h(t.relation)+p(esc(t.first)+(+t.ordered?' → ':' ↔ ')+esc(t.second))+p(esc(t.note))+
   (t.source==='tn52.html'?caution():p(page(t.source.slice(0,-4),t.locator.split(' ')[0],'PDF '+t.locator)+' · Tagu')+
    p('Only the cited texture carries this relationship. No universal sequence or adit assignment is implied.')+jump('locations/1','Adit map'))+
   p(jump('fluids/'+(t.source==='tn52.html'?'TE':'GA'),'Quartz populations')+file('growth','Observations'))
 }
 const tabs={
  locations:['Tagu',d.locations,t=>t.title,locations,'1'],
  atlas:['1978 index',d.atlas,t=>(t.locality||'Unnamed')+' · '+t.heading,atlas,'192-5'],
  regions:['Coverage',d.regions,t=>t.name,regions,'M06'],
  agreements:['Cambodia',d.agreements,t=>t.name+' · '+t.material,agreements,'41'],
  growth:['Growth',d.growth,t=>t.first+' · '+t.second,growth,'G01'],
  fluids:['Fluids',d.fluids,t=>t.quartz_in+' · '+t.population,fluids,'GA']
 }
 const [tab='locations',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.locations
 $('shBook').innerHTML='<style>#tgPanel{overflow-wrap:anywhere}#tgPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#tgPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#tgPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#tgPanel table{table-layout:fixed;width:100%;min-width:0}#tgPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#tgPanel th{width:39%}#tgPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="tgPanel"><h3>Myanmar & Cambodia · Field evidence</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="tgFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="tgChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="tgPrev">← Previous</button><button class="inlineButton" id="tgNext">Next →</button></nav><div id="tgRead"></div>'+
  p(link(repo+'Tagu.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('tgPrev'),next=$('tgNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('tgChoose').innerHTML='No matching record';$('tgRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('tgChoose').innerHTML=pick('tgPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('tgPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('tgRead').innerHTML=render(t)+p(anchor('registers/tagu/'+tab+'/'+t.key,'Link to this record'))
 }
 $('tgFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
