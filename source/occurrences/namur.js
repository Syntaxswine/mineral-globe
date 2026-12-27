function namurView(data,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['quarries'],d=data.namur
 const tabs={quarries:'Iceland · quarries',holes:'Field tests',reports:'Rock study',spectra:'Hoffell · chemistry',thermal:'Heating & salinity',populations:'Fluid groups',growth:'Iceland · growth',archive:'Bukuka · plans',jreadings:'Japan · quartz',jgrowth:'Japan · growth',jchain:'Japan · model'}
 const nav=(t,k,l)=>go('namur/'+t+(k?'/'+k:''),l||k||tabs[t],!k&&tab===t)
 const join=(...v)=>'<nav style="display:flex;flex-wrap:wrap;gap:5px 12px">'+v.filter(Boolean).join(' ')+'</nav>'
 const note=s=>s?'<p class="gold">'+esc(s)+'</p>':''
 const title=s=>'<h4>'+esc(s)+'</h4>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const map=k=>k&&go('map/'+k,'Map · '+k)
 const csv=(k,l)=>link(repo+'Namur-'+k+'.csv',l)
 const ice='https://www.vegagerdin.is/vegagerdin/gagnasafn/vefthjonustur/namur'
 const credit=link(ice,'Vegagerðin · Námuskrá')+' · 27 Dec 2026 · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Selected and translated. Boundary checks · '+link('https://www.natt.is/en/resources/geospatial-data/base-map-data','Náttúrufræðistofnun · IS 50V')
 const workbook=link('https://ars.els-cdn.com/content/image/1-s2.0-S0375650526000428-mmc2.xlsx','Workbook')+' · '+link('https://doi.org/10.1016/j.geothermics.2026.103637','Pilicita et al. 2026')
 function view(initial,intro,group,label,detail){
  const rows=d[tab],jp=tab.startsWith('j')
  $('shBody').innerHTML='<h3>Field and laboratory records</h3>'+join(...Object.keys(tabs).map(t=>nav(t)))+
    '<p>'+intro+'</p><div id="shFilters">'+query('Search a name, ID or sample')+pick('naGroup','Filter',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+(jp?link(repo+'Nishiyama-'+tab.slice(1)+'.csv','Register')+' · '+link(repo+'Nishiyama.md','Sources and methods'):
    csv(tab,'Register')+' · '+csv('sources','Sources and hashes')+' · '+link(repo+'Namur.md','How to verify'))+'</p>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).filter(v=>typeof v==='string').join(' '))]))
  list(rows,(r,q)=>(!$('naGroup').value||group(r)===$('naGroup').value)&&index.get(r).includes(q),label,
   r=>detail(r)+(r.source?'<p>'+link(r.source,r.locator||'Source')+'</p>':'')+
     '<p>'+link('#registers/namur/'+tab+'/'+r.id,'Link to this record')+'</p>',rows.find(r=>r.id===(id||initial)))
 }
 const name=r=>r.id+' · '+(r.name||r.municipal||'Unnamed')
 if(tab==='quarries')return view('Q18956','2,948 mapped · 736 held. Road cuts and potential sites stay in the register. '+credit,r=>r.decision,name,r=>{
  const tests=d.holes.filter(v=>v.parent===r.id),paper=d.reports.find(v=>v.parent===r.id)
  return title(name(r))+note((r.site?'Mapped':'Off map · '+r.decision)+' · '+r.status)+
   join(map(r.site),paper&&nav('reports',paper.id,'Check the sampling locality'))+
   grid([['Register',r.STADARFLOKKUN+' · '+r.GERD],['Material',r.material||'Unspecified'],['Sediment',[r.SETMYNDUN,r.SETGERD].filter(Boolean).join(' · ')],
    ['Rock',[r.BERGMYNDUN,r.BERGGERD].filter(Boolean).join(' · ')],['Extraction',r.EFNISTAKA],['Restoration',r.FRAGANGUR],
    ['Registered',r.DAGSSKRAD?.slice(0,10)],['Updated',r.DAGSBREYTT?.slice(0,10)],['Municipality',r.municipal||'Outside both checks'],
    ['ISN93 · m',r.easting+' E · '+r.northing+' N'],['WGS84',r.lat+', '+r.lon],['Transform residual',r.residual_mm+' mm'],
    ['FASTNR',r.FASTNR],['Old number',r.legacy],['WFS row',r.geojson],['ArcGIS',r.arc+' · OBJECTID '+r.oid]])+
    note(r.oid!==r.FASTNR?'OBJECTID differs from the permanent number. Field tests use IDNAMA.':'')+
    (tests.length?title(tests.length+' field tests')+'<details><summary>Open by date and survey number</summary>'+join(...tests.map(t=>nav('holes',t.id,t.date+' · '+t.id)))+'</details>':'<p>No linked field tests in this snapshot.</p>')
 })
 if(tab==='holes')return view('H5942','These are survey observations. None count as separate mines. '+credit,r=>r.review,r=>r.id+' · '+r.survey+' · '+r.IDNAMA,r=>
   title(r.id+' · '+r.survey)+note(r.review+' · '+r.decision)+
   grid([['Date · UTC',r.date],['Local number',r.HOLANR],['Parent IDNAMA',r.IDNAMA],['ISN93 · m',r.PNT_X+' E · '+r.PNT_Y+' N'],
    ['Offset · m',r.offset_m],['Coordinate code',r.TEGUND_HNITS],['Source',r.arc+' · OBJECTID '+r.OBJECTID]])+
    note(r.review==='Repeated 200000 pair'?'611 identical pairs. Possible placeholder. Distance suppressed.':'')+
    (r.parent?nav('quarries',r.parent,'Inspect parent '+r.parent):note('Parent missing. No reassignment by distance.')))
 if(tab==='reports')return view('R18956','Six register numbers in a breakwater stone study. '+credit,r=>r.name,r=>r.name,r=>
  title(r.name)+grid([['Register name',r.register],['Reference',r.locator]])+note(r.note)+nav('quarries',r.parent,'Quarry '+r.parent))
 if(tab==='archive')return view('B305670','Bukuka · finding aids only. No plan or specimen ledger retrieved. The pit 18 link to Buk-4 remains unresolved.',r=>r.year||'Undated',r=>r.accession+' · '+(r.year||'—')+' · '+r.author,r=>
  title(r.title)+note(r.note)+grid([['Accession',r.accession],['Year',r.year],['Author',r.author],['Subject',r.subject],['Material',r.commodity],['Location',r.location]])+
  join(['B305670','B122104'].includes(r.id)&&nav('archive',r.id==='B305670'?'B122104':'B305670','Compare the other accession'),
    go('belgium/archive/B9','Check inventory 7858'),go('fjord/archive/P11','1956 · pit 18'),go('gravel/fluids/B13-1','2019 · Buk-4'),link(r.catalogue,'Catalogue target · unconfirmed')))
 function compare(r){
  if(!['A171','A172','A173'].includes(r.id))return ''
  const next=d.spectra.find(q=>q.id==='A'+(Number(r.row)+1))
  if(r.id==='A173')return note('This row reproduces from its own reduction. The previous row has the same published profile. Do not count it twice.')+nav('spectra','A172','Check row 172')
  const same=r.values.filter((v,i)=>Math.abs(Number(v[1])-Number(next.values[i][2])*Number(next.factor))<1e-6).length
  return title('Check the next row')+note(same+' of 39 channels match row '+next.row+' after normalization, including non-detections. The sample codes differ. Possible copying error. No reassignment.')+
   join(nav('spectra',next.id,'Inspect '+next.code+' · row '+next.row),r.id==='A172'&&nav('spectra','A171','Check row 171'))
 }
 const fmt=x=>x==null||x===''?'—':Number.isFinite(+x)?String(+Number(x).toPrecision(5)):x
 if(tab==='spectra')return view('A171','Hoffell · quartz · LA-ICP-MS. 169 fluid rows and 11 solid-only rows. Melt inclusions excluded. '+workbook,
  r=>r.mismatches!=='0'?'Review normalization':r.kind,r=>r.id+' · '+r.kind+' · '+r.code,r=>{
   const errors=r.mismatches!=='0'
   return title(r.code+' · '+r.kind)+note(r.scope==='Solid only'?'Solid-only entry. Exclude from fluid comparisons.':'')+
    grid([['Table S6',r.filename+' · row '+r.row],['Published ppm',r.positive+' of 39 channels'],['Factor · AS'+r.row,fmt(r.factor)],
      ['1σ row · cont 2',r.sigma_row||'No unique match'],['Limit row · cont 3',r.limit_row||'No unique match']])+
    note(errors?r.mismatches+' channels disagree. Hold the row. Check the normalized value against the reduction × factor.':'Positive cells reproduce at the published factor.')+compare(r)+
    '<p>Values in ppm. A dash in S6 and zero in the reduction indicate non-detection. Uncertainty and limits refer to the reduction. Expand a channel for the source cells.</p>'+
    r.values.map(([cell,value,raw,issue,sd,lod],i)=>{
     const signal=d.channels[i],c=cell.replace(/\d+$/,'')
     return '<details'+(issue?' open':'')+'><summary>'+signal+' · '+fmt(value)+(issue?' · '+issue:'')+'</summary>'+
      grid([['S6 · '+cell,value||'Below detection'],['Cont 1 · '+cell,raw],['Reduction × factor',+raw?fmt(+raw*Number(r.factor)):'—'],
       ['Cont 2 · '+(r.sigma_row?c+r.sigma_row:'no match'),sd||'—'],['Cont 3 · '+(r.limit_row?c+r.limit_row:'no match'),lod||'—']])+'</details>'
    }).join('')+'<p>'+csv('cells','7,020 channel checks')+'</p>'+join(nav('spectra','A5','Reproduced example'),nav('spectra','A171','Disagreement'),nav('thermal','T5-6','Raman quality rule'))
 })
 if(tab==='thermal')return view('T5-6','Hoffell · quartz. The three tables overlap. Matching a grain or code alone cannot identify a single inclusion. '+workbook,
  r=>r.sheet,r=>r.id+' · '+r.kind+' · '+r.depth,r=>
   title(r.sheet+' · row '+r.row)+note(r.review)+grid([['Depth',r.depth],['Sample',r.sample],['Grain',r.grain],['FI',r.fi],['Code',r.code],['Class',r.kind],
    ['Th · °C',r.Th_C],['FIA',r.fia],['Remarks',r.observation],['Quality',r.quality],['I3425/I3260',r.ratio&&fmt(r.ratio)],['Raman · N',r.raman&&fmt(r.raman)],
    ['Freezing · O',r.freezing],['wt% NaCl eq',r.salinity_wt_pct_NaCl_eq&&fmt(r.salinity_wt_pct_NaCl_eq)],['Basis',r.basis]])+
    (r.sheet==='Table. S5'?note('Prefer freezing where available. Omit low-quality Raman below 1.02. Negative values remain visible for verification only.'):'')+
    join(nav('thermal','T3-258','Compare 323 °C'),nav('thermal','T4-37','Compare 328 °C'),nav('thermal','T5-6','Raman and freezing')))
 if(tab==='populations')return view('D4','Abstracts · population summaries. Compare salt equivalents only within the same basis.',r=>r.setting,r=>r.group+' · '+r.kind,r=>
   title(r.setting+' · '+r.group)+grid([['Population',r.kind],['Host',r.host],['Th · °C',r.Th_C],['Reported',r.value+' '+r.units],['Method',r.method]])+note(r.note))
 if(tab==='growth')return view('G5','Keep well textures separate from the granite inclusion sequence.',r=>r.setting,r=>r.sample+' · '+r.relation,r=>
   title(r.sample)+grid([[r.later?'Earlier':'Together',r.earlier],['Later',r.later],['Evidence',r.relation]])+note(r.note))
 const jp=go('gravel/positions/ASI-995','Why ASI-995 is off the map')
 function chart(r){
  const x=t=>42+(t-170)*1.7,y=s=>158-s*36
  const marks=d.jreadings.map(q=>{
   const a=x(+q.homogenization_C),b=y(+q.salinity_wt_pct_NaCl_eq),color=q.population==='I'?'#7acde5':'#ffca71'
   return '<a href="#registers/namur/jreadings/'+q.id+'"><title>'+q.id+' · '+q.homogenization_C+' °C · '+q.salinity_wt_pct_NaCl_eq+'%</title>'+
    '<circle cx="'+a+'" cy="'+b+'" r="'+(q.id===r.id?7:4)+'" fill="'+color+'" stroke="'+(q.id===r.id?'white':'#203247')+'" stroke-width="1.5"/></a>'
  }).join('')
  return '<svg id="naChart" role="img" aria-label="Eight quartz inclusions by homogenization temperature and salinity. Cooler zone IIa has a wider salinity range." viewBox="0 0 323 197">'+
   '<g fill="#c9dbea" font-size="11"><text x="9" y="13">wt% NaCl eq</text><text x="108" y="192">Homogenization · °C</text>'+
   [0,1,2,3].map(v=>'<text x="18" y="'+(y(v)+3)+'">'+v+'</text><path stroke="#597385" opacity=".6" d="M35 '+y(v)+'H312"/>').join('')+
   [180,220,260,300,320].map(v=>'<text text-anchor="middle" x="'+x(v)+'" y="175">'+v+'</text>').join('')+
   '<text x="162" y="23" fill="#ffca71">● IIa</text><text x="244" y="23" fill="#7acde5">● I</text></g>'+marks+'</svg>'
 }
 const japan='Nishiyama-higashi · Japan. Samples have no surveyed map position.'
 if(tab==='jreadings')return view('NH6',japan,r=>r.population,r=>r.id+' · '+r.population+' · '+r.homogenization_C+' °C',r=>
   title('Quartz · zone '+r.population)+chart(r)+grid([['Setting',r.setting],['Th',r.homogenization_C+' ± '+r.Th_error_C+' °C'],
   ['wt% NaCl eq',r.salinity_wt_pct_NaCl_eq+' ± '+r.salinity_error_wt_pct],['Method',r.method]])+
   note('IIa mean · 1.37 from the three pairs, 1.1 in the paper. Two zone I points nearly coincide.')+
   join(nav('jchain','C2','Check the mean'),nav('jgrowth','J1','Growth sequence'),jp))
 if(tab==='jgrowth')return view('J1',japan,r=>r.scope,r=>r.step+' · '+r.assemblage,r=>
   title(r.assemblage)+grid([['Step',r.step],['Formation · °C',r.formation_C_abstract],['Basis',r.scope]])+note(r.note)+join(nav('jreadings','NH1','Quartz'),jp))
 if(tab==='jchain')return view('C2',japan,r=>r.kind,r=>r.id+' · '+r.quantity,r=>
   title(r.quantity)+grid([['Value',r.value+' '+r.units],['Basis',r.kind]])+note(r.note)+join(nav('jreadings','NH6','See the pairs'),jp))
}
