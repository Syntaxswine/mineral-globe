// Keep working identity, island-level chemistry and regional abstracts separate.
const atlanticView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const csv=k=>link(repo+'Vugg-Atlantic-'+k+'.csv',k+' CSV')
 const btn=(k,t,on=false)=>'<button class="inlineButton" data-shq="'+esc(k)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(t)+'</button>'
 const card=k=>btn(k,'Open working evidence ↗')
 const ref=r=>link(r.url,(r.page?'PDF '+r.page:'Source')+' ↗')
 const pages={sites:'Quarries',history:'Heritage',brine:'Ascension fluids',archive:'Soviet archives'}
 const css=`<style>
 #shPanel{font-size:14px;line-height:1.45;overflow-wrap:anywhere}
 #shPanel nav,#shPanel .shLinks{display:flex;gap:2px 14px;flex-wrap:wrap;margin:5px 0 10px}
 #shPanel .inlineButton{padding:6px 0;text-align:left}
 #shPanel [aria-pressed=true],#shPanel strong,#shPanel summary{color:#ffd593}
 #shPanel h3{font-size:18px;letter-spacing:0;color:#f7dfb4;text-transform:none;margin:14px 0 5px}
 #shPanel small{display:block;color:#b6c9d0;font-size:12px;margin:5px 0 10px}
 #shPanel article{border-top:1px solid #3b4d55;padding:9px 0 4px}
 #shPanel summary{cursor:pointer;padding:6px 0}
 #shPanel a{color:#99ddd4}
 #shPanel p{margin:5px 0 11px}
 #shPanel svg{stroke:none;display:block;width:100%;height:auto;margin:6px auto 10px;background:#091821;border-radius:8px;max-width:530px}
 #shPanel svg text{stroke:none;fill:#c7d9da;letter-spacing:0;font:11px system-ui}
 #shPanel .shData{color:#9ae4d4;font-variant-numeric:tabular-nums;font-weight:600}
 #shPanel .shSteps{border-left:2px solid #598e89;padding-left:12px;margin:14px 0}
 </style>`
 function record(r){
  return '<article><strong>'+esc(r.subject||r.locator)+'</strong> · '+ref(r)+
   (r.subject?'<small>'+esc(r.locator)+'</small>':'')+'<p>'+esc(r.note)+'</p>'+
   (r.limit?'<small>'+esc(r.limit)+'</small>':'')+'</article>'
 }
 function sites(d,k){
  const r=d.sites.find(t=>t.site===k)||d.sites[0]
  // Same scale in both axes. The connecting routes were never surveyed here.
  const graph='<svg viewBox="0 0 344 160" role="img" aria-label="Relative working areas on a north-up kilometre grid">'+
   '<defs><pattern id="shGrid" width="31" height="31" patternUnits="userSpaceOnUse"><path d="M31 0H0V31" fill="none" stroke="#243743"/></pattern></defs>'+
   '<rect stroke="none" width="344" height="160" fill="url(#shGrid)"/><text x="14" y="20">N ↑</text>'+
   '<path d="M296 133v5h31v-5" fill="none" stroke="#aabfc0"/><text x="299" y="151">1 km</text>'+
   d.sites.map((s,i)=>{
    const x=32+(s.utm30s_e-206250)*.031,y=30+(8237400-s.utm30s_n)*.031
    const label=['Donkey Plain','Horse Point','Horse Pasture','Lower Rupert’s','Lemon Valley'][i]
    return '<g transform="translate('+x+' '+y+')">'+(s===r?'<circle r="11" fill="none" stroke="#ffd593"/>':'')+
     '<circle r="4" fill="'+(s===r?'#ffd593':'#8acfc2')+'"/><text x="'+[10,-42,-19,11,10][i]+'" y="'+[3,22,22,4,8][i]+'">'+label+'</text></g>'
   }).join('')+'</svg>'
  return '<h3>Where did the wharf stone come from?</h3><p>The 2013 plan looked to Rupert’s Valley. By June 2014 the lower quarry stood idle. The airport report records a purchase at Horse Point, across the island.</p>'+
   graph+'<small>Saint Helena · approximate areas · the ring marks your selection. No working boundaries.</small>'+
   '<div class="shLinks">'+d.sites.map(t=>btn(t.site,t.name.split(' ·')[0],t===r)).join('')+'</div>'+
   '<h3>'+esc(r.name)+'</h3><span class="shData">'+esc(r.commodity||'Material unknown')+'</span> · '+esc(r.status)+
   '<p>'+esc(r.anchor)+'</p><small>Location precision · '+esc(r.scale)+' · UTM 30S '+r.utm30s_e+' E '+r.utm30s_n+' N · '+link(r.url,'2020 sheet')+'</small>'+
   '<div class="shLinks">'+btn('point/'+r.site,'View on globe ↗')+(r.site==='SHQ-3'?btn('point/OSM-W1157006268','Compare community outline ↗'):'')+'</div>'+
   d.records.filter(t=>t.site===r.site).map(record).join('')+csv('sites')+' · '+csv('records')
 }
 function history(d){
  return '<h3>Seven quarry entries</h3><p>The 2012 heritage survey includes a possible water tank. Parcel IDs can cover several features. Only Lemon Valley has enough evidence here for an area marker.</p>'+
   d.heritage.map(r=>'<article><strong>'+esc(r.asset+' · '+r.title)+'</strong> · '+ref(r)+'<small>'+esc(r.parcel+' · '+r.decision)+'</small>'+
    '<p>'+esc(r.note)+'</p>'+(r.site?btn(r.site,'Trace the eastern platform ↗'):'')+'</article>').join('')+
   '<h3>Why these stay off the map</h3>'+d.records.filter(t=>!t.site).map(record).join('')+csv('heritage')+' · '+csv('records')
 }
 function reading(t){
  const v=t.low!==''?String(t.low)+(t.high!==''&&t.low!==t.high?' to '+t.high:'')+' ':''
  return '<article><small>'+esc(t.id+' · '+t.scope+' · '+t.host)+'</small><strong>'+esc(t.measure)+'</strong> · <span class="shData">'+esc(v+t.unit)+'</span>'+
    '<p>'+esc(t.limit)+'</p><small>'+esc(t.method)+'<br>'+esc(t.locator)+' · '+ref(t)+'</small></article>'
 }
 function brine(d){
  const q=d.inclusions.slice(0,12),notes=d.notes.filter(r=>r.topic==='Ascension')
  return '<h3>One quartz inclusion, three temperatures</h3><p>ER 63-133 · Follow hydrohalite in a frozen brine as it warms. These are laboratory observations from Ascension Island. No sample is tied to a Saint Helena quarry.</p>'+
   '<div class="shSteps">'+q.filter(t=>t.kind==='One inclusion').map(reading).join('')+'</div>'+record(notes[5])+
   '<h3>Which salt, in which host?</h3>'+q.filter(t=>['Phase','Mixed'].includes(t.kind)).map(reading).join('')+notes.slice(2,5).map(record).join('')+
   '<h3>What applies to a population?</h3>'+q.slice(0,4).map(reading).join('')+
   '<details><summary>Why the corrected abstract matters</summary>'+notes.slice(0,2).map(record).join('')+'</details>'+
   '<h3>Halogens across localities</h3><p>The abstract pools Ascension with other localities. These ratios cannot validate a single fluid recipe.</p>'+
   q.filter(t=>t.kind==='Pooled').map(reading).join('')+csv('inclusions')+' · '+csv('notes')
 }
 function archive(d){
  const obs=d.inclusions.filter(t=>t.scope.startsWith('Transbaikalia'))
  return '<h3>What was in the quartz?</h3><p>Dolomanova and colleagues reported these constituents across Transbaikalia in 1970. The abstract gives no concentrations and does not identify Bukuka pit 18. The sample link remains open.</p>'+
   ['Gas','Liquid'].map(k=>{
    const a=obs.filter(t=>t.kind===k)
    return '<article><strong>'+k+' · '+a.length+' constituents</strong><p class="shData">'+a.map(t=>esc(t.measure)+(t.unit==='rare'?' (rare)':'')).join(' · ')+'</p><small>'+esc(a[0].method)+' · COFFI 3 · '+[...new Map(a.map(t=>[t.page,ref(t)])).values()].join(' · ')+'</small></article>'
   }).join('')+'<h3>Original tables to retrieve</h3>'+d.notes.filter(t=>t.topic!=='Ascension').map(record).join('')+
   csv('inclusions')+' · '+csv('notes')
 }
 function open(data,k,jump,back){
  const tab=pages[k]?k:'sites'
  display('South Atlantic',css+'<section id="shPanel">'+btn('back','← Mine directory')+'<nav aria-label="Archive sections">'+
   Object.entries(pages).map(([key,t])=>btn(key,t,key===tab)).join('')+'</nav>'+({sites,history,brine,archive})[tab](data.atlantic,k)+
   '<small>'+link(repo+'Vugg-methods.md#south-atlantic','Evidence and limits')+'</small></section>')
  $('shPanel').onclick=e=>{
   const v=e.target.closest('[data-shq]')?.dataset.shq
   if(!v)return
   if(v==='back')return back()
   if(v.startsWith('point/'))return jump(v.slice(6))
   open(data,v,jump,back)
  }
 }
 return {open,card}
})()
