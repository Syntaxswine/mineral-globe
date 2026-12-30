// A declaration concerns documentation. A paired replay concerns a single model version and seed.
function showSalinity(selected='supergene_oxidation',back=null,unit='',effect=''){
 const {rows,links,revision}=salinityAudit
 const root='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const title=k=>k.replaceAll('_',' ').replace(/\b\w/g,s=>s.toUpperCase()).replace(/^Mvt$/,'MVT').replace(/^Tn457/,'TN457')
 const locality={supergene_oxidation:'Tsumeb'}
 const fmtN=n=>Number(n.toPrecision(6))
 const linkTo=(code,text)=>link(links[code],text||links[code].split('/').at(-1).replace('#L',' · L'))
 const affected=r=>Boolean(r.state||r.calls||r.crystals)
 const exact=rows.filter(r=>r.finding==='Value labelled wt%')
 const tested=rows.filter(r=>r.test)
 const count=fn=>rows.filter(fn).length
 const countEffects=count(r=>r.countsChanged?.length)
 const quick=(code,name,n)=>'<button data-salt-filter="'+code+'" aria-pressed="false"><b>'+n+'</b>'+name+'</button>'
 display('Salinity · 41 scenarios','<div id="netView"><div id="brothView"><div class="netActions"><button id="saltBack" class="inlineButton">← Precursor broths</button>'+
   '<span>Seed 42 · Vugg '+revision.slice(0,8)+' · unchanged recipes</span></div>'+
   '<div id="saltQuick" class="stepRail">'+quick('label','wt% labels',exact.length)+quick('activity','runs using activity',count(r=>r.baseline.activityCalls))+
   quick('affected','replays changed',count(affected))+quick('all','all scenarios',rows.length)+'</div>'+
   '<p>Vugg reads salinity in parts per thousand (‰). We tested a tenfold increase in starting salinity alone. '+(countEffects?countEffects+' trials changed final crystal counts by mineral.':'Final crystal counts by mineral matched in all '+tested.length+' trials.')+' The other '+(rows.length-tested.length)+' scenarios would exceed 300‰.</p>'+
   '<div class="reviewTop"><select aria-label="Salinity evidence" id="saltUnit"></select><select aria-label="Replay effect" id="saltEffect"></select></div>'+
   '<div class="recipeLayout"><section id="recipeList" aria-label="Scenario results"></section><section id="recipeDetail" aria-live="polite"></section></div>'+
   '<div class="netActions"><span id="saltTotal"></span>'+link(root+'Vugg-salinity-audit.csv','All 41 rows')+link(root+'Vugg-salinity-events.csv','Events')+link(root+'Vugg-salinity-replays.json','Replay data')+link(root+'Vugg-methods.md#salinity-across-41-scenarios','Method')+'</div></div></div>')
 const left=$('recipeList'),right=$('recipeDetail'),units=$('saltUnit'),effects=$('saltEffect')
 const restore=()=>showSalinity(selected,back,unit,effect)
 $('saltBack').onclick=back||(()=>reviewBroths.open(selected,'salinity'))
 for(const [select,key,text] of [[units,'finding','All unit evidence'],[effects,'outcome','All replay outcomes']]){
  select.add(new Option(text,''))
  if(select===effects){
   select.add(new Option('Activity called during steps','activity'))
   select.add(new Option('Any measured change','affected'))
  }
  for(const v of new Set(rows.map(r=>r[key])))select.add(new Option(v+' · '+count(r=>r[key]===v),v))
 }
 function trace(r){
  if(!r.test)return '<p>Tenfold input would exceed the Creative control’s 300‰ maximum. Only the unchanged baseline and its repeat were run.</p>'
  const a=r.baseline,b=r.test
  const difference=(v,k)=>{
   if(!v)return ''
   const desc=k==='calls'?'Initiative call':k==='crystals'?'Crystal record':['Temperature','Pressure','Ionic strength'][v.index]
   const show=x=>x==null?'absent':k==='calls'?title(x[0])+' · σ '+fmtN(x[1])+' · score '+fmtN(x[3]):k==='crystals'?title(x[0])+' · born '+x[1]+' · '+x[2]+(x[2]===1?' zone · ':' zones · ')+fmtN(x[3])+' μm':String(x)
   return '<p>'+desc+' · step '+v.step+'<small>'+esc(show(v.before))+' → '+esc(show(v.after))+'</small></p>'
  }
  return '<div class="grMatter"><strong>×10 trial · '+b.ppt+'‰ → '+b.wt+' wt%</strong><small>Initial water activity '+a.aw+' → '+b.aw+' · '+esc(b.status.replaceAll('-',' '))+'</small></div>'+
    (r.countsChanged.length?'<p class="gold">'+r.countsChanged.map(k=>esc(title(k))+' '+(a.counts[k]||0)+' → '+(b.counts[k]||0)).join(' · ')+'</p>':'')+
    (affected(r)?'<small>First observed differences, baseline → trial</small>'+['state','calls','crystals'].map(k=>difference(r[k],k)).join(''):
     '<p>Step-end temperature, pressure, ionic strength, initiative calls and crystal records matched. Other seeds and unobserved properties remain open.</p>')+
    '<small>Initiative calls '+fmt(a.initiativeCalls)+' → '+fmt(b.initiativeCalls)+' · final crystal records '+(r.finalGrowthChanged?'differ':'match')+'. Changes in the salinity field or water activity alone do not count as growth effects.</small>'
 }
 function select(r){
  selected=r.id
  for(const b of left.children)b.setAttribute('aria-pressed',String(b.dataset.saltId===selected))
  const b=left.querySelector('[aria-pressed=true]')
  if(b.offsetTop<left.scrollTop||b.offsetTop+b.offsetHeight>left.scrollTop+left.clientHeight)left.scrollTop=b.offsetTop
  const a=r.baseline
  const first=r.crystals
  const summary=first&&first.before&&first.after&&first.before[0]===first.after[0]?
   '<p class="gold">'+esc(title(first.before[0]))+' growth at step '+first.step+' · '+fmtN(first.before[3])+' → '+fmtN(first.after[3])+' μm</p>':''
  const otherSeeds=r.followup.map(t=>'<p>Seed '+t.seed+' · '+esc(t.outcome)+(t.crystals?' · step '+t.crystals.step+' · '+esc(title(t.crystals.before?.[0]||t.crystals.after[0])):'')+'<small>'+(t.countsChanged.length?'Counts differ for '+esc(t.countsChanged.map(title).join(', ')):'Final counts by mineral match')+'</small></p>').join('')
  right.innerHTML='<div class="netActions"><strong>'+esc(title(r.id))+(locality[r.id]?' · '+locality[r.id]:'')+'</strong><button class="inlineButton" id="saltRecipe">Open recipe ↗</button></div>'+
    (r.id==='tn457_barite_pulses'?'<p><a href="#registers/scarp/wells/6">Compare the Ravn vein evidence ↗</a></p>':'')+
    (r.id==='sabkha_dolomitization'?'<p><a href="#registers/emirates/pore/3">Compare Abu Dhabi pore waters at five depths ↗</a></p>':'')+
    (r.id==='shigar_pegmatite'?'<p><a href="#registers/suomi/ratios/30">Check the three Luumäki assemblages behind 8 wt% ↗</a></p>':'')+
    (r.id==='supergene_oxidation'?'<button class="cleftOpen" id="tsOpen">Trace step 70 · selenite and the dry-season recharge →</button>':'')+
    (['naica_geothermal','sicily_solfifera'].includes(r.id)?'<button class="cleftOpen" id="seOpen">Trace selenite · step '+r.crystals.step+' to '+r.steps+' →</button>':'')+
    summary+'<p><strong class="gold">'+esc(r.label)+'</strong> · '+esc(r.finding)+'</p><p>'+esc(r.reason)+'</p>'+
    '<div class="grMatter"><strong>'+(r.explicit?'Initial':'Inherited')+' · '+a.ppt+'‰ → '+a.wt+' wt%</strong><small>NaCl equivalent for water activity · '+a.aw+' at '+r.temperature+' °C · '+esc(a.status.replaceAll('-',' '))+'</small></div>'+
    '<div class="netActions">'+linkTo(r.field,r.explicit?'Initial field':'Fluid block')+r.refs.map(k=>linkTo(k)).join(' ')+linkTo('a231-268','Activity code')+'</div>'+
    '<div class="netActions"><strong>'+esc(r.outcome)+'</strong><span>'+r.steps+' steps · baseline repeated</span></div>'+
    '<small>Water-activity calls during stepping · '+fmt(a.activityCalls)+(r.test?' → '+fmt(r.test.activityCalls):'')+'. The initial check above is separate.</small>'+trace(r)+
    (r.id==='tn457_barite_pulses'?'<p><a href="#registers/scarp/wells/6">Compare the Ravn vein evidence ↗</a></p>':'')+
    (r.id==='sabkha_dolomitization'?'<p><a href="#registers/emirates/pore/3">Compare Abu Dhabi pore waters at five depths ↗</a></p>':'')+
    (r.id==='shigar_pegmatite'?'<p><a href="#registers/suomi/ratios/30">Check the three Luumäki assemblages behind 8 wt% ↗</a></p>':'')+
    (r.id==='supergene_oxidation'?'<small>The ionic-strength difference is about 10⁻¹². Its physical significance is unresolved.</small>':'')+
    (otherSeeds?'<details><summary>Two additional seeds</summary>'+otherSeeds+link(root+'Vugg-salinity-followup.json','See both paired runs')+'</details>':'')+
    (r.events.length?'<details><summary>Scheduled salinity writes · '+r.events.length+'</summary>'+r.events.map(e=>'<p>'+linkTo(e.handler,'Step '+e.step+' · '+e.name.replaceAll('_',' '))+'<small>'+esc(e.operation)+' ‰ · '+(e.executed?e.before+' → '+e.after+'‰'+(r.test?' · trial ends step at '+e.test+'‰':''):'beyond default duration')+'</small></p>').join('')+'</details>':'')+
    '<small>Growth sensitivity alone cannot establish an intended unit. Ions and event rules keep their authored inputs. Values outside 15–50 °C or above 26 wt% are extrapolations.</small>'+
    '<details><summary>Why use ‰ here?</summary><p>The '+linkTo('a231-268','water-activity function')+' divides by ten for wt% NaCl equivalent. The '+linkTo('d260','strip recorder')+' says psu, but this calculation uses a mass fraction. It has no conductivity input.</p></details>'+
    (r.id==='grimsel_alpine_cleft'?'<button class="inlineButton" id="saltGrimsel">Check the 1–3 wt% round trip ↗</button>':'')
  right.scrollTop=0
  $('saltRecipe').onclick=()=>reviewBroths.open(selected,'salinity')
  if($('seOpen'))$('seOpen').onclick=()=>showSelenite(r.id,restore)
  if($('tsOpen'))$('tsOpen').onclick=()=>showTsumeb(restore)
  if($('saltGrimsel'))$('saltGrimsel').onclick=()=>grimselView('salt','all','Z1',restore)
 }
 function update(){
  units.value=unit;effects.value=effect
  const visible=rows.filter(r=>(!unit||r.finding===unit)&&(!effect||(effect==='activity'?r.baseline.activityCalls:effect==='affected'?affected(r):r.outcome===effect)))
  $('saltTotal').textContent=visible.length+' of 41 scenarios'
  left.innerHTML=visible.map(r=>'<button data-salt-id="'+esc(r.id)+'"><span>'+r.baseline.ppt+'‰</span><strong>'+esc(title(r.id))+(r.id==='supergene_oxidation'?' · Tsumeb':'')+'</strong><small class="'+(affected(r)?'warning':'neutral')+'">'+esc(r.finding+' · '+(r.crystals?'Growth changed at step '+r.crystals.step:r.outcome))+'</small></button>').join('')
  for(const [i,b] of [...left.children].entries())b.onclick=()=>select(visible[i])
  for(const b of $('saltQuick').children)b.setAttribute('aria-pressed',String(({label:unit===exact[0].finding&&!effect,affected:!unit&&effect==='affected',activity:!unit&&effect==='activity',all:!unit&&!effect})[b.dataset.saltFilter]))
  if(visible.length)select(visible.find(r=>r.id===selected)||visible[0])
  else right.innerHTML='<p>No scenario has both findings. Choose All scenarios to reset.</p>'
 }
 for(const b of $('saltQuick').children)b.onclick=()=>{
  const code=b.dataset.saltFilter
  unit=code==='label'?exact[0].finding:''
  effect=code==='activity'?'activity':code==='affected'?'affected':''
  update()
 }
 units.onchange=()=>{unit=units.value;update()}
 effects.onchange=()=>{effect=effects.value;update()}
 update()
}
function openSalinityLink(){
 if(location.hash==='#salinity')showSalinity()
 if(location.hash==='#mediation')showMediation()
 if(location.hash==='#tsumeb')showTsumeb()
 if(location.hash==='#selenite'||location.hash==='#naica-split')showSelenite('naica_geothermal')
 if(location.hash==='#sicily-split')showSelenite('sicily_solfifera')
}
window.addEventListener('hashchange',openSalinityLink)
openSalinityLink()
