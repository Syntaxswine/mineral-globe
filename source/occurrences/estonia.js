// Estonian extraction ledgers. An area can be reviewed without creating a map point.
const estoniaView=(()=>{
 const b=(k,t,pressed=false)=>'<button class="inlineButton" data-ee="'+esc(k)+'"'+(pressed?' aria-pressed="true"':'')+'>'+esc(t)+'</button>'
 const csv=k=>link('https://github.com/Syntaxswine/mineral-globe/blob/main/Vugg-Estonia-'+k+'.csv',k+' CSV')
 const card=id=>b('area/'+id,'Estonian extraction history ↗')+(id==='EGT-17565'?b('kalana','Kalana vein fluids ↗'):'')
 const tabs={area:'Mining areas',entry:'Annual reports',totals:'Recount',plans:'Mine plans',kalana:'Kalana fluids'}
 const credit='<small>Eesti Geoloogiateenistus · Aktiivne mäeeraldis and Põlevkivi altkaevandatud alad · 25 Dec 2026. Interior points, joins and counts derived under '+link('https://gis.egt.ee/geoportaal/juhendid/Eesti_Geoloogiateenistuse_ruumiandmete_litsents.pdf','EGT terms')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+'.</small>'
 const attribution='Põlevkivi altkaevandatud alade planšettide digitaliseerimine ja stabiilsushinnangu andmine. Andmestiku koostas Tallinna Tehnikaülikooli Mäeinstituut 2014-2018, korrastas Maa-amet.'
 const select=(id,label,choices,key)=>'<label>'+label+'<select id="'+id+'">'+choices.map(([k,t])=>'<option value="'+esc(String(k))+'"'+(String(k)===String(key)?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select></label>'
 const style='<style>#eePanel{overflow-wrap:anywhere}#eePanel button.inlineButton{margin:3px 8px 4px 0;line-height:1.6}#eePanel>.awTabs{margin:7px 0 12px;display:flex;gap:4px;flex-wrap:wrap}#eePanel .awTabs button.inlineButton{border:1px solid #497184;border-radius:6px;padding:5px 8px;margin:0}#eePanel label,#eePanel small{display:block;line-height:1.55;margin:7px 0}#eePanel .eeBox{padding:12px;margin:12px 0;background:#7dbcbc0c;border:1px solid #83b0aa44;border-radius:10px}#eePanel select,#eePanel input{display:block;box-sizing:border-box;width:100%;max-width:100%;margin:5px 0}#eePanel .eeYears{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:3px;margin:10px 0}#eePanel .eeYears button{font-size:12px;min-width:0;padding:7px 0;margin:0;border:1px solid #96c3cb44;border-radius:3px;cursor:pointer;background:#294053;color:#ced8e2}#eePanel .eeYears .reported{background:#8be1c4;color:#102b2d}#eePanel .eeYears .limit{background:#f5c178;color:#291d0e}#eePanel .eeYears .missing{opacity:.47;cursor:default}#eePanel [aria-pressed=true]{box-shadow:inset 0 -2px #8be1c4}</style>'
 const source=(d,v)=>d.balances[v[0]-2006]
 const report=(d,v)=>link(source(d,v).source+'#page='+v[12],v[0]+' · p. '+v[12])
 function amount(v){
  const fmt=t=>!t?'blank':t==='0,0'?'below 0.05':t.slice(1).replace(',','.')
  return 'T '+fmt(v[8])+' · R '+fmt(v[9])+' · thousand '+(v[7]==='tuh.t'?'t':'m³')
 }
 const entryButton=(v,i)=>b('entry/'+(i+1),v[0]+' · '+v[5]+' · '+v[6]+' ↗')
 // All outlines are EGT's current polygons in L-EST97. Preserve holes and
 // disjoint components. A neighbour in the frame is not an identity claim.
 const outlines=/*EGT_RINGS*/{}
 let geometry
 function map(d,a){
  if(!geometry)geometry=d.permits.map(site=>{
   const paths=outlines[site.id].map(poly=>poly.map(ring=>{
    const line=[]
    for(let k=0;k<ring.length;k+=2)line.push([site.x+ring[k]/100,site.y+ring[k+1]/100])
    return line
   }))
   const p=paths.flat(2),x=p.map(t=>t[0]),y=p.map(t=>t[1])
   return {site,paths,x0:Math.min(...x),x1:Math.max(...x),y0:Math.min(...y),y1:Math.max(...y)}
  })
  const main=geometry.find(t=>t.site.id===a.id)
  const mx=(main.x0+main.x1)/2,my=(main.y0+main.y1)/2
  const scale=Math.min(264/(main.x1-main.x0),172/(main.y1-main.y0))
  const X=x=>(180+(x-mx)*scale).toFixed(2),Y=y=>(111+(my-y)*scale).toFixed(2)
  const near=geometry.filter(t=>t!==main&&X(t.x0)<360&&X(t.x1)>0&&Y(t.y1)<240&&Y(t.y0)>0)
  const shape=({site:s,paths},chosen)=>'<g stroke="'+(chosen?'#95fada':'#678397')+'" stroke-width="'+(chosen?'1.8':'1')+'" fill="'+(chosen?'#3dbd9770':'#62899b25')+'" fill-rule="evenodd"'+(chosen?'':' data-ee="area/'+s.id+'" style="cursor:pointer"')+'><title>'+esc(s.maeeraldise_nimetus)+'</title>'+paths.map(poly=>'<path d="'+poly.map(ring=>'M'+ring.map(([x,y])=>X(x)+','+Y(y)).join('L')+'Z').join('')+'"/>').join('')+'</g>'
  let step=10**Math.floor(Math.log10(90/scale))
  if(5*step*scale<=90)step*=5
  else if(2*step*scale<=90)step*=2
  const end=17+scale*step
  const legend=step>=1000?step/1000+' km':step+' m'
  let grid=''
  for(let x=Math.ceil((mx-180/scale)/step)*step;x<mx+180/scale;x+=step){
   grid+='<path d="M'+X(x)+' 0v240"/>'
  }
  for(let y=Math.ceil((my-129/scale)/step)*step;y<my+111/scale;y+=step)grid+='<path d="M0 '+Y(y)+'h360"/>'
  const special=a.id==='EGT-17565'
  return '<svg id="eeMap" role="img" aria-label="Current Estonian mining boundary and interior reference point" viewBox="0 0 360 240" style="width:100%;height:auto;aspect-ratio:3/2;min-height:166px;max-height:none;display:block;border-radius:8px;margin:12px 0 5px;background:#0c202f">'+
   '<g stroke="#82b2ca24" fill="none">'+grid+'</g>'+near.map(v=>shape(v,false)).join('')+shape(main,true)+
   '<circle cx="'+X(a.x)+'" cy="'+Y(a.y)+'" r="4.5" fill="#fcf5d1" stroke="#162e42" stroke-width="2"/>'+
   (special?'<path id="eeLocality" d="M'+X(617699.56)+' '+Y(6510701.97)+'m0 -6l6 6 -6 6 -6 -6Z" fill="#ffb969" stroke="#192834" stroke-width="1.5"/>':'')+
   '<g fill="#d9e8ed" font-size="13"><text x="332" y="22">N</text><path d="M337 27l5 17 -5 -4 -5 4Z"/><rect x="9" y="198" width="112" height="36" rx="5" fill="#0c202fec"/><text x="17" y="214">'+legend+'</text><path d="M17 219v5H'+end+'v-5" stroke="#d9e8ed" stroke-width="2" fill="none"/></g></svg>'+
   '<small>Mint · survey area. Dot · interior reference. '+(special?'Gold diamond · Kalana locality, not a sample. ':'')+(near.length?'Grey · other registered areas. ':'')+'Grid north · L-EST97.</small>'
 }
 function area(d,key,data){
  const a=d.permits.find(r=>r.id===key)||d.permits.find(r=>r.id==='EGT-17565')
  const entries=d.ledger.map((v,i)=>[v,i]).filter(([v])=>v[3]===a.id)
  const good=entries.filter(([v])=>v[4]==='Linked'),other=entries.length-good.length
  const yearButtons=d.balances.slice(2).map(({year})=>{
   const found=good.filter(([v])=>v[0]===year)
   const [v,i]=found.find(([r])=>(r[8]+r[9]).includes('-'))||found.find(([r])=>r[8]||r[9])||found[0]||[]
   const type=!v?'missing':(v[8]+v[9]).includes('-')?'reported':v[8]||v[9]?'limit':''
   return '<button class="'+type+'" title="'+year+' · '+found.length+' linked rows" '+(v?'data-ee="entry/'+(i+1)+'"':'disabled')+'>'+String(year).slice(2)+'</button>'
  }).join('')
  const plot=a.mapped==='yes'
  return '<p>610 of 915 registered areas have linked extraction reports. Six appear only below reporting precision. The other 305 stay off the globe.</p>'+
   select('eeArea','2026 mining area · ◆ mapped',d.permits.map(q=>[q.id,(q.mapped==='yes'?'◆ ':'◇ ')+q.maeeraldise_nimetus+' · '+q.permit]),a.id)+
   '<div class="eeBox" id="eeFacts"><small>'+esc(a.id+' · '+a.permit)+'</small><b>'+esc(a.maeeraldise_nimetus)+'</b>'+map(d,a)+
   '<p>'+(plot?esc(a.products)+' · '+a.years+' reporting years'+(!a.nonzero?' · below precision only':''):'No linked report with a quantity. This does not establish inactivity.')+'</p>'+
   '<small>Register · '+esc([a.primary,a.other].filter(Boolean).join(', '))+' · '+a.loa_algus+' to '+a.end+'</small>'+
   (a.date_conflict?'<p>End date precedes export despite active status. Present authority to mine is unresolved.</p>':'')+
   '<small>'+esc(a.municipality+' · '+a.county)+' · '+esc(a.ehak)+' · '+a.extent_m+' m inside the '+link(a.extent_query,'extended municipality')+' · '+a.land+' the '+link(a.land_query,'land mask')+'. Maa- ja Ruumiamet · EHAK '+a.boundary_date+'.</small>'+
   (plot&&Object.hasOwn(data.pointChanges,a.id)?'<p>Coarse map disagreement · '+esc(data.pointChanges[a.id]||'outside land')+'. The source label stays Estonian. '+link('https://geoportaal.maaruum.ee/est/Andmed-ja-kaardid/Haldus-ja-asustusjaotus-p119.html','Compare boundaries')+'.</p>':'')+
   (plot?b('point/'+a.id,'On globe ↗'):'')+(a.id==='EGT-17565'?b('kalana','Read the Kalana veins ↗'):'')+
   (a.primary==='põlevkivi'?b('plans/'+a.id,'Compare historical plans ↗'):'')+
   '<div class="eeYears">'+yearButtons+'</div><small>2008–24 · Mint shows a numerical amount. Gold marks values below precision. Blue marks blank cells. Faded years have no linked row.</small>'+
   '<small>'+a.listed_ha+' ha listed · '+a.computed_ha+' ha measured in L-EST97 · '+a.parts+' parts. The marker sits '+a.margin_m+' m inside the boundary. Earlier faces may lie elsewhere. '+link(a.query,'Survey geometry')+'</small></div>'+
   (other?'<p>'+other+' rows cite the permit with a different name or date. They remain separate.</p>':'')+
   entries.reverse().map(([v,i])=>'<div class="eeBox">'+entryButton(v,i)+'<br>'+esc(v[4]==='Linked'?amount(v):v[4]+' · '+v[1])+'<small>'+report(d,v)+' · '+esc(d.codes[v[6]])+'</small></div>').join('')+csv('permits')
 }
 function detail(d,i){
  const v=d.ledger[i],a=d.permits.find(q=>q.id===v[3])
  return '<div id="eeRow" class="eeBox"><small>Row '+(i+1)+' · '+report(d,v)+'</small><b>'+esc(v[1])+'</b>'+
   '<p>'+esc(v[2]||'No permit column')+' · '+esc(v[4])+'</p>'+
   '<b>'+esc(amount(v))+'</b><small>'+esc(v[5]+' · '+d.codes[v[6]]+' · '+v[6])+'</small>'+
   '<small>Printed debits · T '+esc(v[8]||'—')+' at '+v[13]+' pt · R '+esc(v[9]||'—')+' at '+v[14]+' pt from page top. '+esc(v[7])+'</small>'+
   '<small>Registry card '+esc(v[10]||'—')+(v[11]?' · '+esc(v[11])+' ha':'')+'</small>'+
   ([v[8],v[9]].includes('0,0')?'<p>0,0 is below reporting precision. '+link(source(d,v).basis,'Rounding note')+'</p>':'')+
   (a?b('area/'+a.id,v[4]==='Linked'?'Permit history':'Inspect candidate only'):'')+'</div>'
 }
 function entry(d,key){
  const i=d.ledger[key-1]?key-1:18656
  return '<p>19,716 extraction-area entries from 2006–24. Search any year, name or permit, including older workings without positions.</p>'+
    '<label>Find a record<input id="eeFind" placeholder="Otisaare, Aidu, KMIN-119…" type="search"></label>'+
    select('eeDecision','Link to current area',['All decisions','Linked','No permit column','Permit absent','Different name','Before current start'].map(k=>[k,k]))+
    '<div id="eeHits"></div><div id="eeDetail">'+detail(d,i)+'</div>'+
    '<small>T · tarbevaru. R · reservvaru. The extracted column reduces reserves, so its printed amounts are negative. Blank cells stay blank. Only rows with the same permit and name inside the register years count toward a marker.</small>'+csv('extraction')
 }
 function totals(d,key){
  const q=d.balances.find(r=>r.year===Number(key))||d.balances.at(-1)
  return '<p>129 of 996 national comparisons differ at printed precision. The largest gap is 0.8 thousand m³. The survey rounds declarations independently, so totals can differ. We preserve both figures.</p>'+
   select('eeYear','Report',d.balances.map(v=>[v.year,String(v.year)]),q.year)+
   '<div class="eeBox"><b>'+q.year+' · '+q.lines+' rows</b><p>'+q.reported+' include an extraction value, including '+q.zeros+' with a printed 0,0. '+q.linked+' link to a current area, including blank amounts.</p>'+link(q.source,'Balance PDF')+
   (q.basis?' · '+link(q.basis,'Units and rounding'):'')+'</div>'+
   '<p>The 2006 and 2007 reports omit permit numbers. The 2008–24 name and date tests prevent a later licence from inheriting earlier production by location alone.</p>'+
   csv('balances')+' · '+csv('totals')
 }
 function plans(d,key){
  const areas=d.permits.filter(q=>q.primary==='põlevkivi')
  const a=areas.find(r=>r.id===key)||areas.find(r=>r.id==='EGT-17476')
  const hits=d.overlap.filter(r=>r[0]===a.id)
  const n=hits.filter(r=>r[1]==='PK_surfid').length
  return '<p>Over 1,200 mine plans for 13 oil-shale mines were digitised. The historical features lack mine IDs. An intersection cannot identify the mine or establish present conditions.</p>'+
   select('eePlan','Compare one current area',areas.map(r=>[r.id,r.maeeraldise_nimetus]),a.id)+
   '<div class="eeBox" id="eeHitsPlan"><b>'+n+' šurf points inside · '+(hits.length-n)+' influence polygons intersect</b><p>Polygon overlaps below 1 m² are excluded. Zero matches can reflect missing sheets.</p>'+b('area/'+a.id,'Review current register')+' '+csv('overlap')+'</div>'+
   '<small>Tables 1 and 3 · Coverage as reported in 2015. Errors refer to plan registration. '+link(d.plans[0].archive,'Download survey and report')+'</small>'+
   d.plans.map(v=>'<div class="eeBox"><b>'+esc(v.number+' · '+v.name)+'</b><small>1 : '+v.scale_denominators+' · mean error '+v.mean_m+' m · max '+v.max_m+' m</small>'+esc(v.coverage)+'</div>').join('')+
   '<small>'+attribution+'</small>'+csv('plans')
 }
 function kalana(d){
  return '<p>'+link('https://geoloogia.info/locality/15417','Kalana · locality 15417')+' also names Otisaare. Its point is 98.9 m inside the current area. On the 2024 balance page, Otisaare belongs to Pajusi card 49. The separate Kalana deposit has card 338.</p>'+
   b('area/EGT-17565','Otisaare quarry ↗')+b('entry/18657','2024 report ↗')+
   '<div class="eeBox"><b>One quarry, different fluids</b><p>Early sphalerite and vein calcite overlap in homogenization temperature. The salt estimates use different methods and reference salts. Neither establishes a starting recipe.</p>'+
   '<small>Mikk Gaškov · University of Tartu, 2017 · §§4.1–4.2 and conclusions. Online PDF, no local copy. Ranges are population summaries. No individual fluid compositions or sample positions assigned.</small></div>'+
   d.fluids.map(v=>'<div class="eeBox"><small>'+esc(v.host+' · '+v.population)+'</small><b>'+esc(v.quantity+' · '+(v.low===v.high?v.low:v.low+' to '+v.high)+' '+v.unit)+'</b><small>'+esc(v.method)+' · '+link(v.source,'p. '+v.pdf_page)+'</small>'+esc(v.boundary)+'</div>').join('')+
   '<h3>Vein and cavity growth</h3><small>Each observation has its own setting. The sequence includes repeated growth and partial replacement.</small>'+
   d.growth.map(v=>'<div class="eeBox"><small>'+esc(v.setting)+' · '+link(v.source,'p. '+v.page)+'</small><b>'+esc(v.earlier+' → '+v.later)+'</b><p>'+esc(v.evidence)+'</p></div>').join('')+csv('fluids')+' · '+csv('growth')
 }
 function open(data,route,jump,back){
  const d=data.estonia,[tab,key]=route.split('/'),pages={area,entry,plans,totals,kalana}
  display('Estonia · extraction and evidence',style+'<section id="eePanel">'+b('back','← Mine directory')+
   '<div class="awTabs">'+Object.keys(tabs).map(k=>b(k,tabs[k],tab===k)).join('')+'</div>'+pages[tab](d,key,data)+credit+'</section>')
  const show=k=>open(data,k,jump,back)
  const panel=$('eePanel')
  let offset=0,found=[]
  function hits(reset){
   if(reset){
    const words=$('eeFind').value.trim().toLowerCase().split(/\s+/)
    const q=$('eeDecision').value
    found=[]
    d.ledger.forEach((v,i)=>{
      const s=v.slice(0,7).join(' ').toLowerCase()
      if((q==='All decisions'||v[4]===q)&&words.every(w=>s.includes(w)))found.push(i)
    })
    offset=0
   }
   $('eeHits').innerHTML='<small>'+found.length.toLocaleString('en-US')+' results · choose a row below</small>'+
    (offset?b('prev','← Previous'):'')+(offset+5<found.length?b('next','Next →'):'')+
    found.slice(offset,offset+5).map(i=>b('read/'+i,d.ledger[i][0]+' · '+d.ledger[i][1]+' · '+d.ledger[i][6])).join('')
  }
  if(tab==='entry'){$('eeFind').oninput=()=>hits(true);hits(true)}
  panel.onclick=e=>{
    const k=e.target.closest('[data-ee]')?.dataset.ee
    if(!k)return
    if(k==='back')return back()
    if(k.startsWith('point/'))return jump(k.slice(6))
    if(k.startsWith('read/')){
     $('eeDetail').innerHTML=detail(d,Number(k.split('/')[1]))
     $('eeDetail').scrollIntoView({block:'nearest'})
     return
    }
    if(k==='prev'||k==='next'){offset+=k==='prev'?-5:5;return hits(false)}
    show(k)
  }
  panel.onchange=e=>{
   const id=e.target.id,v=e.target.value
   if(id==='eeDecision')return hits(true)
   const path={eeArea:'area/',eePlan:'plans/',eeYear:'totals/'}[id]
   if(path)show(path+v)
  }
 }
 return {open,card}
})()
