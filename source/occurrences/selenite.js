// Compare the crossed arms of the pinned game. Geological claims stay separate.
function showSelenite(site,back=null,seed=42,tab='split'){
 const {groups,links,revision}=seleniteData
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const src=(k,t)=>link(links[k],t)
 const n=(x,d=5)=>x.toFixed(d)
 const loss=(a,b)=>n(100*(1-b/a),2)+'%'
 const last=r=>r.finalSelenite[0][2]
 const buttons=(key,options,selected)=>options.map(([v,t])=>'<button data-se-'+key+'="'+v+'" aria-pressed="'+(v===selected)+'">'+t+'</button>').join('')
 const table=(head,rows,cls='')=>'<div class="scroll"><table class="'+cls+'"><thead><tr>'+head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+esc(String(x))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 display('Selenite · Naica and Sicily','<div id="netView"><div id="grView"><div id="seView">'+
  '<div class="netActions"><button id="seBack" class="inlineButton">← Salinity audit</button><button class="inlineButton" id="seMed">Three-site regression test →</button><button id="seTsumeb" class="inlineButton">Tsumeb · step 70 →</button></div>'+
  '<div id="seSites" class="stepRail grTabs"></div><div id="seSeeds" class="stepRail"></div><div id="seResult"></div><div class="stepRail" id="seTabs"></div><div id="seBody"></div>'+
  '<div class="netActions">'+link(repo+'Selenite-handoff.md','Game handoff')+link(repo+'Vugg-Selenite.json','Replay records')+link(repo+'source/occurrences/selenite.cjs','Checks')+link(repo+'source/occurrences/tsumeb.cjs','Shared probe')+'</div></div></div></div>')
 $('seBack').onclick=()=>back?back():showSalinity(site)
 $('seMed').onclick=()=>showMediation(site,seed,()=>showSelenite(site,back,seed,tab))
 $('seTsumeb').onclick=()=>showTsumeb(()=>showSelenite(site,back,seed,tab),seed)
 function paint(){
  const {rows}=groups.find(g=>g.id===site&&g.seed===seed)
  const [a,b]=rows,naica=site==='naica_geothermal',body=$('seBody')
  const pair=(label,get,d=5)=>[label,n(get(a),d),n(get(b),d)]
  const heads=['At step '+a.stop,a.field+'‰',b.field+'‰']
  const chart=(name,x,y)=>'<section><small>'+name+' · '+loss(x,y)+' less</small><div class="seBars">'+[x,y].map((v,i)=>'<div><span style="width:'+100*v/x+'%"></span><b>'+rows[i].field+'‰</b><strong>'+n(v,3)+' μm</strong></div>').join('')+'</div></section>'
  $('seSites').innerHTML=buttons('site',[['naica_geothermal','Naica · Mexico'],['sicily_solfifera','Sicily · Italy']],site)
  $('seSeeds').innerHTML=buttons('seed',[42,7,289].map(i=>[i,'Seed '+i]),seed)
  $('seTabs').innerHTML=buttons('tab',[['split','Split test'],['chem','Saturation'],['supply','Material supply'],['field','Geology']],tab)
  $('seResult').innerHTML=chart('First layer · step '+a.stop,a.growth_um,b.growth_um)+chart('Cumulative · step '+a.defaultSteps,last(a),last(b))
  for(const el of $('seSites').children)el.onclick=()=>{site=el.dataset.seSite;paint()}
  for(const el of $('seSeeds').children)el.onclick=()=>{seed=Number(el.dataset.seSeed);paint()}
  for(const el of $('seTabs').children)el.onclick=()=>{tab=el.dataset.seTab;paint()}
  if(tab==='split'){
   const names=['Original','Tenfold','Hold hydration','Hydration only']
   body.innerHTML='<p>Both inputs use parts per thousand (‰). Change the stored salinity and the '+src('saturation','gypsum hydration lookup')+' separately. Growth follows the lookup.</p>'+
   table(['Trial','Stored','Lookup','First μm','Final μm'],rows.map((r,i)=>[names[i],r.field+'‰',r.hydration+'‰',n(r.growth_um,4),n(last(r),3)]),'seCross')+
   '<p>Switching only the lookup reproduced the tenfold trial through all '+a.defaultSteps+' steps. Holding it fixed reproduced the original. Both comparisons matched the recorded temperature, pressure, ionic strength, initiative calls and crystal histories.</p>'+
   '<small>Vugg '+revision.slice(0,8)+' · One selenite crystal · '+a.finalSelenite[0][1]+' zones · final counts by mineral matched. '+(naica?'The phase assessment changed separately. See Saturation.':'The first gypsum pulse is at step 15. The opening fluid is undersaturated.')+'</small>'
  }else if(tab==='chem'){
   body.innerHTML='<p>'+ (naica?'Gypsum is already supersaturated at the first step.':'Gypsum starts below saturation (SI '+n(a.firstEvaluation.SI)+' vs '+n(b.firstEvaluation.SI)+'). The '+src('sicilyDissolution','dissolution pulse')+' opens growth at step 15.')+
    ' The '+src('growth','growth law')+' uses the excess of σ over 1. Water activity enters σ squared.</p>'+
    table(heads,[pair('Water activity',r=>r.aw.value,4),pair('Gypsum SI',r=>r.system.SI),pair('Saturation σ',r=>r.system.omega),pair('Initiative',r=>r.initiative.final),pair('Phase boundary °C',r=>r.system.boundary_C,3),['Phase assessment',a.system.phase,b.system.phase]])+
    '<p>'+(naica?'At 56 °C the 40‰ field places the fluid inside the ±2.5 °C '+src('phase','phase uncertainty band')+'. The nominal phase stays gypsum. Crossing σ = 1.3 also costs one '+src('edge','initiative point')+'. Neither change caps the first layer.':'At 30 °C both assessments favor gypsum. The initiative scores differ, while the '+src('allocation','allocation')+' grants both requests in full.')+'</p>'+
    '<small>Crystal #'+a.engine.id+' · vertex '+a.nucleation.vertex+' · '+esc(a.aw.status.replaceAll('-',' '))+' · activity uncertainty ±'+a.aw.uncertainty+'</small>'
  }else if(tab==='supply'){
   body.innerHTML='<p>'+ (naica?'The '+src('naica','recipe')+' starts with 500 ppm S. The '+src('partition','redox calculation')+' makes '+n(a.system.local.sulfate_S,3)+' ppm S available as sulfate. The final budget draws on total S.':'The '+src('sicilyPulses','step-15 event')+' adds 200 ppm Ca and 100 ppm sulfate-S. The budget draws on the separate sulfate reservoir.')+'</p>'+
    table(heads,[pair('Local Ca · ppm',r=>r.system.local.Ca,2),pair('Sulfate-S · ppm',r=>r.system.local.sulfate_S,3),pair('Ca used · ppm',r=>r.competition.demand.Ca),pair('S used · ppm',r=>r.competition.demand[r.capacity.pool]),pair('Accepted · μm',r=>r.booking.accepted_um),pair('Half S demand · μm',r=>r.capacity.controls.halfSulfateDemand.accepted_um)])+
    '<p>Both layers received the full amount requested. On copies of the '+src('budget','final budget')+', increasing both reservoirs tenfold left growth unchanged. Supplying half the required Ca or S cut the accepted amount in half.</p>'+
    '<small>The separate concentration multiplier left saturation unchanged in matched snapshots. These controls hold the layer request fixed and do not reconstruct a natural brine.</small>'
  }else{
   body.innerHTML=naica?'<h3>Conditional match · Cave of Crystals</h3><p>'+link('https://www.garciaruiz.net/Naica/Naica/Literatura_files/supplementary.pdf#page=8','García-Ruiz et al. · Fig. DR9a, p. 8')+' reports 0.31–1.9 mass % NaCl from ice melting in 33 inclusions. The current 4‰ maps to 0.4 wt%, inside that range. The 40‰ trial maps to 4 wt%, above it.</p><p class="grMatter">Keep the existing salinity as a conditional match. Check whether the source’s sulfate figure was intended as a total sulfur budget or as available sulfate.</p><small>Model thickness is a simulation output. The inclusion data do not establish a physical growth rate.</small>':
   '<h3>Unit unresolved · Solfifera</h3><p>The '+src('sicily','scenario')+' describes residual brine. It gives no salinity unit for 5. '+link('https://doi.org/10.1111/gbi.70015','Rouwendaal et al. · §§5.5–6')+' discuss possibly elevated salinity during replacement at Monte Palco. That interpretation does not establish a concentration for this simulated growth event.</p><p class="grMatter">Keep both 0.5 and 5 wt% as model comparisons. Look for inclusion measurements tied specifically to the later gypsum generation.</p><small>Primary Messinian evaporite fluids and later dissolution or replacement fluids need separate evidence.</small>'
  }
 }
 paint()
}
