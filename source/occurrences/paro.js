// Measurements keep their source grain. A symbol and a sample share no automatic site ID.
function paroView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['portal'],d=data.paro
 const tabs={portal:'DGM map',comparisons:'Survey centres',facilities:'Yearbook',visits:'Leases & visits',deposits:'Coal map',samples:'Lab locations',assays:'Coal assays',archive:'Archive index',inclusions:'Workbook',populations:'Published ranges',raman:'Raman',growth:'Growth chart',relations:'Textures',urals:'Urals'}
 const nav=(t,k,l)=>go('paro/'+t+(k?'/'+k:''),l||tabs[t],!k&&t===tab)
 const get=(t,k)=>d[t].find(r=>r.id===k)
 const cross=(t,k,l)=>k&&get(t,k)?nav(t,k,l||k):''
 const point=k=>k?go('map/'+k,'Map · '+k):''
 const csv=t=>link(repo+'Paro-'+t+'.csv',t+' CSV')
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const warn=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const join=(...parts)=>'<nav>'+parts.filter(Boolean).join('')+'</nav>'
 const tag=r=>r.id+' · '+(r.name||'Name absent')
 const status=r=>r.decision
 const pos=r=>r.lat!==undefined&&r.lon!==undefined?r.lat+', '+r.lon:undefined
 const sites=k=>join(...d.visits.filter(x=>x.portal===k).map(x=>nav('visits',x.id,x.kind+' · '+x.id)),...d.facilities.filter(x=>x.portal===k).map(x=>nav('facilities',x.id,x.id)))
 const by=k=>r=>r[k]
 const add=(k,l)=>k?link(k,l)+' ':''
 const indexLink=link(repo+'Paro-index.csv','Explore 213 more archive entries from 2012 and 2020')
 function show(initial,intro,filter,label,detail){
  const rows=d[tab],menu=Object.keys(tabs),band=(name,start,end)=>'<h3>'+name+'</h3>'+join(...menu.slice(start,end).map(t=>nav(t)))
  $('shBody').innerHTML=band('Bhutan · one quarry or several?',0,4)+band('Mongolia · from lab to coalfield',4,8)+band('Xianglin & Sakmara · fluid inclusions',8)+
   '<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('paGroup','Filter',all('All',rows.map(filter)))+'</div>'+box+
   '<p>'+[csv(tab),csv('sources'),link(repo+'Paro.md','Methods & limitations')].join(' · ')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('paGroup').value||$('paGroup').value===filter(r))&&index.get(r).includes(q),label,
    r=>detail(r)+warn(r.note)+'<p>'+link(r.source,r.locator||'Original source')+'</p><p>'+link('#registers/paro/'+tab+'/'+r.id,'Link to this record')+'</p>',get(tab,id||initial))
 }
 function triangle(){
  const top=get('comparisons','B32'),proj=get('comparisons','BTd43')
  const centre=data.druk.centres.find(r=>r.record==='BTM-25')
  const text=(x,y,s)=>'<text x="'+x+'" y="'+y+'" fill="#e6f4e9" font-size="12">'+esc(s)+'</text>'
  const pt=r=>[38+118000*(+r.lon-centre.lon),175-132000*(+r.lat-centre.lat)]
  const pins=[centre,top,proj].map(pt)
  return '<svg id="paTriangle" viewBox="0 0 356 206" width="100%" role="img" aria-label="Three Gidaphug Top references. North is up. No mine boundary.">'+
   '<polygon points="'+pins.map(v=>v.join(',')).join(' ')+'" fill="#83cdc6" fill-opacity=".13" stroke="#83cdc6"/>'+
   pins.map(([x,y],i)=>'<circle cx="'+x+'" cy="'+y+'" r="4" fill="'+['#83cdc6','#fad58d','#ef9782'][i]+'"/>').join('')+
   text(10,194,'BTM-25 · centre')+text(241,72,'B32 · MAS')+text(184,12,'BTd43 · project')+
   text(65,79,proj.control_m+' m')+text(150,145,top.control_m+' m')+text(249,47,proj.portal_m+' m')+
   '<path d="M23 36h60" stroke="#b3e3dc" stroke-width="2"/>'+text(31,28,'50 m')+'</svg>'+
   '<small>Gidaphug Top · north up. USGS cites the portal and JICA. These three references are partly dependent.</small>'+
   join(nav('portal','B22','RSA marble'),nav('portal','B23','Stone quarry'),nav('visits','Top','2019 visit'),nav('visits','Review','Regional text'))
 }
 if(tab==='portal')return show('B32','DGM lists 270 rows. We plot 71 named references. Unusable pairs, missing names and possible swaps remain searchable. A record does not establish current extraction.',status,tag,r=>
  title(tag(r))+warn(r.decision)+grid([['Portal locality',r.place],['Reported pair',pos(r)],['NSDI district',r.district],['Other outline',r.comparison],['Country screen',r.country_screen],['Product in name',r.commodity]])+
  join(point(r.site),cross('comparisons',r.id,'Nearest and named centres'),r.id==='B38'?nav('portal','B39','Adjacent row'):r.id==='B39'?nav('portal','B38','Adjacent row'):'')+
  sites(r.id)+(r.id==='B32'?triangle():''))
 if(tab==='comparisons')return show('B38','73 named portal points inside districts and 50 USGS projects compared with 95 surveyed centres. A control is a point selected for testing. Distance alone cannot assign a working.',status,tag,r=>
  title(tag(r))+warn(r.decision)+grid([['Source',r.kind],['Name or product',r.commodity],['Pair',pos(r)],['District',r.district],['Nearest centre',r.nearest_name],['Distance · m',r.nearest_m],['Control',r.control_name],['To control · m',r.control_m],['Nearest portal · m',r.portal_m]])+
  join(point(r.site),cross('portal',r.id),cross('portal',r.portal),go('druk/sites/'+r.nearest,r.nearest),r.control&&r.control!==r.nearest?go('druk/sites/'+r.control,r.control):'',r.kind==='USGS project'?go('qin/projects/'+r.id,'USGS project'):'')+
  (r.decision==='Gidaphug Top'?triangle():r.decision==='District conflict'?nav('comparisons',r.id==='B38'?'B39':'B38','Check adjacent record'):''))
 if(tab==='facilities')return show('BTN0018','10 of 17 facilities have geographic references. Seven use the portal, three use the earlier survey. Earlier leases help identify a mine but do not establish continuity.',status,tag,r=>
  title(tag(r))+warn(r.decision)+grid([['Yearbook operator',r.operator],['District',r.district],['Commodity',r.commodity],['Form',r.form],['Portal',r.portal_name],['Point check',r.portal_screen],['2014 audit',r.audit_name],['Place',r.audit_place],['Earlier leads',r.earlier_candidates]])+
  join(point(r.site),cross('portal',r.portal),cross('comparisons',r.portal,'Survey distances'),r.lease?go('druk/leases/'+r.lease,r.lease):'',go('druk/facilities/'+r.id,'Survey review'))+add(r.audit,'Lease page'))
 if(tab==='visits')return show('Top','JICA visited two marble mines in one day. Compare the dated field account with the report’s broader description.',by('kind'),r=>r.name+' · '+r.kind,r=>
  title(r.name)+warn(r.period)+'<p>'+esc(r.observation)+'</p>'+join(cross('portal',r.portal),cross('comparisons',r.portal,'Centres'))+sites(r.portal))
 if(tab==='deposits')return show('M31','USGS Table 1 lists 175 features and skips 174. Only 17 active and two inactive historical mine labels reach the globe. The DBF longitude repeats latitude for all 175. Map precision only.',by('mine'),tag,r=>
  title(tag(r))+warn(r.mine==='NA'?'No mine activity given':r.mine+' in the source')+
  grid([['Province',r.province],['Basin',r.basin],['Coal',r.coal],['Age',r.age],['Units',r.geology],['Printed lat, lon',pos(r)],['Geometry lat, lon',r.geometry_y+', '+r.geometry_x],['Rejected DBF longitude',r.raw_lon],['DBF activity',r.dbf_activity],['Original map',r.original],['References',r.references],['Notes',r.comments]])+
  join(point(r.site),...d.samples.filter(s=>[s.coincidence,s.name_lead].includes(r.id)).map(s=>nav('samples',s.id,s.id+' · '+(s.coincidence===r.id?'symbol':'name lead'))),...d.archive.filter(a=>a.lead===r.id).map(a=>nav('archive',a.id,'Fund '+a.fund))))
 function locations(r){
  return '<table><thead><tr><th>Edition</th><th>Lat, lon</th><th>District</th><th>km¹</th></tr></thead><tbody>'+
    [['Workbook','book','—'],['Attribute','attribute',r.attr_km],['Symbol','symbol',r.symbol_km]].map(([n,k,v])=>'<tr><th>'+n+'</th><td>'+[r[k+'_y'],r[k+'_x']].map(x=>(+x).toFixed(5)).join('<br>')+'</td><td>'+esc(r[k+'_area']||'—')+'</td><td>'+v+'</td></tr>').join('')+'</tbody></table>'+
    '<small>¹ From workbook numbers, no datum adjustment. GIS file declares Beijing 1954. Districts from Mongolia NSO and OCHA ROAP via '+link('https://www.geoboundaries.org/','geoBoundaries')+' · CC BY 3.0 IGO.</small>'
 }
 if(tab==='samples')return show('S31','37 raw coal samples from 2002. Compare the workbook, later coordinate fields and plotted symbols. All 444 compared assay fields agree, including five upper limits.',status,r=>r.id+' · '+r.mine+' · '+r.lab,r=>
  title(r.mine+' · lab '+r.lab)+warn(r.decision)+locations(r)+grid([['Field IDs',r.field+' / '+r.field2],['Reported locality',r.locality],['Sample',r.method],['Workbook row',r.row],['Map symbol over',r.deposit],['Context',r.context]])+
  join(go('anas/labs/'+r.id+'-book','Compare coal licence boundaries'),point(r.site),cross('deposits',r.coincidence,'Map '+r.coincidence),r.name_lead!==r.coincidence?cross('deposits',r.name_lead,'Name lead'):'',r.id==='S31'?nav('archive','F7588','Licence evidence'):'')+
  add(r.figure,'Figure 3')+' · '+link(repo+'Coal-samples.csv','Workbook extract')+' · '+link('https://pubs.usgs.gov/of/2010/1196/data/WoCQI_v1_1.xls','Original workbook')+title('Whole coal · select a field')+
  join(...d.assays.filter(v=>v.sample===r.id).map(v=>nav('assays',v.id,v.parameter+' '+v.gis+' '+v.unit))))
 if(tab==='assays')return show('S31-as-ppm','Twelve fields per lab number. These are coal analyses. Never use them as fluid concentrations.',by('parameter'),r=>r.sample+' · '+r.parameter+' · '+r.original,r=>
  title(r.mine+' · '+r.parameter)+warn(r.gis+' '+r.unit)+grid([['Sample',r.sample],['Lab ID',r.lab],['Laboratory',r.method],['Worksheet',r.sheet],['Cell',r.cell],['Workbook',r.original],['DBF column',r.column],['DBF row (0-based)',r.fid],['Agrees',r.match]])+nav('samples',r.sample,'Compare locations'))
 if(tab==='archive')return show('F7588','111 geological archive entries from Mongolia, funds 7570–7680. Nineteen have reviewed subjects. An index entry identifies a report to request. '+indexLink,status,r=>r.fund+' · '+(r.topic||r.keywords||'Index entry'),r=>
  title('Fund '+r.fund)+warn(r.topic)+grid([['Index row',r.serial],['Page',r.pdf],['Ends on',r.last_page],['Search terms',r.keywords],['Licence candidates',r.tokens],['Dates found',r.dates]])+
  join(['F7588','F7673','F7674'].includes(r.id)?go('anas/cases/'+r.id,'Check the licence trail'):'',cross('deposits',r.lead,'Name lead '+r.lead),r.id==='F7588'?nav('samples','S31','Audit Hövbulag'):'')+(r.id==='F7588'?warn('Funds 6618 and 9426 both cite exploration licence 15266Х. The 2015 study lists 17121А. The relationship between licence areas needs confirmation.')+link('https://khural.mn/storage/files/50/san7.pdf#page=20','Environmental review · Delger'):r.id==='F7673'||r.id==='F7674'?warn('The 2026 impact assessment names two mining licences. Fund 9223 has a separate exploration code.')+link('https://www.eic.mn/envimpact/more.php?reportid=9931','Environmental record 9931'):''))
 function plot(group,current){
  const rows=d.inclusions.filter(r=>r.group===group.id)
  const x=v=>35+304*(v-175)/230,y=v=>150-v*12
  const line=(a,b,c,e,color)=>'<path d="M'+a+' '+b+'L'+c+' '+e+'" stroke="'+color+'"/>'
  const text=(a,b,v)=>'<text x="'+a+'" y="'+b+'" fill="#b8d2d7" font-size="11">'+esc(String(v))+'</text>'
  return '<svg viewBox="0 0 362 188" width="100%" id="paCloud" role="img" aria-label="Temperature in degrees Celsius against equivalent salinity in weight percent. Published temperature range shaded.">'+
   '<rect x="'+x(group.th_low)+'" y="12" width="'+(x(group.th_high)-x(group.th_low))+'" height="138" fill="#729ea5" opacity=".2"/>'+
   [0,3,6,9].map(n=>line(35,y(n),339,y(n),'#638292')+text(13,y(n)+4,n)).join('')+
   [200,250,300,350,400].map(n=>text(x(n)-8,166,n)).join('')+text(122,184,'Homogenization °C')+
   rows.filter(r=>r.wt).map(r=>'<circle cx="'+x(r.th_c)+'" cy="'+y(r.wt)+'" r="'+(r.id===current?5:3.3)+'" fill="'+(r.id===current||+r.th_c>+group.th_high?'#ffb151':'#8be2d6')+'" stroke="#183943"><title>'+esc(r.id+' · '+r.th_c+' °C · '+r.wt+' wt%')+'</title></circle>').join('')+
   '</svg><small>wt% NaCl equivalent ↑ · Table 1 temperature range shaded. Coincident measurements overlap.</small>'
 }
 const mt=r=>r.id+' · '+r.stage+' · '+r.type
 if(tab==='inclusions')return show('X101','Su et al. · 256 workbook rows. All say quartz. An X number is the first spreadsheet row, not a specimen ID. A blank ice field prevents independent recovery from freezing data.',status,r=>r.id+' · '+r.group+' · '+r.th_c+' °C',r=>
  title(mt(r))+warn(r.th_c+' °C · '+(r.wt?r.wt+' wt% NaCl equivalent':'No salinity'))+
  (r.wt?plot(get('populations',r.group),r.id):'')+grid([['Host',r.host],['Description',r.description],['Size · μm',r.size_um],['Proportion as entered',r.proportion],['Phase change',r.transition],['Continuation',r.transition2],['Final ice · °C',r.ice_c],['Bodnar · wt%',r.calculated],['Reported − calculated',r.reported_minus_calc],['Recheck',r.decision],['Rows sharing values',r.repeats],['Method',r.method]])+
  join(nav('populations',r.group,'Audit Table 1'),nav('raman','R1','Raman evidence'))+
  (r.decision==='Precision check'?warn('The difference exceeds 0.005 wt%. Rounding of both inputs could account for it.'):'')+
  link(get('urals','E14').calculation,'Equation · Appendix A')+' · '+link(get('populations',r.group).source,'Paper'))
 if(tab==='populations')return show('CaC','Ten published groups, three differences beyond half the final printed unit. Th is homogenization temperature. Pressure is a reported model result.',by('type'),mt,r=>
  title(mt(r))+warn(r.decision)+(r.wt_mean?plot(r):'')+
  grid([['Rows · workbook / table',r.rows+' / '+r.n],['Printed Th · °C',r.th_low+'–'+r.th_high],['Workbook Th · °C',r.book_min+'–'+r.book_max],['Printed mean · °C',r.th_mean],['Workbook mean · °C',r.book_mean],['Printed mean · wt%',r.wt_mean],['Workbook mean · wt%',r.book_wt_mean],['Pressure · MPa',r.pressure_mpa]])+
  title('Open a workbook row')+join(...d.inclusions.filter(x=>x.group===r.id).map(x=>nav('inclusions',x.id,x.id))))
 if(tab==='raman')return show('R3','Xianglin · three representative spectra from a study of nine samples and twelve spots. The paper supplies no spot-to-row key.',by('panel'),r=>r.panel+' · '+r.species,r=>
  title(r.species+' · '+r.phase)+warn(r.shift_cm_1+' cm⁻¹')+grid([['Panel',r.panel],['Instrument',r.method]])+nav('populations','DiC','Host caution'))
 function stages(current){
  return '<table id="paBars"><thead><tr><th>Fig. 5</th>'+[1,2,3,4,5].map(n=>'<th scope="col">'+n+'</th>').join('')+'</tr></thead><tbody>'+
   d.growth.map(r=>'<tr><th scope="row"'+(r.id===current?' class="gold"':'')+'>'+esc(r.mineral)+'</th>'+[1,2,3,4,5].map(n=>'<td style="padding:2px;text-align:center;color:#83e4cf">'+(r.stages.includes(String(n))?'●':'')+'</td>').join('')+'</tr>').join('')+
   '</tbody></table><small>1 Skarn · 2 Cassiterite–sulfide · 3 Proximal veins · 4 Distal veins · 5 Fluorite–quartz. A dot indicates a bar within the stage.</small>'
 }
 if(tab==='growth')return show('G11','The first stage lacks detailed inclusion measurements. A gap in a bar is not proof that a mineral disappeared.',r=>r.stages.length+' stages',by('mineral'),r=>
  title(r.mineral)+warn(r.intervals)+stages(r.id)+join(nav('relations','T1','Texture evidence'),...d.populations.filter(p=>r.stages.includes(({Ca:'2',Pr:'3',Di:'4',Fl:'5'})[p.id.slice(0,2)])).map(p=>nav('populations',p.id,p.id))))
 if(tab==='relations')return show('T1','Crosscuts constrain particular grains. Stage sequences and zonation are broader interpretations.',by('locality'),by('subject'),r=>title(r.subject)+warn(r.kind)+
  (r.locality==='Xianglin'?nav('growth','G1','Stage chart'):nav('urals','E14','Sample ranges')))
 if(tab==='urals')return show('E14','Sakmara zone, Kazakhstan · Kuandykov et al. report 49 measurements across five samples. Temperatures are in °C. Blank Te means initial melting could not be resolved.',by('formation'),r=>r.id+' · '+r.host,r=>
  title(r.formation+' · '+r.id)+warn(r.groups_c+' °C · '+r.sample_n+' measurements total')+
  grid([['Rock',r.rock],['Host',r.host],['Occurrence',r.mode],['Te',r.te_c],['Final ice',r.tm_min_c+' to '+r.tm_max_c],['Vapour · vol%',r.vapour_vol_pct],['Reported · wt% NaCl eq.',r.wt_min+'–'+r.wt_max],['Bodnar · wt%',r.recalc_min+'–'+r.recalc_max],['Check',r.decision],['Method',r.method]])+
  link(r.hosts,'Table 1')+' · '+link(r.calculation,'Appendix A')+join(r.id==='S14'?'':nav('relations',r.id==='S10'?'T11':r.id==='E17'?'T10':'T9','Petrography')))
}
