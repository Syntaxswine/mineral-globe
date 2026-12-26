// SGB station evidence, with two locality-level studies and a separate leachate view.
const brazilView=(()=>{
 const pages={survey:'Survey decisions',lamego:'Lamego',cuiaba:'Cuiabá',leach:'Crush leachates'}
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Brazil'
 const go=(to,title,on=false)=>'<button class="inlineButton" data-br="'+esc(to)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(title)+'</button>'
 const count=n=>n.toLocaleString('en-US')
 function card(v,id){
  const a=v.br,study=id==='SGB-70835'||id==='SGB-70833'?'lamego':id==='SGB-12331'?'cuiaba':''
  return '<p class="gold">'+esc(a.face?'Exposure · '+a.face:'Occurrence proxy · exposure unspecified')+'</p><small>'+
   esc(v.position+' · IBGE '+a.ibge+(a.sheet?' · '+a.sheet:''))+'</small><small>Registered '+esc(v.dated)+' · field date and current status unknown.</small>'+
   (a.shared>1?'<small>'+a.shared+' SGB records share this coordinate. Identities open.</small>':'')+
   (study?go(study,'Quartz and trapped fluids ↗'):'')+go('survey','Review the survey ↗')
 }
 function survey(b){
  return '<h3>Which stations count as workings?</h3><p>Brazil’s geological survey reports 36,484 occurrences. Economic class and exposure type bring 13,657 into review. Of these, 8,596 pass the location and material checks.</p>'+
   '<div class="brLine"><span style="width:45.5%"></span></div><p><strong>3,911 working exposures</strong> include 1,558 working faces, 1,428 quarries, 893 mine exposures and 32 borrow pits. The other <b>4,685 proxies</b> have no exposure type. Treat these points as approximate localities.</p>'+
   go('dir/','Browse 8,596 stations ↗')+' · '+go('dir/Pedreira','Find pedreiras ↗')+
   '<p>SGB classifies 5,719 entries as mines and 2,877 as garimpos, or small-scale workings. Positions repeat. A listed substance can be present without being produced.</p>'+
   '<h3>Choose a state or federal district</h3><div class="brStates">'+Object.entries(b.states).map(([k,n])=>go('dir/UF-'+k,k+' · '+count(n))).join('')+'</div>'+
   '<p>No qualifying point in Acre. The coarser world map misses 32 points and assigns six to neighboring countries. The survey labels stay visible. Every mapped station falls inside the named municipality in the 2024 IBGE boundaries. A municipal match cannot locate a specific shaft or show that a mine still operates.</p>'+
   '<details><summary>5,061 held for review</summary>'+Object.entries(b.decisions).filter(([k])=>!k.startsWith('mapped')).sort((a,c)=>c[1]-a[1]).map(([k,n])=>'<p>'+esc(k)+' · '+count(n)+'</p>').join('')+
   '<p>2,638 mine or garimpo entries are on other exposures, including road cuts. At Lamego these could put the pin on the approach road. We also held arbitrary points in mining titles and conflicting place labels.</p></details>'+
   '<h3>Two windows into quartz</h3><p>Choose a mine to compare quartz generations, individual analytical panels and the evidence for each step.</p>'+
   go('lamego','Cabeça de Pedra · Lamego')+' · '+go('cuiaba','Veio de Quartzo · Cuiabá')
 }
 function open(data,k,jump,back){
  const b=data.brazil,leach=k==='leach',lamego=k==='lamego',site=lamego?'SGB-70835':'SGB-12331'
  const css=`<style>
 #brBook{line-height:1.48;font-size:14px;overflow-wrap:anywhere}
 #brBook nav,#brBook .brStates{display:flex;flex-wrap:wrap;gap:0 16px}
 #brBook .inlineButton{padding:7px 0}
 #brBook .brStates button{flex:0 0 77px;text-align:left}
 #brBook [aria-pressed=true],#brBook strong,#brBook summary{color:#efc687}
 #brBook h3{font-size:18px;text-transform:none;letter-spacing:0;color:#ffe1b1;margin:13px 0 5px}
 #brBook p{margin:6px 0 10px}
 #brBook select{max-width:100%;width:100%;margin:6px 0}
 #brBook .brLine{height:7px;background:#478595;border-radius:4px;overflow:hidden}
 #brBook .brLine span{display:block;height:100%;background:#efc687}
 #brBook .brCells{display:grid;grid-template-columns:repeat(auto-fit,minmax(112px,1fr));gap:4px;margin:10px 0;font-variant-numeric:tabular-nums}
 #brBook .brCells div{display:flex;justify-content:space-between;padding:6px;background:#ffffff0b}
 #brBook .brCells i{color:#9edacc;font-style:normal}
 #brBook .brCells small{display:inline}
 #brBook details{padding:8px 0;border-top:1px solid #ffffff21}
 </style>`
  const list=b.groups.filter(([m])=>m.site===site&&leach===(m.table==='T6'))
  const stages=b.growth.filter(e=>e.site===site).map(e=>'<details><summary>'+esc(e.a+(e.ordered==='yes'?' → ':' · ')+e.b)+'</summary><p>'+esc(e.relation+' · '+e.reading)+'</p>'+link(e.url,esc(e.locator+' · PDF p. '+e.page))+'</details>').join('')
  const intro=leach?'The authors crushed quartz, added 7 mL of water and measured anions by ion chromatography and cations by atomic emission. The extracted fluid volume is unknown. Multiple generations may contribute to a column, and duplicates are possible.':
   lamego?'The named working face anchors Cabeça de Pedra. Its inactive flag belongs to this survey entry. Pseudosecondary inclusions occur in smoky Qtz I (IA) and recrystallized Qtz II (IB). Sulfide textures give a separate sequence.':
    'A 1:25,000 survey point locates the mine. The measurements come from andesite-hosted veins in the Veio de Quartzo orebody. V1 and V2 cut each other. The authors trace local quartz transformations within this more complex history.'
  const body='<h3>'+(leach?'Cuiabá · diluted extracts':lamego?'Cabeça de Pedra · Lamego':'Veio de Quartzo · Cuiabá')+'</h3><p>'+intro+'</p>'+
   go('map/'+site,'Show '+site+' ↗')+'<small>Locality reference only. Exact inclusion positions unknown. Compare USGS '+(lamego?'BRA0289':'BRA0140')+' at state scale. That listing has no verified pin.</small>'+
   (leach?'':'<h3>Growth evidence</h3>'+stages)+
   '<h3>'+(leach?'Nine analytical columns':lamego?'Table 4 · two analytical panels':'ESM 4 and 5 · separate analyses')+'</h3>'+
   (leach?'<p>All values are ppb of extract. n.d. means undetected. These values cannot be used as inclusion concentrations.</p>':
   lamego?'<p>Compare panels A and B separately. They have different inclusion counts and both report silver. A dash means below detection or unmeasured. The salinity used to calculate concentrations is NaCl equivalent.</p>':
    '<p>UFMG thesis copy. The laser analyses use salinity to estimate Na. ESM 5 gives averages. ESM 4 gives four statistics per group with mixed units. Shared cells apply across the indicated rows. Dashes stay unresolved.</p>')+
   '<label>Choose a column or panel row<select id="brPick">'+list.map(([m],i)=>'<option value="'+i+'">'+esc([m.key,m.vein,m.sample,m.fia&&'FIA '+m.fia,m.statistic].filter(Boolean).join(' · '))+'</option>').join('')+'</select></label>'+
   '<div id="brValues" aria-live="polite"></div>'
  display('Brazil · station to fluid',css+'<section id="brBook">'+go('back','← Mine directory')+'<nav>'+Object.entries(pages).map(([key,name])=>go(key,name,key===k)).join('')+'</nav>'+
   (k==='survey'?survey(b):body)+'<p>'+link(repo+'.md','Methods and sources')+' · '+['stations','growth','inclusions'].map(t=>link(repo+'-'+t+'.csv',t+' CSV')).join(' · ')+'</p></section>')
  function refresh(){
   const i=Number($('brPick').value),[m,values]=list[i],mixed=m.table==='ESM4'
   const unit=a=>leach?'ppb':mixed&&['Na','K','Fe'].includes(a)?'wt%':'ppm'
   $('brValues').innerHTML='<strong>'+esc([m.sample,m.vein,m.quartz,m.fluid].filter(Boolean).join(' · '))+'</strong><p>'+esc([m.method,m.statistic,m.context,m.fia&&'FIA '+m.fia,m.n&&'N '+m.n].filter(Boolean).join(' · '))+'</p>'+
    (m.salinity_wt_pct_NaCl_eq?'<p>'+esc(m.salinity_wt_pct_NaCl_eq)+' wt% NaCl equivalent</p>':'')+
    (m.shared_rows?'<small>Shared rows · '+esc(m.shared_rows)+'</small>':'')+
    '<div class="brCells">'+Object.entries(values).map(([a,v])=>'<div><i>'+esc(a)+'</i><span>'+esc(v)+(v==='-'||v==='n.d.'?'':' <small>'+unit(a)+'</small>')+'</span></div>').join('')+'</div>'+
    '<nav>'+(i?go('prev','← Previous'):'')+(i<list.length-1?go('next','Next →'):'')+'</nav>'+
    link(m.url,esc(m.table+' · '+(leach?'column ':'row ')+m.row_or_col+' · PDF p. '+m.page))+' · '+link('https://doi.org/'+m.article_doi,'Article')
  }
  if($('brPick')){$('brPick').onchange=refresh;refresh()}
  $('brBook').onclick=e=>{
   const to=e.target.closest('[data-br]')?.dataset.br
   if(!to)return
   if(to==='back')return back()
   if(to.startsWith('dir/'))return back(to.slice(4))
   if(to.startsWith('map/'))return jump(to.slice(4))
   if(to==='next'||to==='prev'){$('brPick').selectedIndex+=to==='next'?1:-1;return refresh()}
   open(data,to,jump,back)
  }
 }
 return {open,card}
})()
