// The three marks refer to printed labels on a consultation plan only.
const ranongLayer=(()=>{
 function add(dest,rows){
  for(const a of ranongData.plans)if(a.site){
   const title='Hat Som Paen · '+a.key,kind='Kaolin application · '+a.location
   dest.set(a.site,{key:a.key,title,kind,words:[a.site,title,kind,'Ranong Thailand หาดส้มแป้น ดินขาว mineral resources development',a.permit,a.application].join(' ')})
   rows.push([+a.lon,+a.lat,title,'Thailand','Kaolin','',kind,a.site])
  }
 }
 const card=t=>'<h3>'+esc(t.title)+'</h3><p>'+esc(t.kind)+'</p><p>Approximate plan label · DPIM consultation map, sheet 5. The grant boundary and excavation remain unlocated.</p><button class="mineAction" data-sh="ranong/plans/'+t.key+'">Compare application and grant ↗</button>'
 return {add,card,passes:(t,k)=>k==='dTHplan'&&!!t?.kind?.startsWith('Kaolin application')}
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
   (t.key==='THA-069'?ranong():['THA-054','THA-055'].includes(t.key)?p(jump('rights/F2228','Chatree · grouped numbers')):'')+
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
 const tabs={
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
