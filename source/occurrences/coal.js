// The submitter's mine name groups samples. Lab IDs, workings and fluids have separate identities.
const coalView=(()=>{
 const btn=(key,label)=>'<button class="inlineButton" data-wqc="'+esc(key)+'">'+esc(label)+' ↗</button>'
 const repo=(file,label)=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'+file+'.csv',label)
 const paper=(d,f,p,title)=>link(d.urls['literature/coal/'+f]+'#page='+p,title)
 const caution=d=>'<small>USGS cautions that results are semi-quantitative. The 1996–2006 laboratory review found problems with standards and drift corrections. '+paper(d,'of2010-1196.pdf',4,'Methods and limits · PDF 4–5')+'</small>'
 const clean=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
 const shown=a=>esc(a.filter(x=>x&&x!=='n.d.').join(' · '))
 const unpack=d=>d.index||(d.index=new Map(d.values.map(row=>{
   const a=Object.fromEntries(d.keys.map((k,i)=>[k,row[i]]))
   return [a.key,a]
 })))
 function detail(d,a,expanded=false){
  const pair=unpack(d).get(a.paired)
  const delta=pair&&Math.max(Math.abs(+pair.lon-a.lon),Math.abs(+pair.lat-a.lat))>1e-9
  const ions=(n,keys)=>'<p>'+n+'</p><div class="coalValues">'+keys.map(k=>{
    const [key,label]=k.split(':')
    return '<span><small>'+d.fields[key]+' · '+label+'</small>'+esc(a[key])+'</span>'
  }).join('')+'</div>'
  return '<article><strong>'+esc(a.key+' · '+a.field)+'</strong>'+esc(a.mine==='n.d.'?a.country:a.mine+' · '+a.country)+
   '<small>'+shown([a.province,a.district,a.city,a.town,a.basin])+'</small><p>'+shown([a.kind,a.type,a.lithology,a.process])+'</p>'+
   '<small>'+esc(a.lon+' / '+a.lat+' · lon / lat · '+a.accuracy)+'<br>'+esc(a.decision)+'</small>'+
   (a.site?btn('point/'+a.site,'Mine group '+a.site):'')+
   '<details'+(expanded?' open':'')+'><summary>Sample and solid chemistry</summary>'+
   '<small>'+esc(a.sheet+' · row '+a.row)+' · '+link(d.urls[a.file],'Workbook')+'</small>'+
   '<small>'+shown([a.field2,a.operator,a.system,a.series,a.stage,a.formation,a.member,a.rank])+'</small>'+
   (a.depth_m!=='n.d.'?'<small>Depth field · '+esc(a.depth_m)+' m</small>':'')+
   (a.comment&&a.comment!=='n.d.'?'<small>Column Z · '+esc(a.comment)+'</small>':'')+
   '<small>LAB1 · '+esc([a.job,a.lab_id,a.lab_date].join(' / '))+'</small>'+
   ions('Dry whole coal · ppm except Fe (%)',['hg_ppm:Hg','as_ppm:As','sb_ppm:Sb','cu_ppm:Cu','pb_ppm:Pb','zn_ppm:Zn','fe_pct:Fe %'])+
   ions('As received · % by mass',['ash:Ash','sulfur:Total S','sulfate_s:Sulfate S','pyritic_s:Pyritic S','organic_s:Organic S'])+
   '<small>n.d. means no data. Inequalities retain reported limits. Solid assays cannot determine inclusion chemistry.</small>'+
   (pair?'<p>Same field ID, LAB1 job and sample number in the other workbook.</p>'+btn('row/'+pair.key,'Compare '+pair.key)+
     (delta?'<small>Coordinates differ · '+esc(pair.lon+' / '+pair.lat)+'</small>':''):'')+
   '</details>'+btn('row/'+a.key,'Open source row')+'</article>'
 }
 function card(d,x){
  const a=unpack(d).get(x.keys[0])
  return '<div class="atlasAudit"><p class="gold">'+x.keys.length+' submitted rows · '+x.span+' km maximum separation</p>'+
   '<small>Map position from '+esc(a.key)+' · '+esc(a.accuracy)+' accuracy. '+(x.shared>1?x.shared+' groups share this position. ':'')+'No portal or production confirmed.</small>'+
   btn('group/'+a.site,'Inspect samples and chemistry')+' '+btn('donbas','Donbas inclusion tables')+caution(d)+'</div>'
 }
 function fluids(d){
  const items=[]
  for(const key of new Set(d.fluids.map(x=>x.key))){
   const a=d.fluids.filter(x=>x.key===key),r=a[0]
   items.push('<article><strong>'+esc(r.field_context)+(r.field_printed?'':' ?')+' · '+r.host+'</strong>'+
    '<small>'+r.phase+' · '+paper(d,'kharkiv.pdf',r.pdf_page,'Table '+r.table+' · row '+r.row)+' · '+(r.field_printed?'Field printed':'Field cell blank. Previous label shown for context.')+'</small>'+
    '<div class="coalValues">'+a.map(v=>'<span title="Column '+v.column+'"><small>'+v.component+'</small>'+esc(v.printed||'—')+'</span>').join('')+'</div></article>')
  }
  return '<h3>Mykytivka and Sloviansk · inclusions</h3><p>Four coal samples from the Nikitovka mercury workings give two reported positions 108.3 km apart. All four are held. The ore-field studies below have no sample key in common with the coal.</p>'+
   btn('samples/Nikitovka','Four byproduct samples')+' '+repo('Donbas-cells','All 58 cells')+
   '<h3>What was inside the crystals?</h3><p>Ishchenko (2018) cites Zatsykha (1989). Solution values are labelled % without a common denominator. Gas units are printed in only some cells. Dashes mark blanks. No conversion to salinity, recipe or paired liquid and gas measurements.</p>'+
   '<p>The author interprets the starting solution as rich in sodium, chloride, bicarbonate and CO₂. The two Mykytivka quartz rows each sum to 100 for the cations alone. They cannot be read as a single list of whole-solution mass fractions.</p>'+
   items.join('')+
   '<h3>Independent temperature constraint</h3><p>Shcherban reports maximum quartz crystallization temperatures of 250–270 °C over roughly 1 km at Nikitovka. This is a thermobarometric interpretation. Individual homogenization readings are unavailable here.</p>'+
   paper(d,'shcherban.pdf',2,'1985 · pp. 370–371')+
   '<h3>Five proposed phases · Nikitovka</h3><p>Yushko (1949), Fig. 69. The caption gives this sequence. Only a text transcription was available. Minerals on one line have no internal order here. The inclusion hosts cannot be assigned to these stages.</p>'+
   '<ol>'+d.growth.map(g=>'<li>'+esc(g.assemblage)+'</li>').join('')+'</ol>'+link(d.growth[0].url,'Figure caption')+' · '+repo('Donbas-growth','Stage notes')
 }
 function open(data,route,jump,back){
  const d=data.coal,index=unpack(d),[mode,id]=route.split('/'),row=index.get(id)
  const tabs={samples:'All samples',held:'Withheld',pairs:'Linked rows',archive:'Soviet archive',donbas:'Donbas fluids',ice:'Polar samples'}
  const header='<div id="coalPanel" class="atlasAudit mineDirectory"><div class="mineActions">'+btn('back','Mines')+
   Object.entries(tabs).map(([k,t])=>'<button class="inlineButton" data-wqc="'+k+'" aria-pressed="'+(mode===k)+'">'+t+'</button>').join('')+'</div>'
  let body='',rows=null
  if(mode==='donbas')body=fluids(d)
  else if(mode==='archive')body='<h3>180 coal-quality locations</h3><p>The 2001 USGS and Russian compilation reports the Pulkovo 1942 datum and one-degree resolution. The detailed mine sketches lack a geographic reference. No point here establishes a mine identity.</p>'+
   '<p>Look for general.dbf on the original disc. Its coalkey should connect the mine-name field to the geographic data. The public copies checked here did not supply that table.</p>'+
   repo('Coal-archive','180 source keys')+' · '+link(d.urls['literature/coal/coal_pt.htm'],'Metadata')+' · '+link(d.urls['literature/coal/appx_b.htm'],'Field definitions')+
   '<h3>A separate record · Kuznetsk</h3><p>The later world inventory includes twelve Russian field IDs, each listed in two workbooks. Three positions differ between editions. They remain visible side by side in the sample records.</p>'+btn('samples/Krasnogorsk','Compare Krasnogorsk')+' '+btn('samples/Russia','All Russian records')
  else if(mode==='ice')body='<h3>Two mines, one sample position</h3><p>All 28 Svalbard rows share 16.97° E, 77.88° N. Compare the Norwegian Polar Institute mine references. The samples stay off the map.</p>'+
   [d.svalbard[0],d.svalbard[1]].map(r=>'<article>'+btn('point/'+r.reference,r.name)+'<p>'+r.offset_km+' km from the submitted position</p>'+link(r.url,r.credit)+'</article>').join('')+
   btn('samples/Norway','28 sample rows')+' · '+repo('Coal-Svalbard','Distance checks')+
   '<h3>Antarctica · Prince Charles Mountains</h3><p>All 15 samples came from outcrops. The worksheet gives no mine name.</p>'+btn('samples/Antarctica','Inspect outcrops')
  else if(mode==='row'&&row){
   body='<h3>'+esc(row.key)+' · '+esc(row.sheet)+'</h3>'+link('https://syntaxswine.github.io/mineral-globe/#coal/'+row.key,'Link to this row')+caution(d)+detail(d,row,true)
   if(row.paired)body+='<h3>Matching identifiers</h3>'+detail(d,index.get(row.paired),true)
   if(row.mine==='Nikitovka')body+=btn('donbas','Regional inclusion evidence')
  }else{
   rows=[...index.values()].filter(a=>mode==='held'?!a.site:mode==='group'?a.site===id:mode==='pairs'?a.paired:true)
   body='<h3>'+esc(mode==='group'?id+' · '+(rows[0]?.mine||''):mode==='pairs'?'155 cross-workbook pairs':mode==='held'?'Rows without a marker':'World Coal Quality Inventory')+'</h3>'+
    '<p>2,017 rows · 539 mapped sample groups. Names can repeat across sources. The sample point can be far from a mine entrance.</p>'+
    (mode==='pairs'?'<p>Match on country, field ID, laboratory job and sample number. These are two records for a sample, not independent replicates.</p>':'')+
    caution(d)+repo('Coal-samples','Decisions and row fingerprints')+
    '<div class="mineActions"><input type="search" id="coalQuery" aria-label="Search coal samples" placeholder="Mine, country, field ID or lab number"><output id="coalCount"></output></div><div id="coalRows"></div><button id="coalMore" class="inlineButton">More rows</button>'
  }
  display('Coal · sample register',header+body+'</div>')
  $('coalPanel').onclick=e=>{
   const target=e.target.closest('[data-wqc]')?.dataset.wqc
   if(!target)return
   if(target==='back')return back()
   if(target.startsWith('point/'))return jump(target.slice(6))
   open(data,target,jump,back)
  }
  if(rows){
   const q=$('coalQuery')
   q.value=mode==='samples'&&id?id:''
   let limit=12
   const draw=()=>{
    const tokens=clean(q.value.trim()).split(/\s+/)
    const hits=rows.filter(a=>{
     const text=clean([a.key,a.site,a.field,a.field2,a.mine,a.kind,a.country,a.basin,a.city,a.town,a.province,a.district,a.lab_id,a.job,a.decision,a.operator,a.lithology].join(' '))
     return tokens.every(t=>text.includes(t))
    })
    $('coalCount').textContent=fmt(hits.length)+' rows'
    $('coalRows').innerHTML=hits.slice(0,limit).map(a=>detail(d,a)).join('')
    $('coalMore').hidden=limit>=hits.length
   }
   q.oninput=()=>{limit=12;draw()}
   $('coalMore').onclick=()=>{limit+=20;draw()}
   draw()
  }
 }
 return {open,card}
})()
