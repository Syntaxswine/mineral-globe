// Keep USGS release IDs, commodity rows and the yearbook namespaces separate.
function baksanView(d,focus,{go,repo,pick,list,normalize,query,all,box}){
 const [tab,id]=focus?focus.split('/'):['sites']
 const nav=(k,t)=>go('baksan/'+k,t||k,k===tab)
 const heading='<h3>From a facility to its evidence</h3><nav>'+nav('sites','Asia-Pacific')+nav('links','Yearbook comparison')+nav('legacy','Eurasia 2007')+'</nav>'+
 '<nav>'+nav('timeline','Tyrnyauz history')+nav('chemistry','Fluorite brine')+nav('thermal','Inclusion stages')+nav('growth','Growth order')+nav('ages','Zircon ages')+'</nav>'
 const grid=rows=>'<table><tbody>'+rows.filter(([,v])=>v).map(([k,v])=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('')+'</tbody></table>'
 const note=t=>t?'<p class="gold">'+esc(t)+'</p>':''
 const source=r=>link(r.url,r.locator)
 const locate=k=>k?link('#mine/'+k,'Globe · '+k):''
 const geo=r=>r.lat&&r.lon?r.lat+', '+r.lon:''
 const book=link('https://doi.org/10.5066/P1KEQASH','USGS 2024 yearbook')
 const thesis='Prokofiev & Samsonov (2022), printed pp. 128–130'
 const geochron='Soloviev et al. (2021) · zircon LA-ICP-MS'
 const registers=link('https://doi.org/10.5066/P9HK2K8I','China')+' · '+link('https://doi.org/10.5066/P13YRCDU','Indo-Pacific')+' · '+book
 function show(intro,key,initial,group,title,detail,credit,extra=''){
  const rows=d[tab]
  const countries=!!rows[0].country
  const choices=countries?pick('bakCountry','Country or area',all('All',rows.map(r=>r.country))):''
  $('shBody').innerHTML=heading+'<p>'+intro+'</p><div id="shFilters">'+query('Search this register')+choices+pick('bakGroup','Group',all('All',rows.map(group)))+'</div>'+box+
    '<p>'+[tab,...(extra?extra.split(' '):[]),'sources'].map(k=>link(repo+'Baksan-'+k+'.csv',k+' CSV')).join(' · ')+'</p><small>'+credit+'</small>'
  const index=new Map(rows.map(r=>[r,normalize(Object.values(r).join(' '))]))
  list(rows,(r,q)=>(!$('bakGroup').value||$('bakGroup').value===group(r))&&
   (!countries||!$('bakCountry').value||$('bakCountry').value===r.country)&&index.get(r).includes(q),
   title,r=>detail(r)+'<p>'+link('#registers/baksan/'+tab+'/'+r[key],'Link to this record')+'</p>',rows.find(r=>r[key]===(id||initial)))
 }
 if(tab==='sites')return show('USGS · 1,146 mapped references including two after review. Inspect all 1,201 facility IDs including holds. China targets 2019. Dates below are layer completion dates. Assumed activity and development do not prove production.',
 'uid','MNG036',r=>r.decision,r=>r.uid+' · '+r.name+' · '+r.country,r=>{
  const refs=d.links.filter(v=>v.uid===r.uid)
  const pos=r.accuracy==='E'?'Exact in source':r.accuracy==='A'?'Approximate':'Mixed'
  return '<h4>'+esc(r.name)+'</h4>'+locate(r.site)+grid([['Decision',r.decision],['Region',r.division],['Location',r.place],['Commodity',r.commodity],['Status',r.status],['Reported precision',pos],['Layer complete',r.snapshot]])+
    note(r.site?'A facility may group several workings. '+(pos==='Approximate'?'The marker may represent a wider area.':''):'No marker. Check all source coordinates before assigning this facility.')+
    (r.uid==='NZL032'||r.uid==='NZL041'?go('waikato/review/'+r.entries,'Check position against footprint'):'')+link(r.url,'USGS data release')+'<nav>'+refs.map(v=>nav('links/'+v.id,v.facility+' · '+v.decision)).join('')+'</nav>'+
    d.features.filter(x=>x.uid===r.uid).map(x=>'<article><b>'+esc(x.inventory+' · OBJECTID '+x.feature)+'</b>'+grid([['Name',x.name],['Product',[x.commodity,x.form].filter(Boolean).join(' · ')],['Operator',x.operator],['Status',x.status],['Position',geo(x)],['Confidence',x.accuracy],['Source / map',x.iso+' / '+(x.point_iso||'no land hit')]])+'</article>').join('')
 },registers,'features screen')
 if(tab==='links')return show('A matching ID can describe different operations. Compare both names, products, operators and areas. Only reviewed references add a yearbook link. A prior placement remains independent.',
 'id','CHN0014-CHN0014',r=>r.decision,r=>r.id+' · '+r.decision,r=>'<h4>'+esc(r.decision)+'</h4>'+grid([['GIS ID',r.uid],['GIS name',r.name],['GIS place',r.place],['Yearbook ID',r.facility],['Yearbook name',r.yearbook_name],['Yearbook place',r.yearbook_place],['Common product',r.commodity],['Common operator',r.operator],['Yearbook rows',r.source_rows]])+
 (r.decision==='ID collision'?note('Shared spelling of the identifier alone cannot establish identity.'):'')+
 nav('sites/'+r.uid,'Inspect GIS record')+(r.site?'<p>Yearbook position · '+locate(r.site)+'</p>':'')+book,registers)
 if(tab==='legacy')return show('USGS · same name and country across two editions. A means approximate, F identifies a facility at global scale. Earlier rows can share positions or disagree about commodities.',
 'id','N510',r=>r.decision,r=>r.candidate+' · '+r.name,r=>'<h4>'+esc(r.name)+'</h4>'+note(r.note)+
 grid([['Decision',r.decision],['2007 location',r.old_area],['Position',geo(r)],['Precision',r.accuracy],['2007 operator',r.old_operator],['Product',r.old_product],['2007 status',r.old_status],['Yearbook',r.facility],['Area',r.place],['Operator',r.operator],['Yearbook products',r.commodity],['Status',r.status],['Footnote',r.footnote]])+locate(r.candidate)+' · '+source(r)+' · '+book+
 (r.id==='N510'?'<nav>'+nav('timeline','Two records at Tyrnyauz')+'</nav>':''),book)
 if(tab==='timeline')return show('One approximate point, two 2007 product records and conflicting operating histories. Keep the mine, open pit, planned plant and sampling sites distinct.',
 'id','T3',r=>r.date.slice(0,4),r=>r.date+' · '+r.title,r=>'<h4>'+esc(r.date+' · '+r.title)+'</h4>'+note(r.note)+grid([['Source anchor',r.anchor]])+source(r)+
 '<nav>'+nav('legacy/N510','Yearbook status')+nav('timeline/T1','2001 shutdown')+nav('timeline/T4','2007 tungsten')+nav('timeline/T7','2022 footnote')+(r.id.startsWith('RU-')?go('taiga/permits/'+r.id,'Read regulatory entry'):'')+'</nav>'+locate('NEU-510')+' · '+locate('NEU-613'),'Tyrnyauz · Kabardino-Balkaria, Russia')
 if(tab==='chemistry')return show('Fluorite at Tyrnyauz · seven primary multiphase inclusions. One group composition. Peak timing may reflect solids, dissolved species or solubility. No individual analyses or complete broth.',
 'element','W',r=>r.signal,r=>r.element+' · '+r.reported+' g/kg',r=>'<h4>'+esc(r.element+' · '+r.reported+' g/kg solution')+'</h4>'+
 grid([['mg/kg · ×1,000',r.mg_kg],['Signal peak',r.signal],['Material',r.group],['Method',r.method]])+source(r)+
 '<p>'+link(r.url.replace('#page=131','#page=130'),'Sample and ablation settings')+'</p><nav>'+nav('thermal/F9','57 wt% equivalent')+nav('thermal/F11','Heating and leakage')+'</nav>',thesis)
 if(tab==='thermal')return show('Read the ranges in printed order. Fluorite and granite-hosted quartz have distinct fluid histories. Th measures homogenization. The pressure correction needed to estimate trapping conditions is separate.',
 'id','F11',r=>r.host,r=>r.host+' · '+r.event+' · '+r.value,r=>'<h4>'+esc(r.group)+'</h4>'+grid([['Host',r.host],['Event',r.event],['Reported',[r.value,r.unit].filter(Boolean).join(' ')]])+note(r.note)+
 source(r)+'<nav>'+nav('thermal/F15','Quartz · late brine')+nav('thermal/F9','Fluorite estimate')+nav('growth/G18','Compare generations')+'</nav>',
 thesis+' · Soloviev et al. (2026), abstract')
 if(tab==='growth')return show('Skarn and later alteration show opposite replacements. The steps apply to each named stage. They do not define a universal mineral order.',
 'id','G2',r=>r.phase,r=>r.id+' · '+r.earlier+' → '+r.later,r=>'<h4>'+esc(r.phase)+'</h4>'+grid([['Earlier',r.earlier],['Later',r.later],['Text anchor',r.anchor]])+
 note(r.note)+source(r)+'<nav>'+nav('growth/G2','Skarn direction')+nav('growth/G7','Later reversal')+nav('timeline/T6','Sampling context')+nav('ages','Intrusion ages')+'</nav>',
 'Gramenitskiy & Kononov (2019) · Soloviev et al. (2021, 2026)')
 return show('Tyrnyauz · 94 zircon analyses. Ages constrain host rocks. They cannot directly date a given fluid inclusion. The authors use 2σ for ages in tables 2–4 and 1σ in tables 5–7.',
 'id','Z5-9',r=>r.rock,r=>r.id+' · '+r.rock+' · '+r.age68_Ma+' Ma',r=>'<h4>'+esc(r.rock)+'</h4>'+grid([['Spot',r.spot],['²⁰⁶Pb/²³⁸U · Ma',r.age68_Ma+' ± '+r.age68_sigma+' ('+r.age_error+')'],['²⁰⁷Pb/²³⁵U · Ma',r.age75_Ma&&r.age75_Ma+' ± '+r.age75_2sigma+' (2σ)'],['²⁰⁷Pb/²³⁵U',r.ratio75],['²⁰⁶Pb/²³⁸U',r.ratio68],['Rho',r.rho],['Th/U',r.th_u],['U · g/t',r.u_g_t],['Basis',r.basis]])+note(r.note)+source(r)+
 '<nav>'+nav('ages/Z7-30','Check spot 30')+nav('growth/G15','Skarn and granite')+'</nav>',geochron)
}
