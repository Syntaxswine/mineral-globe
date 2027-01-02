// Map references, measured sections and mine names have different identities.
const ishLayer=(()=>{
 const code=t=>t.symbol+t.number
 const title=t=>(t.sheet==='kil'?'Kilij':'Ishpushta–Barfak')+' · '+code(t)+' · '+t.key
 function add(dest,rows){
  for(const [tab,layer]of [['openings','dISmap'],['gazetteer','dISgaz'],['kamar','dISgem']]){
   for(const t of ishData[tab])if(t.site){
    const name=t.name||title(t),material=t.sheet?'Coal':tab==='kamar'?'Emerald':''
    const words=[name,t.key,t.site,t.kind,t.aliases,t.district,t.province,material,'Afghanistan'].join(' ')
    dest.set(t.site,{...t,tab,layer,name,words})
    rows.push([+t.lon,+t.lat,name,'Afghanistan',material,'',t.kind,t.site])
   }
  }
 }
 function card(t){
  const note=t.sheet?'Historical map symbol · 1∶5,000. '+(t.key[1]==='L'?'Line midpoint. ':'')+'This layer includes exploration work.':
    t.tab==='gazetteer'?'GeoNames · place name only. Production unverified.':'Mining area · exact sampling point unknown.'
  return '<h3>'+esc(t.name)+'</h3><p>'+esc(t.kind)+' · '+esc(t.district)+'</p><p>'+esc(note)+'</p><button class="mineAction" data-sh="ish/'+t.tab+'/'+t.key+'">Inspect the evidence ↗</button>'
 }
 return {add,title,code,card,passes:(t,v)=>!!t?.site?.startsWith('ISH-')&&(t.layer===v||v==='dISadit'&&t.kind==='Adit')}
})()

function ishView(focus,{go,pick,repo}){
 const d=ishData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('ish/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Ish-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="img" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const ref=(k,id,s)=>jump(k+'/'+id,s||id)
 const plate=i=>src('p'+i+'.jpg','Plate '+i)
 const shown=t=>anchor('mine/'+t.site,'Open on globe ↗')
 const coord=t=>[Number(t.lat).toFixed(5)+'° N, '+Number(t.lon).toFixed(5)+'° E',[t.district,t.province].filter(Boolean).join(' · ')].join(' · ')
 const kg=t=>t.seam==='G'?'Gul-e-Sang':'Kilij · seam '+t.seam
 const lab=t=>kg(t)+' · '+t.working+(t.from_mouth_m?' · '+t.from_mouth_m+' m in':'')
 const open=k=>ref('openings',k,ishLayer.title(find('openings',k)))
 const pair=t=>t.total_m+' / '+(t.coal_m||t.useful_m)+' m'
 const links=a=>p(a.join(' · '))
 function plan(t){
  const x=+t.easting,y=+t.northing
  const xy=([a,b])=>[(160+(a-x)*.5).toFixed(2),(108-(b-y)*.5).toFixed(2)]
  function draw(v,colour,width,dash=false){
   const pts=JSON.parse(v.shape),coords=pts.map(xy)
   if(coords.length===1)return '<circle cx="'+coords[0][0]+'" cy="'+coords[0][1]+'" r="'+width+'" fill="'+colour+'"/>'
   return '<polyline fill="none" points="'+coords.join(' ')+'" stroke-width="'+width+'" stroke="'+colour+'"'+(dash?' stroke-dasharray="4 4"':'')+'/>'
  }
  let b=''
  for(const v of d.seams)if(v.sheet===t.sheet)b+=draw(v,teal,1.7,v.inferred==='1')
  for(const v of d.openings)if(v.key!==t.key&&v.sheet===t.sheet&&v.site){
   const [i,j]=xy([v.easting,v.northing])
   if(i<0||i>320||j<0||j>216)continue
   b+='<a href="#registers/ish/openings/'+v.key+'"><title>'+esc(ishLayer.title(v))+'</title>'+draw(v,v.kind==='Adit'?'#ffa9bf':'#dddce0',v.kind==='Adit'?4.2:3.2)+'<circle cx="'+i+'" cy="'+j+'" r="7" fill="transparent"/></a>'
  }
  return svg('640 m across, grid north up. Selected mark in gold.',216,b+draw(t,gold,4)+
   '<circle cx="160" cy="108" r="9" fill="none" stroke="'+gold+'" stroke-width="1.4"/><path d="M15 190v6h50v-6M297 39V14l-5 9m5-9 5 9" stroke="#fff" stroke-width="1.6" fill="none"/>'+txt(16,211,'100 m')+txt(297,54,'N','#fff','middle'))+
   p('Gold marks the selection. Pink marks other adits. Select nearby symbols to compare. Teal traces follow mapped coal lenses. Dashes indicate inferred segments.')
 }
 function openings(t){
  const isG=t.sheet==='gul',near=find('dips',t.dip)
  const refs=d.sections.filter(a=>a.open_ref===t.key||t.symbol==='WT'&&a.seam==='G'&&t.number!=='0'&&a.working==='WT'+t.number)
  const warnText=t.key==='GL32'?'The 2.70 / 2.50 m pair belongs to a section 195 m into the main adit. The K0 line is retained for comparison only.':
    t.key==='KP03'?'Probable pit 6. The digital layer repeats 7. The field plan and the measured section identify 6.':
    t.key==='KL10'?'Useful thickness exceeds total on plate 4. Compare K174 on plate 8.':
    t.kind==='Adit'&&isG?'The Russian legend says production adits. The English key says exploratory. The report describes mining here. Purpose at each portal is unresolved.':
    t.kind==='Unresolved symbol'?'Unresolved п.п. notation. Do not count this as an entrance.':''
  return h(ishLayer.title(t))+p(esc(t.kind)+' · '+esc(coord(t)))+(warnText?warn(warnText):'')+
   plan(t)+links([...(t.site?[shown(t)]:[]),anchor('afcoal','All survey marks'),anchor('afadits','Seven adits')])+
   grid([['Raw label',ishLayer.code(t)],['Total / useful',pair(t)],['UTM 42N',t.easting+' E · '+t.northing+' N'],
    ['Geometry',t.key[1]==='L'?t.length_m+' m · midpoint shown':'Point'],['Coal trace',t.seam+' · '+t.seam_m+' m'],
    ['Inferred trace',t.inferred?t.inferred+' · '+t.inferred_m+' m':''],['Nearby dip',near.dip+'° · '+t.dip+' · '+t.dip_m+' m']])+
   p('Distances use the entire mapped geometry. Zero thickness fields may mean unrecorded. These map distances cannot establish underground connections.')+
   (refs.length?h('Compare the measured sections')+refs.map(v=>p(ref('sections',v.key,lab(v))+' · '+esc(pair(v)))+(v.note?warn(v.note):'')).join(''):'')+
   (t.shared_label?h('Same raw label')+p(t.shared_label.split(' ').map(open).join(' '))+p(t.nearest_repeat_m+' m to the nearest repeat.'):'')+
   h('Units intersected on this sheet')+(t.units?'':p('No mapped polygon covers this point.'))+t.units.split(' ').filter(Boolean).map(k=>{const u=find('units',k);return p(esc(u.unit+' · '+u.description))}).join('')+
   h('Survey evidence')+p(isG?'Gul-e-Sang was worked from 1976. This sheet also covers part of Ishpushta and the Barfak occurrence.':'The report dates mining at Kilij to 1977 and identifies seams 2 and 3 as worked.')+
   p('1978 fieldwork · AGS 1383 · '+page('book',isG?53:40)+' · '+plate(t.plate)+' · '+plate(+t.plate+1)+' · '+page('leg'+t.plate,1,'English key'))+
   p('USGS DS 317 · '+esc(t.layer)+' · FID '+t.fid+'. Paper sheet fitted to Landsat. Original projection unknown. Grid north up. Survey scale 1∶5,000.')+
   links([file('openings','Map rows'),file('seams','Coal traces'),file('units','Units'),file('dips','Bedding'),file('members','Archive index')])
 }
 function profile(v){
  const a=JSON.parse(v.top_down_cm),size=a.reduce((s,c)=>s+c,0)
  let x=16,b=''
  for(const [j,c]of a.entries()){
   const w=c*288/size
   b+='<rect x="'+x+'" y="29" width="'+w+'" height="28" fill="'+(j%2?'#987458':teal)+'"><title>'+c+' cm</title></rect>';x+=w
  }
  return h('Read the section from top to base')+svg('Coal and partings in proportion',73,txt(16,19,'Top')+txt(304,19,(size/100).toFixed(2)+' m','#dbeef4','end')+b)+
   p('Coal in green, partings in brown. Intervals in centimetres run '+a.join(' / ')+'.')+p(plate(v.plate)+' · sample labels '+esc(v.samples))
 }
 function sections(t){
  const a=find('openings',t.open_ref),s=find('sums',t.seam),v=find('profiles',t.key)
  const menu=d.sections.filter(q=>q.seam===t.seam&&q.key!==t.key)
  return h(lab(t))+grid([['Report · total / coal',pair(t)],['Coal layers',t.beds],['Map label',t.map_label],['Map · total / useful',a?pair(a):''],['GIS comparison',t.agreement]])+
   (t.note?warn(t.note):'')+(a?p(open(a.key)):p('No mapped counterpart assigned.'))+
   (v?profile(v):'')+
   (t.working==='WTmain'?p('Follow the same adit '+ref('sections',t.key==='53-01'?'53-02':'53-01',t.key==='53-01'?'to 195 m':'back to 23 m')):'')+
   (t.key==='47-03'?p('The log marks missing core between 67.2 and 67.7 m. The measured thickness on the inset differs from the drilled interval.'):'')+
   h('Check the subtotals')+p('Sum of '+s.readings+' sections · total / coal in metres')+
   grid([['Recalculated',s.sum_total_m+' / '+s.sum_coal_m],['Printed',s.printed_total_m?s.printed_total_m+' / '+s.printed_coal_m:'']])+
   (s.key==='3'?warn('The printed coal subtotal exceeds the seven rows by 2.00 m. Its printed mean also uses the higher subtotal.'):'')+
   (menu.length?p('Check another section '+menu.map(v=>ref('sections',v.key,v.working+(v.from_mouth_m?' · '+v.from_mouth_m+' m':''))).join(' ')):'')+
   links([page('book',t.pdf,'Report p. '+t.page+' · row '+t.row),plate(t.seam==='G'?9:8),file('sections','42 sections'),file('profiles','Profiles'),file('sums','Sums')])
 }
 function gazetteer(t){
  return h(t.name)+p(esc(coord(t)))+links([shown(t),anchor('afnames','All ten names')])+
   grid([['GeoNames',t.key],['Class',t.code+' · '+t.kind],['Aliases',t.aliases],['Edited',t.edited],['AF.txt',t.line]])+
   (t.key==='1142450'?p(ref('positions','248','Investigate the 112 km offset')):'')+
   h('Closest mapped USGS Afghanistan row')+p(anchor('mine/'+t.nearest,t.nearest_name)+' · '+t.distance_m+' m')+
   warn('Distance is a search lead. Neither a gazetteer name nor its edit date verifies production, current status or a shared identity.')+
   links([link('https://www.geonames.org/'+t.key+'/','GeoNames'),src('gaz.zip','AF.txt'),src('codes.txt','Feature codes'),file('gazetteer','Table'),link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')])
 }
 function positions(t){
  return h('Where was Ishpushta?')+p('The 2002 workbook and its printed version give 36°19′37″ N, 68°05′29″ E. The mine name also appears as Ishpushta in the GeoNames aliases.')+
   grid([['Reference',t.name+' · '+t.code],['Location',coord(t)],['To GeoNames',t.mine_m+' m'],['To AFG-248',t.printed_m+' m'],['To nearest Gul adit',t.adit_m+' m · '+t.adit]])+
   warn('The source latitude falls in Samangan against modern boundaries. Moving it one degree south still leaves a 1,876.7 m gap to the gazetteer point. The test is unplotted. The original row stays flagged.')+
   p('The 1978 survey distinguishes the Ishpushta workings from Gul-e-Sang about 1.5 km away. The named mine and the main adit here are '+find('positions','gaz').adit_m+' m apart. This supports two localities without proving either coordinate.')+
   links([anchor('mine/AFG-248','Published point'),ref('gazetteer','1142450','Eshposhteh'),open('GP02')])+
   h('Compare references')+p(d.positions.map(q=>ref('positions',q.key,q.key+' · '+q.name)).join(' '))+
   p('The nearby clay, copper and aluminium rows refer to other commodities.')+
   links([page('of',t.pdf||32,'USGS table'),page('of',33,'Decimal form'),src('oft.xls','Workbook'),page('book',53,'Gul-e-Sang'),page('book',57,'Ishpushta'),file('positions','Distances')])
 }
 function kamar(t){
  return h('Kamar Safid · Panjshir')+p(esc(coord(t)))+p(shown(t))+
   p('Tan & Yu (2026) examined twelve emeralds. Their coordinate refers to the mining area. No specific tunnel or collector position is identified.')+
   h('What did the instrument see?')+p(ref('observations','F1','One gas bubble')+' · '+ref('observations','F4','Possible halides')+' · '+ref('observations','F5','Liquid phase'))+
   h('What happened to the crystal?')+p(ref('observations','G1','KS-6 growth zones')+' · '+ref('observations','G4','Healed fissures')+' · '+ref('observations','G5','Authors’ interpretation'))+
   h('What belongs to the host?')+p(ref('host','Ca-5','Compare KS-7 ends')+' · '+ref('host','V-2','Vanadium in KS-2'))+
   links([page('saf',3,'Mining area'),page('saf',4,'Methods'),src('saf.xml','Publisher XML'),file('kamar','Location')])
 }
 function observations(t){
  return h(t.material+' · '+t.event)+p(esc(t.claim))+warn(t.limit)+
   grid([['Specimen',t.specimen],['Method',t.method],['Location in paper',t.locator],['XML body ¶',t.xml_body_p]])+
   (t.event==='Inclusion'?p('One illustrated three-phase inclusion · '+ref('observations','F1','1285')+' and '+ref('observations','F2','1389 cm⁻¹')+' · '+ref('observations','F3','Carbonates')+' · '+ref('observations','F4','Possible halide')+' · '+ref('observations','F5','Liquid')):'')+
   links([ref('kamar','KS','Sample area'),page('saf',t.pdf,'Text'),page('saf',4,'Methods'),page('saf',t.event==='Inclusion'?9:t.key==='G1'?6:t.key==='G2'?7:t.key==='G3'?10:11,'Figure'),file('observations','Phase and growth notes')])
 }
 function host(t){
  return h(t.element+' in emerald · '+t.sample)+p(esc(t.printed_ppm)+' ppm · '+esc(t.check))+
   (t.check==='descending'?warn('The printed endpoints descend. No reversal or decimal repair has been applied.'):'')+
   p('LA-ICP-MS · 40 µm spot, 20 Hz, silicon internal standard. The measurements describe the emerald host. They cannot supply dissolved concentrations.')+
   grid(d.host.filter(q=>q.element===t.element).map(q=>[q.sample,q.printed_ppm+' ppm']))+
   p('bdl means below detection. Table 2 · data row '+t.row+' · column '+t.column+'. The last column is the published average.')+
   p('Four descending pairs '+d.host.filter(q=>q.check==='descending').map(q=>ref('host',q.key,q.element+' · '+q.sample)).join(' '))+
   links([page('saf',t.pdf,'Table 2'),page('saf',5,'Method'),file('host','Host data'),ref('observations','F1','Gas evidence')])
 }
 const tabs={
  openings:['Survey marks',d.openings,ishLayer.title,openings,'KP03'],
  sections:['Sections',d.sections,lab,sections,'53-01'],
  positions:['Ishpushta',d.positions,t=>t.name,positions,'248'],
  gazetteer:['Place names',d.gazetteer,t=>t.name,gazetteer,'1142450'],
  kamar:['Emeralds',d.kamar,t=>t.name,kamar,'KS'],
  observations:['Inclusions & growth',d.observations,t=>t.material+' · '+(t.shift_cm_1||t.event),observations,'F1'],
  host:['Host chemistry',d.host,t=>t.sample+' · '+t.element,host,'Ca-5']
 }
 const [tab='openings',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.openings
 $('shBook').innerHTML='<style>#isPanel{overflow-wrap:anywhere}#isPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#isPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#isPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#isPanel table{table-layout:fixed;width:100%;min-width:0}#isPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#isPanel th{width:39%}#isPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="isPanel"><h3>Afghanistan · Coal surveys & emeralds</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="isFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="isChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="isPrev">← Previous</button><button class="inlineButton" id="isNext">Next →</button></nav><div id="isRead"></div>'+
  p(link(repo+'Ish.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('isPrev'),next=$('isNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('isChoose').innerHTML='No matching record';$('isRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('isChoose').innerHTML=pick('isPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('isPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('isRead').innerHTML=render(t)+p(anchor('registers/ish/'+tab+'/'+t.key,'Link to this record'))
 }
 $('isFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
