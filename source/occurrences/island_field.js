// Separate a survey's symbols, the field locations and the water analyses.
const shoreView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/'
 const csv=(...keys)=>'<small>'+keys.map(k=>link(repo+'Vugg-Shore-'+k+'.csv',k+' CSV')).join(' · ')+'</small>'
 const go=(k,t,on=false)=>'<button class="inlineButton" data-shore="'+esc(k)+'"'+(on?' aria-pressed="true"':'')+'>'+esc(t)+'</button>'
 const card=k=>go(k,'Open field evidence ↗')
 const pages={cayman:'Grand Cayman',bermuda:'Bermuda',larga:'Larga Cave'}
 const coords=r=>r.lat+'° N · '+Math.abs(r.lon)+'° W'
 const css=`<style>
 #shoreBook{line-height:1.45;font-size:14px;overflow-wrap:anywhere}
 #shoreBook nav,#shoreBook .tape{display:flex;flex-wrap:wrap;gap:0 16px;align-items:center}
 #shoreBook .inlineButton{padding:7px 0;text-align:left}
 #shoreBook h3{font-size:18px;letter-spacing:0;text-transform:none;color:#ffe3b4;margin:14px 0 4px}
 #shoreBook p{margin:5px 0 10px}
 #shoreBook strong,#shoreBook summary,#shoreBook [aria-pressed=true]{color:#ffcf8d}
 #shoreBook small{display:block;font-size:12px;color:#becdd5;margin:4px 0 9px}
 #shoreBook a{color:#91ddce}
 #shoreBook .value{color:#9ee7d6;font-variant-numeric:tabular-nums}
 #shoreBook article{padding:9px 0 4px;border-top:1px solid #38505c}
 #shoreBook summary{padding:9px 0;cursor:pointer}
 #shoreBook svg{display:block;max-width:590px;width:100%;height:auto;background:#0a1922;border-radius:8px;margin:8px 0}
 #shoreBook svg text{font:12px system-ui;fill:#d5e4e9;stroke:none}
 #shoreBook select{width:100%;display:block;margin-top:7px;max-width:365px;height:42px;font-size:15px;line-height:1.3;padding:0 6px}
 #shoreBook .line{padding-left:12px;border-left:2px solid #6bb8b3;margin:8px 0 13px}
 </style>`
 const tags={Active:'#89deb4',Completed:'#f1a6ce','Not active':'#9dc8ff',Proposed:'#f8d16a'}
 function cayman(d,k){
  const current=k.startsWith('KYQ-')?k:'KYQ-5'
  const sel=d.cores.filter(c=>c.site===current)
  const x=c=>22+(c.x-180)*.218,y=c=>37+(c.y-510)*.22
  const marks=d.cores.slice().sort((a,b)=>Number(a.site===current)-Number(b.site===current)).map(c=>
    '<circle '+(c.site?'style="cursor:pointer" data-shore="'+c.site+'" ':'')+'cx="'+x(c)+'" cy="'+y(c)+'" r="'+(c.site===current?5:c.site?3.7:2.1)+'" fill="'+tags[c.kind]+'" stroke="'+(c.site===current?'#ffffff':'#172f37')+'"><title>'+esc((c.site||'Held')+' · '+c.kind+' · '+c.x+', '+c.y)+'</title></circle>').join('')
  const map='<svg viewBox="0 0 348 150" role="img" aria-label="Map positions of the four survey classes. Selected marks have a white rim.">'+
    '<text x="15" y="20">West</text><text x="333" y="20" text-anchor="end">East</text><text x="174" y="20" text-anchor="middle">↑ North</text>'+
    '<path d="M17 127v5h49v-5" fill="none" stroke="#94afb7"/><text x="74" y="136">≈ 2 km</text>'+marks+'</svg>'
  return '<h3>Which areas were worked?</h3><p>Grand Cayman’s road study lists 17 quarries on 22 parcels. Six were active, six completed, three inactive and two proposed. These are survey-era categories.</p>'+
    map+'<small>'+Object.entries(tags).map(([s,c])=>'<span style="color:'+c+'">● '+s+'</span>').join(' &nbsp; ')+'</small>'+
    '<p>Twenty map fragments form 11 groups by location and status. Select a group, then a position. Yellow marks stay off the globe.</p><div class="tape">'+
    Array.from({length:11},(_,i)=>{const id='KYQ-'+(i+1);return go(id,(i+1)+' · '+d.cores.find(c=>c.site===id).kind,current===id)}).join('')+
    '</div><h3>'+current+' · '+sel[0].kind+'</h3><p>Nearby fragments can span several parcels. An alignment drawn across a parcel can also split a fill. Operator, commodity and individual quarry IDs are unresolved.</p>'+
    sel.map((c,i)=>'<article><div class="value">'+coords(c)+'</div><small>Figure 6 · image pixel '+c.x+', '+c.y+' · two fits differ by '+c.fit_shift_m.toFixed(1)+' m</small>'+go('point/'+current+'/'+(i+1),'Show position '+(i+1)+' ↗')+'</article>').join('')+
    '<p>'+link(sel[0].url,'Figure 6')+' · '+link(sel[0].url.replace('#page=18','#page=19'),'§3.8 counts')+'</p>'+
    '<details><summary>How the points were placed</summary><p>33 patches in June and 18 in September matched the report backdrop to two 2023 Sentinel-2 scenes. Each dot is inside a coloured part of the map. The difference between fits measures repeatability. Location uncertainty also includes the original survey, projection and coarseness of the marks.</p>'+csv('cores','controls')+'<small>Contains modified Copernicus Sentinel data (2023). No satellite imagery is embedded.</small></details>'+
    '<h3>Water does not establish closure</h3><p>Excavators were working beside groundwater east of Meagre Bay Pond in July 2023. The management plan also describes an adjacent closed pit with brackish water and tidal overflow. The exact field parcel remains open.</p>'+
    link(repo+'Vugg-island-cases.md','Trace the applications and field observations')
 }
 function bermuda(d,k){
  const current=k.startsWith('BMQ-')?k:'BMQ-1'
  const points=d.walls.filter(r=>r.site===current)
  return '<h3>Three quarries, four exposures</h3><nav>'+d.walls.filter((r,i,a)=>a.findIndex(z=>z.site===r.site)===i).map(r=>go(r.site,r.name,current===r.site)).join('')+'</nav>'+
    '<p>Coordinates locate the reported wall or fissure. The papers do not specify the datum here. Geographic coordinates are plotted as WGS84 for comparison.</p>'+
    points.map((r,i)=>'<article><strong>'+esc(r.wall)+'</strong><p>'+esc(r.locator)+'</p><div class="value">'+r.dms+'</div><small>'+coords(r)+' · '+link(r.url,r.source+' · PDF '+r.page)+'</small>'+
     '<p>'+esc(r.caution)+'</p><small>'+link(r.layer_url,'Government geology layer')+' · polygon '+r.object_id+' · '+esc(r.map_unit)+'</small>'+go('point/'+current+'/'+(i+1),'Show this exposure ↗')+'</article>').join('')+
    (current==='BMQ-1'?'<p class="line">The map gives the same unit at both positions. The authors report different host units at the quarry walls. A surface polygon cannot resolve the vertical section.</p>':'')+
    '<h3>Reading the section</h3>'+d.sections.filter(r=>r.site===current).map(r=>'<article><strong>'+esc(r.section)+'</strong><p>'+esc(r.observation)+'</p><small>'+esc(r.limit)+'</small>'+link(r.url,r.locator)+'</article>').join('')+
    '<small>Government of Bermuda · 1989 geology digitization. Unsuitable for navigation. The Smithsonian coordinates were transcribed manually. No local PDF fingerprint is available for those passages. The geology overlay and archived papers have separate fingerprints.</small>'+csv('walls','sections')+
    link(repo+'Vugg-island-cases.md#bermuda','Why a depot name can outlast extraction')
 }
 function reading(r){
  return '<article><strong>'+esc(r.id)+(r.star?' *':'')+'</strong> · '+r.depth_mm+' ± '+r.depth_error+' mm below top'+
   '<p class="value">δ¹⁸O '+r.o18+' ± '+r.o18_error+' ‰ · δ²H '+r.h2+' ± '+r.h2_error+' ‰</p>'+
   '<small>Water '+r.water_uL+' µL · '+r.water_uL_g+' µL/g · '+link(r.url,'S1 · PDF '+r.page+' · data row '+r.data_row)+'</small></article>'
 }
 function larga(d,k){
  const r=d.means.find(r=>k==='group/'+r.id)||d.means.find(r=>r.id==='15')
  const group=r.pool.split(' ')
  if(r.id==='19')group.push('20_A')
  const ids=new Set(d.means.flatMap(r=>r.pool.split(' ')))
  const other=d.readings.filter(t=>!ids.has(t.id))
  const options=d.means.map(m=>'<option value="'+m.id+'"'+(m===r?' selected':'')+'>'+m.id+(m.star?' *':'')+' · '+m.age_ka+' ka · '+(m.n_matches?'arithmetic match':'review')+'</option>').join('')
  return '<h3>Water trapped in calcite</h3><p>Larga Cave, Puerto Rico · stalagmite PR-LA-1. The team crushed pieces of calcite and analysed the released water by cavity ring-down spectroscopy. Each reading represents a sample of water from inclusions.</p>'+
   '<p class="line">'+link(r.paper_url,'Paper, PDF 3')+' · 64 measurements at 30 intervals. '+link(d.readings[0].url,'Table S1')+' · 89 individual rows. '+link(r.url,'Table S2')+' · 69 replicates across 30 summaries. The counts remain unresolved.</p>'+
   '<p>28 summaries have a unique combination reproducing oxygen, hydrogen and water content within the same sample number. Matching arithmetic does not prove which replicates the authors used.</p>'+
   '<label for="shoreChoose">Choose a published summary</label><select id="shoreChoose">'+options+'</select><div class="tape">'+go('group/15','Inspect 15')+go('group/19','Inspect 19')+'</div>'+
   '<div id="shoreGroup"><h3>Sample '+r.id+(r.star?' *':'')+' · '+r.age_ka+' ± '+r.age_error+' ka</h3><small>Modelled age · '+r.n+' replicates · '+link(r.url,'S2 · data row '+r.data_row)+'</small>'+
   '<div class="value">δ¹⁸O '+r.o18+' ± '+r.o18_error+' ‰ · δ²H '+r.h2+' ± '+r.h2_error+' ‰</div><p>Water content '+r.water_uL_g+' µL/g</p>'+
   (r.id==='15'?'<p class="line">Oxygen matches '+r.oxygen_only+'. Hydrogen and water content match '+r.hydrogen_content+'. No one five-row combination reproduces both isotope means.</p>':
    r.id==='19'?'<p class="line">There are only two rows numbered 19. Adding 20_A at the same depth reproduces both isotope means. The three water contents average 1.14 µL/g. The published 0.59 matches just 19_A and 19_B.</p>':
    '<p class="line">Possible arithmetic match · '+r.content_matches+'</p>')+
   (r.star?'<small>Authors exclude this group from temperature interpretation.</small>':'<small>Calculated °C · Kim & O’Neil '+r.Ta+' ± '+r.Ta_error+' · Tremaine '+r.Tb+' ± '+r.Tb_error+' · Johnston '+r.Tc+' ± '+r.Tc_error+'</small>')+
   '</div><details><summary>Calculation and limits</summary><p>Try all sets of the printed replicate count within the same leading number. For each attribute compare the unweighted mean to the printed summary within 0.01 in its own units. Test 20_A separately for 19. Stars are retained at both levels and never used to rewrite the table.</p>'+
   '<p>Water isotopes are in per mille relative to VSMOW. Neither isotope is an ion concentration or a salinity. Temperatures are estimates based on calcite and water. No quarry or simulator recipe is assigned.</p></details>'+
   '<h3>Individual readings</h3><small>All candidates, including starred rows marked for exclusion from temperature calculations. Asterisks follow each source table independently.</small>'+
   d.readings.filter(t=>group.includes(t.id)).map(reading).join('')+
   '<details><summary>Numbers absent from S2 · '+other.length+' readings</summary>'+other.map(reading).join('')+'</details>'+csv('readings','means')
 }
 function open(data,k,jump,back){
  const tab=k.startsWith('BMQ-')?'bermuda':k.startsWith('group/')?'larga':pages[k]?k:'cayman'
  display('Quarry walls and cave waters',css+'<section id="shoreBook">'+go('back','← Mine directory')+
   '<nav aria-label="Island field studies">'+Object.entries(pages).map(([v,n])=>go(v,n,v===tab)).join('')+'</nav>'+
   ({cayman,bermuda,larga})[tab](data.shore,k)+'<small>'+link(repo+'Vugg-methods.md#quarry-walls-and-cave-waters','Sources and replay methods')+'</small></section>')
  if($('shoreChoose'))$('shoreChoose').onchange=e=>open(data,'group/'+e.target.value,jump,back)
  if(k.startsWith('group/'))$('shoreChoose').scrollIntoView({block:'start'})
  $('shoreBook').onclick=e=>{
   const v=e.target.closest('[data-shore]')?.dataset.shore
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
