// Compare independently recorded positions and fluid populations at their actual scale.
function pripyatCard(id){
 const open=(k,t)=>'<button type="button" class="mineAction" data-sh="pripyat/'+k+'">'+esc(t)+' ↗</button>'
 if(id==='QRY-55')return open('malta/68','Check the Quarry 32 identity problem')
 if(id==='NEU-78')return open('shafts/54','Compare six mine points at Starobin')
 if(!String(id).startsWith('DDP-'))return ''
 return open('shafts/'+id.slice(4),'Check the USGS original')+(id==='DDP-54'?open('ions/T2-3','Mine 2 · inspect the inclusion chemistry'):'')
}
function pripyatView(focus,{go,repo,pick}){
 const s=pripyatStudy,u=s.urls,[tab='shafts',arg='']=focus?focus.split('/'):['shafts']
 const jump=(k,l,on=false)=>go('pripyat/'+k,l,on),csv=(n,l)=>link(repo+'Pripyat-'+n+'.csv',l)
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>',post=(h,b)=>'<article><b>'+esc(h)+'</b><p>'+b+'</p></article>'
 const tbl=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(String(k))+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const url=(k,l='Direct link')=>link('#registers/pripyat/'+tab+'/'+k,l)
 const titles={shafts:'Mine points',ions:'Brine samples',check:'Check the means',growth:'Overprinting',heat:'Heat & gas',malta:'Malta permits',coverage:'Quarry gaps'}
 const set=(body)=>{$('shBody').innerHTML='<section id="pripyatPanel"><h3>Starobin · brines in the salt</h3><nav class="irTabs">'+Object.entries(titles).map(([k,t])=>jump(k,t,tab===k)).join('')+'</nav>'+body+'</section>'}
 const field=(l,opts,start)=>'<div class="irSelect">'+pick('ppSelect',l,opts,opts.some(t=>t[0]===arg)?arg:start)+'</div><div id="ppResult"></div>'
 function draw(fn){
  const sel=$('ppSelect'),box=$('ppResult')
  sel.onchange=()=>{box.innerHTML=fn(sel.value)}
  box.onclick=e=>{const p=e.target.closest('[data-pp]');if(p){sel.value=p.dataset.pp;sel.onchange()}}
  sel.onchange()
 }
 const osm=()=>link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')+' · '+link('https://opendatacommons.org/licenses/odbl/1-0/','ODbL 1.0')
 const gov=key=>s.points.find(t=>t.record==='DDP-'+key),liquid=k=>s.hosts.find(t=>t.key===k)
 const keyName=t=>t.key+' · '+t.area+' · '+(t.depth_m?t.depth_m+' m':t.bed+' · '+t.host)
 const article=link('https://doi.org/10.1086/422667','Petrychenko & Peryt · 2004')
 const svg=(h,desc,body)=>'<svg class="mdFig" viewBox="0 0 350 '+h+'" role="img" aria-label="'+esc(desc)+'">'+body+'</svg>'
 const word=(x,y,v,c='#dcecee',pos='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+pos+'">'+esc(v)+'</text>'
 const mint='#74e3d2',gold='#ffc46c'
 if(tab==='shafts'){
  const marks=s.shafts,order=['53','54','55','56','991','993','H2']
  set('<h3>Where is Mine 2?</h3><p>USGS data distinguish four numbered mines, two later workings and a grouped Starobin record. The map below reproduces the shaft and drill symbols in Figure 3–3.</p>'+
   field('USGS working or production reference',order.map(k=>[k,gov(k).site+' · '+k]),'54')+
   warn('The globe uses the database points. Offsets measure differences between two representations in one report. A shaft symbol spans about 850 m at this scale. No sample coordinates underground are implied.')+
   jump('shafts/991','Check the largest offset')+' · '+go('map/NEU-78','Earlier group marker')+' · '+csv('points','107 database rows')+' · '+csv('shafts','Six comparisons')+' · '+csv('drills','160 drill symbols')+' · '+link(u.zip,'USGS geodatabase'))
  draw(k=>{
   const t=gov(k),r=marks.find(a=>a.id===k)
   const pt=tbl([['Database · ° E, ° N',(+t.lon).toFixed(4)+' · '+(+t.lat).toFixed(4)],['Production note',t.status]])
   const open=go('map/'+t.record,'Locate on globe')+' · '+url(k)
   if(!r)return post(t.site+' · Ukraine','Halite occurrence with a historic output estimate. Treat the point as an area reference. '+link(u.usgs+'#page=127','Table G–1'))+pt+open
   const xy=p=>[(8+(p.x_pt-69)*.705).toFixed(2),(5+(p.y_pt-83)*.705).toFixed(2)]
   const drills=s.drills.map(p=>{const[x,y]=xy(p);return '<circle cx="'+x+'" cy="'+y+'" r="2.3" fill="'+(p.legend==='With potash'?'#649ba5':'none')+'" stroke="#90b7c2" stroke-width=".8"/>'}).join('')
   const boxes=marks.map(p=>{
    const[x,y]=xy(p),on=p.id===k,color=on?gold:mint
    return '<g data-pp="'+p.id+'"><circle cx="'+x+'" cy="'+y+'" r="10" fill="#081d2c" stroke="'+color+'" stroke-width="'+(on?3:1)+'"/>'+word(x,+y+4,({'991':'B','993':'K'})[p.id]||String(+p.id-52),color,'middle')+'<title>'+esc(gov(p.id).site)+'</title></g>'
   }).join('')
   return svg(256,'Starobin shafts and drill symbols on the USGS plan',drills+boxes+word(12,20,'N ↑')+word(16,248,'● 131 with potash')+word(184,248,'○ 29 without potash'))+
    post(t.site+' · '+r.offset_m+' m apart',link(r.url,'USGS Figure 3–3')+' · '+open)+pt+
    tbl([['Printed symbol · ° E, ° N',(+r.map_lon).toFixed(4)+' · '+(+r.map_lat).toFixed(4)],['Symbol width',r.symbol_width_m+' m']])+
    (k==='54'?jump('ions/T2-3','Six groups from Mine 2'):'')+
    (k==='55'?go('map/TW-64066','Inside satellite footprint TW-64066'):'')+
    (k==='991'?post('Berezovsky · check a third map','The '+link('https://www.openstreetmap.org/node/7343757101','mapped shaft')+' is 109.9 m from the database point and 3,493.2 m from the printed symbol. Only the database point falls inside the '+link('https://www.openstreetmap.org/way/148063247','named works')+'. The community map may share upstream sources. '+csv('control','Control geometry')+' · '+osm()):'')+
    '<p>1–4 · Starobin &nbsp; K · Krasnoslobodsky &nbsp; B · Berezovsky</p>'
  })
 }else if(tab==='ions'||tab==='check'){
  const check=tab==='check',bad=s.ions.filter(t=>t.check==='outside')
  set((check?'<h3>Can these means fit?</h3><p>Three of 102 ranges fail a necessary test for an arithmetic mean. We reserve one observation at each end and allow half a unit in the last printed place for every bound and mean.</p>':
   '<h3>From a bed to an ion</h3><p>56 groups in halite and sylvine. The six Mine 2 potassium values reconstruct the fluid before sylvite precipitation. Magnesium and calcium are analytical means.</p>')+
   '<div>'+bad.map(t=>jump(tab+'/'+t.key,t.key+' · '+t.element)).join(' · ')+'</div>'+
   field('Table and row · host or depth',s.hosts.map(t=>[t.key,keyName(t)]),'T2-3')+
   warn('Ultramicrochemical analysis. Counts are per element. The authors give single-measurement errors of 15–23% for K and Mg and 37–43% for Ca. A possible mean does not establish analytical accuracy.')+
   jump('shafts/54','Mine 2 map')+' · '+link(u.article+'#page=7','Method')+' · '+link(u.article+'#page=9','K reconstruction')+' · '+csv('hosts','Samples')+' · '+csv('ions','All 168 fields'))
  draw(k=>{
   const t=liquid(k),cells=s.ions.filter(r=>r.key===k)
   return post(t.area+' · '+t.host,esc([t.bed,t.borehole?'Borehole '+t.borehole:'',t.depth_m?t.depth_m+' m':'',t.plot?'Plot '+t.plot:''].filter(Boolean).join(' · '))+'<br>'+link(t.url,'Table '+t.table+' · row '+t.row)+' · '+url(k))+
    cells.map(r=>post(r.element+' · '+(r.g_L==='…'?'unreported':r.g_L+' g/L'),esc(r.basis+(r.analyses?' · n = '+r.analyses:''))+(r.minimum?'<br>Range '+esc(r.minimum+'–'+r.maximum)+' g/L':'')+(r.check&&(check||r.check==='outside')?'<br>Possible mean '+r.mean_floor+'–'+r.mean_ceiling+' g/L':''))+
     (r.check==='outside'?warn('The printed mean falls outside these limits. Check the original worksheet before using this field.'):'' )).join('')+
    (t.solid_Br_ppm?post('Solid halite',esc(t.solid_Br_ppm)+' ppm Br. This field belongs to the host.'): '')+
    (t.table==='2'?post('Mine 2 · potash bed III','The article gives the mine and bed. The shaft point cannot locate the sampled face.'): '')+
    jump((check?'ions/':'check/')+k,check?'Back to samples':'Test the mean')
  })
 }else if(tab==='growth'){
  set('<h3>Calcium through two generations</h3><p>The authors compared earlier and later halite within each of four small plates. All four later populations have higher reported Ca. Select a line to see the sample and counts.</p>'+
   field('Table 5 · area and borehole',s.stages.map(t=>[t.key,t.area+' · '+t.borehole]),'T5-3')+
   warn('These comparisons use separate groups of inclusions. They do not follow one trapped fluid through time. The large single-analysis error for Ca limits interpretation.')+
   '<h3>Which phase came first?</h3><p>The replacement direction depends on the setting. A daughter crystal formed inside trapped fluid answers a different question from a replacement in the rock.</p>'+
   s.growth.map(t=>post(t.earlier+' → '+t.later,esc(t.area+' · '+t.level)+'. '+esc(t.note)+' '+link(t.url,'PDF '+t.pdf))).join('')+
   csv('growth','Growth evidence')+' · '+csv('stages','Recalculate Ca')+' · '+article)
  draw(k=>{
   const t=s.stages.find(r=>r.key===k)
   const x=v=>12+v*2.16
   return svg(226,'Calcium in grams per litre in sedimentary and diagenetic halite',
    word(10,17,'● Sedimentary',mint)+word(158,17,'● Diagenetic',gold)+
    [0,50,100,150].map(v=>'<path d="M'+x(v)+' 29v168" stroke="#294456"/>'+word(x(v),215,String(v),'#b4c6d3','middle')).join('')+
    s.stages.map((r,i)=>{
     const y=60+i*42,a=x(r.earlier_g_L),b=x(r.later_g_L)
     return '<g data-pp="'+r.key+'"><rect x="0" y="'+(y-28)+'" width="350" height="39" fill="'+(r===t?'#173e4b':'transparent')+'"/>'+
     word(9,y-11,r.area)+word(338,y-11,r.ratio+'×',gold,'end')+
     '<path d="M'+a+' '+y+'H'+b+'" stroke="#a6c5d8" stroke-width="2"/><circle cx="'+a+'" cy="'+y+'" r="4" fill="'+mint+'"/><circle cx="'+b+'" cy="'+y+'" r="4" fill="'+gold+'"/></g>'
    }).join(''))+
    post(t.area+' · '+t.depth_m+' m','Borehole '+t.borehole+' · '+link(t.url,'Table 5')+' · '+url(k))+
    tbl([['Earlier · n = '+t.earlier_n,t.earlier_g_L+' g/L'],['Later · n = '+t.later_n,t.later_g_L+' g/L'],['Change','+'+t.difference+' g/L']])+
    (k==='T5-3'?post('Check the count','The 450–456 m interval also gives 7.6 g/L but lists ten analyses. Keep the two counts separate. '+jump('ions/T4-4','Table 4')):'')
  })
 }else if(tab==='heat'){
  set('<h3>Halite · homogenization</h3><p>Table 6 groups inclusions containing sylvine or carnallite daughter crystals by deposit material. The two Petrykau rows are separate in the source.</p>'+
   tbl(s.thermal.map(t=>[t.area+' · '+t.deposit,t.low_C+'–'+t.high_C+' °C']))+
   link(u.article+'#page=12','Table 6')+' · '+csv('thermal','Temperature ranges')+
   '<h3>Gas in halite inclusions</h3>'+
   ['1','2'].map(k=>{const a=s.gases.filter(t=>t.row===k)
    return post(a[0].basin+' · n = '+a[0].analyses,'Mass spectrometry · mean and range by volume')+tbl(a.map(t=>[t.species,t.mean_vol_pct+'% · '+t.range_vol_pct+'%']))}).join('')+
   warn('These gas summaries cover basins. Applying them to a single shaft or temperature row would overstate the evidence.')+
   link(u.article+'#page=13','Table 7')+' · '+csv('gases','Gas groups')+' · '+article)
 }else if(tab==='malta'){
  const m=s.Malta
  set('<h3>Malta · which quarry is 32?</h3><p>A paper places Piccolo Fewda at Quarry 32, with a northing outside Malta. The regulator lists SM32 on Valletta Road and Piccolo Feudo under SM42. No coordinates were transferred. The links below lead to live registers. Archived copies of the Maltese registers and permits were unavailable.</p>'+
   jump('malta/68','SM32')+' · '+jump('malta/74','SM42')+' · '+link(u.bianco+'#page=9','Paper §3.1')+
   field('Register row · code and application',m.map(t=>[t.row,t.row+' · '+(t.codes||t.place)+' · '+t.ep]),'68')+
   '<h3>Three permit conflicts</h3><p>Register activity says softstone. Each linked permit cover says hardstone.</p>'+
   ['1','8','30'].map(i=>jump('malta/'+i,m[+i-1].codes)).join(' · ')+
   warn('133 register rows use 86 distinct codes including aliases. Some rows cover multiple quarries or stages. A grant can concern waste alone. No current extraction or exact position is inferred.')+
   post('Naxxar and Gozo','Five Naxxar codes are possible leads for MLT0003. No register locality matches Żebbuġ for MLT0004. Both USGS facilities remain unplaced. '+link(s.yearbook.find(t=>t.id==='MLT0003').url,'USGS'))+
   link(u.era,'ERA register')+' · '+link(u.inert,'Inert-waste list')+' · '+csv('Malta','133 entries')+' · '+csv('applications','52 tests')+' · '+link('#quarries/MT','Community map'))
  draw(k=>{
   const t=m[+k-1],a=s.applications.find(r=>r.match===k)
   const near=m.filter(r=>r!==t&&r.codes&&r.codes.split(' ').some(c=>t.codes.split(' ').includes(c)))
   return post((t.codes||'No code')+' · '+t.place,esc(t.ep)+' · '+url(k))+
    tbl([['Register status',t.status],['Activity tags',t.topics],['Register material',t.rock||'Unspecified'],['Cover material',t.cover_rock||(!t.document?'No linked permit':t.cover_ep?'Unspecified':'Cover unavailable')],
     ['Grant dates',t.grant_dates||'—'],['Publication dates',t.published||'—'],['Inert list',a?a.test+' · row '+a.row:'No matching application']])+
    (t.document?link(t.document,t.cover_ep?'Permit · '+t.cover_ep:'Permit link · cover unchecked'):'')+
    (t.note?warn(t.note):'')+(near.length?'<h3>Same or related codes</h3>'+near.map(r=>jump('malta/'+r.row,'Row '+r.row+' · '+r.ep)).join(' · '):'')
  })
 }else if(tab==='coverage'){
  set('<h3>Eleven community extracts</h3><p>Compare what community mapping adds in the Balkans, Baltic region and Belarus. The same object can appear in more than one extract.</p>'+
   field('January 2026 · download area',s.coverage.map(t=>[t.code,t.name+' · '+t.visible+' displayed']),'BY')+
   warn('Outlines may span part of a working or several excavations. Material tags are optional. The separate inventory and USGS counts use different definitions. Never add the three counts together.')+
   osm()+' · '+csv('coverage','Extract checks')+' · '+link(repo+'OSM-review.csv','Holds'))
  draw(k=>{
   const t=s.coverage.find(r=>r.code===k)
   return post(t.name,link('#quarries/'+k,'View mapped outlines')+' · '+url(k))+
    tbl([['Delivered polygons',t.delivered],['Displayed in unit',t.visible],['With names',t.named],['Product or resource',t.material],['Holds by source',t.held],['Inventory records',t.inventory],['USGS IDs unplaced',t.yearbook_gaps]])+
    link(t.url,'Geofabrik · '+t.utc.slice(0,10))+' · '+link(t.url+'.md5','Checksum')
  })
 }
}
