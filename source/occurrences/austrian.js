// Keep survey references, spatial candidates and timed trails separate.
function irisView(focus,{go,repo,pick}){
 const [tab,arg]=focus?focus.split('/'):['cuts']
 const u=irisData.urls,cache={}
 function data(k){
  const [fields,values]=irisData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={cuts:'Quartz trails',swiss:'Swiss FIAs',ratios:'Na/K',leach:'Schlaining',koralpe:'L16 · Koralpe',record:'Survey',border:'Borders',facilities:'Facilities',periods:'Periods',windows:'54 patterns',archive:'Bukuka'}
 const jump=(k,l,on=false)=>go('iris/'+k,l,on)
 const csv=(k,l)=>link(repo+'Iris-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const file=id=>jump('record/'+id,id)
 const globe=id=>go('map/'+id,'On globe ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  const filter=tab==='record'
  const options=a=>a.map(t=>[t[key],name(t)])
  let list=filter?[current,...rows.filter(t=>t!==current).slice(0,99)]:rows
  $('shBody').innerHTML='<section id="irisPanel"><h3>Austria & Alpine fluids</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   (filter?'<label>Search all 14,845 survey entries<input type="search" id="aiFilter" placeholder="Name, alias, commodity or ID"></label><p id="aiHits" aria-live="polite">Selected record and 99 others</p>':'')+
   '<div class="irSelect">'+pick('aiPick',label,options(list),current[key])+'</div><div id="aiRead"></div>'+p(link(repo+'Iris.md','Evidence guide')+' · '+csv('sources','Source files & hashes'))+'</section>'
  const sel=$('aiPick')
  const paint=()=>{
   $('aiRead').innerHTML=sel.selectedIndex<0?'':render(list[sel.selectedIndex])+p(link('#registers/iris/'+tab+'/'+sel.value,'Direct link'))

  }
  sel.onchange=paint
  if(filter)$('aiFilter').oninput=e=>{
   const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
   const q=norm(e.target.value.trim())
   const hits=rows.filter(t=>norm([t.name,t.source,t.primary,t.secondary,t.minerals,t.key,t.number,t.group].join(' ')).includes(q))
   list=hits.slice(0,100)
   $('aiHits').textContent=hits.length+' matches · showing '+list.length
   sel.replaceChildren(...options(list).map(([v,l])=>new Option(l,v)))
   paint()
  }
  paint()
 }
 const fmt=x=>x===''?'—':Number(Number(x).toPrecision(4)).toString()
 const ids=s=>s.split(/[|;, ]+/).filter(Boolean).map(i=>/^AT[IQ]-/.test(i)?file(i):esc(i)).join(' · ')
 const fio=(s,f)=>jump('swiss/'+s+'-'+f,f)
 const cuts=data('cuts')
 if(tab==='cuts')return show(p('Do later quartz trails lose both Ba and Pb relative to Na? Across 29 ordered comparisons, six fall together, five rise, ten split or tie and eight lack a usable pair. Select two trails in the same chip.'),'Earlier → later',cuts,'row',r=>r.place+' · '+r.sample+' · '+r.earlier+' → '+r.later,'1',r=>{
  const b=data('sensitivity').find(x=>x.row===r.row)
  const plot=['Sr','Ba','Pb'].map((el,i)=>{
   const v=r[el+'1'],w=r[el+'2'],max=Math.max(+v,+w)||1,y=42+i*46
   return txt(6,y+10,el)+[v,w].map((a,j)=>'<rect x="36" y="'+(y+16*j-9)+'" width="'+(a?190*(+a)/max:0)+'" height="9" rx="2" fill="'+[mint,amber][j]+'"/>'+txt(235,y+16*j,fmt(a),[mint,amber][j])).join('')
  }).join('')
  return title(r.test+' · '+r.place+' · chip '+r.chip)+p(fio(r.sample,r.earlier)+' → '+fio(r.sample,r.later)+' · '+esc(r.order))+
   svg('Ratios of assemblage means, early and late. Each row has its own scale.',172,txt(6,17,r.earlier+' earlier',mint)+txt(116,17,r.later+' later',amber)+txt(229,17,'× 1,000 / Na')+plot)+
   p('Each element has its own scale. Ratios of reported means. A dash can indicate a limit or missing result.')+
   (b?p('Both signs survive independent changes smaller than ±'+fmt(b.both_margin*100)+'% in each input mean. This tests sensitivity only.'):warn('Do not substitute zero for a blank or limit.'))+
   (r.sample==='KM-G-71'?p('Two trails cut A8. Compare '+jump('cuts/1','A8 → A9')+' and '+jump('cuts/2','A8 → A10')+'. Their relative ages are open.'):'')+
   p(pdf('eth',r.page1,'Appendix A · PDF '+r.page1)+(r.page1!==r.page2?' · '+pdf('eth',r.page2,'PDF '+r.page2):'')+' · '+csv('cuts','All orders')+' · '+csv('sensitivity','Sensitivity'))
 })
 if(tab==='swiss')return show(p('Quartz fluid inclusion assemblages (FIAs) · 87 selected Swiss means. These comparisons include Gerstenegg material already studied at Grimsel.'),'Assemblage',data('swiss'),'key',r=>r.place+' · '+r.key,'KM-G-71-A8',r=>
  title(r.sample+' · chip '+r.chip+' · '+r.fia)+p(pdf('eth',r.page,'PDF '+r.page+' · printed '+r.printed)+' · '+csv('cells','Page coordinates'))+
  p(cuts.filter(c=>c.sample===r.sample&&[c.earlier,c.later].includes(r.fia)).map(c=>jump('cuts/'+c.row,c.earlier+' → '+c.later)).join(' · '))+
  warn('ppm · < marks a limit. Dashes include withheld alignments. Across PDF 161–162, 42 tokens after Ag remain unassigned.')+p(csv('held','Review ambiguous cells'))+table(Object.entries(r).slice(7)))
 const L=data('leach'),wl=r=>r.sample+' · '+r.host
 if(tab==='ratios')return show(p('Schlaining · 23 of 24 molar ratios agree within rounding. Test the exception in sample 16066.'),'Bulk leach',L.filter(t=>t.Na),'row',wl,'12',r=>{
  const sym=data('symbols').find(x=>x.row===r.row)
  return title(wl(r))+p('Reported → recalculated · bounds allow half a unit in the final input digit.')+table(data('ratios').filter(x=>x.row===r.row).map(x=>[x.ratio.replace('_','/'),x.reported+' → '+fmt(x.calculated)+' ('+fmt(x.low)+'–'+fmt(x.high)+')'+(x.roundable==='1'?'':' · mismatch')]))+
   p('Nearest same-host symbol around Na/K '+fmt(sym.Na_K)+', Cl/Br '+fmt(sym.Cl_Br)+'. Fig. 7b has no sample labels. The plot cannot validate the input concentrations.')+
   (r.row==='12'?warn('Na 3,678 and K 295 ppb give 21.20. The graph follows 30.5. Neither source field has been changed.'):'')+
   p(jump('leach/'+r.row,'Input fields')+' · '+pdf('sb',4,'Table 1')+' · '+pdf('sb',9,'Fig. 7b')+' · '+csv('ratios','Replay')+' · '+csv('symbols','Pixels'))
 })
 if(tab==='leach')return show(p('Schlaining · 17 host rows, eight crush-leach solutions. The authors describe secondary trails in stibnite and quartz crusts over stibnite. A bulk sample may mix generations.'),'Sample and host',L,'row',wl,'12',r=>
  title(wl(r))+p('δ¹⁸O and δ²H in ‰ VSMOW. ⁴He in 10⁻⁸ cm³ STP/g. ³He/⁴He in Rₐ. Salts in ppb of leach solution. Dashes preserve blanks.')+
  table(Object.entries(r).slice(3,15))+(r.Na?p(jump('ratios/'+r.row,'Check molar ratios')):'')+
  p(pdf('sb',4,'Table 1')+' · '+pdf('sb',5,'Methods')+' · '+pdf('sb',7,'Growth textures')+' · '+pdf('sb',8,'Fig. 4d'))+
  p('District context only · '+file('ATI-1824')+' · '+file('ATI-2435')))
 if(tab==='koralpe')return show(p('Zoisite · 8 of 15 localities are within 100 m of a mapped survey entry. A small separation cannot identify a specimen or date a mineral.'),'L16 locality',data('koralpe'),'code',r=>r.code+' · '+r.name,'247509',r=>
  title(r.name)+p('Zoisite '+esc(r.evidence)+' · nearest mapped record '+ids(r.ids)+' · '+esc(r.distance_m)+' m')+table([['Within 25 / 100 / 500 m',[r.within25,r.within100,r.within500].join(' / ')],['Within 1 / 5 km',r.within1000+' / '+r.within5000]])+
  (r.text?p(link(r.url,r.working)+' · '+esc(r.text))+warn(r.note):warn('No specimen tie in this comparison. An unlisted mineral may still be present.'))+
  p(go('matra/koralpe/'+r.code,'Earlier Koralpe review')+' · '+link('#mineral-layers/overprint/L16','Open L16')+' · '+csv('koralpe','All 15')))
 if(tab==='windows')return show(p('Across 54 patterns only L16 intersects this Austrian survey within 5 km. Distances elsewhere reflect the geographic limits of this inventory.'),'Pattern',data('windows'),'candidate',r=>r.candidate+' · '+r.region,'L16',r=>
  title(r.mineral+' · '+r.region)+table([['Members',r.members],['Within 100 m',r.within100],['Within 1 km',r.within1000],['Within 5 km',r.within5000]])+
  p((r.candidate==='L16'?jump('koralpe','Localities')+' · ':'')+link('#mineral-layers/overprint/'+r.candidate,'Open pattern')+' · '+csv('nearest','All distances')+' · '+csv('pairs','Comparison pairs')))
 const outside=r=>r.inside==='0'
 const border=r=>table([['World layer',r.world],[outside(r)?'Nearest in Austria':'Cadastral unit',r.kg+' · '+r.cadastre],['Municipality',r.municipality+' · '+r.province],['Cadastral edge',r.edge_m+' m']])+
  (outside(r)?warn('Outside Austrian cadastral coverage. Austria identifies the survey. Original location retained.')+(r.key==='ATI-1817'?'':p(pdf('border',9,'Hallein field · Art. 14')+' · '+pdf('salt',49,'Salt history')+' · field context only')):'')
 if(tab==='record')return show(p('GeoSphere Austria · 11,939 mapped records and 2,906 held for review. Deposits and quarry references remain distinct even where the survey connects them.'),'Survey entry',data('records'),'key',r=>r.key+' · '+r.name,'ATQ-2774',r=>{
  const b=data('boundaries').find(x=>x.key===r.key)
  const ext=data('extraction').filter(x=>x.key===r.key||r.key==='ATQ-'+x.id)
  return title(r.name)+p(r.site?globe(r.key)+' · '+esc(r.basis):'Held · '+esc(r.held))+
   table([['Register',r.key+' · '+r.number],['Source wording',r.raw],['Principal',r.primary],['Other',r.secondary],['As recorded',r.original],['Dates',r.dates],['Period',r.activity],['Adits',r.adits],['Shafts',r.shafts],['Dumps',r.dumps],['Formation',r.formation],['Host',r.host],['Minerals',r.minerals],['Map name',r.map_name],['District',r.group],['Lat / lon',r.latitude+' / '+r.longitude],['File · row',r.file+' · '+r.ordinal]].filter(x=>x[1]))+
   ext.map(x=>p('ABBAU_ID · '+file(x.key)+' → '+(x.gap_m?file('ATQ-'+x.id)+' · '+esc(x.gap_m)+' m':esc(x.id)+' · target missing'))).join('')+
   data('facilities').filter(x=>x.site===r.key).map(x=>p(jump('facilities/'+x.entry,x.facility+' · '+x.commodity))).join('')+
   (b?border(b):'')+p((r.url?link(r.url,'Survey references')+' · ':'')+csv('records','All entries')+' · '+csv('activity','Period layers'))
 })
 if(tab==='border')return show(p('The cadastral polygons include 95 points assigned elsewhere by the world map. Seven different points fall outside. No coordinates moved.'),'Map comparison',data('boundaries').filter(r=>r.world!=='AT'||outside(r)),'key',r=>r.key+' · '+r.municipality,'ATI-7513',r=>title(r.key)+border(r)+p(file(r.key)+' · '+globe(r.key)+' · '+csv('boundaries','All checks')))
 if(tab==='periods')return show(p('Eleven disagreements between the period layers and the deposit details. Blank or missing evidence stays open.'),'Activity check',data('disagreements').map((x,i)=>({...x,k:String(i+1)})),'k',r=>r.name+' · '+r.era,'1',r=>title(r.name)+table([['IRIS',r.id],['Era',r.era],['Period layer',r.activity==='1'?'present':'absent'],['Detail',r.detail]])+p((data('records').some(x=>x.key==='ATI-'+r.id)?file('ATI-'+r.id)+' · ':'')+csv('disagreements','Differences')))
 if(tab==='facilities')return show(p('USGS yearbook · 28 of 42 Austrian IDs linked at operation scale, including one earlier link. Commodity entries can repeat an operation.'),'Entry',data('facilities'),'entry',r=>r.facility+' · '+r.name+' · '+r.commodity,'FAC_AUT0061_01',r=>title(r.name)+table([['Location',r.place],['Operator',r.operator],['Material',r.commodity],['Note',r.note]])+warn(r.review)+
  p((r.site?ids(r.site)+' · '+globe(r.site):'No assigned operation')+' · '+link(r.url,'USGS row '+r.row))+
  (r.facility==='AUT0061'?p(pdf('hand',190,'Austrian handbook')+' · '+file('ATI-137')):r.facility==='AUT0083'?p(pdf('tern',17,'Quarry and tunnel')):'')+p(csv('facilities','All reviews')))
 if(tab==='archive')return show(p('Bukuka · the two public inventory queries returned no item descriptions. No link between pit 18 and the 2019 samples has been established.'),'Inventory',data('archive'),'inventory',r=>r.fond+' · '+r.inventory,'1',r=>title(r.scope)+table([['Years',r.years],['Items shown',r.items_shown],['Rows',r.rows_after_header]])+p(link(r.index,'Archive')+' · '+link(r.counter,'Count')+' · '+csv('archive','Access log'))+warn('An empty public list leaves the contents unknown.'))
}
