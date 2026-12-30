// SGU · a survey feature, a field visit, a mine group and a fluid pool have distinct scopes.
function bergView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['growth']
 const u=bergData.links,cache={}
 function data(k){
  const [fields,values]=bergData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={growth:'Sörskog',contrast:'Långban',samples:'Specimens',episodes:'Vein sequence',archive:'Mine history',strip:'Stripa plan',fluids:'Leachates',mix:'Mixing test',calcite:'Calcite',field:'Dalarna',border:'Boundaries',regions:'Map checks',nasa:'Nasafjäll',record:'Survey files',windows:'54 patterns'}
 const jump=(k,l,on=false)=>go('berg/'+k,l,on)
 const csv=(k,l)=>link(repo+'Berg-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('record/'+id,id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const each=k=>data(k).map((t,i)=>({...t,id:String(i+1)}))
 const fact=id=>u.api+'mineralresurser/items/mineralresurser.'+id+'?f=json'
 const ref=t=>p(file(t.site||t.id_code)+' · '+(t.site?globe(t.site):'Held from map'))
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='record'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="bergPanel"><h3>Sweden · Ore & later veins</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search 24,262 features and 9 additional working records<input type="search" id="bgFilter" placeholder="Name, field, municipality or ID"></label><p id="bgHits" aria-live="polite">Showing the selected file and 99 others</p>':'')+
   '<div class="irSelect">'+pick('bgPick',label,options(list),current[key])+'</div><div id="bgRead"></div>'+p('SGU & SCB · '+link(repo+'Berg.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('bgPick')
  const paint=()=>{$('bgRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/berg/'+tab+'/'+sel.value,'Direct link'))}
  sel.onchange=paint
  if(filter)$('bgFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.alternative,t.second,t.field,t.municipality,t.key,t.obs].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('bgHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 if(tab==='growth')return show(p('Six openings, four survey points. Where can we actually show that pegmatite came later?'),'Field account',data('growth'),'number',t=>t.name+' · '+t.decision,'1',t=>{
  const pts=data('growth').map(v=>{
   const r=data('recheck').find(w=>'SWR-'+w.id_code===v.site)
   const x=40+3*(r.east-522190),y=37+3*(6742095-r.north)
   return '<g transform="translate('+x+' '+y+')"><circle r="15" fill="'+(v.decision==='Order open'?'#ffca83':'#69e9d5')+'" stroke="'+(v===t?'white':'none')+'" stroke-width="3"/><text y="5" fill="#071522" text-anchor="middle" font-weight="bold">'+v.number+'</text></g>'
  }).join('')
  return '<svg class="bgPlan" viewBox="0 0 310 240" role="img" aria-label="North up. Sites 1 and 3 show later cutting. At 2 and 4 the order is open.">'+pts+
   '<path d="M24 201v6h75v-6 M286 36v44 M280 46l6 -10 6 10" stroke="currentColor" stroke-width="2" fill="none"/><g fill="currentColor"><text x="46" y="193">25 m</text><text x="280" y="26">N</text></g></svg>'+
   p('Field positions · <b class="bgCut">1 & 3 show later pegmatite</b> · <b class="bgOpen">2 & 4 leave the order open</b>. White ring marks the selected account.')+
   title(t.decision)+p(esc(t.texture))+warn(t.caution)+table([['Openings',t.openings],['SGU to report',t.gap_m+' m']])+ref(t)+p(link(t.locator,'RM 139 · '+t.no+' · ASG09098'))+
   title('How much iron ore?')+data('periods').map(v=>p(esc(v.period+' · '+Number(v.iron_ore_t).toLocaleString('en-US')+' t')+' · '+link(v.url,v.scope))).join('')+
   warn('The earlier area inventory shares point 2’s SGU grid position. The group total covers all six openings. Do not add the two values or assign them to point 2.')+
   p(csv('growth','Field notes')+' · '+csv('neighbours','Area comparisons')+' · '+jump('windows','Any of the 54 nearby?'))
 })
 const sourcePaper=()=>p(pdf('lanc',3,'Table 1 · p. 49')+' · '+pdf('lanc',5,'Method · p. 51')+' · '+link('https://doi.org/'+data('langban')[0].doi,'Jonsson & Broman 2002'))
 if(tab==='contrast')return show(p('Two sarkinites from Japan–Hindenburg at Långban, Sweden. Same listed companions, barite and calcite. Do the trapped fluids look alike?'),'Compare measured ranges',data('contrast'),'parameter',t=>t.parameter==='tm'?'Final ice melting · Tm':'Homogenization · Th','tm',t=>{
  const ice=t.parameter==='tm',lo=ice?-13:79,hi=ice?1:129,x=v=>20+270*(Number(v)-lo)/(hi-lo)
  function line(name,a,b,y,color){
   const dx=270*Number(t.reported_precision)/(hi-lo)
   return '<g fill="currentColor" transform="translate(0 '+y+')"><text x="18" y="0">'+esc(name)+'</text><text text-anchor="end" x="292" y="0">'+esc(a)+' to '+esc(b)+' °C</text>'+
    '<path d="M20 21H290" stroke="#334d61" stroke-width="2"/><path d="M'+(x(a)-dx)+' 21H'+(x(b)+dx)+'" stroke="white" stroke-width="7"/>'+
    '<path d="M'+x(a)+' 21H'+x(b)+'" stroke="'+color+'" stroke-width="11"/></g>'
  }
  const label=ice?t.gap+' °C gap':t.overlap+' °C overlap'
  return title(label)+'<svg class="bgPlan" role="img" aria-label="'+label+'" viewBox="0 0 310 157">'+
   line(t.left,t.left_min,t.left_max,28,'#69e9d5')+line(t.right,t.right_min,t.right_max,95,'#ffca83')+
   '<g fill="currentColor"><text x="17" y="146">'+lo+' °C</text><text x="292" text-anchor="end" y="146">'+hi+' °C</text></g></svg>'+
   p('White ends extend each range by ±'+esc(t.reported_precision)+' °C, the stated precision.'+(ice?' A '+esc(t.gap_after_expansion)+' °C gap remains.':' Both spans include 90 to 110 °C.'))+
   p(ice?jump('contrast/th','Now compare homogenization'):jump('contrast/tm','Now compare ice melting'))+
   warn('The authors depict two sarkinite episodes. Neither specimen is dated to one of them. An oriented section across a growth boundary could test the order.')+
   p(jump('samples/L21',t.left)+' · '+jump('samples/L22',t.right)+' · '+jump('episodes','Growth diagram')+' · '+csv('contrast','Calculations'))+sourcePaper()
 })
 if(tab==='samples')return show(p('Långban · 19 sample rows, 25 host entries. A span can cover many inclusions. The two temperatures need not come from the same cavity.'),'Sample and host',data('langban'),'key',t=>t.sample+' · '+t.host,'L21',t=>{
  const temp=(a,b)=>a?a+(b?' to '+b:'')+' °C':'No numeric entry'
  const check=data('containment').find(v=>v.key===t.key)
  const band=check?.contained_in?data('bands')[Number(check.contained_in)-1]:null
  const site=data('workings').findIndex(v=>v.place===t.location.replace('?',''))
  return title(t.sample+' · '+t.host)+table([['Table 1 row',t.row],['Working',t.location||'Unspecified'],['Fissure host',t.rock],['Associated',t.associated],['Th',temp(t.th_first_c,t.th_second_c)],['Tm',temp(t.tm_first_c,t.tm_second_c)]])+
   (t.note?warn(t.note):'')+(site>=0?p(jump('archive/'+(site+1),'Check this working')):'')+
   (band?p('The Tm span falls inside the '+esc(band.tm_min)+' to '+esc(band.tm_max)+' °C group. The authors give '+esc(band.salt_min)+'–'+esc(band.salt_max)+' '+esc(band.unit)+' for that group. This is a range comparison only.'):check?warn(check.caution):'')+
   p(pdf('lanc',12,'Host summaries · p. 58')+' · '+csv('bands','Salinity groups')+' · '+csv('containment','Interval checks'))+
   p(jump('contrast','Compare the two sarkinites')+' · '+csv('langban','25 readings'))+sourcePaper()
 })
 if(tab==='episodes')return show(p('Långban · The authors combined sections, hand specimens and earlier work into a proposed sequence for fissure minerals.'),'Evidence',each('episodes'),'id',t=>t.theme,'1',t=>
  title(t.theme)+p(esc(t.observation))+warn(t.limit)+p(pdf('lanc',t.pdf,t.locator)+' · '+csv('episodes','Interpretations'))+p(jump('contrast','Compare sarkinite')+' · '+jump('samples','Read specimen entries')))
 if(tab==='archive')return show(p('Långban · working names inside a Swedish mine. The sampling table gives no exact underground coordinates.'),'Archive entry',each('workings'),'id',t=>t.place,'1',t=>
  title(t.place)+p(esc(t.note))+warn(t.scope)+p(pdf(t.file,t.pdf,t.locator))+
  (t.place==='Collegii'?p(file('SWR-ORED09467')+' · '+globe('SWR-ORED09467')):'')+
  p(data('langban').filter(r=>r.location.replace('?','')===t.place).map(r=>jump('samples/'+r.key,r.sample+' · '+r.host)).join(' '))+
  p(pdf('lp',3,'Surface plan')+' · '+link(u['lpl.html'],'SGU map volumes'))+
  title('How much came out?')+data('output').map(r=>p(link(r.url,r.scope)+'<br>'+esc(r.material+' · '+r.period+' · '+Number(r.tonnes).toLocaleString('en-US')+' t'))).join('')+
  warn('The SGU ore areas include different workings and periods. Do not combine their figures with the mine history or assign tonnage to specimen sites.')+
  p(csv('workings','Archive notes')+' · '+csv('output','Production sources')))
 if(tab==='strip')return show(p('31 Swedish survey features cite the same mine plan. Six names have been checked against the numbered key. Choose a feature to see which ones.'),'Plan citation',data('strip'),'id_code',t=>t.name+' · '+t.id_code,'ORED28232',t=>{
  const entry=data('legend').find(v=>v.id_code===t.id_code)
  return title(t.name)+ref(t)+table([['Activity',t.state],['Reference',t.reference],['Citation position',t.step],['SWEREF 99 TM',t.east+' E · '+t.north+' N']])+
   (entry?p('Key '+entry.number+' · '+esc(entry.name)+' · '+esc(entry.note)+'.'):warn('The shared citation alone cannot identify a particular shaft on the plan.'))+
   p(pdf('map',1,'Title · 1907')+' · '+pdf('map',3,'Numbered key')+' · '+pdf('map',4,'Surface plan')+' · large scan')+
   p(data('legend').map(v=>jump('strip/'+v.id_code,v.number+' '+v.name)).join(' '))+warn('Map labels do not locate the later granite cores.')+p(csv('strip','31 citations')+' · '+jump('fluids','What the leachates show'))
 })
 if(tab==='fluids')return show(p('At Stripa, did trapped salts contribute to deep groundwater? The experiment used crushed granite. It cannot identify the contents of one cavity.'),'Br/Cl by mass',each('fluids'),'id',t=>t.medium,'1',t=>
  title(t.medium)+table([['Br/Cl',t.br_cl_mass+(t.reported_plus_minus?' ± '+t.reported_plus_minus:'')],['Count',t.n],['Basis',t.count_basis]])+p(esc(t.method))+
  p(esc(t.locator)+' · '+link('https://doi.org/'+t.doi,'Nordstrom et al. 1989')+' · '+link(t.mirror,'Article copy'))+
  warn('The 1996 review repeats the two means. Sulphate isotopes and similar ratios in other formation waters leave an external source possible.')+
  p(pdf('ie',13,'Review · values')+' · '+pdf('ie',14,'Competing evidence')+' · '+csv('fluids','Ratios'))+
  p(jump('mix','Test a mixture')+' · '+jump('calcite','Compare calcite inclusions')))
 if(tab==='mix')return show(p('Could a mixture of seawater and granite leachate give the groundwater Br/Cl? A conservative mixture must land between its two sources.'),'Mixing assumptions',each('mixtures'),'id',t=>t.case,'1',t=>{
  const x=v=>22+264*(v-0.003)/0.009,f=+t.chloride_fraction
  const plot='<svg class="bgPlan" viewBox="0 0 310 123" role="img" aria-label="Feasible chloride mixtures in green. Groundwater marked by a white diamond.">'+
   '<path d="M22 57H286" stroke="#325069" stroke-width="9"/><path d="M'+x(t.seawater)+' 57H'+x(t.leachate)+'" stroke="#69e9d5" stroke-width="9"/>'+
   '<path d="M'+x(t.groundwater)+' 46l8 11 -8 11 -8 -11Z" fill="white" stroke="#061627" stroke-width="2"/><g fill="currentColor">'+
   '<text x="19" y="30">Sea</text><text x="'+x(t.leachate)+'" y="30" text-anchor="end">Leachate</text><text x="'+x(t.groundwater)+'" y="95" text-anchor="end">◆ Groundwater</text></g></svg>'
  return plot+title(+t.feasible?'Inside the mixing range':'Outside the mixing range')+
   table([['Seawater',t.seawater],['Leachate',t.leachate],['Groundwater',t.groundwater],['Required chloride from leachate',(100*f).toFixed(2)+'%']])+
   p('Subtract seawater Br/Cl from both other ratios, then divide the groundwater difference by the leachate difference.')+
   warn('This is a sensitivity test. The reported ± values are used as offsets. A feasible chloride share gives neither a water fraction nor proof of leakage.')+
   p(jump('fluids','Measurements & limits')+' · '+csv('mixtures','Four calculations'))
 })
 if(tab==='calcite')return show(p('The Stripa synthesis distinguishes at least three calcite stages. Its freezing results span inclusions whose individual stages remain unresolved.'),'Observation',each('calcite'),'id',t=>t.event,'4',t=>
  title(t.event)+p(esc(t.evidence))+warn(t.caution)+p(pdf('st',t.pdf,'Gnirk 1993 · p. '+(t.pdf-6))+' · '+csv('calcite','Observations'))+p(jump('fluids','Separate granite experiment')))
 const account=t=>title(t.name)+p(esc(t.note))+
  table([['Record',t.site||'Held from map'],['Working',t.status],['Material',t.material],['Index entry',t.type_first_line],['Observation',t.obs+' · '+t.no],['SWEREF 99 TM',t.east+' E · '+t.north+' N'],['Index keys',t.obs_key+' / '+t.name_keys]])+
  p(link(t.url,'RM 139 · part '+t.part+' · p. '+t.printed)+' · '+pdf('dal3',t.obs_key.split('.')[0],'Observation index')+' · '+pdf('dal3',t.name_keys.split('.')[0],'Name index'))+
  (t.site?p(globe(t.site)):'')
 if(tab==='field')return show(p('22 Dalarna index entries passed the distance and text screen. Nine support additional working records. Read the description before relying on the index.'),'Field review',data('field'),'no',t=>t.no+' · '+t.name,'3658',t=>account(t)+p(csv('field','Decisions')+' · '+csv('index','Index lines')+' · '+csv('alphabet','Name lines')))
 if(tab==='border')return show(p('24 working positions fall outside the reported municipality. Eight are close enough for the stated precision. The field report supports nine more positions. Seven remain off the globe.'),'Municipality check',data('border'),'id_code',t=>t.name+' · '+t.id_code,'ORED08675',t=>{
  const v=data('recheck').find(r=>r.id_code===t.id_code)
  return title(+t.held?'Location held':+t.body_support?'Field position corroborated':'Within stated precision')+
   table([['SGU',t.label],['SCB map',t.containing+' · '+t.regso],['Outside reported area',t.metres+' m'],['Precision class','< '+t.precision+' m']])+
   (v?p(link(v.url,v.field+' · '+v.obs)+' · '+esc(v.gap_m)+' m from survey position')+warn(v.note):'')+
   p(file(+t.held?t.id_code:'SWR-'+t.id_code)+' · '+csv('border','All 24 checks')+' · '+csv('recheck','Field matches'))
 })
 if(tab==='regions')return show(p('532 points disagree with the generalized world map. Each falls in a Swedish statistical area matching its stated municipality. Six plot in Norway on the world layer. The other 526 miss all interiors.'),'Map check',data('regions'),'site',t=>t.name+' · '+t.site,'SWR-OREC02929',t=>
  title(t.name)+table([['World layer',t.point_code||t.reason],['SGU',t.municipality],['SCB',t.regso+' · '+t.containing],['Region edge',t.edge_m+' m'],['Precision','< '+t.precision+' m']])+
  warn(+t.beyond_class?'The nearest edge of this statistical area is farther away than the precision class. This is not a distance to the national border.':'The precision class reaches a statistical area edge. The reported point remains unchanged.')+ref(t)+
  (t.neighbour?p('Closest mapped NGU working · '+go('ngu/record/'+t.neighbour,t.neighbour_name)+' · '+esc(t.separation_m)+' m. Proximity alone cannot establish identity.'):'')+
  (t.site==='SWR-OREC02929'?p(jump('nasa','Which side produced the silver?')):'')+
  p(csv('regions','532 checks')+' · '+jump('regions/SWR-ORED09966','Övergransgruvan')+' · '+jump('regions/SWR-ORED19052','Koxut 13')))
 if(tab==='nasa')return show(p('Nasafjäll and Nasafjell · 1,648.86 m apart. Both accounts put the producing mine in Sweden. NGU describes only minor prospecting on the Norwegian side.'),'Production account',each('nasa'),'id',t=>t.survey,'1',t=>
  title(t.survey)+table([['Mining',t.period],['Ore, t',t.ore_t],['Lead, t',t.lead_t],['Silver',t.silver_original]])+
  p(link(t.url,t.locator)+' · '+jump('nasa/'+(t.id==='1'?'2':'1'),'Compare the other account'))+
  warn('One tonne of silver in both histories. Lead differs by 220 t and the dates disagree. Do not average, add or transfer these numbers to Norway.')+
  p('The Swedish account describes coarse quartz in open spaces and sulphides in fractures in the quartz. Boulangerite occurs along younger slip surfaces. This does not order every sulphide.')+
  p(pdf('np',25,'Vein textures · p. 25')+' · '+csv('nasa','Both histories'))+
  p(file('SWR-OREC02929')+' · '+go('ngu/record/NGM-2715','NGM-2715')+' · '+jump('regions','Compare map units')))
 if(tab==='windows')return show(p('All 2,851 memberships in 54 original patterns are more than 54 km from the new Swedish points. These data cannot resolve a local overprint in that set.'),'Pattern',data('windows'),'candidate',t=>t.candidate+' · '+t.mineral+' · '+t.region,'L07',t=>
  title(t.region+' · '+t.mineral)+table([['Memberships',t.members],['Within 5 km',t.within5000],['Comparisons',t.trials],['Closest list',t.name],['Nearest distance',t.nearest_m+' m']])+
  p(t.ids.split(' ').map(file).join(' '))+p(csv('windows','54 patterns')+' · '+csv('pairs','159 pairs')+' · '+csv('nearest','All distances'))+p(jump('growth','Separate field example')))
 const books=new Map(data('books').map(t=>[t.r_ref_id,t]))
 function citations(t){
  const split=s=>s.split(';').map(v=>v.trim()).filter(Boolean)
  const labels=split(t.ref_label)
  return split(t.ref_raw).map((token,i)=>{
   const id=token.split(/\s/)[0],b=books.get(id),label=labels[i]
   const stamp=esc((i+1)+' · '+token+' · '+label)
   if(!b||token===label||(b.r_id+token.slice(id.length)).trim()!==label)return p(stamp+' · unresolved')
   const name=[b.r_author,b.r_year,b.r_title,b.r_publ].filter(Boolean).join(' · ')
   return p(stamp+'<br>'+(/^https?:\/\//i.test(b.url)?link(b.url,name):esc(name)))
  }).join('')||p('No citation tokens in this record.')
 }
 const rows=data('records').concat(data('field').filter(t=>t.site)).map(t=>({...t,key:t.site||t.id_code}))
 return show(p('16,130 mapped SGU features, 8,132 withheld. The additional nine records come from RM 139. Search includes withheld entries.'),'Survey feature',rows,'key',t=>t.name+' · '+t.key,'SWR-ORED28232',t=>{
  if(!t.id_code)return account(t)
  const match=(k,h='id_code')=>data(k).find(v=>v[h]===t[h])
  const growth=t.site&&match('growth','site')
  return title(t.name)+(t.site?p(globe(t.site)+' · '+esc(t.status)):warn(t.reason))+
   (t.site&&match('regions','site')?p(jump('regions/'+t.site,'World map discrepancy')):'')+
   (t.site==='SWR-OREC02929'?p(jump('nasa','Compare production accounts')):'')+
   (match('border')?p(jump('border/'+t.id_code,'Municipality discrepancy')):'')+
   (growth?p(jump('growth/'+growth.number,'See the contact evidence')):'')+
   (t.id_code==='ORED09467'?p(jump('archive/4','Check the Collegii sample label')):'')+
   (match('strip')?p(jump('strip/'+t.id_code,'Compare the mine plan')):'')+
   table([['Other names',[t.alternative,t.second].filter(Boolean).join(' · ')],['Field',t.field],['Municipality',t.municipality],['County',t.county],['SWEREF 99 TM',t.east+' E · '+t.north+' N'],['Precision',t.precision?'< '+t.precision+' m':''],['Activity',t.economic],['Symbol',t.symbol+' · '+t.caption],['Main',t.main],['Other',t.other],['Host',t.host],['Occurrence',t.occurrence],['Ore minerals',t.ore],['Other minerals',t.minerals],['Alteration',t.alteration],['Start',t.begin],['End',t.end],['Revised',t.revision]])+
   warn('Recorded associations do not establish extraction, timing or current operation.')+
   p(link(fact(t.id_code),t.id_code+' · SGU feature')+' · '+csv('records','Screened features'))+
   title('References in survey order')+citations(t)+p(csv('references','Token pairs')+' · '+csv('books','Bibliography'))
 })
}
