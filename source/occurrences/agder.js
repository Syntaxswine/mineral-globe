function agderView(focus,{go,repo,pick,caseEvidence}){
 const [tab,arg]=focus?focus.split('/'):['plans']
 const u=agderData.urls,cache={}
 function data(k){
  const [fields,values]=agderData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={plans:'Quarry plans',fit:'Offsets',strips:'Corridor',growth:'Events',bars:'Temperatures',series:'Chemistry',cases:'All 54',pairs:'Pairs',north:'Svalbard',records:'Heritage'}
 const jump=(k,l,on=false)=>go('agder/'+k,l,on)
 const csv=(k,l)=>link(repo+'Agder-'+k+'.csv',l)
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
  $('shBody').innerHTML='<section id="agderPanel"><h3>Norway · Inside the same quarry?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('agPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="agRead"></div>'+p(link(repo+'Agder.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('agPick')
  const paint=()=>$('agRead').innerHTML=render(rows[sel.selectedIndex])+p(link('#registers/agder/'+tab+'/'+sel.value,'Direct link'))
  sel.onchange=paint
  paint()
 }
 const unique=(k,f)=>Array.from(new Map(data(k).map(r=>[r[f],r])).values())
 const site=id=>data('records').find(r=>r.site===id)
 const see=id=>jump('records/'+id,site(id).name||id)
 const fitKey=t=>t.test.replaceAll(' ','-').replace('–','-')
 const fitList=()=>unique('fit','test').map(t=>({...t,key:fitKey(t)}))
 const plan=k=>jump('plans/'+k,'Open plan')
 const notes={
  '226649-1':'Three catalogue positions fall inside the southern outline. No. 4 is only 0.662 m from its edge. Bjørlykke described separate cuts. Garnet in 3 was found on the dump. Garnet at 4 was largely altered, with no species or replacement product established.',
  '243757-0':'The official name points to Amerika, Kåbuland 1. Two NGU feldspar references fall inside, both without reported activity. Tunnelen is the closer catalogue point. No catalogue position here is inside.',
  '243808-0':'Both Storsynken positions fall inside. N50 reference P1024 is far outside. The heritage note mentions thortveitite and xenotime. It gives no timing for dissolution.',
  '243807-0':'The name connects the thortveitite discovery to Ljosland 4. Its catalogue position still falls outside. Keep Knipan 2 separate.',
  '243323-0':'Steli at Tveit 3 is a close spatial match. The 1931 Steli account and quartz labelled Steli near Dalane need their own evidence before assignment.',
  '243725-0':'Høyland and Frikstad 33 are near one feature. Neither falls inside. The name supports testing Frikstad 12 first.',
  '243762-0':'The record names Birkeland 4. The nearest of the five marks is 5. The documented younger dykes are at 2 and 3. Keep the event tied to those cuts.'
 }
 const event={'226649-1':2,'243757-0':7,'243762-0':9,'243323-0':16}
 function outline(key,points){
  const ring=data('rings').filter(t=>t.item===key)
  const near=points.filter(t=>+t.margin_m>=-35)
  const coords=ring.concat(near),xs=coords.map(t=>+t.east),ys=coords.map(t=>+t.north)
  const a=Math.min(...xs),b=Math.max(...xs),c=Math.min(...ys),d=Math.max(...ys)
  const z=Math.min(270/(b-a),194/(d-c)),x=t=>170+(+t.east-(a+b)/2)*z,y=t=>123-(+t.north-(c+d)/2)*z
  const length=[100,50,25,10,5,2,1].find(v=>v*z<=93)||1
  const marks=near.map(t=>{
   const col=t.code.startsWith('N')?amber:blue
   const left=t.code==='189638'||t.code==='299592'
   const label=txt(x(t)+(left?-15:7),y(t)-5,points.indexOf(t)+1,col)
   return dot(x(t),y(t),col,4)+'<g style="font-weight:600;stroke:#0b2030;stroke-width:3px;paint-order:stroke">'+label+'</g>'
  }).join('')
  return svg('Equal grid scale. North up. Numbered observations within 35 metres of the outline or inside.',262,
   '<polygon points="'+ring.map(t=>x(t)+','+y(t)).join(' ')+'" stroke="'+mint+'" stroke-width="1.6" fill="#17474d"/>'+
   marks+txt(16,24,'N ↑')+line(20,242,20+z*length,242,mint,3)+txt(28+z*length,246,length+' m',mint)+txt(228,246,'ETRS89 · 32N',muted))
 }
 if(tab==='plans'){
  const a=unique('points','item')
  show(p('An outline can enclose several workings. Select a name to compare the register with catalogue and survey positions.'),'Iveland',a,'item',t=>site('RAK-'+t.item).name,'226649-1',t=>{
   const k=t.item,r=site('RAK-'+k),pts=data('points').filter(v=>v.item===k),test=data('fit').find(v=>v.item===k)
   const marks=pts.map((v,i)=>[(i+1)+' · '+v.code,(v.name.split(',')[0])+' · '+(v.margin_m>0?'+':'')+v.margin_m+' m'])
   return title(r.name)+p(esc(notes[k]||'A second name in the same district. Compare the other three Frøyså outlines before assigning a quarry number.'))+
    outline(k,pts)+p('Blue · MED or N50. Amber · NGU. Markers more than 35 m outside are listed below. Positive distances are inside.')+
    table(marks)+warn('The register gives 500 cm for positional accuracy. Distances show the calculation. Submetre differences may reverse.')+
    (test?jump('fit/'+fitKey(test),'Test the offsets'):'')+(event[k]?jump('growth/'+event[k],'Read field evidence'):'')+
    (k==='226649-1'?jump('pairs/95','Spessartine · pair 95'):'')+(k==='243757-0'?jump('strips/RAK-243757-0','Test the corridor'):'')+
    see(r.site)+p(csv('points','Positions')+' · '+csv('rings','Vertices')+' · '+csv('iv','Two exports'))
  })
 }else if(tab==='fit'){
  show(p('Keep all offsets fixed. How far must the group move to fit inside one feature? Erode or expand the outline by 5 m as a sensitivity test.'),'Fixed pattern',fitList(),'key',t=>t.test,'Field-2-4',t=>{
   const rows=data('fit').filter(r=>r.test===t.test)
   return title(site('RAK-'+t.item).name)+p(t.test==='Field 2–4'?'Start at the catalogue location of 3. Put 2 exactly 20 m west and 4 exactly 100 m north, following the approximate distances on p. 220.':'Move the source positions together without turning or rescaling the group.')+
    table(rows.map(r=>[r.buffer_m+' m edge',r.least_shift_m===''?'No fit':r.least_shift_m+' m shift · '+r.feasible_m2+' m² available']))+
    warn('A possible fit leaves identity open. No source points were moved on the globe.')+plan(t.item)+p(pdf('bj',10,'Survey p. 220')+' · '+csv('fit','Translations'))
  })
 }else if(tab==='strips'){
  show(p('Three northern locations × two southern ones. Six flat-ended strips, each 250 m wide. Three of the 36 Iveland features intersect at least one.'),'Working',unique('strips','site').filter(r=>data('strips').some(v=>r.site===v.site&&+v.pct>0)),'site',r=>site(r.site).name,'RAK-243757-0',r=>{
   const list=data('strips').filter(v=>v.site===r.site)
   return title('Share of the heritage outline')+table(list.map(t=>[t.north+' → '+t.south,(+t.pct).toFixed(1)+'% · '+(t.width_m?t.width_m+' m':'past end')]))+
    p('Metres give the minimum full width on that centreline. A change in width cannot reach past an endpoint.')+
    warn('All six strips enclose Amerika. They share endpoints and are related tests. A fit cannot demonstrate a fracture or date an alteration event.')+
    plan(site(r.site).item)+go('knipan/strips','Original five-site test')+p(csv('strips','All 216 intersections'))
  })
 }else if(tab==='growth'){
  show(p('Cross-cutting, mineral replacement and a shared location answer different questions.'),'Observation',data(tab),'id',t=>t.id+' · '+t.place,'2',t=>{
   const src=t.pdf?link(u[t.source]+'#page='+t.pdf,t.source+' · '+t.locator):see('RAK-'+t.locator.split(' ')[0])
   return title(t.place)+p(esc(t.observation))+table([['Basis',t.basis],['Locator',t.locator]])+warn(t.limit)+p(src+' · '+csv(tab,'Notes'))+
    (+t.id===14?jump('series/Qz1b','Compare CO₂ measurements'):'')+(+t.id<=3?plan('226649-1'):'')+
    (+t.id>=9&&+t.id<=12?plan('243762-0'):'')+(+t.id>=4&&+t.id<=8?plan('243757-0'):'')
  })
 }else if(tab==='bars'){
  const range=t=>t.low_C+' to '+t.high_C+' °C'
  show(p('Götze et al. · Fig. 7. Each bar is a published interval. Select one to inspect the stack from the base up.'),'Temperature bin',data(tab),'id',t=>t.id+' · '+range(t),'7b-22',t=>{
   const group=data(tab).filter(r=>r.panel===t.panel),n=group.reduce((s,r)=>s+ +r.frequency,0)
   const part=data('series').filter(r=>r.bar===t.id),peak=Math.max(...group.map(r=>+r.frequency))
   const last=Math.max(...group.map(r=>+r.id.split('-')[1])),w=284/(last+1)
   const plot=group.map(r=>{
    const x=32+(+r.id.split('-')[1]+.5)*w,y=144-112*r.frequency/peak
    return '<rect x="'+(x-w*.37)+'" width="'+(w*.74)+'" y="'+y+'" height="'+(144-y)+'" fill="'+(r.id===t.id?amber:mint)+'"/>'+(r.id===t.id?txt(x-4,y-9,r.frequency,amber):'')
   }).join('')
   const end=+t.first_tick_C+(last+1)*t.step_C
   return title(t.measurement)+svg(t.measurement+' · selected bar '+range(t),185,plot+line(32,145,316,145,muted,1)+
    txt(21,166,t.first_tick_C+'°')+txt(261,166,+end.toFixed(2)+'°')+txt(114,166,'Panel '+t.panel+' · °C',muted))+
    table([['Interval',range(t)],['Frequency',t.frequency+' of '+n],['Top pixel',t.x+', '+t.top],['Height',t.height_units+' units']])+
    part.map(r=>jump('series/'+r.sample,r.sample+' · '+r.frequency+' · '+r.symbol)).join('')+
    warn('Heights checked against the scan. Sample labels inferred from the legend. Sparse hatching is hard to read. Panel totals cannot be added as independent inclusions.')+
    p(pdf('got',12,'Original figure')+' · '+csv('bars','Scale & counts')+' · '+csv('series','Fill assignments'))
  })
 }else if(tab==='series'){
  show(p('Seven quartz samples. Compare the histogram with separate crush-leach and gas measurements, linked only by sample code.'),'Figure label',unique(tab,'sample'),'sample',t=>t.sample+' · '+t.locality,'Qz1b',t=>{
   const v=data('series').filter(r=>r.sample===t.sample)
   return title(t.locality+' · '+t.host)+table([['Figure key',t.symbol],['Table 5 · Na / Cl',t.Na+' / '+t.Cl+' mol%'],['Table 6 · CO₂',t.CO2==='nd'?'below detection':t.CO2+' mol%'],['Table 6 · CH₄ / N₂+',t.CH4+' / '+t.N2_plus+' mol%']])+
    (t.sample==='Qz1b'?warn('The authors infer trace CO₂ from positive final melting. Bulk CO₂ was below detection. No individual analysis ties these observations together.')+p('Check panel a too. The rising hatch appears three times, including two counts between −30 and −28 °C. Section 3.4.3 reports two first melts at −33 to −30 °C for the brine group. Sample and fluid group may differ. Keep this unresolved.')+jump('growth/14','Read interpretation'):
     t.sample==='Qz4b'?jump('growth/15','Depressed CO₂ melting'):t.sample==='Qz15b'?warn('Namibia · Sparse white lines can resemble the other horizontal fills. Recheck the figure first.'):'')+
    title('Visual assignments · frequency')+v.map(r=>jump('bars/'+r.bar,r.bar+' · '+r.low_C+' to '+r.high_C+' °C × '+r.frequency)).join('')+
    p('a · first ice melt. b · final melting of solids. c · final CO₂ melt. d · homogenization of the carbonic phase.')+
    warn('Do not convert positive final melting to ice salinity. These bulk measurements mix inclusion populations.')+
    p(pdf('got',10,'§3.4')+' · '+pdf('got',12,'Fig. 7 & Table 5')+' · '+pdf('got',14,'Table 6')+' · '+link(repo+'NGU-cells.csv','Individual cells'))
  })
 }else if(tab==='cases'){
  show(p('Seven windows come within 5 km of a heritage marker. Just three have positions inside mapped features. All three use the same Iveland locations.'),'Pattern',data(tab),'candidate',t=>t.candidate+' · '+t.mineral+' · '+caseEvidence(t.candidate).place,'L34',t=>{
   const c=caseEvidence(t.candidate),pairs=data('pairs').filter(r=>r.candidate===t.candidate),hits=pairs.filter(r=>r.shared250)
   return title(c.place+' · '+t.mineral)+p('<a href="#mineral-layers/overprint/'+t.candidate+'">Open '+t.candidate+' in Mineral Layers ↗</a>')+
    table([['Positions',t.positions],['Marker within 5 km',t.km5],['Outline within 250 m',t.geometry250],['Inside',t.inside],['Closest marker',km(t.metres)],['Shared within 250 m',hits.length+' of '+pairs.length]])+
    (+t.inside?warn('These positions repeat across L01, L06 and L34. Count the spatial evidence once.'):p('This register cannot test the geology here.'))+
    (hits.length?hits:pairs.slice(0,1)).map(r=>jump('pairs/'+r.row,'Comparison '+r.row)).join('')+
    (+t.km5?see(t.nearest.split('|')[0]):'')+title('Next test')+p(esc(c.ask))+go('knipan/cases/'+t.candidate,'Check N50')+
    p(csv('cases','Summary')+' · '+csv('positions','1,896 positions'))
  })
 }else if(tab==='pairs'){
  show(p('Only three of 159 pairs share a feature within 250 m. Only row 95 has both points inside one outline. All three comparisons use relaxed matching.'),'Comparison',data(tab),'row',t=>t.row+' · '+t.candidate+' · '+t.trial,'95',t=>
   title('Listed · '+t.listed)+p(t.y_site?see(t.y_site)+' '+t.y_m+' m':'No heritage feature within 5 km')+
   title('Unlisted · '+t.unlisted)+p(t.n_site?see(t.n_site)+' '+t.n_m+' m':'No heritage feature within 5 km')+
   table([['Shared within 250 m',t.shared250.replaceAll('|',' · ')],['Both inside',t.shared_inside]])+
   warn('A missing list entry is inconclusive. Check for surviving cores, reaction rims and evidence of replacement at a known cut.')+
   (t.shared250?plan(site(t.shared250.split('|')[0]).item):'')+go('ngu/pairs/'+t.row,'Survey comparison')+jump('cases/'+t.candidate,t.candidate)+p(csv('pairs','All pairs')))
 }else if(tab==='north'){
  show(p('27 Norwegian Polar Institute reference points and 99 Svalbard heritage features. Ten points fall within 250 m of at least one feature. None lies inside.'),'Polar reference',unique(tab,'polar'),'polar',t=>t.polar+' · '+t.mine,'NPI-93',t=>
   title(t.mine)+globe(t.polar)+p('Source accuracy · '+esc(t.quality))+
   title(+t.within250?'All features within 250 m':'Nearest feature only')+
   data(tab).filter(r=>r.polar===t.polar).map(r=>p(see(r.site)+' '+r.grid_m+' grid m')).join('')+
   warn('A survey point can represent several openings. Neither a short distance nor a similar name identifies an entrance.')+
   p(csv('north','Distances')+' · '+link(repo+'Arctic.csv','Polar records')))
 }else if(tab==='records'){
  show(p('Riksantikvaren · 1,079 references at 794 parent sites. The map uses an interior point. The source link opens the parent record.'),'Heritage item',data(tab),'site',t=>t.municipality+' · '+(t.name||t.label)+' · '+t.item,'RAK-226649-1',t=>{
   const near=data('neighbours').filter(r=>r.site===t.site),n=data('north').find(r=>r.site===t.site&&+r.within250)
   return title(t.name||t.label)+globe(t.site)+p(link(t.source,'Kulturminnesøk · '+t.parent))+
    table([['Item',t.item],['National FID',t.fid],['Class',t.label],['Material',t.material||'Unreported'],['Basis',t.basis],['Selection',t.cue],['Captured',t.captured],['Updated',t.updated],['Feature area',t.area_m2+' m²'],['Accuracy field',t.accuracy?t.accuracy+' cm':''],['Coarse map',t.map||'No polygon']])+
    (t.map!==t.country?warn('Coarse boundary differs. Kept under the source jurisdiction.'):'')+
    (data('points').some(v=>v.item===t.item)?plan(t.item):'')+(n?jump('north/'+n.polar,'Polar comparison'):'')+
    (near.length?title('NGU within 250 m')+near.map(v=>globe(v.ngu)+' '+v.grid_m+' m ').join(''):'')+
    p('Filtered, reprojected and summarized from Riksantikvaren. '+link(u['license.html'],'NLOD 1.0')+' · '+link(u['art.json'],'Class codes'))+
    p(csv('records','Full screen')+' · '+csv('neighbours','NGU distances'))
  })
 }
}
