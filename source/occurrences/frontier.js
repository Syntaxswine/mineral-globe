// Survey decisions and the Slovak comparison have independent sources and scales.
const frontierView=(()=>{
 const repo='https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-'
 const pages={sites:'Field stops',brine:'Zbudza · brine',growth:'Growth',heat:'Heat'}
 const btn=(id,label,on=false)=>'<button class="inlineButton" data-f="'+esc(id)+'" aria-pressed="'+on+'">'+esc(label)+'</button>'
 const cites=(r)=>link(r.source,r.locator)+' '+r.context.split(' | ').filter(Boolean).map((u,i)=>link(u,u.includes('geonames.org')?'GeoNames':'Context '+(i+1))).join(' ')
 function card(data,k){
  const r=data.frontier.sites.find(a=>a.key===k)
  return '<p class="gold">'+esc(r.position)+'</p><p>'+esc(r.evidence)+'</p><small>'+esc(r.check)+'</small>'+
    (r.sha256?'':'<p>Indexed text only. Original file unavailable for hashing.</p>')+
    '<button class="mineAction" data-frontier="'+k+'">Check the location and field notes ↗</button>'
 }
 const select=(id,label,values,current='')=>'<p><label>'+esc(label)+' <select style="width:100%;padding:6px" id="'+id+'">'+values.map(([v,t])=>'<option value="'+esc(v)+'"'+(v===current?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label></p>'
 const ref=n=>link(zbudza.source+'#page='+n,'Galamay et al. · p. '+(266+n))
 function sites(data,focus){
  const {sites,samples}=data.frontier
  const item=sites.find(r=>r.key===focus)
  const regions={GM:'Gambia',FK:'Falklands',AI:'Anguilla',BL:'Saint Barthélemy',BQ:'Bonaire',CW:'Curaçao',SX:'Sint Maarten',TC:'Turks and Caicos',VG:'Virgin Gorda',VI:'St John'}
  const chosen=item?.code||'GM'
  $('fBody').innerHTML='<h3>Where was the extraction?</h3><p>34 mapped references across nine previously blank areas. 23 leads are held. A survey stop, a grid square or a named pond can each cover several workings. Historical sites may have changed.</p>'+
   select('fArea','Survey area',Object.entries(regions),chosen)+'<div id="fEntries"></div>'
  function render(){
   const cc=$('fArea').value
   const subset=sites.filter(r=>r.code===cc)
   const summary=cc==='GM'?'The 2011 report prints east at all eight stops. Only the west reading falls in Gambian districts. The 2024 notes disagree with the sample list twice. Coastal rehabilitation centroids have unknown boundaries.':
    cc==='FK'?'These are grid centres. BGS identifies zone 21. Changing the assumed datum moves even the same square. Compare two different sample locations at Pony’s Pass.':
    'The geographic name supplies a position. A second source must describe extraction. Nearby ponds can have the same name.'
   $('fEntries').innerHTML='<p>'+summary+'</p>'+select('fSite','Reference',subset.map(a=>[a.key,(a.decision==='mapped'?'● ':'○ Held · ')+a.name]),item?.key)+
    btn('prev','← Previous')+btn('next','Next →')+'<section id="fStop"></section>'
   $('fSite').onchange=stop
   stop()
  }
  function stop(){
   const r=sites.find(r=>r.key===$('fSite').value)
   const s=samples.filter(a=>a.key===r.key)
   const xrf=s.filter(a=>!a.field)
   $('fStop').innerHTML='<article><small>'+esc(r.key+' · '+r.area+' · '+r.material+' · '+(r.status||'Held off map'))+'</small><h3>'+esc(r.name)+'</h3>'+
    '<p>'+esc(r.evidence)+'</p><b>'+esc(r.original)+'</b><p>'+esc(r.position)+'</p>'+
    (r.candidate_xy?'<p>'+esc((r.status?'Mapped':'Candidate')+' · lon, lat '+r.candidate_xy)+'</p>':'')+
    '<p>'+esc(r.check)+'</p>'+(r.key==='ISP-3577679'?'<p>Virgin Gorda South · block 4938B · parcels 20, 22 and 23. Parcel outlines still needed.</p>'+link('https://laws.gov.vg/sites/default/files/2025-10/National%20Parks%20Act%20No.%204%20of%202006.pdf#page=59','Parks Act · Schedule 2'):'')+
    ({'ISP-3577679':1410,'ISP-3513080':450,'FKQ-4':713}[r.key]?'<p>Outside the generalized coast by about '+({'ISP-3577679':1410,'ISP-3513080':450,'FKQ-4':713}[r.key])+' m. Original reference retained. See methods.</p>':'')+cites(r)+'<small>'+esc(r.capture)+'</small>'+
    (r.status?btn('map/'+r.key,'Locate '+r.key+' ↗'):'')+'</article>'+
    s.filter(a=>a.field).map(a=>'<article><b>'+esc(a.sample+' · '+a.observation)+'</b><p>'+esc(a.field+' → '+a.table)+'</p><p>'+esc(a.difference_m+' m · '+a.interpretation)+'</p>'+link(a.url,a.locator)+'</article>').join('')+
    (xrf.length?'<article><h3>PS 505 · dolerite dyke</h3><p>Whole-rock XRF. These concentrations describe the dyke separately from the quarried stone and inclusion fluids.</p>'+xrf.map(a=>esc(a.observation+' '+a.table+' '+a.unit)).join(' · ')+'<p>'+link(xrf[0].url,'Table 1 · PDF 27')+'</p></article>':'')
  }
  $('fArea').onchange=render
  render()
 }
 const z=()=>zbudza
 const decimals=a=>a.map(v=>v.toFixed(3)).join(' / ')
 function brine(){
   const d=z()
   $('fBody').innerHTML='<h3>Can we reproduce the Slovak average?</h3><p>Here the 2011 Carpathian comparison reaches back to seven boreholes near Zbudza. Its 32 primary rows contain 29 distinct borehole, sample and depth combinations. Two 1997 studies report different values for Ep-2 samples 56, 55 and 54.</p>'+
    '<article><b>Published K⁺ / Mg²⁺ / SO₄²⁻ · g/L</b><h3>7.3 / 20.2 / 12.7</h3>'+link(d.target,'2011 · Table 2, Zbudza')+
    select('fMean','Count the repeated samples',Object.keys(d.scenarios).map((k,i)=>[k,[k,'Keep Galamay & Karoli only for repeats','Keep Kovalevich & Petrichenko only for repeats'][i]]))+
    '<div id="fCompare"></div></article><h3>Read a table row</h3>'+
    select('fRow','Host · halite',d.rows.map((r,j)=>[String(j),(r.table===1?'Primary ':'Secondary ')+r.row+' · '+r.borehole+' / '+r.sample+' · '+r.depth+' m']))+
    '<div id="fRead"></div><p>Glass capillary microchemistry. Primary ions were measured in separate inclusions in adjacent or shared growth zones. The authors give single-analysis errors of 15–23% for K and Mg and 37–43% for sulfate. Na and Cl were unreliable. No complete recipe follows.</p>'+ref(2)+
    '<details><summary>Why do normalized values differ?</summary><p>2011 Jänecke percentages (2K, Mg, sulfate) are 8.8 / 78.6 / 12.6. Averaging the printed percentages gives '+decimals(d.scenarios["All rows"].slice(3))+'. Converting the pooled g/L first gives '+decimals(d.normalized)+'. Last-digit rounding or enforcing a total of 100 could matter. The calculation is unresolved.</p></details>'+btn('compare','← Compare Carpathian basins')
   function mean(){
    const a=d.scenarios[$('fMean').value].slice(0,3)
    $('fCompare').innerHTML='<p>'+decimals(a)+' g/L</p><b>'+($('fMean').selectedIndex?'29 rows · mismatch':'32 rows · matches all three rounded values')+'</b>'
   }
   function read(){
    const r=d.rows[+$('fRow').value]
    $('fRead').innerHTML='<article><small>Table '+r.table+' · row '+r.row+' · '+esc(r.authors)+'</small><p>'+(r.table===1?'Means':'Individual values or ranges')+' in g/L. Counts in parentheses when printed.</p>'+
     r.ions.map((c,i)=>'<div>'+d.ionOrder[i]+' <b>'+esc(c.printed)+'</b><div class="fTrack"><i style="left:'+((c.values.length===1?0:c.values[0])*2)+'%;width:'+((c.values.at(-1)-(c.values.length===1?0:c.values[0]))*2)+'%"></i></div></div>').join('')+
     '<small>0–50 g/L · single values start at zero</small>'+
     (r.jaenecke.length?'<p>Jänecke % · '+r.jaenecke.join(' / ')+'</p>':'')+ref(r.table+3)+'</article>'
   }
   $('fMean').onchange=mean;$('fRow').onchange=read
   mean();read()
 }
 function open(data,k,jump,back){
  const main=Object.hasOwn(pages,k)?k:'sites'
  const css='<style>#fBook article{border-top:1px solid #8dcabc52;padding:12px 0;margin-top:12px}#fBook small{display:block;margin:6px 0}#fBook .fTrack{height:6px;background:#86b6bb2a;margin:5px 0 10px}#fBook i{position:relative;display:block;background:#8be2ce;height:100%;border-radius:5px}#fBook summary{cursor:pointer;margin:10px 0}#fBook nav{display:flex;flex-wrap:wrap;gap:5px}#fBook button[aria-pressed=true]{color:#ffd888;border-color:#ffd888}#fBook{overflow-wrap:anywhere}</style>'
  display('Surveys and salt archives',css+'<section id="fBook">'+btn('back','← Mine directory')+'<nav>'+
   Object.entries(pages).map(([id,title])=>btn(id,title,id===main)).join('')+'</nav><div id="fBody"></div><p>'+
   link(repo+'Frontier.md','Methods')+' '+link(repo+'Frontier.csv','Decisions')+' '+link(repo+'Frontier-samples.csv','Samples')+' '+link(repo+'Zbudza.json','Slovak data')+'</p></section>')
  const d=z()
  if(main==='sites')sites(data,k)
  if(main==='brine')brine()
  if(main==='growth')$('fBody').innerHTML='<h3>Reading the chevrons · Zbudza</h3><p>Examples from separate samples. Only the last observation is an association without an inferred sequence.</p>'+d.growth.map(([well,where,x,y,note],i)=>
   '<article><small>'+esc(well+' · '+where)+'</small><b>'+esc(x+(i===5?' · ':' → ')+y)+'</b><p>'+esc(note)+'</p>'+ref(i===5?5:3)+'</article>').join('')+btn('brine','Inspect brines')
  if(main==='heat')$('fBody').innerHTML='<h3>Ep-2 · 147 homogenization temperatures</h3><p>Table 3 records halite inclusions after cooling to nucleate gas bubbles. Each line below follows the printed columns in °C. The five samples with maxima at or below 20.5 °C contain 47 readings. Figure 3 assigns 48 readings to its low group without naming the samples.</p>'+
   '<p>Sample 71 has depths of 169.5 m here and 189.5 m in Table 1. P-7/13, a separate natural two-phase case at 70–77 °C, has 599.7 m in Fig. 2F and 597.0 m in the text. No forced matches.</p>'+ref(6)+d.thermal.map(r=>'<article><b>Ep-2 / '+r.sample+' · '+r.depth+' m</b><small>'+r.cells.length+' readings</small>'+r.cells.slice(0,10).join(' · ')+(r.cells.length>10?'<br>'+r.cells.slice(10).join(' · '):'')+'</article>').join('')
  $('fBook').onclick=e=>{
   const to=e.target.closest('[data-f]')?.dataset.f
   if(!to)return
   if(to==='back')return back()
   if(to==='prev'||to==='next'){
    const s=$('fSite')
    s.selectedIndex=(s.selectedIndex+(to==='prev'?-1:1)+s.length)%s.length
    return s.onchange()
   }
   if(to.startsWith('map/'))return jump(to.slice(4))
   if(to==='compare')return polandView.open(data,'comparison',jump,back)
   open(data,to,jump,back)
  }
 }
 return {open,card}
})()
