// District positions stay on the source page. No new geographic point is generated here.
function baryView(focus,{go,pick,repo}){
 const d=baryData,find=(k,id)=>d[k].find(t=>t.key===id)
 const jump=(path,s,on)=>go('bary/'+path,s,on)
 const anchor=(k,s)=>'<a href="#'+esc(k)+'">'+esc(s)+'</a>'
 const file=(k,s)=>link(repo+'Bary-'+k+'.csv',s)
 const src=(f,s,n)=>link(find('sources',f).url+(n?'#page='+n:''),s)
 const page=(f,n,s)=>src(f+'.pdf',s||'PDF '+n,n)
 const p=s=>'<p>'+s+'</p>',h=s=>'<h4>'+esc(s)+'</h4>',warn=s=>'<p class="irWarn">'+esc(s)+'</p>'
 const grid=rows=>'<table><tbody>'+rows.map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(String(v===''||v==null?'—':v))+'</td></tr>').join('')+'</tbody></table>'
 const svg=(name,height,body)=>'<svg role="group" aria-label="'+esc(name)+'" viewBox="0 0 320 '+height+'">'+body+'</svg>'
 const txt=(x,y,s,c='#b2c9de',a='start')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+a+'">'+esc(String(s))+'</text>'
 const teal='#7fe5d1',gold='#ffc470'
 const to=(k,id,label)=>anchor('registers/bary/'+k+'/'+id,label)
 const mine=k=>to('mines',k,find('mines',k).name)
 const ran=n=>page('ranor',n,'Ranorosoa · PDF '+n)
 const chan=n=>page('chan',n,'Thesis p. '+(n-16))
 const gem=n=>page('irondro',n,'Pardieu et al. p. '+(+n+334))
 const nav=links=>links.length?'<nav>'+links.join(' · ')+'</nav>':''
 const line=(a,b,x,y,c='#3f6278',w=1)=>'<path d="M'+a+' '+b+'L'+x+' '+y+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'
 const dot=(x,y,r,c,stroke=c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="'+stroke+'" fill="'+c+'"/>'
 const call=(k,t,active,x,y,lx,ly,name,c,a)=>'<a href="#registers/bary/'+k+'/'+t.key+'" aria-label="'+esc(name)+'"><title>'+esc(name)+'</title>'+
  line(x,y,lx+(a==='end'?4:-4),ly-4)+'<rect x="'+(a==='end'?lx-name.length*7.4:lx)+'" y="'+(ly-14)+'" width="'+(name.length*7.4)+'" height="18" fill="transparent"/>'+(active?dot(x,y,9,'none',gold):'')+dot(x,y,4,c,'#081b2b')+
  txt(lx,ly,name,active?gold:c,a)+dot(x,y,10,'transparent')+'</a>'
 const dated={A2:[98,201],B1:[207,70],MAC:[212,240],AV:[112,24],VO:[213,211],AN:[106,233],SA:[125,260],SU:[211,295],CO:[154,110]}
 function plan(t){
  const X=t=>158+(t.x_pt-240)*.85,Y=t=>21+(t.y_pt-378)*.85
  return svg('2020 positions in page space. Tap a name to inspect it.',308,
   [41,104,167,230,293].map(y=>line(11,y,309,y,'#102d41')).join('')+
   txt(304,26,'N',teal,'end')+line(299,34,299,56,teal)+line(299,34,295,40,teal)+line(299,34,303,40,teal)+
   d.controls.map(v=>dot(X(v),Y(v),3,'#081b2b','#d2e8ef')+txt(X(v)+(v.name==='Irondro'?-9:v.name==='Morafeno'?9:-8),Y(v)+(v.name==='Morafeno'?11:4),v.name,'#a2bcd1',v.name==='Morafeno'?'start':'end')).join('')+
   d.mines.filter(v=>v.drawing).map(v=>{
    const [x,y]=dated[v.key],c=v.key==='CO'?'#94bdff':v.basis.startsWith('Visited')?teal:'#ced7e0'
    return call('mines',v,v.key===t.key,X(v),Y(v),x,y,v.key==='CO'?'Corundum':v.name,c,x>158?'start':'end')
   }).join(''))
 }
 function original(t){
  return h('Northern marks · 2003')+svg('The four numbered northern stars in the original thesis',135,d.stars.map(v=>{
   const [x,y]=[[206,27],[97,24],[108,81],[215,118]][+v.number-1]
   return call('mines',v,v.key===t.key,153+(v.x_pt-250)*2.7,27+(v.y_pt-263)*2.7,x,y,v.number+' '+find('mines',v.key).name,teal,x>158?'start':'end')
  }).join(''))+p('The large star is no. 1 in the thesis. The redrawn map puts Morarano beside it and uses a separate literature mark for Ambodibakoly. '+chan(21)+' · '+chan(22)+' · '+file('stars','Star positions'))
 }
 const growthLinks=k=>nav(d.growth.filter(v=>v.place===k).map(v=>to('growth',v.key,v.later)))
 function alias(){
  return h('One mine name changed')+
   p(gem(82)+' identifies Ankadilalana as the former name of Ambodibakoly. The two historical entries are '+d.aliases[0].pair_km+' km apart. Both give populated places. Both date fields are disputed.')+
   grid(d.aliases.map(v=>[v.name,v.key+' · '+v.lat+', '+v.lon+' · '+(v.production==='1945'?'1945 or earlier':v.production)]))+
   nav(d.aliases.map(v=>anchor('registers/kian/sites/'+v.key,v.key+' ↗')))+
   p('Years refer to reported production starts. Keep the published alias while withholding a shared coordinate and start date. '+file('aliases','Compare entries'))
 }
 function workings(t){
  const links=d.rocks.filter(v=>v.place===t.key).map(v=>to('fluids',v.key+(v.key==='MAC5'?'-LC':'-P'),v.key+' · fluid evidence'))
  if(['A2','B1'].includes(t.key))links.push(to('samples',t.key==='A2'?'A21':'B11','1993 sampling sketch'))
  if(['MAC','AV'].includes(t.key))links.push(to('profiles','Cs','Compare emerald chemistry'))
  return h(t.name+' · '+t.commodity)+p(esc(t.basis)+' · '+esc(t.note))+nav(links)+plan(t)+
   p('Green marks show field visits to emerald sites, blue marks corundum and grey marks inherited or literature sites. Rings indicate villages. '+to('checks',d.checks[1].key,'Why the scale fails'))+
   (!t.drawing?warn('This entry has no unambiguous named symbol in the later map. Select another name or inspect its source below.'):'')+
   nav([...(t.doc2020?[gem(84),gem(85),gem(86)]:[]),...t.chan_pages.split(' ').filter(Boolean).map(chan)])+
   (t.key==='B1'?alias():'')+
   (find('stars',t.key)?original(t):'')+growthLinks(t.key)+
   p('All marks stay in the local diagram. Operating status applies only to the cited visit. '+file('mines','12 records')+' · '+anchor('mine/KIG-KIAN','Kianjavato on Earth'))
 }
 function checks(t){
  const X=n=>116+10.2*n
  return h(t.village1+' to '+t.village2)+grid([['Printed bar',t.page_km+' km'],['Village points',t.globe_km+' km'],['Distance ratio',t.ratio+' ×']])+
   svg('Village distances from printed scale in gold and gazetteer in green, kilometres',206,
    [0,5,10,15].map(n=>line(X(n),20,X(n),197)+txt(X(n),15,n,teal,'middle')).join('')+
    d.checks.map((v,i)=>{
     const y=34+i*29
     return txt(8,y+5,v.village1.slice(0,5)+' / '+v.village2.slice(0,5),t.key===v.key?gold:undefined)+line(116,y-4,X(v.page_km),y-4,gold,4)+line(116,y+4,X(v.globe_km),y+4,teal,4)
    }).join(''))+
   p('Gold uses the 1 km bar. Green uses great-circle distances between named places. Gazetteer positions can be rounded and a village covers an area. A single scale correction would leave disagreement.')+
   nav(d.controls.map(v=>link('https://www.geonames.org/'+v.key+'/',v.name)))+p(gem(84)+' · '+file('checks','Six checks')+' · '+file('controls','Controls')+' · '+mine('B1'))
 }
 function samples(t){
  const a=t.quarry==='A2',q=d.samples.filter(v=>v.quarry===t.quarry)
  const X=v=>a?81+(v.x_pt-193)*.95:110+(v.x_pt-187)*.95,Y=v=>a?40+(v.y_pt-232)*.93:29+(v.y_pt-174)*.53
  const labels=a?[[277,37],[135,78],[47,145],[242,220]]:[[237,266],[140,232],[227,180],[70,32]]
  return h(t.key+' · '+t.view)+p(mine(t.quarry)+' · '+esc(t.material))+
   svg('Sample marks by page position. Select a sample to read its spectra.',a?246:285,
    (a?line(51,235,187,204,'#31556b',7)+txt(28,221,'Gallery'):
     line(54,249,262,249)+txt(12,252,'0 m')+line(169,29,256,29)+txt(268,32,'25 m'))+
    q.map((v,j)=>call('samples',v,v.key===t.key,X(v),Y(v),...labels[j],v.key,teal,labels[j][0]<X(v)?'end':'start')).join(''))+
   p(a?'Three mineralised lenses and a country-rock sample. The two gallery offsets on the drawing do not establish a survey grid.':'A vertical view of two lenses. The 0 and 25 m labels refer to the face. Intermediate levels are drawn unevenly.')+
   h('Printed slide matches')+(d.spectra.some(v=>v.sample_prefix===t.key)?nav(d.spectra.filter(v=>v.sample_prefix===t.key).map(v=>to('spectra',v.key,v.key+' · '+v.slide+' · '+v.mineral))):p('No matching number in the seven Appendix II spectra.'))+
   warn('The engineer collected these rocks in October 1993. The fluid photographs come from two separate crystals from the permit.')+
   p(ran(7)+' · '+ran(t.page)+' · '+file('samples','Sample marks')+' · '+to('optical','a','Separate crystals'))
 }
 function spectra(t){
  return h(t.key+' · '+t.slide)+p(esc(t.mineral))+grid([['Appendix II',t.listed],['Instrument','JEOL 35 C · SEM-EDS'],['Analyst','A. Barreau · Nantes'],['Printed date and time',t.local_stamp]])+
   warn(t.limit)+p('The printed slide prefix points to '+to('samples',t.sample_prefix,t.sample_prefix)+'. Compare the quarry list with the instrument label. These are rock minerals.')+
   nav([ran(7),ran(12),ran(32),ran(t.page),file('spectra','All seven spectra')])
 }
 function optical(t){
  return h('Plate '+t.key+' · '+t.magnification+'×')+p(esc(t.detail))+grid([['Visible class',t.family],['Interpreted origin',t.timing],['Observation','Room temperature · transmitted natural light'],['Register',t.scope],['Panel',t.position]])+
   warn('These plates describe shapes and phases. Neither a chemical analysis nor an A or B quarry assignment follows from them.')+
   nav([ran(7),ran(14),ran(25),ran(51),ran(t.page),file('optical','Plates a–o'),to('samples','A21','Quarry material')])
 }
 function profiles(t){
  const max=Math.max(+t.AV_max,+t.MAC_max),X=n=>18+280*n/max
  return h(t.analyte+' · '+t.unit)+p('Emerald crystal composition · LA-ICP-MS')+
   svg('Minimum to maximum. Circle shows median and tick shows mean.',147,['AV','MAC'].map((k,i)=>{
    const y=47+65*i,c=i?gold:teal,low=t[k+'_min'],high=t[k+'_max'],avg=X(t[k+'_mean'])
    return txt(13,y-23,find('mines',k).name,c)+txt(304,y-23,low+' – '+high+' '+t.unit,c,'end')+
     line(18,y,298,y)+line(X(low),y,X(high),y,c,5)+dot(X(t[k+'_median']),y,5,'#081b2b',c)+line(avg,y-9,avg,y+9,'#fff',1.5)
   }).join(''))+
   grid([['Range comparison',t.separation],['North · median / mean',t.AV_median+' / '+t.AV_mean],['South · median / mean',t.MAC_median+' / '+t.MAC_mean]])+
   p('Open circles mark medians. White ticks mark means. Three laser spots per stone. Eight of 18 reported ranges separate, including total alkalis. They cannot establish the origin of an unknown specimen.')+
   p('The eight northern stones were attributed to '+mine('AV')+' by a miner off site (D). The seven southern stones came from '+mine('MAC')+' on site without witnessed extraction (C).')+
   warn('These values describe solid emerald. Two-phase inclusions in the southern suite carry no measured salinity here.')+
   nav([gem(86),gem(87),gem(88),gem(89),file('profiles','Table I comparisons')])
 }
 const val=v=>v.first+(v.last?' to '+v.last:'')+' '+v.unit
 function salinity(t){
  const rows=d.readings.filter(r=>r.quantity==='Salinity'),X=n=>132+n*16.3
  return h('What did the water carry?')+svg('Salinity estimates in weight percent NaCl equivalent. The hollow marker is an analogy.',182,
   [0,5,10].map(n=>line(X(n),21,X(n),174)+txt(X(n),15,n+'%',teal,'middle')).join('')+
   rows.map((v,i)=>{
    const y=35+i*25,c=t.key===v.fluid?gold:teal
    return '<a href="#registers/bary/fluids/'+v.fluid+'"><title>'+esc(val(v))+'</title>'+txt(9,y+4,v.fluid+(i===1?' · V-5':''),c)+
      (v.last?line(X(v.first),y,X(v.last),y,c,5):dot(X(5),y,5,'none',c))+'</a>'
   }).join(''))+
   p('Bars show the authors’ wt% NaCl equivalent estimates. MS1 appears twice because the text and table disagree. The hollow circle marks an analogy. Select a sample label to see its measurements.')
 }
 function fluid(t){
  const r=find('rocks',t.sample),b=find('bounds',t.sample),q=d.pairs.filter(v=>v.fluid===t.key),pPage=t.timing==='Primary'?98:100
  const group=d.readings.filter(v=>v.fluid===t.key)
  return h(t.sample+' · '+t.host+' · '+t.phase)+p(t.timing+' inclusions in '+esc(r.rock.toLowerCase())+'. '+(r.place?mine(r.place)+' · '+chan(r.section):'Morafeno region')+' · '+chan(81))+
   warn(t.limit)+
   (group.length?'<table><tbody>'+group.map(v=>'<tr><th scope="row">'+esc(v.quantity)+'</th><td>'+esc(val(v))+'<br>'+esc(v.basis)+' · '+page('chan',v.page,v.locator)+'</td></tr>').join('')+'</tbody></table>':p(chan(t.page)+' · '+t.locator))+
   (t.timing==='Primary'?p('V-2 prints '+b.TfCO2min+' under minimum and '+b.TfCO2max+' under maximum. The display orders those endpoints numerically. '+file('bounds','Printed columns')):'')+
   (t.P_kbar_if_500C?p('Assuming trapping at 500 °C, the authors infer '+t.P_kbar_if_500C+' kbar from isochores. '+chan(t.host==='Beryl'?pPage:t.page)):'')+
   (q.length?p(to('pairs',q[0].key,'Inspect '+q.length+' anomalous temperature pair'+(q.length>1?'s':''))):'')+
   p(esc(r.detail))+nav(d.fluids.filter(v=>v.sample===r.key&&v!==t).map(v=>to('fluids',v.key,v.host+' · '+v.phase+' · '+v.timing)))+
   salinity(t)+h('How far does the evidence travel?')+
   p('Chan Peng used a Chaix-Meca heating and freezing stage, with ±0.2 °C low-temperature precision. Phase changes constrain fluid properties. Homogenisation need not equal trapping temperature.')+
   p('Moine et al. give 5–10 wt% NaCl equivalent for quartz and XCO₂ ≥0.8 for beryl at district scale. Their 5.5 wt% solution at 500 °C and 2 kbar is a model input. These values cannot fill an individual sample gap.')+
   nav([chan(76),chan(104),page('moine',5,'Regional summary'),page('moine',6,'Model inputs'),file('rocks','Samples'),file('fluids','Populations'),file('readings','Readings'),anchor('registers/kian/raman/R1284','Separate Raman study')])
 }
 function pairs(t){
  const f=find('fluids',t.fluid),X=n=>29+(+n+66)*25,Y=n=>165-(+n+4)*4
  return h(f.sample+' · '+f.host)+p(t.locator+' · '+chan(t.page))+
   svg('CO₂ melting versus CO₂ homogenisation in degrees Celsius. Selected pair in gold.',210,
    [-66,-64,-62,-60,-58,-56].map(n=>line(X(n),22,X(n),168)+txt(X(n),184,n,undefined,'middle')).join('')+
    [0,10,20,30].map(n=>line(28,Y(n),290,Y(n))+txt(21,Y(n)+4,n,undefined,'end')).join('')+
    txt(9,14,'CO₂ homogenisation · °C')+txt(305,201,'CO₂ melting · °C',teal,'end')+
    d.pairs.filter(v=>v!==t).concat(t).map(v=>'<a href="#registers/bary/pairs/'+v.key+'"><title>'+esc(v.key+' '+v.fluid)+'</title>'+
      dot(X(v.TfCO2_C),Y(v.ThCO2_C),v===t?5:3,v===t?gold:v.CH4_percent_estimate?teal:'#081b2b',v===t?gold:teal)+'</a>').join(''))+
   grid([['CO₂ melting',t.TfCO2_C+' °C'],['CO₂ homogenisation',t.ThCO2_C+' °C'],['CH₄ model',t.CH4_percent_estimate?t.CH4_percent_estimate+'%':'Incompatible'],['Interpretation',t.interpretation]])+
   p('Gold selects one exceptional pair. Hollow symbols failed the binary CO₂–CH₄ interpretation. The other estimates depend on that model. The thesis calls for Raman confirmation. No individual cavity identifiers are given.')+
   nav([to('fluids',f.key,'Read this population'),chan(98),file('pairs','All pairs')])
 }
 function growth(t){
  return h(t.earlier+' → '+t.later)+p(find('mines',t.place)?mine(t.place):esc(t.place))+p(esc(t.basis))+warn(t.limit)+nav([src(t.source,t.source+' · '+t.locator,t.page),file('growth','Relative events'),to('optical','k','Secondary trails')])
 }
 const tabs={
  mines:['Workings',d.mines,t=>t.name,workings,'A2'],
  samples:['Sketches',d.samples,t=>t.material,samples,'A21'],
  spectra:['Slides',d.spectra,t=>t.slide+' · '+t.mineral,spectra,'F14'],
  fluids:['Fluids',d.fluids,t=>t.host+' · '+t.phase+' · '+t.timing,fluid,'MGBe-L'],
  pairs:['Gas estimates',d.pairs,t=>t.fluid+' · '+t.TfCO2_C+' °C',pairs,'T6'],
  profiles:['Emeralds',d.profiles,t=>t.separation,profiles,'Cs'],
  optical:['Plates',d.optical,t=>t.detail,optical,'a'],
  growth:['Sequence',d.growth,t=>t.earlier+' → '+t.later,growth,'G4'],
  checks:['Scale',d.checks,t=>t.village1+' to '+t.village2,checks,d.checks[1].key]
 }
 const [tab='mines',id]=focus?focus.split('/'):[]
 const [heading,list,name,render,first]=tabs[tab]||tabs.mines
 $('shBook').innerHTML='<style>#byPanel{overflow-wrap:anywhere}#byPanel nav{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}#byPanel .inlineButton{max-width:100%;height:auto;white-space:normal;text-align:left}#byPanel :is(select,input){width:100%;max-width:100%;padding:8px;box-sizing:border-box}#byPanel table{table-layout:fixed;width:100%;min-width:0}#byPanel :is(th,td){white-space:normal;overflow-wrap:anywhere}#byPanel th{width:39%}#byPanel svg a{cursor:pointer}#byPanel svg a:hover text,#byPanel svg a:focus text{fill:white;text-decoration:underline}#byPanel svg{display:block;width:100%;height:auto;max-width:460px;background:#081b2b;border-radius:9px;font:12px system-ui;stroke:none}</style>'+
  '<section id="byPanel"><h3>Madagascar · Emerald workings</h3><nav>'+Object.entries(tabs).map(([k,[title]])=>jump(k,title,k===tab)).join('')+'</nav>'+
  '<label>Find in '+heading+'<input type="search" id="byFind" placeholder="ID, place, material or sample"></label>'+
  '<div id="byChoose"></div><nav style="justify-content:space-between"><button class="inlineButton" id="byPrev">← Previous</button><button class="inlineButton" id="byNext">Next →</button></nav><div id="byRead"></div>'+
  p(link(repo+'Bary.md','Methods and limits')+' · '+file('sources','Source files')+' · '+file('pages','Page hashes'))+'</section>'
 let filtered=list
 function draw(i){
  const t=filtered[i],prev=$('byPrev'),next=$('byNext')
  prev.disabled=i<=0;next.disabled=i>=filtered.length-1
  if(!t){$('byChoose').innerHTML='No matching record';$('byRead').innerHTML='';return}
  const lo=Math.max(0,Math.min(i-40,filtered.length-100))
  $('byChoose').innerHTML=pick('byPick',heading+' · '+(i+1)+' / '+filtered.length,filtered.slice(lo,lo+100).map(a=>[a.key,a.key+' · '+name(a)]),t.key)
  $('byPick').onchange=e=>draw(lo+e.target.selectedIndex)
  prev.onclick=()=>draw(i-1)
  next.onclick=()=>draw(i+1)
  $('byRead').innerHTML=render(t)+p(anchor('registers/bary/'+tab+'/'+t.key,'Link to this record'))
 }
 $('byFind').oninput=e=>{
  const q=e.target.value.trim().toLowerCase()
  filtered=list.filter(t=>[name(t),...Object.entries(t).filter(([k])=>!['outline','shape','printed','shape_sha256','profile_links','utm'].includes(k)).map(([,v])=>v)].join(' ').toLowerCase().includes(q))
  draw(0)
 }
 draw(Math.max(0,list.findIndex(t=>t.key===(id||first))))
}
