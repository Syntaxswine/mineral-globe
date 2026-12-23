// Displays a verified historical receipt. A newer game requires a fresh regression run.
function showMediation(site='supergene_oxidation',seed=289,back=null){
 const {revision,groups}=mediationData
 const repo='https://github.com/Syntaxswine/mineral-globe/'
 const names={supergene_oxidation:'Tsumeb',naica_geothermal:'Naica',sicily_solfifera:'Sicily'}
 const channels={selenite:'Selenite growth',inventory:'Bulk inventory',budgets:'Local debits',competition:'Competition',calls:'Initiative calls',crystals:'All crystals',state:'Fluid state'}
 const options=(key,pairs,v)=>pairs.map(([id,label])=>'<button data-med-'+key+'="'+id+'" aria-pressed="'+(id===v)+'">'+label+'</button>').join('')
 display('Selenite · full-run regression test','<div id="netView"><div id="grView"><div id="medView">'+
  '<div class="netActions"><button id="medBack" class="inlineButton">← Back to comparison</button><span>Saved result · Vugg '+revision.slice(0,8)+' · 36 runs</span></div>'+
  '<div class="stepRail grTabs" id="medSites"></div><div class="stepRail" id="medSeeds"></div>'+
  '<div id="medSummary" aria-live="polite"></div><div id="medProof"></div>'+
  '<div class="netActions">'+link(repo+'blob/main/Mediation.md','Test guide')+link(repo+'blob/main/Vugg-Mediation.json','Full records')+link(repo+'blob/main/source/occurrences/mediation.cjs','Assertions')+link(repo+'actions/workflows/selenite.yml','GitHub checks')+'</div></div></div></div>')
 $('medBack').onclick=()=>{
  if(back)return back()
  const restore=()=>showMediation(site,seed)
  if(site==='supergene_oxidation')showTsumeb(restore,seed)
  else showSelenite(site,restore,seed)
 }
 function paint(){
  $('medSites').innerHTML=options('site',Object.entries(names),site)
  $('medSeeds').innerHTML=options('seed',[42,7,289].map(v=>[v,'Seed '+v]),seed)
  for(const b of $('medSites').children)b.onclick=()=>{site=b.dataset.medSite;paint()}
  for(const b of $('medSeeds').children)b.onclick=()=>{seed=Number(b.dataset.medSeed);paint()}
  const {rows}=groups.find(g=>g.id===site&&g.seed===seed)
  const {original:a,tenfold:b,frozen:f,isolated:i}=rows
  const check=(x,y)=>Object.keys(channels).filter(k=>x.sums[k]===y.sums[k]).length
  const trial=(label,r)=>'<tr><td>'+label+'</td><td>'+r.field+'‰</td><td>'+r.lookup+'‰</td><td>'+r.final.map(c=>'#'+c[0]+' · '+c[3].toFixed(3)).join('<br>')+'</td></tr>'
  $('medSummary').innerHTML='<p class="grMatter"><strong>'+names[site]+' · '+a.steps+' steps</strong><small>First growth difference at step '+a.firstStep+' · '+a.first[0][3].toFixed(4)+' → '+b.first[0][3].toFixed(4)+' μm</small></p>'+
   '<p>Does changing salinity affect growth through gypsum’s water activity? The stored value goes to the game. The lookup goes only to gypsum saturation.</p>'+
   '<table><thead><tr><th>Trial</th><th>Stored</th><th>Lookup</th><th>Crystal · final μm</th></tr></thead><tbody>'+
   trial('Original',a)+trial('Tenfold',b)+trial('Hold hydration',f)+trial('Hydration only',i)+'</tbody></table>'+
   '<div class="medPairs"><div><strong>'+check(a,f)+'/7 histories match</strong><small>Holding hydration fixed reproduced the original.</small></div><div><strong>'+check(b,i)+'/7 histories match</strong><small>Changing hydration alone reproduced the tenfold trial.</small></div></div>'+
   '<small>'+a.final.map(c=>'Crystal #'+c[0]+' · born at step '+c[1]+' · '+c[2]+' zones').join('<br>')+'<br>Original run · '+a.budgetCount+' selenite budget calls · '+a.allocationCount+' allocation records</small>'
  $('medProof').innerHTML='<details><summary>Compare the recorded history fingerprints</summary><p>SHA-256 prefixes for each ordered history. The checks use all 64 characters. Values are rounded to 12 significant digits.</p>'+
   '<table><thead><tr><th>History</th><th>Original<br>+ held</th><th>Tenfold<br>+ isolated</th></tr></thead><tbody>'+
   Object.entries(channels).map(([k,label])=>'<tr><td>'+label+'</td><td>'+a.sums[k].slice(0,9)+'</td><td>'+b.sums[k].slice(0,9)+'</td></tr>').join('')+'</tbody></table></details>'+
   '<p>These matches cover the recorded outputs at this revision. '+(site==='naica_geothermal'?'Naica’s separate phase assessment changes from gypsum to uncertain at 40‰.':'They do not determine the natural fluid’s salinity.')+'</p>'
 }
 paint()
}
