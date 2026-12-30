// Field observations, map distances and fluid groups have different scopes.
function nguView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['windows']
 const u=nguData.links,cache={}
 function data(k){
  const [fields,values]=nguData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={windows:'54 patterns',pairs:'List pairs',controls:'Field notes',growth:'Growth order',frikstad:'Frikstad',quartz:'Quartz fluids',vanna:'Vanna veins',plot:'Figure check',record:'Survey file',positions:'Two locations'}
 const jump=(k,l,on=false)=>go('ngu/'+k,l,on)
 const csv=(k,l)=>link(repo+'NGU-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('record/'+id,id)
 const ref=t=>p(file(t)+' · '+go('map/'+t,'On globe ↗'))
 const each=(k,fn)=>data(k).map((v,i)=>({...v,id:fn?fn(v):String(i+1)}))
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  // Keep the native selector small on phones, including deep links to held records.
  const filter=tab==='record'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="nguPanel"><h3>Norway · Workings & vein growth</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 17,993 entries<input type="search" id="ngFilter" placeholder="Mine, municipality or object ID"></label><p id="ngHits" aria-live="polite">Showing the selected file and 99 others</p>':'')+
   '<div class="irSelect">'+pick('ngPick',label,options(list),current[key])+'</div><div id="ngRead"></div>'+p('© NGU and Kartverket · NLOD · translated and screened · '+csv('sources','Sources & hashes'))+'</section>'
  const sel=$('ngPick')
  const paint=()=>{$('ngRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/ngu/'+tab+'/'+sel.value,'Direct link'))}
  sel.onchange=paint
  if(filter)$('ngFilter').oninput=e=>{
   const q=e.target.value.trim().toLowerCase()
   const hits=rows.filter(t=>[t.name,t.municipality,t.oid,t.key,t.site].join(' ').toLowerCase().includes(q))
   list=hits.slice(0,100)
   $('ngHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 if(tab==='windows')return show(p('Of 54 assemblage patterns, 11 reach Norwegian workings within 5 km. What happens when two nearly matching lists lead to the same working?'),
  'Pattern',data('windows'),'candidate',t=>t.candidate+' · '+t.mineral+' · '+t.region,'L34',t=>{
   const near=data('background').filter(r=>r.candidate===t.candidate)
   const trial=data('pairs').filter(r=>r.candidate===t.candidate)
   return title(t.region+' · '+t.mineral)+table([['Locality lists',t.members],['Within 100 m',t.within100],['Within 1 km',t.within1000],['Within 5 km',t.within5000],['Existing trials',t.trials],['Both within 1 km',t.both1km],['Same nearest within 1 km',t.shared1km]])+
    (+t.within5000?p('Closest · '+esc(t.name)+' · '+esc(t.nearest_m)+' m '+file(t.ids)):p('Outside this Norwegian screen.'))+
    (t.candidate==='L34'?p(jump('controls/144232','Frøyså · what happened to the garnet?')):'')+
    (t.candidate==='L01'?p(jump('frikstad','Five field entries, twenty lists')):'')+
    (trial.length?p((near.length?near:trial).map(r=>jump('pairs/'+r.row,'Pair '+r.row)).join(' ')):'')+
    p(csv('windows','All patterns')+' · '+csv('nearest','2,851 memberships')+' · '+csv('pairs','159 pairs'))
  })
 if(tab==='pairs')return show(p('33 of 159 trials place both lists within 1 km of a working. Ten share a nearest record. Eight of those lead to pegmatitic feldspar and two to banded gneiss.'),
  'Comparison',data('pairs'),'row',t=>t.row+' · '+t.candidate+' · '+t.trial,'95',t=>{
   const b=data('background').find(v=>v.row===t.row)
   return title(t.candidate+' · '+t.trial+' · '+data('windows').find(w=>w.candidate===t.candidate).mineral)+
    ['listed','unlisted'].map(k=>p(esc(k+' · MED '+t[k]+' · '+t[k+'_m']+' m')+' '+file(t[k+'_ids']))+(b?p(esc(b[k])):'')+(data('controls').some(r=>r.row===t.row&&r.side===k)?p(jump('controls/'+t[k],'Check the field evidence')):'')).join('')+
    (b?table([['Other minerals in both',b.shared],['Only on listed side',b.left],['Only on unlisted side',b.right]]):p('Outside the paired 1 km screen.'))+
    warn('An unlisted mineral can reflect exposure, collecting or identification. Shared proximity cannot date an event.')+p(csv('background','33 comparisons')+' · '+jump('windows/'+t.candidate,'Pattern'))
  })
 if(tab==='controls')return show(p('Compare the nearest mapped working with a named survey lead and the original descriptions of individual excavations.'),
  'Locality list',data('controls'),'code',t=>t.row+' · '+t.name,'144232',t=>{
   const v=data('field').find(r=>r.code===t.code)
   const other=data('controls').find(r=>r.row===t.row&&r.side!==t.side)
   return title(t.name)+p(esc(t.candidate+' · '+t.trial+' · '+t.side+' · MED '+t.code))+
    (v?title(v.field+' · no. '+v.no)+p(esc(v.observation))+warn(v.limit)+p(pdf('bj',v.pdf,'Bjørlykke · p. '+v.page)):'')+
    (t.row==='95'?p('Frøyså 3 and 4 are 64 m apart in the lists. The author describes roughly 100 m north. Test Mn and Fe in surviving cores and rims at quarry 4, then map the alteration against feldspar textures.')+
      table(data('gilder').filter(s=>s.code===t.code).map(s=>['NGU '+s.oid,s.metres+' m']))+
      p(link(u['f40281.html'],'Gilderdalen 2 · child locality'))+
      title('Frøyså 3 · vacuum X-ray spectrograph')+table(data('lines').filter(r=>r.column==='1').map(r=>[r.element+' '+r.line,r.intensity]))+
      warn('Estimated line intensities only. Cp and Dy have possible overlaps. No Frøyså 4 column. A dash is not zero.')+
      p(pdf('bj',38,'Garnet · Table 1')+' · '+csv('lines','X-ray intensities')+' · '+jump('growth/1','Alteration at quarry 4')):'')+
    (t.row==='68'?p('The field account places 5 about 20 m north of 4. The lists place them 58 m apart to the northeast.'):'')+
    table([['Nearest plotted',t.nearest+' · '+t.material],['Distance',t.distance_m+' m'],['Survey check',t.field+' · '+t.field_m+' m'],['Activity',t.status]])+
    p(esc(t.note))+p(file(t.site)+' · '+link(t.source,'NGU '+t.check))+p(jump('controls/'+other.code,'Other side')+' '+jump('pairs/'+t.row,'Compare lists'))+
    p(csv('field','Field notes')+' · '+csv('offsets','Directions')+' · '+csv('controls','Site checks')+' · '+csv('gilder','Gilderdalen'))
  })
 if(tab==='growth')return show(p('Keep the observation separate from the interpretation. Several events can affect one hand specimen.'),
  'Relationship',each('growth'),'id',t=>t.scope+' · '+t.earlier,'1',t=>
   title(t.district+' · '+t.scope)+table([['Earlier',t.earlier],['Later',t.later]])+p(esc(t.texture))+warn(t.limit)+p(pdf(t.file,t.page,t.locator))+
   p((t.file==='paul'?jump('vanna','Vein populations'):t.file==='got'?jump('quartz','Bulk fluids'):jump('controls','Frøyså'))+' · '+csv('growth','13 observations')))
 if(tab==='frikstad')return show(p('Five NGU occurrences and twenty locality lists share the name. The quartz paper gives no quarry number.'),
  'Field entry and list',each('frikstad',r=>r.oid+'-'+r.med),'id',t=>t.oid+' · '+t.name.split(',')[0]+' · '+t.distance_m+' m','8139-32605',t=>
   title(t.name)+table([['Zircon',t.zircon],['MED',t.med],['NGU',t.oid],['Separation',t.distance_m+' m']])+warn('No recorded activity in these five entries. Historical accounts describe multiple pits, cuts and dykes. Neither Qz1 sample can be assigned to this face.')+
   p(link(t.source,'NGU sheet')+' · '+pdf('bj',29,'Historical sites 88–98')+' · '+csv('frikstad','100 distances'))+p(jump('quartz/Qz1a','Quartz')+jump('quartz/Qz1b','Smoky quartz')))
 if(tab==='quartz')return show(p('Götze and colleagues analysed pooled inclusion fluids in 15 Norwegian and three Namibian quartz samples. Multiple generations may contribute.'),
  'Quartz sample',data('ratios'),'sample',t=>t.sample+' · '+t.area,'Qz1a',t=>{
   const q=data('quartz').find(r=>r.sample===t.sample)
   const cells=(a,b)=>table(Object.entries(q).slice(a,b))
   return title(t.sample+' · '+t.host+' · '+t.area+', '+t.country)+table([['K / Na',t.K_Na],['F / Cl',t.F_Cl],['NH₄ / K',t.NH4_K],['Sum of numeric ion entries',t.printed_ions_sum]])+
    (t.area==='Frikstad'?p('F / Cl is 0.626 in Qz1a and 0.181 in Qz1b. No evidence establishes which fluid came first.')+p(jump('frikstad','Check the locality')):'')+
    (t.country==='Namibia'?warn('The prose singles out Qz15a. Table 5 shows NH₄ below K only in Qz15b. Keep both labels.'):'')+
    warn('Ion values as printed. Partial totals are left unscaled. nd means below detection. A dash stays unspecified.')+
    title('Crush leach · capillary ions · mol%')+cells(1,19)+title('Gas chromatography · mol%')+cells(19,23)+title('Gas traces · molar ppm')+cells(23,27)+table([['Water · µmol/g quartz',q.H2O_yield]])+
    p('N2_plus and C2H6_plus are maxima. CO, Ar and O₂ may contribute to the first, acetylene to the second.')+
    p(pdf('got',2,'Localities')+' · '+pdf('got',3,'Methods')+' · '+pdf('got',12,'Table 5')+' · '+pdf('got',14,'Table 6')+' · '+csv('cells','486 cells'))
  })
 if(tab==='vanna')return show(p('Vannareid · 158 inclusions in 14 groups. QS is quartz–sphalerite, QCP quartz–chalcopyrite and CA calcite. The youngest local veins lack measurements here.'),
  'Table 2 row',data('vanna'),'row',t=>t.row+' · '+t.host+' · '+t.vein+' · type '+t.type,'12',t=>{
   const d=data('drill')[0]
   return title(t.host+' · '+t.vein+' · type '+t.type+' · '+t.origin+' · n = '+t.n)+(t.note?warn(t.note):'')+
    p('Range and median ± one standard deviation')+table([['ice','Ice melt °C'],['halite','Halite melt °C'],['Th','Homogenisation °C'],['salt','Salts wt%'],['ratio','NaCl / CaCl₂']].map(([k,l])=>[l,t[k].replace(':',' to ')+' · '+t[k+'_med']]))+
    p('Salts are calculated NaCl + CaCl₂. * marks an assumption. DNF** means no freezing at −130 °C in five minutes. Homogenisation alone does not give the trapping temperature.')+
    p(jump('plot/'+(t.row==='7'?'4':'1'),'Check the symbols')+' '+jump('growth/9','Read the vein order'))+
    p(pdf('paul',21,'Table 2')+' · '+csv('vanna','Groups')+' · '+csv('bounds','51 range tests'))+
    title('Which drill hole?')+p(esc(d.name+' · '+d.parent_m+' m from the prospect. '+d.limit))+
    p(link(d.source,'Drill sheet')+' · '+pdf('paul',8,'Core maps')+' · '+pdf('oj',1,'Earlier VMS hypothesis'))
  })
 if(tab==='plot')return show(p('Compare Figure 15B with Table 2. The symbols show the same inclusions in graphical form. Readings are approximate.'),
  'Symbol',data('plot'),'mark',t=>t.mark+' · '+t.symbol,'1',t=>{
   const r=data('vanna').find(v=>v.row===t.row)
   const salt=t.row==='12',x=salt?'salt_wt_pct':'Th_C',lo=salt?20:0,hi=salt?40:60
   const pos=v=>((v-lo)*100/(hi-lo)).toFixed(2)+'%'
   const [a,b]=r[salt?'salt':'Th'].split(':'),m=r[salt?'salt_med':'Th_med'].split('±')[0]
   const matches=data('plot').filter(v=>v.row===t.row)
   return title('Row '+t.row+' · '+(salt?'Calcite · combined salts wt%':'QS quartz · homogenisation °C'))+
    '<div class="ngBar"><div aria-hidden="true"><span class="ngRange" style="left:'+pos(a)+';right:'+pos(hi-b+lo)+'"></span><b style="left:'+pos(m)+'"></b>'+matches.map(s=>'<em style="left:'+pos(s[x])+'"></em>').join('')+'</div>'+lo+' – '+hi+'</div>'+
    table([['Blue · printed range',a+' to '+b],['Amber · median',m],['White · figure estimates',matches.map(s=>s[x]).join(', ')],['Selected mark',t.salt_wt_pct+' wt% · '+t.Th_C+' °C'],['Pixel centre',t.x+', '+t.y]])+
    warn(r.note)+p(esc(t.locator))+p(pdf('paul',20,'Figure 15B')+' · '+jump('vanna/'+t.row,'Table row')+' · '+csv('plot','Pixels'))
  })
 if(tab==='positions')return show(p('Two object numbers occur twice. The current NGU sheet selects one of each pair. The export positions are preserved separately.'),
  'File position',data('positions'),'key',t=>t.name+' · '+t.key,'M8478-777',t=>
   title(t.name+' · '+(+t.selected?'Selected':'Held'))+table([['Longitude',t.lon],['Latitude',t.lat],['To sheet',t.sheet_m+' m'],['To field note',t.note_m?t.note_m+' m':'—']])+
   p(link(t.sheet,'Current sheet')+' · '+file('NGM-'+t.oid)+' · '+csv('positions','All four points')))
 if(tab==='record')return show(p('11,951 working records, including trials and former pits. 6,042 entries remain off the map. Reported material alone does not prove production.'),
  'Site or held entry',each('records',t=>t.site||t.key),'id',t=>t.name+' · '+t.id,'NGM-40280',t=>{
   const c=t.site&&data('cross').find(r=>r.site===t.site)
   const a=data('coast').find(r=>r.site===t.site)
   return title(t.name+' · '+t.id)+p(esc(t.municipality+' · '+t.material+' · '+t.status))+
    (t.reason?warn(t.reason):p(go('map/'+t.site,'Find on globe ↗')))+
    (a?warn('Global map check · '+a.reason+' '+a.units+'. Kept under the Norwegian source label.'): '')+
    table([['Layer',t.layer],['NGU object',t.oid],['FileGDB / SHP rows',t.gdb_fid+' / '+t.shp_fid],['Exported',t.extracted],['Raw material',t.raw],['Activity code',t.activity],['Latitude',t.latitude],['Longitude',t.longitude],['Format difference',t.residual_mm+' mm']])+
    (c?title('Separate DMF evidence')+table([['Permit IDs',c.permits],['Within 500 m',c.within500],['Same name nearby',c.same_name],['Near and in permit',c.both]])+p('Shared names and proximity remain leads. No automatic merger.'):'')+
    (t.site==='NGM-2715'?warn('Mining is the NGU activity code. The text places production in Sweden and describes minor prospecting in Norway.')+p(go('berg/nasa','Check both accounts')):'')+
    (t.oid==='40280'?p(jump('controls/144232','Compare Frøyså 3 and 4')):'')+
    (['8478','4662'].includes(t.oid)?p(jump('positions/'+t.key,'Compare positions')):'')+
    p((t.key.startsWith('M')?link(u.facts+t.oid,'NGU sheet')+' · '+link(u.mr,'Mineral survey'):link(u.base,'Aggregate survey'))+' · '+csv('records','Source rows')+' · '+csv('cross','DMF checks'))
  })
}
