function scarpView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['sites']
 const arg=route
 const u=scarpData.urls,cache={}
 function data(k){
  const [fields,values]=scarpData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={sites:'Seabed',areas:'Boundaries',quarters:'Quarterly returns',decrees:'Old maps',facilities:'Quarries',decisions:'Permits',zones:'Zones',crystals:'Batum',wells:'North Sea',growth:'Growth order',archive:'Bukuka',bands:'54 patterns',stability:'Position test'}
 const jump=(k,l,on=false)=>go('scarp/'+k,l,on)
 const csv=(k,l)=>link(repo+'Scarp-'+k+'.csv',l)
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
 const km=x=>(+x/1000).toFixed(2)+' km'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="scarpPanel"><h3>Seabed, brines and mineral patterns</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('scPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="scRead"></div>'+p(link(repo+'Scarp.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('scPick')
  function paint(){
   const r=rows[sel.selectedIndex],body=$('scRead'),permalink=s=>p(link('#registers/scarp/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const radii=[25,100,250,500,1000]
 const rules={original:'Original list',exact:'Strict core',relaxed:'Relaxed core'}
 if(tab==='bands')return show(p('Only 23 of 54 patterns have any eligible pairs. Hold out both locations, then repeat with each remaining listed point omitted. How far could the two withheld positions move without changing which is closer?'),'Candidate',data(tab),'tag',t=>t.tag+' · '+t.mineral+' · '+t.region,'L02',t=>{
  const rows=data('stability').filter(r=>r.tag===t.tag)
  return title(t.mineral+' · '+t.region)+(rows.length?
   p('Each row gives counts in this order · listed closer / unlisted closer / uncertain. The test moves each withheld position by up to the distance shown. Matching rules reuse sites.')+
   Object.entries(rules).map(([k,l])=>rows.some(r=>r.rule===k)?title(l)+table(radii.map(n=>[n+' m',t[k+n].replaceAll('|',' / ')]))+
    rows.filter(r=>r.rule===k).map(r=>jump('stability/'+r.row,'Pair '+r.row+' · '+(+r.equal_radius_m).toFixed(1)+' m')).join(' '):'').join(''):
   warn('No pair passed the catalogue filters. A missing comparison says nothing about whether alteration occurred.'))+
   p(esc(t.reading))+title('Next field test')+p(esc(t.test))+p(link(t.paper,t.locator)+' · '+go('emirates/transects/'+t.tag,'Original fit')+' · '+csv(tab,'All 54'))
 })
 if(tab==='stability')return show(p('The two withheld points can move independently. Each fitted segment stays fixed. These are sensitivity tests, not measured positional errors.'),'Pair',data(tab),'row',t=>t.tag+' · '+t.mineral+' · '+rules[t.rule]+' · '+t.row,'38',t=>{
  const lo=+t.min_m,hi=+t.max_m,M=Math.max(Math.abs(lo),Math.abs(hi))+2000,x=v=>170+152*v/M
  return title(t.mineral+' · pair '+t.row)+table([['Listed',t.first],['Unlisted',t.second],['Original ordering',t.stable],['Fits',t.trials]])+
   svg('Bounds on unlisted distance minus listed distance in metres',232,txt(3,16,'Unlisted closer',amber)+txt(200,16,'Listed closer',mint)+line(170,27,170,208,muted,1)+
   [0,...radii].map((n,i)=>{
    const y=47+i*31,l=x(lo-2*n),h=x(hi+2*n)
    return txt(2,y-7,n+' m',muted)+line(l,y,h,y,lo>2*n?mint:hi< -2*n?amber:blue,5)+dot(l,y,muted,2)+dot(h,y,muted,2)
   }).join('')+txt(4,229,'Blue · ranking not assured',blue))+
   p('Distance difference · '+f(t.min_m)+' to '+f(t.max_m)+' m. Positive favors the listed point. A radius r can change this difference by at most 2r.')+
   (+t.joint_budget_m?table([['Equal radius must stay below',f(t.equal_radius_m)+' m'],['Limiting omission',t.limiting_omission],['Both within span before movement',t.always_bracketed==='1'?'Always':'Not always']]):warn('The order already varies across fits. No positive radius is certified.'))+
   (t.residual_m?p('ARDF offsets of '+f(t.listed_offset)+' and '+f(t.unlisted_offset)+' m leave at least '+f(t.residual_m)+' m of separation in the distance ranking. These offsets compare catalogues. They do not bound field error.')+p(csvOutside()):'')+
   (t.row==='38'?warn('This ranking survives the catalogue shifts. The pentlandite identification itself is contested.')+go('emirates/scenarios/1','Switch mineral readings'):'')+
   p(go('emirates/pairs/'+t.row,'Inspect individual fits')+' · '+jump('bands/'+t.tag,'Compare the rules')+' · '+csv(tab,'All pairs'))
 })
 function csvOutside(){return link(repo+'Overprint-Alaska.csv','USGS location checks')}
 const keys=t=>t.split('|').filter(Boolean)
 function f(t){return t===''?'—':Number(t).toLocaleString('en-US',{maximumFractionDigits:6})}
 const group=(caption,body)=>'<details><summary>'+esc(caption)+'</summary>'+body+'</details>'
 const credit=()=>p(link(scarpData.meta,'AZTI · EMODnet Human Activities')+' · Aggregates extraction · 31 Aug 2026 · CC BY 4.0. Filtered and compared here.')
 const parcel=(v,label)=>jump('areas/'+v,label||v)
 const place=v=>jump('sites/'+v,v+' · '+data('sites').find(t=>t.ref===v).name)
 const decree=t=>jump('decrees/'+t.source.split('.')[0]+'_'+t.code,t.source+' · p. '+t.first)
 function sketch(plan,label){
  const [shape,pts]=plan.split('|')
  return svg(label,254,'<g transform="translate(55 3) scale(.72)"><path d="'+esc(shape)+'" fill="#1d5e69" stroke="'+mint+'" stroke-width="2" fill-rule="evenodd"/>'+
   (pts?pts.split(' ').map(pt=>dot(...pt.split(','),amber,6)).join(''):'')+'</g>'+txt(299,31,'N ↑',muted)+txt(15,244,pts?'Orange · area reference':'Outline only',amber))
 }
 const receipt=t=>group(t.year+' · '+t.id+' · '+(t.claim==='Positive'?[t.extracted_m3&&f(t.extracted_m3)+' m³',t.extracted_t&&f(t.extracted_t)+' t'].filter(Boolean).join(' / '):t.claim),
   table([['Record',t.record+' · WFS '+t.web_id],['Name',t.area],['Material',t.material],['Purpose / use',[t.purpose,t.use].filter(Boolean).join(' · ')],['Removal m³ / t',f(t.extracted_m3)+' / '+f(t.extracted_t)],['Permit m³ / t',f(t.permitted_m3)+' / '+f(t.permitted_t)],['Request m³ / t',f(t.requested_m3)+' / '+f(t.requested_t)],['Source point → reading',t.original+' → '+t.ref],['Note',t.note],['Provider',t.source],['Access field',t.accessed]])+
   (t.comparison?warn(t.comparison):'')+(t.web_differences?warn('Web service differs · '+t.web_differences):''))
 if(tab==='sites')return show(p('389 marine extraction references in 14 countries. All 80 withheld points remain searchable here. Choose an area to inspect individual reports and dated boundaries.'),'Area reference',data(tab),'ref',t=>t.country+' · '+t.name+' · '+t.ref+(t.hold?' · held':''),'154',t=>{
  const a=data('measurements').filter(x=>x.ref===t.ref).sort((x,y)=>y.year-x.year)
  const o=data('overlap').filter(r=>r.ref===t.ref)
  const codes=[...new Set(data('quarters').filter(r=>keys(r.ref).includes(t.ref)).map(r=>r.zone))]
  const special=['154','357'].includes(t.ref)
  return title(t.name+' · '+t.country)+(t.hold?warn('Withheld · '+t.hold):globe(t.site))+
   p(esc(t.basis)+' · '+esc(t.sea)+'. Dates are source labels. Periods and product reports may overlap.')+
   (t.ref==='406'?warn('The two names likely describe the same reporting area. All four scheduled corners match A_pg_881 within one metre. The limits over the full 2001–25 series are unverified.')+
    p(parcel('A_pg_881')+' · '+link(data('azores')[0].url,'Azores · map 2')+' · '+csv('azores','Four corner checks'))+
    table(data('azores').map(v=>['Corner '+v.corner+' → vertex '+v.vertex0,v.error_m+' m']))+
    p('The '+link('https://ot.azores.gov.pt/store/inc/docs_pota/123/REAA_2001.pdf#page=76','2000–01 table')+' gives 50,002 m³, as does the European 2001 entry. The '+link('https://ot.azores.gov.pt/store/inc/docs_pota/124/REAA_2003.pdf#page=76','2002–03 table')+' gives 49,420 m³. Neither European year matches that amount. These three online references have no local PDF fingerprint.'):'')+
   (t.ref==='373'?warn('The only report names Markgrafenheide. The enclosing polygon does too, but it lacks a date. Confirm the 2011–15 reporting unit against the original HELCOM file.'):'')+
   (special?warn('Six Tranesand entries (29,717 m³) point to Portugal in both European files. Area 542-EA and its boundaries support a Danish attribution. All three Portuguese entries stay at 357.')+
   p(place(t.ref==='154'?'357':'154')+' · '+jump('quarters/542-EA','Check the Danish totals')+' · '+jump('decrees/law13_542-EA','Read the boundaries')):'')+
   table([['ID / source row',t.ref+' / '+t.fid],['Longitude, latitude',t.lon+', '+t.lat],['Attribute offset',f(t.offset_m)+' m'],['Materials',keys(t.materials).join(', ')||'Unspecified'],['Positive rows used',t.positive+' of '+t.linked],['Source note',t.notes]])+
   (t.hold==='Coordinate conflict'?warn('Coordinate fields give '+t.field_x+', '+t.field_y+'. No choice made.'):'')+
   (t.same?p('Same position to six decimals · '+keys(t.same).map(place).join(' ')):'')+
   (o.length?title('Containing areas')+o.map(r=>p(parcel(r.id)+' · '+(r.bounded==='0'?'Incomplete dates':r.in_window?'Reported years in range '+esc(keys(r.in_window).join(', ')):'No shared year'))).join('')+p('A shared place and year cannot assign production to a permit.'):p('No containing shape in this edition.'))+
   codes.map(k=>jump('quarters/'+k,k+' by quarter')).join(' ')+title('Source reports')+a.map(receipt).join('')+
   p(csv('measurements','All amounts & source links')+' · '+csv('sites','Locations'))+credit()
 })
 if(tab==='areas')return show(p('1,369 boundaries, including exploration and expired areas. Orange markers include withheld references. Diagrams are north up and independently scaled.'),'Area outline',data(tab),'id',t=>t.country+' · '+(t.name||t.code)+' · '+t.id,'A_pg_231',t=>
  title(t.name+' · '+t.code)+sketch(t.plan,t.id+' · boundary and area references')+
  table([['Feature',t.id+' · row '+t.fid],['Source period',(t.start||'?')+' – '+(t.end||'?')],['Status in file',t.status],['Kind',t.kind],['Product',t.material],['Approx. area',f(t.area_m2)+' m²'],['Source',t.source],['Note',t.note]])+
  (t.repair?warn('Repaired for analysis only · '+t.repair):'')+p(keys(t.inside).map(place).join(' ')||'No reference falls inside.')+
  (t.country==='Denmark'?data('decrees').filter(x=>x.code===t.code).map(decree).join(' '):'')+
  p(csv('areas','Shapes & source links')+' · '+csv('overlap','Point tests'))+credit())
 if(tab==='quarters')return show(p('Danish common areas · 2010–19. Of 800 annual comparisons, 326 agree on volume, 32 differ, one spans two references and 441 lack an exact match. Expand any year for the four quarters.'),'Reporting area',data(tab).filter(t=>t.year==='2010'),'zone',t=>t.label,'542-EA',t=>{
  const a=data(tab).filter(r=>r.zone===t.zone)
  const max=Math.max(1,...a.flatMap(v=>[+v.removed_m3,+v.EMD_m3]))
  return title(t.label)+svg('Extracted cubic metres by year. Denmark above European records.',282,
   txt(4,16,'Denmark',mint)+txt(116,16,'EMODnet',amber)+a.map((v,i)=>{
    const y=34+24*i
    return txt(4,y+6,v.year)+line(58,y-2,58+174*v.removed_m3/max,y-2,mint,6)+(v.EMD_m3?line(58,y+6,58+174*v.EMD_m3/max,y+6,amber,6):'')+txt(242,y+6,f(v.removed_m3),muted)
   }).join('')+txt(4,279,'Labels · Danish m³',muted))+
   p('Fill sand is part of the reported total. Missing European amounts have no bar. An exact sum can hide product differences.')+
   (t.zone==='542-EA'?warn('2013, 2014, 2015 and 2018 agree. All 580 m³ in 2018 are fill sand here and sand in Europe. 2020 and 2021 fall beyond this return.')+place('154'):'')+
   a.map(v=>group(v.year+' · '+f(v.removed_m3)+' m³ · '+v.verdict,
    table([1,2,3,4].map(i=>['Q'+i+' / fill',f(v['q'+i])+' / '+f(v['fill'+i])]).concat([['Annual / fill',f(v.removed_m3)+' / '+f(v.of_which_fill_m3)],['European m³',f(v.EMD_m3)],['Europe − Denmark',f(v.difference)],['Records',keys(v.ids).join(', ')]]))+
    (v.counterpart?warn(v.counterpart+'. Check reporting scope before reallocating any volume.'):'')+keys(v.ref).map(place).join(' ')+p(link(v.url,'Government table · p. '+v.page+' · data row '+v.row)))).join('')+
    p('The hash covers the numeric transcription. The ministry PDF could be read online only.')+p(csv('quarters','All 6,400 cells')+' · '+jump('quarters/526-IA','Subarea puzzle')+' · '+jump('quarters/544-EA','Paired discrepancy'))
 })
 if(tab==='decrees')return show(p('Danish boundary screen · 255 entries. A match compares footprints independent of dates. Complex and incomplete descriptions are held for reading. The legal text controls.'),'Rule and area',data(tab).map(t=>({...t,key:t.source.split('.')[0]+'_'+t.code})),'key',t=>t.source+' · '+t.code+' '+t.name,'law13_542-EA',t=>
  title(t.code+' · '+t.name)+p(link(u[t.source]+'#page='+t.first,'Heading · p. '+t.first))+
  table([['Vertex pages',keys(t.pages).join(', ')],['Pairs read',t.parsed_pairs],['Screen',t.decision],['Best intersection / union',t.iou?(100*t.iou).toFixed(2)+'%':''],['Hausdorff',t.hausdorff_m?f(t.hausdorff_m)+' m':'']])+
  (t.best?p(parcel(t.best,'Closest · '+t.best)+' '+keys(t.agreement).filter(k=>k!==t.best).map(k=>parcel(k)).join(' '))+p(keys(t.inside).map(place).join(' ')||'No point in the parsed outline.'):'')+
  (t.code==='542-EA'?p('The 2009, 2012 and 2013 schedules give the same five corners. The Danish reference lies '+t.tranesand_margin_m+' m inside the nearest edge. Both EMODnet outlines differ slightly.')+p(pdf('law',35,'2015 limits')+' · '+jump('quarters/542-EA','Reported extraction')):'')+
  group('Parsed coordinates · degrees and minutes',keys(t.vertices).map(s=>p(esc(s))).join(''))+p(csv('decrees','Boundary tests')))
 if(tab==='facilities')return show(p('Denmark · USGS 2024. Eight product listings represent six facility IDs. The regional register describes zones, while a decision identifies particular land.'),'Listing',data(tab),'entry',t=>t.facility+' · '+t.name+' · '+(t.form||t.commodity),'FAC_DNK0003_01',t=>
  title(t.name)+table([['Company',t.operator],['Commodity',t.commodity],['Form',t.form],['Status field',t.status],['USGS row',t.record]])+warn(t.limit)+
  (t.lead?p('Older lead · '+globe(t.lead)):'')+data('decisions').filter(v=>v.facility===t.facility).map(v=>jump('decisions/'+v.ref,v.name+' · '+v.date)).join(' ')+
  p(pdf('dkyear',5,'Chapter · layout line '+t.line)+' · '+link(t.source,'Database')+' · '+csv('facilities','Listing checks')))
 if(tab==='decisions')return show(p('North Jutland · primary permit files. Limits are authorized volumes. The documents do not establish annual production.'),'Decision',data(tab),'ref',t=>t.name+' · '+t.date,'2',t=>
  title(t.name+' · '+t.operator)+table([['Case',t.case],['Land',t.parcel],['Period or change',t.date],['Annual ceiling',t.ceiling_m3_y?f(t.ceiling_m3_y)+' m³':'']])+p(esc(t.notes))+
  p(link(u[t.file]+'#page='+t.page,'Decision · p. '+t.page)+(t.map_page?' · '+link(u[t.file]+'#page='+t.map_page,'Annex B · map'):''))+
  p(jump('facilities/FAC_'+t.facility+'_01','USGS listing')+' · '+jump('zones/'+({'1':'716','2':'716','3':'1033','4':'157'}[t.ref]),'Inspect planning context'))+p(csv(tab,'Decision log')))
 if(tab==='zones')return show(p('Nine locality leads from 1,321 Danish planning areas. Of these national polygons, 837 designate digging areas and 484 identify areas of interest. No planning polygon becomes a pit marker.'),'Planning area',data(tab),'fid',t=>t.name,'716',t=>
  title(t.name)+sketch(t.plan,'Planning boundary · north up')+table([['Type',t.kind],['Resource',t.product==='Ukendt'?'Unknown':t.product],['Area',t.area_ha+' ha'],['WGS84 bounds',t.bbox],['Feature',t.fid]])+
  warn('Zone outline only. Compare with the actual permitted land in the annexes.')+p(link(u['dk.html'],'Danish register')+' · '+csv(tab,'Zone identifiers')))
 const salt=n=>link(u['p'+n+'.html'],'Fabricius · p. '+n)
 const well=n=>jump('wells/'+n,'See the cement temperatures')
 if(tab==='crystals')return show(p('Batum salt dome · well 1A. Primary inclusions in quartz. Fourteen printed groups carry 28 individual temperature rows. The text says 29. One group lacks chemistry.'),'Table and crystal',data(tab),'ref',t=>t.table+' · '+t.crystal+' · '+t.n+' rows','10',t=>{
  const a=data('inclusions').filter(v=>v.ref===t.ref),x=v=>46+2.26*(+v-70)
  return title('Zechstein '+t.Z+' · quartz '+t.crystal)+
   table([['Group salinity',t.sal_wt_pct==='?'?'Unknown':t.sal_wt_pct+' wt%'],['Ca:Mg',t.Ca_Mg],['Chemistry line',t.chem_line],['Relative level',t.level_m+' m'],['dP/dT',t.dP_dT+' MPa/°C']])+
   p('Hydrate melting and phase diagrams constrain Ca:Mg. The author treats halite dissolution as trapping temperature. Group chemistry is shown once.')+
   svg('Derived bubble disappearance to reported trapping temperature',86+23*a.length,
    txt(2,16,'Bubble disappears',blue)+txt(208,16,'Trapping',amber)+a.map((v,i)=>{
     const y=42+23*i
     return txt(3,y+4,v.line)+line(x(v.Th_derived_C),y,x(v.Tt_C),y,muted)+dot(x(v.Th_derived_C),y,blue,5)+dot(x(v.Tt_C),y,amber,5)
    }).join('')+[70,100,130,160,180].map(k=>txt(x(k)-8,61+23*a.length,k+'°',muted)).join(''))+
   a.map(v=>table([['Row '+v.line+' · Tt − ΔT',v.Tt_C+' − '+v.delta_C+' = '+v.Th_derived_C+' °C'],['Paper P / replay',v.P_paper_MPa+' / '+v.P_replay_MPa+' MPa']])).join('')+
   (t.Tt_mean?table([['Printed mean Tt',t.Tt_mean+' °C'],['Mean of printed rows',t.Tt_recount+' °C']]):'')+
   (t.crystal.startsWith('7.14')?warn('I and II have distinct chemistry at −30 m. The table does not by itself prove a growth order.')+jump(t.ref==='10'?'crystals/11':'crystals/10','Switch 7.14 group'):'')+
   (t.ref==='12'?warn('The printed mean is 162 °C. The two values average 160.5 °C. Both are retained.'):'')+
   group('What does the other population tell us?',p('231 fluid–gas inclusions give mean Th 98.1 ± 1.1 °C (99% confidence, SD 6.4). That summary cannot supply a missing row or trapping pressure.')+p(salt(210)))+
   p(link(u['t'+t.page+'.jpg'],'Table '+t.table+' · image')+' · '+salt(207)+' · '+salt(209)+' · '+link(u['salt.html'],'Article'))+
   p(csv(tab,'Group chemistry')+' · '+csv('inclusions','Temperature rows')+' · '+jump('growth/1','Review the textures'))
 })
 if(tab==='wells')return show(p('Danish Central Graben · GEUS 2002/14. A shared temperature cannot identify one fluid. Select a host to see what was actually reported.'),'Well and host',data(tab),'ref',t=>t.well+' · '+t.host,'4',t=>{
  const model=scarpData.model,x=v=>28+(+v-40)*2.32
  return title(t.well+' · '+t.host)+svg('Inclusion temperatures by group in degrees Celsius',246,
   line(x(101),6,x(101),210,muted,1)+data(tab).map((r,i)=>{
    const y=19+i*34
    return txt(2,y,r.well+' · '+r.host,r===t?mint:muted)+keys(r.temperatures_C).map(v=>dot(x(v),y+9,r===t?mint:amber,4)).join('')
   }).join('')+[50,80,101,120,150].map(n=>txt(x(n)-7,231,n+'°',muted)).join(''))+
   table([['Statistic',t.statistic],['Temperature',keys(t.temperatures_C).join(', ')+' °C'],['Salinity',t.sal_eq_wt_pct_NaCl+' wt% NaCl equivalent'],['Evidence',t.sal_basis]])+
   warn(t.limit)+p('GEUS publishes summaries attributed to unpublished Fabricius data. The source supplies no individual sample key here.')+
   (t.ref==='6'?p('Vugg · '+link(model.field_source,model.scenario)+' starts at '+model.temperature_C+' °C and '+model.engine_per_mille+'‰. Proximity to 123 °C cannot verify the starting solution. The vein salinity is inferred and this is a different setting.')+jump('growth/9','Test the vein sequence'):
    p('Gert-1 repeats 101 °C at quartz onset and in one calcite population. The cooler population needs its own explanation.')+jump('growth/6','Which quartz generation?'))+
   p(pdf('central',t.page,'GEUS · p. '+t.page)+' · '+csv(tab,'Well observations'))
 })
 if(tab==='growth')return show(p('Read each observation at its own scale. The paper distinguishes cement, vein and individual crystal textures.'),'Observation',data(tab),'ref',t=>t.scope+' · '+t.a+' / '+t.b,'6',t=>
  title(t.scope)+table([['A',t.a],['A relative to B',t.relation],['B',t.b]])+p(esc(t.evidence))+
  (['5','6'].includes(t.ref)?jump(t.ref==='5'?'growth/6':'growth/5','Compare the other quartz generation'):'')+
  p(t.file==='salt.html'?salt(t.page)+' · '+jump('crystals/10','Quartz inclusion data'):pdf('central',t.page,'GEUS · p. '+t.page)+' · '+well(+t.ref>=9?'6':'4'))+p(csv(tab,'Observations')))
 if(tab==='archive')return show(p('Bukuka · can a reserve inventory connect pit 18 to the 2019 sample?'),'Archive check',data(tab).filter(t=>t.locator==='7858').map((t,i)=>({...t,key:String(i+1)})),'key',t=>t.file==='ned.html'?'Deposit profile':'Auction notice','1',t=>
  title('One account repeated twice')+p('The reserve paragraphs still agree word for word after whitespace normalization. Two pages give one lead to inventory 7858 and protocol 1344.')+
  warn('Neither paragraph supplies a pit-to-specimen key. The 1956 field record and Buk-4 remain separate.')+
  p(link(u[t.file],'NedraDV')+' · '+csv('archive','Paragraph hashes')+' · '+link(repo+'Belgium.md','Report lookup')))
}
