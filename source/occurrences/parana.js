// Display order and register geometry independently. Only released sites route to Earth.
function paranaView(focus,{go,repo,pick}){
 const d=paranaData,[tab='sites',id]=focus?focus.split('/'):[]
 const at=(a,k)=>d[a].find(r=>r.key===k)
 const jump=(k,l,on=false)=>go('parana/'+k,l,on)
 const file=(k,l)=>link(repo+'Parana-'+k+'.csv',l)
 const source=(f,l)=>link(d.urls[f],l)
 const p=s=>'<p>'+s+'</p>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const join=(...a)=>a.filter(Boolean).join(' · ')
 const title=s=>'<article><b>'+esc(s)+'</b></article>'
 const n=x=>x!==''&&Number.isFinite(+x)?String(+x):x
 const table=a=>'<table style="width:100%;table-layout:fixed;overflow-wrap:anywhere"><tbody>'+a.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v||'—')+'</td></tr>').join('')+'</tbody></table>'
 const svg=(desc,h,body)=>'<svg role="img" aria-label="'+esc(desc)+'" viewBox="0 0 316 '+h+'" style="width:100%;display:block;background:#071720;border-radius:10px;font:11px system-ui;fill:#bdcfd7">'+body+'</svg>'
 const draw=(x,y,z)=>'<text x="'+x+'" y="'+y+'">'+esc(z)+'</text>'
 const pt=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="#0a1d29"/>'

 const permit=k=>at('sites',k),order=k=>d.orders.find(r=>r.order===k)
 const toSite=t=>jump('sites/'+t.key,join(t.order,t.place,t.material))
 const toOrder=k=>jump('orders/'+order(k).key,k)
 const line=(x,y,u,v,c='#7194aa')=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'"/>'
 const meter=x=>x===''?'':n(x)+' m'
 const xy=(x,y)=>x?x+' E · '+y+' N':''
 function compare(a,b,tag){
  if(!a[0]||!b[0])return ''
  const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy)
  if(!len)return p(esc(tag+' · Same printed position'))
  const scale=Math.min(118/Math.abs(dx),58/Math.abs(dy)),X=dx*scale,Y=-dy*scale
  const x0=158-X,y0=88-Y,x1=158+X,y1=88+Y
  return svg(tag,180,draw(12,16,tag)+draw(284,16,'N ↑')+line(x0,y0,x1,y1)+pt(x0,y0,'#ffc07a',5)+pt(x1,y1,'#53dfce',5)+
   draw(x0+8,y0+3,'A')+draw(x1+8,y1+3,'B')+draw(12,169,'B − A     '+n(dx.toFixed(3))+' m E     '+n(dy.toFixed(3))+' m N')+draw(236,169,meter(len.toFixed(2))))
 }
 function site(t){
  const related=d.links.filter(r=>[r.a,r.b].includes(t.key))
  const m=t.map_e!==''?xy(t.map_e,t.map_n):'No map row'
  return title(join(t.order,t.place,t.material))+(t.hold?warn('Held · '+t.hold):p(go('map/'+t.key,'Show '+t.key+' on Earth')))+
   p(esc(join(t.status,t.mode)))+(t.follow?p('Later action · '+toOrder(t.follow)):'')+
   (t.note?warn(t.note):'')+(t.comparison==='Different label'?warn('District name differs. Check the census polygon and the name in the source separately.'):'')+
   (t.order==='032/2025'?warn('The global boundary test places this point in Brazil. The order, VMME map and INE census support San Lázaro, Paraguay. The coordinate is unchanged.'):'')+
   (+t.gap_m>0?compare([t.map_e,t.map_n],[t.print_e,t.print_n],'A  Map    →    B  Signed order'):'')+
   table([['Register',t.reg],['Map order',t.map_order],['Map material',t.listed_material],['Map dates',join(t.issued,t.valid_to)],['Map · 21S',m],['Order · 21S',xy(t.print_e,t.print_n)],['Read by',t.reading],['Separation',meter(t.gap_m)],['Access · 21S',t.access],['Access distance',meter(t.access_gap_m)],['Map point in',t.map_in],['Order point in',join(t.district,t.province)],['INE district',join(t.census_code,t.comparison)],['To district edge',meter(t.edge_m)],['VMME polygon',t.vmme],...t.hold?[]:[['Latitude, longitude',t.lat+'°, '+t.lon+'°']]])+
   p(link(t.url,'Signed order · PDF 1')+' · '+jump('orders/'+t.key,'Annual index'))+
   p([t.march_fid!==''?source('march.kmz','March FID '+t.march_fid):'',t.service_id?source('native.json','Service ID '+t.service_id):'',source('ine.html','Census cartography')].filter(Boolean).join(' · '))+
   (related.length?p('Compare orders<br>'+related.map(r=>jump('links/'+r.key,join(permit(t.key===r.a?r.b:r.a).order,r.basis,meter(r.separation_m)))).join('<br>')):'')
 }
 function pair(t){
  const a=permit(t.a),b=permit(t.b)
  return title(join(t.basis,t.reg?'Register '+t.reg:''))+p(esc(t.note))+
   compare([a.print_e,a.print_n],[b.print_e,b.print_n],'A  '+a.order+'    →    B  '+b.order)+
   p('A · '+toSite(a)+'<br>B · '+toSite(b))+
   table([['A · UTM 21S',xy(a.print_e,a.print_n)],['B · UTM 21S',xy(b.print_e,b.print_n)],['Point separation',meter(t.separation_m)],['District A',a.district],['District B',b.district]])+
   (t.hold?warn('At least one position held · '+t.hold):'')+
   p(link(t.first,'Order A')+' · '+link(t.second,'Order B')+(t.reg==='306'?' · '+toOrder('032/2021'):''))+
   (t.reg==='354'?p('Trace the parcel · '+['013-22_011-26','011-26_040-26'].map(k=>jump('links/'+k,permit(at('links',k).b).order)).join(' → ')):'')
 }
 function act(t){
  const major=permit(t.key),follow=d.sites.find(r=>r.follow===t.order)
  return title(join(t.order,t.verb))+p(major?toSite(major):follow?'Later action on '+toSite(follow):t.verb==='RECHAZA'?'Rejected application · index only.':'Additional action · no separate pin.')+
   p(source(t.index,'Official index')+' · '+link(t.url,t.file?'Signed order':'Index target · unchecked'))+
   (t.order==='032/2021'?p(jump('links/023-20_038-26','Follow register 306')):'')+
   table([['Saved file',t.file],['Index caption · SHA-256',t.caption_sha]])
 }
 const by=(tab,v)=>d[tab].filter(r=>r.vein===v)
 const ref=(n,l)=>link(d.urls['gom.pdf']+'#page='+n,l)
 const cell=(v,e)=>jump('cells/'+v+'-'+e,e+'/Na')
 const fia=t=>jump('thermal/'+t.key,t.key)
 function series(v){
  const s=at('tests',v),a=by('thermal',v),b=by('cells',v)
  return title(join(v,a[0].area,a[0].host))+
   p(by('veins',v).map(t=>jump('veins/'+t.key,'Type '+t.kind+' · '+t.timing)).join('<br>'))+
   p(a.map(fia).join(' · '))+(b.length?p(b.map(t=>cell(v,t.element)).join(' · ')):'')+
   (v[1]==='m'?warn('Tables 2 and 3 use Qtz1a. Figure 21 shortens this to Qtz1. Only four-phase inclusions enter the laser summaries.'):
   v==='Vb'?warn('Be1 was analyzed. The rare inclusions in Be2 were necked. Table 3 does not pair the three rows with types 2a, 2b and 2c. No laser measurements here.'):'')+
   (v==='Vms'?p('PDF 23 mentions 26 assemblages. Table 3 lists seven rows with a combined n of 26. These are different counts.'):'')+
   (['Vp1','Vmi'].includes(v)?p('Highest tabulated CO₂ fraction · '+fia(at('thermal',s.most_CO2))+'<br>Highest total homogenization temperature · '+fia(at('thermal',s.hottest_CO2_group)))+
    warn('The two maxima occur in different rows. The authors link high CO₂ to high temperature. An individual-level test needs the original observations.'+(v==='Vp1'?' The text gives XCO₂ 0.1–0.54. Table 3 spans 0.086–0.305.':''))+
    p(ref(v==='Vp1'?19:22,'Read the discussion · PDF '+(v==='Vp1'?'19–20':'22'))):'')+
   (['Vp1','Vp2'].includes(v)?p(jump('growth/BR-6','Why place Vp1 before Vp2?')):'')
 }
 function thermal(t){
  return title(join(t.key,t.phase,'n = '+t.n))+
   table([['Th total · °C',t.ThTot_C],['NaCl equivalent · wt%',t.NaCl_eq_wt_pct],['Tm ice · °C',t.TmIce_C],['T clathrate · °C',t.Tclath_C],['Tm CO₂ · °C',t.TmCO2_C],['Th CO₂ · °C',t.ThCO2_C],['XCO₂',t.XCO2],['Tm halite · °C',t.TmHal_C]])+
   p('Apparent salinity. The authors use total homogenization as a minimum trapping temperature. Dashes indicate empty cells.')+
   p(link(t.url,'Table 3 · PDF '+t.page+' · row '+t.assemblage)+' · '+ref(11,'Methods'))+series(t.vein)
 }
 function vein(t){
  return title(join(t.samples,'Type '+t.kind,t.timing))+table([['Fluid',t.fluid],['Thermal flag',t.thermal],['LA-ICP-MS flag',t.laser]])+
   p('An x means the authors mark the method for this class. '+link(t.url,'Table 2 · PDF 44')+' · '+ref(t.vein==='Vb'?24:t.vein[1]==='m'?21:18,'Petrography'))+
   series(t.vein)
 }
 function element(t){
  const seen=new Set(),matches=d.marks.filter(z=>z.vein===t.vein&&[z.x,z.y].includes(t.element)&&!seen.has(z.panel)&&seen.add(z.panel))
  return title(join(t.vein,t.element,t.type))+
   table([['Sample group',t.series],[t.element+' / Na · by mass',t.mass_ratio_Na],['Ratio RSD',t.RSD],['Derived mean · ppm',t.calculated_mean_ppm],['SD · ppm',t.sd_ppm],['Reported n',t.n]])+
   (t.n?p('The authors convert ratios to ppm using charge balance and chloride estimated from average assemblage salinity. These means cannot independently confirm that salinity.'):warn('Below detection. No zero assigned.'))+
   p(link(t.url,'Table 4 · PDF 48')+' · '+ref(11,'Calculation')+' · '+ref(t.vein[1]==='m'?23:20,'Laser population'))+
   (matches.length?p(matches.map(z=>jump('marks/'+z.key,'View '+z.panel)).join(' · ')):'')+series(t.vein)
 }
 function plot(t){
  const a=at('axes',t.panel),all=d.marks.filter(r=>r.panel===t.panel)
  const max=(k,extra)=>Math.max(+a[k+'2'],...all.map(r=>+r[k+'_over_Na']))*extra
  const xmax=max('x',1.05),ymax=max('y',1.05),X=z=>46+247*z.x_over_Na/xmax,Y=z=>165-136*z.y_over_Na/ymax
  const ink={Vp1:'#f4a984',Vp2:'#77c8fb',Vpe:'#ceb8ff',Vmi:'#d5ea86',Vms:'#66d4bc'}
  const graph=svg(t.vein+' · '+a.x+' versus '+a.y+' relative to Na',205,
   line(46,29,46,165)+line(46,165,293,165)+draw(6,17,a.y+'/Na')+draw(4,34,+ymax.toPrecision(3))+draw(33,178,'0')+draw(258,181,+xmax.toPrecision(3))+draw(140,181,a.x+'/Na')+
   all.map(z=>pt(X(z),Y(z),ink[z.vein],3.5)).join('')+'<circle cx="'+X(t)+'" cy="'+Y(t)+'" r="7" fill="none" stroke="white" stroke-width="1.6"/>'+
   [...new Set(all.map(z=>z.vein))].map((v,i)=>pt(56+i*85,196,ink[v])+draw(64+i*85,200,v)).join(''))
  const i=all.indexOf(t),step=(j,l)=>jump('marks/'+all[(j+all.length)%all.length].key,l)
  return title(join(t.vein,'Figure '+a.figure,'Approximate mass ratios'))+graph+
   p(step(i-1,'← Previous')+' · '+(i+1)+' / '+all.length+' · '+step(i+1,'Next →'))+
   table([[t.x+' / Na',t.x_over_Na],[t.y+' / Na',t.y_over_Na],['2 px shift · x, y',join(a.x_2px,a.y_2px)],['Source pixel · x, y',join(t.x_px,t.y_px)],['Mask drift',t.drift_px+' px']])+
   p('Ring marks the selected reading. The two-pixel shift shows scale sensitivity. Extra digits support replay. Individual marks have no published sample IDs.')+
   p(link(t.url,'Figure '+a.figure+' · PDF '+a.page)+' · '+file('axes','Ticks')+' · '+file('excluded','Excluded'))+
   p('Vein summaries · '+cell(t.vein,t.x)+' · '+cell(t.vein,t.y))+
   p(d.axes.map(z=>jump('marks/'+d.marks.find(v=>v.panel===z.key).key,z.key)).join(' · '))
 }
 function growth(t){
  return title(t.place)+p(esc(t.earlier)+' → '+esc(t.later))+p(esc(t.basis))+p(esc(t.locator))+p(link(t.url,'Gomes et al. · PDF '+t.page))+
   (t.key==='BR-6'?p(jump('thermal/FIA-12','Earlier quartz')+' · '+jump('thermal/FIA-1','Later quartz')):'')+
   p(d.growth.filter(z=>z.place===t.place&&z!==t).map(z=>jump('growth/'+z.key,z.earlier+' → '+z.later)).join('<br>'))
 }
 function control(t){
  const names=t.nearest.split(' ')
  return title(join(t.sample,t.working))+p('Column '+t.key.slice(1)+' · '+esc(t.marks))+
   table([['Nearest within working',t.within],['Nearest outside',t.outside],['Result',t.result]])+
   p('Smallest difference in marked rows after removing this column. A dash means no second specimen from that working.')+
   names.map(k=>{
    const b=at('controls',k),a=t.marks.split(' '),s=b.marks.split(' ')
    const diff=a.filter(z=>!s.includes(z)).concat(s.filter(z=>!a.includes(z)))
    return p(jump('controls/'+k,join(k,b.sample,b.working))+'<br>'+esc(diff.length?'Different marks · '+diff.join(', '):'Identical marks in different workings'))
   }).join('')+
   warn('The chart concerns solid bismuthinite. A blank is an unmarked cell. Buk-4 has no corresponding spectrum here. Pit 18 remains unassigned to the 2019 samples.')+
   p(link(t.url,'Ontoev · Fig. 2, p. 137')+' · '+link(repo+'Langdon-spectrum.csv','182 cells')+' · '+link(repo+'Bukuka-trace.csv','Sample trail'))+
   p(jump('controls/C1','Vein 7 and vein 3')+' · '+jump('controls/C2','Vein 7 and pit 1')+' · '+jump('controls/C11','Pit 18'))
 }
 const tabs={
  controls:['Bukuka','Can element marks identify the working? Only 2 of the 10 repeat specimens have a strictly closer neighbour in their own working.',t=>join(t.sample,t.working),control,'C11'],
  sites:['Permits','Paraguay · 235 mapped orders and 17 holds. A permit establishes authorization. Actual production is unknown. '+jump('sites/PYC-2020-056','99 km conflict')+' · '+jump('sites/PYC-2025-032','Border test'),t=>join(t.place,t.material,t.hold),site,'PYC-2026-062'],
  links:['Pairs','56 comparisons. Even identical points can represent distinct grants. '+jump('links/018-22_005-25','Register 313')+' · '+jump('links/023-20_038-26','Basalt or diabase?'),t=>t.basis,pair,'013-22_011-26'],
  orders:['Index','VMME · 373 decisions indexed for 2020–26, including 111 rejected applications.',t=>t.verb,act,'PYC-2025-022'],
  veins:['Hosts','Brazil · samples, inclusion timing and method flags. '+jump('veins/Vb-2a-P','Inside beryl'),t=>join(t.host,t.fluid),vein,'Vb-2a-P'],
  thermal:['Thermal','34 assemblages. Links connect rows by vein. Individual laser analyses cannot be assigned by row order.',t=>join(t.vein,t.phase),thermal,'FIA-12'],
  cells:['Chemistry','Five quartz populations. The reported n varies with the element. '+jump('cells/Vp2-Li','Detection limit'),t=>t.area,element,'Vp1-Ca'],
  marks:['Plots','195 readings from six panels. A single inclusion can appear in multiple panels.',t=>t.vein,plot,'20-K-Fe-001'],
  growth:['Growth','13 local relations. The order of vein names alone cannot establish sequence.',t=>join(t.place,t.later),growth,'BR-6']
 }
 if(!Object.hasOwn(tabs,tab))return
 const [label,intro,name,fn,start]=tabs[tab],rows=d[tab],chosen=at(tab,id)||at(tab,start)||rows[0]
 $('shBody').innerHTML='<section id="paranaPanel" style="overflow-wrap:anywhere"><h3>Paraguay & Brazilian veins</h3><nav>'+Object.entries(tabs).map(([k,[l]])=>jump(k,l,k===tab)).join('')+'</nav>'+p(intro)+
  pick('pyEntry',label,rows.map(t=>[t.key,t.key+' · '+name(t)]),chosen.key)+'<div id="pyReading"></div>'+
  p(link(repo+'Parana.md','Evidence guide')+' · '+file('sources','Sources')+' · '+file('pages','Orders')+' · '+file('study','Paper checks'))+'</section>'
 const sel=$('pyEntry')
 sel.onchange=()=>{
  const t=rows[sel.selectedIndex]
  $('pyReading').innerHTML=fn(t)+p(file(tab,'All rows')+' · <a href="#registers/parana/'+tab+'/'+esc(t.key)+'">Link to this reading</a>')
 }
 sel.onchange()
}
