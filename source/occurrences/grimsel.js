// Three clefts, separated by study and analytical population. Numeric work is exported in the two CSVs.
function grimselView(tab='ratio',group='all',pop='Z1',back=()=>reviewBroths.open('grimsel_alpine_cleft'),wt=2){
 const g=supplement.grimsel,fluid=scenarios.grimsel_alpine_cleft.initial.fluid
 const current=g.populations.find(r=>r.pop===pop)
 const num=v=>Number(String(v).replaceAll(',','')),sig=x=>Number(x.toPrecision(4))
 const choices={ratio:'Element ratios',path:'Temperature & pressure',salt:'Salinity & units'}
 const groups={all:'Gerstenegg · all 9',core:'Core · A',rim:'Rim · B',west:'West · C',Oberaar:'Oberaar · O'}
 const csv='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Grimsel-'
 const go=(t=tab,k=group,p=pop)=>grimselView(t,k,p,back,wt)
 const inspect=(code,loc,name)=>'<button class="inlineButton" data-gr-study="'+esc(code)+'" data-gr-loc="'+esc(loc)+'">'+esc(name)+' ↗</button>'
 const site=tab==='ratio'?(group==='Oberaar'?'Oberaar25':'Gerstenegg'):tab==='salt'?'Oberaar25':current.code
 function ratios(){
  const ob=group==='Oberaar',keys=['K','Mg','Cl','Sr']
  const rows=g.ratios.filter(d=>group==='all'?d.code==='Gerstenegg':d.group===group)
  const notes={
   all:'Nine quartz assemblage means. All four discrepancies persist in both the core and the rim.',
   core:'KM-GE-6 · chip 1. Pseudosecondary trails in the core. These are the earliest of the two sampled zones in this crystal.',
   rim:'KM-GE-6 · chip 2. Secondary trails cut older trails. The separate gold analyses lack calcium and stay outside this comparison.',
   west:'KM-GE-11 · a separate crystal. C3 has a blank Mg cell. No age tie to the core or rim is assumed.',
   Oberaar:'A younger fissure. Only O1 and O3 have quantifiable calcium. O2 and O4 are held out. Magnesium was absent from the analytical menu.'}
  const pair=(d,k)=>num(d.values.Ca)>0&&num(d.values[k])>0?num(d.values[k])/num(d.values.Ca):null
  const bounds=xs=>sig(Math.min(...xs))+' – '+sig(Math.max(...xs))
  const chart=keys.map(k=>{
   const values=rows.map(d=>pair(d,k)).filter(Boolean),model=fluid[k]/fluid.Ca
   const axis=rows.filter(d=>pair(d,k)).map(d=>{
    const factor=pair(d,k)/model
    return '<i title="'+esc(d.pop+' · '+sig(factor)+'× model')+'" style="left:'+(100*(Math.log10(factor)+3)/6)+'%"></i>'
   }).join('')
   return '<div class="grLine"><strong>'+k+'/Ca</strong><span>'+model+'</span><span>'+(values.length?bounds(values):'No data')+'</span><div class="grScale">'+axis+'</div><span>'+(values.length?bounds(values.map(q=>fluid[k]/q)):'—')+'</span></div>'
  }).join('')
  return '<div class="stepRail">'+Object.entries(groups).map(([k,t])=>'<button data-gr-group="'+k+'" aria-pressed="'+(k===group)+'">'+t+'</button>').join('')+'</div>'+
   '<p>'+notes[group]+'</p><div class="grLine grHead"><span>Mass</span><span>Vugg</span><span>Observed range</span><span>0.001× &nbsp; · &nbsp; model &nbsp; · &nbsp; 1000×</span><span>Ca needed*</span></div>'+chart+
   '<small>Each dot compares a ratio of means to the model on a log scale. The gold line marks agreement. Dots can overlap. *Holding each numerator fixed, divide its Vugg setting by the observed ratio. The required Ca ranges have no common value. Model Ca is '+fluid.Ca+'.</small>'+
   '<div class="netActions"><strong>Open a quartz sample</strong><span>Numerator ÷ Ca · '+rows[0].unit+' · '+(ob?'Table 3':'Appendix A, p. 142')+'</span></div>'+
   '<div class="scroll"><table><thead><tr><th>Sample</th>'+keys.map(k=>'<th>'+k+'/Ca</th>').join('')+'</tr></thead><tbody>'+rows.map(d=>'<tr><td>'+inspect(d.code,d.loc,d.pop)+'</td>'+keys.map(k=>{
    const q=pair(d,k)
    return '<td>'+(q?'<strong>'+sig(q)+'</strong><small>'+d.values[k]+' ÷ '+d.values.Ca+'</small>':d.values[k]===undefined?'No Mg column':d.values.Ca==='b.d'?'Ca below limit':'Blank')+'</td>'
   }).join('')+'</tr>').join('')+'</tbody></table></div>'+
   (ob?'<p>Population means and standard deviations are in '+link(csv+'elements.csv','all 64 fields')+'. No ratio uncertainty was inferred.</p>':
   '<details><summary>How the 2016 paper checks these values</summary><p>Figure 5 identifies the A and B trails. Table 4 reports rounded means for the nine assemblages. All 35 paired results stay on the same side of the model. This is a repeat publication. The six central D rows and the separate B gold menu lack Ca. No individual values were inferred from the means.</p>'+
   '<p>'+rows.map(d=>d.pop+' · '+d.check.n+' inclusions').join(' &nbsp; ')+'</p><div class="netActions">'+link(registry.Gerstenegg.download+'#page=153','ETH appendix')+link(registry.Gerstenegg16.download+'#page=13','Figure 5 & Table 4')+link(g.supp,'Data S1 · access not verified')+'</div></details>')
 }
 function path(){
  const r=current,x=t=>63+(450-t)*1.70,y=p=>15+(460-p)*.89
  const [t,dt]=r.T.split(' ± ').map(Number),[p,dp]=r.P.split(' ± ').map(Number)
  const svg='<svg viewBox="0 0 530 267" role="img" aria-label="Temperature decreases to the right. Pressure decreases downward. Gold is the Vugg trend, the green box shows the selected formation ranges.">'+
   [250,350,450].map(n=>'<path stroke="#345064" d="M32 '+y(n)+'H488"/><text x="4" y="'+(y(n)+4)+'">'+n+'</text>').join('')+
   [450,400,350,300,250,200].map(n=>'<text x="'+(x(n)-11)+'" y="247">'+n+'</text>').join('')+
   '<text x="4" y="12">MPa</text><text x="510" y="247">°C</text>'+
   '<rect x="'+x(t+dt)+'" y="'+y(p+dp)+'" width="'+2*dt*1.70+'" height="'+2*dp*.89+'" stroke="#7ef1d6" fill="#7ef1d62e"/>'+
   '<polyline stroke="#ffcc80" stroke-width="2.2" fill="none" points="'+g.path.map(([a,b])=>x(a)+','+y(b)).join(' ')+'"/>'+
   [15,65,135].map((j,i)=>{const [a,b]=g.path[j];return '<circle fill="#ffcc80" cx="'+x(a)+'" cy="'+y(b)+'" r="4"/><text x="'+(x(a)+8)+'" y="'+(y(b)-4)+'">D'+(i+1)+'</text>'}).join('')+
   '<circle cx="'+x(t)+'" cy="'+y(p)+'" r="3" fill="#7ef1d6"/><text x="'+(x(t)+dt*1.70+5)+'" y="'+(y(p)+11)+'">'+esc(pop)+'</text></svg>'
  return '<div class="stepRail">'+g.populations.map(d=>'<button aria-pressed="'+(r===d)+'" data-gr-pop="'+d.pop+'">'+d.pop+'</button>').join('')+'</div>'+
   '<div class="grGrid"><div>'+svg+'<small><span class="gold">Gold · Vugg trend and opening events</span><br>Green · formation estimate and both reported ranges</small></div>'+
   '<div class="grCard"><strong>'+r.site+' · '+r.pop+' · '+(r.event||'Event unassigned')+'</strong>'+
   '<p>'+r.T+' °C &nbsp; / &nbsp; '+r.P+' MPa'+(r.age?'<br>'+r.age+' Ma':'')+'</p>'+
   '<p class="gold">'+(r.step!==''?'Step '+r.step+' · '+sig(r.eventT)+' °C / '+sig(r.eventP)+' MPa<br>':'')+(r.start!==''?'Both ranges overlap at steps '+r.start+'–'+r.stop+'.':'No step falls inside both ranges.')+'</p>'+
   '<p>Table 2 gives '+esc(r.T2)+' °C and '+esc(r.P2)+' MPa. '+esc(r.note)+'</p>'+
   '<small>'+esc(r.kind)+' · '+r.n+' inclusions · Th '+esc(r.thText)+' °C<br>Table 5 · '+esc(r.minerals)+'</small>'+inspect(r.code,r.locator,'Inspect '+pop)+'</div></div>'+
   '<p>Only Z1 overlaps in both dimensions. Zinggenstock (Z) supplies the opening estimate. Oberaar (O) is a separate cleft. Homogenization temperature (Th) and formation temperature have different meanings.</p>'+
   '<small>Table 5 estimates compared with authored steps 0–199 before reactions. Named D1–D3 events are reference points. No fit to a geological timescale is assumed. The pressure and temperature limits are compared separately, without a joint probability model.</small>'
 }
 function salt(){
  const a=saltAudit,run=a.run
  const [encoded,raw]=a.rows.filter(d=>d.wt===wt)
  const sample=(d,ok)=>'<div class="grCard '+(ok?'grOK':'grLow')+'"><strong>'+(ok?'Convert wt% to ‰':'Copy the number directly')+'</strong>'+
   '<p>salinity = '+d.ppt+' ‰ &nbsp; → &nbsp; a<sub>w</sub> = '+d.aw.toFixed(4)+'</p>'+
   '<b>'+d.recovered+' wt% recovered</b><small>'+(ok?'Matches the reference solution':'One tenth of the reference'+(wt===2?' · Grimsel setting':''))+'</small></div>'
  const delta=(label,key,n)=>'<tr><td>'+label+'</td><td>'+encoded[key].toFixed(n)+'</td><td>'+raw[key].toFixed(n)+'</td></tr>'
  const file='https://github.com/Syntaxswine/mineral-globe/blob/main/'
  return '<div class="netActions"><strong>NaCl in water · 25 °C</strong><div class="stepRail">'+[1,2,3].map(w=>'<button data-gr-wt="'+w+'" aria-pressed="'+(w===wt)+'">'+w+' wt%</button>').join('')+'</div></div>'+
   '<div class="grGrid" id="grRoundTrip">'+sample(encoded,true)+sample(raw,false)+'</div>'+
   '<p>Grimsel describes 1–3 wt% and stores 2. The lookup reads 2 ‰ and returns 0.9988, equivalent to 0.2 wt%. The same value at 450 °C is a temperature extrapolation. The source table covers 15–50 °C.</p>'+
   '<div class="grMatter"><strong>'+10*wt+' g NaCl + '+(1000-10*wt)+' g water</strong> · '+encoded.mNa.toFixed(5)+' mol/kg water · '+(100*encoded.xNaCl).toFixed(4)+' mol% NaCl before dissociation'+
   '<small>Both tests keep Na and Cl fixed. Vugg derives ionic strength from the individual ions and reads water activity directly from bulk salinity. There is no automatic conversion between the two inputs.</small></div>'+
   '<p><strong>Grimsel · seed '+run.seed+'</strong> &nbsp; Changing only 2 ‰ to 20 ‰ in memory left quartz supersaturation unchanged across '+run.steps+' steps. All '+fmt(run.initiativeCalls)+' initiative calls matched, including '+run.quartzCalls+' for quartz. The final mineral lists matched across '+run.crystals+' crystals.</p>'+
   '<details id="grControls"><summary>Where salinity does affect growth calculations</summary>'+
   '<p>A separate gypsum control isolates the water term 2 log₁₀(a<sub>w</sub>) at fixed ion concentrations. This affects the saturation index, supersaturation and initiative. Anhydrite has no hydration term. The halite control responds directly to bulk salinity.</p>'+
   '<div class="scroll"><table><thead><tr><th>Control at 25 °C</th><th>'+encoded.ppt+' ‰</th><th>'+raw.ppt+' ‰</th></tr></thead><tbody>'+
   delta('Gypsum saturation index','gypsumSI',6)+delta('Gypsum supersaturation','gypsumSigma',5)+delta('Gypsum initiative','initiative',5)+delta('Anhydrite saturation index','anhydriteSI',6)+delta('Halite supersaturation','haliteSigma',8)+
   '</tbody></table></div><small>These separate test fluids are synthetic. No gypsum or halite growth is inferred at Grimsel.</small></details>'+
   '<div class="netActions">'+link(file+'source/occurrences/salinity.cjs','Run the test')+link(file+'Vugg-Grimsel-salinity.json','Six results & hashes')+link(supplement.broth.units,'Vugg lookup')+link(a.reference,'Reference table 3')+'</div>'+
   '<details><summary>Compare the Swiss measurements</summary><p><strong>Zinggenstock · Z1</strong> · 96.9 mol% water, 1.6 mol% NaCl and 1.5 mol% CO₂. This mixture is different from the binary reference solutions. CO₂ alone cannot determine carbonate ion activity. '+inspect('Zingg25',g.populations[0].locator,'Inspect Z1')+'</p>'+
   '<p>Oberaar · Table 2 reports two NaCl estimates in wt%. The LA-ICP-MS quantification uses the thermal estimate, so their agreement is not independent confirmation.</p>'+
   '<div class="scroll"><table><thead><tr><th>Population</th><th>Thermometry</th><th>Range</th><th>LA-ICP-MS</th><th>NaCl mol%</th></tr></thead><tbody>'+g.populations.filter(d=>d.salt).map(d=>'<tr><td>'+inspect(d.code,d.locator,d.pop)+'</td><td>'+d.salt+'</td><td>'+d.saltRange+'</td><td>'+d.saltLA+'</td><td>'+d.NaCl+'</td></tr>').join('')+'</tbody></table></div>'+
   '<p>Gerstenegg · 10.2 wt% salinity, 185 ± 3 °C homogenization, 330–350 °C and 220–320 MPa estimated entrapment. These site estimates cannot fill the missing Z1 chemistry.</p>'+
   link(registry.Gerstenegg16.download+'#page=4','2016 · Table 1')+' · '+link(registry.Gerstenegg16.download+'#page=19','Entrapment · p. 895')+'</details>'
 }
 display('Grimsel · Three Alpine clefts','<div id="netView"><div id="grView"><div class="netActions"><button class="inlineButton" id="grBack">← Return</button><strong>Opening conditions supported · full broth unverified</strong><button class="inlineButton" id="grMap">Map the clefts ↗</button></div>'+
  '<div class="stepRail grTabs">'+Object.entries(choices).map(([k,v])=>'<button data-gr-tab="'+k+'" aria-pressed="'+(tab===k)+'">'+v+'</button>').join('')+'</div>'+
  (tab==='path'?path():tab==='ratio'?ratios():salt())+
  '<div class="netActions">'+link(g.scenario,'Vugg scenario')+(tab==='path'?link(g.trend,'Trend code'):'')+
  (tab==='ratio'&&group!=='Oberaar'?link(registry.Gerstenegg16.download+'#page=13','Gerstenegg · Fig. 5'):link(g.pdf+'#page='+(tab==='path'?16:tab==='ratio'?13:12),'Gnos et al. 2025'))+link(csv+(tab==='ratio'?'ratios':'path')+'.csv','Audit CSV')+'</div></div></div>')
 for(const b of $('grView').querySelectorAll('[data-gr-wt]'))b.onclick=()=>{
  const expanded=$('grControls').open
  grimselView(tab,group,pop,back,Number(b.dataset.grWt))
  $('grControls').open=expanded
  $('grView').querySelector('[data-gr-wt][aria-pressed=true]').focus({preventScroll:true})
 }
 $('grBack').onclick=back
 $('grMap').onclick=()=>associations.clefts(site,()=>go())
 for(const b of $('grView').querySelectorAll('button[data-gr-tab]'))b.onclick=()=>go(b.dataset.grTab)
 for(const b of $('grView').querySelectorAll('button[data-gr-group]'))b.onclick=()=>go(tab,b.dataset.grGroup)
 for(const b of $('grView').querySelectorAll('button[data-gr-pop]'))b.onclick=()=>go(tab,group,b.dataset.grPop)
 for(const b of $('grView').querySelectorAll('button[data-gr-study]'))b.onclick=()=>{
  openStudies('quartz',b.dataset.grStudy,new Set([b.dataset.grLoc]))
  const btn=document.createElement('button')
  btn.className='inlineButton netBack';btn.textContent='← Grimsel';btn.onclick=()=>go()
  $('modalBody').prepend(btn)
 }
}

function openGrimselLink(){
 if(location.hash==='#grimsel')grimselView()
 if(location.hash==='#grimsel-salinity')grimselView('salt')
}
window.addEventListener('hashchange',openGrimselLink)
openGrimselLink()
