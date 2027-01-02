// Keep the placer district, lode and underground sample at their respective scales.
function farView(focus,{go,repo,pick}){
 const d=farData,[tab='districts',id]=focus?focus.split('/'):[]
 const jump=(k,s,on=false)=>go('far/'+k,s,on),point=(k,s)=>go('map/'+k,s+' ↗')
 const file=(k,s)=>link(repo+'FarEast-'+k+'.csv',s)
 const src=(f,n,s)=>link(d.sources.find(r=>r.file===f).url+(n?'#page='+n:''),s)
 const paper=(n,s)=>src('karal17.pdf',n,s)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>',head=s=>'<h4>'+esc(s)+'</h4>'
 const grid=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v||'—'))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,h,s)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+h+'" style="display:block;width:100%;height:auto;max-width:420px;margin:12px auto;stroke:none;stroke-width:1;background:#071b26;color:#dceef3;border-radius:12px;font:11px system-ui;fill:currentColor">'+s+'</svg>'
 const text=(x,y,s,c='#c0d6df')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const line=(x,y,X,Y,c='#284658',w=1)=>'<path d="M'+x+' '+y+' L'+X+' '+Y+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const mint='#6ff1bd',gold='#ffbc66',blue='#67d8eb'
 const pair=k=>d.survey.find(t=>t.key===k)
 const surveyLink=k=>jump('survey/'+k,pair(k).name+' · '+pair(k).number)
 const underground=()=>p(surveyLink('FEL-1057')+' · '+surveyLink('FEP-0153')+' · '+jump('districts/DM-4520003096','Bilibino archive'))
 const tableLink=t=>src(t.pdf,t.page,'96-513-B · PDF '+t.page)
 const scope=t=>t.series==='L'?'Lode':'Placer district'
 function districts(t){
  const r=pair(t.survey),far=+t.km>1
  const chart=svg('Distance between archive and survey points in kilometres, logarithmic scale',225,
   text(10,17,'Separation in km · log scale')+
   [.1,1,10,100,1000].map((v,i)=>text(115+42*i,214,v)+line(120+42*i,26,120+42*i,201)).join('')+
   d.districts.map((v,i)=>{
    const y=33+i*13.4,x=120+42*Math.log10(10*v.km),c=+v.km>1?gold:mint
    return text(10,y+4,v.label,t===v?c:'#c0d6df')+line(120,y,x,y,c,t===v?3:1)+'<circle cx="'+x+'" cy="'+y+'" r="'+(t===v?4.5:2.6)+'" fill="'+c+'"/>'
   }).join(''))
  return head(t.label+' · '+(+t.km).toFixed(far?1:3)+' km')+
   (far?warn('Location conflict. Keep both reported points separate.'):p('District correspondence. Individual workings remain unresolved.'))+
   (typeof creeksData!=='undefined'?p(go('creeks/areas/'+r.key,'Check 1998 outline')):'')+
   p(esc(t.note))+grid([['MAS row '+t.row,t.archive],['Point type',t.point],['Original angles',t.north+' / '+t.east],['MAS commodity',t.commodity],
   ['1993 key',t.map93],['1997 district',r.number+' · '+r.name],['Digital angles',r.lat_dms+' / '+r.lon_dms],['Major commodities',r.major]])+
   p(go('disc/sites/'+t.key,'Read MAS record')+' · '+surveyLink(t.survey))+
   p(point(t.key,'Archive position')+' · '+point(r.key,'Survey position'))+
   p((t.pages93?src('rfe93.pdf',t.pages93.split('–')[0],'93-339 · PDF '+t.pages93)+' · ':'')+tableLink(r))+
   (t.survey==='FEP-0099'?p(jump('districts/DM-4520003081','Compare the preceding row')):'')+
   (t.survey==='FEP-0153'?p(jump('groups','Open the quartz samples')+' · '+jump('growth','Read the growth stages')):'')+
   chart+p('11 within 570 m · 2 over 300 km. These are the 13 Russian archive entries without a core location within 10 km in the original screen. '+file('districts','Download comparisons'))
 }
 function survey(t){
  const m=d.districts.find(v=>v.survey===t.key),a=d.editions.filter(v=>v.key===t.key)
  return head(t.name+' · '+scope(t))+
   (t.hold?warn('Off map · '+t.hold):p(point(t.key,'Find survey position')+' · '+link('#northpacific','Open map filters')))+
   p('This survey includes prospects and districts. The plotted position cannot establish a mine entrance, production or current status.')+
   grid([['Survey ID',t.number],['Deposit type',t.model],['Major',t.major],['Minor',t.minor],['Source region',t.source_region||'No region column'],['Map interior',t.interior],
    ['Digital angles',t.lat_dms+' / '+t.lon_dms],['Printed angles',t.print_lat+' / '+t.print_lon],['Decimal degrees',(+t.lat).toFixed(6)+' / '+(+t.lon).toFixed(6)]])+
   (typeof creeksData!=='undefined'?creekLayer.link(t,go):'')+
   (t.rollover==='1'?warn('The PDF prints 60 minutes. Digital seconds agree with decimal degrees. The map uses the digital value.'):'')+
   (t.outside_sheet==='1'?warn('Outside the nominal map sheet. Check the original map before using this position. A district can cross a sheet boundary.'):'')+
   (t.other_positions?head('Same reported position')+p('A shared coordinate cannot establish identity. ' + t.other_positions.split(' ').map(surveyLink).join(' · ')):'')+
   (t.shared_id==='1'?warn('Another name uses this map number and position. Rows retain separate identifiers.'):'')+
   (m?p(jump('districts/'+m.key,m.label+' · compare MAS')):'')+
   (['FEL-1057','FEP-0153'].includes(t.key)?p('The authors propose a link from the quartz lode to the Karalveem river placer. The quartz samples come from the lode study. '+jump('groups','Inclusion data'))+underground():'')+
   (a.length?head('2003 survey · same arcsecond')+p('Coordinate candidates only. Check the names, scope and working evidence.')+a.map(v=>p(link(v.source,v.entry)+' · '+esc(v.name)+' · '+esc(v.decision)+(v.site?' · '+point(v.site,v.site):''))).join('')+p(file('editions','All candidate pairs')):'')+
   head('Check the row')+p(tableLink(t)+' · '+src(t.file,0,t.file)+' · line '+t.line+' · record '+t.ordinal)+
   p(esc(t.references||'References blank in the export.'))+p(file('survey','Survey and row hashes')+' · '+file('screen','Position checks')+' · '+src('rfenaref.pdf',1,'Bibliography'))
 }
 function groups(t){
  const num=s=>+s.replace(',','.'),x=v=>85+(v-180)*1.18
  const bars=svg('Ten quartz inclusion populations. Homogenization and calculated salinity.',218,
   text(10,17,'Sample')+text(86,17,'Homogenization °C')+text(263,17,'wt% eq.')+
   [180,220,260,300].map(v=>line(x(v),27,x(v),193)+text(x(v)-9,209,v)).join('')+
   d.groups.map((v,i)=>{
    const [lo,hi=lo]=v.hom_C.split('–').map(num),y=35+i*17,c=v.type.startsWith('LC')?gold:blue
    return (t===v?'<rect x="3" y="'+(y-8)+'" rx="4" width="314" height="16" fill="#224357"/>':'')+
      text(9,y+4,v.sample,t===v?mint:'#c0d6df')+text(55,y+4,v.type,c)+line(x(lo),y,x(hi),y,c,3)+
      [lo,hi].map(n=>'<circle cx="'+x(n)+'" cy="'+y+'" r="2.5" fill="'+c+'"/>').join('')+text(266,y+4,v.calculated_wt_pct_NaCl_eq,c)
   }).join(''))
  const temp=s=>s==='н'?'Absent or unclear':s.replace('Г','')+' °C'+(s.endsWith('Г')?' → gas':'')
  return head('Quartz · '+t.location+' · '+t.sample)+p('Karalveem lode · level '+t.level+' · adit '+t.adit+' · Table 7, row '+t.row)+
   bars+p('L · two-phase aqueous. LC · CO₂-bearing. Each row groups at least five similar inclusions. A dot is a single reported temperature. The group sizes and individual values are unavailable.')+
   grid([['Inclusion class',t.type],['Eutectic',temp(t.eutectic_C)],['Ice melting',temp(t.ice_C)],['Gas hydrate melting',temp(t.hydrate_C)],['CO₂ melting',temp(t.CO2_melt_C)],['CO₂ homogenization',temp(t.CO2_hom_C)],['Homogenization',temp(t.hom_C)],['Calculated salinity',t.calculated_wt_pct_NaCl_eq+' wt% NaCl eq.'],['Proposed system',t.proposed_system]])+
   (t.type.endsWith('*')?p('* Joint measurements with V. Yu. Prokofiev at IGEM.'):'')+
   (t.key==='K1'?warn('The unusual borate formula is transcribed as printed. Its interpretation is unresolved.'):'')+
   p('The authors used a Linkam THMSG-600. Temperatures carry no pressure correction. Salinity comes from ice melting or, for CO₂-bearing fluids, hydrate melting. The proposed salts are cryometric interpretations. No ion concentrations can be assigned from this row.')+
   p('The authors infer boiling in fractures at 200–300 bar for veins 45 and 3a. Their broader 600–1,200 bar estimate does not assign a pressure to any one row.')+
   p(paper(18,'Table 7 · p. 43')+' · '+paper(4,'Method · pp. 29–30')+' · '+paper(16,'Interpretation · p. 41')+' · '+file('groups','Export groups'))+underground()
 }
 function growth(t){
  const stages=['Pre-ore','Veins I','Veins II','Zones','Secondary']
  const graph=svg('Karalveem mineral occurrences by stage. Column numbers correspond to the stage list.',493,
   stages.map((v,i)=>text(134+38*i,17,i+1)+line(138+38*i,24,138+38*i,481)).join('')+
   d.growth.map((v,i)=>{
    const y=32+15.2*i,c=v===t?mint:blue
    return text(9,y+4,v.mineral,v===t?mint:'#c0d6df')+v.stages.split(' ').map(k=>{
     const x=138+38*(+k-1)
     return v.dashed==='1'?line(x-11,y,x-3,y,gold,3)+line(x+3,y,x+11,y,gold,3):line(x-11,y,x+11,y,c,v===t?6:3)
    }).join('')
   }).join(''))
  return head(t.mineral+' · '+t.label)+p(t.stages.split(' ').map(k=>k+' '+stages[+k-1]).join(' · '))+
   p(stages.map((s,i)=>(i+1)+' '+s).join(' · '))+graph+
   p('The authors place gold in both vein stages and the later zones. Their scheme associates vein gold mainly with arsenopyrite and zone gold with pyrite. Quartz spans four stages. The inclusion groups have no demonstrated assignment to a specific quartz generation.')+
   p('Bars mark a reported interval in a stage. Gaps carry no absence claim. Dashes follow the figure. Relative durations, abundance and exact order within a stage remain open.')+
   p(paper(17,'Table 6 · p. 42')+' · '+file('growth','Stage rows')+' · '+file('strokes','Figure coordinates'))+underground()
 }
 function bulk(){
  return head('A citation points to Kekura')+warn('Unassigned · exclude from broth comparisons')+
   p('Kondratiev and colleagues quote bulk quartz inclusion chemistry on pp. 40–41. Their reference 14 names the Kekura deposit. The cited sample identity remains unresolved. These values cannot be assigned to either deposit or any of the ten groups here.')+
   p('The major cations and anions each sum to 1.00 despite the printed g/kg units. A separate 25 g/L value is given. Check the original laboratory report before using these numbers.')+
   p('The cited paper gives Kekura bulk chloride as 1.2, 0.3 and 1.1 g/kg water. The later text gives 0.03. None of the columns reproduces the quoted value. '+jump('kekura','Compare all three columns'))+
   grid(d.unassigned.map(t=>[t.analyte,t.value+' '+t.unit_as_printed]))+
   p(paper(15,'Bulk analysis · pp. 40–41')+' · '+paper(19,'Reference 14')+' · '+file('unassigned','Held values'))
 }
 function kekura(t){
  return head('Kekura · '+t.zone)+p(esc(t.original)+' · column '+t.column)+
   p('Kryazhev, Dvurechenskaya and Uyutov (2013) report 120 analyses in the quartz inclusion section and six in the bulk section. Counts apply across the table. The two methods are grouped by zone without a paired sample key.')+
   grid([['Quartz · homogenization',t.quartz_hom_C+' °C'],['Salinity',t.NaCl_equiv_pct+'% NaCl eq.'],['Bulk chloride',t.bulk_Cl_g_kg_H2O+' g/kg water'],['CO₂ / H₂O · molar',t.mol_CO2_H2O],['CO₂ / CH₄ · molar',t.mol_CO2_CH4],['Na / K · molar',t.mol_Na_K],['K / Rb · molar',t.mol_K_Rb],['Local indicators',t.indicator_elements]])+
   p('The shared cells list KCl–NaHCO₃ and a eutectic range of −12.5 to −7 °C. Thermal ranges retain the printed direction. No sample coordinates are assigned.')+
   warn('These are Kekura results. The Karalveem paper cites this work but gives different bulk chemistry.')+
   p(src(t.pdf,t.page,'Proceedings · p. 89')+' · '+file('kekura','Three columns')+' · '+jump('bulk','Compare the citation'))
 }
 const tabs={
  districts:['Districts',d.districts,t=>t.label,districts,'DM-4520003082'],
  survey:['Survey',d.survey,t=>t.name+' · '+t.number,survey,'FEP-0099'],
  held:['Off map',d.survey.filter(t=>t.hold),t=>t.name,survey],
  groups:['Fluids',d.groups,t=>t.sample+' · '+t.location,groups,'K2'],
  growth:['Growth',d.growth,t=>t.mineral,growth,'G23'],
  kekura:['Kekura',d.kekura,t=>t.zone,kekura],
  bulk:['Open citation',[{key:'B1'}],()=> 'Kekura citation',bulk]
 }
 if(!Object.hasOwn(tabs,tab))return
 const [title,a,label,fn,first]=tabs[tab],chosen=a.find(r=>r.key===id)||a.find(r=>r.key===first)||a[0]
 $('shBody').innerHTML='<section id="farPanel" style="overflow-wrap:anywhere"><h3>North Pacific · placers and veins</h3><nav style="display:flex;flex-wrap:wrap;gap:12px;margin:12px 0">'+
  Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join(' ')+'</nav>'+
  pick('farPick',title,a.map(t=>[t.key,t.key+' · '+label(t)]),chosen.key)+
  '<nav style="display:flex;justify-content:space-between;margin:12px 0"><button class="inlineButton" id="fePrev">← Previous</button> <button class="inlineButton" id="feNext">Next →</button></nav><div id="feRead"></div>'+
  p(link(repo+'FarEast.md','Methods and limits')+' · '+file('sources','Sources')+' · '+file('pages','Pages'))+'</section>'
 const sel=$('farPick')
 sel.onchange=()=>{
  const t=a[sel.selectedIndex]
  $('fePrev').disabled=sel.selectedIndex===0
  $('feNext').disabled=sel.selectedIndex===a.length-1
  $('feRead').innerHTML=fn(t)+p('<a href="#registers/far/'+tab+'/'+t.key+'">Link to this reading</a>')
 }
 for(const [k,m]of [['fePrev',-1],['feNext',1]])$(k).onclick=()=>{sel.selectedIndex+=m;sel.onchange()}
 sel.onchange()
}
