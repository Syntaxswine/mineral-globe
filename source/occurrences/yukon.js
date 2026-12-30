// The reader uses the same keys and units as the downloadable registers.
function yukonView(focus,{go,repo,pick}){
 const [tab='windows',arg='']=focus?focus.split('/'):['windows']
 const cache={}
 function data(k){
  const [fields,values]=yukonData.tables[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 candidates',pairs:'Pair test',juneau:'Juneau samples',overlap:'Two outlines',area:'Survey record',producer:'Mine status',events:'Growth order',belle:'Keno Hill',depths:'Match depths',audit:'Source conflict',keg:'Keg',gas:'Quartz gases',thermal:'Thermometry',isotope:'Sulphide lab',spots:'Spot match',pit:'Bukuka lakes'}
 const jump=(k,l,on=false)=>go('yukon/'+k,l,on)
 const map=id=>id?go('map/'+id,'Locate '+id):''
 const csv=(k,l)=>link(repo+'Yukon-'+k+'.csv',l)
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const src=(file,page,l)=>link(data('sources').find(t=>t.file===file).url+(page?'#page='+page:''),l)
 const page=(k,p)=>src('buk88/'+k+'0.pdf',p,({ha:'Hantelmann',pr:'Pryer',ma:'Magnall'})[k]+' · PDF '+p)
 const iso=id=>jump('isotope/'+id,'YGS '+id)
 const links=s=>s.split(' ').filter(Boolean).map(iso).join(' ')
 const timing={P:'Primary',PS:'Pseudosecondary',S:'Secondary','':'Timing blank'}
 const salt='Salinity in wt% NaCl equivalent. Temperatures in °C. A dash marks an empty field.'
 const credit='Contains information licensed under the Open Government Licence – Yukon and the Open Government Licence – Canada.'
 function show(intro,label,rows,id,name,def,render){
  const options=rows.map((r,j)=>[String(id(r,j)),name(r,j)])
  const current=options.some(t=>t[0]===arg)?arg:String(def)
  $('shBody').innerHTML='<section id="yukonPanel"><h3>Yukon · Which observations belong together?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('ykPick',label,options,current)+'</div><div id="ykRead"></div><p>'+esc(credit)+' '+csv('sources','Source files & hashes')+'</p></section>'
  const sel=$('ykPick')
  const paint=()=>{$('ykRead').innerHTML=render(rows[sel.selectedIndex],sel.selectedIndex)+'<p>'+link('#registers/yukon/'+tab+'/'+sel.value,'Direct link')+'</p>'}
  sel.onchange=paint
  paint()
 }
 if(tab==='windows')return show('<p>How close is a measured sulphide? Test the 2,851 records behind 54 patterns against 2,628 isotope rows. Only Juneau has a member within 5 km.</p>',
  'Mineral and region',data('windows'),t=>t.candidate,t=>t.candidate+' · '+t.region+' · '+t.mineral,'L13',t=>
  title(t.region+' · '+t.mineral)+table([['Band or line centre',t.centre_m+' m'],['Nearest member',t.nearest_m+' m'],['Within 1 / 5 km',t.within_1km+' / '+t.within_5km+' of '+t.members],['Closest record',t.nearest_code+' · '+t.label],['Target mineral',t.evidence]])+
  '<p>'+go('oam/windows/'+t.candidate,'Compare federal mine references')+'</p><p>Nearest isotope rows '+links(t.ids)+'</p>'+
  (t.candidate==='L13'?warn('Glacier lies 160 m from the Ascension sample. The indexed USGS table lists them separately. Check the host and sample before interpreting the pyrrhotite band.')+jump('juneau/21','Glacier · GM-3765')+' '+jump('juneau/15','Ascension · I-3763'):warn('Distance is a search clue. Unlisted minerals may be present. This screen cannot establish the order of growth.'))+
  '<p>'+data('pairs').filter(r=>r.candidate===t.candidate).map(r=>jump('pairs/'+r.row,r.trial+' #'+r.row)).join(' ')+'</p>'+
  '<p>'+csv('nearest','Compare all positions')+' · '+csv('windows','54 results')+' · '+link(repo+'Overprint.md','Original tests')+'</p>')
 if(tab==='pairs')return show('<p>In 154 of 159 trial rows, both sides would borrow at least one of the same isotope measurements. The trials reuse some pairs. Shared coverage cannot test a local contrast.</p>',
  'Pattern · comparison rule',data('pairs'),t=>t.row,t=>t.candidate+' · '+t.trial+' · '+t.listed+' / '+t.unlisted,74,t=>
   title(t.candidate+' · '+t.mineral+' · '+t.trial)+table([['Lists mineral',t.listed+' · '+t.listed_m+' m'],['Omits mineral',t.unlisted+' · '+t.unlisted_m+' m'],['Shared YGS rows',t.common||'None'],['Using map geometry',t.geometry_common||'None']])+
   '<p>Listed side '+links(t.listed_ids)+'</p><p>Unlisted side '+links(t.unlisted_ids)+'</p>'+
   warn(t.common!==t.geometry_common?'Changing the coordinate source changes the nearest sample. Check the Cob location conflict before reading the result.':t.common?'The same record appears on both sides. Obtain separate host and texture evidence at the two sites.':'Different nearest records. Neither distance establishes that a sample belongs to the target mineral or event.')+
   jump('windows/'+t.candidate,'View pattern')+' · '+csv('pairs','All 159 tests')+' · '+link(repo+'Overprint-pairs.csv','Assemblages'))
 if(tab==='juneau')return show('<p>Indexed text of USGS Table 6. Four underground samples and the South Pit share one printed position across several levels. Plotting them together loses the distinction between workings.</p>',
  'Juneau · Table 6',data('alaska'),t=>t.row,t=>t.sample+' · '+t.locality,21,t=>
   title(t.locality+' · '+t.sample)+table([['Latitude N / longitude W',t.latitude_N+' / '+t.longitude_W],['Minerals',t.host],['²⁰⁶ / ²⁰⁴ Pb',t.Pb206],['²⁰⁷ / ²⁰⁴ Pb',t.Pb207],['²⁰⁸ / ²⁰⁴ Pb',t.Pb208],['Compilation check',t.comparison]])+
   warn('Page image unavailable. Dashes in the index are unresolved. Do not infer a zero or transfer galena ratios to pyrrhotite.')+
   (t.ys?iso(t.ys):'')+' '+jump(t.row==='15'?'juneau/21':'juneau/15',t.row==='15'?'Glacier':'Ascension')+'<p>'+link(t.url,'USGS · PDF 30')+' · '+csv('alaska','22 indexed rows')+'</p>')
 const area=k=>data('areas').find(t=>t.key===k)
 const ref=t=>(t.site||t.key)+' · '+t.reference+' · '+t.kind
 const inside=t=>data('inside').filter(v=>v.area===t.key).map(v=>{
  const r=data({yg:'roads',yk:'deposits',yt:'areas'}[v.layer]).find(q=>q.key===(v.layer==='yt'?'yt':'')+v.object_id)
  return [v.layer+' '+v.object_id+' · '+v.edge_m+' m inside',v.layer==='yt'?ref(r):v.layer==='yg'?r.pit+' · '+r.name+' · '+r.kind:r.number+' · '+r.name]
 })
 if(tab==='overlap')return show('<p>Two surveys can enclose the same road pit and disagree on its extent. Compare 57 intersections in Yukon Albers. Grid north is up.</p>',
  'Disturbance and topographic outline',data('overlap'),(r,i)=>i+1,r=>area(r.area).reference+' × '+area(r.other).site,
  data('overlap').findIndex(t=>t.area==='ya4339')+1,(t,i)=>{
   const v=yukonData.outlines[i],a=area(t.area),b=area(t.other)
   const outline=(rings,c)=>'<path fill-rule="evenodd" stroke-width="1.8" stroke="'+c+'" fill="'+c+'" fill-opacity=".21" d="'+rings.map(run=>'M'+run.join('L')+'Z').join('')+'"/>'
   const pins=new Map(v.markers.map(m=>[m[0],m]))
   return title(a.reference+' · '+b.site)+'<figure><svg viewBox="-8 -8 316 316" role="img" aria-label="Aqua survey and amber NTDB outlines with white reference points">'+outline(v.a,'#61ebd3')+outline(v.b,'#f8b64e')+
    Array.from(pins.values(),([code,x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="4.2" fill="#fff" stroke="#13263d" stroke-width="1.7"><title>'+esc(code)+'</title></circle>').join('')+'</svg>'+
    '<figcaption>Drawing spans '+v.span_m+' m · white points inside either outline</figcaption></figure>'+
    table([['Aqua · '+a.reference,t.area_pct+'% inside amber'],['Amber · '+b.site,t.other_pct+'% inside aqua'],['Shared area',t.intersection_m2+' m²'],...inside(a),...inside(b)])+
    '<p>'+jump('area/'+t.area,a.site)+' '+jump('area/'+t.other,b.site)+'</p>'+
    warn('One row per point and enclosing area. The same point may appear twice. These intersections do not prove common ownership or continued extraction.')+csv('overlap','57 intersections')
  })
 if(tab==='area')return show('<p>2,223 mapped records, 53 coarse references and seven invalid outlines. The globe uses an interior point for each valid mapped polygon.</p>',
  'Reference or map symbol',data('areas'),t=>t.key,ref,'ya4339',t=>{
   const related=data('overlap').map((r,i)=>[r,i+1]).filter(([r])=>[r.area,r.other].includes(t.key))
   return title(ref(t))+table([['Review',t.review],['Object ID',t.object_id],['Scale',t.scale?'1 in '+t.scale:''],[t.source==='ya'?'Image date':'Update date',t.date],['Image or sheet',t.image||t.map_sheet],['Area · m²',t.area_m2],['Marker to edge · m',t.margin_m],['Geometry',t.geometry],...inside(t)])+
    '<p>'+map(t.site)+' '+related.map(([,i])=>jump('overlap/'+i,'Compare #'+i)).join(' ')+'</p>'+warn('The date refers to imagery or a survey update. A mining category alone cannot tell us which minerals were recovered.')+
    src(t.file,'','Feature page · '+t.file)+' · '+csv('inside','All interior points')+' · '+csv('areas','2,283 records')
  })
 if(tab==='producer')return show('<p>35 Yukon references carry a historical production label in the isotope compilation. Two need more evidence. The MINFILE producer flag alone would catch every deposit in this extract.</p>',
  'MINFILE number',data('producers'),t=>t.minfile,t=>t.number+' · '+t.name,'12557',t=>
   title(t.name)+table([['MINFILE',t.occurrence+' · '+t.flag],['Isotope label',t.isotope_status],['Point offsets · m',t.nearest_m+' to '+t.farthest_m],['Map',t.site||'Withheld']])+warn(t.decision)+(t.minfile==='13636'?go('oam/yukon/13354','Federal production reference · Comstock'):'')+(t.name==='Bellekeno'?warn('Sample assignments in the isotope compilation conflict with the thesis. This reference locates the occurrence only.'):'')+(t.minfile==='15128'?jump('depths/13','Match depths')+' ':'')+map(t.site)+'<p>'+links(t.evidence_ids)+'</p>'+link(t.url,t.number)+' · '+csv('producers','35 decisions'))
 if(tab==='events')return show('<p>A rim can show growth order. A second colour or a nearby sample needs its own test.</p>','Texture or stage',data('events'),t=>t.key,t=>t.region+' · '+t.relation+' · '+t.first,1,t=>
   title(t.relation)+table([['One observation',t.first],['Compared with',t.second],['Locator',t.locator]])+'<p>'+esc(t.scope)+'</p>'+src(t.file,t.page,'PDF '+t.page)+' · '+csv('events','10 observations'))
 const idx=(r,i)=>i+1
 const thesisRows=(ids,sulphur)=>ids.split(' ').filter(Boolean).map(k=>{
  const r=data(sulphur?'sulphur':'lead')[k-1]
  return '<article><b>Table '+(sulphur?'4-6':'4-7')+' · row '+k+' · '+esc(r.sample)+'</b><p>'+esc(sulphur?r.host+' · '+r.stage+' · '+r.CDT+'‰ CDT':'Galena · '+[r.PB206_204,r.PB207_204,r.PB208_204].join(' / '))+'</p></article>'
 }).join('')
 if(tab==='audit')return show('<p>Hantelmann · separate sample labels from analytical results. Only two of 70 sulphur rows and one of 18 lead rows coincide on both tests. Keep the original tables and the survey separate.</p>',
  'Survey row and series',data('comparison'),t=>t.key,t=>'YGS '+t.key+' · '+t.verdict,'2188-S',t=>{
   const r=data('isotopes').find(v=>v.OBJECTID===t.ys),s=t.series==='S'
   return title(t.verdict+' · '+r.SAMPLE_NUM)+
    '<p>'+esc(s?r.MINERAL_S+' · '+r.GENERATION_S+' · '+r.S34_VCDT+'‰ VCDT':'Pb 206, 207, 208 over 204 · '+[r.PB206_204,r.PB207_204,r.PB208_204].join(' / '))+'</p>'+
    table([['Rows at this label',t.at_label],['Rows with these fields',t.by_fields],['Both tests',t.both]])+
    (t.at_label?'<p>Original at label</p>'+thesisRows(t.at_label,s):'')+
    (t.by_fields&&t.at_label!==t.by_fields?'<p>Same reported fields anywhere in table</p>'+thesisRows(t.by_fields,s):'')+
    warn('Compare abbreviated BKUD with BKUD09 at equal printed depths. Sulphur uses host, stage and number without converting standards. A repeated value cannot relocate a sample.')+
    iso(t.ys)+' · '+page('ha',s?59:62)+' · '+csv(s?'sulphur':'lead','Original rows')+' · '+csv('comparison','All 88 tests')
  })
 if(tab==='depths')return show('<p>Compare the 15 Bellekeno inclusion sample labels with 53 survey rows. Seven depths coincide. The one apparent host and stage match conflicts with the original table.</p>',
  'Drill hole and depth',data('depths'),t=>t.key,t=>t.sample+' · '+t.test,13,t=>{
   const values=t.inclusions.split(' ').map(k=>data('belle').find(v=>v.fi===k))
   const groups=[...new Set(values.map(v=>v.group))]
   return title(t.test+' · '+t.sample)+groups.map(g=>{
    const a=values.filter(v=>v.group===g)
    return '<p>'+esc(a[0].host+' · stage '+a[0].stage)+'</p>'+a.map(v=>jump('belle/'+v.fi,'FI '+v.fi)).join(' ')
   }).join('')+(t.ys?t.ys.split(' ').map(k=>{
    const r=data('isotopes').find(v=>v.OBJECTID===k)
    return '<article>'+iso(k)+table([['Survey sample',r.SAMPLE_NUM],['Sulphur host',r.MINERAL_S],['Stage',r.GENERATION_S],['δ³⁴S · ‰ VCDT',r.S34_VCDT+(r.S34_ERR?' ± '+r.S34_ERR:'')],['Method',r.METHOD_S]])+'</article>'
   }).join(''):'')+
   (t.table46?'<p>Thesis · compare abbreviated label</p>'+thesisRows(t.table46,true)+page('ha',59)+' ':'')+
   (t.ys?t.ys.split(' ').map(k=>jump('audit/'+k+'-S','Check '+k)).join(' '):'')+
   warn(t.survey_only?'The survey assigns stage 7, but Table 4-6 gives stage 3 at this depth. The ten primary stage 7 inclusions have no confirmed sulphur match.':'Tested identical depths after removing spaces and leading zeros. A shared depth alone cannot link a sulphur value to any of these fluids.')+
   jump('producer/15128','Bellekeno evidence')+' · '+csv('depths','All depth tests')
  })
 if(tab==='belle')return show('<p>Bellekeno · primary inclusions in sphalerite. Median homogenization temperature falls from 231.5 °C in stage 7 (42 values) to 171.75 °C in stage 9 (6). The stage 9 sample is small.</p>',
  'Inclusion number · host and stage',data('belle'),t=>t.fi,t=>'FI '+t.fi+' · '+t.mine+' · '+t.host+' '+t.stage,4,t=>
   title(t.mine+' · '+t.host+' '+t.stage)+table([['Sample',t.sample],['Chip / FI',t.chip+' / '+t.fi],['Type',timing[t.timing]],['Th',t.Th],['Te',t.Te],['Tm',t.Tm],['Tm clathrate',t.TmCl],['Th CO₂',t.ThCO2],['Tm CO₂',t.TmCO2],['Final salinity',t.final],['From ice',t.ice],['From clathrate',t.clathrate],['Analysis date',t.date]])+
   '<p>'+salt+' The author prefers the clathrate estimate when both are available.</p>'+
   warn('The appendix reports 288 analyses. Its 274 dated rows omit FI 9, 17–22, 67, 70, 114, 122, 220, 236 and 239.')+
   (t.mine==='Bellekeno'?jump('depths/'+data('depths').find(q=>q.sample===t.sample).key,'Check this depth')+' · ':'')+page('ha',t.page)+' · '+csv('belle','Appendix IV')+' · '+jump('events/10','Compare stages'))
 if(tab==='keg')return show('<p>50 assemblage rows represent 99 inclusions. A repeated assemblage number can cover different fluid types. Compare estimates from ice and clathrate melting without averaging them.</p>',
  'Table row · host and location',data('keg'),idx,(t,i)=>'#'+(i+1)+' · '+t.host+' · '+t.location+' · FIA '+t.fia,25,t=>
   title(t.location+' · '+t.area+' · '+t.host)+table([['Table / row',(t.page==='205'?'5.7':'5.8')+' / '+t.row],['Assemblage',t.fia],['Inclusions',t.count],['Type',timing[t.timing]+' · '+t.fluid],['First melt',t.first],['Tm clathrate',t.clath],['Tm carbonic',t.carbon],['Ice melt',t.ice],['Th',t.Th],['Td',t.Td],['Ice salinity',t.sal_ice],['Clathrate salinity',t.sal_clath],['Liquid / vapour / solid',[t.liquid,t.vapour,t.solid||'—'].join(' / ')]])+
   '<p>'+salt+' * Gas phase homogenization. CO₂ can affect the ice estimate.</p>'+page('pr',t.page)+' · '+csv('keg','Both tables')+' · '+jump('events/1','Overprint'))
 if(tab==='gas')return show('<p>Macmillan Pass · gas released from quartz. Two paired samples have more CO₂ in milky Q1 than clear Q2. Those labels describe appearance. They cannot establish a time sequence.</p>',
  'Gas burst or weighted mean',data('gases'),idx,t=>t.sample+' · '+t.run,1,t=>{
   const bars=data('carbon').filter(v=>v.sample.startsWith('TYK1-9')||v.sample.startsWith('TYK1-11')).sort((a,b)=>a.sample.localeCompare(b.sample))
   const means=data('means').filter(r=>r.sample===t.sample)
   return '<figure>'+bars.map(v=>'<div class="ykBar"><span>'+esc(v.sample)+'</span><i style="width:'+Number(v.CO2)+'%"></i><strong>'+esc(v.CO2)+'</strong></div>').join('')+
    '<figcaption>CO₂ · mol% · Table 4.1. TYK1-11 Q2 has a summary only.</figcaption></figure>'+
    title(t.sample+' · '+t.run)+table([['Table C.1',t.page+' · column '+t.col],['Amount · mol',t.mol],...means.map(r=>[r.gas+' · mol%',t[r.gas]]),['Sum',t.total]])+
    warn('A burst can combine inclusions. Run 9286d has no readable weight, so its sample average cannot be recomputed.')+
    '<p>Weighted means · printed / replay using rounded inputs</p>'+table(means.map(r=>[r.gas,r.printed+' / '+(r.calculated||'unknown')]))+
    page('ma',t.page)+' · '+page('ma',171)+' · '+csv('gases','All 63 bursts')+' · '+csv('means','Check means')
  })
 if(tab==='thermal')return show('<p>Macmillan Pass · Appendix C.2. The author gives a quartz range of 172–215 °C. Row 28 puts 266 °C under quartz. Keep this conflict visible.</p>',
  'Row · sample and host',data('thermo'),t=>t.row,t=>t.row+' · '+t.sample+' · '+(t.host||'No host printed'),28,t=>
   title(t.sample+' · '+(t.host||'Unspecified'))+table([['Chip / section',(t.chip||'—')+' / '+(t.section||'—')],['Inclusion',t.number],['Tm CO₂',t.TmCO2],['Ice column 1',t.ice1],['Tm clathrate',t.TmCl],['Th CO₂',t.ThCO2],['Ice column 2',t.ice2],['Th',t.Th]])+'<p>All readings in °C. Blank host cells remain blank.</p>'+page('ma',334)+' · '+page('ma',148)+' · '+csv('thermo','55 rows'))
 const isotope=k=>data('isotopes').find(t=>t.OBJECTID===k)
 if(tab==='isotope')return show('<p>2,628 survey rows across Yukon, British Columbia, Northwest Territories and Alaska. These analyses characterize minerals. They do not measure trapped fluid composition.</p>',
  'YGS row · deposit and sample',data('isotopes'),t=>t.OBJECTID,t=>t.OBJECTID+' · '+t.DEPOSIT_NAME+' · '+t.SAMPLE_NUM,1089,t=>{
   const dep=data('deposits').find(v=>v.key===t.deposit)
   const producer=dep&&data('producers').find(v=>v.number===dep.number)
   const match=data('matches').find(r=>r.key===t.OBJECTID)
   const comparison=data('comparison').filter(v=>v.ys===t.OBJECTID)
   const ak=data('alaska').find(v=>v.ys===t.OBJECTID)
   const depth=data('depths').find(q=>q.ys.split(' ').includes(t.OBJECTID))
   const val=k=>t[k]+(t[k+'_ERR']?' ± '+t[k+'_ERR']:'')
   return title(t.DEPOSIT_NAME+' · '+t.SAMPLE_NUM)+
    (comparison.length?warn('This series has conflicting sample assignments. Check the original table before using any isotope value.')+comparison.map(v=>jump('audit/'+v.key,'Check '+v.series+' · '+v.verdict)).join(' '):'')+table([['Source',t.REFERENCE],['Region',t.JURISDICTION],['Zone',t.DEPOSIT_SUBDIVISION],['Number',t.MINFILE_NUMBER],['S mineral',t.MINERAL_S],['Generation',t.GENERATION_S],['Method',t.METHOD_S],['S %',t.S_PERCENT],['δ³⁴S · ‰ VCDT',t.S34_VCDT+(t.S34_ERR?' ± '+t.S34_ERR:'')],['Pb mineral',t.MINERAL_PB],['Generation',t.GENERATION_PB],['Method',t.METHOD_PB],...['206_204','207_204','208_204','207_206','208_206'].map(k=>[k.replace('_','/'),val('PB'+k)]),['Latitude / longitude',t.LATITUDE_DD+' / '+t.LONGITUDE_DD],['Map geometry',t.geometry_lat+' / '+t.geometry_lon],['Offset',t.offset_m+' m']])+
    (+t.offset_m>2?warn('Position conflict. Neither location has been substituted for the other.'):'')+
    '<p>'+(depth?jump('depths/'+depth.key,'Match depths')+' ':'')+(match?jump('spots/'+match.key,match.verdict):'')+' '+(ak?jump('juneau/'+ak.row,'Table 6'):'')+' '+(dep?link(dep.url,dep.name):'')+' '+(producer?jump('producer/'+producer.minfile,'Mine status'):'')+'</p>'+
    src(t.file,'','YGS feature page')+' · '+csv('isotopes','Full register')
  })
 if(tab==='spots')return show('<p>Match sample, host, label, δ³⁴S and reported error within 0.05‰ of the survey. 293 rows have one candidate. Six more require a one-to-one assumption. 64 remain ambiguous.</p>',
  'YGS row · spot test',data('matches'),t=>t.key,t=>t.key+' · '+t.verdict,1497,t=>{
   const r=isotope(t.key)
   return title(t.verdict)+table([['Sample',r.SAMPLE_NUM],['Mineral',r.MINERAL_S+' · '+r.GENERATION_S],['YGS δ³⁴S · ‰',r.S34_VCDT+' ± '+r.S34_ERR],['Candidates',t.candidates],['If used once',t.feasible]])+
    t.candidates.split(' ').map(k=>{
     const p=data('spots')[k-1]
     return '<article><b>Row '+k+' · '+esc(p.sample)+'</b><p>'+esc(p.spot)+'</p><p>'+esc(p.value+' ± '+p.err)+' ‰ VCDT · 2σ · '+page('ma',p.page)+'</p></article>'
    }).join('')+warn('Rows 352 and 353 repeat the same spot ID. A spot label alone does not establish growth order.')+iso(t.key)+' · '+csv('matches','Matches')+' · '+csv('spots','371 original rows')
  })
 if(tab==='pit'){
  const samples=data('lakes').filter(t=>t.field==='pH')
  return show('<p>Bukuka · two pit lakes. In the 2018 table, sulphate is 12 times higher on the eastern slope. The thesis separately labels eastern К.1 and northern К.2. These are modern waters.</p>',
   'Water sample',samples,t=>t.key,t=>t.sample+' · '+t.location,1,t=>{
    const indexed=+t.key>9
    return title(t.location+' · '+t.sample)+table(data('lakes').filter(r=>r.key===t.key).map(r=>[r.field+(r.unit==='pH'?'':' · '+r.unit),r.value||r.state]))+
     '<p>'+esc(t.source)+' · p. '+t.page+'</p>'+
     (indexed?warn('Thesis text indexed. Original download unavailable. Check Table 3.2 and Figure 3.1 against the page images.'):src('buk88/irj.pdf',101,'Table')+' · '+src('buk88/irj.pdf',102,'Slope names')+' · '+src('buk88/irj.jpg','','Table image'))+
     '<p>'+jump('pit/1','1-В · east')+' '+jump('pit/2','1-С · north')+' '+jump('pit/14','БК-15-8')+' '+jump('pit/15','БК-02-12')+'</p>'+
     warn('Neither slope identifies Soviet pit 18 or the 2019 quartz. Do not use these lake analyses as a precursor broth.')+go('langdon/pit/11','Historical samples')+' · '+csv('lakes','333 water fields')
   })
 }
}
