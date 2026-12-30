function emiratesView(focus,{go,repo,pick}){
 const [tab,route]=focus?focus.split('/'):['transects']
 const arg=tab==='pairs'?route?.split('_')[0]:route
 const u=emiratesData.urls,cache={}
 function data(k){
  const [fields,values]=emiratesData[k]
  return cache[k]??=values.map(r=>Object.fromEntries(fields.map((f,i)=>[f,r[i]])))
 }
 const tabs={transects:'All 54',pairs:'Hold out a pair',scenarios:'Rainy Creek',rain:'Map puzzle',growth:'Textures',hosts:'Wadi Bih',pore:'Sabkha',records:'Quarries',plants:'Factories',facilities:'Yearbook'}
 const jump=(k,l,on=false)=>go('emirates/'+k,l,on)
 const csv=(k,l)=>link(repo+'Emirates-'+k+'.csv',l)
 const p=s=>'<p>'+s+'</p>'
 const warn=t=>'<p class="irWarn">'+esc(t)+'</p>'
 const title=t=>'<article><b>'+esc(t)+'</b></article>'
 const table=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const pdf=(k,n,l)=>link(u[k+'.pdf']+'#page='+n,l)
 const globe=id=>go('map/'+id,id+' ↗')
 const svg=(label,h,content)=>'<svg class="mtPlan" viewBox="0 0 340 '+h+'" role="img" aria-label="'+esc(label)+'">'+content+'</svg>'
 const txt=(x,y,s,c='#dcecf5')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'">'+esc(s)+'</text>'
 const mint='#6ae8cc',amber='#ffc57e',blue='#87aeff',muted='#93aabd'
 const line=(x,y,a,b,c,w=2)=>'<line x1="'+x+'" y1="'+y+'" x2="'+a+'" y2="'+b+'" stroke="'+c+'" stroke-width="'+w+'"/>'
 const dot=(x,y,c,r=3)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
 const km=x=>(+x/1000).toFixed(2)+' km'
 function show(intro,label,rows,key,name,def,render){
  const current=rows.find(t=>t[key]===arg)||rows.find(t=>t[key]===def)||rows[0]
  $('shBody').innerHTML='<section id="emiratesPanel"><h3>Can a mineral band reveal a later event?</h3><nav class="irTabs">'+Object.entries(tabs).map(([k,l])=>jump(k,l,k===tab)).join('')+'</nav>'+intro+
   '<div class="irSelect">'+pick('emPick',label,rows.map(t=>[t[key],name(t)]),current[key])+'</div><div id="emRead"></div>'+p(link(repo+'Emirates.md','Evidence guide')+' · '+csv('sources','Files & hashes'))+'</section>'
  const sel=$('emPick')
  function paint(){
   const r=rows[sel.selectedIndex],body=$('emRead'),permalink=s=>p(link('#registers/emirates/'+tab+'/'+sel.value+s,'Direct link'))
   if(tab!=='pairs'){body.innerHTML=render(r)+permalink('');return}
   const pts=data('points').filter(t=>t.tag===r.tag)
   const list=data('trials').filter(v=>v.row===r.row)
   const def=arg===r.row?route.split('_')[1]:''
   const option=v=>v.omitted?pts.find(t=>t.position===v.omitted).name:'Keep all remaining locations'
   const flips=list.filter(v=>+v.margin*(+r.margin)<0)
   const other=list.find(v=>v.omitted===def)||list[0]
   body.innerHTML='<div class="irSelect">'+pick('emOmit','Omit one more location',list.map(v=>[v.omitted||'keep',(flips.includes(v)?'↺ ':'')+option(v)]),other.omitted||'keep')+'</div><div id="emFit"></div>'
   const choose=$('emOmit')
   function refresh(){
    const v=list[choose.selectedIndex],suffix=v.omitted?'_'+v.omitted:''
    $('emFit').innerHTML=render({...r,...v,baseline:r.margin,omitName:v.omitted?option(v):'',flips:flips.length})+permalink(suffix)
   }
   choose.onchange=refresh
   refresh()
  }
  sel.onchange=paint
  paint()
 }
 const draw=(label,points,body)=>{
  const xs=points.map(v=>v[0]),ys=points.map(v=>v[1])
  const a=Math.min(...xs),b=Math.max(...xs),c=Math.min(...ys),d=Math.max(...ys)
  const scale=Math.min(300/Math.max(1,b-a),186/Math.max(1,d-c))
  const X=x=>+(170+(x-(a+b)/2)*scale).toFixed(2),Y=y=>+(116-(y-(c+d)/2)*scale).toFixed(2)
  const m=10**Math.floor(Math.log10(98/scale)),bar=[5,2,1].find(v=>v*m*scale<=98)*m
  return svg(label,264,body(X,Y)+line(17,241,17+bar*scale,241,muted)+txt(25+bar*scale,245,bar>=1000?bar/1000+' km':bar+' m')+txt(273,245,'N ↑',muted))
 }
 const op=t=>link('#mineral-layers/overprint/'+t,'Open '+t+' on the globe')
 const tag=t=>jump('transects/'+t,'All tests for '+t)
 const pct=x=>(+x).toFixed(2)
 const pairName=t=>t.tag+' · '+t.rule+' · '+t.yes_code+' / '+t.no_code
 const rain=()=>jump('scenarios/1','Trace the disputed mineral')
 const plot=(tag,r=null)=>{
  const pts=data('points').filter(t=>t.tag===tag)
  const positions=pts.map(t=>[+t.east,+t.north])
  if(r)positions.push([+r.x1,+r.y1],[+r.x2,+r.y2])
  return draw(tag+' · target reports in green, local controls in grey',positions,(X,Y)=>{
   let out=pts.map(t=>dot(X(t.east),Y(t.north),t.role==='listed'?mint:t.role==='held'?amber:'#536880',t.role==='listed'?3:1.9)).join('')
   if(!r)return out
   if(r.omitted){
    const t=pts.find(v=>v.position===r.omitted),x=X(t.east),y=Y(t.north)
    out+=dot(x,y,'#0d2233',5)+line(x-4,y-4,x+4,y+4,'#ff9da7')+line(x-4,y+4,x+4,y-4,'#ff9da7')
   }
   out+=line(X(r.x1),Y(r.y1),X(r.x2),Y(r.y2),blue,1.5)
   const pts2=[r.yes,r.no].map(v=>pts.find(t=>t.position===v))
   const [a,b]=pts2
   out+=line(X(a.east),Y(a.north),X(b.east),Y(b.north),amber,2)
   return out+pts2.map((t,i)=>'<circle cx="'+X(t.east)+'" cy="'+Y(t.north)+'" r="'+(i?8:5)+'" stroke="'+(i?amber:mint)+'" stroke-width="2.3" fill="none"/>').join('')
  })
 }
 if(tab==='transects')return show(p('If two nearby lists differ by one mineral, is the place that lists it closer to the band? Remove both places before fitting the line. Then omit each remaining report in turn.'),'Pattern',data(tab),'tag',r=>r.tag+' · '+r.region+' · '+r.mineral,'L02',r=>{
  const a=data('pairs').filter(t=>t.tag===r.tag)
  return title(r.region+' · '+r.mineral)+plot(r.tag)+p(r.n+' of '+r.total+' positions list the mineral in green. Grey means unlisted. Amber marks a held record.')+
   table([['Matching rule','Pairs / stable / inside span'],...['original','exact','relaxed'].map((k,i)=>[['Full inventory','Strict core','Relaxed core'][i],[r[k],r[k+'_closer'],r[k+'_both']].join(' / ')])])+
   p('Stable means the listing is closer in every refit. The last count also requires both points within the fitted length each time.')+
   (a.length?a.map(t=>jump('pairs/'+t.row,pairName(t))).join(''):warn('No pair passed the three matching rules within 5 km. A band alone cannot distinguish a later event.'))+
   (r.tag==='L02'?rain():'')+p(esc(r.reading))+title('What would decide it?')+p(esc(r.test))+
   p(link(r.paper,r.locator)+' · '+op(r.tag)+' · '+csv('transects','54 results'))+go('suomi/cases/'+r.tag,'Check shared positions')
 })
 if(tab==='pairs')return show(p('Seven pairs agree on the full remaining inventory. Three put the unlisted side consistently closer, three change sign and one favors the listing. That last pair has a source conflict.'),'5 km comparison',data(tab),'row',pairName,'38',r=>{
  const caption=r.stable==='unstable'?'The result depends on one report':r.stable==='listed closer'?'Listing stays closer':'Unlisted side stays closer'
  return title(r.tag+' · '+r.mineral+' · '+caption)+(r.omitName?p('Pink × omits '+esc(r.omitName))+p('Margin changes from '+r.baseline+' to '+r.margin+' m.'):'')+plot(r.tag,r)+p('Blue shows the fitted segment. The small green ring marks the listing and the large gold ring marks the unlisted point. Rings can overlap.')+
   (r.flips?warn('↺ marks '+r.flips+(r.flips===1?' omission that reverses':' omissions that reverse')+' which point lies closer.'):'')+
   table([['Listed · '+r.yes_code,r.first],['Unlisted · '+r.no_code,r.second],['Separation',r.km+' km'],['Shared core',r.shared.replaceAll('|',', ')],['Distance · listed',km(r.yes_distance)],['Distance · unlisted',km(r.no_distance)],['Difference',r.margin+' m'],[r.trials+' fits',r.min_m+' to '+r.max_m+' m'],['Within length now',r.bracketed==='1'?'Both':'No'],['Within length each time',r.always_bracketed==='1'?'Both':'No']])+
   p('Positive values favor the listed point. Each distance stops at the nearer end if the point falls beyond the segment.')+
   warn('The original search used both records. This checks sensitivity inside a selected window. It gives no date, statistical significance or proof of absence.')+
   go('scarp/stability/'+r.row,'Test location uncertainty')+(r.tag==='L02'?rain():'')+tag(r.tag)+p(op(r.tag)+' · '+csv('pairs','Pairs')+' · '+csv('points','Positions')+' · '+csv('trials','3,779 fits'))
 })
 const rlinks=()=>p(pdf('rose',28,'Rose 4')+' · '+pdf('rose',29,'Rose 8')+' · '+pdf('nok',30,'1991 · 62')+' · '+pdf('nok',31,'64')+' · '+pdf('mh',302,'MH150')+' · '+pdf('mh',290,'MH144'))
 if(tab==='scenarios')return show(p('Rainy Creek · L02. Which lens contains pentlandite? Keep the other 18 positions fixed. Change only which descriptions count as a mention.'),'Source reading',data(tab),'key',t=>t.mode,'1',t=>{
  const r=data('pairs').find(a=>a.row==='38')
  const marker=t.margin_m?(+t.margin_m>0?'The listing is closer':'The listing is farther away'):'No contrast to test'
  const bars=[['North · 4',r.yes_distance,t.north],['West · 8',r.no_distance,t.west]]
  return title(marker)+svg('Distance from held-out fit in kilometres',122,bars.map(([name,m,role],i)=>{
   const y=19+55*i,col=role==='listed'?mint:role==='tentative'?amber:muted
   return txt(14,y,name+' · '+role,col)+line(14,y+16,14+m*.065,y+16,col,9)+txt(252,y+21,km(m))
  }).join(''))+warn(t.limit)+
   (t.margin_m?p('Unlisted minus listing across 19 fits, '+t.low_m+' to '+t.high_m+' m.'):'')+
   table([['Rose assay','North 4 / West 8'],...['Ni','Cu','Au','Ag'].map(k=>[k+' · '+data('assays').find(v=>v.element===k).unit,data('assays').filter(v=>v.element===k).map(v=>(v.qualifier==='<'?'<':'')+v.value).join(' / ')])])+
   p('Rose groups both with pyrrhotite alteration. Locality 4 preserves partial replacement. At 8 the precursor is inferred. The nickel assays concern bulk material. Neither identifies a nickel mineral.')+
   jump('rain/64','Check the printed coordinates')+jump('pairs/38','Inspect the fitted line')+jump('growth/1','Read the polished sections')+rlinks()+p(csv('assays','Assays')+' · '+csv('scenarios','Four readings'))
 })
 if(tab==='rain')return show(p('The USGS entry for MH144 ties Rose 8 to S34. The earlier table ties Rose 8 to 64, whose printed longitude falls outside the sheet. Compare the degree field against the plate.'),'Table 2',data(tab),'ref',r=>r.key+' · '+r.mode,'64',r=>
  title(r.mode+' · '+r.key)+table([['Printed N · D M S',r.dms_n],['Printed W · D M S',r.dms_w],['Longitude tested',(+r.lon).toFixed(6)],['To MH144',r.m144+' m'],['To MH150',r.m150+' m'],['Rose locality',r.rose],['Abbreviations',r.reported],['Sample / reference',r.samples]])+p(esc(r.reading))+
  warn('Symbol 64 sits near 146° W. A trial with 145°59′55″ W puts it 124.8 m from MH144. The map cannot settle the seconds or prove the mineral. No position was changed.')+
  jump('rain/'+(r.ref==='64T'?'64':'64T'),r.ref==='64T'?'Restore printed reading':'Try 145° at 64')+rain()+
  p(pdf('nok',r.page,'Table 2 · '+r.key)+' · '+pdf('nok',17,'Key')+' · '+pdf('plate',1,'Map · south of Denali fault')+' · '+csv('rain','Offsets'))+rlinks())
 if(tab==='growth')return show(p('Read each texture at the scale of the observation. The order of these cards follows the references. They do not form a single dated sequence.'),'Evidence',data(tab),'key',r=>r.area+' · '+r.event,'12',r=>
  title(r.event)+p(esc(r.observation))+table([['Place',r.area],['Method',r.method],['Locator',r.locator]])+warn(r.limit)+
  (+r.key<8?rain():jump('hosts/C','Check the fluid measurements'))+p(link(u[r.file]+'#page='+r.page,'Page '+r.page+' ↗')+' · '+csv('growth','All readings')))
 if(tab==='hosts')return show(p('Wadi Bih · Mansurbeg et al. (2021). Can the published frequencies reproduce the temperature summary? Both PDF versions give the same 121 counts.'),'Figure 9',data(tab),'panel',t=>t.panel+' · '+t.host,'C',t=>{
  const series=k=>data(k).filter(v=>v.panel===t.panel),bars=series('bars'),bounds=series('bounds'),b=bounds[0]
  const y=v=>175-120*v/Math.max(...bars.map(r=>+r.manual))
  const x=v=>23+296*(v-bars[0].left)/(bars.at(-1).right-bars[0].left)
  const hist=svg('Temperature bins and frequency. Gold line at '+t.reported+' degrees C',247,
   txt(16,20,'Frequency · '+t.n+' counts',muted)+line(23,175,319,175,muted,1)+
   bars.map(r=>'<rect fill="#4c8faa" x="'+x(r.left)+'" width="'+(x(r.right)-x(r.left)-1)+'" y="'+y(r.manual)+'" height="'+(175-y(r.manual))+'"/>'+txt((x(r.left)+x(r.right))/2-6,y(r.manual)-7,r.manual)+txt(x(r.left)-10,193,r.left,muted)).join('')+
   txt(308,193,bars.at(-1).right,muted)+line(x(b.least),209,x(b.most),209,mint,7)+line(x(t.reported),32,x(t.reported),175,amber,2)+line(x(t.reported),200,x(t.reported),219,amber,2)+txt(14,236,'Homogenization temperature · °C'))
  return title(t.host+' · '+t.size)+hist+
   p('Gold marks the reported '+t.reported+' °C. Green spans all possible arithmetic means if labels bound each bin.')+
   table([['Reported as',t.statistic],['Reported range',t.low?t.low+'–'+t.high+' °C':'—'],['NaCl equivalent',t.salt_low?t.salt_low+(t.salt_high===t.salt_low?'':'–'+t.salt_high)+' wt%':'—'],...bounds.map(r=>[r.rule,pct(r.least)+'–'+pct(r.most)+' °C'])])+
   p(esc(t.salinity))+warn(t.panel==='D'?'148 °C is not labelled a mean. The last tick reads 210. A regular 220 edge also leaves 148 above the mean bounds.':'The reported average equals the midpoint of the stated range, outside the arithmetic bounds under the edge reading.'+(t.panel==='C'?' One count in 240–260 °C also exceeds the stated maximum of 233 °C.':''))+
   p('Coarse dolomite stays hotter on average than the finer groups across these bin tests. The fine and medium ranges overlap. Re-equilibration is possible. These are grouped readings, without individual temperatures or growth-zone IDs.')+
   jump('growth/10','Inspect the four growth zones')+
   p(pdf('drusy',8,'§4.4')+' · '+pdf('drusy',10,'Figure 9')+' · '+pdf('drusy2',11,'Other layout')+' · '+pdf('drusy',3,'Method')+' · '+link('https://creativecommons.org/licenses/by/4.0/','CC BY 4.0')+' · '+csv('bars','Bar readings')+' · '+csv('bounds','Sensitivity'))
 })
 if(tab==='pore')return show(p('Abu Dhabi · five pore waters and one local seawater reference. Compare with sabkha_dolomitization using molar ratios. This is a different setting from the hot Wadi Bih inclusions.'),'Bontognali (2008) · tables 2.2 and 2.3',data(tab),'row',r=>'Site '+r.site+' · '+r.depth+' cm'+(r.site==='1'?' · reference':''),'3',r=>{
  const group=data('ratios').filter(v=>v.row===r.row)
  const X=v=>174+Math.log2(v)*31
  const figure=svg('Measured over model molar ratios on a log scale',group.length*25+58,
   line(X(1),10,X(1),group.length*25+10,muted,1)+group.map((v,i)=>{
    const y=23+i*25
    return txt(8,y,v.ratio)+line(X(1),y-4,X(v.fold),y-4,+v.fold>1?mint:amber,5)+txt(282,y,pct(v.fold)+'×')
   }).join('')+txt(28,group.length*25+38,'Lower ←',muted)+txt(143,group.length*25+38,'1× model',muted)+txt(250,group.length*25+38,'→ Higher',muted))
  const ions=['Mg','Ca','Fe','Sr','Cl','SO4','NO3']
  return title(r.source)+figure+
   (r.site==='1'?warn('Asterisks mark borrowed seawater values. Excluded from the five measured pore waters.'):p('All five have higher Mg/Ca yet lower Mg/Cl and Ca/Cl than the model. The larger fractional deficit is calcium. Dilution alone preserves ratios.'))+
   table([['Molar ratio','Water / model'],...group.map(v=>[v.ratio,(+v.molar).toPrecision(4)+' / '+(+v.prediction).toPrecision(4)])])+
   p('S/Cl treats 2700 as sulfur mass in sulfate. SO4/Cl tests the same number as sulfate mass. Both use the same measured sulfate. Neither interpretation supplies a second sample.')+
   table([['Depth',r.depth+' cm'],...ions.map(k=>[k+' · mM',r[k]+(r['sd_'+k]&&r['sd_'+k]!=='-'?' ± '+r['sd_'+k]:'')])])+
   warn('ICP-MS and ion chromatography. Dashes are missing. No sodium or density here to check total salinity. Modern water need not record the original dolomite-forming fluid.')+
   p('Model '+esc(emiratesData.revision.slice(0,9))+' · Mg 1400, Ca 400, Cl 18000, Sr 20, Fe 5. Shared mass basis assumed.')+
   p(pdf('ethp',58,'Source tables')+' · '+pdf('ethp',45,'Methods')+' · '+csv('pore','Values')+' · '+csv('ratios','Calculations')+' · '+link(repo+'broth-audit.csv','Model fields'))
 })
 const quarry=n=>jump('records/'+n,'Quarry record '+n)
 const policy=()=>p(link('https://doi.org/10.58153/w1623-zws90','MOCCAE · NYU archive')+' · '+link(u['mo.html'],'Open data terms')+' · '+csv('records','Quarry decisions'))
 const archive=()=>p('UAE Ministry of Climate Change and Environment · downloaded December 2018. Survey date unknown. All status labels are historical.')
 if(tab==='records'||tab==='plants'){
  const plant=tab==='plants'
  return show(archive()+p(plant?'Factory inputs do not locate the pit. Only the Fujairah cement factory point falls in both satellite inventories.':'22 mapped references from 131 entries. Crushers can receive stone from another site. Look for other labels within the same outline.'),plant?'Factory':'Quarry register',data(tab),'num',t=>t.num+' · '+t.name+(plant?'':t.site?' · mapped':' · held'),plant?'9':'96',t=>{
   const v=data('comparison').find(v=>v.ref===(plant?'C':'Q')+t.num)
   const b=data('plans').find(b=>b.osm===v.osm)
   const rings=JSON.parse(b.geometry),others=data('comparison').filter(q=>q.ref!==v.ref&&q.inside.split('|').includes(b.osm))
   const a=[+v.east,+v.north]
   const plan=draw('Nearest quarry outline and ministry point',rings.flat().concat([a]),(X,Y)=>
    '<path fill="#245b62" fill-rule="evenodd" stroke="'+mint+'" stroke-width="1" d="'+rings.map(r=>'M'+r.map(([x,y])=>X(x)+' '+Y(y)).join('L')+'Z').join('')+'"/>'+
    others.map(t=>dot(X(t.east),Y(t.north),blue,3)).join('')+dot(X(a[0]),Y(a[1]),amber,4.5))
   const k=b.osm.slice(5),url='https://www.openstreetmap.org/'+(b.osm[4]==='W'?'way/':'relation/')+k
   return title(t.name)+
    (plant?warn('Factory inputs · '+(t.inputs||'unreported')):t.site?globe(t.site)+p('Mapped · '+esc(t.classification)):warn('Held · '+t.reason))+
    plan+p('Gold is the selected point. Blue shows other entries inside the green outline. The display is simplified. The test uses the original rings.')+
    table([['Archive ID',v.ref+' · FID '+t.fid],['Coordinates',pctCoord(t.lat)+' N, '+pctCoord(t.lon)+' E'],['Emirate',t.emirate],['Boundary check',v.adm],...(plant?[['Nearest register',t.nearest+' · '+km(t.metres)]]:[['Status',t.status],['Material',[t.primary,t.secondary].filter(Boolean).join(', ')||'Unresolved'],['World map',t.world],['Same point',t.same_xy]]),['Outline',b.osm+' · '+(v.inside?'inside':'outside')],['Edge',v.edge_m+' m'],['Name',b.name],['Satellite · Tang & Werner',v.TW_inside?'TW-'+v.TW_inside:'Outside'],['Satellite · Maus',v.Maus_inside?'MV-'+v.Maus_inside:'Outside']])+
    (v.mismatch==='1'?warn('Check the emirate label against the boundary edition. No reassignment.'):'')+
    (t.primary?p(link(u['op.html'],'Bontrup · three quarries')+' · '+pdf('gain',8,'GAIN · Jan 2019')+' · '+pdf('gain2',8,'Other copy')):'')+
    (['95','96'].includes(t.num)&&!plant?warn('Both operators work Khor Khuwair. The shared outline does not separate their faces.')+jump('facilities/FAC_ARE0088_01','Inspect the Saqr Port link'):'')+
    (plant?quarry(t.nearest):'')+others.map(q=>quarry(q.number)).join('')+
    p(link(url,'View outline')+' · '+link('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors · ODbL')+' · '+link(u['border.json'],'geoBoundaries')+' · '+csv('comparison','Tests')+' · '+csv('plants','Factories'))+
    p('GCC extract · 1 January 2026. No supply chain, identity or operating status follows from proximity.')+policy()
  })
 }
 function pctCoord(v){return Number(v).toFixed(5)}
 if(tab==='facilities')return show(p('USGS · 2024 facilities tables. 27 of 57 product entries now link to 14 operations. A name can identify an operation while a particular product, holder or year remains in doubt.'),'Product entry',data(tab),'entry',v=>v.facility+' · '+(v.form||v.commodity)+' · '+v.name,'FAC_ARE0088_01',t=>{
  const fi=t.facility.startsWith('FIN')
  return title(t.name)+(t.site?globe(t.site):warn('No operation selected'))+
   table([['Product',t.commodity+' '+t.form],['Operator',t.operator],['Place',t.place],['Status',t.status],['USGS record',t.record],['PDF · layout line',t.page+' · '+t.line]])+
   p(esc(t.note))+p(esc(t.pdf_line))+
   (fi?go('suomi/facilities/'+t.facility,'Review GTK candidates'):t.leads.split('|').filter(Boolean).map(quarry).join(''))+
   (t.facility==='ARE0086'?p(link(u['riddhi.html'],'Company profile')+' · '+link(u['red.html'],'Products')):'')+
   p(link(u[t.file]+'#page='+t.page,'USGS chapter')+' · '+link(t.url,'Database')+' · '+csv('facilities','Concordance'))
 })
}
