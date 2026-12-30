// Keep the independent position, growth and fluid evidence accessible offline.
function pyreneesCard(id,v){
 const s=pyreneesStudy
 const report='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Pyrenees'
 const jump=(key,title)=>'<button type="button" class="mineAction" data-pyr="'+key+'">'+esc(title)+' ↗</button>'
 const fold=(title,body,key='')=>'<details'+(key?' id="'+key+'"':'')+'><summary>'+esc(title)+'</summary>'+body+'</details>'
 const lead=label=>'<b class="pyrLead">'+esc(label)+'</b>'
 const card=body=>'<section class="pyr" data-study="'+esc(id)+'">'+body+'</section>'
 const asKm=n=>(n/1000).toFixed(2)+' km'
 if(id==='KUK-1')return card(lead('Pit 18 · one archive account')+
  '<p>Two auction listings share all 54 paragraphs. Even the 2020 page cites an October 2024 resource update. Neither identifies the pit sampled for Buk-4.</p>'+
  fold('Compare Buk-4 with the archive',s.buk.map(([row,stage,phase,temp,salt])=>
   '<p><b>Table row '+row+' · '+stage+' · '+phase+'</b><br>Th '+temp+' °C · '+(row==='14'?'salinity unavailable':salt+' wt% NaCl eq.')+'</p>').join('')+
   '<small>Seek reserve inventory 7858 and a numbered plan. Inventory 16329 concerns placers.</small>'+
   link(s.earlier,'2020 listing')+link(s.later,'2024 listing')+link(report+'-evidence.csv','Paragraph fingerprints')))
 const prior=s.salau.find(([key])=>key===id&&key!=='SLA-1')
 if(prior)return card(lead('Salau · position conflict')+
  '<p>This historical point is <em>'+asKm(prior[2])+'</em> from the survey yard. Both USGS accounts cite Société Minière d’Anglade. Their coordinates cannot locate an underground sample.</p>'+
  jump('SLA-1','Compare survey positions'))
 if(!v?.pyr)return ''
 const [x,y,detail,world,early]=v.pyr
 let out=lead(v.source==='SLA'?'Salau · 1230 level':v.source==='CTE'?'Across the border':'Andorra · field inventory')+
  '<p>'+esc(v.locator)+'<br>Grid '+esc(x)+' / '+esc(y)+'</p>'
 if(v.source==='ADR'){
  out+='<small>'+esc(detail)+' · '+(early?'Lambert III':'Lambert III inferred')+'</small>'
  if(!world)out+='<p class="gold">Inside the detailed Andorra boundary. The smaller-scale world map assigns this point to France.</p>'
  if(early)out+=link(early,'Earlier field description')
  if(id==='ADR-2907'){
   const bars=s.galleries.map(([k,n])=>'<div class="pyrBar'+(k==='H'?' drain':'')+'"><span>'+k+'</span><i style="width:'+Number(n)/28*100+'%"></i><span>'+n+'</span></div>').join('')
   out+='<p>Iron accounts span 1842–1846. The survey point is 47 m from the museum marker. The entrance remains uncertain.</p>'+
    fold('Eight galleries · volumes in m³','<p>Seven headings total <b>124.22 m³</b>. The author interprets H as a drain.</p>'+bars+
     '<p>Figure 4 gives H as 2.64 m² × 7 m = 18.48 m³. The prose says 18.43 m³.</p>'+
     '<small>Ore and gangue add to 302.24 t. The printed total is 333.20 t. Excavation estimates cannot establish production.</small>'+
     link(s.fig,'Figure 11 · A–G')+link(s.fig.replace('#page=20','#page=15'),'Figure 4 · H')+link(report+'-galleries.csv','Check volume products'),'pyrGallery')+
    fold('What happened to the iron?', '<p>Iron oxides trace a shear. Turu suggests that pyrite alteration mobilised the iron. Diffraction identifies goethite, quartz and hematite but gives no sequence.</p>'+
     '<p>Five mine-water samples averaged pH 3.66 (SD 0.1). These describe water in the workings long after mineral growth.</p>'+
     link(s.fig.replace('#page=20','#page=8'),'Mine water and textures')+link(s.llorts,'Andorran historical account'))+
    jump('ADR-2908','Compare Sedornet')
  }
  if(id==='ADR-2908'||id==='ADR-2909')out+='<p>Two levels share the printed coordinate. A mineralised fault breccia here contrasts with the contact at Llorts. The missing plans may separate the levels.</p>'+
   jump(id==='ADR-2908'?'ADR-2909':'ADR-2908','Other Sedornet level')+jump('ADR-2907','Llorts galleries')
  if(!world)out+='<p>The table gives Fm. Seo. The field discussion places these workings in Ransol carbonates. The proposed hydrothermal origin needs testing.</p>'+
   link(v.url.split('#')[0]+'#page=34','Compare page 34')
  out+=link(report+'-Andorra.csv','All 52 rows and holds')
 }else if(v.source==='CTE'){
  out+='<p>The field inventory places both quarries in Alt Urgell. This reference falls '+esc(String(detail))+' m outside Andorra and inside les Valls de Valira. The world-scale map puts it in Andorra.</p>'+
   '<small>The account describes pyrite altered to limonite. The exact site of that observation within the pair is unclear.</small>'+
   jump(id==='CTE-1'?'CTE-2':'CTE-1',id==='CTE-1'?'New slate working':'Old slate working')+link(report+'-border.csv','Municipality checks')
 }else{
  const cells=['H₂O','CO₂','CH₄','N₂','H₂S']
  const readings=s.gases.map(([sample,position,values,total,warn])=>fold(
   sample+' · '+position+' · '+(total?'Σ '+total:'partial'),
   '<div class="pyrValues">'+values.map((n,i)=>'<span>'+cells[i]+'</span><b>'+(n??'unreadable')+'</b>').join('')+'</div>'+
   (warn?'<small class="gold">'+esc(warn)+'</small>':'')+
   (values.includes('0.0000')?'<small>Printed zero. Detection limit unknown.</small>':''))).join('')
  out+='<p>The yard locates the mine at surface. The Salau study describes multiple generations of scheelite and sulfides.</p>'+
   fold('What grew first?', '<p>Early scheelite skarn → sulfide breccia → late alteration. In one section, pyrrhotite cements broken coarse scheelite. In another, chalcopyrite and pyrrhotite cement arsenopyrite fragments.</p>'+
    '<small>The contacts order these local events. Neither texture identifies an individual fluid inclusion.</small>'+link(s.growth,'Poitrenaud et al. · figs. 3, 5 and 6'))+
   fold('Six inclusions · inspect chemistry',
    '<p class="gold">Provisional transcript · 25 of 30 cells legible. Check the scan before using these values.</p>'+
    '<p>F1 · type 2 ore · quartz · type II inclusions. Mol % from Raman gas measurements and an optical water estimate.</p>'+
    '<small>Two centre readings reverse the CO₂ and CH₄ balance. The bars show mol % on the same 0–30 scale.</small>'+
    s.gases.filter(a=>a[1]==='centre'&&a[3]).map(([name,,vals])=>'<div class="pyrCompare"><b>'+name+'</b>'+[1,2].map(i=>
     '<div class="pyrBar'+(i===2?' drain':'')+'"><span>'+cells[i]+'</span><i style="width:'+Number(vals[i])/30*100+'%"></i><span>'+vals[i]+'</span></div>').join('')+'</div>').join('')+
    '<p>Row 2 adds to 98.003 mol %. All readings retain the transcribed values. No missing balance was assigned.</p>'+
    readings+link(s.thermal,'Fonteilles et al. · Table 5, p. 1202')+link(s.text,'Text access')+link(report+'-inclusions.csv','Cell readings and warnings'),'pyrFluid')+
   fold('Compare four surface positions', '<p>From the yard to the geosite reference · '+s.salau[1][2]+' m under Lambert II extended. The geosite page also says RGS93.</p>'+
    link(s.dreal,'Geosite MPY1449')+'<p>Two USGS records cite the operator. Their positions disagree with the yard.</p>'+
    s.salau.slice(2).map(([key,name,d])=>jump(key,name+' · '+asKm(d))).join('')+
    link(report+'-positions.csv','All original coordinates'),'pyrSites')
 }
 return card(out+link(report+'.md','Survey notes and sources'))
}
