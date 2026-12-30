// Separate the mine inventory, the legal history and the laboratory row keys.
function gemmaView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['windows']
 const u=gemmaData.links,cache={}
 function data(k){
  const [fields,values]=gemmaData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 patterns',links:'Val Malenco',growth:'Events',compare:'Recheck ions',halite:'Trapped brines',means:'Group means',basin:'Two 647s',record:'Mine file',notice:'Notices',survey:'Sardinia'}
 const jump=(k,l,on=false)=>go('gemma/'+k,l,on)
 const csv=(k,l)=>link(repo+'GeMMA-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const mine=id=>data('records').find(t=>t.oid===id)
 const ref=id=>jump('record/'+id,mine(id).name+' · '+id)
 const layer=(n,id,l)=>link(u['meta1.json'].split('/1?')[0]+'/'+n+'/query?where=objectid%3D'+id+'&outFields=*&f=pjson',l)
 const pdf=(file,num,l)=>link(u[file]+'#page='+num,l)
 const annex=num=>pdf('c11.pdf',num,'Appendix 1 · PDF '+num)
 const ch=()=>pdf('c7alt.pdf',28,'Tables 6-7 and 6-8')
 const ions=['Na','Mg','K','Cl','SO4','Ca']
 function show(intro,label,rows,key,name,def,render){
  const options=rows.map(r=>[String(r[key]),name(r)])
  const current=options.some(t=>t[0]===arg)?arg:String(def)
  $('shBody').innerHTML='<section id="gemmaPanel"><h3>Italy · Mines & trapped brines</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('gmPick',label,options,current)+'</div><div id="gmRead"></div>'+p(link(u['status.html'],'ISPRA · GeMMA')+' · '+link(u['lic.html'],'CC BY 4.0')+' · translated and screened · '+csv('sources','Sources & hashes'))+'</section>'
  const sel=$('gmPick')
  const paint=()=>{$('gmRead').innerHTML=render(rows[sel.selectedIndex])+p(link('#registers/gemma/'+tab+'/'+sel.value,'Direct link'))}
  sel.onchange=paint
  paint()
 }
 if(tab==='windows')return show(p('One of 54 patterns reaches the Italian inventory within 5 km. What does a seven-metre match actually tell us?'),
  'Pattern',data('windows'),'candidate',t=>t.candidate+' · '+t.region,'L41',t=>
   title(t.region+' · '+t.mineral)+table([['Locality lists',t.members],['Within 100 m',t.within100],['Within 1 km',t.within1000],['Within 5 km',t.within5000],['Existing pairs',t.trials],['Both within 1 km',t.both1km]])+
   (t.candidate==='L41'?p(jump('links/133035','Investigate Bagnada · 6.991 m'))+warn('No pair met the original list controls in this band. Seven lists include clinochlore. A missing report does not establish absence.'):p('Outside the 5 km screen. The inventory covers Italian mining history.'))+
   p(csv('windows','All patterns')+' · '+csv('nearest','2,851 memberships')+' · '+csv('pairs','159 pairs')))
 if(tab==='links')return show(p('Two localities share six of twelve other mineral names and the same nearest mine. The 1988 concession merger names two different predecessors.'),
  'Val Malenco · L41',data('malenco'),'code',t=>t.code+' · '+t.name,'133035',t=>
   title(t.name)+p('MED row '+esc(t.row)+' · clinochlore '+esc(t.evidence))+p('Nearest · '+ref(t.nearest)+' · '+esc(t.distance_m)+' m')+
   table([['Bagnada',t.m_1166+' m'],['Ponticelli Riva Franscia',t.m_1162+' m'],['Brusada e Largone',t.m_1167+' m'],['Brusada Ponticelli',t.m_1172+' m'],['Other names',t.list.split('|').join(', ')]])+
   p(jump('links/133035','Bagnada list')+' '+jump('links/57010','Mt Motta list')+' '+jump('growth/3','Read the merger'))+
   warn('Separate a company name from a working. Look for chlorite cutting or replacing an identified talc vein in a located specimen.')+p(csv('malenco','17 distance checks')))
 if(tab==='growth')return show(p('Keep the order of mineral growth separate from concession history and sample labels.'),
  'Evidence',data('events'),'key',t=>t.area+' · '+t.key+' · '+t.kind,1,t=>{
   const k=+t.key,f=t.file.split('/').pop()
   return title(t.kind)+table([['Subject',t.a],['Linked evidence',t.b]])+p(esc(t.limit))+
    p(k===6?jump('notice/137',t.locator):link(u[f]+(+t.pdf?'#page='+t.pdf:''),t.locator))+
    p(k<6?[ref('1166'),ref('1162'),ref('1167'),ref('1172'),jump('links','Compare lists')].join(' '):k<10?ref('2042')+' '+jump('compare/A2-1','Inspect KR146I1'):ref('900'))+
    (k===8?p(pdf('c7alt.pdf',27,'Read the ordering rule · Fig. 6-15')):'')+(k===1?warn('ISPRA gives Serpentina as the host. The mine museum describes dolomitic marble. A section through the sampled vein could resolve the scale of this difference.'):'')+p(csv('events','Event evidence'))
  })
 if(tab==='compare')return show(p('Sicily · trace the same ions through successive calculations. All 27 rows in A2 repeat the thesis values using its second sodium column.'),
  'Brennan et al. · 2013',data('compare'),'key',t=>t.key+' · '+t.sample+' · '+t.site,'A2-1',t=>{
   const a=t.table==='A1',b=t.table==='A2'
   const vals=[['Experimental Na',t.Na1],['Halite saturation',t.Na],['HMW model',t.HMW_Na]]
   const max=Math.max(...vals.map(v=>+v[1]))
   return title(t.sample+' · '+t.site)+(b?'<div class="gmBars"><b>Sodium · mmol/kg water</b>'+vals.map(([l,v])=>'<div><span>'+l+'</span><b>'+v+'</b><span class="gmLevel" style="width:'+(100*v/max)+'%"></span></div>').join('')+'</div>':'')+
    p(a?'A1 · published values. Na and Cl include adjustments. Calcium has no column.':'Left column → HMW model · mmol/kg water')+
    table(ions.slice(0,a?5:6).map(k=>[k,t[k]+(a?'':' → '+t['HMW_'+k])]))+
    (b?p('Signed charge residual · mEq/kg water')+table([['Using Na1',t.charge_Na1],['Using Na2',t.charge_left],['HMW',t.charge_HMW]])+
     warn('Calcium was calculated below detection. Charge balance is imposed in the final model. It cannot verify an independent measurement.')+
     p(jump('halite/'+t.source_key,'See the original cells')+' '+jump('growth/8','Upper halite')):a?warn('The table and analytical text describe the unit differently. Keep the date suffix on each label.'):
     t.source_key?p(jump('basin/'+t.source_key,'Possible average · '+t.prior_n+' inclusions'))+warn('Four ions agree. Chloride differs by '+t.Cl_delta+' mmol/kg water. This link remains provisional.'):warn('No matching key in Table 6-7. Keep this at basin scale.'))+
    p(link(u.paper+'#page='+t.pdf,'Table '+t.table+' · p. '+t.page+' · regional row '+t.section_row)+' · '+link(u.attachment+'#page='+t.pdf,'Attachment')+' · '+csv('compare','Calculation table'))
  })
 if(tab==='halite')return show(p('Cendón · 1999 · 413 appendix rows. Italic calcium values were calculated under an anhydrite assumption.'),
  'Table · sample · PDF row',data('halite'),'key',t=>t.section+' · '+(t.sample||'Unlabelled')+' · '+t.key,'24-1-2',t=>{
   const q=data('compare').find(v=>v.table==='A2'&&v.source_key===t.key)
   return title(t.area+' · '+(t.sample||'Unlabelled'))+p('Table 1-'+t.section+' · frame '+t.frame+' · row '+t.row+' · mol/kg water')+
    table([['Na1 · experimental',t.Na1],['Na2 · calculated',t.Na2],...ions.slice(1).map(k=>[k,t[k]]),['Ca basis',t.calcium_basis]])+
    (+t.label_count>1?warn('Repeated label. Use the physical row key.'):!t.sample?warn('No sample name printed.'):'')+
    p(esc(t.source)+' · '+annex(t.pdf)+' · '+annex(3)+' · '+pdf('ub03.pdf',7,'Cryo-SEM-EDS'))+p(jump('means/'+t.mean_key,'Group mean')+' '+(q?jump('compare/'+q.key,'Compare A2'):'')+' '+csv('halite','Appendix rows'))
  })
 function lorca(t){
  const a=data('lorca').find(v=>v.mean_key===t.key)
  if(!a)return ''
  return p(esc(a.sample)+' · '+esc(a.source)+' · '+pdf('c7alt.pdf',10,'Table '+a.table))+
    (a.changed?table(a.changed.split(' ').map(k=>['Chapter · '+k,a[k]]))+
      warn('The chapter and appendix give different results. Keep both printings.'):'')+p(csv('lorca','Lorca cross-check'))
 }
 if(tab==='means')return show(p('Recalculated 490 group values from printed numbers. One differs by more than 0.01 mol/kg water.'),
  'Printed mean',data('means'),'key',t=>t.section+' · '+t.key+' · '+(t.margin||data('halite').find(v=>v.mean_key===t.key).area),'22-1-19',t=>
   title('Table 1-'+t.section+' · '+t.members.split(' ').length+' entries')+table(['Na1','Na2',...ions.slice(1)].map(k=>[k,t[k]]))+
   (t.key==='22-1-19'?warn('Lorca · L222i1 and L222i2 give 1.85 for Na1. The printed mean is 2.01. Both values are retained.'):'')+
   lorca(t)+p(t.members.split(' ').map(k=>jump('halite/'+k,k)).join(' '))+p(annex(t.key.split('-')[0])+' · '+csv('checks','490 checks')))
 if(tab==='basin')return show(p('Two boreholes have a sample 647. Each matches a different compilation row in four ions. Neither is a Realmonte sample.'),
  'Table 6-7 · averages',data('basin'),'key',t=>t.site+' · '+t.sample,15,t=>{
   const q=data('compare').find(v=>v.table==='A3'&&v.source_key===t.key)
   return title(t.site+' · '+t.sample)+p(esc(t.unit)+' · '+t.n+' inclusions · mol/kg water')+table(ions.slice(0,5).map(k=>[k,t[k]]))+
    (q?p(jump('compare/'+q.key,'Check '+q.key+' · Cl differs')):p('No four-ion match with this label.'))+
    p(jump('basin/9','Siculiana 647')+' '+jump('basin/15','Porto Empedocle 647'))+p(ch()+' · '+csv('basin','Original averages'))
  })
 if(tab==='notice')return show(p('GeMMA · 1,653 entries. The date field can refer to the gazette issue. 122 entries lack a matching site key.'),
  'Notice',data('decrees'),'id24',t=>t.id24+' · '+t.reference+' '+t.number+' · '+(mine(t.oid)?.name||t.code),137,t=>
   title(t.subject||'Unspecified subject')+table([['Bulletin',t.reference+' '+t.number],['Source date',t.date],['Authority',t.authority],['Mine code',t.code]])+
   (t.id24==='137'?p('Realmonte · decree 518 of 18 May 2001 extended the concession for thirty years.'):'')+
   (t.oid?p(ref(t.oid)):warn('Unmatched code. No location assigned.'))+p(layer(24,t.id24,'Notice text')+' · '+csv('decrees','All entries')))
 if(tab==='survey')return show(p('Sardinia · 217 survey features at 15 sites. The same feature has three local row numbers. Its code links the surveys.'),
  'Feature',data('survey'),'key',t=>t.key+' · '+t.work,'MPC26',t=>
   title(t.work19||t.key)+table([['Project',t.project19],['Sheet',t.sheet],['Survey date',t.date],['Rock',t.rocks||t.rock19],['Minerals',t.minerals],['Area · m²',t.area_m2],['Volume · m³',t.volume_m3]])+
   p(ref(t.oid))+warn('These can be waste features. Parent mine commodities do not identify minerals in sampled material.')+
   p([17,18,19].map(i=>layer(i,t['id'+i],'Layer '+i+' · '+t['id'+i])).join(' · ')+' · '+csv('survey','Survey links')))
 if(tab==='record')return show(p('2,966 mapped references · 43 held for review. Dates may describe rights to work a site.'),
  'ISPRA · GeMMA',data('records'),'oid',t=>t.oid+' · '+t.name+' · '+(t.region||t.country)+(t.hold?' · held':''),2042,t=>{
   const type=data('types').find(v=>v.oid===t.oid)
   const h=data('history').find(v=>v.oid===t.oid)
   const menu=(k,f,v,l)=>data(k).filter(q=>q.oid===t.oid).map(x=>jump(f+'/'+x[v],l(x))).join(' ')
   const event=({900:10,2042:8,1166:1,1162:3,1167:3,1172:3})[t.oid]
   return title(t.name+' · '+t.country)+(t.hold?warn(t.hold):p(go('map/'+t.site,'Locate '+t.site)))+
    (event?p(jump('growth/'+event,'Check the evidence')+' '+(t.oid==='2042'?jump('compare','Compare the brines'):'')):'')+
    table([['Source code',t.code],['Inventory municipality',t.municipality],['Boundary test',t.map_unit+' · '+t.unit_id],['Inventory status',t.status],['Period',t.period.replaceAll('-999','?')],['Materials',t.raw],['English key',t.material],['Host',t.host],['Deposit',t.deposit],['Method',t.method],['Same position',t.same_point],['Degree field offset · m',t.degree_error_m],['UTM offset · mm',t.utm_error_mm]])+
    (h?p('Years mentioned in the history · '+esc(h.years||'none indexed')):'')+
    p(menu('decrees','notice','id24',x=>x.reference+' '+x.number+' · '+x.date))+
    p(menu('survey','survey','key',x=>x.key))+
    p(layer(1,t.oid,'Original site')+(h?' · '+layer(13,t.plan_id,'History '+t.plan_id):'')+(type?' · '+layer(23,type.id23,'Deposit flags'):'')+' · '+csv('records','Coordinates')+' · '+csv('review','Review queue'))
  })
}
