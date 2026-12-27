function gravelView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['curves'],d=data.gravel
 const tabs={curves:'Gravel areas',members:'Source rows',positions:'Mine checks',growth:'Growth',takatori:'Takatori tables',fluids:'Gold & gases'}
 const nav=(t,k,l)=>go('gravel/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const map=k=>k&&go('map/'+k,'Map · '+k)
 const sheet=k=>k&&go('naito/catalogue/'+k,'Map evidence · '+k)
 const csv=(k,l)=>link(repo+'Gravel-'+k+'.csv',l)
 const cat='https://nlftp.mlit.go.jp/ksj/gmlold/datalist/gmlold_KsjTmplt-C30.html'
 const area=r=>'G'+r.code+' · '+r.region+' · '+r.decision
 const member=r=>r.feature+' · '+r.curve
 function view(initial,intro,group,label,detail){
  const rows=d[tab]
  $('shBody').innerHTML='<h3>Japan · test the evidence</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search places, samples or codes')+pick('grGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+csv(tab,'Register')+' · '+csv('sources','Sources and hashes')+' · '+link(repo+'Gravel.md','How to verify')+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).filter(v=>typeof v==='string').join(' '))]))
  list(rows,(r,q)=>(!$('grGroup').value||group(r)===$('grGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
     '<p>'+link('#registers/gravel/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 // Two copies of the same angular grid at different scales, north at top.
 function mesh(r){
  const path=(x,scale)=>r.trace.map(([a,b])=>[x+a/45000*scale,146-b/30000*scale].join(',')).join(' ')
  const line=(x,k,c)=>'<polyline points="'+path(x,k)+'" stroke="'+c+'" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
  return '<svg id="grMesh" viewBox="0 0 324 181" role="img" aria-label="Recorded offsets across ten grid widths and reconstructed offsets in one grid cell">'+
    '<defs><pattern id="grGrid" width="14" height="14" x="6" y="6" patternUnits="userSpaceOnUse"><path d="M0 14V0H14" fill="none" stroke="#8498aa" stroke-width=".8"/></pattern></defs>'+
    '<g stroke="#93a5b1"><rect x="6" y="6" width="140" height="140" fill="url(#grGrid)"/><rect x="6" y="132" width="14" height="14" fill="#6cdac3" fill-opacity=".25"/>'+
    '<rect x="178" y="6" width="140" height="140" fill="#6cdac3" fill-opacity=".08"/></g>'+
    line(6,140,'#ffb870')+line(178,140,'#60dac1')+
    '<g font-size="11" text-anchor="middle" fill="currentColor"><text x="76" y="164">Published · 10 × 10</text><text x="248" y="164">Model · 1 cell</text></g></svg>'+
    '<p>Tokyo grid '+esc(r.mesh)+' begins at lower left. The shaded cell expands on the right after dividing both offsets by ten. Axes show fractions of a cell.</p>'
 }
 if(tab==='curves')return view('G1','MLIT · C30 gravel register, 1984 with changes through 1989. A grid reconstruction places 1,187 of 1,349 references in the listed prefecture. Locations remain provisional. Registration alone cannot establish production.',r=>r.decision,area,r=>
   title(area(r))+note(r.site?'Provisional reference only. Verify against the original prefectural plan before using this location.':'Off map · '+r.decision)+
   (r.ares&&r.model_a&&(+r.model_a<r.ares/2||+r.model_a>2*r.ares)?note('Area warning · model differs by more than a factor of two.'):'')+
   mesh(r)+grid([['Source curve',r.curve],['Area number',r.number],['Tokyo text','L '+r.l_line+' · S '+r.s_line],['Vertices',r.vertices],
    ['Published JGD2000',r.original_lon+', '+r.original_lat],['Prefecture check',r.before],['N03 original',r.original_hit],
    ['Model lon, lat',r.lon+', '+r.lat],['Shift',(+r.shift_m/1000).toFixed(2)+' km'],['Prefecture check',r.after],['N03 model',r.candidate_hit],
    ['Recorded area',r.ares?r.ares+' a':'999999 · unknown'],['Published outline',r.original_a&&r.original_a+' a'],['Model outline',r.model_a&&r.model_a+' a']])+
   '<p>1 are = 100 m². N03 uses 2025 boundaries. An unmatched coordinate may be in water.</p>'+
   join(map(r.site),...r.feature.split(' | ').map(s=>nav('members',s.replace('fi_','F'),s)),csv('vertices','Inspect offsets'),link(cat,'MLIT register')))
 if(tab==='members')return view('F1','All 1,473 source features retain their own date fields. Several can point to one curve. No operating year inferred.',r=>r.issue,member,r=>
   title(member(r))+note(r.issue)+grid([['SHP FID',r.fid],['Original line',r.ds_line],['DS record',r.record],['Date field',r.raw_date],['Converted date',r.date||'Unknown'],['Prefecture',r.pref],['Area number',r.number]])+
   join(nav('curves','G'+r.code,'Check geometry'),link(cat,'MLIT register')))
 if(tab==='positions')return view('ASI-979','USGS 2007 · Japan. Six of 29 mine positions conflict with the named locality. A district match alone does not confirm the working.',r=>r.decision,r=>r.id+' · '+r.name,r=>
   title(r.name)+note(r.decision+(r.note?' · '+r.note:''))+
   grid([['Operator',r.company],['Commodity',r.material],['Source locality',r.where],['Published',r.lon+', '+r.lat],['DMS',r.dms],['Precision code',r.precision],['N03 · 2025',r.hit],['Limestone directory',r.directory&&'Row '+r.directory+' · '+r.name_jp],['Distance to comparison',r.separation_m&&r.separation_m+' m']])+
   join(r.decision!=='Withheld'&&map(r.id),sheet(r.comparison),r.directory&&link('https://www.limestone.gr.jp/introduction/member/','Directory'),
    r.id==='ASI-995'&&go('namur/jreadings/NH6','Nishiyama-higashi · quartz inclusions'),r.id==='ASI-979'&&go('naito/facilities/JPN0173','Todaka history')))
 const local=r=>join(map(r.site),r.site&&sheet('J'+r.site.slice(4)),r.locality==='Bukuka'&&go('fjord/archive/P17','Pit 18 evidence'),
   r.locality==='Bukuka'&&go('namur/archive/B305670','Look for the 1956 plans'),r.locality==='Bukuka'&&csv('copies','Compare both PDFs'))
 const uk='Pit 18 remains unresolved. The two copies share all 13 pages of normalized text. These are repeat checks of one study.'
 if(tab==='growth')return view('T1','Compare paragenesis, physical crosscuts and associations. Each source has a different scope.',r=>r.locality,r=>r.locality+' · '+(r.early||r.scope),r=>{
   const tak=r.locality==='Takatori',other=d.growth.filter(x=>x.locality===r.locality&&x!==r)
   return title(r.scope+' · '+r.kind)+grid([['Earlier',r.early],['Later',r.late]])+note(r.note)+
    join(...other.map(x=>nav(tab,x.id,x.early)))+local(r)+
    (tak?join(...['M7','M5','M3','M15'].map((m,i)=>nav('takatori',m+'-1-13','Stage '+(i+1)+' · W'))):
     join(...d.fluids.filter(v=>v.locality===r.locality).map(x=>nav('fluids',x.id,x.id+' · '+x.measure))))
 })
 if(tab==='takatori')return view('M7-1-13','No. 7 vein · quartz crush leaches can include grain boundaries. Table 1 measures metal per mass of quartz. Unknown fluid mass prevents conversion to broth concentration.',r=>r.kind,r=>r.sample+' · '+r.measure+' · '+r.value,r=>{
   const cells=d.takatori.filter(x=>x.sample===r.sample)
   return title('Stage '+r.stage+' · '+r.sample+' · '+r.measure)+note(r.value+' '+r.units+' · '+r.status)+
    grid([['Method',r.method],['Material',r.host],['Type',r.kind],['Table cell',r.locator]])+
    (r.stage==='1'?note('The authors flag possible wolframite contamination. Their pair of anomalous ratios on p. 314 cannot be traced to a single Table 1 row.'):'')+
    title('Other cells in this sample')+join(...cells.filter(x=>x!==r).map(x=>nav(tab,x.id,x.measure+' '+x.value+' '+x.units)))+
    '<p>Dashes stay missing. Initial Sr ratios use a 68.7 Ma correction. Recovery is mass used for isotope work.</p>'+
    join(nav('growth','T'+Math.min(+r.stage,3),'Vein sequence'))+local(r)
 })
 return view('H1','Read measurements in context. The Hishikari abstract flags uncertain adularia results. Bukuka gas lists give identities without proportions.',r=>r.locality,r=>r.id+' · '+r.stage+' · '+r.measure,r=>
   title(r.locality+' · '+r.scope)+note(r.measure+' · '+r.value+' '+(r.units||''))+
   grid([['Stage',r.stage],['Host',r.host],['Material',r.material],['Method',r.method],['Limit',r.qualifier]])+
   (r.locality==='Bukuka'?note(uk):'')+local(r)+
   join(nav('growth',r.id[0],'Growth evidence'),...d.fluids.filter(v=>v.locality===r.locality&&r!==v).map(v=>nav(tab,v.id,v.id+' · '+v.measure))))
}
