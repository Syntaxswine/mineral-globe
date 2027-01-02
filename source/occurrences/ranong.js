// Preserve the distinction between proposal labels and a reconstructed grant centre.
const ranongLayer=(()=>{
 function add(dest,rows){
  const s=ranongData.ubon.survey[0],name='Si Wichian · '+s.permit,typ='Basalt · estimated concession centre'
  dest.set(s.site,{key:'31895',title:name,kind:typ,words:[s.site,name,typ,'Nam Yuen Ubon Ratchathani สีวิเชียร น้ำยืน Thailand'].join(' ')})
  rows.push([+s.lon,+s.lat,name,'Thailand','Basalt','',typ,s.site])
  for(const a of ranongData.plans)if(a.site){
   const title='Hat Som Paen · '+a.key,kind='Kaolin application · '+a.location
   dest.set(a.site,{key:a.key,title,kind,words:[a.site,title,kind,'Ranong Thailand หาดส้มแป้น ดินขาว mineral resources development',a.permit,a.application].join(' ')})
   rows.push([+a.lon,+a.lat,title,'Thailand','Kaolin','',kind,a.site])
  }
 }
 const card=t=>t.key==='31895'?'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>Approximate location from a 25-leg grant survey. The pit-water coordinates conflict with the map.</p><button class="mineAction" data-sh="ranong/nam/31895">Inspect survey ↗</button><button class="mineAction" data-sh="ranong/water/WW0714">Compare water samples ↗</button>':'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>Approximate plan label · DPIM consultation map, sheet 5. The grant boundary and excavation remain unlocated.</p><button class="mineAction" data-sh="ranong/plans/'+t.key+'">Compare application and grant ↗</button>'
 return {add,card,passes:(t,k)=>k==='dTHsurvey'?t?.key==='31895':k==='dTHplan'&&!!t?.kind?.startsWith('Kaolin application')}
})()

function ranongView(focus,{go,pick,repo}){
 const d=ranongData
 const jump=(k,s,on)=>go('ranong/'+k,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Ranong-'+k+'.csv',s)
 const src=(f,s,i)=>link(d.sources.find(t=>t.key===f+(f.includes('.')?'':'.pdf')).url+(i?'#page='+i:''),s)
 const page=(f,n,s)=>src(f,s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,w,y,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 '+w+' '+y+'">'+body+'</svg>'
 const txt=(x,y,s,fill='#d8e6f4',anchor='start')=>'<text x="'+x+'" y="'+y+'" fill="'+fill+'" text-anchor="'+anchor+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470',blue='#9fbdff'
 const pin=k=>anchor('mine/'+k,'Locate on globe ↗')
 const ref=(t,k)=>jump(t+'/'+k,k)
 const prov=k=>lampangData.ledger.find(t=>t.province===k)
 const province=k=>jump('provinces/'+prov(k).key,prov(k).name)
 const parts=(arr,fn)=>arr.length?p(arr.map(fn).join(' · ')):''
 const permit=t=>jump('rights/'+t.key,t.permit)
 const historic=t=>jump('history/'+t.key,t.key+' · '+t.material)
 const ha=v=>(+v/1e4).toFixed(4)+' ha'
 const sub=t=>t.place||t.tambon+' · '+t.district
 const credits=()=>p(link('https://data.humdata.org/dataset/cod-ab-tha','Royal Thai Survey Department via OCHA')+' · '+link('https://creativecommons.org/licenses/by/3.0/igo/','CC BY 3.0 IGO'))
 const ranong=()=>p(page('env',46,'Ranong environment report · 2022, p. 38')+' records six rights and four operations. It reports three kaolin operations and one mixed tin, wolfram and kaolin operation. The report gives no permit-level crosswalk.')+
  p('The newer register lists 55 rights in Ranong, including 23 in Hat Som Paen. The six marked in force in the captured register cannot be equated with the six in the earlier report.')+
  p(jump('plans/25361','Inspect applications')+' · '+jump('history/H212','2012 listings')+' · '+go('lampang/ledger/THA-069','Regional directory'))
 function sketch(a){
  let body=txt(14,20,'Hat Som Paen · application sketch',teal)+txt(311,20,'N ↑',blue,'end')
  const x=v=>14+(v-590)*1.49,y=v=>37+(v-250)*1.49
  for(const t of d.plans.filter(b=>b.site)){
   const pts=JSON.parse(t.trace),c=t.key===a.key?gold:teal
   body+='<path fill="'+c+'" fill-opacity=".14" stroke="'+c+'" stroke-width="1.5" d="M'+pts.map(pair=>x(pair[0])+' '+y(pair[1])).join('L')+'Z"/>'
   body+='<circle cx="'+x(t.x)+'" cy="'+y(t.y)+'" r="3" fill="'+c+'"/>'
   body+=txt(x(t.x),y(t.y)-8,t.key,c,'middle')
  }
  return svg('Three adjoining proposed kaolin areas, west to east. Dots indicate label centres.',326,250,body+
   '<path d="M16 232h89" stroke="white" stroke-width="2"/>'+txt(112,236,'≈ 500 m')+txt(311,236,'DPIM · PDF 5',blue,'end'))
 }
 function plans(t){
  const west=t.key==='25361'
  return h('Hat Som Paen · '+t.location)+(t.site?sketch(t)+parts(d.plans.filter(a=>a.site),r=>jump('plans/'+r.key,r.key,r.key===t.key))+
    p(pin(t.site)+' · '+anchor('thplans','All three labels'))+warn('The dot locates the number on the consultation plan. The coloured shape approximates the proposed area. Final boundaries and excavations remain unknown.'):
    warn('Separate company and decision. Number 25352 appears nearby on the plan, outside the three highlighted areas. No map point assigned.'))+
   grid([['Application · BE',t.application],['Applied',t.applied],['Proposed · rai / ngan / wa²',t.rai_ngan_wah],['Proposed area',ha(t.application_m2)],['Grant',t.permit],['Issued',t.issued],['Granted area',ha(t.grant_m2)],['Change · m²',(+t.delta_m2).toLocaleString('en-US')]])+
   (west?warn('The western grant is 22.0% smaller. The records do not identify which part changed.'):p('Area matches. Boundary identity still needs a final plan.'))+
   p(jump('rights/'+t.record,'Inspect the grant')+' · '+file('plans','Four comparisons'))+
   (t.site?p(page('hat',1,'Application areas')+' · '+page('hat',5,'Plan and legend')+' · '+page('survey',155,'Sheet system'))+
    grid([['UTM 47N · m',t.utm_e+' E, '+t.utm_n+' N'],['Label · lat, lon',t.lat+', '+t.lon],['Traced shape',ha(t.sketch_m2)]])+
    p('L7018 · WGS84. Four outer grid crossings set the fit. Five interior checks differ by up to 16.1 m. This tests the scan alignment only. '+file('grid','Control points')):
    p(page('rhr',3,'Committee item 4.1.2')+' · 1 May 2026. The register separately dates the grant to 20 May 2026.'))+
   p(jump('plans/'+(t.site?'25352':'25361'),t.site?'Compare the separate 9/2552 decision':'Return to three applications'))+
   p(jump('provinces/THA-069','All Ranong rights'))+credits()
 }
 function rights(t){
  const a=d.plans.find(r=>r.record===t.key),old=d.history.filter(v=>v.number_match===t.key)
  const same=t.code?lampangData.osm.filter(r=>r.site&&r.subdistrict_all.split(' ').includes(t.code)):[]
  return h(t.permit+' · '+prov(t.province).name)+p(esc(sub(t)))+
   grid([['Application',t.application],['Material index',t.materials],['DPIM wording',t.thai],['Status · register',t.status+' '+t.status_th],['Issued',t.issued],['Expiry',t.expires],['Rai / ngan / wa²',[t.rai,t.ngan,t.wah].join(' / ')],['Recorded area',+t.area_m2?ha(t.area_m2):'Source zero'],['TSIC',t.tsic],['Selected company lead',t.company_lead],['District',t.district],['Subdistrict',t.tambon],['Matched code',t.code]])+
   p(src('fin'+t.page+'.html','DPIM · page '+t.page+', line '+t.line)+(t.ranong_row?' · '+src('fin85.html','Ranong line '+t.ranong_row):'')+' · '+file('rights','National table'))+
   warn('A concession records permission. Its status does not establish operation or production. Search terms may omit uses or qualifiers. Read the Thai field.')+
   (a?p(jump('plans/'+a.key,'Compare application and grant')):'')+
   (t.key==='F3187'?warn('Conflicting expiry · the attached grant says 2043. The register says 2028.')+p(jump('nam/31895','Inspect original grant')+' · '+jump('water/WW0714','Pit water')):['F3168','F3169'].includes(t.key)?p(jump('nam/31861','Compare two locations for 31861')):['F3163','F3178'].includes(t.key)?p(jump('nam/31851','Survey neighbours')):'')+
   (t.key==='F2875'?p('The same number appears on the '+link('https://eia.onep.go.th/services/web//doc/download-eia-file?id=38201#page=3','renewal document')+'. '+go('lampang/areas/W475846688','Three Ban Thamniap outlines')+' remain candidates. The register application and the renewal request have different numbers.'):'')+
   (t.company_lead==='Akara Resources'?h('Chatree · Akara name search')+p('Fourteen matches, thirteen marked in force. These do not reproduce the 16 mining and eight waste dump leases described in 2024. '+go('lampang/areas/W1525860894','Compare project extent'))+
    parts(d.rights.filter(v=>v.company_lead===t.company_lead),permit)+p(jump('inclusions/T9-1','Inspect district fluids')):'')+
   h('2012 · same printed number')+(parts(old,historic)||p('No exact number in the older selection.'))+
   (old.some(r=>r.review)?warn('At least one older entry has a different province heading. Inspect it before linking.'):'')+
   h('Locality leads')+p(province(t.province))+(t.code?parts(same,r=>go('lampang/areas/'+r.key,r.key))||p('No mapped outline intersects this subdistrict in the current selection.'):p('Subdistrict unresolved. No fuzzy match used.'))+
   p('Sharing a subdistrict establishes no identity.')+credits()
 }
 function history(t){
  const other=d.history.filter(v=>v.key!==t.key&&v.permit===t.permit)
  const group=d.history.filter(v=>v.group===t.group&&v.key!==t.key)
  return h(t.permit+' · 2012 directory')+grid([['Product section',t.material],['Province grouping',t.prov],['Listing group',t.group],['PDF page',t.pdf],['Top of line · pt',t.y_pt],['Reading note',t.note]])+
   (t.review?warn(t.review):p('The heading supplies group context. Multiple numbers can share one listing and a number can recur in several sections.'))+
   p(page('minegov',t.pdf,'DPIM · permit column')+' · '+page('minegov',t.section,'Section heading')+' · '+page('mine55',t.pdf,'Industry mirror'))+
   (t.number_match?p(jump('rights/'+t.number_match,'Compare the same number in the national register')):warn('No exact number in the national selection.'))+
   (group.length?h('Other numbers in this listing')+parts(group,v=>jump('history/'+v.key,v.permit)):'')+
   (other.length?h('Repeated number')+parts(other,historic):'')+
   p(file('history','All 1,640 mentions')+' · '+jump('history/H164','Songkhla conflict')+' · '+jump('history/H696','Chatree grouping'))
 }
 function provinces(t){
  const r=d.rights.filter(x=>x.province===t.province),older=d.history.filter(x=>x.prov===t.thai)
  const dist=new Map()
  for(const v of r){
   const k=sub(v)
   if(!dist.has(k))dist.set(k,[])
   dist.get(k).push(v)
  }
  return h(t.name+' · '+t.thai)+grid([['DPIM numbers',r.length],['In force in register',r.filter(x=>x.status==='In force').length],['Unresolved subdistrict',r.filter(x=>!x.code).length],['2012 mentions',older.length],['2021 operating tally',t.reported||'Missing'],['Mapped interiors',t.interiors]])+
   warn('The registry includes expired rights. The older directory repeats numbers by operator and product. A blank province in these sources can still have mines.')+
   p(go('lampang/ledger/'+t.key,'Compare provincial layers')+' · '+file('rights','All rights'))+
   (t.key==='THA-023'?planlink()+p('The mapped interior count is for the earlier outline screen. One concession now has a separate estimated location.'):t.key==='THA-069'?ranong():['THA-054','THA-055'].includes(t.key)?p(jump('rights/F2228','Chatree · grouped numbers')):'')+
   h('Registered locations · expand to read')+
   Array.from(dist,([k,q])=>'<details><summary>'+esc(k)+' · '+q.length+'</summary>'+parts(q,v=>jump('rights/'+v.key,v.permit+' · '+v.materials))+'</details>').join('')+
   (older.length?'<details><summary>2012 · '+older.length+' mentions</summary>'+parts(older,historic)+'</details>':'')+credits()
 }
 const th=k=>page('ct',k,'Thesis · PDF '+k)
 const zone=k=>({Q:'Q prospect',A:'A pit',B:'B prospect',N:'N prospect'})[k]
 const stage=t=>t.key.startsWith('N')?'Vein '+t.key[1]:'Stage '+t.key
 function related(rows){
  return parts(rows,x=>jump('inclusions/'+x.key,x.key+' · '+x.Th_C+'°'))
 }
 function growth(t){
  const seq=d.growth.filter(v=>v.locality===t.locality)
  const n=t.locality==='N'
  return h('Chatree · '+zone(t.locality))+parts(['Q','A','B','N'],k=>jump('growth/'+(k==='N'?'NA':k+'1'),zone(k)))+
   parts(seq,v=>jump('growth/'+v.key,stage(v),v.key===t.key))+
   h(stage(t))+p(esc(t.minerals))+p(esc(t.limit))+
   p(th(t.pdf)+(t.locality==='Q'?' · '+page('ct',55,'Crosscutting relationships'):'')+' · '+file('growth','Stage table'))+
   warn('Each locality has its own sequence. The secondary fluids could postdate these veins.')+
   (n?p('Table 12 supplies sample codes without an A–E assignment. '+jump('inclusions/T12-51','Solid-bearing example')):
    related(d.inclusions.filter(v=>v.stage===t.key))||p('No measurement assigned to this host stage.'))+
   p(go('lampang/areas/W1525860894','Compare the mine footprint'))
 }
 function chart(t){
  const group=d.inclusions.filter(v=>v.locality===t.locality&&v.wt_pct_NaCl_eq)
  const n=t.locality==='N',x=v=>38+v*260/(n?500:350),y=v=>n&&v>30?61-(v-30)*2.4:197-v*26
  let body=txt(15,17,'wt% NaCl equivalent · '+zone(t.locality),teal)
  for(const a of n?[0,2,4,35,45]:[0,1,2,3,4]){
   body+=txt(27,y(a)+4,a,blue,'end')+'<path stroke="#21435c" d="M38 '+y(a)+'h260"/>'
  }
  if(n)body+=txt(14,79,'//',gold)+txt(62,79,'Scale break · 4 to 30',blue)
  for(const a of n?[0,100,200,300,400,500]:[0,100,200,300])body+=txt(x(a),216,a,blue,'middle')
  for(const r of [...group.filter(v=>v!==t),...group.filter(v=>v===t)]){
   body+='<circle cx="'+x(+r.Th_C)+'" cy="'+y(+r.wt_pct_NaCl_eq)+'" r="'+(t===r?5:3.2)+'" stroke="#081b2b" fill="'+(t===r?gold:r.phase==='D'?blue:teal)+'"><title>'+esc(r.key)+'</title></circle>'
  }
  return svg('Reported temperature and salinity for '+zone(t.locality)+'. '+group.length+' paired readings.',326,245,body+txt(163,237,'Homogenization · °C',blue,'middle'))
 }
 function inclusions(t){
  const goldVeins=t.table==='9',solid=t.phase==='D'
  const phase=goldVeins?t.phase==='LV'?'Liquid and vapour':'Vapour code':({L:'Liquid-rich',V:'Vapour-rich',D:'Solid-bearing'})[t.phase]
  return h('Chatree · '+zone(t.locality)+' · '+t.sample)+parts([['T9-1','Q'],['T9-12','A'],['T9-50','B'],['T12-1','N']],([k,s])=>jump('inclusions/'+k,zone(s)))+
   chart(t)+p(t.wt_pct_NaCl_eq?'Orange marks this row. Only published pairs appear.':'No reported salinity for this row. Only published pairs appear.')+
   grid([['Table / row',t.table+' / '+t.number],['Sample begins at',t.first_row],['Host stage',t.stage||'Unassigned'],['Code',t.phase+', S · '+phase],['Th · °C',t.Th_C],['Tm · °C',t.Tm_C],['Reported wt% NaCl eq.',t.wt_pct_NaCl_eq],
    ...(t.binary_if_ice?[['If final ice · wt%',t.binary_if_ice],['Calculated − reported',t.binary_minus_reported],['Sensitivity',t.sensitivity]]:[])])+
   warn('S denotes secondary entrapment. A reading in a gold-bearing vein cannot establish the original gold fluid.')+
   p(page('ct',t.pdf,'Open Table '+t.table+' · row '+t.number)+' · '+page('ct',goldVeins?71:91,'Methods and ranges')+' · '+file('inclusions','All 117 readings'))+
   p('Akita · Linkam 10002L. Reported uncertainties are ±0.2 °C for Th and ±0.1 °C for ice melting.')+
   (solid?p('D denotes a solid-bearing inclusion. The positive Tm column is retained as printed. No ice conversion. '+page('ct',97,'Halite dissolution discussion')):
     t.binary_if_ice?p('If Tm is final ice in binary salt water, only 3 of 105 negative readings agree within ±0.1 °C and last-digit salinity rounding. Calibration, reference and original sheets remain open. '+jump('inclusions/T9-10','Inspect a match')):p('Blank Tm and salt fields remain empty.'))+
   (goldVeins?p('Table 9 gives Q 86–150 °C, A 71–306 °C and B 129–310 °C. The prose assigns different ranges. Row labels control this view. '+jump('growth/'+t.stage,'Inspect '+t.stage)):
    p('Table 12 uses N samples. The chapter also discusses V. The liquid-rich row range is 219–400 °C. The prose gives 100–450 °C. '+jump('growth/NA','Inspect the vein sequence')))+
   h('Rows with this sample label')+related(d.inclusions.filter(v=>v.table===t.table&&v.sample===t.sample))+
   p(jump('rights/F2228','Akara concession leads')+' · No sample-to-lease link assumed.')
 }
 const u=d.ubon,grant=u.survey[0],deeds=u.traverse.map(r=>({...r,key:r.corner}))
 const nam=[{key:'31895',label:'Si Wichian · survey'},{key:'31861',label:'Song · competing maps'},{key:'31851',label:'Si Wichian · neighbours'}]
 const mono='#b7cada',coral='#ffa794'
 const outline=(pts,c,fill='.13',dash='')=>'<path fill="'+c+'" fill-opacity="'+fill+'" stroke="'+c+'" stroke-width="1.45" stroke-linejoin="round" stroke-dasharray="'+dash+'" d="M'+pts.map(([x,y])=>x.toFixed(2)+' '+y.toFixed(2)).join('L')+'Z"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" fill="'+c+'" r="'+r+'"/>'
 const planlink=()=>p(jump('nam/31895','Basalt survey')+' · '+jump('nam/31861','Song conflict')+' · '+jump('nam/31851','Neighbours'))
 const receipt=(id,n)=>u['ubon-files'].find(t=>t.id===id&&(n==null||t.member===n))
 const onep=(id,s)=>link(receipt(id).landing,s)
 const zip=(id,s)=>link(receipt(id).url,s)
 const evidence=()=>p(file('ubon-files','Report files')+' · '+file('ubon-pages','Page checks')+' · '+link(repo+'Ranong.md#nam-yuen','Full reconstruction'))
 const overview=()=>p(pin(grant.site)+' · '+jump('rights/F3187','National register')+' · '+jump('water/WW0714','Pit water'))
 function shape(active){
  const x=e=>162+(e-grant.e)*.245,y=n=>143-(n-grant.n)*.245
  const pts=deeds.map(v=>[x(v.e48),y(v.n48)])
  let b=txt(12,20,'Si Wichian · 31895/16532',teal)+txt(312,20,'N ↑',mono,'end')
  b+=outline(deeds.map(v=>[x(v.fig2_e),y(v.fig2_n)]),gold,0,'4 3')
  b+=outline(pts,teal)
  for(const [i,[a,z]] of pts.entries())b+=dot(a,z,teal,1.7)
  if(active){
   const [a,z]=pts[+active.corner-1],[c,f]=pts[+active.to_corner-1]
   b+='<path stroke="'+coral+'" stroke-width="3.5" d="M'+a+' '+z+'L'+c+' '+f+'"/>'+dot(a,z,coral,4.2)+dot(c,f,'#fff',3)
   b+=txt(14,43,'Leg '+active.corner,coral)+txt(14,61,active.m+' m')
  }else b+=dot(162,143,'white',3.2)+txt(13,43,'25 corners',mono)
  b+='<path d="M14 244v4h49v-4" fill="none" stroke="white"/>'+txt(14,264,'200 m')
  b+=txt(14,289,'● Grant traverse',teal)+txt(311,289,'– – Locator map',gold,'end')
  return svg('Basalt concession reconstructed from bearings with the locator map overlaid. '+(active?'Highlighted leg '+active.corner:'The white point is the estimated centre.'),326,304,b)
 }
 function legs(r){
  return h('Corner '+r.corner+' → '+r.to_corner)+shape(r)+
   grid([['Grid bearing',r.deg+'° '+(r.minute==='-'?'—':r.minute)+'′'],['Distance',r.m+' m'],['Relative to corner 1',r.rel_e+' m E, '+r.rel_n+' m N'],['Plan fit residual',r.fit_m+' m'],['Locator offset',r.fig2_delta_m+' m'],['Aerial offset',r.fig7_delta_m+' m']])+
   (r.minute==='-'?warn('The minutes are dashed. The calculation uses zero minutes.'):p('Degrees clockwise from grid north. The offsets compare the starting corner of this leg.'))+
   p(zip('52054','ONEP 52054 · ZIP')+' · Attachment 2, PDF '+r.pdf+', bearing row '+r.line+'. '+file('traverse','All 25 legs'))+planlink()+evidence()
 }
 function namview(t){
  if(t.key==='31861'){
   const [a,b,c]=[grant.song_old,grant.song_green,grant.song_red].map(JSON.parse)
   const pts=r=>r.corners.map(([x,y])=>[161+(x-500100)*.094,145-(y-1607920)*.094])
   const body=txt(14,20,'Song · shared grid',teal)+txt(310,20,'N ↑',mono,'end')+
    outline(pts(c),blue)+outline(pts(b),teal)+outline(pts(a),gold)+
    txt(14,74,'31862',blue)+txt(14,137,'31861',teal)+txt(14,226,'31861',gold)+
    '<path d="M260 253h47" stroke="white" stroke-width="2"/>'+txt(307,269,'500 m',mono,'end')
   return h('One number, two locations')+svg('The approval and monitoring outlines of 31861 are separated by about a kilometre. Adjacent 31862 is north of the newer sketch.',326,279,body)+
    warn('Unplaced · '+grant.song_delta+' m between the two sketch centres after changing datums. No averaging or assumed grid correction.')+
    grid([['Gold · earlier approval',ha(a.area)],['Teal · monitoring map',ha(b.area)],['31861 · registered','46.7804 ha'],['Blue · 31862 sketch',ha(c.area)]])+
    p('The older drawing uses L7017. The later map cites L7018 and the adjacent text says L7017. The areas above measure drawings. They cannot establish a boundary change.')+
    p('The two rights once shared a mining plan. '+jump('rights/F3169','31862/15535')+' expired in 2022. '+jump('rights/F3168','31861/15794')+' has a separate renewal.')+
    p('Even the station symbols disagree with the printed UTM positions. '+file('song','Compare 13 symbols'))+
    p(onep('52874','ONEP 2279')+' · '+link(receipt('2279').url+'#page=32','Approval p. 32')+' · '+zip('52874','Monitor 52874')+', ch. 1 pp. 2–5 and ch. 3 fig. 3-1. '+link(receipt('grid').url+'#page=40','Map datums'))+planlink()+evidence()
  }
  if(t.key==='31851')return h('Three basalt rights')+
   p('The 2026 report names '+jump('rights/F3178','31878/16098')+' west of the project and '+jump('rights/F3163','31851/15150')+' southwest. It describes the latter as having the same operator as '+jump('rights/F3187','31895/16532')+'. Keep the numbers separate.')+
   grid([['31851 · original','35.2120 ha'],['Renewal request','28.6028 ha'],['Register','28.6028 ha']])+
   warn('The reduced area agrees with the register. The report text names L7017 and its map credits L7018. No new point for the older right.')+
   p(onep('40740','ONEP 980')+' · '+zip('40740','Monitor 40740')+', ch. 1 pp. 1, 3. '+zip('52054','Monitor 52054')+', ch. 1 p. 5 §1.3.4.')+planlink()+evidence()
  return h('Si Wichian · basalt for construction')+shape()+overview()+
   p('The survey returns to within '+(+grant.closure*100).toFixed(1)+' cm after '+(+grant.length/1000).toFixed(3)+' km. '+jump('legs/1','Walk the 25 legs →'))+
   grid([['Survey',ha(grant.area)],['Register','23.1632 ha'],['Estimated centre',grant.lat+'° N, '+grant.lon+'° E'],['Map centre offset',grant.topo_delta+' m'],['Aerial centre offset',grant.aerial_delta+' m']])+
   warn('The dot marks an estimated concession centre. A grid cross locates the drawing. Neither the working face nor the water sample is pinned. Both check maps reuse the same linework.')+
   h('When did it open?')+p('The grant starts on 25 September 2023. The opening letter is dated 7 February 2024. The monitoring report says mining began that month.')+
   warn('The attached grant and chapter 1 say 24 September 2043. The DPIM entry gives 24 September 2028. Both dates remain visible pending the amendment history.')+
   p(onep('52054','ONEP 11414')+' · '+zip('52054','January–June 2026 ZIP')+' · Attachments PDF 5–7, 9. Chapter 1 pp. 1–7 and chapter 2 p. 3. '+file('survey','Fit results'))+planlink()+evidence()
 }
 function pitwater(t){
  const other=u.water.find(v=>t.date===v.date&&t.station!==v.station),well=!!t.TDS_mg_L
  const x=v=>50+100*(+v-6.5)
  let b=txt(14,19,'pH · same-day samples',mono)+txt(310,19,'2024–26',mono,'end')
  for(const n of [7,8,9])b+='<path stroke="#2a4054" d="M'+x(n)+' 32v146"/>'+txt(x(n),194,n,mono,'middle')
  for(const [i,r] of u.water.filter(r=>r.TSS_mg_L).entries()){
   const w=u.water.find(a=>a.date===r.date&&a.TDS_mg_L),y=48+i*29
   if(t.date===r.date)b+='<rect x="6" y="'+(y-12)+'" width="314" height="24" rx="6" fill="#21415a"/>'
   b+=txt(13,y+4,r.date.slice(2,7).replace('-','/'))+'<path d="M'+x(w.pH)+' '+y+'H'+x(r.pH)+'" stroke="#69839c"/>'+dot(x(w.pH),y,teal,4)+dot(x(r.pH),y,gold,4)
  }
  b+=txt(13,218,'● Village well',teal)+txt(308,218,'● Quarry water',gold,'end')
  const info=receipt(t.monitor,t.lab_member),chapter=receipt(t.monitor,t.chapter_member)
  return h(t.station+' · '+t.date)+svg('Measured pH. Pit water is more alkaline than the village well in each of five rounds. Each row links one pair.',326,230,b)+
   p(jump('water/'+other.key,'Same day · '+other.station+' ↗')+' · '+jump('nam/31895','Grant map'))+
   grid([['Lab · local time',t.key+' · '+t.time],['pH',t.pH],[well?'Dissolved solids':'Suspended solids',(well?t.TDS_mg_L:t.TSS_mg_L)+' mg/L'],['Hardness',t.hardness_mg_L_as_CaCO3+' mg/L as CaCO₃'],['Turbidity',t.turbidity_NTU+' NTU'],['Printed · UTM 48 P',t.e_print+' E, '+t.n_print+' N']])+
   warn(well?'A separate village well. Dissolved solids and suspended solids measure different things.':'All five pit certificates print the same easting, about 300 km from the mapped station. No corrected position assumed.')+
   p('Modern monitoring only. The paired measurements cannot establish a hydraulic connection, mining impact or ancient mineral-forming fluid.')+
   p('Electrometric pH · '+(well?'dried at 180 °C':'dried at 103–105 °C')+' · EDTA titration · nephelometry.')+
   p(zip(t.monitor,'ONEP '+t.monitor+' ZIP')+' · '+esc(info.name)+' p. '+t.lab_pdf+' · '+esc(chapter.name)+' p. '+t.chapter_pdf+'.')+
   p(zip('52054','2026 comparison')+', ch. 3 p. '+t.summary_pdf+', data row '+t.summary_row+' · '+file('pitwater','All 10 samples'))+evidence()
 }
 const tabs={
  nam:['Nam Yuen',nam,t=>t.label,namview],
  legs:['Survey legs',deeds,t=>t.corner+' → '+t.to_corner+' · '+t.m+' m',legs],
  water:['Pit & well',u.water,t=>t.date+' · '+t.station,pitwater,'WW0714'],
  plans:['Ranong plan',d.plans,t=>t.location,plans],
  provinces:['Provinces',lampangData.ledger,t=>t.name+' · '+t.thai,provinces,'THA-069'],
  rights:['Rights',d.rights,t=>t.permit+' · '+sub(t),rights,'F1936'],
  history:['2012 directory',d.history,t=>t.permit+' · '+t.material,history,'H696'],
  growth:['Growth',d.growth,t=>zone(t.locality)+' · '+stage(t),growth,'Q4'],
  inclusions:['Inclusions',d.inclusions,t=>t.sample+' · '+t.Th_C+' °C',inclusions,'T9-1']
 }
 const [tab='plans',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.plans
 $('shBook').innerHTML='<style>#rnPanel{overflow-wrap:anywhere}#rnPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#rnPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#rnPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#rnPanel table{table-layout:fixed;width:100%;min-width:0}#rnPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#rnPanel th{width:43%}#rnPanel svg{display:block;width:100%;height:auto;max-width:440px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="rnPanel"><h3>Thailand · Mining rights and Chatree fluids</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  (list.length>30?'<label>Find a record<input type="search" id="rnFind" placeholder="Record ID, name or locality"></label>':'')+
  '<div id="rnChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="rnPrev">← Previous</button><button class="inlineButton" id="rnNext">Next →</button></nav><div id="rnRead"></div>'+
  p(link(repo+'Ranong.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('rnPrev'),next=$('rnNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('rnChoose').innerHTML='No matching record';$('rnRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-45,filtered.length-100))
  $('rnChoose').innerHTML=pick('rnPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('rnPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('rnRead').innerHTML=render(t)+p(anchor('registers/ranong/'+tab+'/'+t.key,'Link to this record'))
 }
 if(list.length>30)$('rnFind').oninput=e=>{
  const q=e.target.value.toLowerCase().trim()
  filtered=list.filter(t=>(Object.values(t).join(' ')+(tab==='rights'?' '+prov(t.province).name:'')).toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
