// Loaded only when the mine switch or explorer is first used. A record can
// have several positions, but its history and filters belong to its source ID.
const mineLayer=(()=>{
 const saveGlobe=document.getElementById('offlineGlobe')
 if(saveGlobe&&!mineInline){
  saveGlobe.hidden=false
  if(location.protocol==='file:')saveGlobe.querySelector('a').href='https://syntaxswine.github.io/mineral-globe/offline.html'
 }
 const toggle=$('mineOn'),note=$('mineNote'),browse=$('mineBrowse')
 const DOI='https://doi.org/10.5281/zenodo.7369478'
 const norm=t=>String(t).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
 const empty=()=>({query:'',commodity:'',region:'',kind:'',same:'',source:''})
 const inventories={'':'All mine sources',D52:'Historical & survey layers · World',HJZ:'Saudi Arabia · historical plans & drilling',DRN:'Albania & Lebanon · areas and stations',TZM:'Tanzania · Pit plans & survey map',KZO:'Kazakhstan · Extraction register',GN:'GeoNames · Mine & quarry names',LMF:'USGS · Latin America & Caribbean 2013–15',BAY:'Germany · Bavaria',SAX:'Germany · Saxony',LBG:'Germany · Brandenburg',KRN:'Germany · Lower Rhine',DMF:'Norway · © DMF',KRE:'Myanmar · rare earth facilities',SWA:'USGS · SWAsia facilities',NZA:'New Zealand · AQA quarries',NZG:'New Zealand · GERM working names',CNP:'China · USGS facilities',IPP:'Indo-Pacific · USGS facilities',GIO:'Global · iron ore',GCO:'Global · coal',ZAC:'South Africa · operating survey',ZAD:'South Africa · parent farms',KML:'Kazakhstan · mining licenses',GSJ:'Japan · GSJ historical sheets',JGR:'Japan · provisional gravel areas',VGN:'Iceland · Vegagerðin quarries',XMI:'Mexico · topographic mines',XBA:'Mexico · topographic material banks',XSA:'Mexico · artificial saltworks',XDR:'Mexico · SGM directory',MXN:'Mexico · national mine map',MXD:'Mexico · sheet mines',MXB:'Mexico · material banks',LTQ:'Lithuania · quarry areas',LTP:'Lithuania · peat workings',BEW:'Belgium · Wallonia quarries',BEF:'Belgium · Flanders sites',MNF:'Mongolia · archive projects',MCA:'Mongolia · licence areas',BMA:'Bhutan · MAS map references',MCL:'Mongolia · historical coal mines',QIN:'Asia & Pacific · projects and paired sites',KBA:'Kazakhstan · Kalba and project areas',KTG:'Kazakhstan · plans and pit references',KQS:'Kazakhstan · project references',ROM:'Romania · extraction areas',SKG:'Slovakia · mine names',SKP:'Slovakia · permit parcels',HRE:'Croatia · extraction fields',SIR:'Slovenia · exploitation areas',SIQ:'Slovenia · pit surveys',SIM:'Slovenia · ore workings',SIC:'Slovenia · coal mines',BTM:'Bhutan · DGM mines',BTQ:'Bhutan · DGM quarries',WFM:'Futuna · Matapu',NZQ:'New Zealand · QMAP',CZU:'Czechia · former workings',CZB:'Czechia · mined deposits',CZO:'Czechia · separate DD register',IOR:'Diego Garcia · reef history',TKS:'Tokelau · coastal surveys',TFA:'Îles Éparses · historical extraction',LOM:'Italy · Lombardy quarries',CKI:'Cocos · coastal survey',LVB:'Latvia · extraction accounts',MOQ:'Macao · quarry complex',MVR:'Maldives · reef flats',BNC:'Brunei · historic coal',HBQ:'West Bank · limestone survey',BHR:'Bahrain · Askar quarries',ATI:'Austria · IRIS working references',ATQ:'Austria · Quarry & pit records',AIM:'Argentina · Extraction points',AIQ:'Argentina · Quarry outlines',SGA:'Argentina · Named workings',KYA:'Kyrgyzstan · Atlas workings',TSR:'Central Asia · CAREE mines',KQM:'Kerala · Map symbols',KQF:'Kerala · Quarry surveys',GHM:'Southern India · Mine leases',HKM:'Hong Kong · Historical workings',CVS:'Cabo Verde · Saltworks',HAR:'Eritrea · Gold pit',MCQ:'Morocco · Quarry inventory',HIL:'Israel · Licences',OBG:'Nigeria · Obung',TPQ:'Italy · Tuscan quarries',BPL:'Australia · Pine Lodes',OAG:'Ontario · Aggregate approvals',MTO:'Ontario · Transport aggregates',PYC:'Paraguay · Quarry permits',MAQ:'Türkiye · Marble quarries',HAP:'Armenia · Working references',JOQ:'Jordan · Quarries',FQY:'Fiji · Quarry layer',BHQ:'Bahamas · San Salvador',JMQ:'Jamaica · Quarry Operation',JML:'Jamaica · Large Scale Quarry',BBQ:'Barbados · Map 14',PEL:'Peru · legacy workings',PEH:'Peru · earlier workings',PEU:'Peru · production units',PEM:'Peru · metallic units',PEN:'Peru · nonmetallic units',PEJ:'Peru · open pits',COT:'Colombia · ANM titles',CEB:'Colombia · inspected portals',ANB:'Brazil · ANM titles',RMP:'Rwanda · catchment surveys',BAQ:'Burundi · extraction permits',NMA:'Namibia · mining areas',ZBG:'South Africa · SAMINDABA',MCN:'Canada · MinCan histories',ITQ:'Italy · National quarries',EMD:'Europe · Marine aggregates',AEQ:'UAE · Quarry references',SYK:'Finland · Reported aggregate extraction',RAK:'Norway & Svalbard · Heritage workings',KNO:'Norway · Mine entrances & pits',FQC:'France · Underground quarries',PLY:'Pleiades · Ancient places',TPX:'ToposText · Agrileza',SZU:'Southern Africa · Underground reefs',SZP:'Southern Africa · Pit outlines',ZAP:'South Africa · Farm portions',NTG:'Australia · NTGS working references',HUP:'Hungary · SZTFH mining plots',HUG:'Hungary · operator directions',SWR:'Sweden · SGU mines & quarries',SDR:'Sweden · Dalarna field accounts',NGM:'Norway · NGU mineral workings',NGP:'Norway · NGU aggregate workings',GMA:'Italy · GeMMA mining sites',OAM:'Canada · federal mine inventory',YGD:'Canada · Yukon disturbances',YAU:'Canada · NTDB outlines',YAT:'Canada · NTDB symbols',YPM:'Canada · Yukon producer references',HEM:'England · scheduled mining areas',NPM:'England · Pennine memoir',BGP:'BritPits · UK workings',NCM:'New Caledonia · mining centres',NCQ:'New Caledonia · quarries',NCR:'New Caledonia · historical sites',SMR:'San Marino · historic quarries',MSH:'US and territories · MSHA',KTR:'Kyrgyzstan · Kumtor',ARE:'Islands and Kuwait · area surveys',GMS:'Gambia · field surveys',FKQ:'Falklands · BGS',ISP:'Caribbean · salt and copper',PGI:'Poland · PIG-PIB',SLT:'Ukraine · Solotvyno',CLM:'Chile · SERNAGEOMIN',SGB:'Brazil · Geological Survey',ASQ:'American Samoa · Faga’alu',KYQ:'Cayman Islands · quarry areas',BMQ:'Bermuda · quarry walls',CLQ:'Caribbean · land cover',SKN:'St Kitts and Nevis · survey',MSA:'Montserrat · sand mining',INEA:'São Tomé · INEA',BKO:'Bioko · field studies',SHQ:'Saint Helena · quarry areas',DGGM:'Guinea-Bissau · 1990 map',GW:'Guinea-Bissau · project surveys',CX:'Christmas Island · MINEDEX',EGT:'Estonia · extraction reports',GTK:'Finland · GTK mines',AXH:'Åland · extraction areas',DMQ:'Dominica · quarries',AQP:'Antarctica · aggregate',AWM:'Aruba · 1912 markings',WQC:'World · coal sample groups',FOQ:'Faroe Islands · quarry areas',OSM:'Community · quarry outlines',TTM:'Trinidad and Tobago · applications',TLM:'Timor-Leste · licences',MUS:'Mauritius · property plan',NPI:'Svalbard · polar survey',QRY:'Malta and Hong Kong · sample sites',CHQ:'Switzerland · swisstopo',AFG:'Afghanistan · historical production',PAC:'Pacific · quarries and Tuvatu',NSW:'Australia · NSW geological survey',TW:'Satellite · Tang & Werner v2',MV:'Satellite · Maus v2 · 2019',SB:'Solomon Islands · Gold Ridge',IGN:'France and overseas · IGN BD TOPO®',NEA:'Northeast Asia · USGS & partner surveys',GAZ:'GeoNames · named features only',ISL:'Islands · Man, Channel Islands & Guadeloupe',PH:'World · USGS phosphate review',CAF:'Central African Republic · IPIS',COD:'DR Congo · IPIS',ICPE:'France · 2019 quarry register',YTQ:'Mayotte · 2024 quarry map',LV:'Latvia · yearbook areas',ADR:'Andorra · historical surveys',CTE:'Spain · Cal Cotet slate',SLA:'France · Salau mine survey',SNG:'Singapore · quarry landscapes',DDP:'USGS · Belarus and Ukraine salts',CYD:'Cyprus · DLS topography',MDQ:'Moldova · locality references',HAY:'Armenia · mine and quarry references',IAA:'Ireland · historical pit and quarry areas',IAP:'Ireland · pit and quarry points',MXA:'Africa · MinEx mine histories',TSP:'Tanzania · mining assessments',TDF:'Tanzania · diamond survey areas',DIA:'PRIO · historical diamond fields',RFD:'Russia · diamond workings',KDM:'Botswana · Karowe licence',FJP:'Fiji · Udu historical cut',LUX:'Luxembourg · quarries and galleries',GL:'Greenland · survey references',KUK:'Russia · Kukulbey tungsten mines',PTQ:'Portugal · DGEG quarry licences',CVC:'Spain · Basque-Cantabrian survey',CAN:'Canada · NRCan 900A',NSM:'Nova Scotia · producers',NSO:'Nova Scotia · abandoned openings',SA:'South Australia · SARIG',SGU:'Sweden · SGU ore history',BFC:'France · Bourgogne-Franche-Comté',BRE:'France · Brittany',ES:'Spain · IGME BDMIN',QCQ:'Québec · SIGÉOM quarries',QCN:'Québec · SIGÉOM nonmetal mines',QCM:'Québec · SIGÉOM metallic ore bodies',FGE:'France · Grand Est quarries',PL:'Poland · Machów study',GA:'Australia · Geoscience Australia',AFR:'Africa · USGS',ASI:'Asia & Pacific · USGS',EUR:'Europe · USGS',NEU:'Northern & Central Eurasia · USGS',LAC:'Latin America & Canada · USGS',MEA:'Middle East · USGS',BC:'BC MINFILE',IEQ:'Ireland · GSI quarries',VIC:'Victoria · MINSITE',TAS:'Tasmania MRT',WLS:'Wales · NRW',ON:'Ontario OMI',PE:'Peru INGEMMET',QLD:'Queensland MINOCC',WA:'WA MINEDEX',NODD:'Nordic surveys',MRDS:'USGS MRDS',WU:'Jasansky et al.'}
 const discMark=r=>/^(?:DM-|DR0-|DU-|N6-|TAM-|RN-|NIL-|VOH-|KIG-|QDZ-|ISH-|AYF-|TG[AB]-|KH[CDM]-|RAN-|LPT-|TJ[AO]-|PH[SBXH]-|BVP-|AFB-|UY-|LC-|BRG-|FE[LP]-)/.test(r[7])
 const hijazMark=r=>/^HJ[MD]?-/.test(r[7])
 const drinMark=r=>/^DR[MPDQF]-/.test(r[7])
 const lakeMark=r=>r[7].startsWith('TZM-')
 const kz=r=>r[7].startsWith('KZO-')
 const gn=r=>r[7].startsWith('GN-')
 const gaz=()=>data.cairn
 const entry=r=>gaz().lookup.get(r[7])
 const gnCredit=()=>link('https://www.geonames.org/','© GeoNames')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · filtered & compared'
 const gnKinds={'':'All named features',both:'Inside outline + nearby record',land:'Inside outline only',near:'Nearby record only',alone:'Neither test',openGN:'Inside an outline with no atlas point',priorGN:'Earlier mapped name'}
 const gnPair=p=>p[14]?gaz().near[p[0]]?'both':'land':gaz().near[p[0]]?'near':'alone'
 function gnPass(p,v){
  return !v||p[4]===v||v===gnPair(p)||v==='openGN'&&p[15]||v==='priorGN'&&p[10]
 }
 function gnButton(key,label=key,position=1){
  return '<button class="inlineButton" data-gn-jump="'+esc(key)+'" data-gn-pos="'+position+'">'+esc(label)+'</button>'
 }
 function gnReverse(k){
  const a=gaz().byLand.get(k)
  return a?'<p>'+gnCredit()+' · names inside this outline. Identity open.<br>'+a.map(p=>gnButton(p[0],p[1])).join(' ')+'</p>':''
 }
 function gnCard(p){
  const [id,name,roman,cc,kind,x,y,edited,unit,,prior,line,admin,n,land,emptyLand]=p
  const nearby=gaz().near[id]||[]
  const html='<p><b>'+esc(gaz().features[kind]+' · S.'+kind)+'</b> · '+esc(data.areaName(cc))+'<br>'+gnCredit()+
   '<br>'+link('https://www.geonames.org/'+id.slice(3)+'/',id)+' · global line '+line+' · updated '+esc(edited)+
   (roman?'<br>'+esc(roman):'')+'<br>'+esc([y,x].join(', '))+' · '+esc(unit)+(admin?' / '+esc(admin):'')+'</p>'+
   '<p><b>'+gnKinds[gnPair(p)]+'</b><br>Names are leads. Neither test determines identity, extraction or current status. '+(n>1?n+' names at these coordinates. ':'')+'</p>'+
   (prior?'<p>Already indexed as '+gnButton(prior)+' · excluded from distance matches.</p>':'')+
   (land?'<p>Inside '+land.split(' ').map(k=>gnButton(k,k+(emptyLand.split(' ').includes(k)?' · no prior point':''))).join(' ')+'</p>':'')+
   (nearby.length?'<p>Within 250 m · '+nearby.length+' positions<br>'+nearby.map(([k,j,dist])=>gnButton(k,k+' · #'+j+' · '+dist+' m',j)).join(' ')+'</p>':'')+
   '<button class="mineAction" data-sh="cairn/coverage/'+cc+'">Inspect names & gaps ↗</button>'
  return html+temirLayer.back(id)+(id==='GN-895084'?'<button class="mineAction" data-sh="cairn/ratios/BQ12-Qtz">Bikita fluids · regional comparison ↗</button>':'')
 }
 const osm=r=>r[7].startsWith('OSM-')
 const osmCredit=()=>link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')
 function osmSketch(p){
  // Local tangent approximation, north up. Keep islands, holes and scale in the same frame.
  const project=([x,y])=>[(x-p.lon)*111320*Math.cos(p.lat*Math.PI/180),(p.lat-y)*111320]
  const rings=p.shape.flat().map(r=>r.map(project)),pts=rings.flat()
  const bounds=i=>[Math.min(...pts.map(a=>a[i])),Math.max(...pts.map(a=>a[i]))]
  const [x0,x1]=bounds(0),[y0,y1]=bounds(1)
  const k=Math.min(224/(x1-x0),140/(y1-y0)),x=120-k*(x0+x1)/2,y=80-k*(y0+y1)/2
  const path=rings.map(r=>'M'+r.map(([a,b])=>(x+a*k).toFixed(2)+','+(y+b*k).toFixed(2)).join('L')+'Z').join('')
  const m=10**Math.floor(Math.log10(70/k)),bar=[5,2,1].find(v=>v*m*k<=70)*m
  return '<svg class="osmSketch" viewBox="0 0 240 192" role="img" aria-label="North-up quarry outline and interior display point">'+
    '<rect width="240" height="192" rx="10" fill="#101f2c"/><path fill-rule="evenodd" fill="#335c68" stroke="#8be3da" d="'+path+'"/>'+
    '<circle cx="'+x+'" cy="'+y+'" r="3.8" fill="#ffd68e" stroke="#152336"/>'+
    '<path d="M12 171v6h'+bar*k+'v-6" fill="none" stroke="#c3dae4"/><text x="'+(19+bar*k)+'" y="180" fill="#c3dae4" font-size="12">≈ '+bar+' m</text>'+
    '<text x="199" y="180" fill="#c3dae4" font-size="12">N ↑</text></svg>'
 }
 function osmCard(p){
  const files=p.files.map(f=>data.osm.extracts.find(t=>t.file===f))
  const path=(p.id[4]==='W'?'way/':'relation/')+p.id.slice(5)
  return '<h3>Community map · '+esc(p.region)+'</h3><strong>'+esc(p.name||'Unnamed quarry outline')+'</strong>'+
    '<p>'+osmCredit()+'</p>'+osmSketch(p)+
    '<small>Interior display point · '+p.lat.toFixed(5)+'°, '+p.lon.toFixed(5)+'°</small>'+
    '<p>'+esc(data.areaName(p.region))+' · '+fmt(p.square_m)+' m² mapped · '+esc(p.utc.slice(0,10))+'</p>'+
    '<p class="gold">Community land use. The outline may include yards and inactive ground. No independent confirmation of a mine, production or permit.</p>'+
    ['landuse','resource','operator','disused','abandoned','product','quarry','start_date','end_date'].filter(k=>p[k]).map(k=>'<small>'+esc(k+' = '+p[k])+'</small>').join('')+
    (p.trace?'<p>January → December 2026 · '+esc(p.trace)+'. Map edits do not date excavation.</p>':'')+
    '<p>'+link('https://www.openstreetmap.org/'+path+'/history',path+' · edit history')+' · '+files.map(f=>link(f.url,'Geofabrik PBF · '+f.extract)).join(' · ')+'</p>'+
    '<p>'+pacFile('OSM-extracts','Source hashes')+' · '+pacFile('OSM-review','Held features')+' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-OSM-quarries.geojson','Download ODbL layer')+'</p>'+
    faroeView.community(data,p)+link('https://syntaxswine.github.io/mineral-globe/#mine/'+p.id,'Link to this outline')+
    '<button class="mineAction" data-osm-area="'+p.region+'">Browse this area ↗</button>'
 }
 const leads={P43:['687980253'],P45:['687980253','1374000276'],P47:['1409610513','1455046354','1455046355'],P55:['806877521','1378270511']}
 function compareQuarry(r){
  const ids=(leads[r.ref]||[]).map(k=>'OSM-W'+k)
  return (r.compare?' · '+link(r.compare,'Compare report'):'')+(!ids.length?'':'<details><summary>Names to check · '+ids.length+'</summary>'+
    '<small>Similar site or operator names only. No identity inferred.</small>'+ids.map(id=>'<button class="inlineButton" data-osm-key="'+id+'">'+esc(data.osm.byKey.get(id).name)+' · '+id.slice(5)+' ↗</button>').join('')+'<p>'+osmCredit()+'</p></details>')
 }
 function upolu(v,id){
  const p=v.upolu
  return '<p class="gold">Map symbol · about '+p.symbol_half_width_m+' m from centre to edge</p>'+
   data.pacific.filter(t=>t.site===id).map(t=>'<small>'+esc(t.edition)+'</small><p>'+esc(t.observation)+'</p>'+link(t.url,t.locator)+compareQuarry(t)).join('')+
   '<details><summary>Read the printed grid</summary><p>Four corners fit the grid. The largest discrepancy at five other crossings is '+p.max_grid_residual_m+' m. WGS 84 / UTM 2S is inferred.</p>'+
   '<p>The airport symbol falls '+p.midpoint_offset_m+' m from the runway midpoint. Neither check bounds the error of the quarry marker.</p>'+
   pacFile('Upolu','Grid, symbols and runway check')+(v.aviation?' · '+link(v.aviation,'Basalt assessment'):'')+'</details>'+
   '<button class="mineAction" data-pacarea="WS">Review all Samoa accounts ↗</button>'
 }
 const landFeed=s=>s==='TW'||s==='MV'
 const tw=r=>r[7].startsWith('TW-')||r[7].startsWith('MV-')
 const source=r=>discMark(r)?'D52':hijazMark(r)?'HJZ':drinMark(r)?'DRN':lakeMark(r)?'TZM':kz(r)?'KZO':gn(r)?'GN':osm(r)?'OSM':tw(r)?r[7].slice(0,2):data.regional[r[7]]?.source||(data.details[r[7]]?'WU':'MRDS')
 if(publicAtlas)for(const k of ['BC','ON','NODD'])delete inventories[k]
 const evidence={'':'Any evidence',bpA:'BritPits · active in index',bpC:'BritPits · ceased',bpI:'BritPits · inactive',bpD:'BritPits · dormant',bpClue:'BritPits · material in name',bpYB:'BritPits · yearbook match',ignArea:'IGN · mapped zones',ignCentre:'IGN · reference points only',ignID:'IGN · shared administrative IDs',surveyOn:'IPIS · includes on-site',surveyOff:'IPIS · remote only',surveyChange:'IPIS · different primary minerals',pgYield:'Poland · 2025 extraction amount',annual:'Annual series',mined:'Ore or coal tonnes mined',other:'Other annual streams',reported:'Peru production entries',producer:'Producer / operating at entry',past:'Past producer at entry',closed:'Closed at entry',historic:'Historical · SGU',oreRecord:'Positive ore tonnage · SGU',abandoned:'Abandoned at entry',care:'Care and maintenance',disused:'Disused (Wales)'}
 const states={historic:['Historic'],closed:['Closed mine','CF Fermée','MF Mine fermée','Mine fermée'],disused:['Disused'],producer:['Activa continua','Activa intermitente','CA Carrière activ','Active quarry','MA Mine active','Mine active','Active','Producer','Producing Mine','Operating Mine','Operating mine','Operating','Active mine','Active Mine','Produccion','Activa','Fully Operating','Occasionally Operating'],past:['Past Producer','Past Producing Mine','Past Producing Mine (Low Tonnage)'],abandoned:['Abandoned Mine','Abandonada','Abandoned'],care:['Care/ Maintenance','C&M','Care And Maintenance','Care and maintenance','Care and Maintenance']}
 const sourceStates={'Activa continua':'Continuously active','Activa intermitente':'Intermittently active','Abandonada':'Abandoned','CA Carrière activ':'Active quarry','CF Fermée':'Closed quarry','MA Mine active':'Active mine','MF Mine fermée':'Closed mine','Mine active':'Active mine','Mine fermée':'Closed mine'}
 const stateLabel=(v,kind,id)=>v?.source==='SWR'?kind.replace(/ at entry$/,''):id==='NGM-2715'?'Norwegian prospect · mining code refers to Swedish history':(v?.sourceRow||v?.cvcPoint)&&sourceStates[kind]?sourceStates[kind]+' · '+kind:kind
 const annual=r=>!!(data.regional[r[7]]?.lvb||data.regional[r[7]]?.ee||data.details[r[7]]||data.regional[r[7]]?.history?.length)
 const mined=r=>r[6]==='Mined tonnes'||data.regional[r[7]]?.history?.some(v=>v[1]==='Mined'&&v[3]>0)
 const areaLabel=r=>source(r)==='ZBG'&&r[9]==='Nothern Cape'?'Northern Cape':r[9]
 const product=r=>[r[4],r[5]].filter(Boolean).join(' · ')||'No listed commodity'
 const names=r=>discMark(r)||hijazMark(r)||drinMark(r)||lakeMark(r)?r[4]:kz(r)?r[4]||'Material unresolved':gn(r)?gaz().features[entry(r)[4]]:osm(r)?'Mapped quarry area':tw(r)?'Mapped land use':source(r)==='WU'?r[5]||r[4]:product(r)
 const status=r=>discMark(r)||hijazMark(r)||drinMark(r)||lakeMark(r)?r[6]:kz(r)?'Register · '+r[6]:gn(r)?gnKinds[gnPair(entry(r))]:osm(r)?'Community map · '+data.osm.byKey.get(r[7]).utc.slice(0,10):tw(r)?'Operation unresolved':source(r)==='WU'?(r[6]==='Mined tonnes'?'Ore or coal mined':'Other annual data'):inventories[source(r)]+' · '+stateLabel(data.regional[r[7]],r[6],r[7])+(data.regional[r[7]]?.facility?' · '+data.regional[r[7]].dated:' at entry')+(annual(r)?' · annual data':'')
 let marks,data,loading,options=empty(),result=[],locations=[],vectors,owner,shown=[],regionNames,commodityNames,words,terms,linked,forKey,applied
 const prepare=async()=>{
  const bytes=(await minePayload(note)).map(block=>Uint8Array.from(atob(block),c=>c.charCodeAt(0)))
  note.textContent='Opening the mine index…'
  data=await new Response(new Blob(bytes).stream().pipeThrough(new DecompressionStream('gzip'))).json()
  await openStudyTables()
  restoreMineTables(data)
  const {rows,extra}=data
  const labelCode=new Map(data.world.filter(r=>r.source_label).map(r=>[r.source_label,r.code]))
  const namesByCode=new Map(data.world.map(r=>[r.code,r.name]))
  data.pointCode=r=>discMark(r)?discLayer.get(r[7]).code:hijazMark(r)?'SA':drinMark(r)?(r[3]==='Albania'?'AL':'LB'):lakeMark(r)?'TZ':kz(r)?'KZ':gn(r)?entry(r)[3]:osm(r)?data.osm.byKey.get(r[7]).region:tw(r)?data.tw.byKey.get(r[7])[3]:/^(BC|ON|NODD|NSO|CZO)-/.test(r[7])?'':(data.pointChanges[r[7]]??labelCode.get(r[3])??'')
  data.areaName=code=>namesByCode.get(code)||code
  // Append after inventory rows so the existing secondary-position indices stay stable.
  for(const [key,x,y,town,county,type,goods,raw,origin,quality] of data.openings){
   const id='NSO-'+key.toUpperCase()
   rows.push([x,y,[town,type].filter(Boolean).join(' · '),'Canada',goods,'','Abandoned',id,type||'','Nova Scotia','','','','',''])
   data.regional[id]={source:'NSO',locality:county,raw,origin,quality,locator:'DP ME 10 v10 · d010nssh · ShaftID '+key,
    url:'https://gesner.novascotia.ca/amosearch/singlereport.aspx?ShaftID='+key}
  }
  for(const d of data.czech.dd){
   const [key,x,y,name,category,form,type,raw,goods,town,district,oid,archive,end,ids]=d
   const id='CZO-'+key
   rows.push([x,y,name,'Czech Republic',goods||raw||'','',category,id,type,[town,district].filter(Boolean).join(' · '),'','','','',''])
   data.regional[id]={source:'CZO',raw,dd:d,locator:'ČGS · ID_DD '+key+' · objectid '+oid,
    url:data.czech.services.cd+'/query?where=objectid%3D'+oid+'&outFields=*&outSR=4326&f=pjson'}
  }
  data.tw=footprintView.index(data)
  data.osm.byKey=new Map()
  data.osm.stats=new Map()
  for(const a of data.osm.extracts){
   for(const code of data.osm.joint[a.extract]||[a.extract]){
    data.osm.stats.set(code,{total:data.osm.heldBy[code]||0,shown:0,shared:data.osm.joint[a.extract]?a.extract:''})
   }
  }
  for(const p of data.osm.records){
   data.osm.byKey.set(p.id,p)
   data.osm.stats.get(p.region).shown++
   data.osm.stats.get(p.region).total++
   rows.push([p.lon,p.lat,p.name||'Unnamed quarry outline',data.areaName(p.region),'','','Community map',p.id])
  }
  const g=data.cairn
  g.lookup=new Map();g.byLand=new Map()
  for(const p of g.items){
   if(p[9])continue
   g.lookup.set(p[0],p)
   if(p[14])for(const k of p[14].split(' ')){
    if(!g.byLand.has(k))g.byLand.set(k,[])
    g.byLand.get(k).push(p)
   }
   rows.push([p[5],p[6],p[1],data.areaName(p[3]),'','','Name only',p[0]])
  }
  temirLayer.add(rows)
  discLayer.add(rows)
  for(const t of jilauData.conflicts)if(t.decision==='Disputed position')positionHolds.set(t.record,'jilau/conflicts/'+t.key)
  for(const t of lampangData.positions)if(t.decision==='Disputed')positionHolds.set(t.key,'lampang/positions/'+t.key)
  hijazLayer.add(rows)
  drinLayer.add(rows)
  lakeLayer.add(rows)
  data.tw.rowIndex=new Map()
  rows.forEach((r,i)=>data.tw.rowIndex.set(r[7],i))
  marks=Uint8Array.from(rows,r=>discMark(r)||hijazMark(r)||drinMark(r)||lakeMark(r)||kz(r)||gn(r)||tw(r)||osm(r)?3:annual(r)?2:data.regional[r[7]]?1:0)
  await associations.load()
  const regions=new Set(),goods=new Map()
  // Index the original commodity lists separately from the ore and gangue fields.
  const qualifiers=new Set(['construction','crushed/broken','dimension','general','high calcium','ultra pure','free','light weight','industrial'])
  terms=rows.map(r=>{
   if(discMark(r)||hijazMark(r)||drinMark(r)||lakeMark(r)||kz(r)||gn(r)||tw(r)||osm(r))return []
   regions.add(r[3]||'Unspecified')
   const names=new Set()
   const facility=data.regional[r[7]]?.facility
   for(const raw of facility?facility.map(t=>t[2]).filter(Boolean):source(r)==='GA'?[r[4]]:product(r).split(/, | · /)){
    const k=norm(raw.trim())
    if(qualifiers.has(k))continue
    if(!goods.has(k))goods.set(k,raw)
    names.add(k)
   }
   return Array.from(names)
  })
  regionNames=Array.from(regions).sort()
  commodityNames=Array.from(goods.entries()).sort((a,b)=>a[1].localeCompare(b[1]))
  words=rows.map(r=>{
   if(discMark(r))return norm(discLayer.words(r[7]))
   if(hijazMark(r))return norm(hijazLayer.words(r[7]))
   if(drinMark(r))return norm(drinLayer.words(r[7]))
   if(lakeMark(r))return norm(lakeLayer.words(r[7]))
   if(kz(r))return norm(temirLayer.words(r[7]))
   if(gn(r)){const p=entry(r);return norm([p[0],p[1],p[2],r[3],p[3],p[4],gaz().features[p[4]],p[14],p[10],...(gaz().near[p[0]]||[]).map(t=>t[0])].join(' '))}
   if(osm(r)){const p=data.osm.byKey.get(r[7]);return norm([p.id,p.name,p.region,r[3],p.operator,p.resource,p.product,p.trace].join(' '))}
   if(tw(r))return norm([r[7],r[2],r[3],data.pointCode(r),...data.tw.byKey.get(r[7])[5].map(t=>t[0])].join(' '))
   const v=data.regional[r[7]]
   if(v?.qmap)return norm([...r,v.raw,...v.qmap].join(' '))
   if(v?.czOld){
    const f=data.former.cards.find(a=>a.site===r[7])
    return norm([...r,f.district,f.drawings,f.deposit,f.area,f.other_district_tests].join(' '))
   }
   if(v?.cz||v?.dd){
    const z=data.czech.deposits[v.cz]
    return norm([...r,v.raw,v.dd?.[5],v.dd?.[12],v.dd?.[14],z?.status,z?.minerals,z?.drawings.flat().join(' ')].join(' '))
   }
   if(v?.bp)return norm([r[2],r[3],r[7],r[6],v.bp[6],v.bp[7],r[4],r[5]].join(' '))
   return norm([r[2],r[3],r[9],areaLabel(r),v?.place35?.[0],r[7],r[4],r[5],r[6],r[10],r[11],data.details[r[7]]?.aliases,v?.aliases,v?.pgi&&[v.raw,v.pgi.doc,v.pgi.field,v.pgi.yes?'PL-YIELD':'PL-DASH',v.pgi.archive?'PL-ARCHIVE':'PL-SURVEY',v.pgi.rows.map(a=>'PGI-'+a.group+' STATE-'+a.state).join(' ')].join(' '),v?.clm&&[v.raw,'FAENA-'+v.clm.op+'!','ZONE-'+v.clm.code.slice(0,2),v.clm.kind,v.position,r[8]].join(' '),v?.br&&[v.raw,v.locator,v.position,v.br.face,r[8],v.project,v.rocks,'UF-'+v.area.slice(-2)].join(' '),v?.archive?.note,v?.sampleSite?.note,v?.tt?.facility,v?.mu?.candidate,v?.tl?.description,v?.swiss&&[v.swiss.minerals,v.swiss.theme,v.swiss.ob,v.swiss.ed,v.swiss.bfs],v?.af?.minerals,v?.af&&v.references,v?.nsw&&[v.nsw.map,v.nsw.alt,v.nsw.occurrence,v.nsw.notes.join(' '),v.nsw.products.map(a=>a[1]).join(' '),v.nswMethod,r[8]].join(' '),v?.nsMinerals,v?.ign?.cleabs,v?.ign?.insee,v?.ign?.nature,v?.ign?.detail,v?.ign?.source_ids,v?.nea?.map_key,v?.nea?.model,v?.gaz?.comparison_island,v?.island?.map(t=>t.grid_or_pixel),v?.phosphate?.minerals,v?.phosphate?.deposit_type,v?.phosphate?.mrds,v?.phosphate?.masmils,data.survey86[r[7]]?.note,v?.products,v?.bss,v?.saGrid&&[r[8],v.saOre,v.saHost,v.saDistrict,v.saMajor,v.locator].join(' '),v?.district,v?.oreForm,v?.hostAge,v?.mineralAge,v?.project,v?.target,v?.deposit,v?.raw,v?.locality,v?.sourceRow?[v.uses,v.geode,v.unit,v.ageLow,v.ageHigh,v.locator,v.body,v.references,v.material,v.position,r[8],stateLabel(v,r[6])].join(' '):'',v?.facility&&v.dated,v?.facility?.map(t=>t[3]).join(' '),v?.fields?.map(t=>t[1]).join(' ')].join(' '))
  })
  owner=new Int32Array(rows.length+extra.length)
  vectors=new Float32Array(owner.length*3)
  for(let i=0;i<owner.length;i++){
   const primary=i<rows.length,pt=primary?rows[i]:extra[i-rows.length]
   owner[i]=primary?i:pt[0]
   vectors.set(xyz(primary?pt:pt.slice(1)),i*3)
  }
 }
 async function ready(){
  if(!loading){
   browse.disabled=true;toggle.disabled=true;note.hidden=false;note.textContent=mineInline?'Opening the mine index…':'Loading and checking the mine index…'
   loading=prepare()
  }
  try{await loading;return true}
  catch(err){loading=data=null;toggle.checked=false;note.hidden=false;note.textContent='Could not open the mine index. '+err.message;return false}
  finally{browse.disabled=false;toggle.disabled=false}
 }
 function sameRecords(){
  if(forKey===key)return
  linked=new Map()
  for(const [idx,gangue,name] of active.sites){
   const r=sites[idx]
   if(r[4]==='MRDS')linked.set(String(r[5]),[gangue?'gangue':'ore',name])
  }
  for(const [id,match] of associations.regionalMatches(key))linked.set(id,match)
  forKey=key
 }
 const positionHolds=new Map()
 function select(o){
  sameRecords()
  const exact=o.query.trim().toUpperCase().replace(/^(HJ-\d+)([ABC])$/,(_,a,b)=>a+b.toLowerCase())
  const exactWorking=o.source==='D52'?discLayer.mapped(exact):o.source==='HJZ'?hijazLayer.has(exact):o.source==='DRN'?drinLayer.has(exact):o.source==='TZM'?lakeLayer.has(exact):o.source==='KZO'?temirLayer.has(exact):o.source==='GN'?gaz().lookup.has(exact):o.source==='OSM'?data.osm.byKey.has(exact):landFeed(o.source)?data.tw.byKey.has(exact):Object.hasOwn(data.regional,exact)&&(data.regional[exact].sourceRow||['DDP','CYD','MDQ','HAY','IAA','IAP','NEU','AFR','LMF','BAY','SAX','LBG','KRN','DMF','KRE','SWA','NZA','NZG','CNP','IPP','GIO','GCO','ZAC','ZAD','KML','GSJ','JGR','VGN','BEW','BEF','LTQ','LTP','MXN','MXD','MXB','XMI','XBA','XSA','XDR','MNF','MCA','BMA','MCL','QIN','KBA','KTG','KQS','ROM','SKG','SKP','HRE','SIR','SIQ','SIM','SIC','BTM','BTQ','NZQ','WFM','CZU','CZB','CZO','IOR','TKS','TFA','LOM','CKI','NPM','HEM','YGD','YAU','YAT','YPM','OAM','GMA','NGM','NGP','SWR','SDR','HUP','HUG','NTG','ATI','ATQ','KNO','RAK','SYK','AEQ','AIM','AIQ','KYA','TSR','KQM','KQF','GHM','HKM','CVS','HAR','MCQ','HIL','OBG','TPQ','BPL','OAG','MTO','PYC','MAQ','HAP','JOQ','FQY','BHQ','JMQ','JML','BBQ','PEL','PEH','PEU','PEM','PEN','PEJ','COT','CEB','ANB','RMP','BAQ','NMA','ZBG','MCN','ITQ','EMD','FQC','SGA','PLY','TPX','SZU','SZP','ZAP','BGP','NCM','NCQ','NCR','SMR','MSH','KTR','ARE','GMS','ISP','FKQ','PGI','SLT','CLM','SGB','ASQ','KYQ','BMQ','CLQ','SKN','MSA','INEA','BKO','SHQ','DGGM','GW','CX','EGT','GTK','AXH','DMQ','AQP','AWM','WQC','FOQ','PAC','NPI','QRY','CHQ','AFG','SA','SGU','BFC','BRE','CVC','IGN'].includes(data.regional[exact].source))
  const q=norm(o.query.trim()).split(/\s+/).filter(Boolean)
  // Long bare numbers can be MRDS IDs. Never match a suffix of another inventory's longer ID.
  const number=/^\d{8,}$/.test(exact)?new RegExp('(?:^|[^0-9])'+exact+'(?![0-9])'):null
  const list=[]
  for(let i=0;i<data.rows.length;i++){
   const r=data.rows[i]
   if((o.source==='D52')!==discMark(r)||o.source==='D52'&&!discLayer.passes(r[7],o.kind))continue
   if((o.source==='HJZ')!==hijazMark(r)||o.source==='HJZ'&&!hijazLayer.passes(r[7],o.kind))continue
   if((o.source==='DRN')!==drinMark(r)||o.source==='DRN'&&!drinLayer.passes(r[7],o.kind))continue
   if((o.source==='TZM')!==lakeMark(r)||o.source==='TZM'&&!lakeLayer.passes(r[7],o.kind))continue
   if((o.source==='KZO')!==kz(r)||o.source==='KZO'&&!temirLayer.passes(r[7],o.kind))continue
   if((o.source==='GN')!==gn(r)||o.source==='GN'&&!gnPass(entry(r),o.kind))continue
   if((o.source==='OSM')!==osm(r))continue
   if(landFeed(o.source)!==tw(r))continue
   if(landFeed(o.source)&&o.kind){
    const inside=data.tw.byKey.get(r[7])[5].length
    const cross=data.tw.cross.get(r[7])
    if(o.kind.startsWith('water')&&(!waterView.passes(r[7],o.kind)||o.kind!=='waterPilot'&&(inside||cross?.length||cross===null)))continue
    if(o.kind==='unpaired'&&(inside||cross?.length||cross===null))continue
    if(o.kind==='mutual'&&!cross?.some(pair=>pair[3]))continue
    if(o.kind==='emptyLand'&&inside||o.kind==='hitsLand'&&!inside)continue
   }
   if((o.source==='CZO')!==r[7].startsWith('CZO-'))continue
   if((o.source==='NSO')!==r[7].startsWith('NSO-'))continue
   if(exactWorking&&r[7]!==exact)continue
   if(o.region==='outside'&&(!r[3]||r[3]==='United States'))continue
   if(o.region&&o.region!=='outside'&&(o.region[0]==='@'?o.region.slice(1)!==data.pointCode(r):o.region!==(r[3]||'Unspecified')))continue
   if(o.source&&o.source!==source(r))continue
   if(o.kind.startsWith('bp')){
    const b=data.regional[r[7]]?.bp
    if(!b||(o.kind==='bpClue'?!b[6]:o.kind==='bpYB'?!b[7]:o.kind.slice(2)!==b[0]))continue
   }
   if(o.kind.startsWith('ign')){
    const v=data.regional[r[7]]
    if(!v?.ign||(o.kind==='ignID'?!v.ignNear.some(t=>t[1]==='Source ID'):v.ign.fictif!==(o.kind==='ignCentre')))continue
   }
   if(o.kind.startsWith('survey')){
    const s=data.regional[r[7]]?.survey
    if(!s||(o.kind==='surveyOn'?!s.onsite:o.kind==='surveyOff'?s.onsite:!s.different_primary))continue
   }
   if(o.kind==='pgYield'&&!data.regional[r[7]]?.pgi?.yes)continue
   if(o.kind==='oreRecord'&&!(data.regional[r[7]]?.oreProduction>0)||
      o.kind==='mined'&&!mined(r)||o.kind==='other'&&(!annual(r)||mined(r))||
      o.kind==='annual'&&!annual(r)||o.kind==='reported'&&!data.regional[r[7]]?.series?.length||
      states[o.kind]&&!states[o.kind].includes(r[6]))continue
   if(o.commodity&&!terms[i].includes(o.commodity))continue
   if(o.same&&(!linked.has(r[7])||o.same!=='any'&&!linked.get(r[7])[0].split(' / ').includes(o.same)))continue
   if(q.length&&!q.every(t=>words[i].includes(t)))continue
   if(number&&!number.test(words[i]))continue
   list.push(i)
  }
  return list
 }
 function refresh(){
  note.hidden=!toggle.checked
  if(!toggle.checked||!vectors)return
  if(options.sheet){
   const {key,row}=options.sheet
   note.innerHTML='<span class="mineCount">'+esc(key)+' · Kyrgyzstan</span><br>Entire map sheet · working position unknown<br><button class="inlineButton" id="kgReturn">Inspect licence</button> · <button class="inlineButton" id="kgClear">Clear sheet</button>'
   $('kgReturn').onclick=()=>shelf('kg/'+row)
   $('kgClear').onclick=()=>{options=empty();filters()}
   $('summary').textContent=key+' · 1:100,000 sheet'
   return
  }
  if(options.asm){
   const g=afghanView.group(data).get(options.asm)
   note.innerHTML='<span class="mineCount">'+esc(options.asm)+' · 1 km² survey area</span><br>'+esc(g[0][8])+' · '+esc(g[0][7])+
    '<br>Ring locates the square. Mine positions unknown.<br><button class="inlineButton" id="afReturn">Inspect cell</button> · <button class="inlineButton" id="afClear">Historical records</button>'
   $('afReturn').onclick=()=>afOpen(options.asm)
   $('afClear').onclick=()=>{options={...empty(),source:'AFG'};filters()}
   $('summary').textContent=options.asm+' · Afghan satellite survey'
   return
  }
  const state=JSON.stringify([options,options.same?key:''])
  if(state!==applied){
   result=select(options)
   locations=result.filter(i=>!positionHolds.has(data.rows[i][7]))
   const picked=new Set(locations)
   for(let j=data.rows.length;j<owner.length;j++)if(picked.has(owner[j]))locations.push(j)
   applied=state
  }
  const text=[options.query.trim(),options.region==='outside'?'Outside US':options.region.startsWith('@')?'Map · '+data.areaName(options.region.slice(1)):options.region,
    options.commodity&&commodityNames.find(([v])=>v===options.commodity)[1],
    options.source&&inventories[options.source],options.kind&&(options.source==='D52'?discLayer.tests[options.kind]:options.source==='HJZ'?hijazLayer.tests[options.kind]:options.source==='DRN'?drinLayer.tests[options.kind]:options.source==='TZM'?lakeLayer.tests[options.kind]:options.source==='KZO'?temirLayer.tests[options.kind]:options.source==='GN'?(gnKinds[options.kind]||gaz().features[options.kind]):evidence[options.kind]||landEvidence[options.kind]),options.same&&label(key)+' · '+(options.same==='any'?'same record':options.same)].filter(Boolean).join(' · ')
  const count=fmt(result.length)+(options.source==='D52'||options.source==='HJZ'||options.source==='DRN'||options.source==='TZM'?(result.length===1?' map reference':' map references'):options.source==='KZO'?(result.length===1?' extraction object':' extraction objects'):options.source==='GN'?(result.length===1?' name':' names'):options.source==='OSM'?(result.length===1?' quarry outline':' quarry outlines'):landFeed(options.source)?(result.length===1?' footprint':' footprints'):options.source==='CZO'?(result.length===1?' observation':' observations'):options.source==='NSO'?(result.length===1?' opening':' openings'):result.length===1?' mine record':' mine records')
  note.innerHTML='<span class="mineCount">'+esc(count)+'</span> · '+(esc(text)||'all regions')+
   (options.source==='D52'?options.kind.startsWith('dNI')?'<br>GeoNames · CC BY 4.0 · historical place references. Ugandan symbols and Kapoeta rock stations are separate field layers.':options.kind.startsWith('dVO')?'<br>Historical deposit and project references. Records can overlap. Production and current activity require separate evidence.':options.kind.startsWith('dKI')?'<br>Historical locality labels include towns and regions. Exact workings and current status are unverified.':options.kind==='dLBzone'?'<br>Outlines show possible localities. Labels sit inside cadastral areas. Quarry positions unknown.':options.kind==='dLBcave'?'<br>Cave study location · calcite and inclusion water.':options.kind.startsWith('dIS')?'<br>Historical marks, place names and study areas. Production is unverified at individual points.':options.kind==='dAYfield'?'<br>One survey endpoint and three rock observations.':options.kind==='dTGadit'?'<br>Approximate map symbols. Scale conflict.':options.kind.startsWith('dTG')?'<br>1978 index. Occurrences, thermal features and text leads may lack extraction.':options.kind==='dKHarea'?'<br>Interior reference only. Areas include exploration and applications.':options.kind==='dKHrock'?'<br>JICA mineral localities. Extraction unconfirmed.':options.kind==='dKHmine'?'<br>Approximate operator map symbol. Datum uncertain.':options.kind==='dTHsurvey'?'<br>Basalt concession · approximate grant centre.':options.kind==='dTHplan'?'<br>Application plan · approximate label points only.':options.kind.startsWith('dTH')?'<br>Area references · '+lampangLayer.credit():options.kind.startsWith('dTJ')?(options.kind==='dTJcentre'?'<br>Approximate centres · SRK 2025.':'<br>Area references · '+jilauLayer.credit()):options.kind.startsWith('dPH')?'<br>Philippines · sites, survey symbols and locality references.':options.kind.startsWith('dZA')?'<br>South Africa · parcel interiors. One listing can span several portions.':options.kind.startsWith('dBR')?'<br>Brazil · GPS exposures, not counts of operations.':options.kind.startsWith('dUY')?'<br>'+ (options.kind==='dUYgeo'?'Geode study sites. Seven mine references and ten sample positions.':'DINAMIGE · survey positions, no current operating status.'):'<br>USGS · historical reference positions. Includes prospects and repeated sites.':options.source==='HJZ'?'<br>Historical observations and drill sites. Positions approximate.':options.source==='DRN'?'<br>ASIG · amber historical areas, mint permits. AUB · quarry labels. No mine total.':options.source==='TZM'?'<br>AngloGold · 2025 pit plan. '+lakeData.credit+' · survey boxes show ink.':options.source==='KZO'?'<br>e-Qazyna · register boundaries. Markers are interior labels.':options.source==='GN'?'<br>'+gnCredit()+' · names only':options.source==='OSM'?'<br>'+osmCredit()+' · Geofabrik':landFeed(options.source)?'<br><span style="color:#72e8f5">■</span> '+footprintView.credit(options.source):'<br><span class="mineOld">■</span> USGS &nbsp; <span class="mineRegional">■</span> Regional &nbsp; <span class="mineAnnual">■</span> Annual data')+
   (text?' &nbsp; <button id="mineClear" class="inlineButton">Reset</button>':'')+
   (landFeed(options.source)?'':'<br>Partial coverage · records may repeat.')+
   (result.length<5000&&result.some(i=>positionHolds.has(data.rows[i][7]))?'<br>Disputed positions withheld. Select a record to review.':'')+
   (result.some(i=>data.rows[i][7].startsWith('FOQ-'))?'<br>'+link(data.faroes.terms,'Faroese Environment Agency, Umhvørvisstovan'):'')+
   (result.some(i=>data.regional[data.rows[i][7]]?.survey)?'<br>Source: IPIS – International Peace Information Service vzw':'')
  if($('mineClear'))$('mineClear').onclick=()=>{options=empty();filters()}
  $('summary').textContent=$('summary').textContent.includes('off or empty')?count:$('summary').textContent+' + '+count
 }
 function draw(){
  shown=[]
  if(!toggle.checked||!vectors)return
  if(options.sheet)return recordView.paint(data.tien,options.sheet.key)
  if(options.asm)return afghanView.paint(afghanView.group(data).get(options.asm))
  if(!locations.length)return
  const size=locations.length>5000?5:7,cols=Math.ceil(w/size)+1
  const painted=new Uint8Array(cols*(Math.ceil(h/size)+1))
  // Draw annual data last, with larger squares. Keep all projected points pickable.
  if(options.source==='D52'&&options.kind==='dLBzone')qadishaLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  if(options.source==='D52'&&options.kind.startsWith('dFERos'))koryakLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  else if(options.source==='D52'&&options.kind.startsWith('dFE'))creekLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  if(options.source==='KZO')temirLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  if(options.source==='DRN')drinLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  if(options.source==='TZM')lakeLayer.draw(result,data.rows,ctx,X,Y,Z,x0,y0,R)
  const overlay=['D52','HJZ','DRN','TZM','KZO','GN','OSM','TW','MV'].includes(options.source)
  for(let pass=overlay?3:0;pass<(overlay?4:3);pass++){
   ctx.fillStyle=['#d8a2ff','#8defa1','#ff769f','#72e8f5'][pass]
   const side=[3.3,4.4,6,4.5][pass]+(locations.length<200?3:Math.min(2,zoom/6))
   ctx.strokeStyle='#120b23bb';ctx.lineWidth=1
   ctx.beginPath()
   for(let k=0;k<locations.length;k++){
    const j=locations[k],i=owner[j],b=j*3
    if(marks[i]!==pass)continue
    // At 96 CSS px per nominal inch, R=24,000 places the equator at about 1:1,003,000.
    if(R>24000&&data.rows[i][7].startsWith('AFG-'))continue
    const u=vectors[b],v=vectors[b+1],t=vectors[b+2]
    if(u*Z[0]+v*Z[1]+t*Z[2]<=.005)continue
    const x=x0+R*(u*X[0]+v*X[1]+t*X[2]),y=y0-R*(u*Y[0]+v*Y[1]+t*Y[2])
    if(x<0||x>w||y<0||y>h)continue
    shown.push(j,x,y)
    const cell=Math.floor(y/size)*cols+Math.floor(x/size)
    if(painted[cell]===pass+1)continue
    painted[cell]=pass+1
    ctx.rect(x-side/2,y-side/2,side,side)
   }
   ctx.fill();ctx.stroke()
  }
 }
 function marker(j){
  const i=owner[j],r=data.rows[i]
  const point=j<data.rows.length?r:[...data.extra[j-data.rows.length].slice(1),...r.slice(2)]
  return make(point,2,i)
 }
 function hits(e,radius){
  const hits=[]
  if(!toggle.checked)return hits
  for(let k=0;k<shown.length;k+=3){
   const x=shown[k+1],y=shown[k+2]
   if((x-e.clientX)**2+(y-e.clientY)**2<radius**2)hits.push(Object.assign(marker(shown[k]),{x,y}))
  }
  return hits
 }
 const pacFile=(name,label)=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'+name+'.csv',label)
 const pacTotal=(n,label,plural=label+'s')=>n+' '+(n===1?label:plural)
 const pacNorm=t=>norm(t).replace(/[‘’']/g,'')
 function pacific(area=''){
  const rows=data.pacific
  display('Pacific · quarry records','<div class="mineDirectory atlasAudit">'+
   '<div class="mineActions"><button class="inlineButton" id="pacBack">← Coverage</button><button class="inlineButton" id="pacTu">Tuvatu · Fiji ↗</button>'+pacFile('Pacific-register','Register')+'</div>'+
   '<h3>Which sites can we place?</h3><p>These are dated accounts. Several can describe one working. A supplier, permit or settlement alone cannot locate an excavation. Only reviewed figure markers appear on the globe.</p>'+
   '<div class="mineSelectors pacFields"><select id="pacArea" aria-label="Island group"><option value="">All four areas</option>'+
   [...new Set(rows.map(r=>r.code))].map(c=>'<option value="'+c+'">'+esc(data.areaName(c))+'</option>').join('')+
   '</select><select id="pacFilter" aria-label="Location review"><option value="">All accounts</option><option value="held">Without a pin</option><option value="mapped">Linked to a pin</option></select>'+
   '<input type="search" id="pacQuery" aria-label="Search site, operator or source" placeholder="Try Lauli’i, Q1 or Nishi"></div><small id="pacCount"></small><div id="pacList"></div></div>')
  $('pacArea').value=area
  $('pacBack').onclick=()=>mineResearch.countries(data,returnToMines)
  $('pacTu').onclick=tuvatu
  const render=()=>{
   const text=pacNorm($('pacQuery').value.trim()),code=$('pacArea').value,f=$('pacFilter').value
   const hits=rows.filter(r=>(!code||code===r.code)&&(!f||!!r.site===(f==='mapped'))&&pacNorm(Object.values(r).join(' ')).includes(text))
   $('pacCount').textContent=pacTotal(hits.length,'account')+' · '+hits.filter(r=>!r.site).length+' unplaced · '+pacTotal(new Set(hits.filter(r=>r.site).map(r=>r.site)).size,'mapped record')
   $('pacList').innerHTML=hits.map(r=>'<article><small>'+esc(r.ref+' · '+data.areaName(r.code)+' · '+r.edition)+'</small><strong>'+esc(r.name)+'</strong>'+
    '<p>'+esc(r.observation)+'</p><small>'+esc(r.decision)+'</small>'+link(r.url,r.locator)+compareQuarry(r)+' · '+
    (r.site?'<button class="inlineButton" data-pacsite="'+r.site+'">'+r.site+' · map ↗</button>':'<span class="gold">Unplaced</span>')+'</article>').join('')
  }
  $('pacList').onclick=e=>{if(e.target.dataset.osmKey)return jump(e.target.dataset.osmKey)
   if(e.target.dataset.pacsite)jump(e.target.dataset.pacsite)}
  $('pacQuery').oninput=$('pacArea').onchange=$('pacFilter').onchange=render
  render()
 }
 function islandEvidence(v){
  const book=f=>'<button class="mineAction" data-facility-id="'+esc(f)+'">Yearbook · '+esc(f)+' ↗</button>'
  if(v.tt){
   const t=v.tt
   return '<h4>Mining application · Trinidad and Tobago</h4>'+
    '<small class="gold">The application gives a reference point. A notice alone establishes neither a grant nor production.</small>'+
    attr('Applicant',t.operator)+attr('Grid',t.crs)+attr('East / north · m',t.east_m+' / '+t.north_m)+
    [t,...v.notices].map(r=>'<p>'+link(r.url,r.notice+' · mining '+r.item)+'</p>'+
     (r.note?'<small>'+esc(r.note)+'</small>':'')).join('')+
    (t.comparison?'<h4>Separate licence account</h4>'+link(t.comparison_url,t.comparison)+
     '<small>Operator and locality comparison. The label applies to the report entry. Parcel identity, output and current status remain open.</small>':'')+
    (t.facility?book(t.facility):'')+'<p>'+link(chDocs+'Vugg-Trinidad-notices.csv','All notices and holds')+'</p>'
  }
  if(v.mu){
   const g=v.mu
   return '<h4>St Julien · property survey</h4><small class="gold">'+esc(g.note)+'</small>'+
    attr('Surveyed centre · E / N',g.east_m+' / '+g.north_m+' m')+
    attr('Inferred grid','WGS 84 / UTM 40S · EPSG:'+g.epsg_inferred)+
    link(g.context,'Map key 8 · PDF p. 28')+' · '+link(g.layout,'Quarry area · p. 35')+
    '<p>Possible member of a yearbook group. No one-to-one link.</p>'+book(g.candidate)+
    '<p>'+link(chDocs+'Vugg-St-Julien.csv','Survey reference')+'</p>'
  }
  const t=v.tl
  const points=t.east_north.split(',').map(p=>p.split(' ').map(Number))
  const xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
  const x0=(Math.min(...xs)+Math.max(...xs))/2,y0=(Math.min(...ys)+Math.max(...ys))/2
  const span=Math.max(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))
  const project=([x,y])=>[120+208*(x-x0)/span,120-208*(y-y0)/span].map(a=>a.toFixed(2))
  const dot=project([t.point_e,t.point_n])
  return '<h4>Timor-Leste · '+esc(t.description)+'</h4>'+
   '<small class="gold">Licence geometry only. Commodity, extraction and present activity are unverified.</small>'+
   '<svg id="tlArea" width="240" height="240" viewBox="0 0 240 240" role="img" aria-label="Licence outline and interior map marker. Grid north up.">'+
   '<polygon points="'+points.map(p=>project(p).join(',')).join(' ')+'" fill="#24444c" stroke="#8fe6d4" stroke-width="2"/>'+
   points.map(p=>{const [x,y]=project(p);return '<circle cx="'+x+'" cy="'+y+'" r="2" fill="#8fe6d4"/>'}).join('')+
   '<circle cx="'+dot[0]+'" cy="'+dot[1]+'" r="4.5" fill="#ffdf8d" stroke="#09192a" stroke-width="1.5"/></svg>'+
   '<small>Grid north up · '+t.vertices+' vertex rows · '+span.toFixed(1)+' m longest extent. Gold marks a calculated interior point.</small>'+
   attr('Area in inferred grid',(t.area_m2/10000).toFixed(3)+' ha')+
   attr('Inferred grid','WGS 84 / UTM '+(t.epsg_inferred%100)+'S · EPSG:'+t.epsg_inferred)+
   attr('Company',t.company)+attr('Possible 2022 award numbers',t.possible_2022_numbers)+
   '<small>'+esc(t.note)+'</small><p>'+link(t.awards_url,'Table 26 · ten awards')+' · '+
   link(chDocs+'Vugg-Timor-areas.csv','All seven outlines')+'</p>'+book('TLS0002')
 }
 function workingEvidence(v,id){
  const u=data.followup
  if(v.arctic){
   const p=v.arctic,a=v.archive
   return '<h4>Svalbard · geological survey</h4>'+
    '<small class="gold">The map class is historical. It cannot establish current activity or a safe entrance.</small>'+
    attr('GEO_CODE · accuracy label',p.code+' · '+p.accuracy+' · no measured error given')+
    attr('UTM 33N · east / north',p.east+' / '+p.north)+attr('Material evidence',p.basis)+
    (p.decision!=='inside'?'<small class="gold">The reference mark misses the generalized land polygon. Both coordinate exports agree. Shoreline unresolved.</small>':'')+
    (a?'<h4>Archive · district history</h4><p>'+esc(a.note)+'</p>'+link(a.url,a.source+' · paragraphs '+a.paragraphs)+' · '+
     link(chDocs+'Vugg-Arctic-history.csv','Passage register'):'')+
    '<p>'+link(chDocs+'Vugg-Arctic.csv','208 symbols reviewed')+'</p>'+
    link('https://npolar.no/',u.credit)+' · '+link(u.licence,'CC BY 4.0 · selected and transformed')
  }
  const q=v.sampleSite
  return '<h4>Published sampling locality</h4><p>'+esc(q.note)+'</p>'+
   attr('Grid · metres',q.east+' E / '+q.north+' N')+attr('Assumed reference system','EPSG:'+q.assumed_epsg)+
   (id==='QRY-55'?'<p>Independent of the restricted Malta quarry service. No specific link to a yearbook group.</p>'+
    '<details><summary>Why two other locations stay off the map</summary>'+u.quarry.filter(r=>!r.site).map(r=>
     attr(r.name,r.note)+link(r.url,r.locator)).join('')+'</details>':
    '<p>Table 5 reports quartz and feldspars with minor phases in fine granite. These describe an aggregate sample.</p>'+link(q.url.replace('#page=16','#page=4'),'Stockpile account · p. 94'))+
    '<p>'+link(chDocs+'Vugg-Quarry-samples.csv','Check the conversions')+'</p>'
 }
 function trepca(){
  const u=data.followup,samples=[...new Set(u.fluid.map(r=>r.sample))]
  const interval=(r,k)=>r[k+'_low']===''?'—':r[k+'_low']+' to '+r[k+'_high']
  const pair=(a,b)=>'<small>'+esc(a)+'</small><strong>'+esc(b)+'</strong>'
  const go=(key,text)=>'<button class="inlineButton" data-tr="'+key+'">'+esc(text)+' ↗</button>'
  display('Trepča · fluids in a breccia pipe','<div class="mineDirectory atlasAudit">'+
   '<div class="mineActions">'+go('10134225','Trepca · MRDS')+go('10073167','Stari Trg Mine · MRDS')+go('10304138','Stari Trg · MRDS')+'</div>'+
   '<p>Three reference records give different positions. No coordinate identifies a sampled level. The GeoNames area 830463 stays unplaced. The source labels and the Kosovo map unit remain distinct.</p>'+
   '<h3>What passed through the calcite?</h3><p>At the main pipe contact, two groups in the same sample have sharply different salinities. Compare them with later overprints and other hosts.</p>'+
   '<label for="trSelect">Sample or pooled group </label><select id="trSelect"><option value="">All 15 populations</option>'+
   samples.map(s=>'<option>'+esc(s)+'</option>').join('')+'</select>'+
   '<div class="trLegend">Salinity · wt% NaCl equivalent · shared scale 0–30</div><div id="trGroups"></div>'+
   '<p class="gold">These are ranges. Endpoints cannot be paired. Th is homogenization temperature, without pressure correction. Salt proportions are thermal estimates of NaCl / (NaCl + CaCl₂) by mass. No complete fluid recipe follows.</p>'+
   '<p>Strmić Palinkaš et al. (2016) · Linkam THMS 600. Reported precision ±2 °C for Th and ±0.2 °C between −60 and +10 °C.</p>'+
   link(u.fluid[0].url.split('#')[0]+'#page=7','Methods · p. 127')+' · '+link(chDocs+'Vugg-Trepca.csv','Population register')+
   '<h3>Carbonates after sphalerite</h3><p>Level X · Table 3. Isotopes refer to the carbonate, not trapped water. The T6 series have no verified join to the populations above.</p>'+
   '<div id="trGrowth">'+u.order.map(r=>'<article><strong>'+esc(r.sample+' · '+r.earlier+' → '+r.later)+'</strong>'+
   (r.carbonate_d13C_permil_VPDB!==''?'<p>δ¹³C '+r.carbonate_d13C_permil_VPDB+'‰ V-PDB · δ¹⁸O '+r.carbonate_d18O_permil_VSMOW+'‰ V-SMOW</p>':'')+
   '<small>'+esc(r.note)+'</small>'+link(r.url,r.locator)+'</article>').join('')+'</div>'+
   link(chDocs+'Vugg-Trepca-growth.csv','Growth and isotope observations')+'</div>')
  function render(){
   $('trGroups').innerHTML=u.fluid.filter(r=>!$('trSelect').value||r.sample===$('trSelect').value).map(r=>{
    const a=r.wt_NaCl_eq_low,b=r.wt_NaCl_eq_high
    return '<article><strong>'+esc(r.sample+' · '+r.population)+'</strong><small>'+esc(r.host+' · '+r.setting)+'</small>'+
     (a===''?'<small class="gold">No numerical salinity</small>':'<div class="trAxis" aria-hidden="true"><span class="trBar" style="left:'+a/30*100+'%;width:'+(b-a)/30*100+'%"></span></div>')+
     '<div class="worldTotals"><div>'+pair('wt% equivalent',interval(r,'wt_NaCl_eq'))+'</div><div>'+pair('Th · °C',interval(r,'th_C'))+'</div><div>'+pair('Salt ratio · %',interval(r,'NaCl_fraction_pct'))+'</div></div>'+
     '<small>'+esc(r.note)+'</small><details><summary>'+esc(r.id)+' · thermal observations and limits</summary>'+
     '<p>Ice melting · '+interval(r,'ice_C')+' °C<br>Hydrohalite melting · '+interval(r,'hydrohalite_C')+' °C</p>'+
     '<small class="gold">'+esc(r.qualification)+'</small>'+link(r.url,r.locator)+'</details></article>'
   }).join('')
  }
  $('trSelect').onchange=render
  $('trGroups').parentElement.querySelectorAll('[data-tr]').forEach(b=>b.onclick=()=>jump(b.dataset.tr))
  $('trSelect').value='T3a'
  render()
 }
 function swissCard(v,id){
  const t=v.swiss,a=data.alpine
  const sibling=(title,ids)=>!ids?'':'<small>'+esc(title)+'</small>'+ids.split(' ').map(k=>
   '<button class="mineAction" data-swiss="'+esc(k)+'">'+esc(data.regional[k].name+' · '+data.regional[k].swiss.theme)+' ↗</button>').join('')
  return '<h4>Switzerland · '+esc(t.theme)+'</h4>'+
   (id==='CHQ-80149'?'<p>Specimen extraction since 1958 as reported in 2018. The metal group is a geological classification. The study rules out commercial metal extraction.</p>'+
    '<button class="mineAction" id="chFluids">Quartz · the altered inclusion ↗</button>'+
    link(a.quarry,'Raber & Roth · §1')+' · '+link(a.geotope,'Geotope 096 · p. 1'):'')+
   '<small class="gold">Source snapshot · '+esc(t.item_date)+'. Status can be historical. Materials and associated species do not establish sale or recovery.</small>'+
   attr('Municipality · January 2026',v.area+' · BFS '+t.bfs+' · canton '+t.canton)+
   attr('Object / extraction ID',(t.ob||'—')+' / '+(t.ed||'—'))+
   attr('Published status and method',[t.status,t.method].filter(Boolean).join(' · '))+
   attr('LV95 · metres east / north',t.east+' / '+t.north)+attr('Extraction perimeter · ID then geometry',t.perimeter)+
   (t.perimeter?link(chDocs+'Vugg-Swiss-perimeters.csv','Perimeter audit'):'')+
   (t.related||t.coincident?'<p>Related records can represent multiple faces or materials. No identity inferred.</p>':'')+
   sibling('Same object number',t.related)+sibling('Same metre cell',t.coincident)+
   (t.minerals?'<details><summary>Minerals reported here</summary><p>'+esc(t.minerals)+'</p></details>':'')+
   (t.object_url?link(t.object_url,'Published object link')+' · ':'')+link(chDocs+'Vugg-Swiss.csv','All 2,562 features')+
   '<small>'+esc(a.credit)+'</small>'
 }
 const chDocs='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 function alpineStudy(){
  const a=data.alpine
  display('Lengenbach · a cavity used twice','<div class="mineDirectory atlasAudit"><div class="mineActions">'+
   '<button id="chBack" class="inlineButton">← Specimen quarry</button>'+link(chDocs+'Vugg-Lengenbach.csv','All observations')+'</div>'+
   '<h3>When does an inclusion date the fluid?</h3>'+
   '<p>Stalder studied about 100 measurements across three quartz crystals at Lengenbach. The quarry marker gives locality context. No face, pocket or individual analysis ID is known.</p>'+
   '<div class="worldTotals"><div><strong>Type 1</strong><small>5–22 wt% NaCl equivalent</small></div><div><strong>Type 2</strong><small>Halite cube · no salinity assigned</small></div><div><strong>Type 3</strong><small>160–240 °C homogenization</small></div></div>'+
   '<p id="chRelation">In figure 4d the shape and position point to type 1, but the contents resemble type 3. The author infers that later fluid modified this cavity. Types 1 and 2 grade into each other. The numbering alone gives no three-step growth sequence.</p>'+
   '<small class="gold">Population ranges cannot reconstruct a complete broth or be paired into individual inclusions. The type 3 salinity sentence omits the percent basis.</small>'+
   '<div id="chRows">'+a.readings.map(r=>'<article><strong>'+esc(r.field+' · '+r.population)+'</strong>'+
    (r.unit?'<p>'+esc((r.low!==''?r.low+'–':r.high!==''?'up to ':'')+r.high+' '+r.unit)+'</p>':'')+
    '<p>'+esc(r.observation)+'</p><small class="gold">'+esc(r.limit)+'</small><small>'+esc(r.method)+'</small>'+
    link(r.source,'Stalder 1976 · p. '+r.page+' · '+r.locator)+'</article>').join('')+'</div>'+
    link(a.readings[0].doi,'Original article · Persée')+'</div>')
  $('chBack').onclick=()=>jump('CHQ-80149')
 }
 function shelf(tab){
  recordView.open(data,tab,jump,directory,row=>{
   const key=data.tien.rows.find(r=>r[0]+'/'+r[1]===row)?.[9]
   if(!key)return
   const [a,b,c,d]=data.tien.sheets[key]
   modal.close()
   associations.change('')
   $('occ').checked=$('water').checked=false
   options={...empty(),sheet:{key,row}}
   toggle.checked=true
   if(small())fold(true)
   orient((a+c)/2,(b+d)/2);zoom=36;filters()
  })
 }
 function afOpen(id){
  afghanView.card(data,id,directory,g=>{
   const ring=g[0][13]
   modal.close()
   associations.change('')
   $('occ').checked=$('water').checked=false
   options={...empty(),source:'AFG',asm:g[0][1]}
   toggle.checked=true
   if(small())fold(true)
   orient(...[0,1].map(i=>ring.reduce((a,p)=>a+p[i]/4,0)))
   zoom=36
   filters()
  },jump)
 }
 function brokenHill(){
  const events=data.brokenHill
  display('Broken Hill · level 16','<div class="mineDirectory atlasAudit">'+
   '<div class="mineActions"><button class="inlineButton" id="bhBack">← Southern Operations</button>'+link(events[0].doi,'Carr et al. 2008')+
   ' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Broken-Hill.csv','Evidence table')+'</div>'+
   '<h3>A vein younger than the ore</h3><p>A lead-bearing vein cuts a pegmatite at the NBHC mine. The shaft marker locates the operation. The sample came from about 700 m underground.</p>'+
   '<p>These quartz inclusions record later fluids. A spot analysis can include salt, solid crystals, host quartz and coating. It cannot supply a dissolved lead concentration.</p>'+
   '<details><summary>Methods and access</summary><p>Heating and cooling on a USGS-design stage. Reported reproducibility ±1 °C. SEM–EDS examines opened cavities. BSE images help distinguish bright phases. Source review uses indexed text and figure captions. Individual table cells remain unverified.</p>'+
   link(events[0].reading,'PDF archive reference · access varies')+'</details>'+
   '<div class="mineSelectors"><select id="bhFilter" aria-label="Vein observation"><option value="">All evidence</option>'+
   [...new Set(events.map(t=>t.event))].map(t=>'<option>'+esc(t)+'</option>').join('')+'</select></div><div id="bhList"></div></div>')
  $('bhBack').onclick=()=>jump('NSW-181600')
  const render=()=>{
   const f=$('bhFilter').value
   $('bhList').innerHTML=events.filter(t=>!f||t.event===f).map(t=>'<article><small>'+esc(t.event+' · '+t.method)+'</small>'+
    '<strong>'+esc(t.observation)+'</strong>'+(t.value?'<p class="gold">'+esc(t.value+' '+t.units)+'</p>':'')+
    '<p>'+esc(t.qualification)+'</p><small>'+esc(t.locator)+'</small></article>').join('')
  }
  $('bhFilter').onchange=render
  render()
 }
 function tuvatu(){
  const {fluids,timeline}=data.regional['PAC-7'].fj
  display('Tuvatu · trapped fluids','<div class="mineDirectory atlasAudit">'+
   '<div class="mineActions"><button class="inlineButton" id="tuMine">← Mine</button>'+link(fluids[0].url,'Table 5')+' · '+pacFile('Tuvatu-inclusions','Data')+'</div>'+
   '<h3>From apatite to the main gold event</h3><p>Scherbarth &amp; Spry (2006) infer cooling and dilution. Explore each host separately. Stage 3 quartz spans two fluid assemblages. Fluorite has no assigned stage.</p>'+
   '<details><summary>Read the measurements</summary><p>USGS gas-flow stage. Te is eutectic temperature, Tm melting temperature and Th homogenization temperature. The authors give ±0.5 °C for freezing and ±0.2 °C for heating. Parentheses count measurements. A line can group many inclusions. Never pair the endpoints of different ranges.</p>'+
   '<p>Salinity is reported as NaCl equivalent. It cannot establish individual ion concentrations or a complete broth. A blank means unreported. Type 1 is liquid-rich, 2 vapor-rich and 3 has daughter crystals.</p>'+
   link(fluids[0].url.replace('#page=17','#page=16'),'Figs. 14–15')+' · '+pacFile('Tuvatu-stages','Stage register')+'</details>'+
   '<div class="mineSelectors pacFields"><select id="tuStage" aria-label="Growth stage"><option value="">All stages</option>'+
   timeline.map(s=>'<option value="'+s.stage+'">'+esc(s.stage+' · '+s.event)+'</option>').join('')+'</select>'+
   '<select id="tuMode" aria-label="Inclusion population"><option value="">All lines</option><option value="p">Primary only</option><option value="salt">Salinity given</option><option value="flags">Review notes</option></select>'+
   '<input type="search" id="tuFind" aria-label="Sample, vein or mineral" placeholder="Try 00TV-134bF or sphalerite"></div>'+
   '<div id="tuHistory"></div><small id="tuCount"></small><div id="tuList"></div></div>')
  $('tuMine').onclick=()=>jump('PAC-7')
  const render=()=>{
   const sel=$('tuStage').value,mode=$('tuMode').value,q=norm($('tuFind').value.trim())
   const stage=timeline.find(r=>r.stage===sel)
   $('tuHistory').innerHTML=stage?'<p>'+esc(stage.interpretation)+'</p>'+link(stage.url,'Source for stage assignment'):''
   const hits=fluids.filter(r=>(!sel||sel===r.stage)&&norm([r.sample,r.host,r.vein].join(' ')).includes(q)&&
    (!mode||(mode==='salt'?r.salinity_wt_pct_NaCl_equiv:mode==='flags'?r.flags:/, p[56]?$/.test(r.type_origin))))
   $('tuCount').textContent=pacTotal(hits.length,'line')+' · '+pacTotal(new Set(hits.map(r=>r.sample)).size,'sample')+' · '+pacTotal(hits.filter(r=>r.salinity_wt_pct_NaCl_equiv).length,'salinity','salinities')
   $('tuList').innerHTML=hits.map(r=>{
    const [n,g]=r.type_origin.split(', ')
    const type=n?'Type '+n+' · '+({p:'primary',p5:'primary ⁽⁵⁾',p6:'primary ⁽⁶⁾',ps:'pseudosecondary',s:'secondary','s?':'secondary?'})[g]:'Type and origin absent'
    const temps=['Te','Tm','Th'].filter(k=>r[k+'_C']).map(k=>k+' '+r[k+'_C']+' °C').join(' · ')
    return '<article><small>'+esc('Table 5 · line '+r.row+' · stage '+r.stage+' · '+r.vein)+'</small><strong>'+esc(r.sample+' · '+r.host)+'</strong>'+
     '<small>'+esc(type)+'</small><p>'+esc(r.salinity_wt_pct_NaCl_equiv?r.salinity_wt_pct_NaCl_equiv+' wt% NaCl equiv.':'Salinity unreported')+'<br>'+esc(temps)+'</p>'+
     (r.flags?'<small class="gold">'+esc(r.flags)+'</small>':'')+'</article>'
   }).join('')
  }
  $('tuFind').oninput=$('tuStage').onchange=$('tuMode').onchange=render
  render()
 }
 const attr=(name,value)=>value?'<small>'+esc(name)+'</small><p>'+esc(value)+'</p>':''
 function citation(id){
  const [source,urls]=data.references[id]
  const links=urls.split(/\s+;\s+/).filter(u=>/^https?:\/\/[^\s"<>]+$/i.test(u))
  return '<small>'+esc(id)+' · '+esc(source)+'</small>'+links.map((u,i)=>link(u,'Source report'+(links.length>1?' '+(i+1):''))).join(' ')
 }
 function referencesFor(id){
  const ph=id.startsWith('PH-')
  if(!ph&&!/^\d+$/.test(id))return ''
  const matches=data.phLinks.filter(t=>ph?t.site===id:t.dep_id===id)
  if(!matches.length)return ''
  return '<details id="phCompare" open><summary>USGS identifier check · '+matches.length+'</summary>'+
    '<small class="gold">A shared reference can point to a plant, a district or a conflicting locality. Distances compare the original coordinates. Keep the records separate.</small>'+
    matches.map(t=>{
     const peer=ph?(t.public_mrds==='yes'?t.dep_id:''):t.site
     const label=ph?[t.mrds_name,t.country,t.status].filter(Boolean).join(' · '):'Deposit '+t.deposit+' · '+t.workbook_name
     const loc=t.raw_km!==''?' · '+fmt(Math.round(t.raw_km*10)/10)+' km':''
     return '<p>'+esc(label||t.decision)+'</p><small>'+esc('B sheet '+t.column+t.workbook_row+' · '+t.token+' → '+(t.dep_id?'MRDS '+t.dep_id+' · '+t.field+' '+t.identifier:t.decision)+loc)+'</small>'+
       (peer?'<button class="mineAction" data-ph-peer="'+esc(peer)+'">Inspect '+esc(peer)+' ↗</button>':
         (t.dep_id?'<small>Linked record off map</small>':''))+
       (ph&&t.url?link(t.url,'MRDS source'):'')
    }).join('')+
    link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-phosphate-links.csv','Review all identifier checks')+'</details>'
 }
 function wunu(){
  const raw=data.wunu
  const units={C:'carbonic',S:'daughter mineral',L:'liquid rich',V:'vapour rich'}
  const range=(rows,key)=>{
   const v=rows.map(t=>Number(t[key]))
   const lo=Math.min(...v),hi=Math.max(...v)
   return lo===hi?String(lo):lo+'–'+hi
  }
  const counts=[
   ['early Mo','C','The prose gives 4.1–6.4 °C for clathrate melting. These numbers fall in the salinity column. Keep both readings open.'],
   ['early Mo','L','The text gives Th up to 570 °C. Every listed Th is 560 °C.'],
   ['late Mo','V','The text gives a maximum of 22.5 wt%. The table reaches 22.2.'],
   ['late Mo','L',''],
   ['late Mo','S',''],
   ['Cu','V','The prose gives 400–450 °C and 7.2–20.1 wt%. The tabulated range differs.'],
   ['Cu','L','The prose gives a minimum of 11.2 wt%. The table reaches 6.4.'],
   ['Cu','S','The prose gives minimum Th and daughter melting of 244 °C. The table minima are 265.5 and 192.5 °C.']
  ]
  const panels=counts.map(([stage,type,note])=>{
   const list=raw.filter(t=>t.stage.startsWith(stage+' ')&&t.type===type)
   return '<details class="phStudy wuGroup"><summary>'+esc(stage+' · '+type+' · '+units[type]+' · '+list.length+' rows')+'</summary>'+
    '<p>'+esc(range(list,'Th_C')+' °C · '+range(list,'wt_pct_NaCl_eq')+' wt% NaCl eq.')+'</p>'+
    (note?'<small class="gold">'+esc(note)+'</small>':'')+
    list.map(t=>'<small><b>'+esc(t.sample)+' · row '+t.table_row+'</b><br>'+
      esc(t.size_um+' µm · Th '+t.Th_C+' °C · '+t.wt_pct_NaCl_eq+' wt%')+'<br>'+
      esc((t.Tm_ice_C?'Ice '+t.Tm_ice_C:(type==='C'?'Clathrate ':'Daughter ')+t.Tm_s_or_clathrate_C)+' °C')+
      (t.first_identical_row?' · same values as row '+t.first_identical_row:'')+'</small>').join('')+'</details>'
  }).join('')
  return '<p class="mineRegional">Quartz · Lu et al. 2023</p>'+
   '<small>220 table rows · 43 sample labels · THMS600 microthermometry. Th denotes final homogenization. Salinity is NaCl equivalent. Two rows repeat earlier values. Individual trapping times are unresolved.</small>'+
   '<small class="gold">Compare the groups with §5.2. Several ranges conflict. The 2003 survey’s 51 wt% has no sample key. No measured broth follows from this comparison.</small>'+
   panels+link(raw[0].url,'Supplement 1 · original DOCX')+' · '+
   link('https://doi.org/'+raw[0].doi,'Article and figures')+' · '+
   link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Wunugetushan.csv','Cell register')
 }
 function frenchEvidence(v,id){
  const a=v.ign, f=data.french, base='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-IGN'
  let h=''
  if(a){
   const map=v.ignMap
   h+='<p class="mineRegional">'+esc(id+' · '+a.nature+' · '+a.insee)+'</p>'+
    (map?'<svg id="ignMap" role="img" aria-label="North up map of the activity zone with the atlas position marked" viewBox="0 0 220 150" style="display:block;width:100%;max-width:300px;background:#09242d">'+
        '<path d="'+esc(map.shape)+'" fill="#29736a" stroke="#84e1c9" fill-rule="evenodd"/>'+
        '<circle cx="'+map.pin[0]+'" cy="'+map.pin[1]+'" r="3.8" fill="#ffdb83" stroke="#07151c"/></svg>'+
        '<small>North up · map width '+esc(map.width)+' m · '+Number(a.extent_m2).toLocaleString('en-US')+' m² mapped. This boundary can include several workings.</small>':
        '<small class="gold">Approximate reference only. IGN flags the shape as a placeholder. No footprint or area inferred.</small>')+
    attr('IGN category',a.detail||a.nature)+attr('Commodity basis',a.basis)+attr('Object state',a.state)+
    '<small class="gold">Object state does not establish production. '+(a.detail.startsWith('Ancienne')&&a.state==='En service'?'The historic subtype and service flag coexist.':'')+'</small>'+
    attr('Acquisition',a.acquisition)+attr('Source ID',a.source_ids)+attr('Mapping source',a.sources)+
    attr('Record updated',a.modified?.slice(0,10))+attr('Confirmation field',a.confirmed?.slice(0,10))
   const checked=f.boundaries[id]
   if(checked)h+='<p class="mineRegional">Municipal boundary check</p>'+
     '<small>'+esc(checked.commune+' · '+checked.distance_to_edge_m+' m inside the commune. The simplified world map '+(checked.map_code?'assigns '+checked.map_code:'misses this point')+'.')+'</small>'+
     link(base+'-boundaries.csv','Check the boundary tests')
   if(id==='IGN-73939889'){
    const t=f.turbie
    h+='<p class="mineRegional">La Turbie, France · A347</p>'+
     '<small class="gold">The permit places the quarry in France. The operator’s registered office is in Monaco.</small>'+
     '<svg id="turbieMap" role="img" aria-label="La Turbie zone, cadastral parcels and the two references in A347" viewBox="0 0 220 150" style="display:block;width:100%;max-width:320px;background:#09242d">'+
     '<path d="'+esc(t.foot.shape)+'" fill="#29736a" fill-rule="evenodd" stroke="#84e1c9"/>'+
     t.lots.map(([n,d])=>'<path d="'+esc(d)+'" fill="'+(n==='347'?'#986942':'none')+'" stroke="#f8dbb0" stroke-width=".55" fill-rule="evenodd"/>').join('')+
     '<circle cx="'+t.held[0]+'" cy="'+t.held[1]+'" r="3.3" stroke="white" fill="none"/>'+
     '<circle cx="'+t.foot.pin[0]+'" cy="'+t.foot.pin[1]+'" r="3.3" fill="#ffdb83"/></svg>'+
     '<small>IGN marker in gold · 2019 ICPE reference in white. Both fall in parcel A347. The older reference 0064.01566 lacks precision and stays off the globe.</small>'+
     '<p>'+t.overlap+'% of the mapped zone overlaps the 31 whole parcels. Only parts of some lots are authorized. The 25.4823 ha permission also covers unnumbered ground.</p>'+
     link(t.order+'#page=11','2023 operator and site')+link(t.order+'#page=13','Limestone and parcels')+link(t.order+'#page=72','Annex 1 · actual limits')+
     link(base+'-Turbie.csv','Etalab cadastre · July 2023 comparison')
   }
   const notes=f.studies.filter(t=>t.site===id)
   if(id==='IGN-97822497')h+=lucette(f,base)
   if(notes.length)h+='<p class="mineRegional">Local evidence · '+notes.length+' notes</p>'+
    notes.map(t=>'<details class="phStudy"'+(notes.length<5?' open':'')+'><summary>'+esc(t.kind+' · '+t.subject)+'</summary>'+
       '<p>'+esc(t.evidence)+'</p><small class="gold">'+esc(t.limit)+'</small>'+link(t.source,t.locator)+'</details>').join('')+
    link(base+'-studies.csv','Evidence notes and page fingerprints')
   h+='<details class="phStudy"><summary>IGN source and fingerprint</summary><small style="overflow-wrap:anywhere">'+esc(a.feature_sha256)+'</small>'+
    link(base+'.csv','All decisions')+link('https://www.data.gouv.fr/datasets/bd-topo-r','IGN BD TOPO® · Licence Ouverte 2.0')+
    link('https://data.geopf.fr/annexes/ressources/documentation/DC_BDTOPO_3-5.pdf#page=24','IGN geometry rules')+'</details>'
  }
  if(v.ignNear?.length){
   h+='<p class="mineRegional">Compare IGN and quarry registers</p><small>Only “Source ID” shares an administrative reference. Location alone cannot identify an operation. Distances use a mapped zone or a placeholder centre.</small>'
   for(const [peer,kind,m,inside] of v.ignNear){
    const p=data.regional[peer]
    h+='<button class="mineAction" data-ph-peer="'+esc(peer)+'">'+esc(peer+' · '+kind+' · '+(inside?'within zone':m?m+' m':'<1 m'))+' ↗</button>'+
      '<small>'+esc(p.name)+'</small>'
   }
   h+=link(base+'-links.csv','All comparisons within 100 m and ID links')
  }
  return h
 }
 function lucette(f,base){
  const src=(t,label)=>link(t.source,label+' · PDF '+t.pdf_page)
  let h='<p class="mineRegional">Georges vein · quartz · 2017</p>'+
   '<small>BRGM collection · 17 representative inclusions. Raman gas composition and bulk values have different denominators. Quartz generation is unresolved per row.</small>'+
   '<p>L8-1.2 · CO₂ in gas 99.7 mol% · bulk CO₂ 4.1 mol%</p>'+
   '<small class="gold">Original signs retained. A blank is shown as —. n.o. means not observed. n.d. has no numeric assignment. L1-2.2.7 sums to 97 mol% in the gas columns. L8-3.7 disagrees with the summary range.</small>'
  for(const [family,title] of [['Lc-w','Three phases'],['Lw-c','Two phases'],['Lc','Carbonic']]){
   const group=f.Raman.filter(t=>t.family===family)
   h+='<details class="phStudy ignGas"><summary>'+title+' · '+family+' · '+group.length+'</summary>'
   for(const t of group)h+='<p>'+esc(t.sample+' · row '+t.row)+'</p>'+
     attr('Raman gas · mol %','CO₂ '+t.volatile_CO2+' · N₂ '+t.volatile_N2+' · CH₄ '+t.volatile_CH4)+
     attr('Bulk · mol %','H₂O '+t.bulk_H2O+' · CO₂ '+t.bulk_CO2+' · N₂ '+t.bulk_N2+' · CH₄ '+t.bulk_CH4+' · NaCl '+t.bulk_NaCl)+
     attr('Melting · °C','CO₂ '+(t.Tm_CO2_C||'—')+' · Ice '+(t.Tm_ice_C||'—')+' · Clathrate '+(t.Tm_clathrate_C||'—'))+
     attr('Th CO₂ · °C',t.Th_CO2_C||'—')+attr('Final event',t.thermal_event+(t.Th_column_C&&t.Th_column_C!=='n.o.'?' · '+t.Th_column_C+' °C':''))+
     attr('Density',t.density_g_cm3+' g/cm³')
   h+=src(group[0],'Pochon · Table 4.2')+'</details>'
  }
  h+=link(base+'-Raman.csv','Sample cells and qualifiers')+'<p class="mineRegional">Separate collections · 2023</p>'+
    '<small class="gold">No crosswalk to the BRGM samples. Table 1 and §6.1 swap the 305 and 312 °C host assignments. Table 2 reports mol% but every H₂O + CO₂ pair sums to 1.00. Units unresolved.</small>'+
    '<details class="phStudy" id="ignTemps"><summary>Quartz, scheelite and stibnite · 10 groups</summary>'
  for(const t of f.thermal){
   const show=k=>t[k+'_n']==='-'?'—':t[k+'_C']+' °C · n='+t[k+'_n']
   h+='<p>'+esc(t.phase+' · '+t.method)+'</p>'+attr('Ice',show('Tm_ice'))+attr('Clathrate',show('Tm_clathrate'))+
    attr('Th CO₂',show('Th_CO2'))+attr('Th',show('Th'))+attr('Conflict',t.caution)
  }
  h+=src(f.thermal[0],'Table 1')+link(base+'-thermal.csv','Counts and temperatures')+'</details>'+
    '<details class="phStudy" id="ignBulk"><summary>5 quartz rows · check the salinity calculation</summary>'+
    '<small>Estimates from microthermometry. Replayed from printed ice temperatures. Clathrate formation may raise apparent salinity. L5 homogenization values use a different inclusion family.</small>'
  for(const t of f.bulk)h+='<p>'+esc(t.sample+' · stage '+t.stage)+'</p>'+attr('Th',t.Th_C+' °C · '+t.Th_basis)+
    attr('Bulk as printed','H₂O '+t.H2O+' · CO₂ '+t.CO2)+attr('Ice',t.Tm_ice_C+' °C')+
    attr('NaCl equivalent',t.salinity_wt_pct_NaCl+' wt% · calculated '+Number(t.ice_replay).toFixed(4))+
    (t.rounded_match?'':'<small class="gold">Rounding differs. Above the 5 wt% limit stated in §6.2.</small>')
  return h+src(f.bulk[0],'Table 2')+link(f.bulk[0].formula,'Bodnar equation in BGS report')+link(base+'-bulk.csv','Inputs and calculations')+'</details>'
 }
 function surveyEvidence(v,id){
  const base='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
  let html=''
  if(v.nea){
   const a=v.nea,placer=a.entry[0]==='P'
   const xls=a.source.replace(/\.txt$/,'.xls')
   const refs='https://pubs.usgs.gov/of/2003/of03-220/TEXT_FILES/'+(placer?'placer':'lode')+'_references.pdf'
   html+='<p class="mineRegional">'+esc(id+' · OF 03-220 · '+a.map_key)+'</p>'+
    '<small class="gold">'+(placer?'Placer district · may include many operations.':'Deposit scale · individual pits unresolved.')+
    ' Listed commodities can include unrecovered material. The survey predates the present day.</small>'+
    attr('Original angles',a.latitude_dms+' · '+a.longitude_dms)+attr('Major · source notation',a.major)+attr('Minor · source notation',a.minor)+
    (a.note?'<small class="gold">'+esc(a.note)+'</small>':'')+
    '<details class="phStudy neaSource"><summary>Verify this decision · line '+a.line+'</summary>'+
    attr('Evidence',a.decision)+attr('Text match',a.hit_term?'“'+a.hit_term+'” · field '+a.hit_field+' · offset '+a.field_offset:'')+
    attr('Source label',a.country)+attr('References',a.references)+
    '<small>Summary length · '+a.summary_text_chars+' characters in text and '+a.summary_xls_chars+' in the workbook. Check the longer account.</small>'+
    link(a.source,'Tab-delimited text')+' · '+link(xls,a.sheet+' · row '+a.xls_row)+' · '+link(refs,'Bibliography')+
    '<p>'+link(base+'NE-Asia.csv','All 1,765 decisions')+'</p></details>'
  }
  if(v.gaz){
   const g=v.gaz
   html+='<p class="mineRegional">'+esc(id+' · '+g.feature+' · '+g.label)+'</p>'+
    '<small class="gold">Named feature only. The label cannot establish operation, output or a unique mine. The modification date belongs to the gazetteer.</small>'+
    attr('Material evidence',g.material?g.material+' · '+g.basis:'No commodity inferred')+
    attr('Island comparison',g.comparison_island?g.comparison_island+' · same gazetteer, ID '+g.island_id:'')+
    '<small>'+esc(g.country+'.txt · line '+g.line+' · modified '+g.modified)+'</small>'+
    link(g.source,'GeoNames extract')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+
    '<p>'+link(base+'gazetteer.csv','Decisions')+' · '+link(base+'gazetteer-coverage.csv','73 extracts checked')+'</p>'
  }
  for(const item of data.neaStudies.filter(t=>t.site===id))
   html+='<details class="phStudy" open><summary>'+esc(item.material)+'</summary><p>'+esc(item.evidence)+'</p><small class="gold">'+esc(item.limit)+'</small>'+link(item.url,item.locator)+'</details>'
  if(id==='GAZ-7602043')html+='<p>Niulakita · a field review cites phosphate shipments in 1889–1902. The excavations are poorly documented.</p>'+
    link('https://repository.si.edu/server/api/core/bitstreams/5fde38bb-4f49-4374-a070-5116537f292c/content','Rogers · Atoll Research Bulletin 360 · Niulakita, p. 20')
  if(id==='NEA-979')html+=wunu()
  if(id==='NEA-654')html+='<button class="mineAction" data-sh="tin">Explore quartz inclusion extracts ↗</button>'
  return html
 }
 function card(r,i){
  if(i?.review)return spainView.card(i)
  if(discMark(r))return discLayer.card(r[7])
  if(hijazMark(r))return hijazLayer.card(r[7])
  if(drinMark(r))return drinLayer.card(r[7])
  if(lakeMark(r))return lakeLayer.card(r[7])
  if(kz(r))return temirLayer.card(r[7])
  if(gn(r))return gnCard(entry(r))
  if(osm(r))return osmCard(data.osm.byKey.get(r[7]))
  if(tw(r))return footprintView.card(data,r[7])+gnReverse(r[7])
  sameRecords()
  const [x,y,name,country,primary,second,kind,id,method,area,ore,gangue,first,last,third]=r
  const d=data.details[id],v=data.regional[id],match=linked.get(id)
  let html='<h3 class="'+(annual(r)?'mineAnnual':v?'mineRegional':'mineOld')+'">'+(v?inventories[v.source]:d?'ANNUAL DATA':'USGS · HISTORICAL')+'</h3><strong>'+esc(name||'Unnamed site')+'</strong>'+
    '<p>'+esc([areaLabel(r),country].filter(Boolean).join(', '))+'<br>'+Number(y.toFixed(5))+'°, '+Number(x.toFixed(5))+'°</p>'
  html+=pyreneesCard(id,v)+straitsCard(id,v)+irishCard(id,v,data)+armeniaCard(id)+moldovaCard(id)+cyprusCard(id)+pripyatCard(id)
  const shiftKey=['10107448','NSM-A04-009','MCN-909','OAM-13768'].includes(id)?'ICMM05062':['10304189','CNP-CHN0499','COM00357.00'].includes(id)?'ICMM06893':['LAC-481','LAC-504','CLM-420400003','COM00747.00','10279943'].includes(id)?'ICMM01683':''
  if(shiftKey){
   if(id==='10107448'||id==='10304189')html+='<p class="gold">Position disputed · This point is over 100 km from later mine evidence.</p>'
   html+='<button class="mineAction" data-sh="nile/facilities/'+shiftKey+'">Review ICMM positions ↗</button>'
  }
  if(['LAC-481','LAC-504','CLM-420400003','COM00747.00','10279943'].includes(id)){
   if(id.startsWith('LAC-'))html+='<p class="gold">Disputed mine position · This 2005 listing is 35.90 km from Chile’s installation record. Use as a source location only.</p>'
   html+='<button class="mineAction" data-sh="nile/pelambres">Compare five locations and dated samples ↗</button>'
  }
  if(id==='NGM-2715'||id==='SWR-OREC02929')html+='<p class="gold">The producing mine is in Sweden. NGU reports only minor prospecting in Norway. Published lead totals disagree.</p><button class="mineAction" data-sh="berg/nasa">Compare both histories ↗</button>'
  if(id==='10304328')html+='<p class="gold">Location under review. Two Zun-Kholba sources disagree with this MRDS point and each other. The sample locality remains separate.</p><button class="mineAction" data-sh="sayan/positions">Compare the three positions ↗</button>'
  if(id==='10206904')html+='<button class="mineAction" data-sh="growth">Charmitan · stages and gases ↗</button>'
  if(['10134225','10073167','10304138'].includes(String(id)))html+='<button class="mineAction" id="trOpen">Trepča · trapped fluids and growth ↗</button><small>District context only. Sample positions unknown.</small>'
  if(Object.hasOwn(data.pointChanges,id)){
   const code=data.pointChanges[id]
   html+='<small class="gold">'+esc(code?'Map interior · '+data.areaName(code)+' · source label retained':v?.phosphate?'The survey landmark falls outside the simplified map outline.':'No single listed map interior at the primary point. Source position retained.')+'</small>'
  }
  if(v){
   if(v.source==='ATI'||v.source==='ATQ')html+='<button class="mineAction" data-sh="iris/record/'+id+'">Check Austrian survey ↗</button><small>Survey affiliation only. '+(['ATI-1817','ATI-5283','ATI-5284','ATI-6653','ATI-6855','ATI-7513','ATI-7685'].includes(id)?'Outside Austria in the BEV boundary check. See the original point and evidence.':'Different surveys and historical phases can share a working.')+'</small>'
   if(['AIM','AIQ','SGA'].includes(v.source))html+='<button class="mineAction" data-sh="terrace/sites/'+id+'">Check Argentine survey evidence ↗</button><small>'+(v.source==='SGA'?'SEGEMAR · deposit reference. No exact entrance or output implied.':'FUENTE: Instituto Geográfico Nacional de la República Argentina · Metadata 24 Oct 2021 · '+link('https://www.ign.gob.ar/descargas/tyc1.html','Terms'))+'</small>'
   if(v.source==='KYA'||v.source==='TSR')html+='<button class="mineAction" data-sh="pamir/'+(v.source==='KYA'?'atlas':'tien')+'/'+id.slice(4)+'">Trace survey evidence ↗</button>'
   if(['NEU-252','NEU-254','NEU-256','NEU-257'].includes(id))html+='<small>Location conflict · the 2007 point disagrees with a named deposit and licence sheet. Do not use for precise location.</small><button class="mineAction" data-sh="pamir/gold/'+({'NEU-252':24,'NEU-257':22}[id]||13)+'">Compare the positions ↗</button>'
   if(['KQM','KQF','GHM'].includes(v.source))html+='<button class="mineAction" data-sh="ghat/'+({KQM:'map',KQF:'field',GHM:'leases'})[v.source]+'/'+id+'">Check the survey and source ↗</button>'
   if(['HAR','CVS','HKM'].includes(v.source))html+='<button class="mineAction" data-sh="rift/'+({HAR:'belt',CVS:'salt',HKM:'harbour'})[v.source]+'/'+id+'">Inspect location evidence ↗</button>'
   if(['AFR-ERI001','AFR-ERI008'].includes(id))html+='<button class="mineAction" data-sh="rift/'+(id==='AFR-ERI001'?'growth/10':'thermal/KO-17-III')+'">Inspect mineral evidence ↗</button>'
   if(['MCQ','OBG','HIL'].includes(v.source))html+='<button class="mineAction" data-sh="grove/'+(v.source==='MCQ'?'quarries':'sites')+'/'+id+'">Inspect source and position ↗</button>'
   if(['NSW-162123','NSW-162119'].includes(id))html+='<button class="mineAction" data-sh="grove/localities/'+(id==='NSW-162123'?'105496':'105497')+'">Compare survey records ↗</button>'
   if(['NSW-156411','NSW-156412'].includes(id))html+='<button class="mineAction" data-sh="grove/grids/20256-'+id.slice(4)+'">Compare Yankee grids ↗</button>'
   if(v.source==='TPQ')html+='<button class="mineAction" data-sh="pine/tuscany/'+id+'">Read the quarry map ↗</button>'
   if(v.source==='BPL'||['NSW-162116','NSW-162142','NSW-162140'].includes(id))html+='<button class="mineAction" data-sh="pine/labels/GS'+(v.source==='BPL'?'162141':id.slice(4))+'">Compare the lodes ↗</button>'
   if(v.source==='OAG'||v.source==='MTO')html+='<button class="mineAction" data-sh="lode/sites/'+id+'">Inspect the Ontario permit ↗</button>'
   if(['NSW-160581','NSW-161061','NSW-160583'].includes(id))html+='<button class="mineAction" data-sh="lode/survey/'+id.slice(4)+'">Check specimen coordinates ↗</button>'
   if(id==='ATI-3114')html+='<button class="mineAction" data-sh="facet/records/5609">Compare the area samples ↗</button>'
   if(id==='NGM-37223')html+='<button class="mineAction" data-sh="facet/records/49716">Compare the 1935 survey ↗</button>'
   if(v.source==='PYC')html+='<button class="mineAction" data-sh="parana/sites/'+id+'">Compare permit and map ↗</button>'
   if(v.source==='MAQ'||v.source==='HAP')html+='<button class="mineAction" data-sh="marble/'+(v.source==='MAQ'?'quarries':'forms')+'/'+id+'">Review '+(v.source==='MAQ'?'survey geometry':'original passport')+' ↗</button>'
   if(id==='KUK-1')html+='<button class="mineAction" data-sh="marble/growth/B1">Reopening in Ozerov’s account ↗</button>'
   if(['JOQ','FQY','BHQ'].includes(v.source))html+='<button class="mineAction" data-sh="jetty/sites/'+id+'">Check survey and position ↗</button>'
   if(id==='QRY-55')html+='<button class="mineAction" data-sh="jetty/malta/MT3">Compare three grid readings ↗</button>'
   if(id==='KUK-1')html+='<button class="mineAction" data-sh="jetty/growth/B18">Find pit 18 in the 1946 text ↗</button>'
   if(v.source==='JMQ'||v.source==='JML')html+='<p>Jamaica · Approximate guide point. Licence status refers to the map edition.</p><button class="mineAction" data-sh="harbour/quarries/'+id+'">Compare quarry outlines ↗</button>'
   if(id==='KUK-1')html+='<button class="mineAction" data-sh="harbour/growth/BK2">Read the steep-vein sequence ↗</button>'
   if(v.source==='BBQ')html+='<p>Map 14 · 2016 survey. Approximate area, present status unknown. Nearby names and parishes are comparison clues.</p><button class="mineAction" data-sh="landing/sites/'+id+'">Inspect both map scales ↗</button>'
   if(id==='KUK-1')html+='<button class="mineAction" data-sh="landing/section/13">Inspect the pit 18 section ↗</button>'
   if(['PEL','PEH','PEU','PEJ','PEM','PEN'].includes(v.source))html+='<button class="mineAction" data-sh="manto/'+(v.source==='PEL'?'workings':v.source==='PEH'?'earlier':'units')+'/'+id+'">Inspect Peru register ↗</button>'
   if(v.source==='COT'||v.source==='CEB')html+='<button class="mineAction" data-sh="orebody/'+(v.source==='COT'?'titles':'portals')+'/'+id+'">'+(v.source==='COT'?'Compare title &amp; filings':'Inspect entrance &amp; boundaries')+' ↗</button>'
   if(v.source==='ANB')html+='<button class="mineAction" data-sh="lavra/titles/'+id+'">Check title, boundaries &amp; payments ↗</button>'
   if(v.source==='RMP'||v.source==='BAQ')html+='<button class="mineAction" data-sh="tarn/'+(v.source==='RMP'?'rwanda':'burundi')+'/'+id+'">Check original coordinates &amp; source ↗</button>'
   if(v.source==='NMA')html+='<button class="mineAction" data-sh="rutile/sites/'+id+'">Compare licence footprints &amp; dated evidence ↗</button>'
   if(v.source==='ZBG')html+='<button class="mineAction" data-sh="karoo/sites/'+id+'">Check survey & codes ↗</button>'
   if(v.source==='MCN')html+='<button class="mineAction" data-sh="facet/sites/'+id+'">Check the production history ↗</button>'
   if(v.source==='ITQ')html+='<button class="mineAction" data-sh="sud/quarries/'+id+'">Footprint & water evidence ↗</button>'
   if(['OAM-A5284','OAM-A5280','OAM-A3161','OAM-A5283','OAM-A4973'].includes(id))html+='<button class="mineAction" data-sh="sud/register/'+({'OAM-A5284':'05268','OAM-A5280':'05264','OAM-A3161':'00594','OAM-A5283':'05267','OAM-A4973':'04944'})[id]+'">Compare the Sudbury workings ↗</button>'
   if(v.source==='EMD')html+='<button class="mineAction" data-sh="scarp/sites/'+id.slice(4)+'">Inspect removal and boundaries ↗</button><small>AZTI / EMODnet · area reference. No exact dredging track or present status.</small>'
   if(v.source==='AEQ')html+='<button class="mineAction" data-sh="emirates/records/'+id.slice(4)+'">Inspect quarry outlines ↗</button><small>UAE Ministry of Climate Change and Environment · archived point. The face and present status are unknown.</small>'
   if(v.source==='SYK')html+='<button class="mineAction" data-sh="suomi/records/'+id+'">Inspect permit volumes ↗</button><small>Syke · CC BY 4.0 · One permit point. Material refers to authorization. The reported total can include several materials.</small>'
   if(v.source==='GTK'&&id==='GTK-327')html+='<button class="mineAction" data-sh="suomi/cores/33602">Explore drill cores and fluids ↗</button>'
   if(v.source==='RAK')html+='<button class="mineAction" data-sh="agder/records/'+id+'">Inspect heritage evidence ↗</button><small>Riksantikvaren · Reference inside a mapped feature. A mine can have several entrances. Production and present condition unknown.</small>'
   if(v.source==='KNO')html+='<button class="mineAction" data-sh="knipan/records/'+id+'">Inspect N50 evidence ↗</button><small>Kartverket · '+(id.startsWith('KNO-A')?'Point inside the mapped pit.':'Reference near a visible entrance.')+' No named operator, substance or operating status.</small>'
   if(v.source==='FQC'){
    const dep=v.file?.split('/').pop().split('.')[0]
    const focus=id.startsWith('FQC-LROAA00011')&&+id.slice(-4)>=1102&&+id.slice(-4)<=1111?'galleries/all':craieData.borders[1].some(a=>a[0]===id)?'borders/'+id:craieData.inside[1].some(a=>a[0]===id)?'inside/'+id:'departments/'+dep
    html+='<button class="mineAction" data-sh="craie/'+focus+'">Check quarry evidence ↗</button><small>BRGM · Géorisques. One record may describe part of a larger working. '+esc(v.dated||'')+'</small>'
   }
   if(id==='FGE-0005702937')html+='<button class="mineAction" data-sh="craie/field">Compare historic quarry limits ↗</button>'
   if(['IGN-87159664','ICPE-0005503176'].includes(id))html+='<button class="mineAction" data-sh="craie/lists/191504">Compare the Kergantic list ↗</button>'
   if(['PLY','TPX'].includes(v.source))html+='<button class="mineAction" data-sh="attica/places/'+(v.source==='TPX'?'377240QAgr':id.slice(4))+'">Inspect this ancient place ↗</button><small>Reference point only. Review the accuracy and the source description.</small>'
   if(['SZU','SZP','ZAP'].includes(v.source))html+='<button class="mineAction" data-sh="reefmap/'+(v.source==='ZAP'?'parcels/'+id.slice(4):'areas/'+id)+'">Inspect the source area ↗</button><small>'+(v.source==='ZAP'?'Farm portion only. A mapped mining area overlaps the parcel. The precise working remains unknown.':'Marker inside the mapped area. Several areas can belong to one mine.')+'</small>'
   if(v.source==='NTG')html+='<button class="mineAction" data-sh="tanami/record/'+id+'">Check the NTGS evidence ↗</button><small>Site, deposit and operation records can overlap. Status at source date.</small>'
   if(v.source==='HUP'||v.source==='HUG')html+='<button class="mineAction" data-sh="matra/record/'+id+'">Check the plot and directions ↗</button><small>Hungary · A permit and a route can describe one working. Neither proves extraction today.</small>'
   if(v.source==='SWR'||v.source==='SDR')html+='<button class="mineAction" data-sh="berg/record/'+id+'">Read the Swedish field evidence ↗</button><small>SGU · Material and activity at entry. A point may represent several openings.</small>'
   if(v.source==='NGM'||v.source==='NGP')html+='<button class="mineAction" data-sh="ngu/record/'+id+'">Open the survey record ↗</button><small>© NGU and Kartverket · NLOD · translated and screened. Historical and trial sites included.</small>'
   if(v.source==='GMA')html+='<button class="mineAction" data-sh="gemma/record/'+id.slice(4)+'">Open the mine history ↗</button><small>ISPRA · GeMMA (CC BY 4.0) · translated materials and screened locations</small>'
   if(v.source==='OAM')html+='<button class="mineAction" data-sh="oam/record/'+id.slice(4)+'">Compare mine references ↗</button><small>Contains information licensed under the Open Government Licence – Canada.</small>'
   if(['YGD','YAU','YAT','YPM'].includes(v.source)){
    const route={YGD:'area/ya',YAU:'area/yu',YAT:'area/yt',YPM:'producer/'}[v.source]
    html+='<button class="mineAction" data-sh="yukon/'+route+id.slice(4)+'">Survey evidence ↗</button><small>Contains information licensed under the Open Government Licence – '+(v.source.startsWith('YA')?'Canada':'Yukon')+'</small>'
   }
   if(v.source==='HEM'||v.source==='NPM')html+='<small>'+esc(v.source==='HEM'?langdonData.credit:'Contains British Geological Survey materials © UKRI 2026')+'</small><button class="mineAction" data-sh="langdon/'+(v.source==='HEM'?'area':'levels')+'/'+id.slice(4)+'">Inspect the survey evidence ↗</button>'
   if(id==='BGP-5084')html+='<button class="mineAction" data-sh="langdon/grid/45">Two Settlingstones grids ↗</button>'
   if(v.bp){
    const [s,e,n,objects,epsg,residual,hint,fid]=v.bp
    const ref=id.slice(4)
    v.locator='BritPits · BGS '+ref+' · OBJECTID '+objects.join(', ')
    v.url='https://map.bgs.ac.uk/arcgis/rest/services/SDDS/BritPits/MapServer/0/query?where=BGS_REFERENCE%3D'+ref+'&outFields=*&f=pjson'
    html+='<p>'+esc(id)+' · '+esc(kind)+' ('+esc(s)+')</p>'+
     '<small>Published point · grid '+e+' E, '+n+' N · EPSG '+epsg+' trial · '+residual+' m difference. The residual tests the grid interpretation. It does not establish position accuracy.</small>'+
     (hint?'<p>Name clue · '+esc(hint)+'<br><small>From the wording only. No production inference.</small></p>':'')+
     (fid?'<p>Yearbook products · '+esc(names(r))+'</p><button class="mineAction" data-sh="gb/'+fid+'">Location check · '+fid+' ↗</button><button class="inlineButton" data-facility-id="'+fid+'">USGS listing ↗</button>':'<p>Commodity unknown. The index names a working. Dates, extent and production need separate evidence.</p>')+
     fellsCard(ref)+
     (['BGP-837','BGP-5940'].includes(id)?'<button class="inlineButton" data-sh="pennines/17">Rogerley · fluid evidence ↗</button>':'')+
     '<small>'+esc(data.british.credit)+' · '+link('https://www.bgs.ac.uk/datasets/britpits/','Open index')+'</small>'
   }else html+='<em>'+esc(names(r))+'</em><small>'+esc(stateLabel(v,kind,id))+(v.br?'':' at entry')+' · listed commodities. Recovery requires separate evidence.</small>'
   if(id==='LVB-B2884'||id==='LVB-B1118')html+='<p class="gold">Border check · all three Latvian parish maps place the point in Ērģeme. The coarse world map assigns it to Estonia.</p>'
   if(v.lom){
    const [state,start,warning,shared,pt,scale,features]=v.lom
    if(v.place35){
     const [town,parts,edge,world]=v.place35
     html+='<p>Istat 2026 · '+esc(town)+' · '+edge+' m inside the municipal boundary.</p>'+
      (world==='CH'?'<p class="gold">The world map places the point in Switzerland. The detailed municipality places it in Italy.</p>':'')+
      (id==='LOM-4071'?'<p class="gold">The mapped area crosses a regional boundary. The quarry register says Pavia. The marker lies in Emilia-Romagna.</p>':'')
    }
    html+='<p>Regione Lombardia · STATO '+esc(state)+' · '+features.length+' mapped feature'+(features.length===1?'':'s')+'</p>'+
     (warning?'<p class="gold">Layer and status disagree. Current activity is unresolved.</p>':'')+
     (shared?'<p class="gold">At least one identical geometry with CAVA '+esc(shared)+'. Identity remains open.</p>':'')+
     (features.some(([i])=>i===7)?'<p>Part of this record is mapped as reclaimed as lake. Current water extent is unknown.</p>':'')+
     '<button class="mineAction" data-sh="lombardy/'+id.slice(4)+'">Inspect the quarry plan ↗</button>'+
     '<small>Interior of one feature · '+link('https://geodati.gov.it/geoportale/visualizzazione-metadati/scheda-metadati?metadataid=r_lombar:c3967615-07dc-4dc2-9048-e0756084234c','Catasto cave')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · grouped, translated and simplified.</small>'
   }
   if(v.qmap){
    const [coast,island,oid,m]=data.nz.shore[id]
    html+='<p class="gold">GNS Science · 500 m positional accuracy. Working status at mapping only. No published name in this layer.</p>'+
     '<p>Topo50 · '+(coast==='outside'?fmt(Math.round(m))+' m outside land':'inside '+esc(island||'mapped land'))+'</p>'+
     '<button class="mineAction" data-sh="qmap/'+id.slice(4)+'">Geology and nearby records ↗</button>'+
     '<small>'+esc(v.qmap[1])+' · '+esc(v.qmap[0])+'</small>'
   }
   if(id.startsWith('LMF-')||id.startsWith('AFR-')){
    const newer=id.startsWith('LMF-')
    const r=newer?data.kafubu.americas.find(x=>x.site===id):data.kafubu.africa.find(x=>x.site===id)
    if(r)html+='<p>USGS position · '+esc(newer?(r.accuracy==='E'?'Exact':'Approximate'):r.accuracy)+' in the source. '+esc(r.note||'')+'</p>'+
     '<button class="mineAction" data-sh="kafubu/'+(newer?'americas':'africa')+'/'+id+'">Compare survey records</button>'
   }
   if(/^(BAY|SAX|LBG|KRN)-/.test(id))html+='<p>'+erzCredit(id.slice(0,3))+' '+erzCaution(id)+'</p><button class="mineAction" data-sh="erz/workings/'+id+'">'+(id.startsWith('BAY-')?'Survey drawing & water':'Survey evidence')+'</button>'
   if(id.startsWith('DMF-'))html+='<p>'+link('https://www.dirmin.no/','© DMF')+' · Registered location. No independent confirmation of production.</p><button class="mineAction" data-sh="fjord/workings/'+id.slice(4)+'">See permits and evidence ↗</button>'
   if(v.kre)html+='<p class="gold">One cited tank marks this group. No entrance or pit position established.</p><button class="mineAction" data-sh="kachin/groups/'+v.kre+'">Inspect tank observations ↗</button>'
   if(/^SWA-/.test(id))html+='<p class="gold">'+esc(v.position)+' · 15 September 2021 inventory.</p><button class="mineAction" data-sh="kachin/sites/'+id.slice(4)+'">Trace SWAsia facility ↗</button>'
   if(id==='IPP-MMR011')html+='<button class="mineAction" data-sh="kachin/isotopes/O8">Mawchi · inclusion water and paragenesis ↗</button>'
   if(/^IPP-MMR/.test(id)){
    const record=data.kachin.links.find(r=>r.prior===id)
    if(record)html+='<button class="mineAction" data-sh="kachin/links/'+record.facility+'">Compare yearbook identity ↗</button>'
   }
   if(v.nzref){
    const r=data.waikato.quarries.find(x=>x.site===id)
    const [coast,island,oid,m]=data.nz.shore[id]
    html+='<p class="gold">'+(r.layer==='6'?'Working name only. Extraction unconfirmed.':'AQA · '+esc(r.file_status||r.decision)+' · activity at inventory snapshot.')+
      (coast==='outside'?' '+esc(String(m))+' m outside Topo50 land. Verify offshore extraction or position.':'')+'</p>'+
      '<button class="mineAction" data-sh="waikato/quarries/'+v.nzref+'">Review GNS quarry record ↗</button>'
   }
   if(/^(CNP|IPP)-/.test(id)){
    const nz=data.waikato.review.find(x=>x.site===id)
    if(nz)html+='<button class="mineAction" data-sh="waikato/review/'+nz.entries.split(' ')[0]+'">Check NZ position ↗</button>'
    html+='<p class="gold">'+esc(v.position)+'</p><button class="mineAction" data-sh="baksan/sites/'+id.slice(4)+'">Review USGS features ↗</button>'
   }
   if(/^GCO-\d+-\d+$/.test(id)){
    html+='<p class="gold">'+esc(v.position)+'</p><button class="mineAction" data-sh="taiga/sites/'+id+'">Inspect working evidence ↗</button>'
   }else if(/^(GIO|GCO)-/.test(id)){
    html+=temirLayer.back(id)
    html+='<p class="gold">'+esc(v.position)+'</p><button class="mineAction" data-sh="forge/projects/'+(id.startsWith('GIO-')?'P':'M')+id.slice(4)+'">Inspect project evidence ↗</button>'
   }
   if(/^(ZAC|ZAD|KML)-/.test(id)){
    html+='<p class="gold">'+esc(v.position)+'</p><button class="mineAction" data-sh="veld/sites/'+id+'">Inspect survey evidence ↗</button>'
   }
   if(id==='MNF-017594')html+='<p class="gold">The cadastre lists brick clay and fund 11102 describes construction stone. Material unresolved.</p>'
   if(id==='MNF-006708')html+='<p class="gold">The feasibility entry concerns construction stone. The metal labels belong to the broader licence.</p>'
   if(/^(XMI|XSA|XBA|XDR)-/.test(id))html+='<p class="gold">'+(id.startsWith('XDR')?'Servicio Geológico Mexicano · Directorio de la Minería Mexicana':'Fuente · INEGI · CNIT 2025, adapted. Activity unknown.')+'</p><button class="mineAction" data-sh="cananea/'+(id.startsWith('XDR')?'entries':'survey')+'/'+id.slice(4)+'">Inspect the survey and overlaps ↗</button>'
   if(/^MX[NDB]-/.test(id))html+='<p class="gold">Fuente · INEGI · Geológicos '+(id.startsWith('MXN')?'Continuo Nacional 2002':'serie I')+' · transformed and translated. Activity unknown.</p><button class="mineAction" data-sh="plata/symbols/'+id.slice(4)+'">Source coordinates and comparisons ↗</button>'
   if(/^LT[QP]-/.test(id))html+='<p class="gold">GRPK © Lietuvos Respublikos aplinkos ministerija · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Interior reference only. '+(id.startsWith('LTP')?'Peat use at this point from Gamtos paveldo fondas · 2017–18.':'Working dates unknown.')+'</p><button class="mineAction" data-sh="nemunas/areas/L'+id.slice(4)+'">Review cadastral evidence ↗</button>'
   if(/^BEW-/.test(id))html+='<p class="gold">SPW · Wallonia · 2010–2022 · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Translated. The site includes ancillary land.</p><button class="mineAction" data-sh="belgium/wallonia/W'+id.slice(4)+'">Compare survey outlines ↗</button>'
   if(/^BEF-/.test(id))html+='<p class="gold">GDI-Vlaanderen · Databank Ondergrond Vlaanderen · 27 Dec 2026. One historical parcel per full survey label.</p><button class="mineAction" data-sh="belgium/flanders/F'+id.slice(4)+'">Review annual parcels ↗</button>'
   if(/^VGN-/.test(id))html+='<p class="gold">Vegagerðin · Námuskrá · 27 Dec 2026 · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Selection and translation. Register dates do not establish current extraction.</p><button class="mineAction" data-sh="namur/quarries/Q'+id.slice(4)+'">Check quarry and field tests ↗</button>'
   if(/^JGR-/.test(id))html+='<p class="gold">Provisional reconstruction from the Tokyo grid. Reported area and model can disagree. No extraction verified.</p><button class="mineAction" data-sh="gravel/curves/G'+id.slice(4)+'">Compare published and modelled positions ↗</button>'
   if(/^GSJ-/.test(id))html+='<p class="gold">A map symbol can recur at several scales. No individual shaft or present activity implied.</p><button class="mineAction" data-sh="naito/catalogue/J'+id.slice(4)+'">Inspect sheet and edition history ↗</button>'
   if(/^MNF-/.test(id))html+='<p class="gold">Licence area reference. Check which part of the operation this filing describes.</p><button class="mineAction" data-sh="eruu/sites/MV-'+id.slice(4)+'">Inspect survey and feasibility evidence ↗</button>'
   if(/^MCA-/.test(id))html+='<p class="gold">Inside a licence area. This position does not locate an excavation. Project evidence can predate or postdate the boundary.</p><button class="mineAction" data-sh="anas/licences/MV-'+id.slice(4)+'">Compare licence editions and projects ↗</button>'
   if(/^BMA-/.test(id))html+='<p class="gold">Portal point. Compare the reported name and surveyed centre before inferring identity.</p><button class="mineAction" data-sh="paro/portal/B'+id.slice(4)+'">Check portal and lease ↗</button>'
   if(/^MCL-/.test(id))html+='<p class="gold">Historical activity. Printed position corroborated by map geometry. Longitude attribute rejected.</p><button class="mineAction" data-sh="paro/deposits/M'+id.slice(4)+'">Check original map and samples ↗</button>'
   if(/^WQC-/.test(id)){
    const sample=data.paro.samples.find(r=>r.site===id)
    if(sample)html+='<p class="gold">'+(sample.id==='S31'?'District conflict. The later map is about 386 km away. This workbook point is doubtful.':'Sample location varies across USGS editions. No precise mine assignment.')+'</p><button class="mineAction" data-sh="paro/samples/'+sample.id+'">Compare three locations ↗</button>'
   }
   if(/^QIN-/.test(id)){
    const project=data.qin.projects.find(r=>r.site===id)
    const path=project?'projects/'+project.id:'positions/'+id.slice(4)+'-1'
    html+='<p class="gold">'+(project?'Check project stage and source year. Extraction unverified.':'One facility record with two reported positions in a shared mining area.')+'</p><button class="mineAction" data-sh="qin/'+path+'">Inspect the source record ↗</button>'
   }
   if(/^CNP-CHN/.test(id))html+='<button class="mineAction" data-sh="qin/positions/'+id.slice(4)+'-1">Compare editions and boundaries ↗</button>'
   if(/^KBA-/.test(id)){
    html+='<p class="gold">Approximate project or deposit reference. Check the outline and dates before inferring production.</p><button class="mineAction" data-sh="kalba/sites/'+id+'">Inspect Kazakhstan plans ↗</button>'
   }
   if(/^KTG-/.test(id)){
    html+='<p class="gold">Approximate location. A plan or sample does not establish current production.</p><button class="mineAction" data-sh="turgai/sites/'+id+'">Inspect Turgai evidence ↗</button>'
   }
   if(/^KQS-/.test(id)){
    html+='<p class="gold">Area or industrial reference. Actual working uncertain.</p><button class="mineAction" data-sh="sary/sites/'+id+'">Inspect Kazakhstan evidence ↗</button>'
   }
   if(/^ROM-/.test(id)){
    html+='<p class="gold">'+(id==='ROM-910'?'Praid · 2025 flood and reported roof collapses. Present status unresolved.':'Register area. The point does not identify a pit or entrance.')+'</p><button class="mineAction" data-sh="carpath/sites/'+id+'">Inspect Romanian evidence ↗</button>'
   }
   if(/^SK[GP]-/.test(id)){
    const name=id.startsWith('SKG')
    html+='<p class="gold">'+(name?'GKÚ Bratislava · named feature. Entrance and activity unverified.':'OBÚ Bratislava · reference in the largest listed parcel. Pit extent unknown.')+'</p><button class="mineAction" data-sh="tatry/'+(name?'names':'permits')+'/'+id+'">Inspect Slovak evidence ↗</button>'
    if(id==='SKG-75295'||id==='SKG-103017')html+='<p>Lubeník · magnesite operation. The named point and the proposed portal parcel differ. See the parcel comparison.</p>'
   }
   if(/^HRE-/.test(id)){
    html+='<p>Croatian Ministry of Economy · JISMS · 26 Dec 2026</p><p class="gold">Inside an extraction field. Status is a register label, production unverified.</p><button class="mineAction" data-sh="adria/sites/'+id+'">Check field boundary ↗</button>'
   }
   if(/^SI[RMQC]-/.test(id)){
    const r=data.sava.sites.find(s=>s.site===id)
    html+='<p>GeoZS · '+esc(r.register)+(r.survey?' · '+esc(r.survey):'')+'</p><p class="gold">'+
     (id.startsWith('SIR')?'Area reference only. Licence history includes expired rights.':id.startsWith('SIQ')?'Field observation only. Conditions may have changed.':'Historical reference. Recovery and present status unknown.')+
     (r.world!=='SI'?' Generalized world outline differs.':'')+'</p><button class="mineAction" data-sh="sava/sites/'+id+'">Open Slovenian register ↗</button>'
   }
   if(/^BT[MQ]-/.test(id)){
    const m=data.druk.map.find(r=>r.site===id)
    html+='<p>Surveyed area · Bhutan DGM. The point marks the centroid of the area defined by boundary pillars. Current activity unknown.</p>'+
     (m.world==='IN'?'<p class="gold">Natural Earth places this point in India. Both detailed outlines place it in Bhutan.</p>':'')+
     (m.result==='different district'?'<p class="gold">District conflict · '+esc(m.district)+' in NSDI and '+esc(m.comparison)+' in geoBoundaries.</p>':'')+
     '<button class="mineAction" data-sh="druk/sites/'+id+'">Survey and lease evidence ↗</button>'
   }
   if(id==='WFM-853')html+='<p>Basalt for Leava wharf · 2021 inspection. The 6,000 m³ permit limit is not production.</p><p class="gold">Approximate centre of Matapu 1 on the revised 2022 plan. Extent and current status unknown.</p><button class="mineAction" data-sh="matapu">Compare the orders and plans ↗</button>'
   if(v.czOld){
    const f=data.former.cards.find(a=>a.site===id)
    html+='<p class="gold">'+esc(f.point)+(f.inside_district?'':' · marker outside district '+esc(f.district))+'</p><p>'+esc(f.limit)+'</p>'+
     '<small>'+esc(f.drawings)+'</small>'+
     '<button class="mineAction" data-sh="former/'+f.district+'">Compare district '+esc(f.district)+' ↗</button>'+
     (id==='CZU-5213600'?'<button class="mineAction" data-sh="bytiz">Shaft 19 · level 20 inclusions ↗</button>':'')+
     '<small>ČGS · former deposits · RÚIAN district comparison. Overlap alone cannot establish a working identity.</small>'
   }
   if(id==='CZO-5944')html+='<button class="mineAction" data-sh="bytiz">Level 20 · Bt23C inclusion study ↗</button>'
   if(v.cz){
    const z=data.czech.deposits[v.cz], [world,edge]=z.comparison
    html+='<p class="gold">Deposit reference · '+esc(z.status)+'. The listed materials can include resources with no separate recovery evidence.</p>'+
     (world!=='CZ'?'<p>ČÚZK places this point '+fmt(edge)+' m inside Czechia. The generalized map disagrees.</p>':'')+
     attr('Minerals and rocks',z.minerals)+'<button class="mineAction" data-sh="czech/'+v.cz+'">Inspect '+z.drawings.length+' drawing'+(z.drawings.length===1?'':'s')+' and '+z.dd.length+' DD points ↗</button>'
   }
   if(v.dd){
    const d=v.dd
    html+='<p class="gold">Survey observation only. This register includes boreholes, exploration and sites classified as non-workings.</p>'+
     attr('ČGS type',d[5])+attr('End of operation as listed',d[13])+attr('Archive references',d[12])+
     '<p>'+d[14].length+' qualifying deposit outlines contain this point. Identity remains open.</p>'+
     d[14].map(n=>'<button class="mineAction" data-sh="czech/'+n+'">Compare '+esc(data.regional['CZB-'+n].name)+' · '+n+' ↗</button>').join('')+
     '<small>ČGS · DD · CC BY 4.0 · position transformed from S-JTSK.</small>'
   }
   if(id==='IOR-1')html+='<p class="gold">'+esc(data.czech.diego.position)+'</p><p>'+esc(data.czech.diego.observation)+'</p><button class="mineAction" data-sh="diego">Read the 1972 evidence ↗</button>'
   if(v.coast36!=null){
    const c=data.island36[v.coast36]
    html+='<p>'+esc(c.evidence)+'</p><p class="gold">Locality reference only. '+esc(c.limit)+'</p>'+
     (c.outside_m?'<small>The survey control falls '+c.outside_m+' m outside the island outline.</small>':'')+
     '<button class="mineAction" data-sh="islands/'+id+'">Check the position and survey ↗</button>'
   }
   if(v.cki){
    const c=v.cki
    html+='<p class="gold">Approximate sector on Home Island. The simplified world map misses this island.</p>'+
     '<p>The 2021 coastal assessment reports sand removal for construction and shore management in MU9-North. The authors suggest that removal may explain shoreline retreat. The cause remains open.</p>'+
     '<small>'+link(c.url+'#page=281','Fig. 170 · northern sector')+' → '+link(c.url+'#page=111','Fig. 57')+' → '+link(c.url+'#page=297','six survey controls')+'. The largest held-out error was '+c.residual+' m. Changing the tie point moves the estimate '+c.shift+' m. Neither bounds the extent of extraction.</small>'+
     '<p>West Island · two reserve locations '+c.distance+' m apart share one photograph reference. One row repeats. Both positions remain off the map pending evidence of separate workings.</p>'+
     link(c.url+'#page=299','West Island register')+' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Lombardy.md','Reproduce this estimate')
   }
   if(v.lvb){
    const reviewed=v.lvb.find(k=>data.baltic.reviews[k]&&data.baltic.accounts[k].status!=='good')
    if(reviewed)html+='<button class="mineAction" data-sh="latvia/'+reviewed+'">Compare point and registered areas ↗</button>'
    html+='<p class="gold">Deposit point. The accounts support extraction at deposit scale. Individual working faces remain unresolved.</p>'+
     '<button class="mineAction" data-sh="latvia/'+v.lvb[0]+'">Read the extraction accounts ↗</button>'+
     (v.lvOther?'<small>Related yearbook area · '+esc(v.lvOther)+' · same register code, different spatial scale.</small>':'')
   }
   if(v.source==='MOQ'||v.source==='MVR'){
    const mo=v.source==='MOQ',station=id.slice(4)
    const key=mo?'macao':station==='Galu'?'maldives':'maldives/'+station
    html+='<p class="gold">'+esc(v.position)+'</p><button class="mineAction" data-sh="'+key+'">'+(mo?'Compare the land grants':'Check the survey and reef map')+' ↗</button>'
    if(!mo)html+='<small>OneMap · '+esc(data.littoral.credit)+' · '+link(data.littoral.urls['license.pdf'],'Data Usage License')+'</small>'
   }
   if(v.source==='BNC'){
    html+='<p class="gold">Approximate area only. The Brunei Tourism map places the colliery by the Muara roundabout. Reserve 6057 is a candidate, not a surveyed entrance.</p>'+
     '<button class="mineAction" data-sh="brunei">Compare both reserves and coal records ↗</button>'
   }
   if(v.source==='HBQ'){
    const a=data.hebron.rows.find(t=>t.site===id)
    html+='<p class="gold">Approximate map symbol · Fig. '+a.figure+'. Present use and ownership unknown. Limestone is the study material.</p>'+
     '<button class="mineAction" data-sh="hebron/'+id+'">Check the survey and plan ↗</button>'
   }
   if(v.source==='BHR'){
    const a=data.askar.labels.find(t=>t.site===id)
    html+='<small>'+esc(id)+'</small><p class="gold">Approximate label centre · '+a.label+'. Text spans '+a.text_width_m+' m on the map. Site boundaries and operator unknown.</p>'+
     '<button class="mineAction" data-sh="askar">Compare the quarry and landfill ↗</button>'+
     (id==='BHR-2'?link(data.askar.events[1].url,'Rock and limestone · assessment p. 78'):'')
   }
   if(v.source==='CVC'){
    const [e,n,sheet,state,other,distance]=v.cvcPoint
    html+='<small class="mineRegional">'+esc(id)+' · sheet '+sheet+' · '+state+'</small>'+
     attr('Survey metres',e+' E · '+n+' N')+attr('Nearest original BDMIN point',other+' · '+distance+' m')+
     (distance<=250?'<small class="gold">Possible overlap within 250 m. These sources may describe one working.</small>':'')+
     '<small>Municipality and station number label this survey entry. Material comes from the printed coordinate line. Consult the scan for wrapped labels.</small>'+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-CVC-workings.csv','Review the survey decisions')
    if(data.cvc.overlaps[id])html+='<button class="mineAction" data-overlap="'+id+'">Compare nearby records'+(id==='CVC-1115'?' &amp; historical maps':'')+' ↗</button>'
    for(const a of Object.values(data.cvc.reviews))if('CVC-'+a.station===id)
     html+='<button class="mineAction" data-lead="'+a.site_id+'">Compare disputed '+a.site_id+' ↗</button>'
   }
   if(v.ign||v.ignNear)html+=frenchEvidence(v,id)
   if(v.gaz||v.nea)html+=surveyEvidence(v,id)
   if(/^NEU-/.test(id)){
    const item=data.baksan.legacy.find(x=>x.candidate===id)
    if(item)html+='<button class="mineAction" data-sh="baksan/legacy/'+item.id+'">Check 2007 reference ↗</button>'
    if(['NEU-510','NEU-613'].includes(id))html+='<p class="gold">Approximate point. The 2007 status conflicts with the reported 2001 shutdown.</p><button class="mineAction" data-sh="baksan/timeline">Tyrnyauz · history and fluids ↗</button>'
   }
   if(v.island){
    const base='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
    html+='<p class="mineRegional">'+esc(id)+' · survey history</p>'
    for(const a of v.island){
     html+='<small class="'+(a.decision==='held'?'gold':'')+'">'+
      esc([a.status,a.grid_or_pixel,a.display==='yes'?'displayed':a.decision==='held'?'withheld':'comparison'].join(' · '))+
      (a.note?'<br>'+esc(a.note):'')+'</small>'+link(a.url,a.locator)
    }
    if(v.island.filter(t=>t.decision==='plotted').length>1)
     html+='<small>Probable match by name, material and grid. Continuity of operation is unverified.</small>'
    html+='<p>'+link(base+'islands.csv','All references and withheld locations')+'</p>'
    const readings=v.manx.filter(t=>t.host),sequence=v.manx.filter(t=>t.earlier)
    if(v.manx.length){
     html+='<p class="mineRegional">Evidence from the surrounding geology</p><small class="gold">'+
      esc(id==='ISL-34'?'The lower foreshore at SC 243679 is separate from this quarry. Stages describe the breccia.':'Locality comparison only. No sample is assigned to this working.')+'</small>'
     if(sequence.length)html+='<details class="phStudy" open><summary>Growth and alteration · '+sequence.length+' observations</summary>'+
      sequence.map(t=>'<p>'+esc(t.earlier+' → '+t.later)+'</p><small>'+esc(t.basis)+'</small>'+link(t.url,t.author+' · '+t.locator)).join('')+
      '<p>'+link(base+'Manx-growth.csv','Review all growth observations')+'</p></details>'
     if(readings.length){
      html+='<small>Th is homogenization temperature. Salt values are NaCl equivalents. Range endpoints are unpaired. Secondary fluids may be much younger.</small>'
      if(id==='ISL-34')html+='<small class="gold">Quartz pods · the 2015 synthesis gives different temperature limits. The two studies overlap.</small>'
      for(const t of readings){
       html+='<details class="phStudy manxFluid"><summary>'+esc(t.stage+' · '+t.host+' · '+t.wt_pct_NaCl_eq+' wt%')+'</summary>'+
        '<p>'+esc(t.population+' · '+t.timing)+'</p>'+
        attr('Th',t.Th_C+' °C'+(t.n_Th?' · n = '+t.n_Th:''))+
        (t.Tm_ice_C?attr('Ice melting',t.Tm_ice_C+' °C'+(t.n_ice?' · n = '+t.n_ice:'')):'')+
        attr('Salinity',t.wt_pct_NaCl_eq+' wt% NaCl eq.')+attr('Carbonic phase',t.carbonic_phase)+
        '<small>'+esc(t.id+' · '+t.method)+'</small><small class="gold">'+esc(t.qualification)+'</small>'+
        link(t.url,t.author+' · '+t.locator)+' · '+link('https://doi.org/'+t.doi,'DOI')+'</details>'
      }
      html+='<p>'+link(base+'Manx-fluids.csv','All Manx populations and source limits')+'</p>'
     }
    }
   }
   if(v.phosphate){
    const p=v.phosphate,n=p.sheet_row
    const studies=data.phosphateStudies.filter(t=>t.deposits.split(' ').includes(String(p.deposit)))
    html+='<p class="mineRegional">USGS · 2002 · '+esc(id)+'</p>'+
     '<small>Historical inventory. Each point can represent several workings. Mixed commodity codes do not establish recovery.</small>'+
     attr('Production evidence · B sheet '+p.evidence_column+n,({M:p.status,N:p.annual,O:p.cumulative})[p.evidence_column])+
     (p.same_point?'<small class="gold">Same published position as '+esc(p.same_point)+'. Separate entries may overlap.</small>':'')
    if(p.decision==='Survey landmark')html+='<small class="gold">'+esc(p.placement)+'. The workbook point was withheld.</small>'+
     attr('Original latitude and longitude · B sheet I–J',p.source_lat+'°, '+p.source_lon+'°')
    for(const t of studies){
     html+='<details class="phStudy" open><summary>'+esc(t.scope+' · '+t.method)+'</summary>'+
       '<p>'+esc(t.finding)+'</p><small class="gold">'+esc(t.limit)+'</small>'+
       link(t.url,t.locator)+(t.also?' · '+link(t.also,t.also.includes('doi.org')?'DOI':'Second map'):'')+
       (t.verification==='online text only'?'<small>Online text checked. No local PDF.</small>':'')+'</details>'
    }
    html+='<details id="phSource"><summary>Compare both sheets · row '+n+'</summary>'+
     '<small>Part A · geology. A mineral listed at a deposit may never have been mined.</small>'+
     attr('G–H · deposit and phosphorite',[p.deposit_type,p.phosphorite].filter(Boolean).join(' · '))+
     attr('N · minerals',p.minerals)+
     '<small>Part B · original entries. Annual fields can contain capacities or forecasts. Do not add these figures.</small>'+
     attr('B · country as printed',p.country)+attr('E–F · deposit and site',[p.region,p.name].filter(Boolean).join(' · '))+
     attr('K · position note',p.location_note)+attr('M · status',p.status)+attr('N · annual',p.annual)+
     attr('O · cumulative',p.cumulative)+attr('S · comments',p.comments)+attr('T · location references',p.location_refs)+
     attr('U · sources',p.references)+attr('V · MASMILS',p.masmils)+attr('W · MRDS',p.mrds)+
     link(v.url+'OF02-156A.xls','Geology · XLS')+' · '+link(v.url+'OF02-156B.xls','Economics · XLS')+'</details>'+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-phosphate.csv','All 1,635 decisions')+
     (studies.length?' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-phosphate-studies.csv','Study notes'):'')
   }
   if(v.survey){
    const s=v.survey,visits=v.observations
    const peer={'CAF-00002':'CAF-00005','CAF-00005':'CAF-00002','CAF-00004':'CAF-00008','CAF-00008':'CAF-00004'}[id]
    if(peer)html+='<small class="gold">Shares its published point with '+peer+'. Separate survey IDs retained. Physical identity unresolved.</small>'
    const mineral=(a,k)=>[a[k],a[k+'_specify']].filter(Boolean).join(' · ')||'—'
    html+='<p>'+esc(s.pcode)+' · '+s.observations+(s.observations===1?' observation':' observations')+'</p>'+
     '<small>'+s.onsite+' on-site · '+(s.observations-s.onsite)+' remote · '+s.third_party+' by third parties</small>'+
     '<small class="gold">'+esc(v.position)+'. The marker cannot reconstruct older survey positions.</small>'+
     '<small>Products above combine all reports. A change in the first mineral listed can reflect a different observer, access or reporting method.</small>'+
     '<section id="fieldHistory" aria-label="Mine observation history">'+
     visits.map((a,j)=>'<details '+(!j?'open':'')+'><summary>'+esc(a.visit_date+' · '+(a.m1||'unlisted')+' · '+(a.visit_onsite==='1'?'on-site':'remote'))+'</summary>'+
       '<small>'+esc(a.source==='ipis'?'IPIS survey':'Third-party survey')+' · ID '+esc(a.id)+' · CSV record '+a.record+'</small>'+
       attr('Primary · second · third',[1,2,3].map(t=>mineral(a,'m'+t)).join(' / '))+
       attr('Reported origin',a.mineral_origin)+attr('Extraction method',a.exploitation)+
       attr(v.source==='CAF'?'Active work areas':'Active pits and tunnels',a.work_units)+'</details>').join('')+'</section>'+
     '<small>Dates as supplied. A January 1 date may have limited precision. Same-day reports stay separate. Dashes mean no entry.</small>'+
     '<p>'+esc(s.attribution)+'</p>'+link(s.dictionary,'Field definitions')+' · '+
     link('https://opendatacommons.org/licenses/by/1-0/','ODC-By 1.0')+' · '+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-IPIS-visits.csv','Observation register')
   }
   if(v.icpe){
    const d=v.icpe
    html+='<p>ICPE · 28 September 2019</p><small>S3IC '+esc(d.id)+' · '+esc(d.status)+' · INSEE '+esc(d.insee)+'</small>'+
     '<small>Géorisques feature '+d.geo+' · Lambert-93 '+d.x+' E, '+d.y+' N · '+esc(d.comparison)+' name match</small>'+
     '<div id="icpeRows">'+d.entries.map(a=>'<p>2510-'+esc(a.section)+' · '+esc(a.status)+'</p><small>'+
       esc(['Detail record '+d.detail+' / item '+a.item,a.authorised,a.regime,a.volume==null?'':[a.volume,a.unit||'unit unlisted'].filter(x=>x!==''&&x!=null).join(' ')].filter(Boolean).join(' · '))+'</small>').join('')+'</div>'+
     '<small class="gold">The register classifies quarry activities at this facility. Amounts are administrative limits. The mineral, working face, actual output and current operation are unverified.</small>'+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-ICPE.csv','Compare all 2510 entries')
   }
   if(v.mayotte){
    const a=v.mayotte
    html+='<p>'+esc(a.note)+'</p><small class="gold">'+esc(v.position)+'. Do not use this point for parcel identification.</small>'+
      attr('Slide 18 · image pixel from upper left',a.pixel_x+' / '+a.pixel_y)+
      '<small>Scale from coastline fit · '+a.metres_per_pixel.toFixed(1)+' m per pixel. '+a.holdout_edges+' of '+a.holdout_attempts+
      ' test locations had a detectable shore edge. 90% of these offsets were within '+a.holdout_p90_m+' m. This measures map alignment only.</small>'+
      link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Mayotte.csv','See marker calculations')
   }
   if(v.lv){
    const related=data.baltic.nearby[id]
    if(related)html+='<button class="mineAction" data-sh="latvia/'+data.regional[related].lvb[0]+'">Compare the deposit accounts ↗</button>'
    const m=v.lv,a=v.lvMap
    const path=rings=>rings.map(r=>'M'+r.map(p=>p.join(',')).join('L')+'Z').join('')
    html+='<p>'+esc(m.note)+'</p><small class="gold">'+esc(v.position)+'</small>'+
      '<svg id="lvArea" width="220" height="220" viewBox="0 0 220 220" role="img" aria-label="Licence, extraction limit and area marker. North is up.">'+
      '<path d="'+path(a.licence)+'" fill-rule="evenodd" fill="#24444c" stroke="#8fe6d4" stroke-width="3"/>'+
      '<path d="'+path(a.limit)+'" fill-rule="evenodd" fill="#c18f5333" stroke="#ffd188" stroke-width="1.5" stroke-dasharray="4 3"/>'+
      '<circle cx="'+a.marker[0]+'" cy="'+a.marker[1]+'" r="4" fill="#fff5d4" stroke="#09192a" stroke-width="1.5"/></svg>'+
      '<small>North up · longest extent '+esc(a.metres)+' m. Solid teal shows the licence. Dashed gold shows the extraction limit. Their intersection covers '+esc(a.overlap)+'% of their combined footprint.</small>'+
      attr('LVĢMC deposit',m.deposit+' · '+m.material)+attr('Holder',m.holder)+
      attr('Licence feature '+m.licence,m.licence_dates)+attr('Limit feature '+m.limit,m.limit_dates)+
      attr('2024 map unit',m.parish+' · '+m.municipality)+
      '<small>Administrative areas can exceed the working. Authorisation dates do not establish extraction or current activity.</small>'+
      link('https://data.gov.lv/dati/dataset/derigo-izraktenu-ieguves-limiti','Extraction limits')+
      link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Latvia-areas.csv','Feature register and selected geometry')+
      (m.support?link(m.support,'SCHWENK 2024 · page 67'):'')+
      '<button class="mineAction" data-facility-id="'+m.facility+'">Yearbook · '+esc(m.facility)+' ↗</button>'
   }
   if(v.tt||v.mu||v.tl)html+=islandEvidence(v)
   if(v.arctic||v.sampleSite)html+=workingEvidence(v,id)
   if(id==='GAZ-1819340')html+='<p>GEO 118 lists four granite samples at Mount Butler Quarry. The old grid and this gazetteer position are separate observations.</p>'+link(data.followup.hk,'Samples 8714–8717')+' · '+link(data.followup.grid,'Grid warning')
   if(v.swiss)html+=swissCard(v,id)
   if(v.af){
    const a=v.af
    html+='<h4>Afghanistan · historical evidence</h4><p>'+esc(a.note||'Source status describes a historical report. No current activity inferred.')+'</p>'+
     attr('Workbook status',a.reported)+attr('Site minerals · recovery unknown',a.minerals)+
     attr('Sheet1 · DMS orders as printed',a.bounds)+attr('Generalized province today · map context only',a.context)+
     (a.reported.includes('19950')?'<small class="gold">Malformed year in source. Date unresolved.</small>':'')+
     '<p>Orris & Bliss · 2002. Commodity codes refer to materials present. Reference position only, suppressed beyond nominal 1:1,000,000 scale.</p>'+
     link('https://pubs.usgs.gov/of/2002/0110/pdf/of02-110.pdf#page=8','Table 2 · commodity key')+
     '<button class="mineAction" id="afGo">Afghanistan · satellite evidence ↗</button>'+
     (id==='AFG-248'?'<p class="irWarn">Published position disputed · <a href="#registers/ish/positions/248">Compare the 112 km offset ↗</a></p>':'')+
     (['AFG-137','AFG-341','AFG-651'].includes(id)?'<a href="#registers/aynak/positions/R'+id.slice(4)+'">Check the 2024 mine listing ↗</a>':'')+
     (id==='AFG-425'?'<button class="mineAction" id="afPockets">Kulam & Nilaw · trapped fluids ↗</button>':'')
   }
   if(v.nsw){
    const a=v.nsw
    html+='<p class="gold">'+esc(v.position)+'</p>'+
     (a.notes.length?'<small>'+esc(a.notes.join(' · '))+'</small>':'')+
     (id==='NSW-181600'?'<button class="mineAction" id="bhOpen">Level 16 · late vein and trapped fluids ↗</button>':'')+
     (id==='NSW-181037'?'<p>Pyrite Hill also occurs under 180522. Neither occurrence has an explicit link to this MineView ID. Cobalt withheld.</p>':'')+
     (a.distance?'<p>Mine and occurrence differ by '+a.distance.toLocaleString('en-US')+' m. The globe keeps the mine position.</p>':'')+
     (a.basis==='occ'?'<p>The mine has no coordinates. The linked occurrence names this mine. Its marker may lie away from the excavation.</p>':'')+
     attr('Map interior · simplified boundary',a.map||'No state or territory assigned')+
     '<small>'+esc([v.nswMethod,v.accuracy&&('Source accuracy '+v.accuracy),v.references].filter(Boolean).join(' · '))+'</small>'+
     '<small>Published coordinate rounding may exceed the survey accuracy.</small>'+
     (a.occUrl?'<details open><summary>Linked mineral occurrence</summary>'+attr('Occurrence name',a.occurrence)+
      (a.alt&&a.alt!==name?attr('Mine name on occurrence',a.alt):'')+attr('Summary as supplied',a.summary||'No summary')+
      (a.distance?attr('Occurrence reference',a.other[1]+'°, '+a.other[0]+'°'):'')+
      link(a.occUrl,'Occurrence · feature '+a.occRow)+'</details>':'')+
     (a.products.length?'<details open><summary>Commodity ranks</summary><small>Survey terms can repeat or share a rank. Output and recovery are unknown.</small>'+
      a.products.map(([rank,code,label])=>'<p>'+esc(rank+' · '+(label||'Unlabelled')+' · ')+link(v.url.replaceAll('MineView','CommodityResourceView').replace('erl.mineview.','erl.commodityresourceview.')+'.'+encodeURIComponent(code),code)+'</p>').join('')+'</details>':'<small>No linked commodity rows</small>')+
     '<p>'+link('https://www.resources.nsw.gov.au/geological-survey/minview','Geological Survey of NSW')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'</p>'+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-NSW.csv','Decisions and withheld records')
   }
   if(v.fj)html+='<p class="gold">'+esc(v.position)+'</p><p>The 2024 report dates first production to June 2023 and the first gold pour to October. The USGS lists gold and silver separately.</p>'+
    link(v.fj.production,'2024 technical report · PDF 15')+'<button class="mineAction" id="tuOpen">Growth stages and fluid inclusions ↗</button>'+
    '<button class="inlineButton" data-facility-id="FJI0004">Yearbook · FJI0004 ↗</button>'
   if(v.nc)html+='<p>'+esc(v.position)+'</p><button class="mineAction" data-sh="nc/'+id+'">Compare title polygons ↗</button>'+(v.nc.facility?'<button class="inlineButton" data-facility-id="'+v.nc.facility+'">Yearbook · '+v.nc.facility+' ↗</button>':'')+(id==='NCM-26'?'<button class="inlineButton" data-sh="cagou">Cagou growth sequence ↗</button>':'')
   if(v.smr)html+='<p>'+esc(v.position)+'</p><button class="mineAction" data-sh="coasts">Compare historical quarries ↗</button>'
   if(v.kg)html+='<button class="mineAction" data-sh="kumtor">Check the location and bench samples ↗</button><button class="inlineButton" data-facility-id="KGZ0018">Yearbook · KGZ0018 ↗</button>'
   if(v.source==='MSH')html+='<button class="mineAction" data-sh="us/'+id.slice(4)+'">MSHA subunits and reporting years ↗</button>'
   if(v.areaSurvey)html+=areaView.card(data,id)
   if(v.frontier)html+=frontierView.card(data,id)
   if(v.slt||v.pgi)html+=polandView.card(data,v,id)
   if(v.clm)html+=chileView.card(v,id)
   if(v.br)html+=brazilView.card(v,id)
   if(v.shore)html+='<p class="gold">'+esc(v.position)+'</p>'+shoreView.card(v.shore)
   if(v.caribbean)html+='<p class="gold">'+esc(v.position)+'</p>'+caribbeanView.card(v.caribbean)
   if(v.gulf)html+='<p class="gold">'+esc(v.position)+'</p>'+gulfView.card(v.gulf)
   if(v.shq)html+='<p class="gold">'+esc(v.position)+'</p>'+atlanticView.card(v.shq)
   if(v.gw)html+='<p class="gold">'+esc(v.position)+'</p>'+bissauView.card(v.gw)
   if(v.cx)html+=christmasView.card(v.cx)
   if(v.ee)html+=estoniaView.card(v.ee)
   if(v.fi)html+=finlandView.card(data.finland,v.fi)
   if(v.dm)html+=antillesView.card(data.antilles,v.dm)
   if(v.aq)html+=polarView.card(data.polar,v.aq)
   if(v.aw)html+=arubaView.card(data.aruba,v.aw)
   if(v.wqc)html+=coalView.card(data.coal,v.wqc)
   if(v.fo)html+=osmSketch({...v.fo,shape:v.foShape})+'<small>Agency quarry area · north up · interior marker</small>'+faroeView.land(data,v.fo)
   if(v.upolu)html+=upolu(v,id)
   if(v.pac){
    const notes=data.pacific.filter(t=>t.site===id)
    html+='<p class="gold">'+esc(v.position)+'</p>'+
     (v.pac.length<2?'':v.pac.map((p,j)=>'<button class="inlineButton" data-footkey="'+id+'" data-footpos="'+(j+1)+'">'+(p.lon===x&&p.lat===y?'● ':'')+esc(p.marker)+' ↗</button>').join(''))+
     notes.map(t=>'<small>'+esc(t.edition)+'</small><p>'+esc(t.observation)+'</p>'+link(t.url,t.locator)).join('')+
     '<small>'+esc(notes[0].decision)+'</small><details><summary>How the marker was placed</summary>'+
     v.pac.map(p=>'<p>'+esc(p.marker+' · '+p.method+' · '+p.airport+' · OurAirports '+p.runway_id+'. Changing calibration shifts the modelled point by '+p.alternate_shift_m+' m. Symbol radius about '+p.symbol_radius_m+' m.')+'</p>').join('')+
     '<small>Rounded to 0.001°. These checks do not bound the location error.</small>'+pacFile('Pacific-locations','Controls and calculations')+'</details>'+
     '<button class="mineAction" data-pacarea="'+notes[0].code+'">Other quarry accounts ↗</button>'
   }
   if(v.sb)html+='<small>'+esc(v.position)+'</small><button class="mineAction" data-facility-id="SLB0002">Yearbook · SLB0002 ↗</button>'
   if(v.gl){
    html+='<p>'+esc(v.position)+'</p><small>'+esc(v.gl.qualification)+'</small>'
    if(v.gl.related)html+=link(v.gl.related,'Check second source')
    html+=v.gl.facility?'<button class="mineAction" data-facility-id="'+v.gl.facility+'">Yearbook · '+esc(v.gl.facility)+' ↗</button>':'<button class="mineAction" id="ivFluids">Read inclusion chemistry ↗</button>'
   }
   if(v.kuk)html+='<p>'+esc(v.kuk.evidence)+'</p><small>'+esc(v.position)+'</small><button class="mineAction" data-kuk="'+id+'">Inspect archive and inclusion groups ↗</button>'
   if(v.source==='PTQ'){
    const path=v.ptShape.map(r=>'M'+r.map(p=>p.join(',')).join('L')+'Z').join('')
    html+='<small class="mineRegional">'+id+' · '+esc(v.locality)+' · '+v.ptFeatures.length+' source feature(s)</small>'+
     '<svg id="ptArea" width="220" height="220" viewBox="0 0 220 220" role="img" aria-label="Registered area and calculated map marker, north up">'+
     '<path d="'+path+'" fill-rule="evenodd" fill="#225050" stroke="#83d3ba" stroke-width="1.4"/>'+
     '<circle cx="'+v.ptPixel[0]+'" cy="'+v.ptPixel[1]+'" r="4" fill="#ffd178" stroke="#0e1d2b" stroke-width="1.5"/></svg>'+
     attr('Registered area · calculated',v.ptArea+' ha')+attr('Production category',v.ptType)+attr('Class',v.ptClass)+
     '<small>North up · simplified licence outline. The point lies inside the largest feature. Excavation limits, output and current activity remain unknown.</small>'+
     v.ptFeatures.map(([oid,i,ref,n])=>'<small>'+link(v.url.replace(/objectid%3D\d+/,'objectid%3D'+oid),'OBJECTID '+oid)+' · row '+i+' · '+esc(ref||'No INSPIRE ID')+(n>1?' · identifier repeated':'')+'</small>').join('')+
     '<small>'+link('https://dados.gov.pt/pt/datasets/6543c38d529eba247765fca1/','DGEG · Exploração de Massas Minerais · CC BY 4.0')+' · '+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Portugal.csv','Full audit')+'</small>'
   }
   if(v.source==='CAN'){
    html+=attr('Operation group',v.canGroup)+
     '<details id="canEditions" open><summary>Map 900A · '+v.canHistory.length+' linked editions</summary>'+
     '<small>Earlier entries are comparisons by name, province and location. An absent year leaves activity unknown. Listings give products, not tonnage.</small>'+
     v.canHistory.slice().reverse().map(([year,row,goods,method,offset])=>{
       const edition=year-1950
       const suffix=({71:'st',72:'nd',73:'rd'})[edition]||'th'
       const url='https://ftp.maps.canada.ca/pub/nrcan_rncan/Mining-industry_Industrie-miniere/900A_and_top_100/SHP/900A_'+edition+suffix+'_'+year+'_shape.zip'
       return '<p>'+link(url,year+' · row '+row)+'<br>'+esc(goods)+'</p><small>'+esc(method)+(year<2025?' · '+offset+' m from 2025 position':' · mapped')+'</small>'
     }).join('')+'</details>'+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Canada-900A.csv','All 1,601 edition rows')
   }
   if(v.source==='NSM'){
    html+=attr('County',v.locality)+attr('Reported minerals',v.nsMinerals)+
     '<small>'+v.nsPoints.length+' survey position'+(v.nsPoints.length===1?'':'s')+' · one producer report · '+esc(v.dated)+'</small>'+
     v.nsPoints.map(([a,b,c])=>'<button class="inlineButton" data-nspoint="'+c+'">'+(a===x&&b===y?'● ':'')+'Coorid '+c+' · '+b.toFixed(5)+'°, '+a.toFixed(5)+'° ↗</button>').join('')+
     '<br>'+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Nova-Scotia.csv','All producer positions')
   }
   if(v.source==='NSO'){
    html+='<small class="gold">Abandoned opening · excluded from mine counts. Multiple openings may belong to one site. No access or safety assurance.</small>'+
     attr('County',v.locality)+attr('Position source',v.origin)+attr('Quality field',v.quality||'0 · unknown')+
     link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Nova-openings.csv','Opening register')
   }
   if(v.source==='SA'){
    html+='<small class="mineRegional">'+esc(id)+' · '+esc(method)+' · '+v.saRows+' SARIG feature'+(v.saRows===1?'':'s')+'</small>'+
     attr('Deposit class',v.saClass)+attr('Major commodity codes',v.saMajor)+attr('Geological province',v.saDistrict)+
     attr('Ore lithology',v.saOre)+attr('Host lithology',v.saHost)+attr('Geochemical association',v.saGeochem)+
     attr('Production data flag · MinDep',v.saProd==='Y'?'Y · data flagged, amount unknown':'N · no data flagged, output unknown')+
     attr('GDA2020 / MGA zone '+v.saGrid[0],v.saGrid[1]+' E · '+v.saGrid[2]+' N')+
     attr('Survey method',v.saSurvey)+attr('Source map',v.saMap)+
     '<small>Geological Survey of South Australia · 24 Dec 2026 UTC. One deposit number can have several entries. Geochemical associations do not identify a mineral specimen.</small>'
   }
   if(v.source==='SGU'){
    const tonnage=n=>n==null?'Unreported':n.toLocaleString('en-US',{maximumFractionDigits:16})+' Mt'
    const units=Object.entries(v.grades).map(([k,n])=>k+' · '+n+(k.endsWith('_pc')?'%':' ppm'))
    html+='<small class="mineRegional">'+esc(id)+' · SGU mine or mining area</small>'+
     attr('Mining periods · as recorded',v.years)+attr('Ore produced · cumulative',tonnage(v.oreProduction))+
     attr('Waste rock · cumulative',tonnage(v.waste))+
     '<small>Mt means million tonnes. An area can include several workings. The series may cover only part of its history.</small>'+
     attr('Reported contents · SGU',units.join('  /  '))+
     (units.length?'<small>Content fields can refer to the deposit. They do not establish recovered metal or inclusion chemistry.</small>':'')+
     attr('Host rock age',v.hostAge)+attr('Mineralisation age',v.mineralAge)+attr('Ore distribution',v.oreForm)+
     attr('Metamorphic grade',v.metamorphism)+attr('Metallogenic district',v.district)+
     (v.sguRefs.length?'<details id="sguReferences"><summary>SGU references · '+v.sguRefs.length+'</summary>'+
       v.sguRefs.map(([row,short,ref,year])=>'<small>referenser · '+row+'</small><p>'+esc([short,ref,year].filter(Boolean).join(' · '))+'</p>').join('')+'</details>':
       '<small>No matching reference row in this edition.</small>')
   }
   if(v.source==='BFC'){
    const [avg,cap,avgM,capM]=v.limits
    const uses={MI:'Industrial minerals and related uses',MC:'Construction and public works',ROC:'Ornamental and building stone'}
    html+='<small>'+esc(id)+' · commune and installation code</small>'+
     attr('Use',uses[v.useCode]+' · '+v.useCode)+attr('Permit expires · DD/MM/YYYY',v.authorisedUntil)+
     attr('2026 authorised average',avg?avg+' t':avgM?avgM+' m³':'')+
     attr('2026 authorised maximum',cap?cap+' t':capM?capM+' m³':'')+
     '<small>These are permit quantities. Actual output is unknown.</small>'
   }
   if(v.source==='BRE'){
    html+='<small>'+esc(id)+' · recorded active in the 2017 inventory. Current status unknown.</small>'+
     attr('Listed products',v.products)+attr('BSS',v.bss)
    if(id==='BRE-136')html+='<small>Features 136 and 184 share a location and operation ID. Operator and permit fields differ. Counted once.</small>'
   }
   if(v.sourceRow && v.source!=='BHR'){
    html+='<small class="mineRegional">'+esc(id)+'</small>'
    if(v.source==='ES'){
     const u=data.utm[id],s=data.survey86[id],card=data.cyl[id]
     if(s)html+='<small class="gold">'+esc(s.linkage+' · '+s.action+' · '+s.basis)+'</small><small>'+esc(s.note)+'</small>'+link(s.report_url,'Station '+s.station+' · PDF p. '+s.page)
     else if(card)html+='<small>BDMIN code match only. Survey fields may differ.</small>'+link(card.url,'Castilla y León · card '+card.station)
     for(const [num,page,url] of data.cvc.links[id]||[])if(s?.report!=='cvc')html+='<small>Original point shares rounded metres with a 2009 survey station under ED50 / 30N. Identity unconfirmed.</small>'+link(url,'CVC · station '+num+' · PDF p. '+page)
     if(u)html+='<small class="gold">Reconstructed · ED50 / zone 31N inferred</small>'+attr('1996 station '+u.station,u.place+' · '+u.material+' · '+u.status)+
      (u.note?'<small class="gold">'+esc(u.note)+'</small>':'')+link(u.report_url,'Survey table · PDF p. '+u.page)
     if(data.spain.some(a=>a.site_id===id))html+='<button id="esRestored" class="mineAction">Review position evidence ↗</button>'
     html+='<small>Municipality and BDMIN code identify the entry. The source supplies no working name. Geological ages describe the mapped geology.</small>'+
      attr('Uses · Usos',v.uses)+attr('Geological zone · GEODE',v.geode)+attr('Geotectonic unit',v.unit)+
      attr('Edad inferior',v.ageLow)+attr('Edad superior',v.ageHigh)
    }else if(v.source==='FGE'){
     html+='<small>Grand Est regional inventory. The point represents the quarry footprint. The resource class can include alternatives.</small>'+
      attr('Material type · TypMatExtr',v.material)+attr('Category · Cat',v.category)
    }else if(v.source==='QCM'){
     html+='<small>One ore body. A deposit may have several entries. Mineral codes and listed elements do not establish recovery.</small>'+
      attr('Parent deposit · NUMR_GITE',v.body)+attr('Principal substances',primary)+attr('Secondary substances',second)+
      attr('MINR codes · as reported',v.mineralCodes)
    }else if(v.source==='QCN'){
     html+='<small>SIGÉOM nonmetallic mine · MINR1–5 list minerals at the site. Check the cited reports for extraction.</small>'
     if(id==='QCN-6504')html+='<small>Independent pit-centre record. USGS LAC-288 remains withheld for a conflicting location.</small>'
    }else if(v.source==='QCQ')html+='<small>Stone quarry · abbreviated status and material fields retained from SIGÉOM.</small>'
    html+=attr('Boundary check · approximate',v.screen)+'<small>'+esc(v.file)+' · data row '+fmt(v.sourceRow)+'</small>'
   }
   if(v.source==='PL')html+='<button class="mineAction" data-machow>Check 80 inclusion records ↗</button>'+link('https://www.mindat.org/loc-2569.html','Position reference')
   if(v.source==='GA')html+='<small>2025 survey · map legend group. Parentheses indicate the category scope. Individual commodities, production amounts and present status need independent evidence.</small>'+link('https://doi.org/10.26186/150821','Australian Operating Mines Map')
   if(v.quarry){
    html+='<small>Quarry Directory 2014 · activity in 2012 only. Annual output text may repeat. No total calculated.</small>'+
      '<details id="quarryRows" open><summary>Directory rows · '+v.quarry.length+'</summary>'+
      v.quarry.map(([n,rock,products,stone,output])=>'<small>OBJECTID '+esc(n)+'</small>'+attr('Rock type',rock)+attr('Products',products)+attr('Dimension stone',stone)+attr('YROUTPUT_T · as listed',output)).join('')+'</details>'
   }
   if(v.production){
    const [commodity,amount,units]=v.production
    html+=attr('PROD_COMM · production commodity',commodity)+attr('PROD · as printed',amount)+attr('PROD_UNITS',units)+
     '<small>Victorian production centre. '+(commodity?'Original fields may contain multiple entries or zeros. No total inferred.':'No production commodity supplied.')+' Current operation unknown.</small>'
   }
   if(v.facility){
    html+='<small>'+esc(id+' · '+v.dated)+' · Historical survey. One position may represent multiple workings.</small>'+
      '<details id="facilityRows"'+(v.facility.length>1?' open':'')+'><summary>Commodity rows · '+v.facility.length+'</summary>'+
      v.facility.map(([row,title,good,form,status,precision,note])=>'<p>'+esc([good,form].filter(Boolean).join(' · '))+'</p><small>'+
       esc([title!==name?title:'',row,status,precision?'Position code '+precision:'',note].filter(Boolean).join(' · '))+'</small>').join('')+'</details>'
   }
   if(v.history?.length)html+='<button class="mineAction" id="mineYears">Annual data · '+v.history.at(-1)[0]+'–'+v.history[0][0]+' ↗</button>'
   if(v.series?.length)html+='<details id="mineReported"><summary>Production entries · '+v.series.length+'</summary><small>INGEMMET · PRODUCCION. Original units and periods. Entries may overlap or span years. No totals inferred.</small>'+
    v.series.map(([n,,,,,,line])=>'<p>'+esc(line)+'</p><small>Source line '+n+'</small>').join('')+'</details>'
   html+=attr('Locality',v.locality)+attr('Position method',v.position)+attr('Source date',v.dated)+attr('CD_CALIDAD',v.quality)
   html+=attr('Position accuracy · source field',v.accuracy)+attr('Report references',v.references)
   if(v.mx){
    const x=v.mx
    html+='<div id="mxAudit"><p class="gold">MinEx · African mineral deposits</p>'+
     '<small>Reported status at compilation. The primary commodity describes the deposit. Production of that commodity needs separate evidence.</small>'+
     attr('Startup as printed',x.start)+attr('Shutdown as printed',x.stop)+
     '<p>Two listings of one dataset · ID '+esc(id.slice(4))+'. A district can contain many workings.</p>'+
     link('https://minexconsulting.com/wp-content/uploads/2025/12/WB-Report-list-of-Mineral-Deposits-in-Africa-sorted-by-Commodity.pdf#page='+x.commodity,'Commodity PDF p. '+x.commodity+' · row '+x.row)+
     '<br>'+link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-MinEx.md','Selection, credits and omissions')+'</div>'
   }
   if(v.mined!=null)html+=attr('Cumulative MINED_MT',v.mined+' Mt · total mined material')
   if(match)html+='<p class="mineRegional">'+esc(label(key)+' · '+match[0]+' field · '+match[1])+'</p>'
   html+=attr(v.arctic?'Source remark':v.swiss?'Source group or lithology':v.mx?'Primary commodity':v.source==='GA'?'Map legend group':'Source commodity list',v.raw)+attr('Project',v.project)+attr('Target group',v.target)+attr('Source extract',v.extract)+attr('Operation',method)+attr('Mining period',v.source==='SGU'?'':v.years)+attr('Deposit',v.deposit)+attr('Host rocks',v.rocks)
   for(const field of new Set(v.fields?.map(t=>t[0])||[]))html+=attr(field+' minerals',v.fields.filter(t=>t[0]===field).map(t=>t[1]).join(', '))
   html+=attr(v.source==='SGU'?'Included workings':'Other names',v.aliases)+'<small>'+esc(v.locator)+'</small>'+link(v.url,v.arctic||v.swiss?'Survey download':v.source==='BRE'||v.sourceRow&&!v.url.includes('/query?')&&!v.url.includes('I1103_index')?'Source inventory':'Original record')
   if(v.sourceRow||['ADR','CTE','SLA','SNG','DDP','CYD','MDQ','HAY','IAA','IAP','MXA','NEU','AFR','LMF','BAY','SAX','LBG','KRN','DMF','KRE','SWA','NZA','NZG','CNP','IPP','GIO','GCO','ZAC','ZAD','KML','GSJ','JGR','VGN','BEW','BEF','LTQ','LTP','MXN','MXD','MXB','XMI','XBA','XSA','XDR','MNF','MCA','BMA','MCL','QIN','KBA','KTG','KQS','ROM','SKG','SKP','HRE','SIR','SIQ','SIM','SIC','BTM','BTQ','NZQ','WFM','CZU','CZB','CZO','IOR','TKS','TFA','LOM','CKI','NPM','HEM','YGD','YAU','YAT','YPM','OAM','GMA','NGM','NGP','SWR','SDR','HUP','HUG','NTG','ATI','ATQ','KNO','RAK','SYK','AEQ','AIM','AIQ','KYA','TSR','KQM','KQF','GHM','HKM','CVS','HAR','MCQ','HIL','OBG','TPQ','BPL','OAG','MTO','PYC','MAQ','HAP','JOQ','FQY','BHQ','JMQ','JML','BBQ','PEL','PEH','PEU','PEM','PEN','PEJ','COT','CEB','ANB','RMP','BAQ','NMA','ZBG','MCN','ITQ','EMD','FQC','SGA','PLY','TPX','SZU','SZP','ZAP','BGP','NCM','NCQ','NCR','SMR','MSH','KTR','ARE','GMS','ISP','FKQ','PGI','SLT','CLM','SGB','ASQ','KYQ','BMQ','CLQ','SKN','MSA','INEA','BKO','SHQ','DGGM','GW','CX','EGT','GTK','AXH','DMQ','AQP','AWM','WQC','FOQ','NPI','QRY','CHQ','AFG','NSW','PAC','SB','CVC','NSO','SA','SGU','BFC','BRE','ICPE','YTQ','ISL','NEA','GAZ','IGN','CAF','COD'].includes(v.source))html+='<br>'+link('https://syntaxswine.github.io/mineral-globe/#mine/'+id,'Link to this point')
  }else if(d){
   if(id==='COM00619.00')html+=temirLayer.back(id)
   if(id==='COM00973.00')html+='<p>The Malaysian quartz study covers Penjom. This plant does not locate the sampled veins.</p><button class="mineAction" data-sh="malaysia">Compare three gold deposits ↗</button>'
   const years=d.history.map(v=>v[0])
   html+='<em>'+esc(second||primary)+'</em><small>Facility products · '+esc(d.kind)+'</small>'+
     '<button class="mineAction" id="mineYears">Annual data · '+Math.min(...years)+'–'+Math.max(...years)+' ↗</button>'+
     '<small>'+esc(status(r))+' · figures may be estimated. Products can include processed material.</small>'+
     attr('Primary commodity',primary)+attr('Equipment',method)+attr('Other names',d.aliases)
   if(d.points.length>1)html+='<small>'+d.points.length+' mapped points share one facility history.</small>'
   html+=attr('Source note',d.note)+attr('Production start',first)+attr('Production end',last)+
     '<p>Jasansky et al. · '+esc(id)+'</p>'+link(DOI,'Database')+citation(d.source)
  }else{
   html+='<em>'+esc(kind)+' at entry</em><small>Current status unknown. Listed commodities may never have been recovered.</small>'+
    attr('Primary',primary||'Unlisted')+attr('Secondary',second)+attr('Other interest · unrecoverable at entry',third)+
    (match?'<p class="mineOld">'+esc(label(key)+' · '+match[0]+' field · '+match[1])+'</p>':'')+
    attr('Ore minerals',ore)+attr('Gangue',gangue)+attr('Operation',method)+attr('First production',first)+attr('Last production',last)+
    '<small>USGS MRDS · '+esc(id)+'</small>'+link('https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+id,'Original record')+' · '+link('https://syntaxswine.github.io/mineral-globe/#mine/'+id,'Link to this point')
  }
  if(id==='PH-1144'||id==='MXA-101641'){
   html+='<div id="glenoverGrid"><p class="gold">Glenover · conflicting locations</p>'+
    '<p>The MinEx point is about 323 m from the estimated centre of the reported block model. USGS PH-1144 is 91.9 km from that centre. Treat the USGS position as disputed. Both source coordinates are retained.</p>'+
    '<small>Assuming the reported east and north columns, Lo27 and a southwest origin. The model is not a pit boundary.</small>'+
    link('https://galileoresources.com/wp-content/uploads/Glenover-Geological-and-Resource-Report-3-August-2012.pdf#page=51','Block model · Table 10')+' · '+
    link('https://syntaxswine.github.io/mineral-globe/#mine/'+(id==='PH-1144'?'MXA-101641':'PH-1144'),'Other position')+'</div>'
  }
  if(id==='PH-1212')html+='<p>MinEx ID 104235 groups Hahotoé and Kpogamé with Kpémé under Ghana. The USGS identifies Hahotoe mining and a separate plant at Kpeme in Togo. That composite MinEx location is held off the map.</p>'+
    link('https://pubs.usgs.gov/myb/vol3/2019/myb3-2019-togo.pdf#page=3','Togo · Table 2')
  if(id==='MXA-45154'||id==='MXA-34131'){
   const roo=id==='MXA-45154'
   html+='<details id="tinBands"><summary>Cassiterite · paired colour zones</summary>'+
    (roo?'<p>At Rooiberg two crystals have higher WO₃ in the dark zone and two in the light zone. Crystal 06377-7 has an arithmetic conflict. The light analyses sum to 101.10% against 100.10% printed.</p>':
     '<p>All seven Zaaiplaats pairs have higher WO₃ in the dark zone. Three zone totals disagree with the printed components beyond simple rounding. Compare four Bobbejaankop and three Lease crystals.</p>'+
     link('https://syntaxswine.github.io/mineral-globe/#registers/veld/ranges/ZP-1','Related inclusion study'))+
    '<small>Solid microprobe analyses. Colour does not give the growth direction or fluid concentration. No crosswalk to inclusion IDs.</small>'+
    link('https://www.geologinenseura.fi/sites/geologinenseura.fi/files/sgs_bt_058_2_pages_003_011.pdf#page=5','Ollila · Table 1')+' · '+
    link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-MinEx-cassiterite.csv','Check 23 pairs')+'</details>'
  }
  return html+butteCard(id)+footprintView.mine(data,id)+referencesFor(id)+associations.mineButton(id)+'<button id="mineReturn" class="inlineButton">Explore mines ↗</button>'
 }
 function butteCard(id){
  if(id!=='10012454'&&id!=='10014477')return ''
  const poulin=id==='10012454', paper='https://pubs.usgs.gov/pp/0074/report.pdf#page=',
   bsb='https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/objects/',
   rusk='https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf#page=',
   other=poulin?'10014477':'10012454'
  const pairs=butteStudy.pairs
  const points=pairs.map(([x,y],i)=>'<circle cx="'+(32+24*x)+'" cy="'+(211-24*y)+'" r="3.5" fill="#f8cb7c" fill-opacity=".75" stroke="#352408" stroke-width=".8"><title>F9-'+(i+1)+' · Raman '+x+' / ICE '+y+'</title></circle>').join('')
  const ticks=[0,2,4,6,8].map(i=>'<text x="'+(32+i*24)+'" y="226">'+i+'</text><text x="20" y="'+(215-i*24)+'">'+i+'</text>').join('')
  return '<details id="butteCheck"><summary>Butte · do the two veins match?</summary>'+
   (poulin?'<p>Weed follows the Syndicate lode through Poulin. Between the 600 and 1,200 ft levels he describes lean quartz. The fissures carrying chalcocite on the preceding page are discussed under Keegan.</p>'+
    link(paper+'178','Poulin · p. 166')+' · '+link(paper+'177','Keegan · p. 165')+
    '<small>Book P25 covers multiple workings. The cover reads Poulin North. Page 36 names Ravin.</small>'+link(bsb+'P25_Vol_2_BSBPA.pdf#page=36','Stope book P25 · vol. 2'):
    '<p>Weed distinguishes the worked branch from the larger vein. He describes an east face on the 250 ft level and traces one branch toward Plymouth. The stope plan marked Silver King 250 also identifies the Plymouth shaft.</p>'+
    link(paper+'266','Silver King · pp. 250–251')+' · '+link(bsb+'L25_Vol_1_MR.pdf#page=86','L25 · 250 sill')+
    '<small>The description distinguishes replacement from open-space quartz. It does not place the MRDS rhodochrosite at that face.</small>')+
   '<p>Poulin and Silver King both list quartz and pyrite. The pair compares two workings. It cannot demonstrate an overprint on one vein.</p>'+
   link('https://syntaxswine.github.io/mineral-globe/#mine/'+other,'Compare '+(poulin?'Silver King':'Poulin'))+
   '<p class="gold">Butte district · different evidence</p>'+
   '<p>Barren quartz and quartz–molybdenite veins usually cut early dark micaceous veins. At depth the order sometimes reverses. Gray sericitic veins cut both groups, followed by Main Stage veins.</p>'+
   link(rusk+'8','Crosscutting evidence · Table 1')+
   '<details><summary>Six fluid populations</summary><small>Homogenization °C · wt% NaCl equivalent on an H₂O–NaCl basis · mol% CO₂ on a CO₂–H₂O basis</small>'+
   butteStudy.groups.map(([name,n,lo,hi,a,b,c])=>'<p><b>'+esc(name)+'</b> · '+n+' inclusions<br>'+lo+'–'+hi+' °C · '+a+'–'+b+' wt% · '+esc(c)+' mol%</p>').join('')+
   '<small>Ranges summarize populations. Main Stage B20 pools primary and secondary inclusions.</small>'+link(rusk+'16','Table 3 and notes')+'</details>'+
   '<details id="butteRaman"><summary>CO₂ · compare 13 plotted pairs</summary>'+
   '<p>Each dot compares Raman and a calculation from freezing data on the same inclusion. Dots above the line have a higher calculated value.</p>'+
   '<svg role="img" aria-label="CO₂ in mol percent. Eight of thirteen points within one percentage point of equality by marker center." viewBox="0 0 246 252" style="display:block;width:100%;max-width:310px;margin:auto">'+
   '<text x="30" y="12" fill="currentColor" font-size="11">ICE calculation · mol%</text>'+
   '<path d="M32 19V211H224" stroke="currentColor" fill="none"/><path d="M32 211L224 19" stroke="currentColor" stroke-opacity=".55" stroke-dasharray="4 3"/>'+
   '<g text-anchor="middle" font-size="11" fill="currentColor">'+ticks+'<text x="128" y="244">Raman · mol%</text></g>'+points+'</svg>'+
   '<small>Approximate symbol centers. Two overlap. Eight of thirteen differ by at most one mol percentage point. The paper reports 19 Raman analyses from seven samples. No mark has a mine or sample key.</small>'+
   '<details><summary>Read the pairs · Raman / ICE</summary>'+pairs.map(([x,y],j)=>'<small>F9-'+(j+1)+' · ≈ '+x.toFixed(1)+' / '+y.toFixed(1)+'</small>').join('')+'</details>'+
   link(rusk+'14','Rusk, Reed & Dilles · Fig. 9')+'</details>'+
   link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Butte.md','Read the evidence and replay the plot')+'</details>'
 }
 function bcHistory(r,v){
  display(r[2]+' · MINFILE','<div class="mineDirectory"><p>'+esc(v.locator)+' · British Columbia. Mined and milled tonnages can overlap. Recovery is listed separately in grams or kilograms. Blank years remain unknown.</p>'+
    '<select id="mineYear" aria-label="Production year"></select><div id="mineStreams"></div><p>'+link(v.report,'Production detail')+' · '+link(v.url,'MINFILE record')+'</p></div>')
  const year=$('mineYear')
  for(const y of new Set(v.history.map(t=>t[0])))year.add(new Option('Production year '+y,y))
  year.onchange=()=>$('mineStreams').innerHTML=v.history.filter(t=>t[0]===+year.value).map(([,kind,name,amount,unit,table,id])=>
   '<article><strong>'+esc(name)+' · '+esc(kind)+'</strong><span class="mineAnnual">'+fmt(amount)+' '+unit+'</span><small>'+table+' · ID '+id+' · raw '+esc(amount)+'</small></article>').join('')
  year.onchange()
 }
 function history(r){
  if(data.regional[r[7]])return bcHistory(r,data.regional[r[7]])
  const d=data.details[r[7]]
  display(r[2]+' · annual data','<div class="mineDirectory"><p>'+esc(r[3])+' · '+esc(r[7])+' · '+esc(d.points.length)+' mapped '+(d.points.length===1?'point':'points')+'. Values apply to the whole facility.</p>'+
   '<p>Positive streams in tonnes. Some values are estimates. Ore mass, contained commodities and processed products can overlap. Do not sum them. Missing years are unknown.</p>'+
   '<select aria-label="Reporting year" id="mineYear"></select><div id="mineStreams"></div><p>'+link(DOI,'Jasansky et al. (2022)')+' · CC BY 4.0 · '+link('https://doi.org/10.1038/s41597-023-01965-y','Estimation methods')+'</p></div>')
  const year=$('mineYear')
  for(const y of new Set(d.history.map(v=>v[0])))year.add(new Option('Year ending '+y,y))
  year.onchange=()=>{
   $('mineStreams').innerHTML=d.history.filter(v=>v[0]===+year.value).map(([y,t,m,c,amount,src,id,period,note,stream,rel])=>{
    const table=t==='Commodity'?'commodities':t==='Coal mined'?'coal':'minerals'
    const kind=t==='Commodity'?(stream?'Commodity in '+stream.toLowerCase():'Commodity · stream unspecified'):t==='NM mineral'?'Non-metallic mineral':t
    return '<article><strong>'+esc(c||m)+'</strong> <span class="mineAnnual">'+Number(amount).toLocaleString('en-US',{maximumSignificantDigits:12})+' t</span><p>'+
     esc([kind,c&&m,period].filter(Boolean).join(' · '))+'</p>'+attr('Source note',note)+'<small>'+table+'.csv · ID '+esc(id)+(rel?' · minerals.csv ID '+esc(rel):'')+
     ' · source value '+esc(amount)+' t</small>'+citation(src)+'</article>'
   }).join('')
  }
  year.onchange()
 }
 const landEvidence={'':'Any mapped footprint',emptyLand:'No public position inside',hitsLand:'At least one public position inside',unpaired:'No position or overlap in tested layers',mutual:'Overlap covers at least half of each'}
 function directory(queryText,inventory='SGB'){
  display('Mines & quarries','<div class="mineDirectory"><p>Search names, source IDs, commodities and mineral fields. Inventories overlap and US records dominate. Status is as reported. Abandoned workings may lack production evidence. Peru production entries are separate from annual data.</p>'+
   '<input type="search" id="mineQuery" aria-label="Find a mine or mineral" placeholder="Try Antamina, Grasberg or chalcopyrite">'+
   '<div class="mineSelectors"><select id="mineGood" aria-label="Listed commodity"></select><select id="mineRegion" aria-label="Mine country or area"></select>'+
   '<select id="mineKind" aria-label="Production evidence"></select><select id="mineSame" aria-label="Selected mineral on record"></select><select id="mineFeed" aria-label="Mine inventory"></select></div>'+
   footprintView.browse+tanzaniaView.start+pipesView.start+'<button data-arctic-mine="GL-4" class="inlineButton">Greenland · gold fluids ↗</button><button class="inlineButton" data-section-open="greenland">Greenland · mine plans ↗</button><button class="inlineButton" data-section-open="bukuka">Bukuka · 1946 survey ↗</button><button class="inlineButton" data-section-open="fluorite">Transbaikalia · fluorite fluids ↗</button><button id="yrReports" class="inlineButton">2024 yearbook ↗</button><button id="worldReview" class="inlineButton">World coverage ↗</button><button id="afReview" class="inlineButton">Afghanistan · 1 km² cells ↗</button><button id="kgReview" class="inlineButton">Kyrgyz licences and Tien Shan fluids ↗</button><button id="lvbReview" class="inlineButton">Latvia · extraction and Lithuanian fluids ↗</button><button id="klReview" class="inlineButton">Kola · bulk inclusion assays ↗</button><button id="moReview" class="inlineButton">Macao · quarry plan ↗</button><button id="mvReview" class="inlineButton">Maldives · reef survey ↗</button><button id="bnReview" class="inlineButton">Brunei · coal workings ↗</button><button id="myReview" class="inlineButton">Malaysia · quartz and Raman gases ↗</button><button id="hbReview" class="inlineButton">West Bank · quarry survey ↗</button><button id="saltReview" class="inlineButton">Halite · trapped brines ↗</button><button id="askReview" class="inlineButton">Bahrain · quarry reuse ↗</button><button id="omReview" class="inlineButton">Oman and Cyprus · trapped fluids ↗</button><button id="gbReview" class="inlineButton">UK · 449 yearbook checks ↗</button><button id="pnReview" class="inlineButton">Pennine fluids ↗</button><button id="ncReview" class="inlineButton">New Caledonia · sites and titles ↗</button><button id="dzReview" class="inlineButton">Dzhida · inclusion chemistry ↗</button><button id="smReview" class="inlineButton">Historical quarry checks ↗</button><button id="msReview" class="inlineButton">US and territories · mine reports ↗</button><button id="areaReview" class="inlineButton">Island quarries, Kuwait and Urals fluids ↗</button><button id="fReview" class="inlineButton">Gambia, Falklands, Caribbean and Slovak brines ↗</button><button id="plReview" class="inlineButton">Poland · extraction and Carpathian salt ↗</button><button id="clReview" class="inlineButton">Chile · mine plans and Escondida fluids ↗</button><button id="brReview" class="inlineButton">Brazil · mines and quartz fluids ↗</button><button id="shoreReview" class="inlineButton">Quarry walls and cave waters ↗</button><button id="caribReview" class="inlineButton">Caribbean quarries · volcanic brines ↗</button><button id="gulfReview" class="inlineButton">Gulf of Guinea quarries · Cameroon fluids ↗</button><button id="shReview" class="inlineButton">Saint Helena quarries · Ascension inclusions ↗</button><button id="gwReview" class="inlineButton">Guinea-Bissau · Farim and the 1990 map ↗</button><button id="cxReview" class="inlineButton">Christmas Island · quarry plans ↗</button><button id="eeReview" class="inlineButton">Estonia · annual extraction ↗</button><button id="fiReview" class="inlineButton">Finland · Åland and Pampalo ↗</button><button id="dmReview" class="inlineButton">Dominica · quarries and Antilles fluids ↗</button><button id="aqReview" class="inlineButton">Antarctica · quarries and fluids ↗</button><button id="awReview" class="inlineButton">Aruba · veins and assays ↗</button><button id="wqcReview" class="inlineButton">Coal samples · Donbas fluids ↗</button><button id="foReview" class="inlineButton">Faroe Islands · mineral growth ↗</button><button id="pacReview" class="inlineButton">Pacific · quarry register ↗</button><button id="kukReview" class="inlineButton">Bukuka · pit 18 ↗</button><button id="esReview" class="inlineButton">Spain · review 135 flagged positions ↗</button><button class="inlineButton" id="overlaps">Spain · compare 235 possible overlaps ↗</button><small id="mineHint"></small><div class="mineActions"><button class="mineAction" id="mineMap">Map results</button><button class="inlineButton" id="mineReset">Clear filters</button><span id="mineTotal"></span></div>'+
   '<div id="mineList"></div><div class="mineActions"><button class="inlineButton" id="minePrev">← Previous</button><span id="minePage"></span><button class="inlineButton" id="mineNext">Next →</button></div></div>')
  $('viewMaus').onclick=()=>restore({...empty(),source:'MV'})
  $('viewFootprints').onclick=()=>restore({...empty(),source:'TW'})
  $('yrReports').onclick=()=>yearbookView.open(data,returnToMines)
  $('worldReview').onclick=()=>mineResearch.countries(data,returnToMines)
  $('afReview').onclick=()=>afOpen(options.asm)
  $('kgReview').onclick=()=>shelf('kg')
  $('msReview').onclick=()=>shelf('us')
  $('askReview').onclick=()=>shelf('askar')
  $('lvbReview').onclick=()=>shelf('latvia')
  $('klReview').onclick=()=>shelf('kola')
  $('moReview').onclick=()=>shelf('macao')
  $('mvReview').onclick=()=>shelf('maldives')
  $('bnReview').onclick=()=>shelf('brunei')
  $('myReview').onclick=()=>shelf('malaysia')
  $('hbReview').onclick=()=>shelf('hebron')
  $('saltReview').onclick=()=>shelf('halite')
  $('omReview').onclick=()=>shelf('oman')
  $('gbReview').onclick=()=>shelf('gb')
  $('pnReview').onclick=()=>shelf('pennines')
  $('ncReview').onclick=()=>shelf('nc')
  $('smReview').onclick=()=>shelf('coasts')
  $('dzReview').onclick=()=>shelf('dzhida')
  $('areaReview').onclick=()=>areaView.open(data,'surveys',jump,directory)
  $('fReview').onclick=()=>frontierView.open(data,'sites',jump,directory)
  $('plReview').onclick=()=>polandView.open(data,'survey',jump,directory)
  $('clReview').onclick=()=>chileView.open(data,'survey',jump,directory)
  $('brReview').onclick=()=>brazilView.open(data,'survey',jump,directory)
  $('shoreReview').onclick=()=>shoreView.open(data,'cayman',jump,directory)
  $('caribReview').onclick=()=>caribbeanView.open(data,'estates',jump,directory)
  $('gulfReview').onclick=()=>gulfView.open(data,'island',jump,directory)
  $('shReview').onclick=()=>atlanticView.open(data,'sites',jump,directory)
  $('gwReview').onclick=()=>bissauView.open(data,'farim',jump,directory)
  $('cxReview').onclick=()=>christmasView.open(data,'quarry',jump,directory)
  $('eeReview').onclick=()=>estoniaView.open(data,'area/EGT-17565',jump,directory)
  $('fiReview').onclick=()=>finlandView.open(data,'mine/GTK-156',jump,directory)
  $('dmReview').onclick=()=>antillesView.open(data,'sites',jump,directory)
  $('aqReview').onclick=()=>polarView.open(data,'field',jump,directory)
  $('awReview').onclick=()=>arubaView.open(data,'marks',jump,directory)
  $('wqcReview').onclick=()=>coalView.open(data,'samples',jump,directory)
  $('foReview').onclick=()=>faroeView.open(data,'areas',jump,directory)
  $('pacReview').onclick=()=>pacific()
  $('kukReview').onclick=()=>mineResearch.view(data,'KUK-1',directory)
  $('overlaps').onclick=()=>spainView.overlapView(data)
  $('esReview').onclick=()=>spainView.open(data,'ES-0414004',true)
  const query=$('mineQuery'),good=$('mineGood'),country=$('mineRegion'),kind=$('mineKind'),same=$('mineSame')
  const fill=(el,list)=>{for(const [v,t] of list)el.add(new Option(t,v))}
  fill(good,[['','All listed commodities'],...commodityNames])
  function switchFeed(source){
   const footprint=landFeed(source)
   const disc=source==='D52',hjz=source==='HJZ',drin=source==='DRN',lake=source==='TZM',steppe=source==='KZO',namesOnly=source==='GN',community=source==='OSM',mode=disc?'D52':hjz?'HJZ':drin?'DRN':lake?'TZM':steppe?'KZO':namesOnly?'GN':community?'community':footprint?source:'mines'
   if(country.dataset.mode===mode)return
   country.dataset.mode=mode
   delete country.dataset.far
   good.disabled=same.disabled=disc||hjz||drin||lake||steppe||namesOnly||footprint||community
   kind.disabled=community
   good.value=same.value=''
   country.replaceChildren()
   kind.replaceChildren()
   fill(kind,Object.entries(disc?discLayer.tests:hjz?hijazLayer.tests:drin?drinLayer.tests:lake?lakeLayer.tests:steppe?temirLayer.tests:namesOnly?{...gnKinds,...gaz().features}:source==='MV'?{...landEvidence,waterPilot:'Water study · screened outlines',waterHalf:'Unmatched · frequent water in ≥ half',waterNone:'Unmatched · no water detected',waterUnknown:'Unmatched · too small or untested'}:footprint?landEvidence:evidence))
   kind.setAttribute('aria-label',disc?'Historic evidence':hjz?'Saudi survey references':drin?'Albania and Lebanon evidence':lake?'Tanzania map evidence':steppe?'Extraction register evidence':namesOnly?'Name or comparison':footprint?'Position within footprint':'Production evidence')
   fill(country,disc?discLayer.countries():hjz?[['','Saudi Arabia']]:drin?[['','Both countries'],['Albania','Albania'],['Lebanon','Lebanon']]:lake?[['','Tanzania']]:steppe?[['','Kazakhstan']]:namesOnly?[['','All name locations'],['outside','Outside the US'],...gaz().countries.filter(r=>+r.mapped).map(r=>['@'+r.code,r.name])]:community?[['','All mapped extracts'],...data.world.filter(r=>data.osm.stats.get(r.code)?.shown).map(r=>['@'+r.code,r.name])]:footprint?[['','All footprint locations'],['outside','Mapped outside the US'],...data.world.filter(r=>(source==='MV'?data.tw.mv:data.tw.stats).has(r.code)).map(r=>['@'+r.code,r.name]),['@','Unresolved map unit']]:
    [['','All countries & areas'],['outside','Outside the US'],...regionNames.map(k=>[k,k]),...data.world.filter(r=>r.point_records).map(r=>['@'+r.code,'Map · '+r.name])])
   query.placeholder=disc?'ID, mine, commodity code or method':hjz?'Site, surveyor or drill number':drin?'ID, district, permit or material':lake?'Map reference, district or pit':steppe?'Object ID, name or material':namesOnly?'Name, GN ID, outline or nearby record':community?'Way or relation ID, name, tag or edit':footprint?'Footprint ID, map unit or linked record':'Try Antamina, Grasberg or chalcopyrite'
  }
  const roles=publicAtlas?['ore','gangue']:['ore','gangue','significant','associated','alteration']
  fill(same,[['','All mines'],['any',label(key)+' · any role'],...roles.map(t=>[t,label(key)+' · '+t])])
  const feed=$('mineFeed')
  fill(feed,Object.entries(inventories))
  let page=0,found=[],draft={}
  const size=40
  function showPage(){
   $('mineList').innerHTML=found.slice(page*size,(page+1)*size).map(i=>{
    const r=data.rows[i],d=data.details[r[7]]
    return '<button class="mineItem" data-mine="'+i+'"><span><strong>'+esc(r[2]||'Unnamed site')+'</strong><small>'+esc([r[3],areaLabel(r),r[7]].filter(Boolean).join(' · '))+'</small></span>'+
     '<span>'+esc(names(r))+'<small class="'+(annual(r)?'mineAnnual':data.regional[r[7]]?'mineRegional':'mineOld')+'">'+esc(positionHolds.has(r[7])?'Position disputed · review':status(r))+'</small></span></button>'
   }).join('')||'<p>No records match this combination. Try another filter.</p>'
   $('mineList').scrollTop=0
   $('minePage').textContent=found.length?fmt(page+1)+' / '+fmt(Math.ceil(found.length/size)):''
   $('minePrev').disabled=!page;$('mineNext').disabled=(page+1)*size>=found.length
  }
  function archiveRegion(){
   const far=/^d(UY|BR|ZA|PH|TJ|TH|KH|TG|AY|IS|LB|KI|VO|NI)/.test(kind.value)?kind.value:kind.value.startsWith('dFE')
   if(country.dataset.mode!=='D52'||country.dataset.far===String(far))return
   const value=country.value
   country.replaceChildren()
   fill(country,typeof far==='string'?(far.startsWith('dNI')?nileLayer.countries(far):far.startsWith('dVO')?vohyLayer.countries(far):far.startsWith('dKI')?kianLayer.countries(far):far.startsWith('dLB')?[['','Lebanon']]:far.startsWith('dIS')||far==='dAYfield'?[['','Afghanistan']]:far.startsWith('dTG')?[['','Myanmar']]:far.startsWith('dKH')?[['','Cambodia']]:far.startsWith('dTH')?[['','Thailand']]:far.startsWith('dTJ')?[['','Tajikistan']]:far.startsWith('dPH')?[['','Philippines']]:far.startsWith('dZA')?[['','South Africa']]:far.startsWith('dBR')?[['','Brazil']]:far==='dUYgeo'?[['','Both countries'],['@UY','Uruguay'],['@BR','Brazil']]:[['','Uruguay']]):discLayer.countries(far))
   country.dataset.far=String(far)
   if([...country.options].some(t=>t.value===value))country.value=value
  }
  function update(){
   archiveRegion()
   draft={query:query.value,commodity:good.value,region:country.value,kind:kind.value,same:same.value,source:feed.value}
   found=select(draft);page=0
   const count=found.reduce((n,i)=>n+Number(annual(data.rows[i])),0)
   $('mineTotal').textContent=fmt(found.length)+(feed.value==='D52'||feed.value==='HJZ'||feed.value==='DRN'||feed.value==='TZM'?(found.length===1?' map reference':' map references'):feed.value==='KZO'?(found.length===1?' extraction object':' extraction objects'):feed.value==='GN'?(found.length===1?' name':' names'):feed.value==='OSM'?(found.length===1?' outline':' outlines'):landFeed(feed.value)?(found.length===1?' land footprint':' land footprints'):feed.value==='CZO'?(found.length===1?' observation':' observations'):feed.value==='NSO'?(found.length===1?' opening':' openings'):(found.length===1?' record':' records')+' · '+(feed.value==='PGI'||kind.value==='pgYield'?fmt(found.filter(i=>data.regional[data.rows[i][7]]?.pgi?.yes).length)+' with 2025 extraction amounts':fmt(count)+' with annual series'))
   $('mineMap').disabled=!found.length
   const context={
    CVC:'IGME 2009 · 1,434 historical stations. 265 share BDMIN metres and are omitted, 213 need a location check and 164 are indications. Nearby points may represent one working.',
    CAF:'Source: IPIS – International Peace Information Service vzw · 360 sites. Partial field and remote surveys. Coordinates reflect the latest location only.',
    COD:'Source: IPIS – International Peace Information Service vzw · 3,468 sites. Includes third-party reports. One border conflict remains off the map.',
    ICPE:'France · September 2019. Facility locations with precise coordinate flags. Activities can have different statuses. Mineral and production unconfirmed.',
    PH:'USGS OF 02-156 · reported mining or output. Approximate positions. Three markers use independent survey landmarks. Evidence ranges from deposit to district.',
    IGN:'IGN BD TOPO® · 25 Dec 2026 · Licence Ouverte 2.0. Mapped zones and reference points may overlap permits. No production or current status inferred.',
    CZO:'ČGS · survey points, including exploration, boreholes, collapses and non-workings. Outside all mine counts. 89 positions withheld. Try an ID_DD, town or GF reference.',
    NZQ:'GNS Science · 1,117 map symbols, 500 m accuracy. Search feature IDs, lithology and materials. Names, extraction dates and present activity are unresolved.',
    GIO:'Global Energy Monitor · iron ore · September 2026 v1 · CC BY 4.0. Project positions, including approximate locations.',
    LMF:'USGS 2013–15 · Latin America and Caribbean. Mine class includes some mills. Grouped capacity and source coordinates are preserved by row.',
    BAY:'Bavarian LfU · dated inventory including inactive sites. Survey drawings distinguish water and backfill.',
    SAX:'Saxon LfULG · operating and periodic records. No production quantities inferred.',
    LBG:'Brandenburg LBGR · registered sites including historical excavation under remediation.',
    KRN:'KRZN · Kleve, Viersen and Wesel. Interior markers derived from extraction areas.',
    DMF:'© DMF · Norway. Operating, inactive and closed records. No inference of current output.',
    KRE:'USGS 2024 Yearbook · position from cited tank imagery. No pit or entrance coordinates.',
    SWA:'USGS SWAsia · September 2021 inventory. Includes mixed mine and plant records. Status is historical.',
    NZA:'GNS Science · AQA quarry and satellite records. Status as supplied. Includes review files.',
    NZG:'GNS Science · GERM working names only. Extraction and present activity unresolved.',
    CNP:'USGS · China facility layer completed 2022. Study targets 2019. Includes development projects.',
    IPP:'USGS · Indo-Pacific facility layer completed 2023. Status as reported.',
    GCO:'Global Energy Monitor · coal · August 2026 · CC BY 4.0. Grouped by project with six individually reviewed features. Check status and competing positions.',
    ZAC:'South Africa · Cole 2026 · CC BY-NC 3.0. Operating survey coordinates. Check date and scope.',
    ZAD:'South Africa · D1. Approximate parent farm only. No excavation or production confirmed.',
    KML:'Kazakhstan · historical license interior. No working or current status confirmed.',
    XMI:'INEGI · topographic mine mark',
    XBA:'INEGI · material bank. Commodity unspecified.',
    XSA:'INEGI · artificial salina. Point inside a mapped area.',
    XDR:'Servicio Geológico Mexicano · 2026 directory. Activities as listed.',
    MXN:'INEGI · national mine symbol, 1:1,000,000',
    MXD:'INEGI · mine symbol, 1:250,000',
    MXB:'INEGI · mapped material source, 1:250,000. Use may be the only description.',
    LTQ:'GRPK · mapped quarry area. Current activity unknown.',
    LTP:'GRPK · peatland with worked or abandoned pit evidence at an interior point in the 2017–18 GPF inventory.',
    BEW:'Service public de Wallonie · 2010–2022 · CC BY 4.0. Includes plant, road and restoration areas.',
    BEF:'GDI-Vlaanderen · Databank Ondergrond Vlaanderen · Ontginningenatlas, 27 Dec 2026. Worked parcel references, distinct survey labels.',
    VGN:'Vegagerðin · Námuskrá · 27 Dec 2026 · CC BY 4.0. Selected and translated. Register material descriptions. IS 50V · Náttúrufræðistofnun.',
    JGR:'Japan · MLIT C30 gravel register, 1984 with changes to 1989. Modelled reference points. No production or active status implied.',
    GSJ:'Japan · GSJ, AIST · Naito report 73. Historical symbols, including repeated observations. Dates refer to printed maps. No current operation inferred.',
    MNF:'Mongolia · licence areas supported by feasibility index entries or survey reconstruction. Project references only. No excavation or current activity inferred.',
    MCA:'Mongolia · March 2025 mining licence areas with project evidence. Derived positions. Several licences may cover one operation. No operating status inferred.',
    BMA:'Bhutan DGM · public map points. Survey centres and project pins can refer to the same mine. No production date implied.',
    MCL:'Mongolia · historical coal map. The printed activity label applies to the source era. Positions are approximate.',
    QIN:'USGS · development projects, feasibility sites and paired Chinese facility coordinates. Check stage before inferring production.',
    KBA:'Kazakhstan · plans, allotments and deposit centres. Production unconfirmed.',
    KTG:'Kazakhstan · deposit, project and industrial references. Proposals may never have produced.',
    KQS:'Kazakhstan · approximate industrial or deposit references. See source review for placement limits.',
    ROM:'ANRMPSG · Romanian extraction perimeters. Inside point only. Actual working and present production uncertain.',
    SKG:'GKÚ Bratislava · official names. Location of the named feature, entrance and operating status unverified.',
    SKP:'OBÚ Bratislava · February 2025 permits. Largest checked parcel only. Extraction unverified.',
    HRE:'Croatian Ministry of Economy · JISMS · 26 Dec 2026. Includes closed fields. No production inferred.',
    SIR:'Slovenia · exploitation areas including expired rights. No production implied.',
    SIQ:'Slovenia · field survey of pits. Status at source, no legal finding.',
    SIM:'Slovenia · historical ore workings. Main mineral listed, recovery unknown.',
    SIC:'Slovenia · coal register with working evidence. Status may be historical.',
    BTM:'Bhutan · 29 DGM mine-layer centres. Surveyed areas, no current status.',
    BTQ:'Bhutan · 66 additional DGM quarry-layer centres. Titi also appears in the mine layer.',
    WFM:'Futuna · one inspected basalt quarry for the Leava wharf. Two plan zones, no separate output records.',
    CZU:'ČGS · historical references reviewed against RÚIAN mining districts. Search U numbers or district codes. One area can include several excavations.',
    CZB:'ČGS · deposit IDs with recorded extraction. A deposit may cover multiple mines or share ground with another ID. Search names, commodities, drawing numbers and GF archive references.',
    IOR:'Historical reef extraction · the marker locates the atoll. Pit limits unknown.',
    TKS:'NIWA · July 2005 visit. Two observed sectors and two historical references. Each can cover multiple digs.',
    TFA:'TAAF · island references for phosphate and guano extraction. Individual pits and quantities unknown.',
    LOM:'Regione Lombardia · Catasto cave. One marker per quarry ID. Archive dates and theme layers do not prove activity today.',
    CKI:'Turtle Beach · a reported extraction sector. Two West Island reserve locations are under review.',
    LVB:'LVĢMC · 2016–18 extraction accounts matched to deposit points. One deposit may include several workings. Dates are reporting years.',
   MOQ:'One historical quarry complex. Industrial concession only. The adjoining stone licence has no mapped boundary.',
    MVR:'Four broad reef references. One candidate locality and three sectors of named islands. Other mined sites remain unplaced.',
    BNC:'Brooketon Colliery · one approximate area marker. Heritage reserve identification provisional. Sales and exports are separate from mine production.',
    HBQ:'305 quarry symbols from a 2009/10 study of the southern West Bank. Map registration is approximate. Proposals do not show rehabilitation or current activity.',
    BHR:'Two land-use label centres from a 2017 map. Askar landfill reused quarry ground. The two labels may combine or subdivide actual workings.',
    ATI:'GeoSphere Austria · IRIS. Includes historical workings and prospects with an adit or shaft. Source country can differ from point location.',
    ATQ:'GeoSphere Austria · Documented pits and quarries. Listed material does not establish output.',
    PLY:'Pleiades contributors · CC BY 3.0. Ancient place references with individual accuracy limits. A shared name cannot identify a specific working.',
    AIM:'FUENTE: Instituto Geográfico Nacional de la República Argentina · Metadata 24 Oct 2021 · Extraction points. Inventory status only. Products from labels or PPO codes.',
    AIQ:'FUENTE: Instituto Geográfico Nacional de la República Argentina · Metadata 24 Oct 2021 · Representative points inside mapped quarry polygons. Area is not production.',
    SGA:'SEGEMAR · SIGAM · CC BY 4.0. Filtered deposit references with working names or reviewed Yearbook links. Commodity may be truncated in source. No production inferred.',
    KYA:'UN ESCAP · Kyrgyzstan. Historical catalogue references. Most positions are approximate plate symbols, potentially displaced by 10 km or more. Check before use.',
    TSR:'USGS CAREE · Reviewed mining subset only. Historical source status. Commodity tags do not establish rare earth production.',
    KQM:'Kerala DMG · Approximate state map symbols. Kilometre scale or coarser. No current status. Several codes may share a symbol.',
    KQF:'Kerala DoECC · Survey locations can describe several pits. Status refers to the field programme. Check the original row.',
    GHM:'Southern India · Midpoints of published lease bounds. May lie outside the excavation. Products and historical status come from the filing.',
    HKM:'Hong Kong · Historical map symbols or memoir grid references. Some symbols touch and are grouped. The legend alone does not establish production of every listed mineral.',
    HAR:'Eritrea · Nevsun 2017 map symbol. Harena produced from the gold cap. No current operation implied.',
    CVS:'Cabo Verde · Ramsar wetland reference only. No individual pan identified.',
    MCQ:'Morocco · 2012 inventory. Inferred survey grids screened with geoBoundaries © OpenStreetMap contributors, ODbL 1.0. Coordinates can be shared. Ac is historical. Au means other material, Ag means clay.',
    HIL:'Israel · Licence positions, interpreted as Israel TM. Several files may belong to one operation. Validity dates do not establish output.',
    OBG:'Nigeria · Akamkpa draft EIA. Former quarry plants proposed for reuse. Approximate project references.',
    TPQ:'Fonte dei dati: Regione Toscana – “Pietre Ornamentali e marmi (BD_PIOR)” · CC BY 4.0 · Positions transformed and grouped. Activity at survey only.',
    BPL:'Geological Survey of NSW · CC BY 4.0 · Pine Lodes occurrence and Report 42. One reference for three workings, sublode positions unresolved.',
    OAG:'Ontario · Aggregate Resources Act · Authority boundaries, including inactive ones. The location is a derived interior point. Contains information licensed under the Open Government Licence – Ontario.',
    MTO:'Ontario Ministry of Transportation · Point inside corresponding permit outline. Activity and material unknown. Contains information licensed under the Open Government Licence – Ontario.',
    PYC:'Paraguay · VMME. Quarry authorizations and renewals in the 2020–26 index. Several orders can refer to one site. Production and present operation unverified.',
    MAQ:'Türkiye · Marmora Asiatica. Surveyed quarry references. A and M in Prokonnesos are historical classes. No claim of current activity.',
    HAP:'Armenia · Geological Fund passports. Worked according to the scan. Map reference within 30 arcseconds per axis.',
    JOQ:'Jordan · MEMR quarry polygons. Interior references only. Activity unspecified.',
    FQY:'Fiji · MRD_WFL1 public quarry layer. Status as recorded. Current operation and licence unverified.',
    BHQ:'Bahamas · Robinson & Davis, 1999. Historical survey on San Salvador. Setting only, commodity unknown.',
    JMQ:'Jamaica · Mines and Geology Division, 2020 quarry licence labels. Approximate points, no present activity assumed.',
    JML:'Jamaica · 2019 Large Scale Quarry map. Historical active label only. A different number need not mean a different operation.',
    BBQ:'Barbados · Physical Development Plan, Map 14. Marker within a printed symbol. Multiple areas may belong to one operation.',
    PEL:'MINEM Peru · 2025 liabilities register, checked against 2024. Historical working. No inference of current activity.',
    PEH:'OSINERGMIN · earlier liabilities inventory, layer 25. May overlap later entries.',
    PEU:'OSINERGMIN · production unit point, layer 5. Historical status. A unit can have multiple workings.',
    PEM:'OSINERGMIN · metallic mining unit, layer 9. Representative point within the area.',
    PEN:'OSINERGMIN · nonmetallic mining unit, layer 10. Representative point within the area.',
    PEJ:'OSINERGMIN · open pit, layer 7. Representative interior point.',
    COT:'Colombia · ANM WebGIS and hosted titles. Point inside the recorded area, not an entrance. Includes historical titles. DIVIPOLA, RUCOM and payment data adapted under CC BY-SA 4.0. DANE via geoBoundaries CC BY 4.0.',
    CEB:'ANM Colombia · PARN 1206. Surveyed entrances, 22–25 October 2024. Emerald is the title context. Inspection status is historical.',
    ANB:'ANM · SIGMINE and SCM, Brazil, December 2026. Interior points checked against IBGE municipal boundaries. CFEM dates refer to payments. A title does not establish a working location, production or present operation.',
    RMP:'Rwanda Environment Management Authority · three catchment plans dated 2020. Coordinates read east first. Open Data Rwanda via geoBoundaries (CC BY 4.0) for administrative checks. Mine listings can share points and do not establish current activity.',
    BAQ:'Bulletin officiel du Burundi · seven issues, 2018–19. These are points inside historical permit areas. Working locations and current extraction remain unknown.',
    NMA:'Atlas of Namibia Team, 2022 · Namibia Nature Foundation · map 8.14 · CC BY 4.0. Interior points derived from 2020 mining areas. These identify licence areas and broad materials. No pit position, production or current status is implied.',
    ZBG:'Council for Geoscience · SANBI BGIS 2012 · adapted under CC BY-NC-SA 4.0. Historical status and commodity codes. Points may identify shafts, adits or workings. ABD conflicts with the legend. Dates and codes cannot establish current production.',
    MCN:'Clara Dallaire-Fortier · MinCan v4 · CC BY 4.0. Historical production, 1950–2022. A shared name or coordinate alone cannot identify a working. The displayed commodities occur in both source fields.',
    ITQ:'Università degli Studi della Tuscia · DEB · CC BY · Derived reference inside the largest polygon. No commodity field. Activity as catalogued, date uncertain.',
    EMD:'AZTI / EMODnet Human Activities · Aggregates extraction, 31 August 2026 · CC BY 4.0. Filtered reporting areas with positive removal. Area positions may represent many dredge tracks. See histories and corrections.',
    AEQ:'UAE Ministry of Climate Change and Environment · NYU archive · December 2018 download. Filtered locality references, with selected material labels from operator evidence. Historic status only.',
    SYK:'Finnish Environment Institute (Syke) · NOTTO · CC BY 4.0 · Positive extraction totals by permit, filtered and reprojected. Licensed material class only. Permit IDs can share a pit.',
    RAK:'Riksantikvaren · Kulturminner · NLOD 1.0 · Filtered and transformed heritage features. Includes Svalbard. One reference per selected item, possibly several at one operation.',
    KNO:'Kartverket · N50 Kartdata · CC BY 4.0 · Norway · Visible mine entrances and mapped open pits, including quarries and gravel pits. Area markers are derived interior points. Multiple features can belong to one mine.',
    FQC:'BRGM · Géorisques public underground quarry records. Several openings may share one working. A zero accuracy field leaves the uncertainty unknown. Commodity only where an extraction phrase supports it.',
    TPX:'ToposText · Agrileza marble quarry. A reference point in the valley, with no surveyed boundary.',
    SZU:'USGS mapped projections of underground workings. Marker inside an area, not a portal.',
    SZP:'USGS historic pit outlines. The shape can include reclaimed ground. Contents may be unspecified.',
    ZAP:'South African mining directory. Farm portion with overlapping mining land. Operator of the footprint unknown.',
    NTG:'NT Geological Survey · MODAT and STRIKE. Includes workings without confirmed output. Overlapping records retained.',
    HUP:'SZTFH · Interior references for mining plots. Permit material only. Historical Mezőzombor has no current holder on file.',
    HUG:'Lasselsberger · Operator GPS directions may mark access rather than the excavation. Plot reports can overlap.',
    SWR:'SGU · Surveyed mines and quarries. Historical workings included. Commodities indicate association only.',
    SDR:'SGU · Additional RM 139 working accounts in Dalarna, including trials and groups. Points may overlap older inventories.',
    NGM:'NGU · NLOD · mineral workings including trial sites. Deposit material does not establish production.',
    NGP:'NGU · NLOD · gravel pits and quarries including repurposed sites. Dates and current status vary.',
    GMA:'ISPRA · GeMMA. CC BY 4.0. Mining inventory including historical concessions. Dates do not establish production.',
    OAM:'NRCan · Orphaned and Abandoned Mines. Contains information licensed under the Open Government Licence – Canada.',
    YGD:'GeoYukon disturbance outlines. Contains information licensed under the Open Government Licence – Yukon.',
    YAU:'National Topographic Data Base, 1:50,000. Contains information licensed under the Open Government Licence – Canada.',
    YAT:'NTDB point symbols. Contains information licensed under the Open Government Licence – Canada.',
    YPM:'MINFILE and isotope compilation. Contains information licensed under the Open Government Licence – Yukon.',
    HEM:'Historic England · scheduled areas, including groups and mixed sites. '+langdonData.credit,
    NPM:'Historical grid cells. Distinct references may serve the same operation. Contains British Geological Survey materials © UKRI 2026.',
    BGP:'Contains British Geological Survey materials © UKRI 2026. Open index status only. Names can suggest a resource. Products come only from reviewed yearbook links. See UK · 449 yearbook checks.',
    NEA:'2003 Northeast Asia survey · historical deposits and placer districts with evidence of workings. Repeated tonnages are not additive.',
    GAZ:'GeoNames · CC BY 4.0 · 43 named features across 14 areas. Positions and labels are provisional. These entries alone cannot establish production.',
    ISL:'Island surveys · approximate positions. The Manx evidence panels compare nearby geology. Guadeloupe uses the 2014 production map.',
    YTQ:'Mayotte · three green symbols digitized from slide 18. The northern quarry names cannot be individually assigned from this map.',
    LV:'Latvia · Yearbook facilities with an overlapping licence and extraction limit. The point identifies the area only.',
    ADR:'Turu · 23 survey records. Six prospects, seven iron workings and ten stone references. Compare Llorts with Sedornet and the Ransol mines.',
    CTE:'Turu & Bertran · Cal Cotet, old and new workings. Spanish IGN boundary and original Lambert III coordinates.',
    SLA:'BRGM · surface yard at Salau. Compare two historical positions with the survey and inspect the Véronique inclusion readings.',
    DDP:'USGS 2010–5090–BB · six Belarus potash mine points with 2012 production status and one Ukrainian salt area with a 2000–01 production note. The printed shaft symbols differ from the database.',
    CYD:'Cyprus Department of Lands and Surveys · 22 mine and 75 quarry symbols. Communities come from a separate boundary layer. The source supplies no commodity or operating status. CC BY 4.0.',
    MDQ:'Expert-Grup · Resursele minerale din Republica Moldova. The 154 references mark localities with at least one section reported in operation. Open the section card for offsets and dates. Multiple records can share a location.',
    HAY:'Armenian Republican Geological Fund · 12 deposit references with documentary working evidence. Dates describe the evidence. Coordinates do not locate individual pits, shafts or samples.',
    IAA:'Geological Survey Ireland · 18,547 mapped areas. Dates describe source periods. Gravel can be a map category. CC BY 4.0.',
    IAP:'Geological Survey Ireland · 6,007 points. Select a point to see overlaps and evidence limits. CC BY 4.0.',
    SNG:'14 Singapore references · current lakes, a wetland, a reservoir and a meadow. Historical limits unknown. © OpenStreetMap contributors under ODbL 1.0.',
    MXA:'MinEx Consulting · 922 of 1,888 significant deposits. Requires a mine or working status. Approximate areas, possible overlap with other inventories.',
    DIA:'PRIO · historical production areas. One river or field can include many workings. Coordinates have variable accuracy.',
    TSP:'Pure Earth · screening locations. Products shown only where named. No pit coordinates or present status established.',
    TDF:'IPIS – International Peace Information Service vzw · two approximate diamond survey areas covering five sites.',
    RFD:'Rosgeolfond and Micon · approximate diamond working regions. The catalogue warns ±60 arcminutes.',
    KDM:'Lucara · geographic property reference. Compare the UTM position and licence corners.',
    FJP:'One open pit reconstructed from a collar plan. No type specimen assigned to the excavation.',
    LUX:'11 quarry areas, 6 mineral survey points and 3 published gallery entrances. Historical status and border conflicts on each card.',
    GL:'Eleven Greenland sites · 23 historical accounts. Includes districts and one adit with disputed production. Open Nalunaq for fluid chemistry.',
    KUK:'Three historical tungsten workings. Markers are centres of study areas. No pit positions or current operating status.',
    PTQ:'Portugal · 851 DGEG cadastral numbers under Pedreira, covering 878 features. Licence areas only. Three source features lack material labels. No production inferred.',
    CAN:'Natural Resources Canada · Map 900A, 2025. Seven processing-only entries omitted. Open a record to compare earlier listings from 2018 onward. No production quantities inferred.',
    TTM:'Mining applications only · 59 notices, six positions held and two later filings linked. A notice does not prove extraction.',
    TLM:'Seven licence areas · zones and datum inferred. No production or individual commodity assumed.',
    MUS:'Surveyed property · quarry and processing works. The centroid is approximate.',
    NPI:'© Norwegian Polar Institute · 27 map symbols. Mine class reflects the source. Accuracy words have no numerical tolerance.',
    QRY:'Independent sampling sites · zone and datum inferred. No quarry boundaries.',
    CHQ:'Bundesamt für Landestopografie swisstopo · 11 surveys. 1,609 features across 753 municipalities. Status at source. Repeated IDs and overlapping sites retained.',
    AFG:'Orris & Bliss · 2002. 91 records with working evidence. Associated minerals are not necessarily products. Regional use only, at 1:1,000,000 or smaller scale. Historical names and statuses retained.',
    NSW:'Geological Survey of NSW · CC BY 4.0 · 9,177 survey records include 143 linked occurrence references. Status at entry. Search “distinct positions”, “tied commodity ranks” or “occurrence reference only”.',
    PGI:'7,342 deposit references. Extraction entries are in the 2025 Polish tables on each card, separate from the multi-year series filter.',
    SLT:'Three historic salt mines. The markers are approximate map symbols. Five samples with primary brine chemistry belong to mine 9.',
    CLM:'11,234 Chilean installations in 8,496 operation IDs. An installation can be abandoned while the operation stays listed. Search by ID, name or mineral in Spanish or English.',
    SGB:'3,911 working exposures and 4,685 occurrence proxies. Search in Portuguese or English, by station ID, or use UF-MG for Minas Gerais. Activity at entry only. Recovered products unknown.',
    ASQ:'One Tutuila aggregate quarry · platform estimate from aerial landmarks. Present activity unknown.',
    KYQ:'11 reference areas · the 2024 report covers a road corridor. Two proposed quarries stay off the globe.',
    BMQ:'Quarry sections in Bermuda · wall locations from field papers. Two Wilkinson sites belong to one working.',
    CLQ:'2015 quarry class on three main islands. No current activity implied. Review the colour matches before counting operations.',
    SKN:'2021 programme · approximate marks. Indian Castle has two positions and conflicting operator assignments.',
    MSA:'Lower Belham Valley · one working area for several firms. No individual pit location inferred.',
    INEA:'São Tomé · six labels and seven symbols in Fig. 51. Allow hundreds of metres. No Príncipe sites in this source.',
    BKO:'Equatorial Guinea · two field references on Bioko. No mainland coverage in these studies. Concessions are separate.',
    SHQ:'Saint Helena · approximate working areas. Three quarry symbols and two locality reconstructions. Current activity and boundaries unknown.',
    DGGM:'Guinea-Bissau · 1990 mineral map with UN inventory. Kilometre-scale references only. Two Finete records share an area. Current status unknown.',
    GW:'Guinea-Bissau · Farim trial cut and Surrire quarry. Positions read from project maps. No present-day operation inferred.',
    CX:'Christmas Island · two public MINEDEX points. The earlier limestone quarry extends north of the registered expansion. Three Australian references remain separate.',
    EGT:'Estonia · 610 areas linked to extraction in 2008–24. Six have only below-precision reports. Points mark present polygons, not mine entrances or historical faces.',
    GTK:'GTK · 214 mine IDs across Finland and Åland. Three development projects report extraction. Main product and reported coproducts are separate from the deposit mineral list.',
    AXH:'Åland · three historical extraction areas. The points mark registered remains. One area can contain many pits.',
    DMQ:'Dominica · 13 symbols in the 2016 plan and one reported entrance. Possible overlap. Check the undated operator list separately.',
    AQP:'Antarctica · 10 historical aggregate areas at McMurdo and one Casey quarry. Approximate map references. Includes a rubble pile. No present status inferred.',
    AWM:'Aruba · 1912 topographic map. 21 crossed-tool marks and two phosphate labels. Approximate historical references. No operation count or current activity implied.',
    WQC:'USGS WoCQI · 539 named coal sample groups. Locations can refer to product sampling, cores or broad areas. Production and current status unknown.',
    FOQ:'Faroese Environment Agency, Umhvørvisstovan · 31 mapped quarry areas. Operators, commodities and production unknown.',
    PAC:'Ten approximate quarry records from report figures, including two positions for Q3, and one Fiji property reference. See the Pacific register for unplaced accounts.',
    NSM:'Nova Scotia · 5 producer and 181 past producer reports. All 356 survey positions are mapped. Search commodity or mineral names. Reported minerals may be associated with the deposit.',
    NSO:'Nova Scotia · separate inventory of abandoned openings. Multiple openings may belong to one mine. Search by type, locality or ShaftID. Locations are approximate. No access implied.',
    SA:'SARIG · 2,243 mines, 1,975 quarries, 813 pits or cuts and 380 diggings. Search operation type or host rock. One deposit per number. Status at inventory date. 111 unclear or ineligible and 10 outside the regional screen omitted.',
    SGU:'SGU · survey of mines and mining areas. A period can omit earlier working. Tonnes of ore and waste are cumulative. The positive ore filter excludes one zero and nine missing values.',
    BFC:'DREAL · quarries in operation on 2 February 2026. Permitted amounts only. One position withheld for a department mismatch.',
    BRE:'BRGM · active quarries in the 2017 Brittany inventory. 212 source entries represent 211 positions. Combined rows retain both source numbers.',
    ES:'IGME · historical industrial rock and mineral workings. 2 originals restored, 47 UTM reconstructions, 14 further survey matches and 72 held. 286 lack province labels. Search English or Spanish terms. A combined commodity label leaves the mineral uncertain.',
    QCQ:'SIGÉOM · Québec stone quarries. Original status codes CA, CF and CI retained. Some positions represent properties or samples.',
    QCN:'SIGÉOM · active and closed nonmetal mines. MINR fields describe the locality. Extraction of each mineral is unverified.',
    QCM:'SIGÉOM · 346 active or closed ore bodies at 318 deposits. Separate bodies can share a name or position. Element symbols do not establish native minerals.',
    FGE:'DREAL · Grand Est only. One interior point per quarry footprint. Material classes can be broad. No reported capacity is counted as production.',
    AFR:'USGS Africa · 2017–18. One point per facility ID. Assumed active is a survey label. Consult individual commodity rows for conflicting statuses and representative positions.',
    MEA:'USGS Middle East · 2006 report. Historical mines and quarries with numeric positions only.',
    ASI:'USGS Asia and Pacific · 2007. Positions are historical and can represent mining areas.',
    NEU:'USGS Northern and Central Eurasia · 2007. Unnamed facilities use a locality label. A location can have several commodities.',
    EUR:'USGS Europe · 2006–08. Historical commodity records may overlap at a mine.',
    LAC:'USGS Latin America and Canada · 2004–05 survey data. Includes joint mine and plant sites.',
    TAS:'Tasmania · mines, quarries and alluvial workings by status. Abandoned entries may have no production evidence. Only explicit gangue fields enter the network.',
    PL:'Machów only · former sulfur mine. See the study for celestine inclusions. Other minerals are not verified products.',
    GA:'Geoscience Australia · 2025 map. Only operating and care and maintenance layers. Commodity groups are legend categories. State records may overlap.',
    IEQ:'Geological Survey Ireland · Quarry Directory 2014. Status refers to 2012. Repeated products and outputs can refer to one quarry. Current activity unknown.',
    VIC:'Victoria · production centres only. Operating dates and current activity unknown. Primary and secondary commodities are listed separately from production fields.',
    WLS:'Natural Resources Wales · centres of disused metal mines. Blank ore and operating dates remain unknown. Codes are shown as reported.',
    QLD:'Queensland · 15,350 of 16,287 records are abandoned. Source dates range from 1967 to 2020, with two undated. Current operation is unverified.',
    PE:'Peru · 68 of 358 public mines have reported output. Select “Peru production entries” to see the original units and periods on the site cards.',
    ON:'Ontario · Producing and past producing categories only, including 720 low-tonnage past producers. The commodity list does not establish recovered amounts.'
   }
   $('mineHint').textContent=kind.value.startsWith('water')?'12 selected tiles · 1984–2024. Frequent means at least 50% water occurrence. Unmatched requires no public position or tested overlap. Comparison filters require 25 cells.':landFeed(feed.value)?footprintView.credit(feed.value)+' Interior tests include all public positions, excluding separate openings.':country.value.startsWith('@')?'Public primary positions strictly inside Natural Earth map units. Original country labels remain on each card.':same.value?'Only linked mineral fields count. The Spanish, Nova Scotia, Québec and Grand Est records are searchable through names and commodities. They are excluded from this mineral network filter.':
     context[feed.value]||'USGS status is historical. Annual figures can include estimates. A site listing alone cannot confirm recovery of each product.'
   if(!$('mineHint').textContent.includes('Source: IPIS')&&found.some(i=>data.regional[data.rows[i][7]]?.survey))
    $('mineHint').textContent+=' Source: IPIS – International Peace Information Service vzw.'
   if(feed.value==='D52')$('mineHint').innerHTML=['dNIwet','dNIhole','dNIid','dNIlead','dNIhalf','dNIquarry'].includes(kind.value)?'<a href="#registers/nile/wetar/Wetar">Wetar review</a> · <a href="#registers/nile/regions/I0">Permit evidence</a><br>'+(['dNIwet','dNIhole'].includes(kind.value)?'ICMM · CC BY 4.0 and Merdeka. Mine reference and drill collars in separate layers.':'BIG · Area markers only. Permits and footprint overlaps do not confirm extraction.'):['dNIic','dNIpit','dNIplant','dNIaway','dNImove','dNIplus'].includes(kind.value)?'<a href="#registers/nile/facilities">ICMM © 2026 · adapted CC BY 4.0</a> · <a href="#registers/nile/bearings/All">What moved?</a> · <a href="#registers/nile/held">70 held</a><br>November · industrial listings. Some group several sites. The publisher excludes quarries and many small operations.':kind.value.startsWith('dNI')?'<a href="#registers/nile/bearings/All">ICMM</a> · '+'<a href="#registers/nile/quarries/Q1">King Edward Cove</a> · <a href="#registers/nile/pelambres">Los Pelambres</a> · <a href="#registers/nile/countries/SA">Saudi survey</a> · <a href="#registers/nile/countries/TW">Taiwan</a> · <a href="#registers/nile/district/I">Kwekwe</a> · <a href="#registers/nile/countries/ZW">Country gaps</a> · <a href="#registers/nile/names/N231089">Kirwa</a> · <a href="#registers/nile/fluids/V2-18">Imonga fluids</a><br>'+(kind.value==='dNIgs'?'Historical evidence · approximate locations, no current operations implied.':kind.value==='dNIage'?'Los Pelambres–Frontera · 26 ages at 22 positions. Sample coordinates have no assigned pit or fluid identity.':kind.value==='dNIsa'||kind.value==='dNIwork'?'2016 survey · repeated positions, historical labels and mineral occurrences. Current activity unverified.':kind.value==='dNIz'||kind.value==='dNInew'?'Blenkinsop (JCU) · approximate historical gold locations. Anonymous rows can overlap.':kind.value==='dNIk'?'Field stations from Appendix II. Gold workings have no confirmed point.':kind.value==='dNIu'||kind.value==='dNIw'?'2020 occurrence symbols · approximate positions only. Each printed symbol spans several km.':'GeoNames · CC BY 4.0. Names may be historic or shared. Commodity only where coded.'):kind.value.startsWith('dVO')?'<a href="#registers/vohy/countries/MZ">Country gaps</a> · <a href="#registers/vohy/pairs/MGd039">Survey changes</a> · <a href="#registers/vohy/gas/EQ9-13">Ianapera</a><br>3,701 mapped · 133 held. Two of three Production labels pass the location checks.':kind.value.startsWith('dKI')?'<a href="#registers/kian/countries/MG">Gem survey</a> · <a href="#registers/kian/facilities/F13">Facilities</a> · <a href="#registers/kian/marks/B32">Emerald fluids</a><br>Reference locations only. Production dates can refer to a whole area.':kind.value.startsWith('dLB')?'<a href="#registers/qadisha/groups/1450">Quarry register</a> · <a href="#registers/qadisha/fluids/BQ-2-d">Qadisha Cave</a><br>Amber outlines show cadastral areas. Exact workings are unknown.':kind.value.startsWith('dIS')?'<a href="#registers/ish/openings/KP03">Coal plans</a> · <a href="#registers/ish/positions/248">Ishpushta</a> · <a href="#registers/ish/kamar/KS">Emeralds</a><br>Archive references. A survey may include many marks for one mine.':kind.value==='dAYfield'?'<a href="#registers/aynak/facilities/5-25">Afghan facilities</a> · <a href="#registers/aynak/fluids/F05">Aynak fluids</a><br>One historical ruby survey endpoint and three geological stations.':kind.value.startsWith('dTG')?'<a href="#registers/tagu/regions/M06">Coverage and holds</a> · <a href="#registers/tagu/locations/1">Tagu adits</a><br>'+({dTGadit:'Three approximate symbols. Grid and scale disagree.',dTGhot:'23 historical thermal entries. Present activity unknown.',dTGwork:'43 with dated quantities and 48 other reviews. Check each passage.',dTGindex:'428 of 536 entries. Includes springs and unworked localities.'})[kind.value]:kind.value==='dKHarea'?'<a href="#registers/mekong/areas/265">307 ODC records</a> · <a href="#registers/mekong/windows/104-15">Compare limestone sites</a><br>164 area references. Includes applications and exploration.':kind.value==='dKHrock'?'<a href="#registers/mekong/deposits/040">137 JICA records</a> · <a href="#registers/mekong/zircon/Z2">Zircon inclusions</a><br>116 approximate mineral localities. Extraction unconfirmed.':kind.value==='dKHmine'?'<a href="#registers/mekong/facilities/0009">Open operator evidence</a><br>Approximate symbol from Fig. 12. Datum uncertain.':kind.value==='dTHsurvey'?'<a href="#registers/ranong/nam/31895">Si Wichian · 25 survey legs</a> · <a href="#registers/ranong/water/WW0714">Pit water</a><br>Approximate survey centre. Pit and sampling positions unresolved.':kind.value==='dTHplan'?'<a href="#registers/ranong/plans/25361">Ranong · application plan</a> · <a href="#registers/ranong/provinces/THA-069">Rights</a> · <a href="#registers/ranong/inclusions/T9-1">Chatree inclusions</a><br>Approximate locations. Excavations unknown.':kind.value.startsWith('dTH')?'<a href="#registers/lampang/positions/ASI-1408">Chatree</a> · <a href="#registers/lampang/ledger/THA-068">Provinces</a> · <a href="#registers/lampang/fluids/IA">Huai Kham On</a><br>'+lampangLayer.credit():kind.value.startsWith('dTJ')?'<a href="#registers/jilau/centres/TJA-1">Coordinate review</a> · <a href="#registers/jilau/rights/P27-1">Licences</a> · <a href="#registers/jilau/fluids/F3a">Inclusions</a><br>'+jilauLayer.credit():kind.value.startsWith('dPH')?'<a href="#registers/suyoc/trials/246-WGS84">Hinatuan</a> · Survey dates unknown. Rights and barangays show areas only. <a href="#registers/suyoc/towns/0702251004">Biga permits</a> · <a href="#registers/suyoc/thermal/Q6">Suyoc inclusions</a>':kind.value.startsWith('dZA')?'Directory parcels · some numbers are inferred. <a href="#registers/bellevue/land/11879-1-1">Inspect Rietvlei</a> · <a href="#registers/bellevue/core/83-81">Explore the separate Bellevue core</a>':kind.value.startsWith('dBR')?'SGB · survey stations. Rock and commodity fields differ. <a href="#registers/faces/sheet/MM-0127">Check the Billig working</a> · <a href="#registers/faces/test/AP50-1">Test topaz fluids</a>':kind.value.startsWith('dUY')?(kind.value==='dUYgeo'?'Geode studies · ten sample positions and seven mine references. <a href="#registers/artigas/samples/LC-07">Check the two candidates</a>':'DINAMIGE · survey cards. Only 49 mapped cards describe extraction or workings. <a href="#registers/artigas/countries/UY">Coverage and holds</a>') :kind.value.startsWith('dFERos')?'Rosnedra · proposed areas. Interior labels, no confirmation of extraction. <a href="#registers/koryak/rivers">River evidence</a> · <a href="#registers/koryak/held">11 held</a>':kind.value.startsWith('dFE')?kind.value==='dFEShaft'?'Two approximate shaft symbols from Smith (1970). <a href="#registers/creeks/shafts">Map evidence</a>':'<a href="#registers/creeks/areas">1998 outlines</a> · <a href="#registers/creeks/empty">Coverage gaps</a> · <a href="#registers/far/districts">13 Russian districts</a> · <a href="#registers/far/groups">Karalveem fluids</a> · <a href="#registers/far/held">40 held</a>. Squares · 1997 positions. Gold lines · 1998 district map. No present activity inferred.':kind.value==='dN6'?'2017 USGS symbols · approximate mine or deposit locations. <a href="#registers/taimyr/map/N6-9">Compare older positions</a>':'<a href="#northpacific">North Pacific</a> · <a href="#norilsk">Norilsk map</a> · USGS historical references. Producer labels describe archive records. <a href="#registers/disc/countries">Compare country gaps</a>'
   else if(feed.value==='HJZ')$('mineHint').innerHTML='58 historical descriptions, three plan references and 16 exploration holes. 14 held. <a href="#registers/hijaz">Inspect maps and fluid records</a>'
   else if(feed.value==='DRN')$('mineHint').innerHTML='ASIG · AKBN · SHGJSH · AUB. Amber outlines are historical areas, mint outlines are permits. Stations and resource points can overlap them. 59 withheld. <a href="#registers/drin">Compare evidence and waters</a>'
   if(feed.value==='TZM')$('mineHint').innerHTML='AngloGold 2025 pit plan and IPIS 2019 symbols. Boxes show printed marks. Site counts and activity unresolved. '+esc(lakeData.credit)+' · <a href="#registers/lake/areas">Check the evidence</a>'
   if(feed.value==='KZO')$('mineHint').innerHTML='Kazakhstan · e-Qazyna. Each marker labels an extraction area. Materials refer to the description. Production unresolved. <a href="#registers/temir/objects">Inspect all 247 entries</a>'
   if(feed.value==='GN')$('mineHint').innerHTML=gnCredit()+' · 145 names withheld. Inside mapped land and within 250 m are separate tests. No mine totals added. <a href="#registers/cairn/coverage">Compare coverage</a>'
   if(feed.value==='OSM')$('mineHint').innerHTML=osmCredit()+' · Geofabrik · 75 files for 74 areas. Shared downloads split by map interior. No verified output. '+pacFile('OSM-review','245 held')
   showPage()
  }
  function restore(o){switchFeed(o.source);query.value=o.query;good.value=o.commodity;kind.value=o.kind;archiveRegion();country.value=o.region;same.value=o.same;feed.value=o.source;update()}
  function mapResults(i){
   const candidate=i??found.find(j=>!positionHolds.has(data.rows[j][7]))??found[0]
   const dispute=candidate==null?null:positionHolds.get(data.rows[candidate][7])
   if(dispute)return shelf(dispute)
   options=draft;modal.close();toggle.checked=true;filters()
   if(small())fold(true)
   if(i!==undefined||found.length===1){
    stack=[marker(i??found[0])];zoom=Math.max(zoom,5);show(0,true)
   }else if(found.length){
    orient(...data.rows[candidate].slice(0,2));zoom=options.region&&options.region!=='outside'?2:1;render()
   }
  }
  $('mineList').onclick=e=>{const b=e.target.closest('[data-mine]');if(b)mapResults(+b.dataset.mine)}
  $('mineMap').onclick=()=>mapResults()
  $('mineReset').onclick=()=>restore(empty())
  $('mineNext').onclick=()=>{page++;showPage()}
  $('minePrev').onclick=()=>{page--;showPage()}
  query.oninput=update
  for(const el of [good,country,kind,same,feed])el.onchange=update
  feed.onchange=()=>{switchFeed(feed.value);update()}
  restore(typeof queryText==='string'?{...empty(),source:inventory,query:queryText}:options)
  if(!small())query.focus()
 }
 browse.onclick=async()=>{if(await ready()){note.hidden=!toggle.checked;directory()}}
 toggle.onchange=async()=>{if(!toggle.checked||await ready())filters()}
 $('record').addEventListener('click',e=>{
  if(e.target.dataset.pyr)return jump(e.target.dataset.pyr)
  if(e.target.dataset.sh)return shelf(e.target.dataset.sh)
  const area=e.target.closest('[data-area-study]')?.dataset.areaStudy
  if(area)return areaView.open(data,area,jump,directory)
  const fr=e.target.closest('[data-frontier]')?.dataset.frontier
  if(fr)return frontierView.open(data,fr,jump,directory)
  const pl=e.target.closest('[data-pl]')?.dataset.pl
  if(pl)return polandView.open(data,pl,jump,directory)
  const cl=e.target.closest('[data-cl]')?.dataset.cl
  if(cl)return chileView.open(data,cl,jump,directory)
  const br=e.target.closest('[data-br]')?.dataset.br
  if(br)return brazilView.open(data,br,jump,directory)
  const shore=e.target.closest('[data-shore]')?.dataset.shore
  if(shore)return shoreView.open(data,shore,jump,directory)
  const carib=e.target.closest('[data-carib]')?.dataset.carib
  if(carib)return caribbeanView.open(data,carib,jump,directory)
  const gulf=e.target.closest('[data-gulf]')?.dataset.gulf
  if(gulf)return gulfView.open(data,gulf,jump,directory)
  const shq=e.target.closest('[data-shq]')?.dataset.shq
  if(shq)return atlanticView.open(data,shq,jump,directory)
  const gw=e.target.closest('[data-gw]')?.dataset.gw
  if(gw)return bissauView.open(data,gw,jump,directory)
  const cx=e.target.closest('[data-cx]')?.dataset.cx
  if(cx)return christmasView.open(data,cx,jump,directory)
  const ee=e.target.closest('[data-ee]')?.dataset.ee
  if(ee)return estoniaView.open(data,ee,jump,directory)
  const fi=e.target.closest('[data-fi]')?.dataset.fi
  if(fi)return finlandView.open(data,fi,jump,directory)
  const dm=e.target.closest('[data-dm]')?.dataset.dm
  if(dm)return antillesView.open(data,dm,jump,directory)
  const aq=e.target.closest('[data-aq]')?.dataset.aq
  if(aq)return polarView.open(data,aq,jump,directory)
  const aw=e.target.closest('[data-aw]')?.dataset.aw
  if(aw)return arubaView.open(data,aw,jump,directory)
  const wqc=e.target.closest('[data-wqc]')?.dataset.wqc
  if(wqc)return wqc==='back'?directory():wqc.startsWith('point/')?jump(wqc.slice(6)):coalView.open(data,wqc,jump,directory)
  const fo=e.target.closest('[data-fo]')?.dataset.fo
  if(fo)return fo.startsWith('point/')?jump(fo.slice(6)):faroeView.open(data,fo,jump,directory)
  if(e.target.dataset.gnJump)return jump(e.target.dataset.gnJump,false,+e.target.dataset.gnPos)
  if(e.target.dataset.osmArea)return returnToMines('osm:'+e.target.dataset.osmArea)
  if(e.target.dataset.osmKey)return jump(e.target.dataset.osmKey)
  if(e.target.dataset.footkey)return jump(e.target.dataset.footkey,false,+e.target.dataset.footpos)
  if(e.target.dataset.phPeer)return jump(e.target.dataset.phPeer)
  if(e.target.id==='trOpen')return trepca()
  if(e.target.id==='chFluids')return alpineStudy()
  if(e.target.dataset.swiss)return jump(e.target.dataset.swiss)
  if(e.target.id==='afGo')return afOpen()
  if(e.target.id==='afPockets')return afghanView.fluids(data,()=>afOpen(),jump)
  if(e.target.id==='bhOpen')return brokenHill()
  if(e.target.id==='tuOpen')return tuvatu()
  if(e.target.dataset.pacarea)return pacific(e.target.dataset.pacarea)
  if(e.target.dataset.facilityId)yearbookView.open(data,returnToMines,data.islandReviews[e.target.dataset.facilityId]?({TTO:'TT',TLS:'TL',MUS:'MU'})[e.target.dataset.facilityId.slice(0,3)]:e.target.dataset.facilityId==='FJI0004'?'FJ':e.target.dataset.facilityId==='SLB0002'?'SB':({LVA:'LV',NCL:'NC',GBR:'GB',KGZ:'KG'})[e.target.dataset.facilityId.slice(0,3)]||'GL',e.target.dataset.facilityId)
  if(e.target.id==='ivFluids')yearbookView.fluids(data,returnToMines)
  if(e.target.dataset.kuk)mineResearch.view(data,e.target.dataset.kuk,directory)
  if(e.target.dataset.overlap)spainView.overlapView(data,e.target.dataset.overlap)
  if(e.target.dataset.lead)spainView.open(data,e.target.dataset.lead,true)
  if(e.target.dataset.nspoint){
   const r=inspected.row
   const pt=data.regional[r[7]].nsPoints.find(p=>p[2]===Number(e.target.dataset.nspoint))
   stack=[make([...pt.slice(0,2),...r.slice(2)],2,inspected.info)]
   zoom=Math.max(zoom,8);show(0,true)
  }
  if(e.target.id==='mineYears')history(inspected.row)
  if(e.target.id==='mineReturn')directory()
  if(e.target.id==='esRestored')spainView.open(data,inspected.row[7],true)
 })
 async function jump(id,fromLink=false,position=1){
  if(!await ready())return
  if(fromLink&&location.hash!=='#mine/'+id)return
  if(positionHolds.has(id))return shelf(positionHolds.get(id))
  const i=data.tw.rowIndex.get(id)
  if(i===undefined)return
  let index=i
  if(position>1){
   let seen=1
   const extra=data.extra.findIndex(p=>p[0]===i&&++seen===position)
   if(extra<0)return
   index=data.rows.length+extra
  }
  modal.close()
  // Hash links and evidence buttons need the same archive layer behind the selected card.
  const archiveKind=id==='NIL-WETAR'?'dNIwet':id.startsWith('NIL-WD')?'dNIhole':id.startsWith('NIL-WP')?'dNIid':id.startsWith('NIL-ICMM')?'dNIic':id.startsWith('NIL-')?/^NIL-Q/.test(id)?'dNIgs':/^NIL-(Zr|Mo)/.test(id)?'dNIage':/^NIL-[MI]/.test(id)?'dNIsa':id.startsWith('NIL-Z')?'dNIz':id.startsWith('NIL-U')?'dNIu':id.startsWith('NIL-K')?'dNIk':'dNIall':id.startsWith('VOH-')?'dVOall':id==='KIG-KIAN'?'dKIplace':id.startsWith('KIG-')?'dKIall':id==='QDZ-CAVE'?'dLBcave':id.startsWith('QDZ-')?'dLBzone':id.startsWith('ISH-N')?'dISgaz':id==='ISH-KS'?'dISgem':id.startsWith('ISH-')?'dISmap':id.startsWith('AYF-')?'dAYfield':id.startsWith('TGA-')?'dTGadit':id.startsWith('TGB-')?'dTGindex':id.startsWith('KHC-')?'dKHarea':id.startsWith('KHD-')?'dKHrock':id.startsWith('KHM-')?'dKHmine':id==='RAN-31895'?'dTHsurvey':id.startsWith('RAN-')?'dTHplan':id.startsWith('LPT-')?'dTHmap':id.startsWith('TJA-')?'dTJcentre':id.startsWith('TJO-')?'dTJmap':id.startsWith('PHH-')?'dPHrights':id.startsWith('PHS-')?'dPHmet':id.startsWith('PHB-')?'dPHvii':id.startsWith('PHX-')?'dPHname':id.startsWith('BVP-')?'dZAland':id.startsWith('AFB-')?'dBRall':id.startsWith('UY-')?'dUYall':/^(BRG|LC)-/.test(id)?'dUYgeo':id.startsWith('RN-')?'dFERos':id.startsWith('TAM-')?'dFEShaft':id.startsWith('FEP-')?'dFEP':id.startsWith('FEL-')?'dFEL':id.startsWith('N6-')?'dN6':''
  if(fromLink){
   associations.change('')
   $('occ').checked=$('water').checked=false
   options={...empty(),kind:archiveKind,source:source(data.rows[i])}
  }else options={...empty(),query:id,kind:archiveKind,source:discMark(data.rows[i])?'D52':hijazMark(data.rows[i])?'HJZ':drinMark(data.rows[i])?'DRN':lakeMark(data.rows[i])?'TZM':kz(data.rows[i])?'KZO':gn(data.rows[i])?'GN':source(data.rows[i])==='CZO'?'CZO':osm(data.rows[i])?'OSM':tw(data.rows[i])?source(data.rows[i]):''}
  toggle.checked=true;filters()
  if(small())fold(true)
  stack=[marker(index)];zoom=Math.max(zoom,/^d(UY|BR|ZA|PH|TJ|TH|KH|TG|AY|IS|LB|KI|VO|NI)/.test(archiveKind)?28:archiveKind==='dFERos'?24:archiveKind==='dFEShaft'?12:5);show(0,true)
 }
 function returnToMines(region){
  if(region==='fo')return faroeView.open(data,'areas',jump,directory)
  if(region?.startsWith('pac:'))return pacific(region.slice(4))
  if(region?.startsWith('gn:')){
   options={...empty(),source:'GN',region:region==='gn:'?'':'@'+region.slice(3)}
   if(toggle.checked)filters()
   return directory()
  }
  if(region?.startsWith('osm:')){
   options={...empty(),source:'OSM',region:region==='osm:'?'':'@'+region.slice(4)}
   if(toggle.checked)filters()
   return directory()
  }
  if(region?.startsWith('tw:')||region?.startsWith('mv:')){
   options={...empty(),source:region.slice(0,2).toUpperCase(),region:region.length===3?'':'@'+region.slice(3)}
   if(toggle.checked)filters()
   directory()
   return
  }
  directory()
  if(region){
   $('mineReset').click()
   $('mineRegion').value=region
   $('mineRegion').onchange()
  }
 }
 async function followMine(){
  const tzRoute=/^#tanzania\/(sites|diamonds|geita|links)(?:\/(\d{1,5}))?$/.exec(location.hash)
  if(tzRoute)return tanzaniaView.open(tzRoute[1],tzRoute[2])
  const pipesRoute=/^#pipes\/(fields|siberia|karowe|fluids|phases|links)(?:\/(\d{1,5}))?$/.exec(location.hash)
  if(pipesRoute)return pipesView.open(pipesRoute[1],pipesRoute[2])
  const reefRoute=/^#reef\/(udu|diamond|gases|audit|links)(?:\/(\d{1,3}))?$/.exec(location.hash)
  if(reefRoute)return reefView.open(reefRoute[1],reefRoute[2])
  const cabinetRoute=/^#cabinet\/(sites|borders|fluids|catalogue|countries|journal|growth)(?:\/(\d{1,4}|[A-Z]{2}))?$/.exec(location.hash)
  if(cabinetRoute)return cabinetView.open(cabinetRoute[1],cabinetRoute[2])
  const sectionRoute=/^#field-notes\/(bukuka|greenland|glacier|fluorite)$/.exec(location.hash)
  if(sectionRoute)return arcticView.open(sectionRoute[1])
  const sheetPage=/^#registers(?:\/(cananea(?:\/(?:land|survey|entries|deposits|samples|fit|fluids|growth|identity|samplesLab|thermal|veins|plan|urals)(?:\/[A-Za-z0-9_-]+)?)?|plata(?:\/(?:symbols|sheets|comparisons|directory|groups|coahuila|pilote|growth|harbour)(?:\/[A-Za-z0-9-]+)?)?|nemunas(?:\/(?:areas|labels|yearbook|history|peat|inclusions|water|baltic|growth|museum)(?:\/[A-Za-z0-9-]+)?)?|belgium(?:\/(?:wallonia|flanders|history|permits|yearbook|raman|fluids|growth|archive)(?:\/[A-Za-z0-9-]+)?)?|namur(?:\/(?:quarries|holes|reports|archive|spectra|thermal|growth|populations|jreadings|jchain|jgrowth)(?:\/[A-Za-z0-9-]+)?)?|gravel(?:\/(?:curves|members|positions|takatori|fluids|growth)(?:\/[A-Za-z0-9-]+)?)?|naito(?:\/(?:catalogue|editions|sheets|facilities|khajuu|vertices|raman|fluids|growth)(?:\/[A-Za-z0-9-]+)?)?|eruu(?:\/(?:sites|archive|checks|planning|filings|history|corners|geometry|production|trail|inclusions|compositions|gases|growth|formation)(?:\/[A-Za-z0-9-]+)?)?|anas(?:\/(?:licences|reports|pairs|timeline|land|facilities|cases|quarry|labs|fluids|marks|growth|isotopes)(?:\/[A-Za-z0-9-]+)?)?|paro(?:\/(?:portal|comparisons|facilities|visits|deposits|samples|assays|archive|inclusions|populations|raman|growth|relations|urals)(?:\/[A-Za-z0-9-]+)?)?|qin(?:\/(?:facilities|projects|positions|evidence|boundaries|output|analyses|cells|checks|thermal|limits|growth|galleries|archive)(?:\/[A-Za-z0-9-]+)?)?|kalba(?:\/(?:sites|outlines|notices|workings|development|isotopes|order|histograms|inclusions|assays|archive)(?:\/[A-Za-z0-9-]+)?)?|azzer(?:\/(?:reviews|comparisons|events|farms|diamonds|output|deposits|gas|leach|ions|thermal|growth|inland|archive)(?:\/[A-Za-z0-9-]+)?)?|kafubu(?:\/(?:americas|earlier|africa|links|fluids|growth|archive|populations)(?:\/[A-Za-z0-9-]+)?)?|erz(?:\/(?:workings|links|historic|plans|sheets|fluorite|quartz|growth)(?:\/[A-Za-z0-9._-]+)?)?|fjord(?:\/(?:workings|permits|links|archive|growth|thermal|gas|bulk)(?:\/[A-Za-z0-9-]+)?)?|kachin(?:\/(?:groups|sites|links|assays|sulfur|isotopes|thermal|growth)(?:\/[A-Za-z0-9-]+)?)?|waikato(?:\/(?:quarries|relations|review|permits|inside|output|history|thermal|chemistry|comparison|gas|growth)(?:\/[A-Za-z0-9.\-]+)?)?|baksan(?:\/(?:sites|links|legacy|timeline|chemistry|thermal|growth|ages)(?:\/[A-Za-z0-9.\-]+)?)?|taiga(?:\/(?:cases|sites|permits|aliases|evidence|fluids|growth|local)(?:\/[A-Za-z0-9.\-]+)?)?|forge(?:\/(?:projects|facilities|inspections|growth|analyses|thermal|review)(?:\/[A-Za-z0-9.\-]+)?)?|veld(?:\/(?:sites|directory|operations|land|licenses|facilities|growth|ranges|extracts)(?:\/[A-Za-z0-9.\-]+)?)?|turgai(?:\/(?:sites|plans|specimens|growth|thermal|elements|gas|raman)(?:\/[A-Za-z0-9.\-]+)?)?|sary(?:\/(?:sites|facilities|pits|prospects|ore|growth|thermal|analyses)(?:\/[A-Za-z0-9.\-]+)?)?|carpath(?:\/(?:sites|facilities|stone|growth|summaries|panels|readings)(?:\/[A-Za-z0-9.\-]+)?)?|tatry(?:\/(?:names|permits|registers|output|thermal|fluids|facilities|growth)(?:\/[A-Za-z0-9.\-]+)?)?|adria(?:\/(?:sites(?:\/HRE-\d+)?|districts|overlaps|limits|facilities(?:\/HRV\d+)?|growth|fluids(?:\/[AZ]\d+)?|thermal))?|sava(?:\/(?:sites(?:\/SI[RMQC]-\d+)?|districts|overlaps|bulletin|facilities(?:\/SVN\d+)?|growth|fluids(?:\/[IR]\d+)?|thermal|rocks))?|druk(?:\/(?:sites(?:\/BT[MQ]-\d+)?|leases(?:\/[BC]\d+-\d+)?|facilities(?:\/BTN\d+)?|output|archive|fluids))?|iris(?:\/(?:cuts|swiss|leach|ratios|record|border|koralpe|facilities|periods|archive|windows)(?:\/[A-Za-z0-9_-]+)?)?|terrace(?:\/(?:sites|deposits|sequence|annual|inclusions|growth|waters|archive)(?:\/[A-Za-z0-9_-]+)?)?|pamir(?:\/(?:controls|atlas|tien|gold|facilities|windows|pairs|growth|fluids|inclusions|bulk|compare|archive)(?:\/[A-Za-z0-9_-]+)?)?|ghat(?:\/(?:traverse|windows|contrasts|marks|stops|field|links|lists|map|waters|leases|growth|fluids|profiles|oxygen)(?:\/[A-Za-z0-9_-]+)?)?|rift(?:\/(?:section|windows|hits|pairs|growth|thermal|endpoints|extracts|cells|isotopes|sulphur|leads|labels|kannur|harbour|belt|salt|vertices|links)(?:\/[A-Za-z0-9_-]+)?)?|grove(?:\/(?:groups|analyses|cells|growth|areas|hits|localities|neighbours|grids|quarries|sites|permits)(?:\/[A-Za-z0-9_-]+)?)?|pine(?:\/(?:areas|pools|hits|labels|growth|groups|quartz|datolite|water|helium|carrara|tuscany|sheets)(?:\/[A-Za-z0-9._-]+)?)?|sud(?:\/(?:fits|stress|names|symbols|register|pairs|growth|groups|quarries|overlaps|contacts|tuscany|themes|lakes)(?:\/[A-Za-z0-9_-]+)?)?|lode(?:\/(?:areas|members|quarries|survey|growth|groups|analyses|sites|common|partial)(?:\/[A-Za-z0-9_-]+)?)?|suyoc(?:\/(?:towns|directory|survey|projects|yearbook|thermal|growth|isotopes|rights|profiles|editions|trials|catalogue|balatoc|events)(?:\/[A-Za-z0-9-]+)?)?|nile(?:\/(?:wetar|regions|permits|drilling|barite|facilities|bearings|held|barun|duo|isotope|collars|quarries|photos|dates|pelambres|fia|living|archive|mods|missing|rights|thermal|bulk|peaks|events|gold|district|assays|gas|reefs|names|countries|marks|stations|areas|fluids|samples|groups|summary|growth|historic|places)(?:\/[A-Za-z0-9_-]+)?)?|vohy(?:\/(?:sites|countries|pairs|census|gas|growth)(?:\/[A-Za-z0-9-]+)?)?|bary(?:\/(?:mines|samples|spectra|profiles|fluids|pairs|growth|optical|checks)(?:\/[A-Za-z0-9-]+)?)?|kian(?:\/(?:sites|countries|groups|deposits|facilities|marks|bins|thermal|growth|raman)(?:\/[A-Za-z0-9-]+)?)?|qadisha(?:\/(?:groups|parcels|zones|matches|facilities|fluids|means|calcite|breaks|dates)(?:\/[A-Za-z0-9-]+)?)?|ish(?:\/(?:openings|sections|positions|gazetteer|kamar|observations|host)(?:\/[A-Za-z0-9-]+)?)?|aynak(?:\/(?:facilities|positions|districts|provinces|cores|fluids|assays|growth)(?:\/[A-Za-z0-9-]+)?)?|tagu(?:\/(?:atlas|locations|regions|agreements|growth|fluids)(?:\/[A-Za-z0-9-]+)?)?|mekong(?:\/(?:areas|facilities|provinces|deposits|windows|growth|inclusions|zircon)(?:\/[A-Za-z0-9-]+)?)?|ranong(?:\/(?:plans|rights|history|provinces|inclusions|growth|nam|water|legs)(?:\/[A-Za-z0-9-]+)?)?|lampang(?:\/(?:areas|ledger|positions|directory|facilities|fluids|growth|isotopes)(?:\/[A-Za-z0-9-]+)?)?|jilau(?:\/(?:centres|conflicts|areas|rights|yearbook|fluids|evidence)(?:\/[A-Za-z0-9-]+)?)?|bellevue(?:\/(?:land|leads|core|thermal|sheet|gas|growth)(?:\/[A-Za-z0-9-]+)?)?|faces(?:\/(?:stations|sheet|boundary|review|coverage|rocks|fluids|test|growth)(?:\/[A-Za-z0-9-]+)?)?|artigas(?:\/(?:samples|cards|held|grid|stages|brazil|growth|water|hydrogen|inclusions|countries)(?:\/[A-Za-z0-9-]+)?)?|koryak(?:\/(?:rivers|orders|held|fluids|peaks|growth)(?:\/[A-Za-z0-9-]+)?)?|creeks(?:\/(?:areas|empty|cycles|shafts|fluids|growth)(?:\/[A-Za-z0-9-]+)?)?|far(?:\/(?:districts|survey|held|groups|growth|bulk|kekura)(?:\/[A-Za-z0-9-]+)?)?|taimyr(?:\/(?:map|history|core|growth|fluids|groups|extracts)(?:\/[A-Za-z0-9-]+)?)?|disc(?:\/(?:cases|sites|countries|pasto|growth)(?:\/[A-Za-z0-9-]+)?)?|hijaz(?:\/(?:workings|anchors|drills|facilities|samples|editions|growth|thermal)(?:\/[A-Za-z0-9_.-]+)?)?|drin(?:\/(?:kcira|history|permits|register|deposits|quarries|field|zones|yearbook|samples|populations|epma|growth)(?:\/[A-Za-z0-9_.-]+)?)?|lake(?:\/(?:areas|survey|pits|annual|fields|statements|sample|growth|assays|bins)(?:\/[A-Za-z0-9_.-]+)?)?|temir(?:\/(?:objects|contracts|karaganda|control|emerald|bins|textures)(?:\/[A-Za-z0-9_.-]+)?)?|cairn(?:\/(?:coverage|held|distances|thermal|ratios|chemistry|growth)(?:\/[A-Za-z0-9_.-]+)?)?|parana(?:\/(?:sites|orders|links|thermal|veins|cells|marks|growth|controls)(?:\/[A-Za-z0-9_-]+)?)?|marble(?:\/(?:quarries|outlines|samples|forms|fluids|thermal|marks|stages|growth)(?:\/[A-Za-z0-9_-]+)?)?|jetty(?:\/(?:sites|areas|malta|fluids|thermal|ratios|means|growth)(?:\/[A-Za-z0-9_-]+)?)?|harbour(?:\/(?:quarries|pairs|survey|resources|yearbook|fluids|thermal|leaches|growth)(?:\/[A-Za-z0-9_-]+)?)?|landing(?:\/(?:sites|checks|section|quartz|fluids|growth)(?:\/[A-Za-z0-9_-]+)?)?|manto(?:\/(?:windows|pairs|plaka|quarries|events|contrasts|fluids|workings|earlier|units|links)(?:\/[A-Za-z0-9_-]+)?)?|orebody(?:\/(?:portals|titles|quarters|fees|windows|pairs|events|inclusions|cunas|bukuka)(?:\/[A-Za-z0-9_-]+)?)?|lavra(?:\/(?:windows|field|pairs|events|inclusions|models|titles|groups|juruti)(?:\/[A-Za-z0-9_-]+)?)?|tarn(?:\/(?:windows|aligned|pairs|evidence|gas|isotopes|thermal|trace|rwanda|burundi)(?:\/[A-Za-z0-9_-]+)?)?|rutile(?:\/(?:windows|pairs|hill|history|inclusions|growth|sites|links|uganda)(?:\/[A-Za-z0-9_-]+)?)?|karoo(?:\/(?:field|windows|pairs|assays|growth|sites|leads|sheba|resources)(?:\/[A-Za-z0-9_-]+)?)?|facet(?:\/(?:windows|records|sequence|fluids|ranges|growth|sites|korea|malta)(?:\/[A-Za-z0-9_-]+)?)?|scarp(?:\/(?:sites|areas|quarters|decrees|facilities|decisions|zones|crystals|wells|growth|archive|bands|stability)(?:\/[A-Za-z0-9_-]+)?)?|emirates(?:\/(?:transects|pairs|scenarios|rain|growth|hosts|pore|records|plants|facilities)(?:\/[A-Za-z0-9_-]+)?)?|suomi(?:\/(?:cases|contrast|fluids|populations|ratios|cores|growth|road|facilities|near|holds|records)(?:\/[A-Za-z0-9_-]+)?)?|agder(?:\/(?:plans|fit|strips|growth|bars|series|cases|pairs|north|records)(?:\/[A-Za-z0-9_-]+)?)?|knipan(?:\/(?:corridor|strips|leads|growth|zones|shifts|trace|plateaus|tests|vectors|cases|pairs|records)(?:\/[A-Za-z0-9_-]+)?)?|craie(?:\/(?:sands|lists|cases|galleries|inside|borders|departments|growth|fluids|contrasts|assays|isotopes|field)(?:\/[A-Za-z0-9_-]+)?)?|attica(?:\/(?:vein|spots|growth|lists|geode|fluids|isotopes|leach|grid|places|oxford)(?:\/[A-Za-z0-9_-]+)?)?|reefmap(?:\/(?:areas|parcels|reserves|facilities|trails|laser|check|means|contrast|archive)(?:\/[A-Za-z0-9_-]+)?)?|tanami(?:\/(?:pairs|binghi|record|events|fluids|groups|contrast|callie|conflicts|windows)(?:\/[A-Za-z0-9_-]+)?)?|matra(?:\/(?:koralpe|modes|record|gps|recsk|links|events|fluids|balance|windows)(?:\/[A-Za-z0-9_-]+)?)?|berg(?:\/(?:growth|contrast|samples|episodes|archive|regions|nasa|strip|fluids|mix|calcite|record|border|field|windows)(?:\/[A-Za-z0-9_-]+)?)?|ngu(?:\/(?:windows|pairs|controls|frikstad|record|positions|quartz|growth|vanna|plot)(?:\/[A-Za-z0-9_-]+)?)?|gemma(?:\/(?:windows|links|record|survey|notice|growth|halite|compare|basin|means)(?:\/[A-Za-z0-9_-]+)?)?|oam(?:\/(?:windows|pairs|record|nova|yukon|events|thermal|gas|laser|bounds|counts|pit)(?:\/[A-Za-z0-9_-]+)?)?|yukon(?:\/(?:windows|pairs|juneau|depths|audit|area|overlap|producer|isotope|spots|gas|thermal|belle|keg|events|pit)(?:\/[A-Za-z0-9_-]+)?)?|langdon(?:\/(?:trial|cases|records|area|grid|levels|hosts|timing|pit)(?:\/[A-Za-z0-9_-]+)?)?|fells(?:\/(?:mix|samples|events|coast|history|locations|omit)(?:\/[A-Za-z0-9-]+)?)?|pripyat(?:\/(?:shafts|ions|growth|heat|malta|coverage|check)(?:\/[A-Za-z0-9-]+)?)?|cyprus(?:\/(?:map|history|facilities|phoenix|salt|troodos|laser|chem|thermal|bukuka)(?:\/[A-Za-z0-9_]+)?)?|moldova(?:\/(?:map|cards|links|plan|cave|water|salt|units|bukuka)(?:\/[A-Za-z0-9_+-]+)?)?|armenia(?:\/(?:map|cards|ore|names|bounds|pairs|grid|chart|fluids|order)(?:\/[A-Za-z0-9_-]+)?)?|ireland(?:\/(?:links|gaps|growth|water|plots(?:\/\d{1,3})?|helium(?:\/[1-5])?|readings(?:\/\d{1,3})?|means))?|chita(?:\/(?:archive|lugokan(?:\/[1-4])?|compare|growth|passports(?:\/\d+)?|fluid(?:\/[DS]\d\d)?|bulk(?:\/[A-Za-z0-9_%/]+)?))?|matapu(?:\/plan)?|qmap(?:\/[MC]\d+)?|hauraki(?:\/(?:chem|thermal|models|growth))?|former(?:\/\d-\d{4})?|bytiz(?:\/(?:thermal|bulk|growth|isotopes|archive))?|czech(?:\/\d{7})?|diego|trebic(?:\/[1-8])?|islands(?:\/(?:TKS-[1-4]|TFA-[12]))?|sayan(?:\/(?:growth|kultuma|positions))?|lombardy(?:\/\d+)?|gorno(?:\/(?:raman|growth))?|tin(?:\/growth)?|latvia(?:\/(?:totals|growth|calcite|201[678]-\d+-\d+))?|kola(?:\/(?:tuva|growth|totals))?|macao|maldives(?:\/(?:stations|[A-W]))?|brunei(?:\/(?:coal|trade))?|malaysia(?:\/(?:growth|bau|heat))?|hebron(?:\/HBQ-\d{2}-\d{3})?|halite(?:\/(?:core|[1-4]))?|askar|oman(?:\/(?:[1-4]|calcite|thermal))?|gb(?:\/GBR\d{4})?|pennines(?:\/(?:[1-9]|[12]\d))?|nc(?:\/(?:NC[MQRP]|C[12])-\d+)?|cagou|coasts|dzhida(?:\/[1-9])?|kg(?:\/(?:26|25|all|cancel|issued)\/\d+)?|us(?:\/\d{7})?|kumtor|fluid(?:\/(?:[1-9]|1[012]))?|growth))?$/.exec(location.hash)
  if(sheetPage&&await ready())return shelf(sheetPage[1]||'kg')
  const areaPage=/^#areas(?:\/(surveys|fluids|history|matrix))?$/.exec(location.hash)
  if(areaPage&&await ready())return areaView.open(data,areaPage[1]||'surveys',jump,directory)
  const fPage=/^#frontiers(?:\/(sites|brine|growth|heat))?$/.exec(location.hash)
  if(fPage&&await ready())return frontierView.open(data,fPage[1]||'sites',jump,directory)
  const plPage=/^#poland(?:\/(survey|overlap|solotvyno|growth|ions|comparison|archive))?$/.exec(location.hash)
  if(plPage&&await ready())return polandView.open(data,plPage[1]||'survey',jump,directory)
  const clPage=/^#chile(?:\/(survey|escondida|chemistry|plot|access|FAENA-\d+))?$/.exec(location.hash)
  if(clPage&&await ready())return chileView.open(data,clPage[1]||'survey',jump,directory)
  const brPage=/^#brazil(?:\/(survey|lamego|cuiaba|leach))?$/.exec(location.hash)
  if(brPage&&await ready())return brazilView.open(data,brPage[1]||'survey',jump,directory)
  const shorePage=/^#shore(?:\/(cayman|bermuda|larga|tutuila|KYQ-(?:[1-9]|1[01])|BMQ-[123]|group\/\d{1,2}b?))?$/.exec(location.hash)
  if(shorePage&&await ready())return shoreView.open(data,shorePage[1]||'cayman',jump,directory)
  const caribPage=/^#caribbean(?:\/(estates|land|valley|brines|SKN-(?:[1-9]|1[01])|CLQ-(?:[1-9]|1\d|2[0-2])|MSA-1))?$/.exec(location.hash)
  if(caribPage&&await ready())return caribbeanView.open(data,caribPage[1]||'estates',jump,directory)
  const gulfPage=/^#gulf(?:\/(island|bioko|fluids|textures|INEA-[1-6]|BKO-[12]))?$/.exec(location.hash)
  if(gulfPage&&await ready())return gulfView.open(data,gulfPage[1]||'island',jump,directory)
  const shPage=/^#atlantic(?:\/(sites|history|brine|archive|SHQ-[1-5]))?$/.exec(location.hash)
  if(shPage&&await ready())return atlanticView.open(data,shPage[1]||'sites',jump,directory)
  const gw=/^#bissau(?:\/(farim|sites(?:\/\d+)?|water|growth|output|surrire))?$/.exec(location.hash)
  if(gw&&await ready())return bissauView.open(data,gw[1]||'farim',jump,directory)
  const cx=/^#christmas(?:\/(quarry|mine|records|archive|growth|assay)(?:\/(TW-\d+))?)?$/.exec(location.hash)
  if(cx&&await ready())return christmasView.open(data,(cx[1]||'quarry')+(cx[2]?'/'+cx[2]:''),jump,directory)
  const ee=/^#estonia(?:\/(area|entry|plans|totals|kalana)(?:\/(EGT-\d+|\d+))?)?$/.exec(location.hash)
  if(ee&&await ready())return estoniaView.open(data,(ee[1]||'area')+(ee[2]?'/'+ee[2]:''),jump,directory)
  const fi=/^#finland(?:\/(mine|islands|groups|chem|lapland|sequence|nearby)(?:\/(GTK-\d+|AXH-\d+|\d+))?)?$/.exec(location.hash)
  if(fi&&await ready())return finlandView.open(data,(fi[1]||'mine')+(fi[2]?'/'+fi[2]:''),jump,directory)
  const dm=/^#antilles(?:\/(sites|operators|survey|quartz|raman|order|solid)(?:\/(DMQ-\d+|\d+|first|z\d+))?)?$/.exec(location.hash)
  if(dm&&await ready())return antillesView.open(data,(dm[1]||'sites')+(dm[2]?'/'+dm[2]:''),jump,directory)
  const aq=/^#antarctica(?:\/(field|older|casey|pending|fluids|growth)(?:\/(AQP-\d+|melt))?)?$/.exec(location.hash)
  if(aq&&await ready())return polarView.open(data,(aq[1]||'field')+(aq[2]?'/'+aq[2]:''),jump,directory)
  const aw=/^#aruba(?:\/(marks|survey|lots|controls))?$/.exec(location.hash)
  if(aw&&await ready())return arubaView.open(data,aw[1]||'marks',jump,directory)
  const coal=/^#coal(?:\/(donbas|archive|ice|pairs|held|[MAP]\d+))?$/.exec(location.hash)
  if(coal&&await ready())return coalView.open(data,/^[MAP]/.test(coal[1])?'row/'+coal[1]:coal[1]||'samples',jump,directory)
  const fo=/^#faroes(?:\/(areas|sites|cores|growth|fluids))?$/.exec(location.hash)
  if((fo||location.hash==='#lopra')&&await ready())return faroeView.open(data,fo?(fo[1]||'areas'):'fluids',jump,directory)
  const archived=/^#(?:disc(?:\/([A-Z]{2}))?|norilsk|northpacific|tammany|placers|gaps98|rosnedra|rosgaps|wetarmine|wetardrills|idpermits|idquarries|idhalf|idleads|icall|icmines|icplants|icoutside|icmoves|icadded|covequarries|pelambrestime|saudimods|saudiwork|zimgold|zimgaps|worldmines|worldgaps|worldquarries|worldabandoned|worldores|ugminerals|ugwolfram|kapoeta|vohy|afdeposits|afprojects|afproduction|ofre|ofrc|gems|gemmines|gemgaps|gemruby|gemsapphire|gememerald|kian|lbzones|qadisha|afcoal|afadits|afnames|afemerald|ayfield|tagu|mmlist|mmhot|mmwork|khmine|khareas|khrock|thsurvey|thplans|thareas|thmine|thquarry|thgoods|thedge|tjwork|tjareas|tjmine|tjquarry|tjedits|phwork|phrights|phmet|phop|phstopped|phvii|phoutput|phprojects|zaportions|zakeys|brtitles|bropen|brfaces|brgaps|brreview|brsheet|artigas|geodes|uycards)$/.exec(location.hash)
  if(archived&&await ready()&&location.hash===archived[0]){
   options={...empty(),source:'D52',kind:location.hash==='#wetarmine'?'dNIwet':location.hash==='#wetardrills'?'dNIhole':location.hash==='#idpermits'?'dNIid':location.hash==='#idhalf'?'dNIhalf':location.hash==='#idleads'?'dNIlead':location.hash==='#idquarries'?'dNIquarry':location.hash==='#icall'?'dNIic':location.hash==='#icmines'?'dNIpit':location.hash==='#icplants'?'dNIplant':location.hash==='#icoutside'?'dNIaway':location.hash==='#icmoves'?'dNImove':location.hash==='#icadded'?'dNIplus':location.hash==='#covequarries'?'dNIgs':location.hash==='#pelambrestime'?'dNIage':location.hash==='#saudimods'?'dNIsa':location.hash==='#saudiwork'?'dNIwork':location.hash==='#zimgold'?'dNIz':location.hash==='#zimgaps'?'dNInew':location.hash==='#worldmines'?'dNIall':location.hash==='#worldgaps'?'dNIoutside':location.hash==='#worldquarries'?'dNIq':location.hash==='#worldabandoned'?'dNIab':location.hash==='#worldores'?'dNIore':location.hash==='#ugminerals'?'dNIu':location.hash==='#ugwolfram'?'dNIw':location.hash==='#kapoeta'?'dNIk':location.hash==='#vohy'?'dVOall':location.hash==='#afdeposits'?'dVOd':location.hash==='#afprojects'?'dVOx':location.hash==='#afproduction'?'dVOp':location.hash==='#ofre'?'dVOe':location.hash==='#ofrc'?'dVOc':location.hash==='#gems'?'dKIall':location.hash==='#gemmines'?'dKIprod':location.hash==='#gemgaps'?'dKIout':location.hash==='#gemruby'?'dKIruby':location.hash==='#gemsapphire'?'dKIsapp':location.hash==='#gememerald'?'dKIemer':location.hash==='#kian'?'dKIplace':location.hash==='#lbzones'?'dLBzone':location.hash==='#qadisha'?'dLBcave':location.hash==='#afcoal'?'dISmap':location.hash==='#afadits'?'dISadit':location.hash==='#afnames'?'dISgaz':location.hash==='#afemerald'?'dISgem':location.hash==='#ayfield'?'dAYfield':location.hash==='#tagu'?'dTGadit':location.hash==='#mmlist'?'dTGindex':location.hash==='#mmhot'?'dTGhot':location.hash==='#mmwork'?'dTGwork':location.hash==='#khmine'?'dKHmine':location.hash==='#khareas'?'dKHarea':location.hash==='#khrock'?'dKHrock':location.hash==='#thsurvey'?'dTHsurvey':location.hash==='#thplans'?'dTHplan':location.hash==='#thareas'?'dTHmap':location.hash==='#thmine'?'dTHmine':location.hash==='#thquarry'?'dTHquarry':location.hash==='#thgoods'?'dTHgoods':location.hash==='#thedge'?'dTHedge':location.hash==='#tjwork'?'dTJcentre':location.hash==='#tjareas'?'dTJmap':location.hash==='#tjmine'?'dTJmine':location.hash==='#tjquarry'?'dTJquarry':location.hash==='#tjedits'?'dTJedit':location.hash==='#phrights'?'dPHrights':location.hash==='#phwork'?'dPHall':location.hash==='#phmet'?'dPHmet':location.hash==='#phop'?'dPHop':location.hash==='#phstopped'?'dPHpast':location.hash==='#phvii'?'dPHvii':location.hash==='#phoutput'?'dPHout':location.hash==='#phprojects'?'dPHname':location.hash==='#zaportions'?'dZAland':location.hash==='#zakeys'?'dZAold':location.hash==='#brtitles'?'dBRtitle':location.hash==='#bropen'?'dBRopen':location.hash==='#brfaces'?'dBRall':location.hash==='#brgaps'?'dBRgap':location.hash==='#brreview'?'dBRreview':location.hash==='#brsheet'?'dBRsheet':location.hash==='#artigas'?'dUYwork':location.hash==='#uycards'?'dUYall':location.hash==='#geodes'?'dUYgeo':location.hash==='#rosnedra'?'dFERos':location.hash==='#rosgaps'?'dFERosGap':location.hash==='#tammany'?'dFEShaft':location.hash==='#placers'?'dFEP':location.hash==='#gaps98'?'dFEGap':location.hash==='#northpacific'?'dFE':location.hash==='#norilsk'?'dN6':'',region:archived[1]?'@'+archived[1]:''}
   if(toggle.checked)filters()
   return directory()
  }
  if(location.hash==='#hijaz'&&await ready()&&location.hash==='#hijaz'){
   options={...empty(),source:'HJZ'}
   if(toggle.checked)filters()
   return directory()
  }
  if(location.hash==='#drin'&&await ready()&&location.hash==='#drin'){
   options={...empty(),source:'DRN'}
   if(toggle.checked)filters()
   return directory()
  }
  if(location.hash==='#lake'&&await ready()&&location.hash==='#lake'){
   options={...empty(),source:'TZM'}
   if(toggle.checked)filters()
   return directory()
  }
  if(location.hash==='#kazakhstan'&&await ready()&&location.hash==='#kazakhstan'){
   options={...empty(),source:'KZO'}
   if(toggle.checked)filters()
   return directory()
  }
  const gnFeed=/^#named(?:\/([A-Z]{2}))?$/.exec(location.hash)
  if(gnFeed&&await ready()&&location.hash===gnFeed[0])return returnToMines('gn:'+(gaz().countries.some(r=>r.code===gnFeed[1]&&+r.mapped)?gnFeed[1]:''))
  const community=/^#quarries(?:\/([A-Z]{2}))?$/.exec(location.hash)
  if(community&&await ready())return returnToMines('osm:'+(data.osm.stats.get(community[1])?.shown?community[1]:''))
  const af=/^#afghanistan(?:\/(\d+))?$/.exec(location.hash)
  if(af&&await ready()){
   const k=af[1]?data.afghan.grid[Number(af[1])-1]?.[1]:undefined
   if(!af[1]||k)return afOpen(k)
  }
  if(location.hash==='#trepca'&&await ready())return trepca()
  if(location.hash==='#lengenbach'&&await ready())return alpineStudy()
  if(location.hash==='#nilaw'&&await ready())return afghanView.fluids(data,()=>afOpen(),jump)
  const maus=/^#maus(?:\/([A-Z]{2}))?$/.exec(location.hash)
  if(maus&&await ready())return returnToMines('mv:'+(data.tw.mv.has(maus[1])?maus[1]:''))
  const land=/^#footprints(?:\/([A-Z]{2}))?$/.exec(location.hash)
  if(land&&await ready())return returnToMines('tw:'+(data.tw.stats.has(land[1])?land[1]:''))
  const yr=/^#yearbook(?:\/([A-Z]{2}))?$/.exec(location.hash)
  if(yr&&await ready())return yearbookView.open(data,returnToMines,yr[1]||'')
  if(location.hash==='#ivigtut'&&await ready())return yearbookView.fluids(data,returnToMines)
  if(location.hash==='#bukuka'&&await ready())return mineResearch.view(data,'KUK-1',directory)
  if(location.hash==='#pacific'&&await ready())return pacific()
  if(location.hash==='#broken-hill'&&await ready())return brokenHill()
  if(location.hash==='#tuvatu'&&await ready())return tuvatu()
  if(location.hash==='#coverage'&&await ready())return mineResearch.countries(data,returnToMines)
  const comparison=/^#overlaps(?:\/(CVC-\d+))?$/.exec(location.hash)
  if(comparison&&await ready()&&location.hash===comparison[0])return spainView.overlapView(data,comparison[1])
  const review=/^#spain-review(?:\/(ES-\d{7}))?$/.exec(location.hash)
  if(review&&await ready()&&location.hash===review[0]){
   note.hidden=!toggle.checked
   return spainView.open(data,review[1]||'ES-0414004',true)
  }
  // Validate the URL shape only. jump checks the exact ID against held positions and the row index.
  const id=/^#mine\/([A-Z0-9][A-Za-z0-9._-]{0,47})$/.exec(location.hash)?.[1]
  if(id)jump(id,true)
 }
 window.addEventListener('hashchange',followMine)
 return {refresh,draw,hits,card,jump,followMine,openRegisters:async tab=>{if(await ready())shelf(tab)}}
})()
