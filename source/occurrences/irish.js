// GSI survey scope, deposit evidence and mine-water observations stay distinct.
const irishMines=[['Navan','10079610'],['Lisheen','COM00729.00'],['Galmoy','COM00439.00'],['Tynagh','10073082'],['Silvermines','10073081']]
function irishOutline(detail,data){
 const [,,,,,x,y,,rings,links]=detail
 const pairs=rings.flat(),xs=pairs.map(v=>v[0]),ys=pairs.map(v=>v[1])
 const low=Math.min(...xs),high=Math.max(...ys)
 const w=Math.max(...xs)-low,h=high-Math.min(...ys)
 const scale=Math.min(280/w,157/h)
 const pt=(a,b)=>[160+scale*(a-low-w/2),90+scale*(high-b-h/2)]
 const dot=(a,b,col,r)=>{const [cx,cy]=pt(a,b);return '<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" stroke="#061420" fill="'+col+'"/>'}
 const targets=links.filter(k=>k[1]==='Inside')
 const bar=10**Math.floor(Math.log10(80/(scale*10)))
 const len=bar*scale*10
 return '<svg id="irShape" viewBox="0 0 320 210" role="img" aria-label="Survey outline, north up, with its reference point and any interior listings">'+
  rings.map(r=>'<polygon fill="#145667" stroke="#73eada" stroke-width="1.8" points="'+r.map(([a,b])=>pt(a,b).map(v=>v.toFixed(2)).join(',')).join(' ')+'"/>').join('')+
  dot(0,0,'white',5)+targets.map(([k])=>{
   const a=data.regional[k].irish
   return dot(10*(a[5]-x),10*(a[6]-y),k.startsWith('IEQ')?'#ffbb5d':'#bba5ff',4)
  }).join('')+
  '<path d="M14 188v6h'+len+'v-6" fill="none" stroke="#fff" stroke-width="2"/><text x="'+(24+len)+'" y="198" font-size="15" fill="white">'+Number(bar.toFixed(2))+' m</text><text x="274" y="198" font-size="15" fill="#b1cbda">N ↑</text></svg>'+
  '<small>White · interior reference'+(targets.some(t=>t[0].startsWith('IEQ'))?' · amber directory':'')+(targets.some(t=>t[0].startsWith('IAP'))?' · violet survey point':'')+'. Markers can overlap.</small>'
}
function irishCard(id,v,data){
 const s=irishStudy
 const btn=(k,t)=>'<button class="mineAction" type="button" data-sh="ireland/'+k+'">'+esc(t)+' ↗</button>'
 const wrap=t=>'<section class="pyr irCard">'+t+'</section>'
 if(id==='KUK-1')return wrap('<b class="pyrLead">What water was sampled?</b><p>Chechel measured waters near disturbed mines. The Bukuka ranges do not identify pit 18.</p>'+btn('water','Compare six deposits'))
 const mine=irishMines.findIndex(([,key])=>key===id)
 if(mine!==-1)return wrap('<b class="pyrLead">Gas trapped in sulfides</b><p>Deposit-level evidence. The specimen locations cannot be recovered from this pin.</p>'+btn('helium/'+(mine+1),'Helium · '+irishMines[mine][0])+(mine===0?btn('growth','Navan · vein sequence')+btn('readings','Inspect inclusion rows'):''))
 const t=v?.irish
 if(!t)return ''
 const [period,source,ref,minloc,basis,x,y,area,rings,links]=t
 const dir=id.startsWith('IEQ')
 let html='<b class="pyrLead">'+(dir?'2014 directory':area?'Mapped area · '+fmt(Math.round(area))+' m²':'Survey point · ID '+ref)+'</b>'+
  (minloc!==''?'<small>MINLOCNO '+esc(String(minloc))+'</small>':'')
 if(area)html+=irishOutline(t,data)
 if(id in s.misses)html+='<p class="irWarn">'+(s.misses[id]?'The coarse border places the point in Northern Ireland.':'No interior match on the coarse world map.')+' GSI coordinates retained.</p>'
 if(!dir)html+='<p>'+esc(period||'Period unspecified')+'</p><small>'+esc(source||'GSI · Aggregate Potential Mapping')+'</small>'+
  '<p>'+esc(basis||'No material assigned in this review.')+'</p><small>Source period and material labels do not establish current extraction or a saleable product.</small>'
 html+='<p>Irish Transverse Mercator<br>'+x.toFixed(2)+' E · '+y.toFixed(2)+' N</p>'
 if(links.length)html+='<b>'+links.length+' spatial comparison'+(links.length===1?'':'s')+'</b><small>Geometry alone cannot establish identity.</small>'+
  links.map(([key,test,m,name])=>'<button type="button" class="mineAction" data-pyr="'+key+'">'+esc(key+' · '+name)+' ↗</button><small>'+
   (test==='Inside'?'Point inside outline · '+m+' m from edge':test==='Identical geometry'?'Same geometry · check type and period separately':test+' · '+m+' m')+'</small>').join('')
 return wrap(html+btn('links','Compare the surveys')+link('https://data.gov.ie/dataset/aggregate-potential-mapping-ireland-roi-itm','Geological Survey Ireland')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0'))
}

function irishView(focus,{go,repo,pick}){
 const s=irishStudy,root=$('shBody')
 const [tab='links',arg]=focus?focus.split('/'):['links']
 const route=(k,t,on=false)=>go('ireland/'+k,t,on)
 const jump=(k,t)=>go('map/'+k,t)
 const pdf=(k,n,t)=>link(s.urls[k]+'#page='+n,t)
 const csv=(k,t)=>link(repo+'Irish-'+k+'.csv',t)
 const nav='<section id="irishPanel"><h3>Evidence by source</h3><nav class="irTabs">'+
  Object.entries({links:'Irish surveys',gaps:'38 gaps',growth:'Navan veins',readings:'132 inclusions',plots:'Plot audit',means:'Audit means',helium:'Sulfide gases',water:'Bukuka waters'}).map(([k,t])=>route(k,t,tab===k)).join('')+'</nav>'
 const table=(a)=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const warn=t=>t?'<p class="irWarn">'+esc(t)+'</p>':''
 const article=(t,v)=>'<article><b>'+esc(t)+'</b><p>'+v+'</p></article>'
 const field=(v,label,pairs,selected)=>'<div class="irSelect">'+pick(v,label,pairs,selected)+'</div><div id="irResult"></div>'
 const set=html=>{root.innerHTML=nav+html+'</section>'}
 const selector=(id,cb)=>{const el=$(id);el.onchange=()=>$('irResult').innerHTML=cb(el.value);el.onchange()}
 const url=(r,t)=>link(r.url,t+' · PDF '+r.pdf)
 const short=r=>r.sample+' · '+(r.host||'host blank')
 if(tab==='links'){
  set('<h3>Which records describe the same ground?</h3><p>GSI mapped 18,547 areas and 6,007 points retained here. Its 2014 directory separately identifies 211 sites. Only five directory reference points fall inside a retained outline.</p>'+
   article('Dillonsdown · same place name',jump('IAA-1249','Inspect the outline')+' · '+jump('IEQ-103','Directory entry')+'<br>The directory lies 40.389 m inside the mapped edge. The other survey point is only 0.282 m inside. Neither distance defines the limits of a working.')+
   article('Same outline · two labels',jump('IAA-4794','Pit')+' · '+jump('IAA-15159','Quarry')+'<br>Three pairs have identical geometry but different types. Do not infer a change in extraction from overlapping symbols.')+
   article('Historical water evidence',jump('IAA-17887','Drinagh South')+' · '+jump('IAA-19875','Sligo spring')+'<br>The survey reports water at these workings. It gives no present water level.')+
   '<h3>228 records held for review</h3>'+table(s.holds.filter(x=>x[0]!=='Mapped'))+
   '<p>The coarse world layer misses 209 positions and assigns 26 to Northern Ireland. Original positions remain visible.</p>'+
   csv('register','All decisions')+' · '+csv('shapes','Survey outlines')+' · '+csv('links','401 spatial checks')+' · '+csv('sources','55 inputs')+
   '<p>© Geological Survey Ireland · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'. Positions transformed, screened and compared. Historical maps include Ordnance Survey of Ireland sources.</p>')
 }else if(tab==='gaps'){
  const a=s.gaps.filter(r=>r.open)
  set('<h3>Which footprints still need an inventory record?</h3><p>Among 96 Maus land outlines assigned to Ireland, 69 previously lacked both a public position and a tested overlap with Tang &amp; Werner. The new survey puts a reference in 31 of them.</p>'+
   field('irGap','38 remaining · largest first',a.map(t=>[t.id,t.id+' · '+Number(t.km2).toFixed(3)+' km²']),a[0].id)+
   '<small>Distances run between display points, not polygon edges. A footprint can include spoil, water or plant. The nearest reference may be unrelated.</small>'+
   csv('gaps','Compare all 96 outlines'))
  selector('irGap',k=>{
   const r=a.find(t=>t.id===k)
   return article(r.id+' · '+r.lat+'°, '+r.lon+'°',jump(r.id,'Open satellite footprint')+
    '<br>Nearest retained GSI survey or directory reference · '+fmt(Math.round(r.reference_m))+' m<br>'+jump(r.nearest_gsi,'Inspect '+r.nearest_gsi))+
    '<p>Look for a dated extraction plan and compare the excavation edge before linking the two.</p>'
  })
 }else if(tab==='growth'){
  set('<h3>Which generation held the water?</h3><p>Convery (2017) describes four vein stages after dolomitisation in N01001-4. The measured inclusions carry no stage identifier.</p>'+
   '<ol class="irStages"><li>Coarse calcite rimmed by opaque minerals</li><li>Opaque veins locally cut the first stage</li><li>Barren calcite cuts both earlier stages</li><li>Fibrous calcite overprints stage three</li></ol>'+
   pdf('convery',225,'Section and description · p. 209')+
   warn('The appendix has eight rows under N01001-4 with a blank host. The summary says N01001-1. Both identifiers occur at different depths.')+
   article('Does the figure resolve the host?','All eight pairs appear under N01001-4 in a calcite plot. This supports calcite without specifying which generation. '+route('plots/106','Check Figure 6.12'))+
   route('readings/'+s.inc.find(r=>r.sample==='N01001-4').id,'See the eight rows')+' · '+jump('10079610','Navan district')+
   s.evidence.filter(t=>[195,196,198].includes(t.pdf)).map(t=>article(t.locator,esc(t.observation)+'<br>'+esc(t.limit)+'<br>'+url(t,'Read section'))).join('')+csv('evidence','Evidence and limits'))
 }else if(tab==='plots'){
  const rows=s.inc.filter(t=>t.Th_C!=='N/A')
  const series=k=>s.plots.filter(p=>p.id===k)
  const page=k=>+k>=96?121:+k>=84?126:123
  const name={121:'C · Fig. 6.12',123:'A1 · Fig. 6.15',126:'A2 · Fig. 6.18'}
  set('<h3>Which readings made it into the figures?</h3><p>112 plotted symbols match 105 of 115 rows with temperatures. Select an appendix row or a point to compare. The 17 rows without temperatures stay in the appendix.</p>'+
   field('irDot','Table 10.4 · row and sample',rows.map(r=>[r.id,r.id+' · '+r.sample+' · '+series(r.id).length+(series(r.id).length===1?' mark':' marks')]),rows.some(t=>t.id===arg)?arg:'106')+
   '<p>Positions come from appendix values. Match the centre of each PDF symbol to a single row within 0.5 °C and 0.05 wt% NaCl. These limits describe drawing precision, not analytical error.</p>'+
   csv('plots','All symbol positions')+' · '+csv('inclusions','Appendix'))
  selector('irDot',id=>{
   const r=s.inc[Number(id)-1],n=page(id),marks=series(id),group=rows.filter(t=>page(t.id)===n)
   const x=v=>32+10*Number(v),y=v=>182-.64*Number(v)
   const line=(a,b,c,d)=>'<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke="#22424f"/>'
   const label=(a,b,t,anchor='middle')=>'<text x="'+a+'" y="'+b+'" text-anchor="'+anchor+'" fill="#bdcfdf" font-size="10">'+t+'</text>'
   const dot=t=>{
    const count=series(t.id).length
    return '<circle data-row="'+t.id+'" cx="'+x(t.salt)+'" cy="'+y(t.Th_C)+'" r="'+(count===2?4.6:3.3)+'" fill="'+(count===0?'#081823':count===1?'#64dfcb':'#f7b65b')+'" stroke="'+(count===0?'#f9b96b':'#061721')+'"><title>Row '+t.id+' · '+t.sample+' · '+t.Th_C+' °C · '+t.salt+' wt%</title></circle>'
   }
   const chart='<svg id="irPlot" viewBox="0 0 300 220" role="img" aria-label="Homogenisation temperature against salinity, '+name[n]+'. Selected row '+id+'.">'+
    label(8,12,'Th (°C)','start')+[0,50,100,150,200,250].map(v=>line(32,y(v),282,y(v))+label(26,y(v)+3,v,'end')).join('')+
    [0,5,10,15,20,25].map(v=>line(x(v),22,x(v),182)+label(x(v),196,v)).join('')+label(157,212,'Salinity (wt% NaCl)')+
    group.map(dot).join('')+'<circle cx="'+x(r.salt)+'" cy="'+y(r.Th_C)+'" r="8" fill="none" stroke="#fff" stroke-width="1.8" pointer-events="none"/></svg>'
   const note=n===121?'Figure 6.12 identifies a calcite population. It supports calcite for all 15 blank host cells. No stage is indicated.':
    n===126?'Five red symbols support N01579-2. The caption says calcite, as does the appendix. Table 6.7 says dolomite. Page 109 says N01579-3, but p. 111 returns to N01579-2.':
    'Seven pairs appear twice under different labels. Eight calcite rows from N02230-7 have no counterpart. Both quartz temperatures exceed the original 180 °C axis.'
   return '<h3>'+name[n]+' · '+group.filter(t=>series(t.id).length).length+' of '+group.length+' rows matched</h3>'+chart+
    '<small>Mint · one symbol &nbsp; Gold · two &nbsp; Hollow · no match<br>White ring · selected appendix row</small>'+
    article('Row '+id+' · '+short(r),r.Th_C+' °C · '+r.salt+' wt% NaCl<br>'+route('readings/'+id,'Inspect row')+' · '+pdf('convery',n,'Original plot'))+
    marks.map(m=>article(m.series+' · symbol '+m.ordinal,'Centre · '+m.x_pt+', '+m.y_pt+' pt from upper left<br>Plot minus table · '+m.delta_Th_C+' °C, '+m.delta_salt+' wt%')).join('')+
    warn(note)+(n===123?route('readings/45','Saddle dolomite')+' · '+pdf('convery',198,'Vein sequence'):n===126?pdf('convery',127,'Interpretation'):route('growth','Inspect four stages'))+
    '<p>'+link('#registers/ireland/plots/'+id,'Link to this comparison')+'</p>'
  })
  $('irResult').onclick=e=>{
   const p=e.target.closest('#irPlot [data-row]')
   if(p){$('irDot').value=p.dataset.row;$('irDot').onchange()}
  }
 }else if(tab==='readings'){
  set('<h3>Navan · one appendix row at a time</h3><p>132 printed rows, 115 with a homogenisation temperature. The text counts 133 inclusions. The missing monophase entry remains unresolved.</p>'+
   field('irCell','Appendix 10.5 · Table 10.4',s.inc.map(r=>[r.id,r.id+' · '+short(r)]),arg||'1')+
   '<p>'+pdf('convery',64,'Methods')+' · '+pdf('convery',66,'Counts and equation')+' · '+csv('inclusions','All cells')+'</p>')
  selector('irCell',id=>{
   const r=s.inc[Number(id)-1]
   const temp=(v,e)=>v+(e&&e!=='N/A'?' ± '+e:(e?' · error N/A':''))
   return article(short(r),r.from_m+'–'+r.to_m+' m in the sample register · '+pdf('convery',r.register_pdf,'Row '+r.register_row))+
    warn(r.block)+(r.sample==='N01579-2'?warn('Appendix · calcite. Summary · dolomite. Figure and p. 111 · N01579-2. Page 109 · N01579-3. The sample register contains both suffixes.'): '')+
    table([['Th (°C)',temp(r.Th_C,r.Th_error)],['Salinity (wt% NaCl eq.)',r.salt],['Freezing (°C)',r.freeze_C],['Eutectic (°C)',temp(r.Te_C,r.Te_error)],['Final ice (°C)',r.ice_C]])+
    warn(r.screen)+url(r,'Grid row '+r.grid_row)+' · '+link('#registers/ireland/readings/'+id,'Link to row')+
    (r.Th_C!=='N/A'?'<p>'+route('plots/'+id,'Check the plotted symbols')+'</p>':'')+
    '<h3>Check the calculation</h3>'+
    (r.ice_from_freeze?'<p>Applying 0.5535 × freezing temperature + 22.2 gives '+r.ice_from_freeze+' °C. The table does not flag which ice temperatures were inferred.</p>':'')+
    (r.pure_NaCl?'<p>A binary NaCl comparison gives <strong>'+r.pure_NaCl+' wt%</strong>. Printed minus calculated · '+r.printed_minus_model+' percentage points.</p>':'<p>Calculation withheld for a positive ice value. The printed sign is retained.</p>')+
    '<small>Use ice depression θ in °C. '+link(s.urls.ice,'Lille equation')+' · 1.78θ − 0.0442θ² + 0.0005572θ³. Other chlorides complicate the comparison. This does not correct the original data or determine a recipe.</small>'
  })
 }else if(tab==='means'){
  set('<h3>Do the appendix rows reproduce the means?</h3><p>Match only the printed sample and host. Compare arithmetic means at half the last displayed tenth. Leave unmatched cells empty.</p>'+
   field('irMean','Select summary',s.summary.map((r,i)=>[String(i),short(r)]),'1')+
   '<p>'+csv('comparison','All fifteen comparisons')+' · '+csv('summaries','Printed ranges')+'</p>')
  selector('irMean',i=>{
   const r=s.summary[i],a=r.row_ids.split(' ').filter(Boolean)
   return warn(r.note)+table([['Printed range (°C)',r.range_C],['Printed mean (°C)',r.mean_C],['Appendix mean (°C)',r.appendix_mean_C||'—'],['Salinity range',r.range_salt],['Printed mean (wt%)',r.mean_salt],['Appendix mean (wt%)',r.appendix_mean_salt||'—']])+
    url(r,'Summary row '+r.row)+'<p>'+a.length+' exact sample and host matches</p>'+
    a.map(k=>{const t=s.inc[Number(k)-1];return '<div class="irValues">'+route('readings/'+k,'Row '+k)+'<span>'+t.Th_C+' °C</span><span>'+t.salt+' wt%</span></div>'}).join('')
  })
 }else if(tab==='helium'){
  const i=Number(arg||1)-1
  const [name,id]=irishMines[i]
  const a=s.gas.filter(r=>r.deposit===name)
  set('<h3>Helium in crushed sulfides</h3><nav class="irTabs">'+irishMines.map(([k],j)=>route('helium/'+(j+1),k,i===j)).join('')+'</nav>'+
   '<p>Davidheiser-Kroll (2014) · 20 specimens and two repeat crushes. Gas extracted in vacuum and analysed by MAP 215-50. Sulfur was measured separately on the residual solids.</p>'+
   jump(id,name+' on globe')+' · '+pdf('kroll',97,'Methods')+' · '+pdf('kroll',107,'Table 3.1')+
   (i===3?warn('Museum samples with general provenance only.'):i===4?warn('Table 3-A2 differs on the IRHe-19 location and the IRHe-23 host label.'): '')+
   '<h3>³He/⁴He · atmosphere corrected, R/Ra</h3><div class="irHelium">'+a.map(r=>'<div><span>'+r.sample+'</span><span><em style="width:'+Number(r.R_Ra)/0.22*100+'%"></em></span><span>'+r.R_Ra+'</span></div>').join('')+'</div>'+
   field('irGas','Table 3.1 · select analysis',a.map(r=>[r.sample,r.sample+(r.recrush==='yes'?' · repeat crush':'')]),a[0].sample)+
   '<p>n.d. and printed zeros remain distinct. No concentration unit was added to the ²⁰Ne column.</p>'+
   pdf('kroll',113,'Check appendix')+' · '+csv('helium','Gas readings'))
  selector('irGas',k=>{
   const r=a.find(t=>t.sample===k)
   return table([['Host',r.host==='gal'?'Galena':'Marcasite'],['Source code',r.collection],['Location field',r.location==='"'?'Ditto mark':r.location||'Blank'],['⁴He (10⁻⁶ cc/g)',r.He4_1e_minus6_cc_per_g],['R/Ra ± σ',r.R_Ra+' ± '+r.sigma],['⁴He/²⁰Ne',r.He4_Ne20],['²⁰Ne',r.Ne20_as_printed],['Solid δ³⁴S',r.solid_delta34S]])
  })
 }else if(tab==='water'){
  set('<h3>Bukuka · what was actually sampled?</h3><p>Chechel (2022) sampled 34 waters across six mining areas, including drainage, pits and tailings. The ranges group waters by deposit. The source gives no pit number for these values.</p>'+
   warn('These are environmental waters. Neither a connection to pit 18 nor the composition of a trapped ore fluid follows.')+
   field('irWater','Table 1 · deposit',[['BK','Bukuka'],['BL','Belukha'],['AG','Antonova Gora'],['BG','Bom-Gorkhon'],['SP','Spokoynoe'],['DD','Dedovogorskoe']],'BK')+
   '<p>Ion sum is in mg/L. It cannot be read as wt% NaCl equivalent. Ranges may come from different samples.</p>'+
   pdf('bukwater',3,'Table 1 · p. 110')+' · '+csv('waters','All 78 ranges')+' · '+jump('KUK-1','Bukuka')+' · '+go('chita/archive','Pit 18 archive'))
  selector('irWater',k=>table(s.water.filter(r=>r.code===k).map(r=>[r.field.replace('_',' '),r.range+(r.unit==='pH'?'':' '+r.unit)])))
 }
}
