// The disc preserves two different numbering systems. Only match IDs within a series.
const discLayer=(()=>{
 const all=new Map(),country=new Map(),n6=new Map(),pacific=new Map(),districts=new Map()
 const tests={'':'All archive references',dVOall:'USGS · deposits & projects',dVOd:'Africa · deposit locations',dVOx:'Africa · exploration projects',dVOp:'Africa · Production label',dVOe:'Africa and region · Table 2',dVOc:'Asia Pacific · deposits',dNIwet:'Wetar · mine review',dNIhole:'Wetar · drill collars',dNIid:'Indonesia · permit areas',dNIlead:'Indonesia · footprint leads',dNIhalf:'Indonesia · ≥50% shared leads',dNIquarry:'Indonesia · quarry permits',dNIic:'ICMM · facilities',dNIpit:'ICMM · includes mining',dNIplant:'ICMM · processing only',dNIaway:'ICMM · mining beyond 1 km',dNImove:'ICMM · shifted over 1 km',dNIplus:'ICMM · absent in July',dNIgs:'South Georgia · quarry evidence',dNIage:'Chile · dated samples',dNIsa:'Saudi Arabia · inventory',dNIwork:'Saudi Arabia · mine or quarry label',dNIz:'Zimbabwe · gold survey',dNInew:'Zimbabwe · no core within 1 km',dNIall:'GeoNames · mines and quarries',dNIoutside:'GeoNames · beyond 1 km',dNIq:'GeoNames · quarries',dNIab:'GeoNames · abandoned',dNIore:'GeoNames · named commodity',dNIu:'Uganda · occurrence symbols',dNIw:'Uganda · wolfram',dNIk:'South Sudan · field stations',dKIall:'Global · gemstone references',dKIprod:'Global · reported gem production',dKIout:'Global · production beyond 1 km',dKIruby:'Global · ruby',dKIsapp:'Global · sapphire',dKIemer:'Global · emerald',dKIplace:'Madagascar · Kianjavato locality',dLBzone:'Lebanon · quarry locality zones',dLBcave:'Lebanon · Qadisha Cave',dISmap:'Afghanistan · coal survey marks',dISadit:'Afghanistan · coal adits',dISgaz:'Afghanistan · mine & quarry names',dISgem:'Afghanistan · Kamar Safid area',dAYfield:'Afghanistan · GPS observations',dTGindex:'Myanmar · historical index',dTGwork:'Myanmar · activity leads',dTGadit:'Myanmar · Tagu adits',dTGhot:'Myanmar · historical springs',dKHmine:'Cambodia · Okvau mine symbol',dKHarea:'Cambodia · concession references',dKHrock:'Cambodia · deposit register',dTHsurvey:'Thailand · basalt survey',dTHplan:'Thailand · kaolin applications',dTHmap:'Thailand · outlines',dTHmine:'Thailand · industrial mine',dTHquarry:'Thailand · quarry',dTHgoods:'Thailand · resource tags',dTHedge:'Thailand · crosses provinces',dTJcentre:'Tajikistan · project centres',dTJmap:'Tajikistan · OSM outlines',dTJmine:'Tajikistan · industrial mine',dTJquarry:'Tajikistan · quarry',dTJedit:'Tajikistan · edits and additions',dPHall:'Philippines · all references',dPHmet:'Philippines · metallic survey',dPHop:'Philippines · operating label',dPHpast:'Philippines · stopped label',dPHvii:'Philippines · quarry localities',dPHout:'Philippines · listed production',dPHrights:'Philippines · Caraga rights 2015',dPHname:'Philippines · three projects',dZAland:'South Africa · farm portions',dZAold:'South Africa · recovered keys',dBRtitle:'Brazil · distant, inside title',dBRopen:'Brazil · outside both tests',dBRall:'Brazil · GPS exposure stations',dBRgap:'Brazil · beyond 1 km',dBRreview:'Brazil · reviewed descriptions',dBRsheet:'Brazil · Sobradinho sheet',dUYwork:'Uruguay · documented workings',dUYall:'Uruguay · all mapped survey cards',dUYgeo:'Uruguay & Brazil · geode studies',dFE:'North Pacific · 1997 survey',dFEL:'North Pacific · lodes',dFEP:'North Pacific · placers',dFEGap:'Districts without a core point',dFEShaft:'Valdez Creek · shafts',dFERos:'Russia · proposed parcels',dFERosGap:'Russia · parcels without a core point',dN6:'2017 · Norilsk map symbols',dProd:'MAS · producer labels',dPlant:'MAS · plant in later export',dLost:'MAS · producer ID absent later',dPit:'MAS · pit or main entrance',dMas:'MAS/MILS · all mapped',dMr:'MRDS · site records',dMany:'MRDS · several later IDs',dFar:'ID link over 10 km',dReport:'2005 · deposit tables',dW:'Tungsten records'}
 function unpack([keys,...a]){
  return a.map(values=>{
   const t={}
   keys.forEach((k,i)=>t[k]=values[i])
   return t
  })
 }
 function add(rows){
  all.clear();country.clear();n6.clear();pacific.clear();districts.clear()
  if(typeof suyocData!=='undefined')suyocLayer.add(pacific,rows)
  if(typeof jilauData!=='undefined')jilauLayer.add(pacific,rows)
  if(typeof vohyData!=='undefined')vohyLayer.add(pacific,rows)
  if(typeof nileData!=='undefined')nileLayer.add(pacific,rows)
  if(typeof kianData!=='undefined')kianLayer.add(pacific,rows)
  if(typeof qadishaData!=='undefined')qadishaLayer.add(pacific,rows)
  if(typeof ishData!=='undefined')ishLayer.add(pacific,rows)
  if(typeof aynakData!=='undefined')aynakLayer.add(pacific,rows)
  if(typeof taguData!=='undefined')taguLayer.add(pacific,rows)
  if(typeof mekongData!=='undefined')mekongLayer.add(pacific,rows)
  if(typeof ranongData!=='undefined')ranongLayer.add(pacific,rows)
  if(typeof lampangData!=='undefined')lampangLayer.add(pacific,rows)
  if(typeof bellevueData!=='undefined')bellevueLayer.add(pacific,rows)
  if(typeof facesData!=='undefined')facesLayer.add(pacific,rows)
  if(typeof artigasData!=='undefined')artigasLayer.add(pacific,rows)
  if(typeof koryakData!=='undefined')koryakLayer.add(pacific,rows)
  if(typeof creeksData!=='undefined')creekLayer.add(pacific,rows)
  if(typeof farData!=='undefined'){
   for(const v of farData.districts)districts.set(v.key,v)
   for(const r of farData.survey)if(!r.hold){
    pacific.set(r.key,r)
    rows.push([+r.lon,+r.lat,r.name,({RU:'Russian Federation',CA:'Canada',US:'United States'})[r.code],
     [r.major,r.minor].filter(Boolean).join(', '),'','1997 USGS · '+(r.series==='L'?'lode':'placer district')+' · '+r.model,r.key])
   }
  }
  if(typeof taimyrData!=='undefined')for(const t of taimyrData.symbols){
   n6.set(t.key,{...t,code:'RU'})
   rows.push([+t.lon,+t.lat,t.label,'Russian Federation','Nickel, copper, platinum-group elements','','2017 USGS · '+t.kind+' symbol',t.key])
  }
  for(const t of discData.countries)country.set(t.code,t)
  for(const t of unpack(discData.points)){
   t.group=t.key.startsWith('DM-')?'MAS':t.key.startsWith('DR0-')?'MRDS':'Report'
   t.series=t.group==='Report'?'USGS 2005 · table '+(+t.key.split('-')[1]<138?'2A':'2B'):t.group==='MAS'?'MAS/MILS 2000':'MRDS 2000'
   t.links=[]
   t.producer=t.group==='MAS'&&t.status.includes('PRODUCER')
   all.set(t.key,t)
   if(t.hold)continue
   rows.push([+t.lon,+t.lat,t.name,country.get(t.code).name,t.commod||'Unspecified','',t.series+' · '+(t.model||(t.group==='MAS'?t.status:'Site reference')),t.key])
  }
  for(const v of unpack(discData.links))all.get(v.key).links.push(v)
 }
 function passes(k,v){
  if(/^VOH-/.test(k)||v?.startsWith('dVO'))return typeof vohyData!=='undefined'&&vohyLayer.passes(pacific.get(k),v)
  if(/^NIL-/.test(k)||v?.startsWith('dNI'))return typeof nileData!=='undefined'&&nileLayer.passes(pacific.get(k),v)
  if(/^KIG-/.test(k)||v?.startsWith('dKI'))return typeof kianData!=='undefined'&&kianLayer.passes(pacific.get(k),v)
  if(/^QDZ-/.test(k)||v?.startsWith('dLB'))return typeof qadishaData!=='undefined'&&qadishaLayer.passes(pacific.get(k),v)
  if(/^ISH-/.test(k)||v?.startsWith('dIS'))return typeof ishData!=='undefined'&&ishLayer.passes(pacific.get(k),v)
  if(/^AYF-/.test(k)||v==='dAYfield')return typeof aynakData!=='undefined'&&aynakLayer.passes(pacific.get(k),v)
  if(/^TG[AB]-/.test(k)||v?.startsWith('dTG'))return /^TG[AB]-/.test(k)&&typeof taguData!=='undefined'&&taguLayer.passes(pacific.get(k),v)
  if(/^KH[CDM]-/.test(k)||v?.startsWith('dKH'))return typeof mekongData!=='undefined'&&mekongLayer.passes(pacific.get(k),v)
  if(/^RAN-/.test(k)||v==='dTHplan'||v==='dTHsurvey')return typeof ranongData!=='undefined'&&ranongLayer.passes(pacific.get(k),v)
  if(/^LPT-/.test(k)||v?.startsWith('dTH'))return typeof lampangData!=='undefined'&&lampangLayer.passes(pacific.get(k),v)
  if(/^TJ[AO]-/.test(k)||v?.startsWith('dTJ'))return typeof jilauData!=='undefined'&&jilauLayer.passes(pacific.get(k),v)
  if(/^PH[SBXH]-/.test(k)||v?.startsWith('dPH'))return typeof suyocData!=='undefined'&&suyocLayer.passes(pacific.get(k),v)
  if(k.startsWith('BVP-')||v?.startsWith('dZA'))return typeof bellevueData!=='undefined'&&bellevueLayer.passes(pacific.get(k),v)
  if(k.startsWith('AFB-')||v?.startsWith('dBR'))return typeof facesData!=='undefined'&&facesLayer.passes(k,v)
  if(/^(UY|BRG|LC)-/.test(k)||v?.startsWith('dUY'))return typeof artigasData!=='undefined'&&artigasLayer.passes(pacific.get(k),v)
  if(k.startsWith('RN-')||v==='dFERos'||v==='dFERosGap')return k.startsWith('RN-')&&(v==='dFERos'||v==='dFERosGap'&&pacific.get(k).records==='0')
  if(k.startsWith('TAM-')||v==='dFEShaft')return k.startsWith('TAM-')&&v==='dFEShaft'
  if(v==='dFEGap')return typeof creeksData!=='undefined'&&creekLayer.gap(k)
  if(pacific.has(k)||v?.startsWith('dFE'))return pacific.has(k)&&(v==='dFE'||v==='dFE'+pacific.get(k).series)
  if(n6.has(k)||v==='dN6')return n6.has(k)&&v==='dN6'
  const t=all.get(k)
  switch(v){
   case '':case undefined:return true
   case 'dProd':return t.producer
   case 'dPlant':return t.producer&&t.links.some(v=>v.dev==='Plant')
   case 'dLost':return t.producer&&!t.links.length
   case 'dPit':return ['PIT','MAIN ENT'].includes(t.POR)
   case 'dMas':return t.group==='MAS'
   case 'dMr':return t.group==='MRDS'
   case 'dMany':return t.group==='MRDS'&&t.links.length>1
   case 'dFar':return t.links.some(v=>+v.km>10)
   case 'dReport':return t.group==='Report'
   case 'dW':return /\b(?:W|TUNGSTEN)\b/i.test(t.commod)
   default:return false
  }
 }
 function words(k){
  if(/^(LPT|RAN|KH[CDM]|TG[AB]|AYF|ISH|QDZ|KIG|VOH|NIL)-/.test(k))return pacific.get(k).words
  if(/^TJ[AO]-/.test(k))return pacific.get(k).words
  if(/^PH[SBXH]-/.test(k))return pacific.get(k).words
  if(k.startsWith('BVP-'))return pacific.get(k).words
  if(k.startsWith('AFB-'))return pacific.get(k).words
  if(/^(UY|BRG|LC)-/.test(k))return pacific.get(k).words
  if(k.startsWith('RN-'))return pacific.get(k).text
  if(k.startsWith('TAM-'))return k+' '+pacific.get(k).shaft+' Tammany Valdez Creek Alaska Gold'
  if(pacific.has(k)){
   const r=pacific.get(k)
   return [k,r.name,r.model,r.number,r.major,r.minor,r.source_region,r.code,r.series==='P'?'placer district':'lode',r.references,...farData.districts.filter(t=>t.survey===k).map(t=>t.archive)].join(' ')
  }
  if(n6.has(k)){const r=n6.get(k);return [k,r.label,r.reading,r.kind,'Norilsk nickel copper platinum group elements'].join(' ')}
  const t=all.get(k)
  return [k,t.name,t.country,t.commod,t.operation,t.status,t.POR,t.PLT,t.MINEMET,t.MOC1,t.model,...t.links.map(v=>v.dep_id)].join(' ')
 }
 const count=t=>+t.mas+(+t.mrds)+(+t.report)
 function countryLink(cc){
  const t=country.get(cc)
  return t&&(count(t)||+t.held)?link('#registers/disc/countries/'+cc,count(t)+' historical references · '+t.held+' held'):''
 }
 function countries(far=false){
  if(far)return [['','All three countries'],['@RU','Russia'],['@CA','Canada'],['@US','United States']]
  return [['','All mapped countries'],...[...country.values()].filter(t=>t.code&&count(t)).map(t=>['@'+t.code,t.name])]}
 function caution(k){
  const t=districts.get(k)
  return t?'<p class="irWarn">'+esc(t.assessment+' · '+Number(t.km).toFixed(2)+' km to the survey reference. '+(t.assessment==='Location conflict'?'Do not use this point to locate a mine.':'The district can cover multiple workings.'))+'</p>':''
 }
 function card(k){
  if(/^VOH-/.test(k))return vohyLayer.card(pacific.get(k))
  if(/^NIL-/.test(k))return nileLayer.card(pacific.get(k))
  if(/^KIG-/.test(k))return kianLayer.card(pacific.get(k))
  if(/^QDZ-/.test(k))return qadishaLayer.card(pacific.get(k))
  if(/^ISH-/.test(k))return ishLayer.card(pacific.get(k))
  if(/^AYF-/.test(k))return aynakLayer.card(pacific.get(k))
  if(/^TG[AB]-/.test(k))return taguLayer.card(pacific.get(k))
  if(/^KH[CDM]-/.test(k))return mekongLayer.card(pacific.get(k))
  if(/^RAN-/.test(k))return ranongLayer.card(pacific.get(k))
  if(/^LPT-/.test(k))return lampangLayer.card(pacific.get(k))
  if(/^TJ[AO]-/.test(k))return jilauLayer.card(pacific.get(k))
  if(/^PH[SBXH]-/.test(k))return suyocLayer.card(pacific.get(k))
  if(k.startsWith('BVP-'))return bellevueLayer.card(pacific.get(k))
  if(k.startsWith('AFB-'))return facesLayer.card(pacific.get(k))
  if(/^(UY|BRG|LC)-/.test(k))return artigasLayer.card(pacific.get(k))
  if(k.startsWith('RN-'))return koryakLayer.card(pacific.get(k))
  if(k.startsWith('TAM-'))return creekLayer.shaft(pacific.get(k))
  if(pacific.has(k)){
   const t=pacific.get(k)
   return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.number+' · '+(t.series==='P'?'Placer district':'Lode')+' · '+[t.major,t.minor].filter(Boolean).join(', '))+'</p>'+
    '<p>USGS 96-513-B · survey position only. Extraction and present activity unverified.</p>'+
    (typeof creeksData!=='undefined'?creekLayer.link(t):'')+
    (t.outside_sheet==='1'||t.other_positions?'<p class="irWarn">'+(t.outside_sheet==='1'?'Outside the nominal map sheet. ':'')+(t.other_positions?'Shared position. ':'')+'Check the survey record.</p>':'')+
    '<button class="mineAction" data-sh="far/survey/'+k+'">Read the survey record ↗</button>'
  }
  if(n6.has(k)){
   const t=n6.get(k)
   return '<h3>'+esc(t.label)+'</h3><p>Norilsk · USGS 2017 · '+esc(k)+'<br>Nickel, copper, platinum-group elements</p>'+
    '<p>Approximate '+esc(t.kind)+' symbol. '+(t.kind==='deposit'?'Extraction unconfirmed here.':'No surveyed entrance or current status.')+'</p>'+
    '<button class="mineAction" data-sh="taimyr/map/'+k+'">Compare the printed positions ↗</button>'
  }
  const t=all.get(k)
  const note=t.group==='Report'?'Selected deposit. Extraction and present status are unverified.':
   t.group==='MRDS'?'A historic site record can be a mineral occurrence without extraction.':
    (t.POR?'Point refers to '+t.POR+'. ':'')+(passes(k,'dPlant')?'Later classified as a plant. ':'')+'Status describes the archive.'
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(k+' · '+t.series+' · '+t.commod)+'</p><p>'+esc(note)+'</p>'+
   caution(k)+(districts.has(k)?'<button class="mineAction" data-sh="far/districts/'+k+'">Compare placer districts ↗</button>':'')+
   '<button class="mineAction" data-sh="disc/sites/'+k+'">See source and later IDs ↗</button>'
 }
 return {add,all,caution,get:k=>all.get(k)||n6.get(k)||pacific.get(k),tests,passes,card,words,countries,countryLink,count,mapped:k=>pacific.has(k)||n6.has(k)||all.has(k)&&!all.get(k).hold}
})()

function discView(focus,{go,repo,pick}){
 const d=discData,L=discLayer,[tab='cases',id]=focus?focus.split('/'):[]
 const jump=(k,s,on=false)=>go('disc/'+k,s,on)
 const map=(k,s='Find on Earth')=>go('map/'+k,s+' ↗')
 const file=(k,l)=>link(repo+'Disc-'+k+'.csv',l)
 const src=(key,n,label)=>link(d.sources.find(t=>t.source===key).url+(n?'#page='+n:''),label)
 const p=s=>'<p>'+s+'</p>',head=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v==null||v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(title,h,a)=>'<svg role="img" aria-label="'+esc(title)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;height:auto;max-width:420px;margin:12px auto;stroke:none;stroke-width:1;border-radius:10px;background:#071a26;fill:#d0ddeb;font:11px system-ui">'+a+'</svg>'
 const txt=(x,y,s)=>'<text x="'+x+'" y="'+y+'">'+esc(String(s))+'</text>'
 const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const site=k=>jump('sites/'+k,k+' · '+(L.get(k).name||'Unnamed'))
 const pub=link('https://pubs.usgs.gov/publication/ds52','USGS DDS-52 · Disc 2')
 const cases=[
  ['Bukuka','Can we identify pit 18?',['DR0-SP00018','DR0-W701741','DU-124-21']],
  ['Belukha','How big is the coordinate range?',['DR0-SP00021','DM-4520000183','DU-124-9']],
  ['Antonovogorsk','Why are the points so far apart?',['DM-4520000504','DR0-W701731']],
  ['Akchatau','One name at several longitudes',['DM-4590000101','DR0-SP00023','DR0-W701729','DU-117-13','DU-117-19']],
  ['Lyangar','Kyrgyzstan or Uzbekistan?',['DM-4650000002','DR0-SP00015','DU-121-25']],
  ['Reps','Mine and processing plant',['DM-4810330003','DM-3570170003']],
  ['Pasto','A mine, a district and four gas pairs',['DM-3330030056','DR0-W002026']]
 ].map(([key,name,ids])=>({key,name,ids}))
 function spot(t){
  let html=head(t.name)
  if(t.key==='Bukuka'||t.key==='Belukha'){
   const x=a=>34+(a-116)*245,y=a=>17+(52-a)*122
   const anchor=t.key==='Bukuka'?[116.64,51.1917]:[116.819,51.2831]
   html+=svg('Common location range in the two 2000 records',231,
    '<rect x="34" y="17" width="245" height="183" fill="#103446" stroke="#5a8b9d"/>'+
    txt(2,13,'52° N')+txt(2,216,'50°30′ N')+txt(35,31,'116° E')+txt(238,31,'117° E')+
    dot(x(116+50/60),y(51),4,'#ffc56f')+txt(x(116+50/60)-63,y(51)+16,'SP00018')+
    dot(x(116),y(50.5),4,'#ffc56f')+txt(43,194,'SP00021')+dot(x(anchor[0]),y(anchor[1]),4,'#65e6d3'))+
    p('Amber · two original points. Mint · '+t.key+' catalogue position. Both LOCATION notes give the entire shaded range. Schematic in degrees.')+
    p('The 2005 table cites McFaul and repeats each older coordinate. '+src('eurd.pdf',124,'Table 2A, rows 9 and 21')+' · '+file('memos','Original memo offsets'))
   if(t.key==='Bukuka')html+=warn('Pit 18 remains unresolved. The 1985 record reports over 80 veins and two stockworks. SP00018 gives 1915 as first production and N in PROD. Keep both fields.')+
    p(src('ontoev64.pdf',4,'Ontoev 1964 · 3/56')+' identifies pit 18. '+src('redina19.pdf',5,'Redina et al. 2019 · Buk-4')+' describes vein quartz. Neither the shared minerals nor a catalogue point ties these specimens together.')+
    p(go('landing/section/13','Read the pit section')+' '+map('KUK-1','Open mineral evidence')+' '+jump('growth/G1','Depth zoning'))
   html+=p(src('tungsten88.pdf',57,'1988 foldout · symbol 37')+' groups both names. '+src('tungsten88.pdf',50,'Appendix A')+' lists separate deposits.')
  }else if(t.key==='Antonovogorsk')html+=warn('The two disc records and the Chita catalogue disagree. A country check alone would miss both offsets. Both records are held.')
  else if(t.key==='Akchatau')html+=p('Compare the distant SP entry with the MAS point, PMR and two different 2005 spellings. '+jump('growth/G5','Read the thermal reconstruction'))
  else if(t.key==='Reps')html+=p('Reps and El Aguilar are separate examples of one classification change. Both had mining and processing fields. The later export lists both as plants. Open the records to see what each edition says.')
  else if(t.key==='Lyangar')html+=warn('The deposit table assigns Kyrgyzstan. The coordinate falls in Uzbekistan. Keep the country conflict visible.')
  else html+=p('The MRDS district ID connects to two later records. Only one also carries the MAS mine ID. A shared district cannot pinpoint a crystal. '+jump('pasto/PB1','Read the wolframite analyses'))
  for(const k of t.ids){
   const r=L.get(k),comparisons=d.pairs.filter(v=>v.target===k)
   html+=p(site(k)+'<br>'+esc(r.north+' · '+r.east)+(r.hold?'<br>Held · '+esc(r.hold):''))+
    (comparisons.length?grid(comparisons.map(v=>[v.source,Number(v.km).toFixed(2)+' km'])):'')
  }
  return html+p(file('pairs','Distance checks')+' · '+pub)
 }

 function record(t){
  const report=t.group==='Report',mas=t.group==='MAS',key=t.key
  const which=report?'report':mas?'mas':'mrds'
  const loc=report?src('eurd.pdf',key.split('-')[1],t.series+' · PDF '+key.split('-')[1]):pub
  let html=head(t.name||'Unnamed record')+p(loc+' · row '+t.row+' · '+esc(key))+
   (t.hold?warn('Off map · '+t.hold):map(key))+
   (L.caution(key)?L.caution(key)+go('far/districts/'+key,'Compare placer districts'):'')+
   grid([['Source label',t.country],['Coordinates',t.north+' / '+t.east],['Land unit',t.interior],['Commodity codes or names',t.commod],...(report?
    [['Deposit model',t.model],['Earlier source',t.reference]]:mas?
    [['Archive status',t.status],['Operation',t.operation],['Point refers to',t.POR],['Precision',t.POP==='99999'?'>10 km':t.POP?t.POP+' m':''],['Mining method',t.MINEMET],['Plant type / ID',[t.PLT,t.PID].filter(Boolean).join(' / ')],['Milling',t.MILLMET],['First commodity / modifier / rank',[t.COM1,t.MOC1,t.MAR1].filter(Boolean).join(' / ')]]:
    [['Record type',({S:'Site',D:'District',R:'Region'})[t.REC_TYPE]],['Accuracy note',t.ACC],['DEV_STATUS / PROD',t.status+' / '+t.prod],['WORK_TYPE',t.operation],['File link',t.FIL_LINK]]),
    ...(report?[]:[['Discovery',t.discovery],['First production',t.first],['Last production',t.last]])])
  if(report)html+=p('The 2005 tables include repeated names. A commodity listed for a deposit is not proof of extraction.')
  else if(mas)html+=p('A position can refer to a town or ore body. '+src('masbook.pdf',34,'MAS point and precision codes')+'. Status is historical.')
  else html+=p('Original MRDS codes as filed. Missing or contradictory production fields remain unresolved. Disc 2 · mrdsdocs/totaldoc.pdf, pp. 7–10.')
  const range=d.ranges.find(t=>t.key===key)
  if(range)html+=warn('Location memo gives a range or polygon · '+range.ranges)
  const blocks=d.memos.filter(r=>r.key===key)
  if(blocks.length)html+=p('FPT blocks · '+esc(blocks.map(v=>v.field+' '+v.block).join(' · '))+' '+file('memos','Bytes and fingerprints'))
  if(!report){
   html+=head('Where does the ID lead?')+p('Same '+(mas?'mas_id':'mrds_id')+' in the later export. Distances compare published points. One identifier may refer to several records.')
   if(!t.links.length)html+=warn('No exact ID in this export. Other records may describe the same working.')
   for(const v of t.links){
    html+=p((v.included==='1'?map(v.dep_id,v.dep_id):link('https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+v.dep_id,v.dep_id))+' · '+esc(v.name))+
     grid([['Status',v.dev],['Operation',v.operation],['First production',v.first],['Point separation',v.km?v.km+' km':'']])
    if(v.dev==='Plant'&&t.producer)html+=warn('The same ID appears on a later plant entry. Check the original mining and processing fields before inferring a change on the ground.')
    if(v.included!=='1')html+=p('Outside the main mine inventory.')
   }
   html+=p(file('links','ID comparisons')+' · '+file('history','Producer labels'))
  }
  const lead=d.unmatched.find(v=>v.key===key)
  if(lead){
   const near=d.near.filter(v=>v.key===key)
   const entry=v=>p((v.point==='1'?map(v.target,v.name?v.name+' · '+v.target:v.target):esc((v.name||v.target)+' · '+v.target+' · point '+v.point))+
    ' · '+esc(v.km)+' km'+(v.same_name==='1'?' · same normalized name':'')+'<br>'+esc(v.listed||'Commodity unspecified'))
   html+=head('Inventory within 10 km')+
    p(near.length?esc(lead.ids+' records · '+lead.positions+' positions. Distance and a shared name alone cannot establish identity.'):'No public inventory positions this close. Coverage and location accuracy vary.')+
    near.slice(0,5).map(entry).join('')+(near.length>5?'<details><summary>Show '+(near.length-5)+' more positions</summary>'+near.slice(5).map(entry).join('')+'</details>':'')+
    p(file('near','All candidates')+' · '+file('unmatched','122 IDs checked'))
  }
  if(typeof taimyrData!=='undefined'){
   if(taimyrData.editions.some(r=>r.key===key))html+=p(go('taimyr/history/'+key,'Compare Norilsk evidence'))
   if(key==='DU-131-20')html+=p(go('taimyr/extracts/SL3','Sukhoi Log · inspect four quartz extracts'))
  }
  const c=cases.find(v=>v.ids.includes(key))
  if(c)html+=p(jump('cases/'+c.key,c.name))
  return html+p(file(which,'Source rows')+' · '+file('screen','Position checks')+(t.hold.includes('Existing hold')?' · '+file('links','Prior review'):'')+' · '+jump('countries/'+(t.code||'other'),'Country gaps'))
 }
 function country(t){
  const n=L.count(t)
  return head(t.name)+(n?p('<a href="#disc/'+esc(t.code)+'">Explore '+n+' references on Earth ↗</a>'):warn('No plotted references in this layer.'))+
   grid([['Existing inventory',t.inventory],['Yearbook IDs unplaced',t.unplaced],['MAS references',t.mas],['MRDS references',t.mrds],['2005 deposits',t.report],['Held apart',t.held]])+
   (t.code==='MG'?p('<a href="#registers/bary/mines/A2">Emerald workings and fluid samples ↗</a>'):'')+
   (typeof vohyData!=='undefined'&&vohyData.countries.some(r=>r.key===t.code)?p('<a href="#registers/vohy/countries/'+esc(t.code)+'">USGS deposit and project checks ↗</a>'):'')+
   (typeof nileData!=='undefined'&&nileData.countries.some(r=>r.key===t.code)?p('<a href="#registers/nile/countries/'+esc(t.code)+'">GeoNames · coverage and holds ↗</a>'):'')+
   (typeof kianData!=='undefined'&&kianData.countries.some(r=>r.key===t.code)?p('<a href="#registers/kian/countries/'+esc(t.code)+'">Gemstone sites and location gaps ↗</a>'):'')+
   (t.code==='LB'?p('<a href="#registers/qadisha/groups/1450">Quarry groups ↗</a> · <a href="#lbzones">Locality areas ↗</a> · <a href="#registers/qadisha/matches/DRQ-5">Polygon comparisons ↗</a> · <a href="#registers/qadisha/fluids/BQ-2-d">Qadisha Cave ↗</a>'):'')+
   (t.code==='AF'?p('<a href="#registers/ish/openings/KP03">1978 coal surveys ↗</a> · <a href="#registers/ish/positions/248">Ishpushta offset ↗</a> · <a href="#afnames">Mine and quarry names ↗</a> · <a href="#registers/ish/kamar/KS">Kamar Safid emeralds ↗</a>'):'')+
   (t.code==='AF'?p('<a href="#registers/aynak/provinces/AFG-006">Afghanistan · 233 facility lines ↗</a> · <a href="#registers/aynak/positions/R137">Buzmal coordinate check ↗</a> · <a href="#registers/aynak/fluids/F05">Aynak fluids ↗</a>'):'')+
   (t.code==='MM'?p('<a href="#registers/tagu/regions/M06">1978 index · 18 areas ↗</a> · <a href="#registers/tagu/locations/1">Tagu adits ↗</a> · <a href="#registers/tagu/fluids/GA">Quartz temperatures ↗</a>'):'')+
   (t.code==='KH'?p('<a href="#registers/tagu/agreements/41">Ministry agreements ↗</a> · <a href="#registers/mekong/facilities/0009">Okvau & 23 facility reviews ↗</a> · <a href="#registers/mekong/windows/090-19">Cambodia · compare quarry locations ↗</a> · <a href="#registers/mekong/inclusions/H04">Halo fluids ↗</a>'):'')+
   (t.code==='TH'?p('<a href="#registers/ranong/plans/25361">Thai concession archive and Chatree microthermometry ↗</a> · <a href="#registers/ranong/nam/31895">Basalt survey and pit water ↗</a>'):'')+
   (t.code==='TH'?p('<a href="#registers/lampang/areas/W1525860894">Chatree · 77 provinces, quarries and vein fluids ↗</a>'):'')+
   (t.code==='TJ'?p('<a href="#registers/jilau/centres/TJA-1">Jilau and Taror · coordinate conflicts, licences and fluids ↗</a>'):'')+
   (t.code==='PH'?p('<a href="#registers/suyoc/yearbook/PHL0036">Philippine sites, permits and inclusion evidence ↗</a>'):'')+
   (t.code==='ZA'?p('<a href="#registers/bellevue/land/11879-1-1">Investigate Rietvlei Quarry and 43 other land references ↗</a>'):'')+
   (t.code==='BR'?p('<a href="#registers/faces/coverage/BR">Explore new Brazilian exposure stations ↗</a>'):'')+
   (['UY','BR'].includes(t.code)?p('<a href="#registers/artigas/countries/'+t.code+'">Compare survey and geode coverage ↗</a>'):'')+
   head('Follow the older IDs')+p('Among the mapped MAS records')+
   grid([['Producer labels',t.historical],['Later listed as plant',t.plant],['No exact MAS ID later',t.missing]])+
   p('Across both disc tables, including held records')+grid([['No ID match',t.unmatched],['Multiple later records',t.multiple]])+
   p('Inventory and reference counts overlap. Zero means this series contributes no records under that filter.')+
   (t.code==='RU'?p('<a href="#norilsk">Norilsk · ten additional symbols ↗</a>')+p(go('taimyr/groups/P2','Sukhoi Log · fluid populations')):'')+
   p(jump('sites/'+t.key,'Browse records')+' · '+file('countries','Country audit'))
 }
 function pasto(t){
  const panel=(field,color,caption)=>{
   const points=d.pasto.filter(r=>r.H2O_mg_g)
   const fit=d.fits.find(r=>r.field===field&&r.omit==='none')
   const x=v=>33+v*660,y=v=>17+(7.65-v)*60
   const line=v=>y(+fit.intercept+v*fit.slope)
   return svg(caption,172,
    [6,7].map(v=>txt(10,y(v)+3,v)+'<path d="M33 '+y(v)+'H303" stroke="#30434f"/>').join('')+
    '<path stroke="#879eae" stroke-dasharray="4 3" d="M33 '+line(0)+'L297 '+line(.4)+'"/>'+
    points.map(v=>dot(x(+(field==='CO2'?v.CO2_number:v.H2O_mg_g)),y(+v.density_g_cm3),v.key===t.key?6:3.5,v.key===t.key?'#fff':color)).join('')+
    txt(34,15,'Density · g/cm³')+txt(29,152,'0')+txt(278,152,'0.40')+txt(81,165,caption))
  }
  return head('Pasto Bueno · '+t.sample)+p('Vacuum crushing without heating. Quantities are per gram of host wolframite. Density by pycnometer.')+
   grid([['Host group',t.group==='F'?'Fe-rich':'Mn-rich'],['Density · g/cm³',t.density_g_cm3],['H₂O · mg/g',t.H2O_mg_g],['CO₂ · printed number',t.CO2_number]])+
   (t.H2O_mg_g?p('White · selected analysis. Four of eight densities have both extraction values.'):warn('Density only. No gas values were assigned.'))+
   panel('H2O','#63dbca','Water · mg/g')+panel('CO2','#ffbf66','CO₂ · printed number')+
   warn('The table uses µmol/g CO₂ and the plot uses µg/g. Both regressions reproduce from the printed numbers. The fits cannot settle the units.')+
   (t.CO2_number?p('If the table unit is correct, '+t.CO2_number+' × 44.01 = '+t.CO2_ug_if_table+' µg/g. Neither reading measures concentration inside one inclusion.'):'')+
   p(src('pasto.pdf',3,'Method')+' · '+src('pasto.pdf',4,'Figure 1')+' · '+src('pasto.pdf',5,'Table 1')+' · '+file('fits','Fits and leave-one-out checks'))+
   p(jump('growth/G4','Quartz growth surface')+' '+jump('cases/Pasto','District and mine')+' '+file('pasto','All readings'))
 }
 function growth(t){
  return head(t.place)+p(esc(t.claim))+warn(t.limit)+p(esc(t.locator)+' · '+
   (t.source==='disc2.zip'?pub:src(t.source,t.source==='pasto.pdf'?+t.locator.slice(4,5):0,'Read source')))+
   (t.key==='G1'||t.key==='G2'?p(jump('cases/'+t.place,'Check positions')):t.place==='Pasto Bueno'?p(jump('pasto','Crushed wolframite')):p(jump('cases/Akchatau','Compare locations')))+
   p(file('growth','Observations and interpretations'))
 }
 const tabs={cases:['Cases',cases,t=>t.name,spot],sites:['Records'],countries:['Countries',d.countries.map(t=>({...t,key:t.code||'other'})),t=>t.name,country,'RU'],pasto:['Trapped gas',d.pasto,t=>t.sample,pasto],growth:['Growth',d.growth,t=>t.place+' · '+t.locator,growth]}
 if(!Object.hasOwn(tabs,tab))return
 const [title,rows,label,fn,first]=tabs[tab]
 const main='<section id="discPanel" style="overflow-wrap:anywhere"><h3>Mineral records through time</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  p(go('taimyr/map/N6-9','Norilsk I and II · compare the map symbols'))+p('<a href="#disc">24,759 historical map references ↗</a> · 3,290 held. Archive entries can overlap or include prospects.')
 const footer=p(link(repo+'Disc.md','Methods & limits')+' · '+file('sources','Sources')+' · '+file('pages','Page checks'))+'</section>'
 const permalink=k=>p('<a href="#registers/disc/'+tab+'/'+esc(k)+'">Link to this reading</a>')
 if(tab==='sites'){
  const scoped=id&&id.length===2?id:id==='other'?'':null
  const start=L.get(id)||L.get('DR0-SP00018')
  $('shBody').innerHTML=main+'<label>Find a name or ID<input id="discSearch" style="width:100%;box-sizing:border-box" placeholder="Bukuka, SP00018 or 10055819"></label>'+
   pick('discScope','Archive group',[['','All records'],['held','Held only'],['multi','Multiple later records'],['absent','Producer ID absent later'],['change','Later listed as plant']],'')+
   '<div id="discHits"></div><div id="discReading"></div>'+footer
  const put=t=>{$('discReading').innerHTML=record(t)+permalink(t.key)}
  const find=()=>{
   const q=$('discSearch').value.trim().toUpperCase(),mode=$('discScope').value
   const hit=[]
   for(const t of L.all.values()){
    if(scoped!==null&&t.code!==scoped)continue
    if(mode==='held'&&!t.hold||mode==='multi'&&t.links.length<2||mode==='change'&&(t.hold||!L.passes(t.key,'dPlant'))||mode==='absent'&&(t.hold||!L.passes(t.key,'dLost')))continue
    if(!q||L.words(t.key).toUpperCase().includes(q))hit.push(t)
   }
   const v=hit.find(t=>t.key===q)||(!q&&!mode&&scoped===null?start:hit[0])
   const list=hit.slice(0,120)
   if(v&&!list.includes(v))list.unshift(v)
   $('discHits').innerHTML=p((scoped!==null?esc(scoped||'Unresolved labels')+' · ':'')+hit.length+' results'+(list.length<hit.length?' · refine to see more':''))+
    (v?pick('discEntry','Choose a record',list.map(t=>[t.key,t.key+' · '+t.name+(t.hold?' · held':'')]),v.key):'')
   if(!v){$('discReading').innerHTML='';return}
   $('discEntry').onchange=()=>put(list[$('discEntry').selectedIndex])
   put(v)
  }
  $('discSearch').oninput=find;$('discScope').onchange=find;find()
  return
 }
 const selected=rows.find(t=>t.key===id)||rows.find(t=>t.key===first)||rows[0]
 $('shBody').innerHTML=main+pick('discEntry',title,rows.map(t=>[t.key,t.key+' · '+label(t)]),selected.key)+'<div id="discReading"></div>'+footer
 const sel=$('discEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('discReading').innerHTML=fn(t)+permalink(t.key)
 }
 sel.onchange()
}
