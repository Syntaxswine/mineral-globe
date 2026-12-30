// Map points, public mine records and analytical evidence have different scopes.
function armeniaCard(id){
 const s=armeniaStudy,t=s.cards.find(a=>a.site&&a.site===id)
 const jump=(k,l)=>'<button type="button" class="mineAction" data-sh="armenia/'+k+'">'+esc(l)+' ↗</button>'
 if(['NEU-4','NEU-22'].includes(id))return '<section class="pyr irCard"><b>Kajaran · deposit context</b><p>These brines and carbonic inclusions belong to distinct vein types. The facility point does not locate a wafer.</p>'+jump('fluids/19','Compare three populations')+jump('cards/57','Check the coordinates')+'</section>'
 if(!t)return ''
 const q=s.ops.find(r=>r.map_id===t.id)
 return '<section class="pyr irCard"><b class="pyrLead">Passport · '+t.year+'</b><p>'+esc(t.status)+' at the time of the cover entry. The pin is a coarse deposit reference.</p>'+
  jump('cards/'+t.id,'Compare the printed coordinates')+(q?jump('ore/'+q.row,'Operator reports · 2023–24'):'')+
  (t.id===60?jump('grid','Check the two Shahumyan entries')+jump('fluids/22','Trace the vein stages'):t.id===27||t.id===31?jump('chart/'+(t.id===27?'A06':'B05'),'1981 · group temperatures'):'')+'</section>'
}
function armeniaView(focus,{go,repo,pick}){
 const s=armeniaStudy,root=$('shBody')
 const [tab='map',arg='']=focus?focus.split('/'):['map']
 const route=(k,t,on=false)=>go('armenia/'+k,t,on)
 const pin=t=>t?.site?go('map/'+t.site,'Open '+t.site):''
 const linkRow=(k,l)=>link('#registers/armenia/'+k,l)
 const csv=(k,l)=>link(repo+'Armenia-'+k+'.csv',l)
 const intro='<section id="armeniaPanel"><h3>Armenia · from maps to measurements</h3><nav class="irTabs">'+
  Object.entries({map:'Geological fund',cards:'53 passports',pairs:'Shared coordinates',ore:'Ore extracted',names:'Mine names',bounds:'Excavation outlines',grid:'Two grids',order:'Growth order',chart:'1981 figure',fluids:'Fluid groups'}).map(([k,t])=>route(k,t,k===tab)).join('')+'</nav>'
 const set=html=>{root.innerHTML=intro+html+'</section>'}
 const table=a=>'<table><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v))+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const article=(title,body)=>'<article><b>'+esc(title)+'</b><p>'+body+'</p></article>'
 const record=id=>s.cards.find(t=>t.id===Number(id))
 const field=(title,items,start)=>'<div class="irSelect">'+pick('amSelect',title,items.map(([k,t])=>[String(k),t]),items.some(t=>String(t[0])===arg)?arg:String(start))+'</div><div id="amResult"></div>'
 const redraw=fn=>{
  const f=$('amSelect')
  f.onchange=()=>$('amResult').innerHTML=fn(f.value)
  f.onchange()
 }
 const change=k=>{const f=$('amSelect');f.value=String(k);f.onchange()}
 const src=link
 const xy=(x,y)=>[(+x-43.32)*91+8,(41.47-y)*120+13]
 const northOutline=s.outline.flat().map(poly=>'M'+poly.map(([x,y])=>xy(x,y).map(v=>v.toFixed(1)).join(',')).join('L')+'Z').join('')
 const dot=(x,y,r,col,text,attrs='')=>{
  const [a,b]=xy(x,y)
  return '<circle cx="'+a.toFixed(2)+'" cy="'+b.toFixed(2)+'" r="'+r+'" fill="'+col+'" '+attrs+'><title>'+esc(text)+'</title></circle>'
 }
 const fig=(label,marks)=>'<svg id="amMap" viewBox="0 0 344 337" role="img" aria-label="'+esc(label)+'"><path d="'+northOutline+'" fill="#10374a" fill-rule="evenodd" stroke="#427489" stroke-width="1.1"/>'+marks+'<path d="M16 304v5h54v-5" stroke="#aacad5"/><g fill="#b6cedb" font-size="11"><text x="16" y="325">≈ 50 km</text><text x="307" y="22">N ↑</text></g></svg>'
 const mark=(x,y)=>dot(x,y,6,'none','Selected','stroke="#fff" stroke-width="1.6" pointer-events="none"')
 const controls=()=>{$('amResult').onclick=e=>{const p=e.target.closest('[data-am-dot]');if(p)change(p.dataset.amDot)}}
 const pairLink=n=>{
  const p=s.pairs.find(t=>t.first===n||t.second===n),r=s.forms.find(t=>t.id===n)
  return p?'<p>'+route('pairs/'+p.first,'Compare matching minute pairs')+'</p>':
   r?article(r.title,esc(r.note)+' '+src(r.cover,'Cover')+' · '+src(r.field,'Printed position')):''
 }
 const index=new Map(s.map.map(t=>[t[0],t]))
 if(tab==='map'){
  const colors={Water:'#68baff',Occurrence:'#f3b566',Deposit:'#5dd6be'}
  const dots=s.map.map(([id,x,y,k,ore])=>dot(x,y,1.65,colors[k],id+' · '+ore,'data-am-dot="'+id+'"')).join('')
  set('<h3>Which references describe a working?</h3><p>The national map has 855 solid deposits, 553 occurrences and 57 water entries. The English “mine” category includes water. The Russian version says deposit. Only 12 references here enter the globe’s mine count.</p>'+
   field('Fund ID · published category',s.map.map(([id,x,y,k,m])=>[id,id+' · '+m+' · '+k]),60)+
   '<p>Select any marker or use the menu for overlapping positions. Original map labels may be mistranslated. No extraction is inferred from these colours.</p>'+
   route('cards','Review working evidence')+' · '+route('names','Compare 163 names')+
   '<p>'+src('https://www.geo-fund.am/en','Republican Geological Fund')+' · '+csv('map','Marker checks')+' · '+csv('catalogue','1,401 listed files')+' · '+csv('sources','Source fingerprints')+'</p>')
  redraw(k=>{
   const [id,x,y,kind,m,ru,status,reg,p,j,url]=index.get(+k),t=record(k)
   return fig('Armenian survey positions, north up',dots+mark(x,y))+
    '<small>Mint · deposit &nbsp; Gold · occurrence &nbsp; Blue · water<br>White ring · selected map record</small>'+
    article('RGF '+k+' · '+kind,esc(m+' / '+ru)+'<br>'+y.toFixed(5)+'° N · '+x.toFixed(5)+'° E<br>'+linkRow('map/'+k,'Link to this reference'))+
    (url?article('One exact title in each index',esc(reg)+' · '+src('https://www.geo-fund.am/en/passports_of_mines_and_ore_occurrences?page='+p,'Page '+p+', row '+j)+' · '+src(url,'Passport')):
     note(status==='Repeated'?'Two map entries and two documents share this title. No automatic pairing.':'No exact passport title in this catalogue.'))+
    (t?route('cards/'+k,'Read the field check')+pin(t):s.follow.some(v=>v.id===id)?route('bounds/'+(1+s.hits.findIndex(v=>v.source==='RGF'&&+v.id===id)),'Follow the excavation evidence'):'<small>Outside the first 53 checks.</small>')+pairLink(id)
  })
  controls()
 }else if(tab==='cards'){
  set('<h3>Does field 009 agree with the map?</h3><p>Read the industrial status on the cover, then compare each printed coordinate with the online marker. The screen allows half a minute per axis. No datum correction.</p>'+
   field('Passport · cover year',s.cards.map(t=>[t.id,t.id+' · '+t.name+' · '+t.year]),60)+
   '<p>'+route('cards/84','Two Echmiadzin sands')+' · '+route('cards/40','Shamlugh conflict')+'</p>'+csv('passports','All 53 checks'))
  redraw(k=>{
   const t=record(k),v=index.get(t.id)
   return article(t.name+' · '+t.year,esc(t.status)+' · '+src(t.cover,'Cover')+' · '+src(t.field,'Field 009'))+
    table([['Print · N then E (° ′)',t.field_009_N_E],['Map · ° N, ° E',Number(t.lat).toFixed(5)+', '+Number(t.lon).toFixed(5)],
     ['Map minus print · N, E',t.delta_N_sec===''?'Withheld':t.delta_N_sec+'″, '+t.delta_E_sec+'″'],['Approx. separation',t.separation_km===''?'Withheld':t.separation_km+' km'],['Check',t.comparison]])+
    note(t.decision)+(t.id===40?'<p>The two sources agree. Their point is 31.1 km from the named settlement. The passport places the working 10 km from Akhtala station. Check a surveyed working plan before locating the mine.</p>'+src('https://www.geonames.org/616239','Settlement'):
     [84,1398].includes(t.id)?'<p>One form describes ground southwest of the railway station. The other describes ground near the Zvartnots ruins. These are positional leads under a repeated title.</p>'+route('cards/'+(t.id===84?1398:84),'Compare the other record'):
     t.id===75?route('bounds/1','A second copy of the form'):[52,60].includes(t.id)?route('grid','Test the two positions'):t.id===57?route('fluids/19','Kajaran · inclusion groups'):'')+
    '<p>'+route('map/'+k,'Find on survey')+' '+pin(t)+(t.operator_row?' '+route('ore/'+t.operator_row,'Check the operator'):'')+'</p>'+linkRow('cards/'+k,'Link to this check')+pairLink(t.id)
  })
 }else if(tab==='ore'){
  set('<h3>Who reported extraction?</h3><p>Ten operators reported metallic ore extraction in 2023 and 2024. Follow the company between two EITI tables. These are company totals. A subsite or specimen inherits no output.</p>'+
   field('Table 4.2.2 · company key',s.ops.map(t=>[t.row,t.row+' · '+t.operator_key+' · '+t.deposit]),7)+
   '<small>t · tonnes as printed &nbsp; wmt · wet metric tonnes &nbsp; dmt · dry metric tonnes. No conversion or summing across moisture bases.</small>'+csv('extraction','Both years'))
  redraw(i=>{
   const r=s.ops[+i-1],t=record(r.map_id)
   return article(r.deposit+' · '+r.operator_key,esc(r.ore)+' ore')+table([['2023',fmt(r.extracted_2023)+' '+r.unit],['2024',fmt(r.extracted_2024)+' '+r.unit]])+
    src(r.site_url,'Table 4.2.1 · row '+r.operation)+' · '+src(r.extraction_url,'Table 4.2.2 · row '+r.row)+
    '<p>'+(t?route('cards/'+r.map_id,'Check the passport')+' '+pin(t):route('map/'+r.map_id,'Arjut · name lead only'))+'</p>'+
    (r.map_id===60?route('fluids/22','Stage evidence'):r.map_id===57?route('fluids/19','Brines and carbonic inclusions'):'')
  })
 }else if(tab==='names'){
  const leads=s.geo.filter(t=>t.code!=='PPL').sort((a,b)=>a.nearest_km-b.nearest_km)
  const dots=leads.map(t=>dot(t.lon,t.lat,2.35,'#ffc67e',t.label,'data-am-dot="'+t.id+'"')).join('')
  set('<h3>Does the mine name identify a deposit?</h3><p>GeoNames lists 163 mine references. Seven have a solid geological marker within 250 m. The displayed names may describe a material or a generic excavation.</p>'+
   field('Nearest first · GeoNames',leads.map(t=>[t.id,t.label+' · '+t.id]),leads[0].id)+
   '<small>Gold · mine names &nbsp; Mint · nearest solid marker<br>Approximate centre distance only. No records merged.</small>'+
   src('https://www.geonames.org/','GeoNames')+' · '+src('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+csv('leads','Spatial comparisons'))
  redraw(k=>{
   const t=leads.find(r=>r.id===k),[id,x,y,kind,m]=index.get(t.nearest_id)
   return fig('Mine names and closest solid marker',dots+dot(x,y,4,'#60efc7',m)+mark(t.lon,t.lat))+
    article(t.label+' · '+t.code,src(t.url,'GeoNames '+k)+'<br>'+esc(kind+' · '+m)+' · '+t.nearest_km+' km<br>'+route('map/'+id,'Compare RGF '+id))+pairLink(id)
  })
  controls()
 }else if(tab==='pairs'){
  set('<h3>One coordinate, how many workings?</h3><p>Five pairs of passports give identical coordinates to the minute. Select a pair to compare the covers, printed heights and online markers.</p>'+
   field('First fund ID · locality',s.pairs.map(r=>[r.first,r.assessment.split(' · ')[0]+' · '+r.first+' / '+r.second]),27)+
   csv('pairs','Five comparisons')+' · '+csv('forms','Supporting fields')+' · '+csv('sources','Originals and hashes'))
  redraw(k=>{
   const p=s.pairs.find(t=>t.first===+k)
   const [a,b,c,d]=p.minutes.split(' ')
   return article(a+'°'+b+'′ N, '+c+'°'+d+'′ E','Map markers about '+fmt(Math.round(+p.map_km*1000))+' m apart. ' +esc(p.assessment))+
    [p.first,p.second].map(n=>{
     const r=s.forms.find(t=>t.id===n)
     return article(r.year+' · '+r.title,(r.height?esc(r.height)+' m · ':'')+src(r.cover,'Cover')+' · '+src(r.field,'§'+r.section)+
      '<br>'+route('map/'+n,'RGF '+n)+(r.note?'<br>'+esc(r.note):''))
    }).join('')+
    (k==='27'?note('The closest solid marker to the GeoNames gold mine is for coal (3.940 km). The gold reference is 3.962 km away. The 22 m difference cannot resolve a minute-rounded location.')+
     route('names/13157389','Compare mine name')+' · '+route('fluids/6','Zod · secondary inclusions'):
     k==='75'?route('bounds/1','Compare the two copies'):k==='57'?route('fluids/19','Kajaran · brine evidence'):k==='36'?go('map/MV-19831','Shared outline'):'')+
    '<p>'+linkRow('pairs/'+k,'Link to this pair')+'</p>'
  })
 }else if(tab==='bounds'){
  const cases=s.hits.map((t,i)=>[i+1,t.source+' '+t.id+' · '+t.footprint])
  const choice=id=>s.hits.findIndex(t=>t.source==='RGF'&&+t.id===id)+1
  const x=v=>+(15+(v-8470500)*.097).toFixed(1),y=v=>+(18+(4456400-v)*.097).toFixed(1)
  const path=a=>'M'+a.map(([u,v])=>x(u)+','+y(v)).join('L')+'Z'
  const sketch=k=>'<svg id="amPlan" class="amFig" viewBox="0 0 336 228" role="img" aria-label="Aramus. Four register locations in one satellite polygon. Small gold block traced from the Avag plan.">'+
   '<path d="'+s.aramus.coordinates.map(path).join('')+'" fill="#124947" fill-rule="evenodd" stroke="#5fcbbe"/>'+
   '<path d="'+path(s.block.map(t=>[t.east,t.north]))+'" stroke="#ffe093" fill="#ffb450" stroke-width="1.6"/>'+
   s.plan.map((r,i)=>'<circle cx="'+x(r.east)+'" cy="'+y(r.north)+'" r="4" fill="'+(k===r.id?'#ffcd73':'#e9f7fd')+'"/><text x="'+x(r.east)+'" y="'+(y(r.north)+(i===2?19:-9))+'" fill="white" text-anchor="middle" paint-order="stroke" stroke="#0a1b26" stroke-width="2" font-size="12">'+r.id+'</text>').join('')+
   '<path d="M18 202v5h48.5v-5" stroke="white"/><text x="18" y="221" fill="white" font-size="12">500 m</text><text x="294" y="219" fill="white" font-size="12">N ↑</text></svg>'
  set('<h3>What lies inside the outline?</h3><p>37 point and polygon pairs. A printed position can repeat a mapped one. A single excavation can contain many references.</p>'+
   '<p>'+route('bounds/1','Jrvezh')+' · '+route('bounds/'+choice(468),'Aramus')+' · '+route('bounds/'+choice(60),'Shahumyan')+'</p>'+
   field('Source point · satellite outline',cases,choice(468))+
   note('Maus (MV) and Tang & Werner (TW) map land use. An inside distance measures the nearest edge, including holes. It says nothing about ownership or the age of an excavation.')+
   csv('footprints','All pairs')+' · '+csv('followup','Five follow-up forms')+' · '+linkRow('bounds','Return to Aramus'))
  redraw(i=>{
   const t=s.hits[+i-1],k=+t.id,g=t.source==='GeoNames',site=g?s.geo.find(q=>q.id===t.id).label:index.get(k)[4]
   const summary=article(t.source+' '+k+' · '+site,t.footprint+' · about '+Math.round(t.inside_edge_m)+' m inside<br>'+
     route(g?'names/'+k:t.source==='Field009'?'cards/'+k:'map/'+k,'Source point')+' · '+go('map/'+t.footprint,'Open '+t.footprint))
   if(k===428||k===75){
    const a=record(75),b=s.follow[0]
    return summary+article('Jrvezh · two copies of passport 6','The forms repeat Vardashen as an alternate name, the signatures, acceptance date of 29 December 1983 and 40°11′ N, 44°36′ E. The cover records basalt working. The two catalogue regions differ.')+
     '<p>'+src(a.cover,'Yerevan cover')+' · '+src(a.field,'p. 3')+'<br>'+src(b.cover,'Kotayk cover')+' · '+src(b.field,'p. 2')+'</p>'+
     note('The point printed on both forms agrees with RGF 428. RGF 75 lies 4.622 km away. Count the form once. Its rounded coordinate cannot identify a particular face.')+
     route('cards/75','Compare 75')+' · '+route('map/428','Compare 428')
   }
   if(t.footprint==='MV-21010')return summary+sketch(t.id)+
    '<small>Mint · satellite outline &nbsp; Gold · block 1-A<br>Numbered dots · map references</small>'+
    article('Aramus · four records, one outline','The small gold area comes from the 2008 Avag plan (RGF 468). Under a trial Pulkovo 1942 zone 8 grid the entire block sits inside MV-21010. The nearest of the four markers belongs to a different section.')+
    table(s.plan.map(q=>['RGF '+q.id,Math.round(q.to_block_m)+' m to block']))+
    '<p>'+src(s.block[0].url,'1:500 plan')+' · '+csv('block','Five corners')+' · '+csv('plan','Distances')+'</p>'+
    note('The trace gives about 3,106 m² against 3,180 m² printed. The datum remains provisional. The approximate sketch cannot replace a parcel plan.')+
    s.follow.slice(1).map(q=>article(q.title,route('bounds/'+choice(q.id),'RGF '+q.id)+' · '+src(q.field,'Field 009')+'<br>'+q.field_009_N_E)).join('')
   if(k===60)return summary+note('The online point is only about five metres inside. The passport’s minute-rounded position falls outside both inventories. This is an edge-sensitive result.')+route('grid','Try the survey grids')
   return summary+note('A shared footprint alone cannot establish a match.')+linkRow('bounds/'+i,'Link to this pair')
  })
 }else if(tab==='grid'){
  set('<h3>Which grid fits Shahumyan?</h3><p>Table 26 gives six bounding rectangles with eastings over 8.6 million metres. Its WGS84_38N label fails a literal UTM test for both entries. The survey chapter describes Gauss–Krüger zone 8 (GK8).</p>'+
   field('Projection check',[[1,'GK8 · conditional reconstruction'],[2,'UTM 38N · literal table label']],1)+
   note('A rectangle can include empty ground. The mine’s own survey transform has not been recovered. These tests do not identify a collar or a fluid sample.')+
   s.evidence.slice(-4).map(r=>article(r.locator,esc(r.observation)+' '+esc(r.limit)+' '+src(r.url,'p. '+r.page))).join('')+
   csv('extents','Original bounds')+' · '+csv('trials','48 comparisons'))
  redraw(k=>{
   const rows=s.trials.filter(t=>t.trial===(k==='1'?'GK8 scenario':'WGS84_38N'))
   const marks=rows.filter(t=>t.dataset==='SHA')
   const x=v=>18+(v-8619000)*.038,y=v=>12+(4348000-v)*.038
   const plot=k==='1'?'<svg class="amFig" viewBox="0 0 342 276" role="img" aria-label="Six reported extents with two map markers and two passport points">'+
    s.extents.map(t=>'<rect x="'+x(+t.east_min)+'" y="'+y(+t.north_max)+'" width="'+(t.east_max-t.east_min)*.038+'" height="'+(t.north_max-t.north_min)*.038+'" fill="#63bef4" fill-opacity=".08" stroke="#5294b6"/>').join('')+
    marks.map(t=>'<circle cx="'+x(t.easting)+'" cy="'+y(t.northing)+'" r="'+(t.coordinates==='map'?6:3.7)+'" fill="'+(t.coordinates==='map'?'none':t.id===60?'#73ebcc':'#ffc172')+'" stroke="'+(t.id===60?'#73ebcc':'#ffc172')+'" stroke-width="1.6"/>').join('')+
    '<path d="M19 245v5h38v-5" stroke="white"/><text x="18" y="265" font-size="12" fill="white">1 km</text></svg><small>Gold · 1983 &nbsp; Mint · 2009<br>Ring · online marker &nbsp; Solid · printed minute pair</small>':''
   return plot+marks.map(t=>{
    const b=rows.filter(v=>v.id===t.id&&v.coordinates===t.coordinates)
    return article(record(t.id).year+' · '+t.coordinates+' · '+b.filter(v=>v.inside).length+'/6','E '+fmt(Math.round(t.easting))+' · N '+fmt(Math.round(t.northing))+
      '<br>'+b.filter(v=>v.inside).map(v=>v.dataset).join(' · '))}).join('')+
    route('cards/52','1983 passport')+' · '+route('cards/60','2009 passport')+' · '+route('fluids/22','Compare the fluids')
  })
 }else if(tab==='order'){
  set('<h3>Which event left the inclusions?</h3>'+
   article('Zod · fractures in earlier grains','Pyrite occurs along fractures in magnetite. Quartz from productive associations contains lines of secondary inclusions. '+route('fluids/5','Compare groups'))+
   article('Meghradzor · the temperature rises','The described sequence puts Au–Te after the polymetallic stage. Its reported temperatures are higher. '+route('fluids/12','See the measurements'))+
   article('Kajaran · different endpoints','A vapour bubble may disappear while solid halite remains. The dissolution temperature supplies the final endpoint for the brines. '+route('fluids/19','Inspect the two transitions'))+
   article('Shahumyan · a fractured host','Early quartz and pyrite precede base metals. Tellurides occur in fractured sulfides. The authors suggest boiling during precious-metal deposition and later dilution. '+route('fluids/23','Stage 2b'))+
   s.evidence.slice(0,7).map(t=>article(t.locator+' · '+({arar2:'1981',kajaran:'Kajaran',segyarra:'Shahumyan'})[t.source],esc(t.observation)+' '+esc(t.limit)+' '+src(t.url,'PDF '+t.page))).join('')+
   csv('evidence','Observations and limits'))
 }else if(tab==='chart'){
  set('<h3>Read the 1981 temperature ranges</h3><p>Grigorian and colleagues plotted 91 intervals for three deposits. Each bar describes a group. Its length conveys the range, not a count. The temperature axis descends as in the original.</p>'+
   field('Figure 1 · panel and sample label',s.marks.map(r=>[r.mark,r.mark+' · '+r.deposit+' · '+r.sample_reading]),'A06')+
   '<small>Read from the scan to about 5 °C. A question mark flags an uncertain label. Bar order follows the scan from top to bottom. Repeated labels need not identify the same generation.</small>'+
   csv('intervals','Intervals')+' · '+csv('pixels','Pixel bounds'))
  redraw(k=>{
   const t=s.marks.find(r=>r.mark===k),arr=s.marks.filter(r=>r.deposit===t.deposit)
   const x=v=>40+(405-v)*.98
   const height=arr.length*10+40
   return article(t.deposit+' · '+t.sample_reading,'≈ '+t.approx_low_C+'–'+t.approx_high_C+' °C · '+t.quality+'<br>'+src(t.url,'Article p. 68')+' · '+src(t.issue,'Bound issue')+' · '+linkRow('chart/'+t.mark,'Link to bar'))+
    '<svg id="amChart" class="amFig" viewBox="0 0 330 '+height+'" role="img" aria-label="Approximate group intervals in degrees Celsius for '+t.deposit+'">'+
    [400,350,300,250,200,150].map(v=>'<path d="M'+x(v)+' 22V'+(height-6)+'" stroke="#2a4855"/><text x="'+x(v)+'" y="15" fill="#c7dfed" text-anchor="middle" font-size="11">'+v+'</text>').join('')+
    arr.map((m,i)=>{
     const y=30+i*10,on=m.mark===k
     return '<g data-am-dot="'+m.mark+'"><title>'+esc(m.mark+' · '+m.sample_reading+' · ≈ '+m.approx_low_C+'–'+m.approx_high_C+' °C')+'</title><rect x="0" y="'+(y-5)+'" width="330" height="10" fill="'+(on?'#254259':'transparent')+'"/><text x="3" y="'+(y+3)+'" font-size="9" fill="'+(on?'#ffcb77':'#a8bbcd')+'">'+m.mark+'</text><path d="M'+x(m.approx_high_C)+' '+y+'H'+x(m.approx_low_C)+'" stroke="'+(on?'#ffc375':'#67d8c9')+'" stroke-width="'+(on?5:3)+'" stroke-linecap="round"/></g>'
    }).join('')+'</svg>'+
    '<p>'+route('chart/A06','Zod')+' · '+route('chart/B05','Meghradzor')+' · '+route('chart/C01','Tei')+'</p>'+
    route('fluids/'+({Zod:5,Meghradzor:11,Tei:16})[t.deposit],'Compare the text')+
    note('Individual bars lack a reliable mineral or generation key. The two copies reproduce the same scan.')
  })
  controls()
 }else if(tab==='fluids'){
  set('<h3>Which fluid was measured?</h3><p>24 published group summaries. Th means homogenisation temperature. A bubble fraction describes volume. It cannot supply a dissolved concentration.</p>'+
   field('Study · deposit and setting',s.fluids.map((t,i)=>[i+1,t.deposit+' · '+t.setting]),19)+
   '<p>'+route('fluids/5','Zod')+' · '+route('fluids/11','Meghradzor')+' · '+route('fluids/14','Tei')+' · '+route('fluids/19','Kajaran')+' · '+route('fluids/22','Shahumyan')+'</p>'+
   csv('fluids','All 24 groups')+' · '+route('order','Read the growth evidence'))
  redraw(k=>{
   const t=s.fluids[+k-1],n=t.deposit
   const rows=s.fluids.map((v,i)=>[v,i+1]).filter(([v])=>v.deposit===n)
   return article(n+' · '+t.setting,esc(t.detail))+
    table([['Th (°C)',t.Th_C],['Salinity (wt%)',t.salinity_wt||'Unreported here'],['Basis',t.salinity_basis]])+
    src(t.url,'Source · PDF '+t.pdf)+' · '+linkRow('fluids/'+k,'Link to group')+
    '<h3>Other groups at '+n+'</h3>'+rows.filter(([,i])=>i!==+k).map(([v,i])=>'<p>'+route('fluids/'+i,v.setting)+'<br>'+esc(v.Th_C)+' °C</p>').join('')+
    (n==='Shahumyan'?note('No individual underground position or assay is supplied by the conference abstract. The thesis-level data remain unverified.')+route('grid','Compare coordinates'):
     n==='Kajaran'?route('cards/57','Check the map')+note('Do not pair the brine and carbonic ranges as if they belonged to one inclusion.'):
     route('chart/'+({Zod:'A06',Meghradzor:'B05',Tei:'C01'})[n],'See the original intervals'))+
    (n==='Zod'?route('fluids/6','Compare secondary trails'):n==='Shahumyan'?pin(record(60)):'')
  })
 }
}
