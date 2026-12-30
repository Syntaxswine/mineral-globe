// Search the original registers without turning an area, conflict or held row into a mine.
function veldView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('veld/'+k,t||k,k===tab)
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==''&&v!=null).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const source=r=>link(r.url,r.locator||'Source')
 const credit=link('https://doi.org/10.17632/8hf9sb73tw.1','Megan Cole · 2026')+' · '+link('https://creativecommons.org/licenses/by-nc/3.0/','CC BY-NC 3.0')+' · selected fields with added checks'
 const head='<h3>South Africa · the ground beneath a name</h3><nav>'+nav('sites','Locations')+nav('operations','Operating survey')+nav('directory','D1 directory')+nav('land','Farm checks')+nav('facilities','USGS')+'</nav>'+
   '<nav>'+nav('growth','Growth')+nav('extracts','Quartz extracts')+nav('ranges','Inclusions')+go('reefmap/areas','Reef outlines')+go('reefmap/parcels','Farm portions')+go('reefmap/facilities','Later USGS links')+'</nav><nav>'+nav('licenses','Kazakhstan · licenses')+go('turgai','Turgai')+'</nav>'
 function search(rows,intro,cat,title,detail,key,keys,initial){
  $('shBody').innerHTML=head+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+pick('veldGroup','Group',all('All',rows.map(cat)))+'</div>'+box+
    '<p>'+(keys+' sources').split(' ').map(k=>link(repo+'Veld-'+k+'.csv',k+' CSV')).join(' · ')+'</p><small>'+credit+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('veldGroup').value||cat(r)===$('veldGroup').value)&&index.get(r).includes(q),title,detail,rows.find(r=>r[key]===(id||initial)))
 }
 const locate=k=>k?link('#mine/'+k,'Locate '+k):''
 const facility=k=>k?nav('facilities/'+k,'Check '+k):''
 const parent=(series,k)=>d.land.filter(r=>r.series===series&&r.code===k)
 const parcel=r=>nav('land/'+[r.series,r.code,r.part].join('-'),r.listed)
 const grow=k=>d.growth.filter(r=>r.site===k).map(r=>nav('growth/'+r.id,r.first+' · '+r.relation)).join('')
 const register=k=>k.startsWith('ZAC-')?nav('operations/'+k,'Survey row'):k.startsWith('ZAD-')?nav('directory/'+k.slice(4),'Directory row'):nav('licenses/ML-'+k.slice(4),'License record')
 if(tab==='sites')return search(d.sites,'223 survey points, 16 parent farms and 3 Kazakh license areas. The two area layers use interior points. None confirms an entrance or current output.',r=>r.kind,r=>r.site+' · '+r.name,r=>
  '<h4>'+esc(r.name)+'</h4>'+note(r.basis)+grid([['Material',r.commodity],['Scope',r.kind],['Country',r.country],['Position',(+r.lat).toFixed(5)+'°, '+(+r.lon).toFixed(5)+'°'],['File',r.file]])+
  source(r)+' · '+locate(r.site)+'<nav>'+register(r.site)+(r.country==='South Africa'?facility(r.facility):go('sary/facilities/'+r.facility,r.facility))+grow(r.site)+'</nav>','site','sites','ZAC-509')
 if(tab==='operations')return search(d.operations,'245 MineIDs. 22 withheld from the map. Distance is to the nearest resolved listed parent, and zero includes its boundary. A partial farm match cannot verify a shaft.',r=>r.decision,r=>r.id+' · '+r.name,r=>
  note(r.decision+' · '+r.reason)+grid([['Name',r.name],['Also',r.alias],['Company',r.owner],['Prior',r.prior],['Material',r.commodity],['Method',r.method],['Province screen',r.province],['Lat, lon',r.lat+', '+r.lon],['As listed',r.land],['Parent matches',r.matched],['Nearest ID',r.closest_oid],['Gap in m',r.distance_m]])+
  link(r.url,'data row '+r.row)+(r.decision==='Map'?' · '+locate(r.id):'')+'<nav>'+parent('Cole',r.id.slice(4)).map(parcel).join('')+grow(r.id)+'</nav>','id','operations land','ZAC-615')
 if(tab==='directory')return search(d.directory,'The department lists a 2026 download. Its D1 sheet says 2024. Status date unresolved. Works, prospects and at-sea operations are included here.',r=>r.decision,r=>r.code+' · '+r.name,r=>
  note(r.decision)+grid([['Name',r.name],['District',r.district_province],['Type',r.kind],['Material',r.commodity],['Farm list',r.farms],['Parent matches',r.matched],['Area km²',r.area_km2]])+
  link('https://www.dmpr.gov.za/Branches/Mining-Minerals-Petroleum-Policy-Development/Operating-Mines/','D1 · row '+r.row)+' '+locate(r.site)+'<nav>'+parent('D1',r.code).map(parcel).join('')+'</nav>','code','directory land','13474')
 const land=d.land.map(r=>({...r,id:[r.series,r.code,r.part].join('-')}))
 if(tab==='land')return search(land,'Named parcel references only. A farm can contain multiple workings. Intersections show at least one hectare of mapped disturbance and do not identify an operator.',r=>r.state,r=>r.series+' '+r.code+' · '+r.listed,r=>
  note(r.state)+grid([['Farm',r.listed],['Row · part',r.row+' · '+r.part],['Candidates',r.candidates],['OBJECTID',r.oid],['Parcel key',r.key],['Footprints · ha',r.intersections_ha?JSON.parse(r.intersections_ha).map(v=>v.join(' · ')).join(' / ')||'None above cutoff':'']])+
  link('https://dffeportal.environment.gov.za/hosting/rest/services/CSG_Cadaster/CSG_Cadastral_Data/MapServer/0','Parent farms')+'<nav>'+nav(r.series==='D1'?'directory/'+r.code:'operations/ZAC-'+r.code,'Source row')+
  (r.oid?land.filter(a=>a.oid===r.oid&&a.id!==r.id).slice(0,12).map(a=>nav('land/'+a.id,a.series+' '+a.code)).join(''):'')+'</nav>','id','land','Cole-509-1')
 if(tab==='facilities')return search(d.facilities,'72 of 174 USGS IDs linked, 45 through the survey, two through the iron tracker, 16 through the Africa survey and nine through mined reef outlines. 102 remain open. Candidate names are search leads only.',r=>r.site?'Linked':r.candidates?'Lead':'Open',r=>r.facility+' · '+r.name,r=>
  note(r.note)+grid([['Name',r.name],['Operator',r.company],['Location',r.place],['Division',r.division],['Material',r.commodity],['Entries',r.entries],['Accepted',r.site]])+source(r)+' '+locate(r.site)+
  '<nav>'+(r.site.startsWith('SZU-')?go('reefmap/facilities/'+r.entries.split(' | ')[0],'Check mined reef'):'')+(r.site.startsWith('AFR-')?go('kafubu/links/'+r.facility,'Check USGS comparison'):'')+(r.site.startsWith('GIO-')?go('forge/projects/P'+r.site.slice(4),'Iron project'):'')+(r.candidates?r.candidates.split(' | ').map(k=>nav('operations/'+k,k+' · '+d.operations.find(a=>a.id===k).name)).join(''):'')+'</nav>','facility','facilities','ZAF0172')
 if(tab==='licenses')return search(d.licenses,'51 mining license entries. No. 46 has no coordinates. Both language sheets carry the same vertices. The CSV preserves both texts and the interpreted ring. Compare areas before relying on a position.',r=>r.decision,r=>r.id+' · '+r.name,r=>
  note(r.decision+' · '+r.note)+grid([['License',r.license],['Sheets', 'рус + каз · D, F, I · row '+r.row],['Vertices',r.pairs],['Order used',r.order],['Listed km²',r.reported_km2],['Computed km²',r.measured_km2]])+
  '<details><summary>Russian coordinate text</summary><p>'+esc(r.ru)+'</p></details>'+link(r.url,'Ministry workbook')+' '+locate(r.site)+
  (r.site?'<nav>'+go((r.site.startsWith('KTG-')?'turgai':'veld')+'/sites/'+r.site,'Review '+r.site)+'</nav>':''),'id','licenses','ML-6')
 if(tab==='growth')return search(d.growth,'Textures and stages are local to each paper. Associations carry no time arrow. Mine references do not identify sample coordinates.',r=>r.scope,r=>r.name+' · '+r.first,r=>
  '<h4>'+esc(r.name+' · '+r.scope)+'</h4>'+grid([['Observation',r.first],['Relation',r.relation],['Other',r.second]])+note(r.note)+source(r)+' '+locate(r.site)+
  '<nav>'+d.growth.filter(v=>v.name===r.name&&v.id!==r.id).map(v=>nav('growth/'+v.id,v.first)).join('')+(r.name==='Zaaiplaats'?nav('ranges/ZP-4','Fluorite inclusions'):r.name==='Ongeluk'?nav('ranges/OG-1','Check PIXE units'):'')+'</nav>','id','growth','VGSA-8')
 if(tab==='extracts')return search(d.extracts,'Witwatersrand · two 0.5 g quartz charges. Compare the same field in each extract. A dash means no numerical result. Neither column represents a single inclusion.',r=>r.sample,r=>r.sample+' · '+r.component,r=>{
  const pair=d.extracts.filter(a=>a.component===r.component)
  return '<h4>'+esc(r.component+' · '+r.unit)+'</h4>'+grid(pair.map(x=>[x.sample+' · '+x.quartz,x.reported]))+note('4/02 comes from the Kimberley footwall. Table 2 assigns 20/02 to Vaal, but p.435 lists it under Black Reef as both pebble and cement. Hold the locality.')+
   '<p>'+esc(r.method)+' · Yu. V. Vasyuta</p>'+source(r)+' · '+link(r.url.split('#')[0]+'#page=21','Sample list')+' · '+link(r.url.split('#')[0]+'#page=23','Methods')+
   '<nav>'+nav('ranges/WT-1-1','Separate inclusion populations')+'</nav>'
 },'id','extracts ranges','W1-4')
 if(tab==='ranges')return search(d.ranges,'Separate ranges by host and material. No pairing across minima or maxima. No conversion of an ambiguous unit to a recipe.',r=>r.group.split(' · ')[0],r=>r.group+' · '+r.parameter,r=>
  grid([['Material',r.group],['Property',r.parameter],['Low',r.low],['High',r.high],['Unit',r.unit],['Group n',r.n],['Method',r.method]])+note(r.note)+source(r)+
  (r.id.startsWith('OG-')?'<p>Even the highest printed Cl and lowest Br imply a molar Cl/Br ≤ 4.04 on a common mass basis. The abstract reports 435–641 and above 1,300. '+link('https://doi.org/10.1016/j.precamres.2016.10.003','Later study')+'</p>':''),
  'id','ranges','OG-1')
}
