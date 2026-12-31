function karooView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['field']
 const arg=route
 const u=karooData.urls,cache={}
 function data(k){
  const [fields,values]=karooData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"field":"Three contrasts & Knipan","windows":"54 areas","pairs":"Nearby pairs","assays":"Scandium","growth":"Growth evidence","sites":"South Africa","leads":"Mine links","sheba":"Sheba fluids","resources":"Bukuka"}
 const jump=(k,l,on=false)=>go('karoo/'+k,l,on)
 const csv=(k,l)=>link(repo+'Karoo-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>50
  const search=searchable?'<label class="koFind">Find a record<input id="koQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="koCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="karooPanel"><h3>Quarry comparisons</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('koPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="koRead"></div>'+p(link(repo+'Karoo.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('koPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('koQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('koCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('koPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('koPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('koRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('koRead'),permalink=s=>p(link('#registers/karoo/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const by=(k,f='key')=>{
  const index=new Map()
  for(const r of data(k)){
   if(!index.has(r[f]))index.set(r[f],[])
   index.get(r[f]).push(r)
  }
  return id=>index.get(id)||[]
 }
 const field=by('field'),pairs=by('pairs'),inArea=by('pairs','area'),locals=by('local')
 const label=s=>s.split(',')[0]
 const reading=t=>t.report==='contrast'?'Listed at A only':t.report==='both listed'?'Listed at both':'Unlisted at both'
 const pair=t=>title(t.focus+' · '+reading(t))+table([
  ['A · MED '+t.first,t.left],['B · MED '+t.second,t.right],['MED export rows',t.a_row+' and '+t.b_row],
  ['Other names in both',t.shared||'None'],['Other names unique to A / B',t.a_only+' / '+t.b_only]
 ])+p(link(repo+'Overprint-records.csv','Original lists & positions')+' · '+jump('windows/'+t.area,'Check the area'))
 const bar=(s,n,y,color,max)=>txt(8,y,s)+line(91,y-4,91+187*n/max,y-4,color,7)+txt(285,y,n+' m',color)
 function scale(r){
  let a=+r.metres,b=parseInt(r.offset.replace('about ','')),max=Math.max(a,b||0)
  return svg('Distance between the two catalogue points compared with the field description, in metres',87,
   bar('Catalogue',a,19,mint,max)+(b?bar('1935',b,45,amber,max):txt(8,45,'1935 · direction only',amber))+
   (r.entries==='66,67'?bar('1961',30,71,blue,max):txt(8,71,'From A to B · '+r.bearing+'° true')))
 }
 if(tab==='field')return show(p('Three nearby pairs differ by one reported mineral. Compare their lists with the 1935 survey. Knipan shows how a name can move between openings.'),
  'Field comparison',data(tab),'key',r=>r.site,'L06-32604-189643',r=>{
   const t=pairs(r.key)[0],kn=r.entries==='66,67'
   return title(t.focus+' · '+r.site)+scale(r)+p(esc(r.fact))+warn(r.limit)+p('<strong>Next test</strong> · '+esc(r.test))+
    table([['1935 · entries '+r.entries,r.offset],['Catalogue · A to B',r.metres+' m · '+r.bearing+'°'],['Table 18 · '+r.row,r.marks]])+
    p(pdf('ivel',r.page,'Field description')+' · '+pdf('ivel',r.grid,'Table 18')+(kn?' · '+pdf('sn',1,'1961 footnote')+' · '+jump('assays/K2','Knipan beryl'):'')+' · '+jump('growth/Crystal','What can date a contact?'))+pair(t)+details(r,tab)
  })
 if(tab==='windows')return show(p('How close are the lists that disagree? Compare cumulative distances from Knipan. They are examples of quarry spacing, never a rule for merging sites.'),
  'Study area',data(tab),'key',r=>r.key+' · '+r.place+' · '+r.focus,'L06',r=>{
   const a=inArea(r.key),diff=a.filter(t=>t.report==='contrast'),exact=diff.filter(t=>+t.a_only+ +t.b_only===0)
   const bars=['zero','new','pit','pins'],names=['Same point','≤30 m','≤100 m','≤174.5 m']
   const chart=svg('Number of pairs reporting the mineral on one side only, out of all pairs within each distance',130,
    txt(8,15,'One side only',amber)+txt(207,15,'All pairs',blue)+bars.map((s,i)=>{
     const y=39+i*25,w=158/Math.max(1,+r.pins)
     return txt(8,y,names[i])+(+r[s]?line(88,y-4,88+r[s]*w,y-4,blue,9):'')+(+r[s+'_diff']?line(88,y-4,88+r[s+'_diff']*w,y-4,amber,9):'')+txt(257,y,r[s+'_diff']+' / '+r[s])
    }).join(''))
   return title(r.place+' · '+r.focus)+(r.pins!=='0'?chart:p('No eligible pair within 174.5 m.'))+
    p(esc(r.eligible+' eligible MED lists · '+r.held+' held · '+r.pins_ids+' distinct records in contrasts.'))+
    (exact.length?p('<strong>All other names match</strong> '+exact.map(t=>jump('field/'+t.key,field(t.key)[0].site)).join(' ')):'')+
    (a.length?p((diff.length?'Nearest contrasts':'Nearby lists').concat(' · ',(diff.length?diff:a).slice(0,4).map(t=>jump('pairs/'+t.key,t.first+' / '+t.second+' · '+t.metres+' m')).join(' '))):'')+
    warn('Unlisted does not establish absence. Areas reuse records. The bars count pairs, including repeated use of a site.')+
    p('<a href="#mineral-layers/overprint/'+esc(r.key)+'">See the original pattern ↗</a>'+' · '+go('facet/windows/'+r.key,'Omit one record')+' · '+csv('pairs','All 566 comparisons'))
  })
 if(tab==='pairs')return show(p('Ordered by area and distance. A contrast places the list reporting the mineral first. The shared names exclude the focus mineral.'),
  'Two localities',data(tab),'key',r=>r.area+' · '+r.metres+' m · '+label(r.left)+' / '+label(r.right),'L06-32604-189643',r=>
    pair(r)+(field(r.key).length?p(jump('field/'+r.key,'Check the historical table')):'')+details(r,tab))
 if(tab==='assays')return show(p('Oftedal measured scandium in solids. The 1961 study gives an approximate range from ⅔ to 1½ times each reading. These are neither fluid analyses nor confidence intervals.'),
  'Specimen or locality',data(tab),'key',r=>r.label+' · '+r.host,'K2',r=>{
   const local=locals(r.med)[0]
   return title(r.host+' · '+r.reported+' '+r.unit)+p(esc(r.label))+
    (r.low?table([['Estimated range',r.low+'–'+r.high+' ppm Sc']]):'')+warn(r.limit)+
    p(pdf(r.file.slice(0,-4),r.page,r.locator)+' · '+pdf('sc',2,'Spectrograph')+' · '+pdf('sn',3,'Precision'))+
    (local?title('Candidate catalogue entry · '+local.key)+p(esc(local.name))+p(esc(local.minerals))+
     p('MED row '+esc(local.row)+' · '+csv('local','Compare the names')):'')+
    p(jump('field/L34-32427-189645','Which Knipan?')+' · '+go('facet/sequence/Kni5','Beryl growth order'))+
    title('Thortveitite · Ljosland, 1939')+
    table(data('solids').map(t=>[t.analyst+' · column '+t.column,t.Sc2O3+' Sc₂O₃ · total '+t.total+' · sum '+t.check]))+
    warn('Column 2 sums to 98.85 against 99.85 printed. The locality heading alone cannot tie a bulk analysis to this specimen.')+
    p(pdf('rare',63,'Original table')+' · '+csv('solids','Recheck the sums'))+details(r,tab)
  })
 if(tab==='growth')return show(p('Bjørlykke, 1935 · compare the evidence for a growth order with a list from a nearby pit.'),'Observation',data(tab),'key',r=>r.area+' · '+r.evidence,'Crystal',r=>
  title(r.area+' · '+r.evidence)+p(esc(r.finding))+warn(r.limit)+p(pdf('ivel',r.page,'Entry '+r.entry)+' · '+jump('field/L06-189636-189637','Check Ertveit')+' · '+go('facet/sequence/Kni3','Monazite through time'))+details(r,tab))
 const credit=()=>p('Council for Geoscience via '+link(u.za,'SANBI BGIS 2012')+' · grouped and transformed · '+link('https://creativecommons.org/licenses/by-nc-sa/4.0/','CC BY-NC-SA 4.0')+' · '+link(u['dis.html'],'BGIS terms'))
 const province=r=>r.province==='Nothern Cape'?'Northern Cape':r.province
 if(tab==='sites'){
  const rows=by('rows','ref'),others=by('leads','ref'),checks=by('compare')
  return show(p('8,176 rows · 8,168 references · 99 held. A reference may be a shaft, adit or deposit. Historical codes cannot establish present activity.'),
   'SAMINDABA reference',data(tab),'key',r=>r.key+' · '+r.name+' · '+province(r),'ZBG-1819256',r=>{
    const list=rows(r.key),t=list[0],m=checks(r.key)[0],near=others(r.key)
    const source=link(u.za+'/query?objectIds='+r.oids.replaceAll(' ','%2C')+'&outFields=*&f=pjson','Inspect source rows')
    return title(r.name)+(r.site?p(globe(r.site)+' · '+source):warn('Off map · '+r.hold)+p(source))+
     table([['Reference',r.key],['Deposit',t.deposit],['Province',province(r)],['Status · 2012 layer',r.state+' · '+t.legend],['Commodity codes',r.codes],['Farm',t.farm+' '+t.number],['LONG / LAT',t.raw_lon+', '+t.raw_lat],['WGS84 · inferred',r.lon+', '+r.lat],['Datum shift',r.shift+' m'],['LOC_UNC · unit unclear',r.unc]])+
     (r.state==='ABD'?warn('The source assigns ABD and DXP the same DXP label. The code remains unresolved.'):'')+
     (r.neighbours?p('Same coordinates · '+r.neighbours.split(' ').map(z=>jump('sites/'+z,z)).join(' ')):'')+
     (r.variants?warn('Fields vary across source rows · '+r.variants):'')+
     list.map(s=>title('OBJECTID '+s.oid+' · '+s.file)+table([['Type code',s.kind],['Host / unit',[s.host,s.strat].filter(Boolean).join(' · ')],['First / last production',[s.start||'—',s.end||'—'].join(' / ')],['CUM_PROD',[s.amount,s.unit].filter(Boolean).join(' ')],['PROD_PRD',s.span]])).join('')+
     (m?title('Second inventory · same reference')+table([['First commodity',m.primary],['Status',m.status],['Name',m.name],['From shifted / raw',m.cape_m?m.cape_m+' m / '+m.raw_m+' m':'Missing geometry']])+
      (Number(m.cape_m)>1000?warn('Over 1 km apart. Check both locations before linking.'):p('A shared identifier cannot settle location or chronology.'))+
      p(link(u.met+'/query?objectIds='+m.oid+'&outFields=*&outSR=4326&f=pjson','Check layer 5 · '+m.oid)+' · '+csv('compare','Comparison')):p('No UQ_REF match in the second layer.'))+
     (near.length?title('Possible links')+p(near.map(t=>jump('leads/'+t.key,t.other+' · '+t.commodity)).join(' ')):'')+
     (t.name==='SHEBA'?p(jump('sheba/Vapour','Which Sheba inclusion?')):'')+
     p(csv('rows','Full rows')+' · '+csv('bounds','Datum tests')+' · '+csv('sites','All references'))+credit()
   })
 }
 if(tab==='leads'){
  const sites=by('sites')
  return show(p('Compare published names, numbered farms and distances within 1 km. No references are merged.'),
   'Candidate link',data(tab),'key',r=>r.ref+' · '+r.other+' · '+r.basis,'ZBG-1822842-ZAC-201',r=>{
    const t=sites(r.ref)[0]
    return title(t.name+' / '+r.other)+table([['Lead',r.basis],['Distance',r.metres?r.metres+' m':'No survey distance'],['SAMINDABA codes',t.codes],['Other inventory',r.target],['Reported there',r.commodity]])+
     warn('The text description belongs to the other inventory. Verify the working before transferring the commodity.')+
     p(jump('sites/'+r.ref,'2012 reference')+' · '+go('veld/'+r.tab+'/'+r.target,r.tab==='operations'?'Operating survey':'D1 record'))+
     p(csv('leads','All leads')+' · '+link(repo+'Veld.md','Survey sources & terms'))+credit()
   })
 }
 if(tab==='sheba')return show(p('Thomas et al. (2023) · reference quartz supplied in 1980. Microscopy and 532 nm Raman spectroscopy. No secure working, level or unique sample number here.'),
  'Sheba · Barberton',data(tab),'key',r=>r.target,'Vapour',r=>
   title(r.phase)+table([[r.target,r.value+' '+r.unit],['Source',r.locator]])+warn(r.note)+p(pdf('sheba',r.page,'Check observation')+' · '+pdf('sheba',1,'Material & method')+' · '+pdf('sheba',4,'Authors’ interpretation'))+
   title('Which working?')+p('Four historical records are called Sheba. The nearest point to the operating survey among these five is unnamed.')+
   p(['1819256','1143568','1143569','1143570','1143566'].map((z,i)=>jump('leads/ZBG-'+z+'-ZAC-602',['Sheba','Intombi Quarry','No. 1 Fracture','No. 5 Fracture','Unnamed'][i])).join(' '))+details(r,tab))
 if(tab==='resources')return show(p('Rabchevsky (1988) describes three ore bodies at Bukuka. A district history cannot locate one vein specimen.'),
  'Historical mine',data(tab),'key',r=>r.key,'Bukuka',r=>
   title('In situ resources · 1988 compilation')+table([['Ore',r.ore_t+' t'],['Grade',r.wo3_pct+'% WO₃'],['WO₃ calculated / rounded',r.derived_wo3_t+' / '+r.wo3_t+' t'],['W metal · printed',r.w_t+' t']])+
   warn('Page 7 gives a 1959 closure. Page 37 reports conflicting accounts of continued work. These figures are not output.')+
   p(pdf('wo',13,'Table 1')+' · '+pdf('wo',43,'Mine accounts')+' · '+globe('KUK-1'))+
   title('Buk-4 · association IV · quartz')+p('Redina et al. (2019) · microthermometry and Raman. The 13 text pages match across two PDF files. They describe one study.')+
   karooData.buk.map(s=>title('Row '+s.table_row+' · '+s.timing+' · '+s.phase)+table([['Th',s.Th_C+' °C'],['wt% NaCl eq.',s.wt_pct_NaCl_eq],['Pressure · bar',s.pressure_bar_estimate],['Gas phase',s.Raman_gas]])).join('')+
   warn('н.о. means undetermined. The primary salinity and pressure estimates come from different phase groups. Pit 18 remains unlinked.')+
   p(pdf('tpu',7,'Journal table')+' · '+pdf('redina19',7,'Archive table')+' · '+pdf('tpu',5,'Vein description')+' · '+csv('copies','Compare texts'))+details(r,tab))
}
