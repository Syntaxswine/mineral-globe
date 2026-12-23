// The site and water table are context. Every value in the causal trace is simulated.
function showTsumeb(back=()=>showSalinity('supergene_oxidation'),seed=42){
 const {tsumeb,waters}=tsumebData
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const ref=(k,t)=>link(tsumeb.links[k],t)
 const n=(v,d=5)=>v.toFixed(d)
 const nav=(attr,options,chosen)=>options.map(([k,label])=>'<button data-ts-'+attr+'="'+k+'" aria-pressed="'+(chosen===k)+'">'+label+'</button>').join('')
 const table=(labels,rows)=>'<div class="scroll"><table><thead><tr>'+labels.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+esc(String(v))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
 let tab='split'
 display('Tsumeb · the first selenite layer','<div id="netView"><div id="grView"><div class="netActions"><button id="tsBack" class="inlineButton">← Salinity audit</button><button id="tsCompare" class="inlineButton">Naica &amp; Sicily →</button><button id="tsMed" class="inlineButton">Follow all 200 steps →</button></div>'+
  '<div id="tsTabs" class="stepRail grTabs"></div><div id="tsSeed" class="stepRail"></div><div id="tsBody"></div>'+
  '<div class="netActions">'+link(repo+'Tsumeb-handoff.md','Game handoff')+link(repo+'Vugg-Tsumeb.json','12 replay records')+link(repo+'source/occurrences/tsumeb.cjs','Experiment code')+link(repo+'Vugg-Tsumeb-water.csv','60 mine waters')+'</div></div></div>')
 $('tsBack').onclick=back
 $('tsMed').onclick=()=>showMediation('supergene_oxidation',seed,()=>showTsumeb(back,seed))
 $('tsCompare').onclick=()=>showSelenite('naica_geothermal',null,seed)
 function paint(){
  const rows=tsumeb.rows.filter(r=>r.seed===seed)
  const [a,b]=rows
  const c=a.system,local=c.local
  const pane=$('tsBody')
  $('tsTabs').innerHTML=nav('tab',[['split','Split test'],['path','Growth calculation'],['budget','Material supply'],['rock','Geological evidence']],tab)
  $('tsSeed').innerHTML=tab==='rock'?'':nav('seed',[42,7,289].map(v=>[v,'Seed '+v]),seed)
  for(const el of $('tsTabs').children)el.onclick=()=>{tab=el.dataset.tsTab;paint()}
  for(const el of $('tsSeed').children)el.onclick=()=>{seed=Number(el.dataset.tsSeed);paint()}
  if(tab==='rock'){
   pane.innerHTML='<p>Harvard’s '+link('https://tmn.fas.harvard.edu/objects/TSNB159','Tsumeb Mine Notebook · TSNB159')+' reports gypsum in oxidized ore cavities and in older evaporites. At the North-East Stope on Level 35, the proposed sequence places gypsum after chalcanthite. No inclusion in that entry fixes the simulated salinity.</p>'+
    '<div class="netActions"><strong>Mine water · '+link('https://triage19.com/products/REV/REV079C14.pdf#page=38','Bowell 2014 · p. 626, Appendix 2')+'</strong><select id="tsWaters" aria-label="Water group"></select></div><div id="tsChem"></div>'+
    '<small>Group row follows the printed order. A dash is an empty pH cell. Ions are mg/L. The paper reports sulfate as SO₄. Vugg tracks ppm of S in sulfate. These mine waters do not identify the fluid trapped in a gypsum growth zone.</small>'+
    '<p class="grMatter">What could distinguish the hypotheses? A primary inclusion assemblage tied to a specific supergene gypsum generation, with freezing data and co-located Ca, sulfate, Na and Cl measurements.</p>'
   const sel=$('tsWaters')
   for(const v of new Set(waters.map(r=>r[0])))sel.add(new Option(v,v))
   sel.onchange=()=>{
    const group=waters.filter(r=>r[0]===sel.value)
    $('tsChem').innerHTML=table(['Row','pH','Cl','SO₄','Na','Ca'],group.map(([,i,,ph,cl,s,na,ca])=>[i,ph||'—',cl,s,na,ca]))
   }
   sel.value='Stope water';sel.onchange();return
  }
  const delta=n(100*(1-b.growth_um/a.growth_um),2)
  const head='<p class="grMatter"><strong>Step 70 · '+delta+'% less selenite growth</strong> · '+n(a.growth_um,4)+' → '+n(b.growth_um,4)+' μm<small>Crystal #'+a.engine.id+' · vertex '+a.nucleation.vertex+' · both trials nucleated · '+(a.competition.scaling*100)+'% of requested thickness accepted</small></p>'
  const pair=(label,get,d=5)=>[label,n(get(a),d),n(get(b),d)]
  if(tab==='split'){
   pane.innerHTML=head+'<p>The '+ref('note','locality note')+' says 2 wt%. Vugg reads the '+ref('input','stored 2')+' as 2‰, or 0.2 wt%. We varied the '+ref('saturation','gypsum hydration term')+' independently of the stored field.</p>'+
    table(['Stored','Gypsum lookup','Water activity','σ','Growth (μm)'],rows.map(r=>[r.field+'‰',r.hydration+'‰',n(r.aw.value,4),n(r.system.omega),n(r.growth_um)]))+
    '<p>Growth follows the gypsum lookup in all four runs. At step '+a.firstEvaluation.step+', the saturation index already differs ('+n(a.firstEvaluation.SI)+' vs '+n(b.firstEvaluation.SI)+'). Both are below zero. Gypsum first becomes admissible at step '+a.firstAdmissible+'.</p><small>Vugg '+tsumeb.revision.slice(0,8)+' · First-layer diagnostics stop at step 70. The full regression test follows every selenite crystal through step 200.</small>'
  }else if(tab==='path'){
   pane.innerHTML=head+'<p>The '+ref('event','dry-season recharge')+' adds 350 ppm each of Ca and sulfate-S. The '+ref('local','growth cell')+' contains '+n(local.Ca,3)+' and '+n(local.sulfate_S,3)+' ppm respectively. Ionic strength is '+n(c.I,6)+' mol/kg in both trials.</p>'+
    table(['Growth cell','2‰','20‰'],[pair('Ca activity',r=>r.system.Ca.activity,8),pair('SO₄ activity',r=>r.system.sulfate.activity,8),pair('Water activity',r=>r.aw.value,4),pair('Gypsum SI',r=>r.system.SI,7),pair('Saturation σ',r=>r.system.omega,7),pair('Initiative',r=>r.initiative.final),pair('Growth (μm)',r=>r.growth_um)])+
    '<p>'+ref('ions','Dissolved activities')+' stay fixed. '+ref('saturation','Gypsum saturation')+' scales with a<sub>w</sub>². '+ref('growth','Growth')+' uses 6 × (σ − 1) × '+n(a.engine.draws[0][2],6)+' × '+a.scale+'. '+ref('allocation','Competition')+' passes the whole request.</p>'+
    '<small>Local temperature '+esc(a.aw.temperatureExact_C)+' °C · '+esc(a.aw.status.replaceAll('-',' '))+' · proxy uncertainty ±'+a.aw.uncertainty+'. Numerical sensitivity leaves geological salinity unresolved.</small>'
  }else{
   const q=a.capacity.controls
   pane.innerHTML=head+'<p>With the seed’s original '+n(a.growth_um,4)+' μm request held fixed, the '+ref('budget','final budget')+' sees '+n(a.booking.before.Ca,3)+' ppm Ca and '+n(a.booking.before.sulfate_S,3)+' ppm sulfate-S. The layer needs only '+n(a.competition.demand.Ca,5)+' and '+n(a.competition.demand.S_sulfate,5)+' ppm.</p>'+
    table(['Isolated budget test','Accepted (μm)','Limit'],[['Original','unchanged'],['10× concentration field','tenfoldConcentration'],['10× both pools','tenfoldBoth'],['Half of Ca demand','halfCaDemand'],['Half of sulfate demand','halfSulfateDemand']].map(([label,k])=>[label,n(q[k].accepted_um),q[k].limit||'None']))+
    '<p>Both ions are abundant at this step. The artificial shortages confirm that either can cap growth. These controls change only the budget on copies of the cell, with no new saturation calculation.</p><small>The separate concentration test also recomputed saturation at a fixed point in the step. Multiplying the concentration field alone left gypsum SI unchanged.</small>'
  }
 }
 paint()
}
