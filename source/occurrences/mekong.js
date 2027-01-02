// The operator symbol, an area reference and a historical deposit are separate map features.
const mekongLayer=(()=>{
 function add(dest,rows){
  const d=mekongData,findConflict=k=>d.quarries.some(q=>q.key===k&&q.differences)
  function row(site,x,y,title,kind,material,filter,path,words){
   dest.set(site,{title,kind,filter,path,words:[site,title,kind,material,words,'Cambodia'].join(' ')})
   rows.push([+x,+y,title,'Cambodia',material,'',kind,site])
  }
  for(const r of d.areas)if(r.site){
   const name=r.area_name&&r.area_name!=='Not found'?r.area_name:r.province
   row(r.site,r.lon,r.lat,name+' · ODC '+r.key,findConflict(r.key)?'ODC reference · ministry outline differs':'Concession reference · status varies',r.commodity||'Unspecified','dKHarea','areas/'+r.key,
    [r.district,r.province,r.area_kh,r.commodity_kh,r.province_kh,r.data_class].join(' '))
  }
  for(const r of d.deposits)if(r.site)row(r.site,r.lon,r.lat,r.name+' · '+r.number,'JICA mineral locality',r.material,'dKHrock','deposits/'+r.key,r.province)
  const t=d.okvau[0]
  row('KHM-0009',t.longitude,t.latitude,'Okvau Gold Mine','Operator symbol · approximate','Gold','dKHmine','facilities/0009','Renaissance Emerald Mondulkiri Kaev Seima KHM0009')
 }
 const card=t=>'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>'+({
  dKHmine:'Emerald, FY2026 · 100,405 oz gold. Figure 12 locates the operation to map scale. Datum unresolved.',
  dKHarea:'Interior point in an ODC area. Applications and exploration are included. Excavation unconfirmed here.',
  dKHrock:'JICA 2010 · deposit or occurrence. Position interpreted from the printed degrees and minutes. Extraction unconfirmed.'
 })[t.filter]+'</p><button class="mineAction" data-sh="mekong/'+t.path+'">Inspect the evidence ↗</button>'
 return {add,card,passes:(t,v)=>!!t?.filter&&v===t.filter}
})()

function mekongView(focus,{go,pick,repo}){
 const d=mekongData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('mekong/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Mekong-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const thesis=(n,s)=>page('eng2887',n,s)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const pin=t=>t.site?p(anchor('mine/'+t.site,'Locate '+t.site+' ↗')):warn('Off map · '+t.hold)
 const named=(k,t)=>k==='areas'?'ODC '+t.key+' · '+(t.commodity||'Unspecified'):t.number+' · '+t.name
 const other=(k,id)=>jump(k+'/'+id,named(k,find(k,id)))
 const related=(k,t)=>d.windows.filter(i=>i[k]===t.key).map(i=>jump('windows/'+i.key,'Compare '+i.key+' · '+(+i.centre_inside?'inside':i.distance_m+' m away'))).join(' ')
 const facts=t=>d.facilities.filter(f=>f.area===t.key).map(f=>jump('facilities/'+f.key,f.facility+' · '+f.assessment)).join(' ')
 const areaCredit=()=>p(src('odc.html','Open Development Cambodia')+' · '+link('https://creativecommons.org/licenses/by-sa/4.0/','Adapted under CC BY-SA 4.0'))
 function plot(t,point,label){
  if(!t.outline)return ''
  const rings=JSON.parse(t.outline).flat(),pts=rings.flat()
  if(point)pts.push(point)
  const q=find('quarries',t.key)
  const alternate=q?.differences?JSON.parse(q.outline).flat():[]
  pts.push(...alternate.flat())
  const xs=pts.map(a=>a[0]),ys=pts.map(a=>a[1])
  const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys)
  const s=Math.min(280/(x1-x0),144/(y1-y0)),x=u=>160+(u-(x0+x1)/2)*s,y=v=>99-(v-(y0+y1)/2)*s
  const outline=rings=>rings.map(r=>'M'+r.map(([u,v])=>x(u).toFixed(2)+' '+y(v).toFixed(2)).join('L')+'Z').join('')
  const size=[10,20,50,100,200,500,1000,2000,5000,10000,20000,50000].filter(n=>s*n<96).pop()||1
  return svg('ODC '+t.key+' projected outline'+(point?' and '+label:''),204,
   txt(12,18,'ODC '+t.key,teal)+txt(305,18,'N ↑',undefined,'end')+
   '<path d="'+outline(rings)+'" fill="#18464d" fill-rule="evenodd" stroke="'+teal+'" stroke-width="1.6"/>'+
   (alternate.length?'<path d="'+outline(alternate)+'" fill="#bc9cff" fill-opacity=".14" stroke="#d4baff" stroke-dasharray="5 3" stroke-width="2"/>'+txt(305,34,'Ministry', '#d4baff','end'):'')+
   (point?'<circle cx="'+x(point[0])+'" cy="'+y(point[1])+'" r="4.8" fill="'+gold+'" stroke="#0c1723"/>'+txt(305,191,'● '+label,gold,'end'):'')+
   '<path d="M13 180v5h'+size*s+'v-5" fill="none" stroke="#cfdeef"/>'+txt(13,199,size>=1000?size/1000+' km':size+' m'))
 }
 function ministry(t){
  const q=find('quarries',t.key)
  if(!q)return ''
  const caution=t.key==='19'?'Bos Dambang · I and J differ by 4 km in northing. The point for D-090 falls about 201 m outside the translated ministry list. Both outlines remain candidates.':
   t.key==='22'?'Name and extent unresolved. Phnom Bak and Phnom Nak share eastings after alignment. Their northings differ by 1–5 km. The globe shows only the ODC reference.':''
  return h('Ministry · '+q.name)+(caution?warn(caution)+p('Dashed violet traces the translated ministry coordinates. Teal shows the ODC geometry.') :
   p('All '+q.sequence.length+' corners agree to the nearest metre after the common shift.'))+
   grid([['Item',q.item],['Ministry · ha',q.ha],['ODC geometry · ha',t.geometry_ha],['Corner order',q.sequence]])+
   p('52 of 58 corners agree across ten comparisons after a shift of 408 m west and 316 m north. This empirical fit leaves the original datum open.')+
   p(page('land51',+q.pdf,'Corner table')+' · '+file('corners','58 checks')+' · '+file('quarries','Outlines'))
 }
 function areas(t){
  const links=t.profile_links.split(' ').filter(Boolean)
  return h((t.area_name&&t.area_name!=='Not found'?t.area_name:t.province)+' · ODC '+t.key)+
   p('307 records · 164 area references. Applications, exploration and production reports coexist.')+
   plot(t)+pin(t)+ministry(t)+
   (typeof taguData!=='undefined'?taguData.agreements.filter(v=>v.area===t.key).map(v=>p(anchor('registers/tagu/agreements/'+v.key,'Compare ministry parcel '+v.key+' ↗'))).join(''):'')+(t.same_shape?warn('Same geometry as ODC '+t.same_shape+'. Identity unresolved.')+other('areas',t.same_shape):'')+
   grid([['Commodity',t.commodity],['Khmer',t.commodity_kh],['Province',t.province],['ខេត្ត',t.province_kh],['District',t.district],['Area',t.area_kh],
    ['Evidence',t.data_class],['Mining status',t.min_status],['Implementation',t.imp_status],['Source date',t.con_date],['Last update',t.last_updat],
    ['Listed ha',t.con_size_h],['Polygon ha',t.geometry_ha],['Point province',t.inside]])+
   p(facts(t)+' '+related('area',t))+p(anchor('khareas','Map the 164 area references')+' · '+file('areas','ODC fields'))+
   p(src('od0.sqlite','English')+' · '+src('od1.sqlite','Khmer')+' · '+src('kh.html','Profiles')+' · '+links.map((u,i)=>link(u,'Source '+(i+1))).join(' · '))+areaCredit()
 }
 function windows(t){
  const a=find('areas',t.area),r=find('deposits',t.deposit)
  return h(r.name+' · '+a.area_name)+plot(a,JSON.parse(r.utm),r.number)+
   p('Teal traces the ODC polygon. Gold marks the JICA coordinate. Both use the same scale.')+
   grid([['JICA',r.material],['ODC',a.commodity],['ODC centre test',+t.centre_inside?'Inside':t.distance_m+' m away'],['Window in ODC',t.box_pct+'%']])+ministry(a)+
   warn('The window assumes rounding by half the last printed minute digit on each axis. Overlap measures area. It cannot establish mine identity.')+
   other('deposits',t.deposit)+' '+other('areas',t.area)+' '+facts(a)+
   p(jump('windows/090-19','Bos Dambang')+' '+jump('windows/104-15','Phnom Loang')+' '+jump('windows/104-20','Compare Touk Meas'))+
   p(file('windows','78 comparisons'))+areaCredit()
 }
 function deposits(t){
  let note=''
  if(t.key==='040')note=h('A former quarry near the border')+p('The UN atlas gives this same coordinate and describes molybdenite, chalcopyrite and pyrite in quartz veins. JICA station 11 describes a former quarry with 40 m of mineralization across a 70 m granite exposure. The station identity is unresolved.')+
   p(page('escap',48,'UN ESCAP §8.2')+' · '+page('j3',55,'Table 5.5.3')+' · '+page('j5',130,'Photo 8'))
  if(['123','016'].includes(t.key))note=p('Bokeo has two entries at this position. Keep the material labels separate. Nearby shaft photographs do not localize the analysed zircon.')+jump('zircon/Z1','Open zircon evidence')
  return h(t.name+' · '+t.material)+p('JICA 2010 · 137 numbered occurrences. Only 116 pass the map screen.')+
   grid([['Deposit',t.number],['UNIFC',t.unifc],['Printed province',t.province],['Printed D° M′',t.east+' / '+t.north],['ADM1 today',t.inside]])+
   pin(t)+p(related('deposit',t))+(t.same_position?p('Same printed coordinate · '+t.same_position.split(' ').map(k=>other('deposits',k)).join(' ')):'')+
   note+p(page('j5',+t.pdf,'Appendix V-1')+' · '+file('deposits','Register')+' · '+anchor('khrock','Map localities'))+
   p('Field evidence in the same survey includes a working quarry at station 2 and a former quarry at station 11. Neither has a confirmed register ID. '+
    page('j3',54,'Map')+' · '+page('j3',55,'Survey')+' · '+page('j5',129,'Photos 2–3'))
 }
 function facilities(t){
  const mine=t.key==='0009',a=mine&&find('areas','265')
  return h(t.name)+p('USGS · 23 facilities across 24 listings. Fourteen have a specific ODC comparison.')+
   (mine?plot(a,[+d.okvau[0].east,+d.okvau[0].north],'Okvau · Fig. 12')+p(anchor('mine/KHM-0009','Locate the mine symbol ↗')):'')+
   grid([['Facility',t.facility],['Operator',t.operator],['Reported material',t.material],['Place',t.place],['USGS label',t.yearbook_status],['Review',t.assessment]])+
   p(esc(t.review))+(t.area?other('areas',t.area):'')+(t.site?pin(t):'')+
   (mine?h('First pour to FY2026')+p('First gold in June 2021, commercial production in September. Emerald reports 98,110 oz in FY2025 and 100,405 oz in FY2026. The four quarterly totals add to 100,406 oz. The 1 oz difference is unresolved.')+
   warn('Map symbol only. The printed grid lacks a datum. Both readings fall in Kaev Seima and ODC 265, including four ±6 pixel corners each. Indian 1960 uses a ballpark transformation.')+
   p(page('okreport',9,'Overview')+' · '+page('okreport',10,'Table 1')+' · '+page('okreport',15,'Figure 12')+' · '+page('okvau',14,'Survey grid')+' · '+file('okvau','Grid tests'))+areaCredit():'')+
   p(link('https://doi.org/10.5066/P1KEQASH','USGS records '+t.record)+' · '+link(repo+'Yearbook.csv','Facility rows')+' · '+file('facilities','Review'))
 }
 function provinces(t){
  const bars=(y,k,label)=>{
   const a=+t[k+'_mentions'],b=+t[k+'_points'],s=218/Math.max(1,t.areas_mentions,t.deposits_mentions)
   return txt(12,y,label)+txt(307,y,b+' / '+a,teal,'end')+'<path d="M12 '+(y+15)+'h'+(s*a)+'" stroke="#365067" stroke-width="10"/><path d="M12 '+(y+15)+'h'+(s*b)+'" stroke="'+teal+'" stroke-width="10"/>'
  }
  return h(t.name)+svg('Map points relative to source mentions',110,bars(22,'areas','Concessions')+bars(76,'deposits','Mineral localities'))+
   p('Mapped points / mentions in each source. An area can name several provinces. The screen uses one interior reference and contemporary boundaries.')+
   p('Phnom Penh, Kep and Svay Rieng have no points in these two layers. Missing coverage says nothing about actual extraction.')+
   p(anchor('khareas','164 area references')+' · '+anchor('khrock','116 deposit records')+' · '+anchor('registers/disc/countries/KH','Country ledger · 38 core records'))+
   p(src('khm.zip','MLMUPC / WFP · boundaries')+' · '+file('provinces','25 provinces'))+areaCredit()
 }

 const caveat=()=>warn('Thesis text checked online. The PDF download failed, so page images and a local fingerprint remain open.')+
  p(src('kyu.html','Kyushu · 2019 thesis')+' · '+page('halo',5,'Halo exploration map'))
 function inclusions(t){
  const phases={II:'Liquid rich',III:'Vapour rich',IV:'Anhydrite and opaque phase',V:'Opaque phase',VI:'Halite bearing'}
  const peers=d.inclusions.filter(r=>r.sample===t.sample)
  const graph=svg('Homogenization temperature by inclusion type · degrees Celsius',55+peers.length*29,
   [150,250,350,450].map(n=>txt(52+(n-150)*.72,19,n,undefined,'middle')).join('')+
   peers.map((r,i)=>{
    const [lo,hi=lo]=r.Th_C.replace('>','').split('–'),x=n=>52+(n-150)*.72,y=38+i*29,c=t.key===r.key?gold:teal
    return txt(11,y+4,r.phase,c)+'<path d="M'+x(lo)+' '+y+'H'+x(hi)+'" stroke="'+c+'" stroke-width="5" stroke-linecap="round"/>'+
     (r.Th_C.includes('>')?txt(x(hi)+6,y+4,'→',c):'')
   }).join('')+txt(304,45+peers.length*29,'Th · °C',undefined,'end'))
  return h(t.sample+' · type '+t.phase)+p('Halo · quartz. The 17 published groups summarize 223 measurements. Twelve have estimated salinity.')+
   graph+p('Gold marks the selected group. Rows within a sample are fluid types, with no time order implied.')+
   p(peers.map(r=>jump('inclusions/'+r.key,'Type '+r.phase,r===t)).join(' '))+
   grid([['Table stage',t.stage_table],['Alteration',t.alteration],['Vein',t.vein],['Inclusion',phases[t.phase]],['Size · μm',t.size_um],['Vapour · vol%',t.vapor_vol_pct],['Petrography / measured',t.petrographic_n+' / '+t.measured_n],
    ['Th · °C',t.Th_C],['Halite Td · °C',t.Td_C],['wt% NaCl eq',t.wt_pct_NaCl_eq||'Unreported in table']])+
   warn(t.review)+p('The author selected inclusions interpreted as primary. Linkam LK600 · 1 °C/min. Th records liquid–vapour homogenization. Td records halite dissolution. Equivalent salinity is model dependent. Individual ice readings and full dissolved chemistry remain unavailable here.')+
   p(thesis(152,'Table 5.3')+' · '+thesis(139,'Table 5.1')+' · '+thesis(136,'Selection')+' · '+thesis(35,'Method')+' · '+thesis(+t.discussion+26,'Discussion')+
    (t.sample==='S9-3'?' · '+thesis(137,'Stage IV')+' · '+thesis(153,'Stage conflict'):'')+(t.sample==='D2-53.0'?' · '+thesis(146,'Fig. 5.2')+' · '+thesis(151,'Hole ID')+' · '+thesis(132,'D1-53.2'):'')+' · '+file('inclusions','All groups'))+caveat()
 }
 function growth(t){
  return h('Halo · '+t.locator)+p('Crosscutting evidence · '+(t.key==='G6'?'disputed order':'earlier to later'))+
   grid([[t.key==='G6'?'Caption first':'Earlier',t.earlier],[t.key==='G6'?'Caption later':'Later',t.later]])+warn(t.review)+
   p('Each contact stands alone. None assigns the age of a specific trapped fluid.')+
   p(thesis(+t.pdf,'View evidence')+' · '+thesis(133,'Drill entries')+' · '+file('growth','All contacts'))+caveat()
 }
 function zircon(t){
  return h('Ratanakiri · '+t.locator)+p(t.host+' · '+t.method)+p(esc(t.observation))+warn(t.limit)+
   p(page('zircon',37,'Methods')+' · '+page('zircon',38,'Results')+' · '+page('zircon',39,'Fig. 7')+' · '+file('zircon','Observations'))+
   h('Which shaft?')+p('Zeug and colleagues describe shafts to 17 m around Bo Keo and shallower gravels near Bo Loi. Two large specimens bought in Ban Lung were attributed to Phnum Trom. Fig. 7 does not identify an individual working.')+
   p(page('zircon',33,'Mining photographs')+' · '+page('zircon',34,'Workings')+' · '+page('zircon',36,'Acquisition'))+
   other('deposits','016')+' '+other('deposits','123')
 }
 const tabs={
  facilities:['Mines & quarries',d.facilities,t=>t.name,facilities,'0009'],
  windows:['Compare',d.windows,t=>find('deposits',t.deposit).name+' / ODC '+t.area,windows,'090-19'],
  areas:['Concessions',d.areas,t=>[t.province,t.commodity].filter(Boolean).join(' · '),areas,'265'],
  deposits:['Localities',d.deposits,t=>t.name+' · '+t.material,deposits,'040'],
  provinces:['Gaps',d.provinces,t=>t.name,provinces,'KHM-007'],
  growth:['Growth',d.growth,t=>t.locator,growth,'G1'],
  inclusions:['Halo fluids',d.inclusions,t=>t.sample+' · '+t.phase,inclusions,'H04'],
  zircon:['Zircon',d.zircon,t=>t.locator,zircon,'Z2']
 }
 const [tab='facilities',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.facilities
 $('shBook').innerHTML='<style>#khPanel{overflow-wrap:anywhere}#khPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#khPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#khPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#khPanel table{table-layout:fixed;width:100%;min-width:0}#khPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#khPanel th{width:39%}#khPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="khPanel"><h3>Cambodia · From workings to fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="khFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="khChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="khPrev">← Previous</button><button class="inlineButton" id="khNext">Next →</button></nav><div id="khRead"></div>'+
  p(link(repo+'Mekong.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('khPrev'),next=$('khNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('khChoose').innerHTML='No matching record';$('khRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('khChoose').innerHTML=pick('khPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('khPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('khRead').innerHTML=render(t)+p(anchor('registers/mekong/'+tab+'/'+t.key,'Link to this record'))
 }
 $('khFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
