// Source IDs, rather than proximity, define shared records.
const associations=(()=>{
 const names={...title,KUK:'Kukulbey · tungsten workings',BC:'BC MINFILE',NODD:'Nordic deposits',TAS:'Mineral Resources Tasmania',VIC:'Victoria · MINSITE'}
 if(publicAtlas)names.BC='BC · literature only'
 const row=i=>i<sites.length?sites[i]:net.extra[i-sites.length]
 const outside=r=>!['United States','Unspecified','Unknown',''].includes(r[3])
 const normalize=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase()
 const count=(n,s)=>fmt(n)+' '+s+(n===1?'':'s')
 const fields=(ids,k)=>net.terms[ids.find(j=>net.terms[j][0]===k)]
 const baseline=a=>({a,b:'',area:'',feed:'',rule:'',order:'',scope:'',q:'',leads:false})
 // Evidence filters operate on source + locator. Shared locality or sample labels alone are insufficient.
 const studyIndex=new Map(catalog.trapped.map((t,i)=>[t[1]+'|'+t[2],i]))
 const byMine=new Map(),regionalIndex=new Map(),reviewed=new Map()
 const matches=(e,o)=>(e.a===o.a&&e.b===o.b)||(e.a===o.b&&e.b===o.a)
 const sequence=(i,o)=>net.growth[i]?.filter(e=>matches(e,o))||[]
 let net,loading,view=null,mapped=null
 async function prepare(){
  const bytes=Uint8Array.from(atob(networkPayload()),c=>c.charCodeAt(0))
  net=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
  for(const record of net.records){
   const [i,mine,ids]=record
   if(net.growth[i])reviewed.set(i,record)
   if(!mine)continue
   const id=row(i)[5]
   byMine.set(id,record)
   if(i<sites.length)continue
   for(const j of ids){
    const [k,term,role]=net.terms[j]
    if(!regionalIndex.has(k))regionalIndex.set(k,[])
    regionalIndex.get(k).push([id,[role.toLowerCase(),term]])
   }
  }
 }
 function load(){
  if(!loading)loading=prepare().catch(err=>{loading=null;throw err})
  return loading
 }
 function url(r){
  if(r[6])return r[6]
  if(r[4]==='MED')return 'https://www.mindat.org/loc-'+r[5]+'.html'
  if(r[4]==='MRDS')return 'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+r[5]
  if(r[4]==='Case')return cases[r[5]].source
  return registry[r[4]].url
 }
 function mineButton(id){
  const entry=byMine.get(id)
  return entry?.[2].length>=2?'<button class="inlineButton siteNetwork" data-net-mine="'+esc(id)+'">Explore '+entry[2].length+' Vugg minerals ↗</button>'+
   (net.growth[entry[0]]?'<button class="inlineButton siteNetwork" data-growth="'+entry[0]+'">Growth sequences ↗</button>':''):''
 }
 function fieldText(term){
  const [k,name,role,caution,pos]=term
  return '<span class="netField"><strong>'+esc(label(k))+'</strong> · '+esc(role)+' · '+esc(name)+(pos?' · '+esc(pos):'')+(caution?' <em>'+esc(caution)+'</em>':'')+'</span>'
 }
 function studies([i],o){
  return (net.leads[i]||[]).filter(([k])=>k===o.a||k===o.b)
 }
 function studyLinks(record,o){
  const hits=studies(record,o)
  if(!hits.length)return ''
  return '<div class="leadNote">Named locality · sample match unverified'+[...new Set(hits.map(t=>t[3]))].map(reason=>'<small>'+esc(reason)+'</small>').join('')+
   hits.map(([k,src,n,,allowed])=>{
    const checks=net.checks.filter(r=>r.vugg_id===k&&r.source===src&&allowed.includes(r.locator))
    const matched=checks.filter(r=>r.matching_readings)
    const note=checks.length?'<small>'+count(checks.length,'ingredient comparison')+' · '+matched.length+' with matching labels'+(matched.length?' · '+esc([...new Set(matched.map(r=>r.matching_labels))].join(', '))+' matched, missing '+esc([...new Set(matched.map(r=>r.missing_labels))].join(', ')):'')+'</small>':''
    return '<div><button class="inlineButton" data-net-study="'+esc(src)+'" data-net-id="'+record[0]+'" data-net-host="'+k+'">'+esc(label(k))+' · '+esc(src)+' · '+count(n,'row')+' ↗</button>'+note+'</div>'
   }).join('')+'</div>'
 }
 function evidence(record,o){
  const [i,mine,ids]=record,r=row(i),src=r[4]
  const locator=r[7]||(src==='Case'?cases[r[5]].locator:registry[src].lookup)
  return '<strong>'+esc(r[2])+'</strong><small>'+esc(r[3])+' · '+r[1]+'°, '+r[0]+'°</small>'+
    fieldText(fields(ids,o.a))+(o.b?fieldText(fields(ids,o.b)):'')+
    (src==='MED'&&r[5]==='142692'?'<small class="gold">Combined historical name. The North Pulang section has a separate study record.</small><button class="inlineButton" data-paper="ZKN002">Review ZKN002 ↗</button>':'')+
    '<small>'+esc(locator)+'</small><div class="netActions">'+link(url(r),names[src]+' · '+r[5])+
    (mine?'<button class="inlineButton" data-net-jump="'+esc(r[5])+'">Mine record ↗</button>':'')+'</div>'+
    sequence(i,o).map(e=>'<button class="inlineButton growthJump" data-growth="'+i+'" data-claim="'+esc(e.id)+'">'+esc(shortEdge(e))+' · '+e.kind+' ↗</button>').join('')+studyLinks(record,o)
 }
 function card(record){
  if(mapped.o.cleft)return '<h3>GRIMSEL · QUARTZ</h3>'+evidence(record,mapped.o)+'<button class="inlineButton siteNetwork" id="cleftReturn">Back to Grimsel ↗</button>'
  return '<h3>SHARED RECORD</h3>'+evidence(record,mapped.o)+'<button class="inlineButton siteNetwork" id="netReturn">Back to associations ↗</button>'
 }
 function clear(){
  if(!mapped)return
  for(const [id,on] of Object.entries(mapped.restore))$(id).checked=on
  mapped=null;$('pairLegend').hidden=true
 }
 function summary(){
  if(!mapped)return
  const {o,points}=mapped
  const text=o.cleft?'Grimsel · 3 study sites':label(o.a)+' + '+label(o.b)+' · '+count(points.length,'record')
  $('summary').textContent='▲ '+text
  $('pairLegend').hidden=false
  $('pairLegend').innerHTML='▲ '+esc(text)+' <button class="inlineButton" id="removeNet">Clear</button>'
  $('removeNet').onclick=()=>{clear();filters()}
 }
 function map(o,list,single=false){
  if(!list.length)return
  modal.close();clear()
  const restore=Object.fromEntries(['occ','water','mineOn'].map(id=>[id,$(id).checked]))
  for(const id of Object.keys(restore))$(id).checked=false
  const points=list.map(rec=>make(row(rec[0]),3,rec))
  mapped={o:{...o},restore,points}
  choose(o.a)
  if(small())fold(true)
  if(single||points.length===1){
   stack=points;zoom=Math.max(zoom,5);show(0,true)
  }else{orient(...points[0].row.slice(0,2));zoom=o.area&&o.area!=='outside'?2:1;render()}
 }
 // Degree and overlap use all eligible rows, including singletons, in the same scope.
 function rank(o){
  const totals=new Map(),groups=new Map()
  for(const record of net.records){
   const [i,mine,ids]=record,r=row(i)
   if(o.scope==='mine'&&!mine||o.feed&&o.feed!==r[4]||o.area&&(o.area==='outside'?!outside(r):o.area!==r[3]))continue
   const ok=ids.filter(j=>!o.rule||!net.terms[j][3]).map(j=>net.terms[j][0])
   const hit=ok.includes(o.a)
   for(const k of ok){
    totals.set(k,(totals.get(k)||0)+1)
    if(hit&&k!==o.a){
     if(!groups.has(k))groups.set(k,[])
     groups.get(k).push(record)
    }
   }
  }
  const n=totals.get(o.a)||0
  const links=[...groups].map(([k,records])=>{
   const m=totals.get(k),common=records.length
   const reviewedCount=records.reduce((n,[i])=>n+Number(!!net.growth[i]?.some(e=>matches(e,{a:o.a,b:k}))),0)
   return {k,records,m,common,reviewedCount,overlap:common/(n+m-common)}
  }).sort((a,b)=>(o.order==='growth'?b.reviewedCount-a.reviewedCount:o.order==='overlap'?b.overlap-a.overlap:0)||b.common-a.common||label(a.k).localeCompare(label(b.k)))
  return {n,links}
 }
 function graph(o,links){
  const chosen=links.find(t=>t.k===o.b)
  const shown=links.slice(0,8)
  if(chosen&&!shown.includes(chosen))shown[7]=chosen
  const peak=Math.log1p(Math.max(1,...links.map(t=>t.common)))
  const place=(x,y)=>'left:'+x+'%;top:'+y+'%'
  let paths='',nodes=''
  for(const [j,t] of shown.entries()){
   const a=Math.PI*2*j/shown.length-Math.PI/2
   const x=50+34*Math.cos(a),y=50+39*Math.sin(a),sel=t.k===o.b
   paths+='<line x1="50" y1="50" x2="'+x+'" y2="'+y+'" stroke="'+(sel?'#88efca':'#486983')+'" stroke-width="'+(.38+1.05*Math.log1p(t.common)/peak)+'"/>'
   const badge=t.reviewedCount?' <b class="gold" title="'+count(t.reviewedCount,'reviewed record')+'">◆</b>':''
   nodes+='<button class="netNode" style="'+place(x,y)+'" data-neighbor="'+t.k+'" aria-pressed="'+sel+'">'+esc(label(t.k))+'<span>'+fmt(t.common)+badge+'</span></button>'
  }
  return '<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'+paths+'</svg><div class="netHub" style="'+place(50,50)+'">'+esc(label(o.a))+'</div>'+nodes
 }
 function open(options){
  const o={...options};view=o
  display('Mineral associations','<div id="netView"><div class="netFilters">'+
   [['netA','Focus mineral'],['netArea','Region'],['netSource','Source'],['netScope','Inventory'],['netRule','Name matching'],['netOrder','Rank by']].map(([id,l])=>'<select id="'+id+'" aria-label="'+l+'"></select>').join('')+
   '</div><div class="netLayout"><section><div class="netActions"><span id="netCoverage"></span><button class="inlineButton" id="netReset">Reset filters</button></div>'+
   '<div class="growthStrip"><button class="inlineButton" id="netGrowth">Growth sequences ↗</button><span id="pairGrowth"></span></div>'+
   '<div id="netGraph"></div><small>Line width follows shared record count. <span class="gold">◆</span> marks pairs with local growth evidence in this network. Select a node or any partner below.</small>'+
   '<div class="netActions"><select id="netB" aria-label="Partner mineral"></select><button class="inlineButton" id="netPivot">Swap ↔</button></div>'+
   '<div id="netStats"></div><div id="netHost"></div></section>'+
   '<section id="netReview"><div class="netActions"><strong>Source records</strong><button class="mineAction" id="netMap">Map pair</button></div>'+
   '<input type="search" id="netFind" placeholder="Filter by place, ID or mineral field" aria-label="Filter shared records">'+
   '<label>With study leads for this pair <input type="checkbox" id="netLeads"></label><div class="netActions"><span id="netCount"></span><button class="inlineButton" id="netPrev">← Prev</button><button class="inlineButton" id="netNext">Next →</button></div>'+
   '<div id="netList"></div></section></div>'+
   '<small>Each source record counts once per pair. Sites may repeat across surveys. Shared listings do not establish a growth stage, physical contact or common fluid. The name filter removes group labels and ambiguous native elements. Study leads match a named locality and one host.</small></div>')
  const optionsFor=(id,values,value)=>{
   $(id).replaceChildren()
   for(const [v,t] of values)$(id).add(new Option(t,v))
   $(id).value=value
  }
  optionsFor('netA',ordered.map(k=>[k,label(k)]),o.a)
  optionsFor('netSource',[['','All sources'],...Object.keys(net.stats.membership_records).map(k=>[k,names[k]])],o.feed)
  optionsFor('netArea',[['','Worldwide'],['outside','Outside the US'],...[...new Set(net.records.map(t=>row(t[0])[3]))].sort().map(x=>[x,x])],o.area)
  optionsFor('netScope',[['','All reports'],['mine','Mine records only']],o.scope)
  optionsFor('netRule',[['','All indexed names'],['strict','Exclude broad / element labels']],o.rule)
  optionsFor('netOrder',[['','Most shared records'],['overlap','Highest overlap'],['growth','Reviewed growth first']],o.order)
  let ranking,pair,results=[],page=0
  const size=14
  const pct=x=>(100*x).toLocaleString('en-US',{maximumFractionDigits:2})+'%'
  function list(){
   const from=page*size,to=Math.min(from+size,results.length)
   $('netCount').textContent=to?fmt(from+1)+'–'+fmt(to)+' of '+fmt(results.length):'0 records'
   $('netPrev').disabled=!page;$('netNext').disabled=to===results.length
   $('netMap').disabled=!results.length
   $('netList').innerHTML=results.slice(from,to).map((rec,j)=>'<article><button class="inlineButton netLocate" data-net-locate="'+(j+from)+'">Locate ↗</button>'+evidence(rec,o)+'</article>').join('')||
    '<p>No records here. Try another source, place or name filter.</p>'
   $('netList').scrollTop=0
  }
  function find(){
   page=0;o.q=$('netFind').value;o.leads=$('netLeads').checked
   const q=normalize(o.q.trim()).split(/\s+/).filter(Boolean)
   results=(pair?.records||[]).filter(rec=>{
    if(o.leads&&!studies(rec,o).length)return false
    if(!q.length)return true
    const [i,,ids]=rec,r=row(i)
    const text=normalize([...r.slice(2,6),r[7],...fields(ids,o.a),...fields(ids,o.b)].join(' '))
    return q.every(t=>text.includes(t))
   })
   const local=results.filter(([i])=>sequence(i,o).length)
   $('pairGrowth').innerHTML=local.length?'<button class="inlineButton" id="reviewPair">'+count(local.length,'reviewed site')+' ↗</button>':'No reviewed sequence in results'
   if(local.length)$('reviewPair').onclick=()=>growthView({sites:local.map(r=>r[0]),pair:{...o}})
   list()
  }
  function select(){
   pair=ranking.links.find(t=>t.k===o.b)
   $('netB').value=o.b
   $('netPivot').disabled=!pair
   $('netGraph').innerHTML=pair?graph(o,ranking.links):'<p>No shared records for this mineral within the selected scope.</p>'
   if(pair){
    const labels=new Set(pair.records.map(rec=>row(rec[0])[4]))
    const flags=new Set()
    let leads=0,nonus=0,mines=0
    for(const rec of pair.records){
     const [i,mine,ids]=rec
     if(outside(row(i)))nonus++
     mines+=mine
     if(studies(rec,o).length)leads++
     for(const k of [o.a,o.b]){const caution=fields(ids,k)[3];if(caution)flags.add(label(k)+' · '+caution)}
    }
    $('netStats').innerHTML='<div class="netMetric"><strong>'+fmt(pair.common)+' shared</strong><span>'+pct(pair.overlap)+' overlap</span></div>'+
      '<small>'+fmt(ranking.n)+' '+esc(label(o.a))+' · '+fmt(pair.m)+' '+esc(label(o.b))+' · '+fmt(ranking.n+pair.m-pair.common)+' with either. Overlap = shared ÷ either.</small>'+
      '<small>'+fmt(nonus)+' outside US · '+fmt(mines)+' mine records · '+count(labels.size,'source')+' · '+count(leads,'locality lead')+'</small>'+
      (flags.size?'<small class="gold">'+esc([...flags].join(' / '))+'</small>':'')
   }else $('netStats').textContent=''
   $('netHost').innerHTML=[o.a,o.b].filter(Boolean).map(k=>'<div class="netActions"><button class="inlineButton" data-net-broth="'+k+'">'+esc(label(k))+' inputs ↗</button>'+
       (items[k].trapped.length?'<button class="inlineButton" data-net-host="'+k+'">All host studies ↗</button>':'<small>No linked study</small>')+'</div>').join('')
   find()
  }
  function refresh(){
   ranking=rank(o)
   if(!ranking.links.some(t=>t.k===o.b))o.b=ranking.links[0]?.k||''
   $('netCoverage').textContent=fmt(ranking.n)+' reports · '+count(ranking.links.length,'partner')
   optionsFor('netB',ranking.links.map(t=>[t.k,label(t.k)+' · '+fmt(t.common)+(t.reviewedCount?' ◆':'')]),o.b)
   select()
  }
  $('netGrowth').onclick=()=>growthView({})
  $('netReset').onclick=()=>open(baseline(o.a))
  $('netB').onchange=e=>{o.b=e.target.value;select()}
  $('netGraph').onclick=e=>{const el=e.target.closest('[data-neighbor]');if(el){o.b=el.dataset.neighbor;select()}}
  $('netPivot').onclick=()=>{[o.a,o.b]=[o.b,o.a];$('netA').value=o.a;refresh()}
  $('netFind').value=o.q;$('netLeads').checked=o.leads
  $('netFind').oninput=find;$('netLeads').onchange=find
  $('netNext').onclick=()=>{page++;list()};$('netPrev').onclick=()=>{page--;list()}
  $('netMap').onclick=()=>map(o,results)
  $('netList').onclick=e=>{const el=e.target.closest('[data-net-locate]');if(el)map(o,[results[Number(el.dataset.netLocate)]],true)}
  for(const [id,prop]of Object.entries({netA:'a',netSource:'feed',netArea:'area',netRule:'rule',netOrder:'order',netScope:'scope'})){
   $(id).onchange=e=>{o[prop]=e.target.value;if(prop==='a'||prop==='order')o.b='';refresh()}
  }
  refresh()
 }
 const symbol=e=>e.order==='unordered'?' + ':e.order==='tentative'?' ⇢ ':' → '
 function growthMember(k,t){
  // The atlas species key can represent a broader series in a specific observation.
  return t?.startsWith('Dolomite–ankerite series')?t.split(' · '):[label(k),t]
 }
 const memberName=(k,t)=>growthMember(k,t).filter(Boolean).join(' · ')
 const shortEdge=e=>memberName(e.a,e.early)+symbol(e)+memberName(e.b,e.late)
 function growthView(state){
  const {sites:scope,pair}=state,s=net.stats.growth
  const claims=[...reviewed.keys()].flatMap(i=>net.growth[i].map(e=>({i,e})))
  const all=claims.filter(({i,e})=>(!scope||scope.includes(i))&&(!pair||matches(e,pair)))
  display('Paragenesis · growth sequences','<div id="netView"><div id="growth">'+
   '<div class="netActions"><button class="inlineButton" id="growthBack">← Associations</button><span>'+s.claims+' observations · '+s.sites+' records · '+s.pairs+' pairs</span><button class="inlineButton" id="stepGrowth">Step through growth ↗</button><button class="inlineButton" id="growthAll">Show all sites</button></div>'+
   '<small>Selected studies and BC survey reports only. → earlier to later · ⇢ tentative, typical or overlapping · + no order. Each observation applies to its stated site and generations.</small>'+
   '<div class="growthFilters"><input type="search" id="growthQuery" aria-label="Search observations" placeholder="Mineral, site, stage or sample"><select id="growthKind" aria-label="Evidence type"></select><select id="growthFluid" aria-label="Fluid evidence"><option value="">All observations</option><option value="host">With host readings</option><option value="measured">With numerical chemistry</option><option value="individual">Individual chemistry</option><option value="bulk">Bulk chemistry</option><option value="stage">With named host stages</option><option value="primary">Primary in named stage</option></select></div>'+
   '<div class="growthLayout"><section><div id="growthCount"></div><div id="growthList"></div></section><section id="growthDetail" aria-live="polite"></section></div></div></div>')
  $('growthBack').onclick=()=>open(view||baseline(key))
  $('stepGrowth').onclick=()=>{
   const site=state.id?.split('/')[1]
   reviewBroths.walk(['Savda','Gerstenegg','Koka','Taymet'].includes(site)?site:'Savda',0,()=>growthView(state))
  }
  $('growthAll').onclick=()=>growthView({})
  const query=$('growthQuery'),kind=$('growthKind'),fluid=$('growthFluid'),list=$('growthList'),detail=$('growthDetail')
  kind.add(new Option('All relationships',''))
  for(const k of Object.keys(s.kinds).sort())kind.add(new Option(k,k))
  query.value=state.q||'';kind.value=state.kind||'';fluid.value=state.fluid||''
  let visible=[]
  const indexFor=(e,t)=>studyIndex.get(e.study+'|'+t[1])
  function selected(e){
   return (e.chemistry||[]).filter(t=>{
    const i=indexFor(e,t),[method,level]=catalog.hostInfo[i]
    switch(fluid.value){
     case 'primary':return !!t[3]&&t[2]==='primary'
     case 'stage':return !!t[3]
     case 'individual':if(level!=='individual')return false;break
     case 'bulk':if(!/bulk|pooled/i.test(level+' '+method))return false;break
     case 'measured':break
     default:return true
    }
    return catalog.analytes[i]?.some(c=>c[3]==='reported')
   })
  }
  function selectClaim({i,e}){
   state.id=e.id
   for(const b of list.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.event===e.id))
   const r=row(i),o={...baseline(e.a),b:e.b,feed:r[4],q:r[5]}
   const node=(k,t)=>{
    const [name,stage]=growthMember(k,t)
    return '<div><strong>'+esc(name)+'</strong><small>'+esc(stage||'')+'</small></div>'
   }
   const readings=selected(e)
   const hosts=[...new Set(readings.map(t=>t[0]))]
   detail.innerHTML='<div class="netActions"><strong>'+esc(r[2])+'</strong><button class="inlineButton" id="growthLocate">Locate ↗</button></div>'+
    '<small>'+esc(r[3])+' · '+link(url(r),r[4]==='BC'?r[5]:r[4]+' '+r[5])+'</small>'+
    (r[8]?'<small>'+link(r[8],'Position source')+' · '+esc(r[7])+'</small>':'')+
    '<div class="growthPath">'+node(e.a,e.early)+'<span>'+symbol(e)+'</span>'+node(e.b,e.late)+'</div>'+
    '<strong class="gold">'+esc([e.kind,e.model,e.order==='unordered'?'order unresolved':''].filter(Boolean).join(' · '))+'</strong>'+
    '<p>'+esc(e.context)+'</p>'+link(e.url,(r[4]==='BC'?'MINFILE':e.study)+' · '+e.pin)+
    '<div class="netActions"><button class="inlineButton" id="growthPair">Open pair ↗</button><button class="inlineButton" id="growthSite">All observations here ('+net.growth[i].length+')</button></div>'+
    '<div class="growthChem"><strong>Fluid evidence</strong><small>'+esc(hosts.length||e.study==='Sims-Erebus'?e.limit:'No host reading linked to this observation. Fluid composition and trapping time remain unverified.')+'</small>'+
    (e.study==='min14020176'?'<button class="inlineButton" id="allPulang">All 8 summaries · 65 analyses ↗</button>':'')+
    hosts.map(k=>{
     const rows=readings.filter(t=>t[0]===k)
     const methods=[...new Set(rows.map(t=>catalog.hostInfo[indexFor(e,t)][0]))]
     const checks=net.checks.filter(t=>t.source===e.study&&t.vugg_id===k&&rows.some(x=>x[1]===t.locator))
     const missing=[...new Set(checks.map(t=>t.missing_labels).filter(Boolean))]
     return '<button class="inlineButton" data-stage="'+k+'">'+esc(label(k))+' · '+esc(rows[0][3]||(e.study==='min14020176'?e.early+' · order unknown':'unresolved stage'))+' · '+count(rows.length,'row')+' ↗</button>'+
       '<small>'+esc(methods.join(' / '))+'</small>'+
       '<small>'+esc([...new Set(rows.map(t=>t[2]))].join(' / '))+' · '+esc(rows[0][1]+(rows.length>1?' … '+rows.at(-1)[1]:''))+'</small>'+
       (checks.length?'<small>'+count(checks.length,'ingredient check')+' · '+checks.filter(t=>t.matching_readings).length+' with matching labels'+(missing.length?' · missing '+esc(missing.join(' / ')):'')+'</small>':'<small>No eligible ingredient comparison for these rows.</small>')
    }).join('')+'<small>Model ingredients span all localities. A matching label alone cannot identify a precursor fluid.</small>'+
    '<div class="netActions">'+[e.a,e.b].map(k=>'<button class="inlineButton" data-inputs="'+k+'">'+esc(label(k))+' inputs ↗</button>').join('')+'</div></div>'+
    '<small>Audit ID · '+esc(e.id)+' · Vugg-paragenesis.csv</small>'
   $('growthLocate').onclick=()=>map(o,[reviewed.get(i)],true)
   $('growthPair').onclick=()=>open(o)
   $('growthSite').onclick=()=>growthView({sites:[i],id:e.id})
   for(const b of detail.querySelectorAll('[data-stage],[data-inputs],#allPulang'))b.onclick=()=>{
    if(b.id==='allPulang')openStudies('quartz','min14020176')
    else if(b.dataset.stage){
     const k=b.dataset.stage
     openStudies(k,e.study,new Set(readings.filter(t=>t[0]===k).map(t=>t[1])))
    }else{
     showInputs(b.dataset.inputs)
    }
    const back=$('modalBody').querySelector('.netBack')||document.createElement('button')
    back.className='inlineButton netBack';back.textContent='← Growth sequences'
    back.onclick=()=>growthView(state);$('modalBody').prepend(back)
   }
  }
  function render(){
   state.q=query.value;state.kind=kind.value;state.fluid=fluid.value
   const tokens=normalize(query.value).trim().split(/\s+/)
   visible=all.filter(({i,e})=>{
    if(kind.value&&kind.value!==e.kind)return false
    const linked=selected(e)
    if(fluid.value&&!linked.length)return false
    const text=normalize([...row(i).slice(2,6),e.id,shortEdge(e),e.early,e.late,e.kind,e.model,e.context,e.study,e.pin,...linked.map(t=>catalog.trapped[indexFor(e,t)][3])].join(' '))
    return tokens.every(t=>text.includes(t))
   })
   $('growthCount').textContent=count(visible.length,'observation')+(scope?' · limited to selection':' · all sites')
   let last=''
   list.innerHTML=visible.map(({i,e})=>{
    const r=row(i),header=last===i?'':'<div>'+esc(r[2].endsWith(r[3])?r[2]:r[2]+' · '+r[3])+'</div>';last=i
    return header+'<button data-event="'+esc(e.id)+'">'+esc(shortEdge(e))+'<small>'+esc([e.kind,e.model,e.chemistry?.length?'Fluid data':''].filter(Boolean).join(' · '))+'</small></button>'
   }).join('')
   if(!visible.length){detail.innerHTML='<p>No reviewed observations match. Try another mineral or show all sites.</p>';return}
   selectClaim(visible.find(t=>t.e.id===state.id)||visible[0])
   const b=list.querySelector('[aria-pressed=true]')
   list.scrollTop=b.offsetTop-list.clientHeight/3
  }
  list.onclick=ev=>{const b=ev.target.closest('button');if(b)selectClaim(visible.find(t=>t.e.id===b.dataset.event))}
  query.oninput=kind.onchange=fluid.onchange=render
  render()
 }
 function backButton(){
  if(!view)return
  const b=document.createElement('button');b.className='inlineButton netBack';b.textContent='← Back to associations'
  b.onclick=()=>open(view);$('modalBody').prepend(b)
 }
 document.addEventListener('click',async e=>{
  const d=e.target.closest('button')?.dataset
  if(!d)return
  if(d.paper){
   await load()
   const i=[...reviewed.keys()].find(j=>row(j)[4]==='Paper'&&row(j)[5]===d.paper)
   view={...baseline(net.growth[i][0].a),b:net.growth[i][0].b,feed:'Paper',q:d.paper}
   growthView({sites:[i]})
  }else if(d.growth){
   const site=Number(d.growth)
   if(!view)view=baseline(key)
   growthView({sites:[site],id:d.claim})
  }else if(d.netMine){
   const rec=byMine.get(d.netMine),r=row(rec[0]),keys=rec[2].map(j=>net.terms[j][0])
   const a=keys.includes(key)?key:keys[0]
   open({...baseline(a),b:keys.find(k=>k!==a),q:r[5],feed:r[4],scope:'mine'})
  }else if(d.netHost){
   const lead=d.netStudy&&net.leads[d.netId].find(t=>t[0]===d.netHost&&t[1]===d.netStudy)
   openStudies(d.netHost,d.netStudy||'',lead?new Set(lead[4]):null)
   backButton()
  }else if(d.netBroth){
   showInputs(d.netBroth)
   backButton()
  }else if(d.netJump)mineLayer.jump(d.netJump)
  else if(e.target.id==='cleftReturn')mapped.o.cleft()
  else if(e.target.id==='netReturn')open(mapped.o)
 })
 function showInputs(k){
   const item=items[k],checks=net.checks.filter(r=>r.vugg_id===k)
   display(label(k)+' · precursor evidence','<p>'+esc(item.formula)+' · '+esc(item.parent?'Transformation from '+label(item.parent):'Ingredient fields · '+item.need.join(', '))+'</p>'+
    '<p>These are model inputs. A shared mineral listing cannot verify composition, timing or temperature.</p>'+
    '<h3>HOST CHEMISTRY · ALL LOCALITIES</h3>'+
    (checks.length?'<p>'+count(checks.length,'comparison')+' · '+checks.filter(r=>r.matching_readings).length+' with at least one matching label. These comparisons are independent of the selected mineral pair. Units and fluid generations can differ.</p><details><summary>Check measurements and missing ingredients</summary>'+
      checks.map(r=>'<article class="checkProxy"><strong>'+esc(r.sample)+'</strong> · '+esc(r.region)+' · '+esc(r.method)+'<p>Measured labels · '+esc(r.measured_labels)+'<br>Matching · '+esc(r.matching_readings||'None')+'<br>Missing · '+esc(r.missing_labels||'No missing labels')+'</p><small>'+esc(r.qualifications)+'</small>'+
      link(r.source_url,r.source+' · '+r.locator)+'</article>').join('')+'</details>':'<p>No eligible host measurements for ingredient comparison.</p>')+
    '<h3>SIMULATOR SETTINGS</h3>'+item.scenarios.map(s=>'<details><summary>'+esc(s)+'</summary><p>'+esc(scenarios[s].anchor)+'</p><p>'+esc(Object.entries(scenarios[s].initial.fluid).map(([f,n])=>f+' '+n).join(' · '))+'</p><p>'+esc(scenarios[s].sources.join(' · '))+'</p></details>').join('')+
    (!item.scenarios.length?'<p>No authored target scenario.</p>':'')+link(registry.Vugg.url,'Pinned simulator source'))
 }
 $('associations').onclick=async()=>{
  const el=$('associations');el.disabled=true;el.textContent='Opening network…'
  try{await load();open(mapped?.o||baseline(key))}
  catch(err){display('Network unavailable','<p>'+esc(err.message)+'</p>');console.error(err)}
  finally{el.disabled=false;el.textContent='Mineral associations ↗'}
 }
 async function claims(code,numbers){
  await load()
  const i=[...reviewed.keys()].find(j=>row(j)[4]==='Paper'&&row(j)[5]===code)
  return numbers.map(n=>net.growth[i].find(e=>e.id==='Paper/'+code+'/'+String(n).padStart(2,'0')))
 }
 async function inspectClaim(id){
  await load()
  const i=[...reviewed.keys()].find(i=>net.growth[i].some(e=>e.id===id))
  growthView(id?{sites:[i],id}:{})
 }
 async function clefts(code,restore){
  await load()
  const list=net.records.filter(([i])=>row(i)[4]==='Paper'&&['Gerstenegg','Zingg25','Oberaar25'].includes(row(i)[5]))
  list.sort(([a],[b])=>Number(row(b)[5]===code)-Number(row(a)[5]===code))
  map({...baseline('quartz'),cleft:restore},list)
  stack=list.map(rec=>make(row(rec[0]),3,rec))
  zoom=44
  show(0,true)
 }
 return {clefts,claims,inspectClaim,load,summary,card,mineButton,points:()=>mapped?.points||[],regionalMatches:k=>regionalIndex.get(k)||[],
  change:k=>{if(mapped&&k!==mapped.o.a)clear()}}
})()
