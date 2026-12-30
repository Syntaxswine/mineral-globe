// Sodium mass fractions in a fixed section of the Alston assay cloud.
// langdon.py computes the polygons and verifies the four examples with exact fractions.
function langdonView(focus,{go,repo,pick}){
 const s=langdonData,f=fellsStudy,u=f.urls,[tab='trial',arg='']=focus?focus.split('/'):['trial']
 const tabs={trial:'Four ratios',cases:'15 tests',records:'Lab records',grid:'Sample grids',area:'500 areas',levels:'21 workings',hosts:'Solid fluorite',timing:'Growth order',pit:'Bukuka'}
 const jump=(k,l,on=false)=>go('langdon/'+k,l,on),csv=(k,l)=>link(repo+'Langdon-'+k+'.csv',l)
 const map=id=>go('map/'+id,'Locate '+id),source=link(u.supplement,'Kraemer et al. · supplement')
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const row=i=>f.ratios[+i-1],tag=i=>'#'+i+' '+row(i).site+' · '+row(i).host+' · '+row(i).sample
 const lab=(i,label=tag(i))=>jump('records/'+i,label),items=f.ratios.map(t=>[t.id,tag(t.id)])
 const field=(label,values,def)=>'<div class="irSelect">'+pick('ldPick',label,values,values.some(t=>t[0]===arg)?arg:def)+'</div><div id="ldRead"></div>'
 const bgs=link(s.north,'Dunham · northern memoir')+' · Contains British Geological Survey materials © UKRI 2026'
 function show(content,fn){
  $('shBody').innerHTML='<section id="langdonPanel"><h3>Langdon · what can a mixture tell us?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+content+'</section>'
  const sel=$('ldPick')
  if(!sel)return
  const paint=()=>{$('ldRead').innerHTML=fn(sel.value)+'<p>'+link('#registers/langdon/'+tab+'/'+sel.value,'Direct link')+'</p>'}
  sel.onchange=paint
  paint()
 }
 const names={original:'Original 34 selected hosts',clean:'Selected hosts except #45',cut:'Selected hosts except #39 and #45',al:'AL96 labels except #45',alCut:'AL96 except #39 and #45',alRaw:'AL96 except #39',all:'Alston except #45',other:'Alston except #39 and #45',hold:'Alston except #24, #39 and #45',noDorth:'Alston except #31, #32, #39 and #45',without31:'Alston except #31, #39 and #45',without32:'Alston except #32, #39 and #45',noBarite:'All except barite',quartz:'Quartz only',pair:'Dorth Gill pair alone'}
 const pct=v=>(100*v).toFixed(2)+'%'
 const ids=str=>str?str.split(' ').map(i=>lab(i,'#'+i)).join(' '):''
 const intro='<p>Hold Vugg’s reactivated fluorite vein at <b>K/Na 0.1875</b> and <b>Cl/Na 2.5</b> by mass. Can the Alston extracts reproduce both?</p>'
 if(tab==='trial'){
  const options={common:'Both fit',langdon:'First only',dorth:'Second only',outside:'Neither fits'}
  show(intro+'<p>Try two more measurements. These Li/Na and Br/Na values are hypothetical. The recipe supplies neither.</p>'+
   '<div class="ldExamples">'+Object.entries(options).map(([k,l])=>'<button class="inlineButton" data-example="'+k+'">'+l+'</button>').join('')+'</div>'+
   '<div class="ldLegend"><span>━ 1 · Langdon barite included</span><span>┄ 2 · Quartz allowed, no #39</span></div><div id="ldChart"></div>'+[['Li',.002,.026],['Br',.004,.018]].map(([k,a,b])=>'<label class="ldSlider">'+k+'/Na <input id="ld'+k+'" type="range" step="0.0001" min="'+a+'" max="'+b+'"><output id="ld'+k+'Val" for="ld'+k+'"></output></label>').join('')+
   '<label class="ldToggle"><input id="ldHold" type="checkbox"> Withhold West Rigg quartz #24</label><div id="ldRead" aria-live="polite"></div>'+
   '<p>'+lab('24','Why check West Rigg?')+' · '+jump('cases/other','Inspect the 45 alternatives')+'</p>'+
   warn('Both sets omit Settlingstones #45. Shares refer to sodium mass. Feasible blends of bulk leachates cannot establish shared fluids, timing or mixing volumes.')+
   '<p>'+csv('vertices','Section vertices')+' · '+csv('witness','Exact examples')+' · '+go('fells/mix','Original two-ratio test')+'</p>')
  const x=v=>44+(v-.002)*12300,y=v=>203-(v-.004)*13000
  const fraction=v=>{const [n,d=1]=v.split('/');return n/d}
  const cross=(a,b,c)=>(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
  function mixture(r,p){
   for(let i=1;i<r.length-1;i++){
    const tri=[r[0],r[i],r[i+1]],area=cross(...tri)
    const w=tri.map((_,j)=>cross(p,tri[(j+1)%3],tri[(j+2)%3])/area)
    if(Math.min(...w)<-1e-10)continue
    const out={}
    tri.forEach((v,j)=>{
     const shares=v.sodium_weights.split(' ').map(fraction)
     v.samples.split(' ').forEach((id,h)=>out[id]=(out[id]||0)+shares[h]*w[j])
    })
    return Object.entries(out).filter(([k,v])=>v>1e-10)
   }
   return []
  }
  const toggle=$('ldHold'),li=$('ldLi'),br=$('ldBr')
  function render(){
   const p={x:+li.value,y:+br.value},px=x(p.x),py=y(p.y)
   $('ldLiVal').textContent=p.x.toFixed(4)
   $('ldBrVal').textContent=p.y.toFixed(4)
   let svg='<svg viewBox="0 0 364 238" role="img" aria-label="Reachable lithium and bromine per sodium at fixed potassium and chloride ratios. The white point is the proposed measurement.">'
   for(const v of [.002,.008,.014,.020,.026])svg+='<path d="M'+x(v)+' 21V203"/><text x="'+x(v)+'" y="218">'+v.toFixed(3)+'</text>'
   for(const v of [.004,.008,.012,.016,.018])svg+='<path d="M44 '+y(v)+'H339"/><text x="21" y="'+(y(v)+4)+'">'+v.toFixed(3)+'</text>'
   svg+='<text x="190" y="235">Li/Na →</text><text x="24" y="11">Br/Na ↑</text>'
   let html='',count=0
   for(const mode of ['clean',toggle.checked?'hold':'other']){
    const a=mode==='clean',color=a?'#6ce8da':'#ffbf76'
    const ring=s.vertices.filter(t=>t.mode===mode).map(t=>({...t,x:fraction(t.exact_LiNa),y:fraction(t.exact_BrNa)}))
    svg+='<polygon points="'+ring.map(t=>x(t.x)+','+y(t.y)).join(' ')+'" fill="'+color+'" stroke="'+color+'" '+(a?'':'stroke-dasharray="5 3"')+'/>'
    const blend=mixture(ring,p)
    if(blend.length)count++
    html+='<article><b style="color:'+color+'">'+(a?'━ 33 selected · includes Langdon barite #39':'┄ '+ringCount(mode)+' alternatives · excludes #39')+'</b><p>'+(blend.length?'One possible sodium split<br>'+blend.map(([id,v])=>lab(id,'#'+id+' '+((v<.00005)?'under 0.01%':pct(v)))).join(' · '):'Outside this region')+'</p></article>'
   }
   $('ldChart').innerHTML=svg+'<circle cx="'+px+'" cy="'+py+'" r="5" stroke="#09131f" stroke-width="2" fill="white"/></svg>'
   const exact=s.witness.find(t=>+t.LiNa===p.x&&+t.BrNa===p.y)
   $('ldRead').innerHTML='<p><b>'+['Neither set fits','One set fits','Both sets fit'][count]+'</b> · '+(exact?toggle.checked?'Preset with #24 withheld':link('#registers/langdon/trial/'+exact.example,'Preset'):'Slider estimate')+'</p>'+html+
    (toggle.checked?warn('With #24 withheld, the two polygons separate at printed values. Assay uncertainty could change that conclusion.'):'')
  }
  function ringCount(mode){return s.tests.find(t=>t.mode===mode).n}
  function preset(k){
   const t=s.witness.find(t=>t.example===k)||s.witness[0]
   li.value=t.LiNa;br.value=t.BrNa;toggle.checked=false;render()
  }
  $('langdonPanel').querySelectorAll('[data-example]').forEach(el=>el.onclick=()=>preset(el.dataset.example))
  li.oninput=br.oninput=toggle.onchange=render
  $('ldChart').onclick=e=>{
   const svg=$('ldChart').querySelector('svg'),p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())
   li.value=.002+(p.x-44)/12300;br.value=.004+(203-p.y)/13000;render()
  }
  preset(arg)
 }else if(tab==='cases'){
  show(intro+field('Choose a sample set',Object.entries(names),'clean'),k=>{
   const t=s.tests.find(t=>t.mode===k)
   return '<b>'+(+t.reaches?'Reaches both ratios':'Misses the target')+' · '+t.n+' extracts</b>'+
    table([['K/Na at Cl/Na 2.5',t.low+' – '+t.high],['Upper bound · rounding',t.print_upper],['Upper bound · ±1%',t.one_pct_upper]])+
    '<p>Rows at the maximum '+ids(t.at_high)+'</p>'+
    (t.triples?'<p>To meet both targets '+ids(t.share_ids)+' together supply <b>'+pct(t.minimum)+' to '+pct(t.maximum)+'</b> of sodium. '+t.triples+' feasible triples yield '+t.vertices+' vertices.</p>':'')+
    warn('Sensitivity checks vary each assay by half its last printed place or by 1%. Neither is a published error bound.')+
    '<details><summary>Included extracts</summary>'+ids(t.ids)+'</details><p>'+csv('tests','All tests')+' · '+jump('trial','Probe Li and Br')+'</p>'
  })
 }else if(tab==='records'){
  show(field('Bulk extract · 2019',items,'45'),k=>{
   const t=row(k),flags=s.limits.filter(r=>r.id===k),old=s.earlier.find(r=>r.ids.split(' ').includes(k))
   const mineral={F:'fluorite',Q:'quartz',C:'calcite',B:'baryte',S:'sphalerite'}
   return '<b>'+esc(t.site+' · '+t.grid)+'</b><p>'+source+' · '+esc(t.locator)+' · µg/kg as analysed</p>'+
    table([['Na',t.Na],['K',t.K],['Cl',t.Cl],['Li',s.li[k-1]||'—'],['Br',t.Br]])+
    (flags.length?warn(flags.map(r=>r.analyte+' '+r.reported+' below ~'+r.approx_ppb+' ppb').join(' · ')+'. Values kept as printed.'): '<p>No flags among populated fields checked.</p>')+
    '<p>Seven of 443 reported values fall below approximate limits if ppb is by mass. '+link(u.article+'#page=10','Methods · p. 10')+' · '+csv('limits','Field checks')+'</p>'+
    (old?'<article><b>'+esc(old.sample+' · '+old.grid)+'</b><p>'+link(s.earlierURL,'Cann & Banks · Table 2, p. 190')+' · '+esc([...old.hosts].map(h=>mineral[h]).join(', '))+'</p>'+
     (old.wt_pct?'<p>'+esc(mineral[old.salinity_host]+' · '+old.wt_pct+' wt%')+'</p>':'')+
     warn('Provisional text reading. No salinity transferred to the extract. '+old.note)+'<p>'+ids(old.ids)+' · '+csv('earlier','Earlier labels')+'</p></article>':'')+
    '<p>'+jump('grid/'+k,'Compare the grids')+' · '+go('fells/samples/'+k,'Ratios and BritPits')+'</p>'+
    s.solids.filter(r=>r.tr==='2'&&r.id_matches.split(' ').includes(k)).map(r=>jump('hosts/'+r.table+'-'+r.tc,'Solid fluorite · '+r.sample)).join(' ')
  })
 }else if(tab==='grid'){
  show(field('100 m sample square',items,'3'),k=>{
   const c=s.cells[k-1],id=c.nearest.slice(4),m=s.monuments.find(v=>v.number===id),rings=s.windows[k]
   const shape=rings?'<svg viewBox="-350 -350 800 800" role="img" aria-label="North up, 800 metre window. Gold sample square and nearest protected area in teal."><g transform="translate(0 100) scale(1 -1)"><path d="'+rings.map(a=>'M'+a.map(p=>p.join(',')).join('L')+'Z').join('')+'" fill-rule="evenodd" fill="#265955" stroke="#68dac6" stroke-width="3"/><rect width="100" height="100" fill="#ffbc5644" stroke="#ffcb73" stroke-width="6"/></g></svg><p>Gold square · teal designation. North up, 800 m window, simplified for display.</p>':''
   return '<b>'+esc(c.grid+' · '+row(k).site)+'</b>'+shape+
    '<p>Nearest of 257 mapped designations · '+jump('area/'+id,m.name)+'</p>'+
    table([['Gap to square',c.distance_m+' m'],['Intersection',c.area_m2+' m²']])+
    (k==='45'?warn('NY 842 682 in the earlier table is 4 km north of NY 842 642 here. The earlier cell contains BGP-5084. Neither reference was moved.')+map('BGP-5084'):
     ['24','5'].includes(k)?warn('West Rigg quartz and fluorite references differ by 500 m. The earlier table agrees with the fluorite grid.')+ids('5 24'):
     ['14','39'].includes(k)?'<p>'+jump('levels/1841','Check the 50 m gap to the Langdon Moss cut')+'</p>':'')+
    '<p>'+lab(k)+' · '+csv('cells','All intersections')+'</p><small>'+esc(s.credit)+'</small>'
  })
 }else if(tab==='area'){
  show(field('Historic England · candidates reviewed',s.monuments.map(t=>[t.number,t.name+' · '+t.number]),'1015835'),k=>{
   const t=s.monuments.find(r=>r.number===k),inside=s.interior.filter(r=>r.site===t.site),cells=s.cells.filter(r=>r.nearest===t.site&&+r.area_m2)
   return '<b>'+esc(t.name)+'</b><p>'+link(t.source,'List entry '+k)+' · '+esc(t.decision)+'</p>'+
    table([['References',t.references||'—'],['E / N',t.e+' / '+t.n],['Point inside',+t.inside?'Yes':'No'],['Parts',t.parts],['Material',t.material||'—']])+
    (t.basis?'<p>'+esc(t.basis)+'</p>':'')+(t.site?map(t.site):warn('Held outside the mine layer.'))+
    (+t.offset_m?warn('Grid and supplied point differ by '+t.offset_m+' m. Both retained.'):'')+
    (cells.length?'<h4>Intersecting sample squares</h4>'+cells.map(c=>'<p>'+jump('grid/'+c.id,tag(c.id))+' · '+c.area_m2+' m²</p>').join(''):'')+
    (inside.length?'<details><summary>'+inside.length+' BritPits points inside</summary>'+inside.map(r=>'<p>'+esc(r.name)+' · '+map(r.reference)+' · '+r.margin_m+' m inside edge</p>').join('')+'</details>':'')+
    warn('A protected area can span multiple workings. Spatial overlap cannot identify the specimen’s source.')+
    '<p>'+csv('monuments','Title decisions')+' · '+csv('interiors','Point comparisons')+'</p><small>'+esc(s.credit)+' '+bgs+'</small>'
  })
 }else if(tab==='levels'){
  show(field('Dunham · historic working',s.workings.map(t=>[t.site.slice(4),t.name]),'1841'),k=>{
   const t=s.workings.find(r=>r.site==='NPM-'+k)
   return '<b>'+esc(t.name)+'</b><p>'+link(t.url,t.locator)+'</p><p>'+esc(t.basis)+'</p>'+map(t.site)+
    (k==='1841'?warn('The 10 m cell stops 50 m south of the 100 m Langdon sample square. Table 64, column 3 reports loose iron ore. No unit shown in this table. These are solid results.')+
     table(s.iron.map(r=>[r.field,r.moss]))+'<p>'+csv('iron','All three solids')+' · '+jump('grid/39','Langdon barite')+' · '+jump('timing/2','Lateral variation')+'</p>':'')+
    '<p>'+csv('workings','Working references')+'</p><small>'+bgs+'</small>'
  })
 }else if(tab==='hosts'){
  const key=r=>r.table+'-'+r.tc
  show(field('Solid fluorite · table and column',s.solids.filter(r=>r.tr==='2').map(t=>[key(t),t.sample+' · '+key(t)]).concat(s.isotopes.map(t=>['6-'+t.tr,t.sample+' · isotopes · r'+t.tr])),'4-2'),k=>{
   const isotope=s.isotopes.find(r=>'6-'+r.tr===k)
   if(isotope)return '<b>'+esc(isotope.sample+' · ESM 6 · row '+isotope.tr)+'</b>'+
    table([['Nd · mg/kg',isotope.Nd],['Sr · mg/kg',isotope.Sr],['¹⁴³Nd/¹⁴⁴Nd',isotope.Nd143_144+' ± '+isotope.Nd2s],['⁸⁷Sr/⁸⁶Sr',isotope.Sr87_86+' ± '+isotope.Sr2s]])+
    '<p>Thermal ionization · 2σ as printed. Solid fluorite. Extract labels · '+(ids(isotope.id_matches)||'No exact match')+'</p><p>'+source+' · '+csv('isotopes','All isotope rows')+'</p>'
   const rows=s.solids.filter(t=>key(t)===k),t=rows[0],iso=s.isotopes.find(r=>r.sample===t.sample.replace(/ /g,''))
   return '<b>'+esc(t.sample+' · ESM '+t.table+' · column '+t.tc)+'</b>'+
    warn('Solid fluorite and extracted solutions have different analytical bases. A matching sample label cannot resolve a growth band.')+
    '<p>Extract labels · '+(ids(t.id_matches)||'No match')+'</p>'+
    table(rows.map(r=>[r.tr+' · '+r.field,r.printed==='BaO'?'BaO (printed text)':r.printed?r.printed+' '+r.unit:'—']))+
    (iso?jump('hosts/6-'+iso.tr,'View isotope row '+iso.tr):'')+
    '<p>'+source+' · '+csv('solids','Solid fields')+' · '+csv('isotopes','Isotope rows')+'</p>'
  })
 }else if(tab==='timing'){
  show(field('Interpretation and source',s.passages.map((t,i)=>[String(i+1),t.title]),'5'),k=>{
   const t=s.passages[k-1]
   return '<b>'+esc(t.title)+'</b><p>'+esc(t.reading)+'</p><p>'+(t.source==='north'?bgs+' · HTML paragraph '+t.locator:t.source==='ont'?link(s.ont,'Ontoev · PDF p. 4'):link(u.article+'#page='+t.locator,'Kraemer et al. · PDF p. '+t.locator))+'</p>'+
    '<p>'+csv('passages','Passage hashes')+' · '+go('fells/events','Other observations')+'</p>'+
    (k<=4?lab('39'):k<=6?lab('45'):k==='15'?jump('pit','Inspect the figure'):'')
  })
 }else if(tab==='pit'){
  show(field('Ontoev · Fig. 2 · column',s.pit.map(t=>[t.column,t.column+' · '+t.sample+' · '+t.group]),'11'),k=>{
   const t=s.pit[k-1],p=s.pit[10]
   return '<b>'+esc(t.group+' · '+t.sample)+'</b>'+table([['Strokes',t.marked],['Pit 18 · 3/56',p.marked],['Differences',t.vs11||'None']])+
    '<p>'+go('yukon/pit/1','Two Bukuka pit lakes')+' · '+jump('pit/7','Compare 558/56 · vein 3')+' · '+link(s.ont,'Original plate')+' · '+csv('spectrum','182 readings')+'</p>'+
    warn('A blank is an unresolved or absent stroke. The near match differs only in Cd. This graphic cannot fingerprint pit 18 or tie it to the later quartz.')+
    '<h4>Buk-4 · quartz inclusions</h4>'+s.buk.map(r=>'<article><b>'+esc(r.table_row+' · '+r.timing+' · '+r.phase)+'</b><p>'+esc(r.Th_C+' °C Th · '+r.wt_pct_NaCl_eq+' wt% NaCl eq. · '+r.Raman_gas)+'</p></article>').join('')+
    '<p>н.о. · undetermined. '+link(s.redina,'Redina et al. · PDF p. 7')+' · '+jump('timing/15','Sequence')+'</p>'
  })
 }
}
