function knipanView(focus,{go,repo,pick,caseEvidence}){
 const [tab,arg]=focus?focus.split('/'):['corridor']
 const u=knipanData.urls,cache={}
 function data(k){
  const [fields,values]=knipanData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={"corridor":"Five sites","strips":"Width","leads":"Field leads","growth":"Textures","zones":"Crystal","shifts":"Changes","trace":"Elements","plateaus":"Age","tests":"Coordinates","vectors":"Old map","cases":"All 54","pairs":"Pairs","records":"N50"}
 const jump=(k,l,on=false)=>go('knipan/'+k,l,on)
 const csv=(k,l)=>link(repo+'Knipan-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff',muted='#93aabd'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const km=x=>(+x/1000).toFixed(2)+' km'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="knipanPanel"><h3>Norway · What remains after dissolution?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('knPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="knRead"></div>'+p(link(repo+'Knipan.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('knPick')
  const paint=()=>$('knRead').innerHTML=render(rows[sel.selectedIndex])+p(link('#registers/knipan/'+tab+'/'+sel.value,'Direct link'))
  sel.onchange=paint
  paint()
 }
 const study=()=>p(link('https://doi.org/10.1016/j.lithos.2026.108454','Müller et al. · 2026')+' · '+link(u['mega.pdf'],'Open paper')+' · '+link(u['mmc1.xlsx'],'Workbook ↗'))
 const med=k=>link('https://www.mindat.org/loc-'+k+'.html','MED '+k)
 const lists=t=>table([['Zircon · L01',t.L01],['Monazite-(Ce) · L06',t.L06],['Spessartine · L34',t.L34]])
 const fmt=n=>(+n).toFixed(2)
 const pm=n=>(+n>0?'+':'')+fmt(n)+'‰'
 const article=(k,n)=>link(u['mega.pdf'],'Paper · '+k+' · PDF '+n)
 const tone=(x,y,s,c=mint)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="'+c+'">'+esc(s)+'</text>'
 if(tab==='corridor'){
  show(p('Five pegmatites contain broken rock. At one end quartz filled the gaps. At the other, much of it disappeared. Can a mineral list tell the difference?'),'Exposure',data(tab),'id',t=>t.locality,'5',t=>{
   const guide=data(tab).map((r,i)=>{
    const y=24+i*30,on=r.id===t.id
    return dot(19,y,on?amber:blue,on?6:3)+txt(36,y+4,r.locality,on?amber:'#dcecf5')+txt(208,y+4,['Quartz cement','Similar fill','Similar fill','Similar fill','Etched quartz'][i],on?amber:mint)
   }).join('')
   return svg('Five named exposures from north to south, schematic',180,line(19,24,19,144,muted,1)+guide+txt(14,170,'North to south · spacing schematic',muted))+
    title(t.locality)+(t.id==='5'?p('The specimen preserves epidote boxwork and etched quartz. Quartz remains on the list. Its presence alone misses the loss.'):t.id==='1'?p('A discordant zone in a cavity crystal records a break in growth. The isotope shift survives every single spot omission.'):p('The authors describe cement similar to Landsverk 1. These comparisons do not transfer its measured age or isotope profile.'))+
    (t.code?p(med(t.code)+' · original row '+t.row)+lists(t)+p('Other mapped terms in the L01 comparison · '+esc(t.other.split('|').join(', '))):warn('No separate numbered Haugen match among the 202 lists. The NGU Haugen reference cannot resolve two exposures.'))+
    warn('Name matches are leads. No individual fracture is traced through all five exposures. The three fits reuse the same reporting area.')+
    jump('growth/'+(t.id==='5'?'1':'4'),'Read the texture')+jump('zones/B','Follow the crystal')+jump('strips/1','Test the proposed width')+
    p(article('Figs. 1, 3 and §4.2','2, 4, 11–12')+' · '+csv(tab,'Source rows'))+study()
  })
 }else if(tab==='strips'){
  show(p('The paper describes a corridor up to 250 m wide. How narrow a straight strip could enclose the site references?'),'Location choice',data(tab),'id',t=>t.id+' · '+t.north+' · '+t.south+' · '+t.model,'1',t=>{
   let bars=line(184,8,184,218,muted,1)+txt(17,241,'Width in metres',muted)+txt(167,241,'250',amber)
   data(tab).forEach((r,i)=>{
    const y=14+18*i,c=r.id===t.id?amber:r.model===t.model?mint:blue
    bars+=txt(6,y+4,r.id,c)+line(34,y,34+.60*r.width_m,y,c,r.id===t.id?7:3)+txt(241,y+4,r.width_m+' m',c)
   })
   return svg('Twelve minimum widths with a reference at 250 metres',253,bars)+title(t.model+' · '+t.width_m+' m')+
   table([['Northern anchor',t.north],['Southern anchor',t.south],['Axis',km(t.baseline_m)+' · '+t.az_grid+'° grid'],['Supporting edge',t.edge],['Gap per side',t.shift_per_side_m+' m']])+
   p('The three-name test uses Gudmundsgruve’s catalogue position. The five-site test uses offsets from the printed stars in Fig. 1b. Both allow the strip to move and rotate.')+
   title('Offset from the endpoint line')+table(data('offsets').filter(r=>r.id===t.id).map(r=>[r.site+' · '+r.name,r.across_m+' m']))+
   warn('Star sizes, quarry extent and reference points matter here. A 250 m threshold cannot prove continuity. Printed decimals support replay.')+
   jump('leads/49725','Inspect the intervening workings')+p(csv(tab,'Widths')+' · '+csv('offsets','Offsets')+' · '+article('Fig. 1','2'))
  })
 }else if(tab==='leads'){
  show(p('Hold the strip on the line between the endpoints. Nine of 202 locality lists enter at least one of six 250 m strips. Seven enter all six.'),'Field target',data(tab),'code',t=>t.n+'/6 · '+t.name.split(',')[0],'49725',t=>{
   return title(t.name)+p(med(t.code)+' · row '+t.row)+table([['Inside',t.n+' / 6'],['Across the line',t.low+' to '+t.high+' m']])+lists(t)+
   p('Other mapped terms · '+esc(t.other.split('|').join(', ')))+
   (t.name.includes('Kåbuland')?p('Three Kåbuland points persist. At Amerika, feldspar changed texture. Look for broken clasts with cement cutting across that texture before linking events.')+jump('growth/7','Compare the feldspar'):p('Check a face for fragments, cement, etched contacts and a link to the named quarry.'))+
   warn('An endpoint used to set the line is not an independent discovery. Omission from a list cannot establish absence.')+
   p(csv('axis','All 202 lists')+' · '+csv(tab,'Nine targets'))+jump('cases/L01','Original pattern')
  })
 }else if(tab==='growth'){
  show(p('Follow each observation to its source. The proposed regional event has a different level of support from an individual contact.'),'Passage',data(tab),'id',t=>t.id+' · '+t.locality,'1',t=>
   title(t.locality)+p(esc(t.observation))+title('Interpretation')+p(esc(t.reading))+warn(t.limit)+
   (['7','8','9'].includes(t.id)?title('Green → red · wt%')+table(data('feldspar').map(r=>[r.column,r.green_pct+' → '+r.red_pct+' (+'+r.delta_pp+' pp)']))+p('Kf. and Naf. are calculated. The author judged the oxide differences to be within error.')+p(pdf('bj',35,'Analysis · p. 245')+' · '+csv('feldspar','Four columns')):'')+
   p((t.file==='mega'?article(t.locator,t.pdf):pdf(t.file,t.pdf,t.locator))+' · '+csv(tab,'Observations'))+
   (t.file==='mega'?jump('zones/H','Examine the crystal')+jump('plateaus/21','Check the age'):jump('vectors/32-33','Check the numbered map')))
 }else if(tab==='zones'){
  show(p('Landsverk 1 · crystal 12070801 · SIMS δ¹⁸O in quartz, ‰ VSMOW. The profile rises overall and dips between the outer core and intermediate zone.'),'Quartz zone',data(tab),'zone',t=>t.zone+' · '+t.locality+' · '+t.name,'F',t=>{
   const xs=i=>36+i*67,y=v=>119-6*v,series=data(tab).slice(0,5)
   let g=line(10,119,330,119,muted,1)+txt(6,113,'0',muted)
   series.forEach((r,i)=>{
    const x=xs(i),c=t.zone===r.zone?amber:mint
    if(i)g+=line(xs(i-1),y(series[i-1].mean),x,y(r.mean),blue,2)
    g+=line(x,y(r.low),x,y(r.high),muted,2)+dot(x,y(r.mean),c,5)+tone(x,y(r.high)-9,fmt(r.mean),c)+tone(x,198,['Inner','Outer','Middle','Inner','Outer'][i],c)+tone(x,212,['core','core','zone','rim','rim'][i],c)
   })
   const dots=data('isotopes').filter(r=>r.zone===t.zone)
   return svg('Five quartz zone means with full ranges, in growth order',224,g)+
    title(t.locality+' · '+t.name)+table([['Sample',t.sample],['SM3 column',t.zone],['Row 6 count',t.reported_n],['Mean · row 47',pm(t.mean)+' · n = '+t.kept],['SD · row 48',t.sheet_sd+'‰ · n = '+t.sd_n],['Same cells as mean','SD '+t.sd+'‰'],['All spots',pm(t.all_mean)+' · n = '+t.total],['Omitted from mean',t.omitted]])+
    (t.zone==='F'?warn('F8 and F9 are unmarked. The mean skips them. The standard deviation includes them.'):t.total!==t.kept?warn('The printed count and the formula can differ. Italics mark exclusions.'):t.locality==='Steli'?warn('Steli’s printed northing conflicts with the guide. Its wall and core are different samples.'):p('The chart always shows the five Landsverk zones. Whiskers span all readings.'))+
    '<details><summary>Read '+dots.length+' spots · cell, shade, use</summary>'+table(dots.map(r=>[r.cell+' · '+(r.shade||'—'),r.permil+'‰ · '+(r.used==='1'?'used':r.italic==='1'?'italic, omitted':'SD only')]))+'</details>'+
    jump('shifts/'+({B:'B-J',D:'D-F',F:'D-F',H:'H-J',J:'H-J',L:'N-L',N:'N-L',P:'R-P',R:'R-P'}[t.zone]),'Test the change')+
    p(csv('isotopes','203 spots')+' · '+csv('zones','Formula ranges')+' · '+article('Figs. 8–9','9'))+study()
  })
 }else if(tab==='shifts'){
  show(p('Recalculate the difference in quartz zone means. Then drop one spot at a time from either side.'),'Comparison',data(tab),'id',t=>t.locality+' · '+t.id,'B-J',t=>
   title(t.start+' → '+t.end)+table([['Formula means',pm(t.kept)],['Drop one',pm(t.kept_min)+' to '+pm(t.kept_max)],['All spots',pm(t.all)],['Drop one',pm(t.all_min)+' to '+pm(t.all_max)],['Exclude italics',pm(t.nonitalic)],['Drop one',pm(t.nonitalic_min)+' to '+pm(t.nonitalic_max)]])+
   p(t.id==='H-J'?'The authors associate this transition with a discordant dissolution zone. The means summarize zones, not paired analyses of either side of a seam.':t.locality==='Landsverk 1'?'One cavity crystal records several stages. The dip survives all three inclusion rules.':'The two samples represent different parts of a pegmatite. Their difference does not measure a single crystal’s history.')+
   warn('Sensitivity ranges describe this sample. They are not confidence intervals or measurements of dissolved salt.')+
   t.id.split('-').map(k=>jump('zones/'+k,'Column '+k)).join('')+p(csv('shifts','Recalculated differences'))+study())
 }else if(tab==='trace'){
  const spots=Array.from(new Map(data(tab).map(t=>[t.sample,t])).values())
  show(p('Laser analyses of solids · 32 quartz spots and nine fluorite spots. Detection limits and numbers below them remain visible.'),'LA-ICP-MS spot',spots,'sample',t=>t.axis+' · '+t.sample,'26060911-A',t=>{
   const s=data('sites').find(r=>r.sample===t.sample.split('-')[0]),r=data('ree').find(r=>r.spot===t.sample)
   return title(t.axis+' · '+t.sample)+p('SM1 row '+s.row+' · '+esc(s.description))+
    (r?p('ΣREE '+fmt(r.sum_ppm)+' ppm · '+r.cell+' · '+esc(r.formula)+' · Y excluded'):p('Every SM2 titanium entry is below the reported limit.'))+
    title(t.sheet+' · '+t.unit+' · value / limit')+table(data(tab).filter(a=>a.sample===t.sample).map(a=>[a.cell+' · '+a.element,a.value+' / '+a.lod+(a.flag==='numeric below LOD'?' ⚠':'')]))+
    warn('⚠ marks a number below its column or row limit. No substitution for censored values. A common sample number does not align laser spots with SIMS spots.')+
    p(csv(tab,'637 cells')+' · '+csv('ree','REE sums')+' · '+csv('sites','Samples'))+study()
  })
 }else if(tab==='plateaus'){
  show(p('Landsverk 1 · ⁴⁰Ar/³⁹Ar · cavity K-feldspar 25051701. The paper selects steps 11–21. Extend the end to check sensitivity.'),'Heating interval',data(tab),'end',t=>'11–'+t.end+' · '+t.interpretation,'21',t=>{
   let x=10,g=''
   const y=a=>144-(a-230)*3
   data('heating').forEach(a=>{
    const w=3+2.35*a.release_pct,c=+a.step>=11&&+a.step<=+t.end?mint:muted
    g+=line(x,y(a.age),x+w-1,y(a.age),c,4)
    x+=w
   })
   return svg('Apparent ages by heating step. Selected interval highlighted',184,line(9,y(t.weighted_ma),331,y(t.weighted_ma),blue,1)+g+txt(10,20,'Apparent age · Ma',muted)+txt(10,171,'1',muted)+tone(160,171,'Heating steps',muted)+txt(305,171,'27',muted))+
   table([['Interval','11–'+t.end],['Released ³⁹Ar',t.released+'%'],['Weighted age',t.weighted_ma+' Ma'],['Internal SE',t.internal_se+' Ma'],['MSWD',t.mswd],['Max adjacent z',t.max_adjacent_z]])+
   warn('The central age agrees at 246.1 Ma. The text gives MSWD 0.772. Inverse variance from SM5 column R gives 0.195 for steps 11–21. The weighting difference remains unresolved.')+
   p('Bar widths include a minimum for visibility. Alternate ends are sensitivity tests. The age belongs to this feldspar sample.')+
   '<details><summary>Read 27 steps · SM5 Q / R</summary>'+table(data('heating').map(a=>[a.step+' · row '+a.row,a.age+' ± '+a.sigma+' Ma']))+'</details>'+
   p(csv('heating','Step replay')+' · '+csv(tab,'Weights')+' · '+article('§3.5 and Fig. 12','9, 12'))+study()
  })
 }else if(tab==='tests'){
  show(p('SM1 gives Steli a northing 10,008 m beyond the guide. Subtract 10 km as a diagnostic only. Both original points remain intact.'),'Reference',data(tab),'id',t=>t.id+' · '+t.locality+' · '+t.basis+' → '+t.target,'5',t=>
   title(t.locality+' · '+t.grid_m+' m')+table([['Basis',t.basis],['UTM 32',t.east+' / '+t.north],['Reference',t.target],['UTM 32',t.ref_x+' / '+t.ref_y],['Closest of 202',t.nearest_name],['Distance',t.near_m+' m']])+
   (t.locality==='Knipan'?p('P1024 is within 151 m of both Knipan references. Ljosland 11 is closer. No pit identity assigned.')+jump('records/KNO-P1172081','Read N50 P1024'):t.locality==='Steli'?warn('Two lists use the name Steli. Obtain the field record for NGU samples 76228 and 76230 before moving either sample.')+jump('tests/'+(+t.id<9?'9':'5'),'Compare the other northing'):p('A separate control on the workbook and guide positions. A sample location may differ from the excursion stop.'))+
   p((t.locality==='Knipan'?csv('iv','Municipal features'):pdf('peg',({Steli:58,'Landsverk 1':87,'Solås':67}[t.locality]),'2017 guide'))+' · '+csv(tab,'Coordinate tests')+' · '+csv('sites','SM1 rows'))+study())
 }else if(tab==='vectors'){
  show(p('Compare five directions in the field text, the printed map and the catalogue. A ring on the historical map spans about 135 m.'),'Working numbers',data(tab),'id',t=>t.district+' · '+t.id,'32-33',t=>{
   const scale=94/Math.max(t.field_m,t.med_m,t.map_m)
   let g=line(10,111,205,111,muted,1)+line(108,11,108,211,muted,1)+dot(108,111,muted)+txt(119,17,'N',muted)
   ;[[t.field_m,t.approx_deg,'Text',mint],[t.map_m,t.map_grid_deg,'Map',amber],[t.med_m,t.med_true_deg,'MED',blue]].forEach(([m,a,l,c],i)=>{
    const x=108+scale*m*Math.sin(a*Math.PI/180),y=111-scale*m*Math.cos(a*Math.PI/180)
    g+=line(108,111,x,y,c)+dot(x,y,c,4)+txt(217,50+i*48,l,c)+txt(217,67+i*48,m+' m',c)
   })
   return svg('Approximate directions from the first numbered working to the second',222,g)+
    table(data('marks').filter(r=>[t.from_code,t.to_code].includes(r.code)).map(r=>['No. '+r.no+' · MED '+r.code,'Map residual '+r.residual_m+' m']))+
    warn('Ring positions are approximate. Page up and true north differ. The fit excludes this district and all four pair endpoints on each side. No coordinates were repaired.')+
    p(pdf('bj',+t.page-210,'p. '+t.page)+' · '+pdf('bj',102,'Printed map')+' · '+csv('marks','20 readings')+' · '+csv(tab,'Vectors'))+jump('growth/'+({'32-33':12,'11-12':9,'66-67':13,'29-30':10,'10-11':9}[t.id]),'Read the evidence')
  })
 }else if(tab==='cases'){
  show(p('11 of 54 candidates approach Norwegian map points. A distant result says little outside this inventory.'),'Pattern',data(tab),'candidate',t=>t.candidate+' · '+t.mineral+' · '+caseEvidence(t.candidate).place,'L06',t=>{
   const c=caseEvidence(t.candidate),pair=data('pairs').find(r=>r.candidate===t.candidate)
   return title(c.place+' · '+t.mineral)+p('<a href="#mineral-layers/overprint/'+t.candidate+'">Open '+t.candidate+' in Mineral Layers ↗</a>')+
    table([['Pattern',c.shape+' · '+c.n+' / '+c.total],['Positions tested',t.positions],['Point within 5 km',t.km5],['Feature within 250 m',t.geometry250],['Inside a pit',t.inside],['Nearest point',km(t.metres)],['Original pairs',c.original]])+
    p(esc(c.reading))+title('Next field test')+p(esc(c.ask))+
    (pair?jump('pairs/'+pair.row,'Compare pairs'):'')+(+t.km5?jump('records/'+t.nearest.split('|')[0],'Inspect closest N50 point'):'')+
    p(csv('cases','All cases')+' · '+csv('positions','1,896 positions'))
  })
 }else if(tab==='pairs'){
  show(p('Of 159 worldwide comparisons, 73 have N50 coverage within 5 km on both sides. None of those shares one feature within 250 m. This test uses the pit shape or entrance.'),'Comparison',data(tab),'row',t=>t.row+' · '+t.candidate+' · '+t.trial,'28',t=>
   title('Listed · '+t.listed)+p(t.y_site?jump('records/'+t.y_site,t.y_site+' · '+t.y_m+' m'):'No N50 feature within 5 km')+
   title('Unlisted · '+t.unlisted)+p(t.n_site?jump('records/'+t.n_site,t.n_site+' · '+t.n_m+' m'):'No N50 feature within 5 km')+
   warn('Unlisted means the report omitted the mineral. A trial pit or small quarry may also be missing from N50.')+
   jump('cases/'+t.candidate,'Read the pattern')+go('ngu/pairs/'+t.row,'NGU survey comparison')+p(csv('pairs','All comparisons')))
 }else if(tab==='records'){
  const all=data(tab),current=all.find(r=>r.site===arg)||all.find(r=>r.site==='KNO-P1172081')
  const mun=[...new Map(all.map(r=>[r.code,r])).values()].sort((a,b)=>a.municipality.localeCompare(b.municipality))
  const choice=pick('knArea','Municipality',mun.map(r=>[r.code,r.municipality+' · '+r.code]),current.code)
  show(p('Kartverket · N50 · CC BY 4.0. 364 visible mine entrances and 4,140 open pit areas. Several features can describe one operation.')+'<div class="irSelect">'+choice+'</div>',
    'Map feature',all.filter(r=>r.code===current.code),'site',t=>t.site+' · '+t.type,current.site,t=>{
    const near=data('neighbours').filter(r=>r.site===t.site),iv=data('iv').find(r=>r.site===t.site),pit=t.type==='Steinbrudd'
    return title(t.municipality+' · '+t.type)+globe(t.site)+p(pit?'Interior point of an open pit or quarry. The class includes sand, gravel and crushed stone.':'Reference near a visible mine entrance. Small prospects and pits are excluded from this class.')+
    table([['Feature ID',t.fid],['E / N · zone 33',fmt(t.east)+' / '+fmt(t.north)],['Area',pit?fmt(t.area_m2)+' m²':'Point'],['Capture',t.captured.startsWith('1000')?'':t.captured],['Update',t.updated.startsWith('1000')?'':t.updated]])+
    (t.map!=='NO'?warn('The coarse country outline '+(t.map?'places this in Sweden.':'has no match.')+' The Norwegian municipality contains the reference point.'):'')+
    (iv?p('Municipal '+iv.local+' · maximum sampled shape difference '+iv.hausdorff_m+' m after projection. This checks two exports of the same map.')+p(csv('iv','Eight features')):'')+
    (t.site==='KNO-P1172081'?jump('tests/13','Which Knipan working?'):'')+
    title('NGU within 250 m · '+near.length)+near.map(r=>go('ngu/record/'+r.ngu,r.ngu+' · '+(r.inside==='1'?'inside':r.grid_m+' m'))).join('')+
    warn('No name, commodity or operating status assigned from a neighbour. Map dates do not date mining.')+
    p(pdf('n23',pit?139:160,'Class definition')+' · '+csv('records','All features')+' · '+csv('members','Archive')+' · '+csv('neighbours','NGU links'))
   })
   $('knArea').onchange=()=>knipanView('records/'+mun.find(r=>r.code===$('knArea').value).site,{go,repo,pick,caseEvidence})
 }
}
