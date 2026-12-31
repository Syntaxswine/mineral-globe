function facetView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['windows']
 const arg=route
 const u=facetData.urls,cache={}
 function data(k){
  const [fields,values]=facetData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"windows":"54 tests","records":"Nine localities","sequence":"Knipan","fluids":"Koralpe fluids","ranges":"Compare ranges","growth":"Growth evidence","sites":"Canada","korea":"South Korea","malta":"Malta"}
 const jump=(k,l,on=false)=>go('facet/'+k,l,on)
 const csv=(k,l)=>link(repo+'Facet-'+k+'.csv',l)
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
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 function show(intro,label,rows,key,name,def,render){
  const searchable=rows.length>50
  const search=searchable?'<label class="fcFind">Find a record<input id="fcQuery" type="search" placeholder="Name, number or mineral" autocomplete="off"></label><small id="fcCount" role="status"></small>':''
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="facetPanel"><h3>Growth & mine histories</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+search+
   '<div class="irSelect">'+pick('fcPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="fcRead"></div>'+p(link(repo+'Facet.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  let sel=$('fcPick'),filtered=rows
  const normalize=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  if(searchable){
   const query=$('fcQuery')
   const terms=rows.map(r=>normalize([name(r),...Object.entries(r).filter(([k])=>!['shape','other'].includes(k)).map(([,v])=>v)].join(" ")))
   query.oninput=()=>{
    const words=normalize(query.value.trim()).split(/\s+/),old=sel.value
    filtered=rows.filter((r,i)=>words.every(w=>terms[i].includes(w)))
    $('fcCount').textContent=filtered.length+' of '+rows.length+' records'
    sel.parentElement.parentElement.innerHTML=pick('fcPick',label,filtered.map(t=>[t[key],name(t)]),old)
    sel=$('fcPick')
    sel.disabled=!filtered.length
    sel.onchange=paint
    if(filtered.length)paint()
    else $('fcRead').innerHTML=p('No results. Try a shorter name or clear the search.')
   }
  }
  function paint(){
   const r=filtered[sel.selectedIndex],body=$('fcRead'),permalink=s=>p(link('#registers/facet/'+tab+'/'+sel.value+s,'Direct link'))
   body.innerHTML=render(r)+permalink('')
  }
  sel.onchange=paint
  paint()
 }
 const details=(r,k)=>p(csv(k,'Download rows')+' · '+csv('pages','Page checks'))
 const indexes=new Map()
 function related(k,f,v){
  const h=k+'_'+f
  if(!indexes.has(h)){
   const by=new Map()
   for(const t of data(k)){
    if(!by.has(t[f]))by.set(t[f],[])
    by.get(t[f]).push(t)
   }
   indexes.set(h,by)
  }
  return indexes.get(h).get(v)||[]
 }
 const pos=t=>t.lat+'°, '+t.lon+'°'
 const where=t=>t.site?p(globe(t.site)):warn('Off globe · '+t.hold)
 const browse=(intro,label,name,def,render)=>show(intro,label,data(tab),'key',name,def,t=>render(t)+details(t,tab))
 const minerals=['Quartz','Beryl','Muscovite','Ilmenite','Zircon']
 const over=k=>'<a href="#mineral-layers/overprint/'+esc(k)+'">Back to '+esc(k)+' on Earth ↗</a>'
 const record=k=>jump('records/'+k,k+' · '+related('records','key',k)[0].short)
 const fields={salt:'Total salinity',total_car:'Total Th · carbonic column',total_aqu:'Total Th · aqueous column',ice:'Ice melting',hydrohalite:'Hydrohalite melting',density:'Density',clathrate:'Clathrate melting',melt_car:'Carbonic melting',eutectic:'Ice eutectic',car_L:'Carbonic Th → liquid',car_V:'Carbonic Th → vapour'}
 const names={S:'Brandrücken',SK:'Klementkogel',Q2:'Quartz Q2',Q3:'Quartz Q3'}
 const paper=()=>link('https://doi.org/10.3390/min11060638','Krenn et al. (2021)')
 if(tab==='windows')return browse(p('Remove one source list at a time. Does the area still have all five names? Can one locality still supply all five?'),'Mineral pattern',r=>r.key+' · '+r.place+' · '+r.focus,'L16',r=>{
  const tested=+r.attempts,fail=related('removals','window',r.key).filter(x=>x.lost)
  let g=''
  minerals.forEach((m,i)=>{
   const n=+r[m],y=21+i*24
   g+=txt(5,y,m)+line(104,y-4,293,y-4,'#2a4254',6)+txt(303,y,n+'',n===1?amber:mint)
   if(n)g+=line(104,y-4,104+189*n/Math.max(1,+r.eligible),y-4,n===1?amber:mint,6)
  })
  return title(r.key+' · '+r.place+' · '+r.focus)+(!+r.eligible?warn('No eligible MED records. This window cannot test the five names.'):svg('Source lists mentioning each mineral. Amber means one list.',132,g))+
   table([['Eligible MED lists',r.eligible+' of '+r.total+' memberships'],['Names in area',r.terms+' / 5'],['Complete lists',r.full],['After one removal',tested?r.survive+' of '+r.attempts+' trials retain the five names':+r.eligible?'Already missing a name':'No test possible']])+
   (fail.length?warn(fail.map(t=>'Remove '+t.name+' · MED '+t.code+' (row '+t.row+') and the area loses '+t.lost+'.').join(' ')):tested?p('Every individual removal leaves all five names somewhere in the area.'):'')+
   (+r.full?p(r.ids.split('|').map(record).join(' ')):'')+
   (+r.full===1?warn('One locality carries the complete list. Remove it and the result depends on pooling records.'):+r.full>1?p('These eight records recur in L01, L06 and L34. Count them once across the three views.'):tested?warn('Only a combination of records supplies the five minerals.'):'')+
   p('A list may span several cuts and generations. The bars measure reporting frequency among eligible records.')+
   p(go('lode/areas/'+r.key,'See the source lists')+' '+csv('removals','995 trials')+' · '+link(repo+'Overprint-records.csv','All memberships'))+p(over(r.key))
 })
 if(tab==='records')return browse(p('Compare all nine complete lists with field reports. The distance is from a catalogue point to a reference, with no correction to either.'),'Locality',r=>r.key+' · '+r.short,'5609',r=>{
  const codes=r.windows.split('|'),at=r.key==='5609'
  return title(r.record)+table([['MED',r.key+' · row '+r.row],['Names',r.minerals],['Catalogue',pos(r)],['Reference',r.reference+' · '+r.gap+' m']])+warn(r.note)+
   related('positions','med',r.key).map(t=>p(link(t.url,t.name+(t.oid?' · NGU '+t.oid:''))+' · '+esc(t.gap)+' m '+(t.site?globe(t.site):''))).join('')+
   (at?p(jump('fluids/S','W07/08 inclusions')+' '+jump('ranges/S-SK-salt','Compare Klem_1')+' '+globe('ATI-3114')):
    (r.page?p(pdf('ivel',r.page,'1935 · p. '+(+r.page+210))):'')+(r.number?
    table([['Table 18',r.number],['Marked',r.marks.split(' ').map(i=>({2:'Quartz',6:'Muscovite',11:'Beryl'})[i]).join(', ')],['Unmarked among five',(r.marks.split(' ').includes('11')?'':'Beryl, ')+'ilmenite, zircon']])+p(pdf('ivel',r.table_page,'Inspect the cells')+' · '+pdf('ivel',92,'Row key'))+p('Unmarked cells do not establish mineral absence.'):'')+
    (r.key==='32427'?p(jump('sequence/Kni3','Compare the three accounts')):'')+
    (r.key==='49716'||r.key==='2471'?p(go('knipan/corridor/'+(r.key==='2471'?'1':'5'),'Compare breccia evidence')):'')+
    (r.key==='2483'?p(go('lode/quarries/2483','Compare Dauren')):''))+
   p(codes.map(k=>jump('windows/'+k,k)).join(' ')+' '+csv('positions','Reference positions'))
 })
 if(tab==='sequence')return browse(p('At Knipan, when did each mineral form relative to thortveitite? Compare two reports by Schetelig with the later survey.'),'Phase',r=>r.phase,'Kni3',r=>
   title(r.phase+' and thortveitite')+
   table([['1911 · step '+r.rank,r.early],['1922 · four localities',r.mid],['1935 · no. 66',r.late]])+
   warn('The 1911 sequence is numbered. The 1922 list alone cannot establish a reversal. The 1935 author attributes his account to Schetelig.')+
   p(esc(r.test))+p(pdf('cent',745,'1911 · cut')+' · '+pdf('cent',746,'Order, p. 722')+' · '+pdf('knip3',2,'1922 · p. 234')+' · '+pdf('knip3',6,'Alteration rims')+' · '+pdf('ivel',23,'1935 · p. 233'))+
   p(link(u['goet.html'],'Göttingen GZG.MIN.8.3.1.4')+' · '+pdf('knip3',14,'Plate II'))+
   p('The catalogue traces a specimen to Schetelig. Its entry does not establish which contact it preserves.')+
   p(record('32427')+' '+go('knipan/growth/14','1935 account')))
 if(tab==='fluids')return browse(p('Ten populations in four hosts. Heating and freezing supply the temperatures. Salinities and densities are calculated. Raman spectra help identify phases.'),'Table 1 row',r=>r.symbol+' · '+r.type+' · '+r.area,'S',r=>{
  const extra=related('chemistry','key',r.key)[0]
  const paths=data('ranges').filter(t=>[t.a,t.b].includes(r.key))
  return title(r.host+' · '+r.area)+table([['Sample set',r.samples],['Chemistry',r.system],['Phases',r.phases],['Texture',({p:'Primary','p-ps':'Primary to pseudosecondary','ps-s':'Pseudosecondary or secondary'})[r.texture]]])+
   warn(r.note)+
   (paths.length?p(jump('ranges/'+paths[0].key,'Compare '+names[paths[0].a]+' and '+names[paths[0].b])):'')+
   table(Object.entries(fields).filter(([k])=>r[k]).map(([k,label])=>[k==='car_L'&&r.key==='N'?'Nitrogen Th → liquid':label,r[k]+(/^n\./.test(r[k])?'':k==='density'?' g/cm³':k==='salt'?' equiv. mass%':' °C')]))+
   (extra?p(esc(extra.field+' · '+extra.relation+' '+extra.first+(extra.second?(r.key==='A'?':':' to ')+extra.second:'')+' '+extra.unit+' · '+extra.basis)+' '+pdf('kor',extra.page,'p. '+extra.page)):'')+
   p('Th is a homogenization temperature. Blank cells are omitted. n.c. means uncalculated and n.o. means unobserved.')+
   p(data('growth').filter(t=>t.groups.split(' ').includes(r.key)).map(t=>jump('growth/'+t.key,t.key+' · '+t.host)).join(' '))+
   p(paper()+' · '+pdf('kor',6,'Methods')+' · '+pdf('kor',7,'Table 1')+' · '+pdf('kor',8,'Continued')+' · '+pdf('kor',r.page,'Discussion of sample set'))+p(csv('cells','All cells')+' · '+csv('chemistry','Text estimates'))
 })
 if(tab==='ranges')return browse(p('Each bar spans a published range. Pick a measurement to look for overlap, a shared endpoint or separation.'),'Quantity',r=>r.a+' / '+r.b+' · '+fields[r.field],'S-SK-salt',r=>{
  const values=[r.one,r.two].map(s=>s.replaceAll('−','-').split(/ to |–/).map(Number).sort((a,b)=>a-b))
  const lo=Math.min(...values.flat()),hi=Math.max(...values.flat()),x=v=>16+306*(v-lo)/(hi-lo)
  let g=''
  values.forEach(([l,h],i)=>{
   const y=i*60+43,c=i?blue:mint
   g+=txt(12,y-17,names[i?r.b:r.a],c)+txt(179,y-17,i?r.two:r.one)+
    line(16,y,322,y,'#314452')+line(x(l),y,x(h),y,c,6)+dot(x(l),y,c,4)+dot(x(h),y,c,4)
  })
  if(r.lo!=='')g+='<rect x="'+(x(+r.lo)-1)+'" width="'+(x(+r.hi)-x(+r.lo)+2)+'" y="51" height="14" fill="'+amber+'" opacity=".85"/>'
  const verdict=r.overlap==='separate'?'Gap of '+r.gap:r.overlap==='touch'?'Touch at '+r.lo:'Overlap from '+r.lo+' to '+r.hi
  return title(fields[r.field]+' · '+r.unit)+svg(verdict+' '+r.unit,124,g)+p(esc(verdict+' '+r.unit+'.'))+
   p(r.a==='S'?'Eight of nine fields overlap between localities. Carbonic homogenization to liquid leaves a 1 °C gap.':'The two salinity ranges meet at 15.0. The younger interpretation rests on trails crossing grain boundaries.')+
   warn('Endpoints can come from different inclusions. Overlap cannot demonstrate one fluid, and a gap alone cannot date an event.')+
   p([r.a,r.b].map(k=>jump('fluids/'+k,names[k])).join(' ')+' '+jump('growth/'+(r.a==='S'?'K5':'K8'),'Inspect the texture'))+
   p(pdf('kor',7,'Table 1')+' · '+pdf('kor',8,'Continued')+' · '+paper())
 })
 if(tab==='growth')return browse(p('Look for a physical contact before inferring a change of fluid.'),'Observation',r=>r.key+' · '+r.host+' · '+r.groups,'K8',r=>{
  const fig=({K1:9,K2:9,K3:9,K4:10,K6:16,K7:10,K8:10,K10:15})[r.key]
  return title(r.host)+p(esc(r.observation))+table([['Authors’ reading',r.interpretation],['Next check',r.test]])+
   p(r.groups.split(' ').map(k=>jump('fluids/'+k,k+' chemistry')).join(' '))+
   p(pdf('kor',r.page,r.locator)+(fig?' · '+pdf('kor',fig,'Inspect figure'):'')+' · '+paper())
 })
 if(tab==='sites')return browse(p('Clara Dallaire-Fortier · MinCan v4. Of 947 histories, 906 pass the position checks. The other 41 remain searchable here.'),'Mine or operator',r=>r.key+' · '+r.name+' · '+r.province+(r.hold?' · held':''),'MCN-202',r=>{
  const near=related('editions','key',r.key),periods=related('periods','key',r.key)
  const hubs=related('names','key',r.key)
  const shared=r.shared?r.shared.split(' ').map(n=>jump('sites/MCN-'+n,'Row '+n)).join(' '):''
  return title(r.name)+p(esc([r.town,r.province].filter(Boolean).join(' · ')))+
   (r.label==='operator'?p('The workbook supplies an operator in place of a mine name.'):'')+
   table([['Data row',r.row],['Position',pos(r)],['Inside',r.in_province||'Outside 12 tested units'],['Shared products',r.products]])+where(r)+
   (shared?p('Identical coordinates · '+shared):'')+
   (+r.disagree?warn('The two commodity fields differ. Only shared terms enter the map.')+table([['Combined',r.listed],['Priority slots',r.priority]]):'')+
   table(periods.map(t=>['Period '+t.slot,(t.start||'?')+' – '+(t.end||'?')+(t.check?' · '+t.check:'')]))+
   p('“Open” refers to 2022. An end year may mean suspension. Preserve repeated or conflicting slots for review.')+
   related('permits','mine',r.key).map(t=>title('Inside an Ontario authority')+table([['Permit',t.name],['Registered as',t.kind+' · '+t.status],['Edge distance',t.edge_m+' m']])+p(go('lode/sites/'+t.authority,'Inspect '+t.authority)+' '+csv('permits','Six comparisons'))+warn('The permit boundary does not identify a historical working. Do not transfer its commodity or status.')).join('')+
   (hubs.length?p('Historical Hub comparisons')+table(hubs.map(t=>[t.muid+' · '+t.oid,t.gap_m+' m'])):'')+
   (near.length?p('Federal map comparisons')+near.map(t=>p(link(t.source,t.year+' · '+t.feature)+' '+esc(t.name+' · '+t.gap_m+' m · '+(+t.label?'name':'distance'))+' '+globe(t.site))).join(''):'')+
   warn('Same names can refer to different workings. '+(+r.hub_source?'MinCan cites the Hub for this row. ':'')+'The federal series can also share sources with MinCan.')+
   p(link(u.doi,'MinCan v4')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+link('https://www.arcgis.com/apps/dashboards/780a4bc0aa524cc38e10a4699bc3511e','Historical Hub'))+
   p(csv('periods','All periods')+' · '+csv('names','Hub leads')+' · '+csv('editions','Federal editions'))
 })
 if(tab==='korea')return browse(p('5,147 closed-mine records in 16 regions. Search a Korean name, district, class or English region. No point coordinates were supplied.'),'Archive row',r=>r.key+' · '+r.mine_type_column+' · '+r.province+' '+r.district+' · '+r.kind,'KR-46',r=>{
  const t=related('totals','key','2024-'+r.kind)[0],later=related('totals','key','2025-'+r.kind)[0]
  return title(r.mine_type_column+' · '+r.kind)+p(esc([r.region,r.province,r.district,r.town,r.village].filter(Boolean).join(' · ')))+
   table([['CSV record',r.row],['Status',r.status+' · closed'],['광산명 · name field',r.mine_name_column],['광산유형 · type field',r.mine_type_column],['Rows with this name',r.frequency]])+
   (r.same?p('All seven fields repeat in '+r.same.split(' ').map(n=>jump('korea/KR-'+n,'row '+n)).join(' ')+'.'):'')+
   warn('Column contents appear transposed. The second field contains just three classes. All three counts match the separate 2024 series. Repeated rows remain distinct.')+
   table([['2024 · this class',t.observed+' records'],['2024 · official',t.official+' · row '+t.row],['2025 · official',later.official+' · row '+later.row]])+
   p('The later series totals 5,168. It does not identify the changed records.')+
   p(link(u['kr.html'],'KOMIR names')+' · '+link(u['kclass.html'],'Class totals')+' · '+csv('totals','Five years'))
 })
 if(tab==='malta')return browse(p('Compare permit codes with INSPIRE quarry IDs. The proposed rule has 54 candidates, 32 ERA-only codes and 10 WFS-only codes.'),'Code',r=>r.key+' · '+r.test,'SM32',r=>
  title(r.key+' · '+r.test)+table([['ERA register rows',r.rows],['Code match',r.test==='candidate'?'Check source':'No exact candidate']])+
  (r.rows?p(r.rows.split(' ').map(n=>go('pripyat/malta/'+n,'ERA row '+n)).join(' ')):'')+
  (['SM32','SM42'].includes(r.key)?p('The survey name supports the SM32 permit at Ta’ l-Isqof, Mqabba. ERA uses SM42 for Piccolo Feudo. The published Quarry 32 reference still needs a dated concordance.')+p(jump('malta/'+(r.key==='SM32'?'SM42':'SM32'),'Compare codes')):'')+
  warn('Code similarity is a lead. The comparison adds no positions and makes no claim of current operation.')+
  p(link(u['mtmine.xml'],'Mine features')+' · '+link(u['mtocc.xml'],'Source geometry')+' · '+link(u['halemeta.xml'],'Metadata')))
}
