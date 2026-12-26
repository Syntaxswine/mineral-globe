// Field markers and analytical populations have different scopes and no site join.
const caribbeanView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const csv=(...keys)=>'<small>'+keys.map(k=>link(repo+'Vugg-Caribbean-'+k+'.csv',k+' CSV')).join(' · ')+'</small>'
 const button=(k,t,on=false)=>'<button class="inlineButton" data-carib="'+esc(k)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(t)+'</button>'
 const card=k=>button(k,'Open Caribbean evidence ↗')
 const ref=r=>link(r.url,r.page?'PDF '+r.page+' ↗':'Source ↗')
 const pages={estates:'St Kitts & Nevis',land:'Quarry maps',valley:'Montserrat',brines:'Brines'}
 const css=`<style>
 #caPanel{font-size:14px;line-height:1.45;overflow-wrap:anywhere}
 #caPanel nav,#caPanel .caRow{display:flex;flex-wrap:wrap;gap:0 15px;margin:5px 0}
 #caPanel .inlineButton{padding:7px 0;text-align:left}
 #caPanel h3{font-size:18px;letter-spacing:0;color:#f8e0b7;text-transform:none;margin:14px 0 6px}
 #caPanel [aria-pressed=true],#caPanel strong,#caPanel summary{color:#ffd393}
 #caPanel summary{cursor:pointer;padding:7px 0}
 #caPanel small{display:block;color:#bbced6;margin:4px 0 9px;font-size:12px}
 #caPanel a{color:#9ae0d4}
 #caPanel p{margin:5px 0 9px}
 #caPanel article{padding:8px 0 3px;border-top:1px solid #3a515b}
 #caPanel svg{stroke:none;display:block;width:100%;height:auto;max-width:520px;margin:7px auto;background:#091921;border-radius:9px}
 #caPanel svg text{font:11px system-ui;fill:#d3e1e7;stroke:none;letter-spacing:0}
 #caPanel .caVal{color:#99dfce;font-variant-numeric:tabular-nums}
 #caPanel .caNote{border-left:2px solid #65a396;padding:0 11px;margin:9px 0}
 #caPanel .caChem{display:grid;gap:6px;grid-template-columns:repeat(auto-fit,minmax(137px,1fr))}
 #caPanel .caChem div{background:#0b1c26;padding:6px 9px;border-radius:5px}
 #caPanel .caChem small{margin:2px 0}
 </style>`
 const notes=(d,area)=>d.evidence.filter(r=>r.area===area).map(r=>'<article><strong>'+esc(r.locator)+'</strong> · '+ref(r)+
  '<p>'+esc(r.note)+'</p><small>'+esc(r.limit)+'</small></article>').join('')
 const detail=(t,s)=>'<details><summary>'+esc(t)+'</summary>'+s+'</details>'
 const coords=r=>r.lat+'° N · '+Math.abs(r.lon)+'° W'
 function inspect(d,k){
  const r=d.sites.find(r=>r.site===k)
  const a=k.startsWith('SKN')?d.symbols.filter(t=>t.site===k):[r]
  return '<h3>'+esc(r.name)+'</h3><small>'+esc(r.status+' · '+(r.material||'material unknown'))+' · '+ref(r)+'</small>'+
   a.map((t,i)=>'<div class="caNote"><p>'+esc(t.scope)+'</p><div class="caVal">'+coords(t)+'</div>'+
    '<small>'+esc(t.locator)+'</small>'+button('point/'+k+'/'+(i+1),'Show '+(a.length===2?['western','eastern'][i]+' mark':'on globe')+' ↗')+'</div>').join('')
 }
 function estates(d,k){
  const code=k.startsWith('SKN')?k:'SKN-10'
  const marks=d.symbols.filter(r=>r.site)
  const graph='<svg viewBox="0 0 346 152" role="img" aria-label="Two survey panels. Gold rings mark selection. Closed workings are hollow.">'+
   '<path d="M174 12v128" stroke="#365364"/><text x="12" y="19">St Kitts</text><text x="190" y="19">Nevis</text>'+
   marks.map(r=>{
    const x=r.x<736?13+r.x*.226:192+(r.x-860)*.345,y=r.x<736?34+(r.y-200)*.245:31+(r.y-300)*.32
    return '<g transform="translate('+x+' '+y+')">'+(r.site===code?'<circle r="8" fill="none" stroke="#ffd393"/>':'')+
     '<circle r="3" fill="'+(r.status.startsWith('Closed')?'none':'#89d7c6')+'" stroke="#89d7c6"/></g>'
   }).join('')+'<text x="13" y="133">Belle Tete on west coast</text><text x="192" y="145">Indian Castle pair</text></svg>'
  const qty=r=>'<article><strong>'+esc(r.label)+'</strong> · '+ref(r)+'<div class="caVal">'+r.yd3_yr.toLocaleString('en-US')+' yd³/yr · '+esc(r.material)+'</div><small>'+esc(r.balance+' · '+r.locator+' · '+r.scope)+'</small></article>'
  return '<h3>Who worked Indian Castle?</h3><p>Wood’s overview names Brookes at 1 and Mills at 2. The field chapters and the Nevis balance reverse them. Your selection preserves the two marks together.</p>'+
   graph+'<small>November 2021 survey · independent panels, different scales. Closed marks are hollow. Allow hundreds of metres. '+ref(marks[0])+'</small>'+
   '<div class="caRow">'+d.sites.filter(r=>r.country==='KN').map(r=>button(r.site,r.name.split(' ·')[0],r.site===code)).join('')+'</div>'+
   inspect(d,code)+d.supply.filter(r=>r.site===code).map(qty).join('')+
   detail('Inspect both annual supply balances','<p>Selected quarry-related supply cells. The 3,360 yd³/yr of Indian Castle stone in the St Kitts balance could duplicate Nevis supply. No cross-island sum is calculated.</p>'+d.supply.map(qty).join(''))+
   detail('Four prospects held off the globe',d.symbols.filter(r=>!r.site).map(r=>'<article>'+esc(r.name+' · '+r.locator)+'</article>').join(''))+
   '<h3>Check the attributions</h3>'+notes(d,'KN')+csv('sites','symbols','supply','shore','evidence')
 }
 function land(d,k){
  const code=k.startsWith('CLQ')?k:'CLQ-4',patch=d.patches.find(r=>r.site===code)
  const labels={GD:'Grenada',VC:'Saint Vincent',LC:'Saint Lucia'}
  return '<h3>Read the quarry colour</h3><p>The 2015 CHARIM maps show 22 areas in the ochre quarry class. One operation can span several patches. The maps give no operator list and omit smaller islands.</p>'+
    Object.entries(labels).map(([cc,label])=>'<div class="caRow"><strong style="align-self:center">'+label+'</strong>'+
     d.patches.filter(r=>r.site&&r.country===cc).map(r=>button(r.site,String(r.rank),r.site===code)).join('')+'</div>').join('')+
    '<small>Numbers rank connected colour patches by matching pixels within each map. Missing ranks are held for review.</small>'+
    inspect(d,code)+'<p class="caVal">'+patch.pixels.toLocaleString('en-US')+' matching pixels · '+patch.width+' × '+patch.height+' map raster</p>'+
    '<small>Map shading changes the colour. JPEG compression breaks up the edges. Pixel counts describe the printed patch and give no surveyed area.</small>'+
    notes(d,patch.country)+detail('Ten held colour matches',d.patches.filter(r=>!r.site).map(r=>'<article>'+esc(r.country+' '+r.rank+' · '+r.decision)+'<small>'+r.x+', '+r.y+' px · '+ref(r)+'</small></article>').join(''))+
    csv('patches','sites','evidence')
 }
 function valley(d){
  return '<h3>Where did the sand come from?</h3><p>In 2020 four companies mined Lower Belham Valley. The prominent red area in Figure 35 shows a proposed loading zone farther upstream.</p>'+
   inspect(d,'MSA-1')+notes(d,'MS')+'<h3>A different sample history</h3><p>Quartz in the MON-1 geothermal core records hot brines beneath the island. These samples have no established link to sand mining.</p>'+
   button('brines','Inspect the inclusion chemistry ↗')+csv('sites','evidence')
 }

 // Blundy et al. §6.3 ¶2. Verify the transcription against the archive in check_caribbean.sources.
 const proseWtPct={Cu:0.24,Zn:0.27,Pb:0.05}
 function maxima(d){
  return '<div class="caNote" id="caMax"><strong>Table and text disagree</strong><p>Highest Montserrat group means in Table 1 compared with the limits stated in '+link('https://pmc.ncbi.nlm.nih.gov/articles/PMC8242841/#s6c','§6.3, paragraph 2')+'.</p>'+
   Object.entries(proseWtPct).map(([el,pct])=>{
    const peak=d.chemistry.filter(r=>r.place==='Montserrat'&&r.element===el&&r.ppm!=='')
      .reduce((a,b)=>Number(a.ppm)>Number(b.ppm)?a:b)
    return '<p><span class="caVal">'+el+' · '+peak.ppm+' ppm</span> ('+esc(peak.sample)+') · text '+Math.round(pct*10000)+' ppm</p>'
   }).join('')+'<small>Text wt% × 10,000 gives ppm. The plot uses the table. Individual analytical files would help resolve the difference.</small></div>'
 }
 function brines(d,k){
  const sets=d.populations.slice(0,7)
  const site=sets.find(r=>r.sample===k.split('/')[1])||sets[0]
  const values=s=>d.chemistry.filter(r=>r.sample===s)
  const cu=r=>values(r.sample).find(v=>v.element==='Cu')
  const x=v=>107+Math.log10(v)*55
  const graph='<svg viewBox="0 0 344 205" role="img" aria-label="Copper in seven quartz inclusion populations on a logarithmic ppm scale">'+
   [1,10,100,1000,10000].map(v=>'<path d="M'+x(v)+' 25v165" stroke="#284351"/><text x="'+(x(v)-12)+'" y="17">'+v+'</text>').join('')+
   '<text x="11" y="17">Cu · ppm</text>'+sets.map((r,i)=>{
    const y=38+23*i,col=r===site?'#ffcb86':'#89d7c6',value=Number(cu(r).ppm)
    return '<g transform="translate(0 '+y+')"><text x="11" y="4" style="fill:'+col+'">'+esc(r.sample)+'</text>'+
     '<path d="M107 0H'+x(value)+'" stroke="'+col+'" opacity=".55"/><circle cx="'+x(value)+'" r="4" fill="'+col+'"/>'+
     '<text x="'+(x(value)+7)+'" y="4">'+value+'</text></g>'
   }).join('')+'</svg>'
  const panel=site.sample
  return '<h3>One core, different trapped waters</h3><p>The Montserrat MSV01 quartz sample has three reported fluid populations. Their copper summaries range from 6.2 to 2,700 ppm. No sequence follows from their order in the table.</p>'+
   maxima(d)+graph+'<small>Copper · logarithmic scale. Four Montserrat populations and three Italian comparisons. Select a population below.</small>'+
   '<div class="caRow">'+sets.map(r=>button('sample/'+r.sample,r.sample,r===site)).join('')+'</div>'+
   '<div id="caSample"><h3>'+esc(site.place+' · '+panel)+'</h3><p>'+esc(site.core+' · '+site.depth+' · well '+site.well)+'</p>'+
   '<p class="caVal">'+site.wt_pct+' wt% NaCl eq · '+site.homogenization_C.replace(/[gh]/g,'')+' °C homogenization</p>'+
   '<small>Halite disappearance '+site.halite_C.replace('e','')+' °C · bubble disappearance '+site.bubble_C+' °C · '+site.n+' microthermometry to LA-ICPMS counts</small>'+
   (site.homogenization_C.endsWith('g')?'<p>Homogenization by halite disappearance in some inclusions. Trapping at halite saturation and pressure fluctuations are both considered.</p>':'')+
   (panel==='MSV01-HB'?'<p class="caNote">Table 1 prints MSV01-HB. Figure S1 and the results use MSV01-B. The 41–54 wt% interval agrees. The label remains unresolved.</p>':'')+
   (panel==='Rad26-M'?'<p class="caNote">Some inclusions ruptured before homogenization. The high end is open. Potassium has irregular digit spacing and is left unparsed.</p>':'')+
   '<div class="caChem">'+values(panel).map(v=>'<div><strong>'+v.element+'</strong> · '+esc(v.ppm?v.ppm+' ± '+v.sd_ppm:v.raw_ppm)+
    '<small>'+esc(v.ppm?'ppm · 1 SD':v.kind)+'</small></div>').join('')+'</div>'+
   '<p>'+link(site.url,'Blundy et al. · Table 1')+' · '+link(site.figure_url,'Figure S1 · '+site.figure_label)+'</p></div>'+
   '<h3>What the analyses establish</h3><p>In Montserrat, small quartz crystals filled pores in tuff. In Italy, the quartz comes from granite. Figure 4 shows trapping along apparent growth boundaries and in later fractures. Many trails lack a secure generation.</p>'+
   '<p>The Bristol heating stage recorded transitions. The SALTY estimate from halite dissolution was used in calibrating laser analyses at the Open University. The authors corrected salt estimates for K and Fe. A complete starting recipe cannot be read from these values.</p>'+
   detail('Kakkonda · estimates kept separate', '<p>Several reconstructed concentrations span both depths in a single cell. Copper is estimated from images. The comparison uses no Japanese LA-ICPMS value from these columns.</p>'+
    d.chemistry.filter(r=>r.place==='Kakkonda').map(r=>'<article><strong>'+esc(r.sample+' · '+r.element)+'</strong> · '+esc(r.raw_ppm)+' ppm<small>'+esc(r.kind+' · '+r.locator)+'</small></article>').join(''))+
   csv('populations','chemistry')
 }
 function open(data,k,jump,back){
  const tab=k.startsWith('CLQ-')?'land':k.startsWith('MSA-')?'valley':k.startsWith('sample/')?'brines':pages[k]?k:'estates'
  display('Eastern Caribbean',css+'<section id="caPanel">'+button('back','← Mine directory')+
   '<nav aria-label="Caribbean evidence">'+Object.entries(pages).map(([s,t])=>button(s,t,s===tab)).join('')+'</nav>'+
   ({land,estates,valley,brines})[tab](data.caribbean,k)+'<small>'+link(repo+'Vugg-methods.md#eastern-caribbean','Sources and methods')+'</small></section>')
  if(k.startsWith('sample/'))$('caSample').scrollIntoView({block:'center'})
  $('caPanel').onclick=e=>{
   const v=e.target.closest('[data-carib]')?.dataset.carib
   if(!v)return
   if(v==='back')return back()
   if(v.startsWith('point/')){
    const [,id,n]=v.split('/')
    return jump(id,false,Number(n))
   }
   open(data,v,jump,back)
  }
 }
 return {open,card}
})()
