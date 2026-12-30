// OID is an inventory key. No sample joins by distance or filename.
function orphanView(focus,{go,repo,pick}){
 const [tab='windows',selection='']=focus?focus.split('/'):['windows']
 let arg=selection
 const u=orphanData.links,cache={}
 function data(k){
  const [fields,values]=orphanData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 patterns',pairs:'Pair test',events:'Growth order',bounds:'Test a metal',laser:'Laser chemistry',gas:'Raman',thermal:'Thermometry',counts:'Paper vs cells',record:'Mine file',nova:'Nova Scotia',yukon:'Yukon',pit:'Pit 18'}
 const jump=(k,l,on=false)=>go('oam/'+k,l,on)
 const csv=(k,l)=>link(repo+'OAM-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const refs=s=>s.split(' ').filter(Boolean).map(k=>jump('record/'+k,'OAM-'+k)).join(' ')
 const map=k=>go('map/'+k,'Locate '+k)
 const n=x=>String(+Number(x).toPrecision(6))
 const source=()=>link(u.paper,'Kerr et al. (2024)')+' · '+link(u.borealis,'Borealis v1.1')+' · '+csv('headers','Sheet keys')
 const duf=()=>p(jump('events/6','Where the trails cross')+' '+jump('nova/13966','Which Dufferin?'))
 const credit='Contains information licensed under the Open Government Licence – Canada.'
 function show(intro,label,rows,key,name,def,render,extra=''){
  const options=rows.map((r,j)=>[String(key(r,j)),name(r,j)])
  const current=options.some(t=>t[0]===arg)?arg:String(def)
  $('shBody').innerHTML='<section id="oamPanel"><h3>Canada · Can a mine explain a mineral pattern?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+extra+pick('oaPick',label,options,current)+'</div><div id="oaRead"></div>'+p(esc(credit)+' '+csv('sources','Sources & hashes'))+'</section>'
  const sel=$('oaPick')
  const paint=()=>{$('oaRead').innerHTML=render(rows[sel.selectedIndex],sel.selectedIndex)+p(link('#registers/oam/'+tab+'/'+sel.value+(tab==='bounds'&&$('oaScale').value==='ratio'?'-Na':''),'Direct link'))}
  sel.onchange=paint
  paint()
 }
 if(tab==='windows')return show(p('Only three patterns have a member within 5 km of a mapped federal record. One of 159 pairs has a record within 1 km on each side.'),
   'Pattern · region',data('windows'),t=>t.candidate,t=>t.candidate+' · '+t.region+' · '+t.mineral,'L10',t=>
    title(t.region+' · '+t.mineral)+table([['List records',t.members],['Within 100 m / 1 km / 5 km',[t.within100,t.within1000,t.within5000].join(' / ')],['Closest list',t.code+' · '+t.name],['Distance',t.nearest_m+' m'],['Both within 1 km',t.both1km+' of '+t.trials+' pairs']])+
    (+t.within5000?p('Nearest inventory '+refs(t.ids)):warn('Beyond 5 km. These references cover eight Canadian jurisdictions and three Alaskan sites. Local workings may be missing.'))+
    (t.candidate==='L10'?p(jump('pairs/71','Dwyer and the roadcut')+' '+jump('events/1','Alteration evidence')):'')+
    p(data('pairs').filter(r=>r.candidate===t.candidate).map(r=>jump('pairs/'+r.row,r.trial+' #'+r.row)).join(' '))+
    p(link('#mineral-layers/overprint/'+t.candidate,'Original pattern')+' · '+go('yukon/windows/'+t.candidate,'Compare isotope coverage'))+
    p(csv('windows','All 54')+' · '+csv('nearest','2,851 distances')))
 if(tab==='pairs')return show(p('A mineral omitted from a locality list may still be present. Distances run from each original locality to its nearest federal reference.'),
  'Comparison',data('pairs'),t=>t.row,t=>t.candidate+' · #'+t.row+' · '+t.trial+' · '+t.listed+' / '+t.unlisted,71,t=>{
   const q=data('windows').find(v=>v.candidate===t.candidate)
   return title(q.region+' · '+q.mineral)+['listed','unlisted'].map(k=>p((k==='listed'?'Listed':'Unlisted')+' · '+esc(t[k])+' · '+esc(t[k+'_m'])+' m to '+refs(t[k+'_ids']))).join('')+
    (t.row==='71'?p('Dwyer and Little Cardiff Lake share seven original mineral names. Dwyer alone lists augite, calcite and zircon. Only the roadcut lists phlogopite.')+
     table(data('dwyer').slice(1).map(v=>[v.name,v.from_cut_m+' m from surveyed cut']))+
     warn('The roadcut lies near a mica working. Its identity is open. Guillet puts an old pit 200 feet west of the cut, Wilson gives 2,000 feet. Neither offset locates the roadcut.')+
     p(link(u['imr.pdf']+'#page=24','Guillet · p. 16')+' · '+link(u['mdi.html'],'Ontario · open cut')+' · '+csv('dwyer','Test both offsets'))+
     p(jump('events/1','What was replaced?')):warn('At least one side lies over 1 km from this inventory. Proximity cannot show which mineral came later.'))+
    p(jump('windows/'+t.candidate,'Pattern '+t.candidate)+' · '+csv('pairs','159 comparisons'))
  })
 if(tab==='events')return show(p('At Dwyer the host changed. At Dufferin some of the cavities themselves may have changed. Follow the scale of each observation.'),
   'Observation',data('events'),t=>t.key,t=>t.key+' · '+t.place+' · '+t.kind,6,t=>
    title(t.kind+' · '+t.place)+p(esc(t.evidence))+warn(t.boundary)+p(link(t.url,t.locator)+' · '+csv('events','Eight observations'))+
    (t.place==='Dufferin'?p(jump('bounds/As','Test arsenic')+' '+jump('counts','Review the counts')+' '+jump('nova/13966','Area reference')):p(jump('pairs/71','Compare the locations')+' '+refs('A3751'))))
 if(tab==='record'){
  const all=data('records'),current=all.find(v=>v.oid===arg)||all.find(v=>v.oid==='A3751')
  const groups=[...new Set(all.map(t=>t.source_region))].sort().map(k=>[k,k+' · '+all.filter(t=>t.source_region===k).length+' references'])
  show(p('NRCan · 8,771 references. 8,650 mapped and 121 held for evidence of workings. Names and site status reflect the dated source.'),
    'Inventory reference',all.filter(t=>t.source_region===current.source_region),t=>t.oid,t=>t.oid+' · '+t.name,current.oid,t=>{
     const b=data('borders').find(v=>v.key===t.oid)
     const url=u['en.json'].split('?')[0]+'/query?where=Unique_Identifier%3D%27'+t.oid+'%27&outFields=*&f=pjson'
     const cross=t.source_region==='YT'?jump('yukon/'+t.oid,'Compare MINFILE'):t.source_region==='NS'?jump('nova/'+t.oid,'Compare survey points'):['A3750','A3751'].includes(t.oid)?jump('pairs/71','Dwyer and the roadcut'):''
     return title(t.name)+(t.name===t.fr_name?'':p('FR · '+esc(t.fr_name)))+
      (b?warn('Alaska, USA · '+b.classification+' · '+b.distance_m+' m outside BC. The BC source key is retained.')+p(link(b.url,'MINFILE · Alaska')):'')+
      table([['Source key',t.source_region+' '+t.number],['Status',t.status],['Type',t.kind],['Source codes',t.raw_codes||t.raw_name],['Commodity',t.material||'Unresolved'],['Mined quantity · t',t.tonnes],['Last year',t.last_year],['Updated',t.updated],['Latitude',t.latitude],['Longitude',t.longitude],['OID / data row',t.oid+' / '+t.row]])+
      (t.unknown?warn('Unresolved codes · '+t.unknown):'')+(t.hold?warn('Held · '+t.hold+'. No working established.'):p(map(t.site)))+p(cross)+
      p(link(url,'English map row')+' · '+link(u['fr.csv'],'French CSV')+' · '+csv('codes','Code key')+' · '+csv('records','Full register'))
    },pick('oaRegion','Source jurisdiction',groups,current.source_region))
  $('oaRegion').onchange=()=>orphanView('record/'+all.find(t=>t.source_region===$('oaRegion').value).oid,{go,repo,pick})
  return
 }
 if(tab==='nova')return show(p('Test 797 Nova Scotia references against 8,619 openings and 356 producer positions. Several positions can refer to one producer.'),
   'Federal reference',data('nova').filter(t=>t.comparison==='opening'),t=>t.oid,t=>t.oid+' · '+data('records').find(v=>v.oid===t.oid).name,'13966',t=>
    title(data('records').find(v=>v.oid===t.oid).name)+p(refs(t.oid))+
    data('nova').filter(r=>r.oid===t.oid).map(r=>table([['Closest '+r.comparison,r.nearest_names],['Survey feature',r.features],['Commodity',r.nearest_commodities],['Distance',r.distance_m+' m'],['25 / 100 / 500 m',[r.within25,r.within100,r.within500].join(' / ')]])+p(r.ids.split(' ').map(map).join(' '))).join('')+
    (t.oid==='13966'?warn('Ten openings within 100 m. The mine name is an area clue. None of these points fixes the position of the sampled quartz in saddles 3 and 6.')+
     p(jump('events/6','Read the quartz')+' '+refs('14151 A4337')):warn('The nearest point may represent a different excavation or commodity.'))+
    p(jump('nova/13939','Gays River gold')+' · '+csv('nova','All distances')))
 if(tab==='yukon')return show(p('172 references share 137 published MINFILE numbers. A shared number can cover several workings.'),
   'Yukon reference',data('yukon'),t=>t.oid,t=>t.number+' · '+t.oid+' · '+t.survey_name,'13354',t=>
    title(t.survey_name+' · '+t.number)+table([['Federal description',t.label],['Uses of key',t.listed],['Survey label',t.survey_status],['Other names',t.other],['Distance',t.distance_m+' m'],['Survey materials',t.survey_commodity]])+
    p(refs(t.oid)+' · '+link(t.url,'Yukon survey')+' '+(t.producer?map(t.producer):''))+
    (t.oid==='13354'?warn('The federal file calls Comstock an underground past producer. Porcupine Vein is an alias. The disputed sulphur assignment still needs the sample log.')+p(go('yukon/audit/2307-S','Check row 2307')):'')+
    p(csv('yukon','All references')))
 if(tab==='bounds'){
  const rows=data('bounds')
  const prior=rows.filter(t=>t.scope==='All')
  const scale=arg.endsWith('-Na')?'ratio':'ppm'
  const relative=scale==='ratio'
  if(relative)arg=arg.slice(0,-3)
  show(p('Dufferin · Do the earlier and later trails differ? Each interval brackets a median in the chosen units. Every “less than” result can lie between zero and its own limit.'),
   'Element · laser table A3',prior.filter(r=>!relative||r.element!=='Na'),t=>t.element,t=>t.element+' · column '+t.column,'As',t=>{
    const set=rows.filter(r=>r.element===t.element).map(r=>relative?{...r,...data('sodium').find(v=>v.scope===r.scope&&v.element===t.element)}:r)
    const cap=Math.max(...set.flatMap(r=>[+r.early_max,+r.late_max]))||1
    const line=(r,k,l)=>{
     const lo=r[k+'_min'],hi=r[k+'_max']
     const interval=lo===hi?n(lo):n(lo)+'–'+n(hi)
     const how=r[k+'_limits']+'/'+r[k+'_reported']+' limited'
     return '<div class="oaLine"><b>'+l+'</b><span class="oaTrack"><span style="left:'+100*lo/cap+'%;width:'+100*(hi-lo)/cap+'%"></span></span><strong>'+interval+'</strong></div><small>'+l+' · '+how+'</small>'
    }
    const panels=set.map((r,i)=>{
     const desc=i===1?'Remove repeated file labels':i===2?'Unique files in saddle 6':i>2?'Saddle 6 · '+r.scope:'Both saddles'
     return '<div class="oaGroup"><b>'+esc(desc)+'</b><small>'+r.early_total+' / '+r.late_total+' analyses</small>'+
     (r.result==='Missing'?p('Missing values prevent a full median bound.'):line(r,'early','1a')+line(r,'late','2')+p(esc(r.result)))+
     '<details><summary>Source rows</summary>'+['early','late'].map(k=>p((k==='early'?'1a':'2')+' · '+r[k+'_rows'].split(' ').map(v=>jump('laser/'+v,r.column+v)).join(' '))).join('')+'</details></div>'
    })
    return title(t.element+(relative?' / Na · mass ratio':' · ppm')+' · 1a before 2 at trail intersections')+p('The laser calibration uses salinity from microthermometry. Divide each measurement and its limit by sodium in the same row to test the effect of a shared scale.')+p('Common scale from 0 to '+n(cap)+'. A point marks equal bounds. Small groups can contain one analysis.')+
     panels[0]+panels[1]+panels[2]+
     (relative?warn('Mass ratios use each row before the median. They cannot independently verify salinity. Calcium changes direction across tests on this scale.'):t.element==='Au'?warn('The pooled gold ranges overlap. They separate in saddle 6 but overlap in four of five shared analytical blocks.'):warn('These bounds describe the rows. They do not measure sampling uncertainty or date any individual ablation.'))+
     '<details><summary>Five shared blocks in saddle 6</summary>'+panels.slice(3).join('')+'</details>'+
     p(csv('bounds','160 ppm tests')+' · '+csv('sodium','152 ratios')+' · '+source())+duf()
   },pick('oaScale','Compare',[['ppm','Concentration · ppm'],['ratio','Mass ratio to Na']],scale))
  $('oaScale').onchange=()=>orphanView('bounds/'+$('oaPick').value+($('oaScale').value==='ratio'?'-Na':''),{go,repo,pick})
  return
 }
 if(['laser','thermal','gas'].includes(tab)){
  const label={laser:'LA-ICP-MS · ppm',thermal:'Microthermometry',gas:'Raman · gas phase'}[tab]
  const book={laser:'a3.xlsx',thermal:'a1.xlsx',gas:'a2.xlsx'}[tab]
  const headers=data('headers').filter(v=>v.book===book)
  const short=t=>t.filename||t.sample||t.assemblage+' · FI '+t.FI
  return show(p('Quartz in Dufferin saddles 3 and 6 · '+label+'. All three types occur in secondary quartz. Rows across methods have separate identifiers.'),
    'Original worksheet row',data(tab),t=>t.row,t=>'Row '+t.row+' · '+t.type+' · '+short(t),{laser:35,thermal:116,gas:4}[tab],t=>{
     const other=t.filename&&data('laser').find(v=>v.filename===t.filename&&v.row!==t.row)
     const note=tab==='laser'?'Laser targets include single inclusions and assemblages. A limit is not a detection. Blank sulphur cells have no reported value.':
      tab==='thermal'?'Temperatures in °C. Aqueous and bulk salinity use separate wt% NaCl equivalent columns. X values are calculated fractions.':
      'Vapour mole fractions describe the gas phase. The sample label and the FI type column are retained independently.'
     return title(short(t)+' · saddle '+t.zone)+p(esc(headers[0].sheet)+' · '+link(u[book],'Original workbook'))+
      (other?warn('Repeated filename · row '+other.row+' has type '+other.type+'. Keep separate and check the run log.')+jump('laser/'+other.row,'Compare row '+other.row):'')+
      (tab==='thermal'&&(t.row=== '60'||(+t.row>=116&&+t.row<=120))?warn('This temperature falls outside the paper’s Table 2 range. The authors’ row selection is unresolved.'):'')+
      p(esc(note))+table(headers.map(h=>[h.column+t.row+' · '+h.label+(h.unit?' '+h.unit:''),t[h.key]]))+
      p(csv(tab,'All rows')+' · '+csv('ratios','Recomputed ratios')+' · '+source())+duf()
    })
 }
 if(tab==='counts')return show(p('Kerr et al. · Table 2 compared with numerical A1 cells. Five of nine counts differ. No row was removed to force agreement.'),
  'Fluid type · quantity',data('counts'),t=>t.type+'-'+t.column,t=>'Type '+t.type+' · '+t.field,'1a-M',t=>
   title('Type '+t.type+' · '+({aq_wt:'Aqueous salinity',bulk_wt:'Bulk salinity',ThTOT:'Total homogenization'}[t.field]))+
   table([['Published n',t.paper_n],['Workbook n',t.workbook_n],['Workbook range',n(t.low)+'–'+n(t.high)+(t.field==='ThTOT'?' °C':' wt% NaCl eq.')]])+
   (t.paper_n!==t.workbook_n?warn('The paper and archive need a row-level inclusion key. Count differences alone do not identify rejected analyses.'):'')+
   p(t.rows.split(' ').map(k=>jump('thermal/'+k,t.column+k)).join(' '))+p(source()+' · '+csv('counts','Recount')))
 if(tab==='pit')return show(p('Bukuka · two accessions for a 1956 campaign. Both catalogue rows match the saved records. The report contents remain unavailable.'),
   '1957 accession',data('catalogue'),t=>t.accession,t=>t.accession+' · '+t.title,'122104',t=>
    title(t.title)+p(link(t.url,t.locator)+' · '+link(t.catalogue,'Catalogue'))+
    warn('Same author and field year. These may describe one report. Neither title identifies pit 18.')+
    p('One 2018 table image accounts for all 48 entries for the eastern and northern pit lakes in two globe registers. Count these once. No sample key links either lake to the 2019 quartz.')+
    p(go('yukon/pit/1','East lake')+' '+go('yukon/pit/2','North lake')+' '+go('langdon/pit/11','Historical sample'))+
    p(csv('repeat','Compare 48 cells')+' · '+csv('catalogue','Both row hashes')))
}
