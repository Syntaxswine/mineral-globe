function lodeView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['areas']
 const arg=route
 const u=lodeData.urls,cache={}
 function data(k){
  const [fields,values]=lodeData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"areas":"54 areas","members":"Single lists","quarries":"Frikstad","survey":"NSW grids","growth":"Growth order","groups":"Phase pairs","analyses":"Fluid chemistry","sites":"Ontario","common":"Shared ground","partial":"Surrenders"}
 const jump=(k,l,on=false)=>go('lode/'+k,l,on)
 const csv=(k,l)=>link(repo+'Lode-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff',muted='#93aabd'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>50
  const search=searchable?'<label class="llFind">Find a record<input id="llQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="llCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="lodePanel"><h3>Mole Granite & Ontario</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('llPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="llRead"></div>'+p(link(repo+'Lode.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('llPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('llQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape','other'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('llCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('llPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('llPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('llRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('llRead'),permalink=s=>p(link('#registers/lode/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const indexes=new Map()
 function related(k,f,v){
  const h=k+'_'+f
  if(!indexes.has(h)){
   const by=new Map()
   for(const t of data(k)){
    if(!by.has(t[f]))by.set(t[f],[])
    by.get(t[f]).push(t)
   }
   indexes.set(h,by)
  }
  return indexes.get(h).get(v)||[]
 }
 const jumpTo=(k,f,v,label)=>related(k,f,v).map(x=>jump(k+'/'+x.key,label(x))).join(' ')
 const source=(r,label='Open source')=>link(u[r.file]+(r.page?'#page='+r.page:''),label+(r.page?' · p. '+r.page:''))
 const pos=t=>t.lat+'°, '+t.lon+'°'
 const where=t=>t.site?p(globe(t.site)):warn('Off globe · '+t.hold)
 const browse=(intro,label,name,def,render)=>show(intro,label,data(tab),'key',name,def,t=>render(t)+details(t,tab))
 const get=(k,id)=>related(k,'key',id)[0]
 const vals=s=>s?s.split('|'):[]
 const names=s=>esc(vals(s).join(', '))
 const page=n=>pdf('au',n,'Audétat · p. '+(n-9))
 const mlink=k=>link('https://www.mindat.org/loc-'+k+'.html','Mindat '+k)
 const area=k=>jump('areas/'+k,k)
 const member=k=>jump('members/'+k,k)
 const history=()=>jump('quarries/2483','Compare the 1935 survey')
 const titleRow=r=>title(r.key+' · '+r.place+' · '+r.focus)
 const markers=['Quartz','Beryl','Muscovite','Ilmenite','Zircon']
 const plot=(r,ss)=>svg('Mineral names present on each list. From left, quartz, beryl, muscovite, ilmenite and zircon.',55+ss.length*27,
  markers.map((w,i)=>txt(119+i*46,22,['Qz','Brl','Ms','Ilm','Zrn'][i],w===r.focus?amber:muted)).join('')+
  ss.map(([label,s],j)=>txt(10,49+j*27,label)+markers.map((w,i)=>dot(128+i*46,45+j*27,vals(s).includes(w)?(w===r.focus?amber:mint):'#354557',5)).join('')).join(''))
 const legend=()=>p('Quartz · beryl · muscovite · ilmenite · zircon. A bright dot marks a listing. Amber marks the search mineral if present. A dim dot means unlisted.')
 if(tab==='areas')return browse(p('Which pieces of a crystal’s history can one locality list preserve? '+jump('growth/F2','See the Australian crystal')),
   'Candidate area',r=>r.key+' · '+r.place+' · '+r.focus,'L45',r=>{
    const c=related('covers','area',r.key),a=related('links','area',r.key)
    return titleRow(r)+title(c.length>1?'It takes at least '+c.length+' lists':c.length?'One list can supply all five names':'The five names do not all appear here')+
     plot(r,[['Area total',r.union],...c.map(v=>[v.code,v.terms])])+legend()+
     (c.length?p('One smallest combination. Other combinations may work too.')+c.map(t=>p(mlink(t.code)+' · '+esc(t.name)+' · MED row '+t.row)).join(''):'')+
     (r.key==='L45'?warn('No eligible list reports even quartz with beryl. One combination uses zircon from an alluvial locality. A transported grain cannot date a vein here.')+p(jump('survey/162237','Check the Binghi crossing')):'')+
     (['L01','L06','L34'].includes(r.key)?p(history()):'')+
     table([['Eligible MED lists',r.eligible+' of '+r.rows+' records'],['MED held aside',r.held],['Quartz + beryl',r.pair],['Also muscovite',r.trio],['Also ilmenite',r.four],['All five',r.five]])+
     (a.length?p('Lists with the first three names')+p(a.map(t=>member(t.record)).join(' ')):'')+
     title('Leave out the search mineral')+p('Require the '+r.remaining+' other markers. '+r.control_yes+' qualifying lists report '+esc(r.focus)+' and '+r.control_no+' leave it unlisted.')+
     p(vals(r.controls).map(member).join(' '))+warn('The five names come from successive growth surfaces. A combined list cannot tell us which surfaces are present. No candidate verdict changes.')+
     p('<a href="#mineral-layers/overprint/'+esc(r.key)+'">Open the original comparison</a>'+' · '+csv('flags','Source list checks')+' · '+csv('covers','Minimum sets'))
   })
 if(tab==='members')return browse(p('104 distinct MED records mention quartz, beryl and muscovite. Nine also list ilmenite and zircon. A quarry list can span multiple veins.'),'Locality',r=>r.key+' · '+r.name,'2483',r=>
   title(r.name)+plot({},[['One list',r.terms]])+legend()+
   table([['Full list size',r.n],['Export row',r.row],['Atlas position',r.position],['Coordinates',pos(r)]])+
   related('links','record',r.key).map(a=>p(area(a.area)+' · '+esc(a.target)+' '+a.listed)).join('')+
   (get('quarries',r.key)?p(jump('quarries/'+r.key,'Read the older field account')):'')+
   p(mlink(r.key)+' · '+csv('links','Window membership')+' · '+csv('flags','List hashes')))
 if(tab==='quarries')return browse(p('Two neighbouring quarries have different lists in the two surveys. The 1935 table marks zircon at neither. The MED export lists it at Tuftane.'),'Quarry',r=>r.place+' · Frikstad '+(r.number-87),'2483',r=>{
  const q=get('quarries',r.key==='2483'?'189414':'2483')
  return title(r.place+' · survey no. '+r.number)+p(esc(r.locator))+
   plot({focus:'Zircon'},[['1935',r.old],['MED',r.names],[q.place+' MED',q.names]])+legend()+
   table([['1935 marks',r.marks.replaceAll('|',', ')],['1935 names',vals(r.old).join(', ')],['MED row',r.row+' · '+r.n+' names'],['Both MED lists',vals(r.shared).join(', ')],['Only this list',vals(r.unique).join(', ')]])+
   warn('The MED points are 293 m apart. The surveyed symbols are about 340 m apart at map scale. The two lists differ by more than zircon. Check comparable cuts and dated specimens before drawing a boundary.')+
   p(jump('quarries/'+q.key,q.place)+' '+member(r.key)+' '+area('L01'))+
   p(pdf('ivel',29,'Bjørlykke · p. 239')+' · '+pdf('ivel',92,'Row key')+' · '+pdf('ivel',93,'Table 18')+' · '+pdf('ivel',102,'Quarry map')+' · '+mlink(r.key))
 })
 const surveys=k=>jump('survey/'+k,get('survey',k).name)
 if(tab==='survey')return browse(p('Three possible datums for grid zone 56 south. The thesis names the map sheets, but the datum is uncertain. All distances use the NSW occurrence point.'),'Survey occurrence',r=>r.key+' · '+r.name,'162237',r=>{
  const g=related('grid','ref',r.key)
  return title(r.name)+table([['NSW occurrence',r.key+' · row '+r.row],['Commodity',r.commodity],['Location',pos(r)],['Survey',r.method+' · '+r.accuracy],['Mine field',r.mine]])+
  p(link(r.url,'NSW survey')+(r.site?' · '+globe(r.site):''))+
  (r.med?p(mlink(r.med)+' · '+esc(r.med_name)+' · MED row '+r.med_row+' · '+r.delta+' m from NSW'):
    '')+(['162237','162477'].includes(r.key)?warn('The Dyke and Crossing lists share cassiterite and quartz. Only Dyke lists muscovite. Nearby quartz hand specimens cannot establish an overprint in either working.')+p(area('L45')+' '+surveys(r.key==='162237'?'162477':'162237')+' '+surveys('162348')):'')+
  g.filter(x=>x.epsg==='20256').map(x=>title(x.sample)+p(x.e+' E · '+x.n+' N in km')+table(g.filter(t=>t.group===x.group).map(t=>[({'20256':'AGD66','20356':'AGD84','28356':'GDA94'})[t.epsg]+' · '+t.epsg,t.metres+' m']))+p(esc(x.note))+
   p(page(x.page)+' · '+page(162))+
   p(related('grid','group',x.group).filter(t=>t.epsg==='20256'&&t.ref!==r.key).map(t=>surveys(t.ref)).join(' '))).join('')+
  p(csv('grid','All projected alternatives')+' · '+jump('groups/A-brine','New Hope')+' '+jump('growth/F2','Eastern Flagstone'))
 })
 const analysis=k=>jump('analyses/'+k,'#'+k)
 const group=k=>jump('groups/'+k,k.replace('-',' · '))
 if(tab==='growth')return browse(p('The crystal preserves the contact between the old and new quartz. Its mineral list loses that contact.'),'Observation',r=>r.key+' · '+r.host+' · '+r.first,'F2',r=>{
  const f=data('growth').filter(t=>t.key[0]===r.key[0]),i=f.indexOf(r)
  return title(r.host+' · '+r.key)+title(r.basis)+table([['Observation A',r.first],['Observation B',r.second]])+
   warn(r.limit)+p(esc(r.locator)+' · '+page(r.page))+
   p((i?jump('growth/'+f[i-1].key,'← Previous'):'')+' '+(f[i+1]?jump('growth/'+f[i+1].key,'Next →'):''))+
   (r.key[0]==='W'?p(group('A-brine')+' '+surveys('160581')):p(analysis('196')+' '+analysis('211')+' '+analysis('213')+' '+surveys('161061')+' '+area('L45')))
 })
 const asMean=v=>v===''?'—':v
 if(tab==='groups')return browse(p('New Hope · Wolf 12. In two boiling assemblages copper favours vapour and lead favours brine. Both occur on the same fracture within each pair.'),'Inferred correspondence',r=>r.key+' · appendix trail '+r.trail,'B-vapour',r=>{
  const other=r.key[0]+'-'+(r.phase==='brine'?'vapour':'brine')
  const rows=related('means','group',r.key)
  const paired=get('groups',other)
  const phaseChart=()=>svg('Mean ppm from readable appendix cells. Each element has a separate scale.',140,['Cu65','Pb208'].map((ch,i)=>{
    const x=[r,paired].map(g=>[g.phase,+get('means',g.key+'-'+ch).mean])
    return txt(12,19+i*66,ch+' · ppm')+x.map(([k,v],j)=>{const y=37+66*i+j*18,c=k==='brine'?mint:amber
     return txt(12,y+4,k,c)+line(78,y,78+167*v/Math.max(...x.map(t=>t[1])),y,c,6)+txt(255,y+4,v,c)
    }).join('')
   }).join(''))
  return title('Table 2 · '+r.key+' / appendix trail '+r.trail)+
    (paired?phaseChart()+p('Means from the appendix. Each element has its own scale. '+group(other)):warn('The thesis considers both a supercritical fluid and mixing. Neither interpretation explains everything.'))+
    table([['Table 2 / appendix',r.table_n+' / '+r.found+' analyses'],['Table salt',r.salinity+' wt% NaCl eq.'],['Appendix salt',vals(r.salt).join(', ')+' wt% NaCl eq.'],['Bubble loss',r.table_th+' / '+r.th+' °C']])+
    warn('Letter to number match inferred from phase, fill, temperature and salinity. '+(r.key[0]==='B'?'Only three B-like vapours are identifiable. The next column belongs to trail 1. No fourth value was inferred.':r.key[0]==='C'?'All three appendix values read 16.0. The arsenic mean also differs.':'Table 2 uses 395 °C. The appendix gives 400 °C.'))+
    p(vals(r.ids).map(analysis).join(' '))+title('Table 2 / appendix mean · ppm')+
    p('Unweighted means of available numbers. Table 2 flags sparse or filtered results in italics. A difference need not indicate a transcription error.')+
    table(rows.map(t=>[t.channel,t.printed+' / '+asMean(t.mean)+' (n = '+t.n+')']))+
    p(page(60)+' · '+page(62)+' · '+csv('means','Mean audit and contributing IDs'))+p(jump('growth/W3','Trapped together')+' '+go('grove/groups/125','Compare Yankee'))
 })
 if(tab==='analyses')return browse(p('LA-ICP-MS · Mole Granite, Australia. Pick an individual inclusion to see the reported units, corrections and source columns.'),'Analysis',r=>'#'+r.key+' · '+r.sample+' · '+r.phase+' · '+r.stage,'211',r=>
  title(r.mine+' · '+r.sample+' · '+r.key)+p(esc(r.stage)+(r.trail?' · trail '+r.trail:''))+
  (r.note?warn(r.note):'')+
  (r.sample==='EFlag 2'?warn('The author suspects changes after trapping. Trail numbers do not give growth order. The figure pairs trails 1 and 2 by approximate age.'): '')+
  table([['Fluid',r.phase],['Salt',r.salt+' wt% NaCl eq. · '+r.basis],['Bubble loss',r.th+' °C'],['Degree of fill',r.fill],['Boiling trail',r.boil||'unmarked'],['Cation / anion',r.balance],['File',r.file+' '+r.star],['Series',r.series],['Host correction',r.matrix],['Salt correction',r.salt_corr],['Standard',r.standard]])+
  p(page(r.page)+' · '+pdf('au',r.ids,'File key')+' · '+page(162)+' · '+page(163))+
  p((r.group?group(r.group)+' '+surveys('160581'):jump('growth/'+(r.sample==='EFlag 2'?'F3':'F9'),'Growth surfaces')+' '+surveys('161061')))+
  title('Source channel and concentration')+
  p('A dash can mean unmeasured or below detection. Preserve printed zeros. Fill is the liquid plus solids volume divided by vapour volume. Bubble loss can precede halite dissolution.')+
  table(related('cells','analysis',r.key).map(t=>[t.channel,t.source==='-'?'—':t.source+' '+t.unit+(t.unit==='wt%'?' · '+t.ppm+' ppm':'')]))+p(csv('cells','All readings')))
 const site=k=>jump('sites/'+k,k)
 const on=()=>p(link(u.aggregate,'Ontario aggregates')+' · '+link(u.road,'Transport register')+' · '+link(u['ol.html'],'Contains information licensed under the Open Government Licence – Ontario.'))
 const outline=(r,label)=>{
  const path=(s,c)=>s?'<path fill-rule="evenodd" d="'+s+'" fill="'+c+'" fill-opacity=".16" stroke="'+c+'" stroke-width="1.5"/>':''
  return svg(label,231,path(r.shape,mint)+path(r.other,amber)+(r.dot?dot(...r.dot.split(','),blue,4):'')+
   (r.alternate?dot(...r.alternate.split(','),amber,4):'')+line(15,218,115,218,muted)+txt(126,222,r.m100+' m')+txt(312,22,'N'))+p(esc(label))
 }
 const plan=(r,label)=>outline(get('plans',r.key),label)
 const info=t=>title(t.key+' · '+t.status)+table([['Layer / feature',t.layer+' / '+t.fid],['OGF / REST ID',t.ogf+' / '+t.oid],['Operation',t.kind],['Accuracy',t.accuracy],['Source water class',t.water],['Licensed ha',t.hectares],['Components',t.parts]])+
  p(link(u[t.layer==='23'?'parts.zip':t.layer==='17'?'active.zip':'inactive.zip'],'Source geodatabase')+' · '+link(u['l'+t.layer+'.json'],'Service layer'))
 const point=t=>title(t.key+' · '+(t.inside==='1'?'Inside':'Outside'))+
   table([['Township',t.town],['Point / outline',t.fid+' / '+t.poly_fid],['Permit',t.permit],['Outline permit',t.poly_permit],['Inventory',t.inventory],['Type on point',t.kind],['Type on outline',t.poly_kind],['Edge distance',t.edge+' m'],['Location',pos(t)]])+
   (t.valid==='0'?warn('Invalid source outline. Geometry repaired for the spatial test. The source point is unchanged.'):'')+
   (t.same_kind==='0'?warn('Operation types disagree. Both readings remain in the record.'):'')
 if(tab==='sites')return browse(p('8,575 Ontario records on the globe. The register also keeps 103 applications and one offshore permit for review. Boundaries describe approvals. Extraction and commodity require separate evidence.'),'Pit, quarry or permit',r=>r.key+' · '+r.name+' · '+r.status,'MTO-59',r=>{
   const m=r.source==='MTO',partial=+r.partial>0
   return title(r.name)+plan(r,r.key==='MTO-59'?'Mint permit outline. Blue point P678 is inside. Amber P61 is outside. Both carry the same permit number.':
     m?'Blue survey point in the mint permit outline.':'Mint authority outline. Blue reference on the largest component.'+(partial?' Amber marks partial surrenders.':''))+
    table([['Register',r.key],['Status',r.status],['Kind',r.kind],['Authority',r.authority],['Reference',pos(r)],['Chosen',m?r.feature:r.feature+' · part '+r.part],['Provincial test',r.inside==='1'?'Inside Ontario':'Outside digital boundary']])+
    where(r)+(r.screen!=='Canada'?warn('Coarse land test · '+r.screen+'. '+(r.site?'The provincial boundary contains the marker.':'Held for review.')):'')+
    p(related('common',m?'mto':'oag',r.key).map(t=>jump('common/'+t.key,'Compare '+(m?t.oag:t.mto))).join(' '))+
    (partial?p(jump('partial/'+r.key,'Inspect surrendered portions')):'')+
    (m?related('roads','site',r.key).map(point).join('')+p(link(u['transport.zip'],'MTO geodatabase')+' · '+csv('roads','Point checks')):
      related('features','site',r.key).filter(t=>t.layer!=='23').map(info).join('')+p(csv('features','Feature rows')+' · '+csv('blocks','Component areas')+' · '+link(u['pr2.json'],'Provincial test'))) +on()
 })
 if(tab==='common')return browse(p('108 pairs share measurable ground. In 20 pairs each point is inside the other outline. Check permit history before treating any two records as one operation.'),'Two registers',r=>r.mto+' · '+r.oag+' · '+get('sites',r.oag).status,'MTO-282-OAG-606701',r=>{
  const a=get('sites',r.mto),b=get('sites',r.oag)
  return title(a.name)+title(b.name+' · '+b.status)+outline(r,'Mint transport outline and blue transport point. Amber aggregate authority.')+
   table([['Shared area',r.m2+' m²'],['Share of transport',r.mto_pct+'%'],['Share of authority',r.oag_pct+'%'],['Transport point in authority',+r.in_oag?'Yes':'No'],['Authority point in transport',+r.in_mto?'Yes':'No']])+
   p(site(r.mto)+' '+site(r.oag))+warn('These are projected areas. Neither coincidence nor a change in legal status establishes a common quarry or an active face.')+on()
 })
 if(tab==='partial')return browse(p('80 partial surrenders refer to 69 authority IDs. Three have no matching parent here. They supply no extra mine points.'),'Authority number',r=>r.key+' · '+(r.parent==='1'?'Parent present':'Parent missing'),'OAG-20578',r=>
   title(r.key)+plan(r,r.parent==='1'?'Mint is the main outline. Amber is the surrendered portion. Blue is the main reference.':'Only the amber surrendered portion is available.')+
   (r.parent==='1'?p(site(r.key)+' · '+esc(get('plans',r.key).overlap)+' m² shared'):warn('No full outline with this ID in either parent file.'))+
   related('features','site',r.key).filter(t=>t.layer==='23').map(info).join('')+p(csv('features','Original identifiers'))+on())
}
