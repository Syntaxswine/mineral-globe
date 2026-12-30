const {sin,cos,hypot,abs,min,max,round}=Math;
const $=id=>root.getElementById(id);
const $$=selector=>Array.from(root.querySelectorAll(selector));
const clamp=(v,l,h)=>max(l,min(h,v));
const press=(button,on)=>button.setAttribute('aria-pressed',String(!!on));
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>n.toLocaleString('en-US'),plural=(n,s)=>s+(n===1?'':'s');
const distance=d=>d<1?round(1000*d)+' m':Number(d.toFixed(1))+' km';
const latlon=(x,y)=>abs(y).toFixed(3)+'° '+(y<0?'S':'N')+'  '+abs(x).toFixed(3)+'° '+(x<0?'W':'E');
const typeName={boundary:'Boundaries',line:'Lines',band:'Bands'};
const icons={
  arrow:'M5 11h12M12 6l5 5-5 5',info:'M11 3a8 8 0 1 0 .01 0M11 10v5M11 7v.3',save:'M11 2v11m-4-4 4 4 4-4M4 14v4h14v-4',
  reset:'M4 10a7 7 0 1 1 2 6M4 5v5h5',search:'M15 14l4 5M16 10a6.5 6.5 0 1 0-13 0 6.5 6.5 0 1 0 13 0',
  plus:'M4 11h14M11 4v14',minus:'M4 11h14',filter:'M3 7h4m4 0h8M3 15h9m4 0h3M11 7a2 2 0 1 0-4 0 2 2 0 1 0 4 0M16 15a2 2 0 1 0-4 0 2 2 0 1 0 4 0',
  down:'M5 8l6 6 6-6',locate:'M18 11a7 7 0 1 0-14 0 7 7 0 1 0 14 0M11 1v5m0 10v5M1 11h5m10 0h5M11 11h.1',
  globe:'M20 11a9 9 0 1 0-18 0 9 9 0 1 0 18 0M2 11h18M11 2q-8 9 0 18 8-9 0-18',
  zone:'M2 11q-1-5 6-6 12-5 12 5 0 7-7 8-11 4-11-7M6 11c0-3 9-6 10-2 2 6-10 8-10 2',
  label:'M4 3h7l9 9-8 8-9-9V3zM7 7v.5',close:'M5 5l12 12M5 17 17 5',
  rows:'M4 5h.1M4 11h.1M4 17h.1M8 5h11M8 11h11M8 17h11',
  compare:'M3 3v16h16M7 7h10v3H7zM7 13h6v3H7z'
};
for(const el of $$('[data-icon]'))el.innerHTML='<svg aria-hidden="true" width="16" height="16" viewBox="0 0 22 22" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="'+icons[el.dataset.icon]+'"/></svg>';
let meta=null,analysis=null,detail=null,wider=null,opts={...Minerals.settings},tab='boundary',index=0,isWorld=false;
let job,request=0,recordId=null,fromList=false,layerCounts=[],timer,focusKind=null,working=true,lens=null;
const viewer=mapUI();
function message(s){clearTimeout(timer);$('message').hidden=false;$('message').textContent=s;timer=setTimeout(()=>$('message').hidden=true,4800);}
function current(){return analysis?.lists[tab]?.[index];}
function districtLabel(r){return shortName(r.place)||meta.countries[r.country]||'Unassigned area';}
function locationName(r){return [shortName(r.place)?'Near '+shortName(r.place):'',meta.countries[r.country]].filter(Boolean).join(', ');}
function groupB(r){return r.neighbors?'Other nearby mineral lists':idsToName(r.B);}
function idsToName(ids){return ids.map(k=>meta.labels[k]).join(' · ');}
function shortName(s){
  let v=s.split(/[,;(]/)[0].trim().replace(/\s+(mine|prospect|deposit|occurrence|quarry)$/i,'');
  if(!v||/^(unnamed|unknown|unidentified|MRDS |MED |BC-)/i.test(v)||!/[a-z]{2}/i.test(v))return '';
  if(v===v.toUpperCase())v=v.toLowerCase().replace(/\b[a-z]/g,c=>c.toUpperCase());
  return v.length>26?v.slice(0,24)+'…':v;
}
function groupTitle(kind){return ['Other group','Group A','Group B','Both groups','Fewer listed minerals'][kind];}
const symbolHTML=kind=>'<i aria-hidden="true" class="sym s'+kind+'"></i>';
const key=(kind,t)=>'<span class="key">'+(kind==='dash'?'<i class="dash"></i>':symbolHTML(kind))+esc(t)+'</span>';
function setBusy(text){
  working=!!text;
  $('busy').hidden=!text;$('busy').textContent=text||'';
  $('stage').setAttribute('aria-busy',String(working));
  for(const id of ['save','local','world','compare','browse','minerals','missing','align','opStart'])$(id).disabled=working;
  $('local').disabled=working||!current();
  $('radii').disabled=$('project').disabled=working||isWorld||!current()||!detail;
  $('wider').disabled=working||!!(wider&&!wider.matches);
  $('selected').disabled=working||!meta?.keys.includes(host.mineral());
}
function options(el,labels,placeholder,subset=labels.map((_,i)=>i)){
  el.replaceChildren(new Option(placeholder,-1));
  for(const i of subset.slice().sort((a,b)=>labels[a].localeCompare(labels[b])))el.add(new Option(labels[i]||'Unassigned',i));
}
function controls(){
  for(const btn of $$('[data-scope]'))press(btn,btn.dataset.scope===opts.scope);
  for(const id of ['country','source','k','radius','minimum','role','against'])$(id).value=String(opts[id]);
  $('k').disabled=opts.against==='core';
  $('range').value=String(opts.near?.range||0);
  $('nearby').hidden=!opts.near;
  if(opts.near)$('nearby').textContent=(opts.near.example?'Texas example · ':'Centered on ')+latlon(opts.near.lon,opts.near.lat);
  $('broad').checked=!opts.strict;
  const label=idsToName(opts.require);
  $('minerals').querySelector('span').textContent=label||'Any mineral';
  $('minerals').title=label||'Choose minerals the first group must include';
}
function run(){
  if(!meta)return;
  controls();recordId=null;detail=null;analysis=null;index=0;
  wider=null;$('wider').parentElement.hidden=true;
  $('results').innerHTML='';$('summary').textContent='Comparing mineral records…';
  for(const btn of $$('[data-tab]'))btn.querySelector('span').textContent='';
  setBusy('Searching for groups and alignments…');
  job.postMessage({type:'analyze',opts,request:++request});
}
function thumb(r){
  let s='<svg class="thumb" viewBox="-56 -56 112 112" aria-hidden="true"><circle r="49" stroke="#354351" stroke-width="1.6" fill="none"/>';
  for(let j=0;j<r.thumb.length;j+=3){
    const x=r.thumb[j],y=-r.thumb[j+1],kind=r.thumb[j+2];
    s+='<circle cx="'+x+'" cy="'+y+'" r="3.4" fill="'+['','#65eed5','#ffb468','#fff'][kind]+'"/>';
  }
  return s+'</svg>';
}
function renderList(){
  for(const btn of $$('[data-tab]')){
    const t=btn.dataset.tab;press(btn,t===tab);
    const n=analysis.lists[t].length;
    btn.querySelector('span').textContent=n;
    btn.title='Showing up to 75 ranked candidates';
  }
  const ranked=orderByRadius(analysis.lists[tab]);
  $('results').innerHTML=ranked.map(({r,i,more})=>{
    const a=esc(idsToName(r.A)),b=r.type==='boundary'?symbolHTML(2)+esc(groupB(r)):fmt(r.n)+' sites · '+distance(r.span)+' long';
    const matches=more.length?'<span class="wider-match">Also fits at '+more.join(', ')+' km</span>':'';
    return '<button type="button" class="result" data-index="'+i+'" aria-pressed="'+(i===index)+'" title="'+esc(locationName(r)+' · '+latlon(r.lon,r.lat))+'">'+thumb(r)+
      '<span class="data"><b>'+esc(districtLabel(r))+'</b><span class="item">'+symbolHTML(1)+a+'</span><span class="item">'+b+'</span>'+matches+'</span></button>';
  }).join('')||'<p class="no-data">No '+typeName[tab].toLowerCase()+' passed these filters. Try a larger search radius, fewer minerals or All records. You can still explore individual reports on the map.</p>';
  $('results').scrollTop=0;
  $('summary').textContent=fmt(analysis.matched)+' '+plural(analysis.matched,'record')+' · '+fmt(analysis.xy.length/3)+' locations · '+layerCounts.filter(n=>n).length+' of '+meta.labels.length+' layers';
  $('summary').title=fmt(analysis.tested)+' local groups screened · '+fmt(analysis.compared)+' pairs compared. Mineral count reflects available layers before choosing specific minerals.';
}
function select(t,i,scroll=false){
  if(!analysis)return;
  const change=t!==tab;
  tab=t;index=i;recordId=null;detail=null;
  if(change)renderList();
  $$('.result').forEach(el=>press(el,+el.dataset.index===i));
  if(!current())return world();
  if(scroll||isWorld){
    const el=root.querySelector('.result[data-index="'+index+'"]');
    if(el)$('results').scrollTop=el.offsetTop-$$('.result')[0].offsetTop;
  }
  isWorld=false;
  setBusy('Checking source records…');
  job.postMessage({type:'detail',tab,index,request});
}
function mode(){
  press($('world'),isWorld);press($('local'),!isWorld);
  $('radii').hidden=$('compare').hidden=$('browse').hidden=isWorld;
  $('groups').hidden=isWorld;
  $('place').title=$('place').textContent;$('where').title=$('where').textContent;
  focusKind=null;lens=null;$('lens').hidden=true;
  setBusy('');
}
function world(){
  if(!analysis)return;
  isWorld=true;recordId=null;
  const list=analysis.lists[tab],n=analysis.xy.length/3;
  $('place').textContent=(meta.countries[opts.country]||(opts.near?'Near search center':'Worldwide'))+' · '+typeName[tab].toLowerCase();
  $('where').textContent=fmt(n)+' matching locations · '+(opts.require.length?idsToName(opts.require):'All available minerals')+' · '+opts.radius+' km radius';
  $('legend').innerHTML=key(4,'Matching locations')+(list.length?key(1,'Candidates')+key(2,'Selected'):'');
  $('caption').textContent=list.length?'Select a marker to open a district. Zoom in to inspect individual records.':n?'No qualifying pattern here. Zoom in and select a point to inspect its records.':'No matching records. Try clearing the filters.';
  mode();viewer.view(null);
}
function district(d){
  const r=current(),both=d.totals[3],boundary=r.type==='boundary';
  detail=d;isWorld=false;
  $('place').textContent=locationName(r);
  $('where').textContent=meta.sourceNames[r.s]+'  ·  '+latlon(r.lon,r.lat)+'  ·  '+opts.radius+' km radius';
  const segs=viewer.view(d);
  $('legend').innerHTML=key(1,'Group A')+(boundary?key(2,'Group B'):'')+
    (both?key(3,fmt(both)+' both'):'')+(d.totals[0]?key(0,fmt(d.totals[0])+' other'):'')+
    (d.totals[4]?key(4,fmt(d.totals[4])+' with fewer than '+opts.k):'')+
    (!boundary||segs?key('dash',boundary?'Estimated transition':'Fitted axis'):'');
  const card=(kind,n,name,sub)=>'<button class="group '+(kind===1?'':kind===2?'alt':'neutral')+'" data-kind="'+kind+'" aria-pressed="false" title="Highlight these locations"><strong>'+fmt(n)+'</strong><span><span class="minset">'+esc(name)+'</span><small>'+esc(sub)+'</small></span></button>';
  const basic=(group)=>'Group '+group+' · '+(both?'exclusive locations':'locations');
  $('groups').innerHTML=card(1,d.totals[1],idsToName(r.A),basic('A'))+
    (boundary?card(2,d.totals[2],groupB(r),basic('B')):card(0,d.totals[0],'Other nearby locations','At least '+opts.k+' listed '+plural(opts.k,'mineral')));
  $('caption').textContent=boundary?(segs?'Closest A–B pair '+distance(r.nearest)+'. Dashed where both groups have nearby reports.':'Clusters differ, with too little local overlap to draw a transition.') :
    (tab==='line'?'Line':'Band')+' · '+distance(r.span)+' long × '+distance(r.width)+' wide · largest gap '+distance(r.maxGap)+'.';
  if(r.core){
    const survives=r.depth.some(d=>d[3]);
    const enough=r.depth.some(d=>Math.min(d[1],d[2])>=opts.minimum);
    $('caption').textContent='Shared '+idsToName(r.core)+' · '+(survives?'Split persists at equal list length.':enough?'Split weakens at equal list length.':'Too few equal-length lists.')+' See Compare layers.';
  }
  if(d.roleCheck?.fails)$('caption').textContent='Source check · '+d.roleCheck.opposed+' positions list the other mineral in a separate field. Split loses support. See Compare layers.';
  mode();showLens(null);
}

function showLens(id){
  const r=current(),a=detail.totals[1],b=detail.totals[r.type==='boundary'?2:0];
  const candidate=id<0?detail.missing?.rows.find(row=>row.key===id):null;
  lens=id;viewer.ring(id);
  $('lens').hidden=id===null;
  if(id!==null){
    $('lens').textContent=lensLabel(id)+' ×';
    viewer.highlight(null);focusKind=null;
    for(const button of $$('.group'))press(button,false);
  }
  // Lead with a mineral outside the defining groups. This contrast was not
  // part of the candidate score. The user can pick any layer as a replacement.
  let extra=id;
  if(id===null&&b){
    let largest=0;
    for(let i=0;i<meta.labels.length;i++){
      if(r.A.includes(i)||r.B.includes(i))continue;
      const diff=abs(detail.left[i]/a-detail.right[i]/b);
      if(diff>largest){largest=diff;extra=i;}
    }
  }
  const note=(label,n,count)=>label+(r.both?' only':'')+' · '+(extra===null?'locations':mineralName(extra)+' at '+n+' of '+count);
  const [left,right]=$$('.group small');
  left.textContent=note('Group A',candidate?candidate.n[0]:detail.left[extra],candidate?detail.missing.checked[0]:a);
  right.textContent=b?note(r.type==='boundary'?'Group B':'Other',candidate?candidate.n[1]:detail.right[extra],candidate?detail.missing.checked[1]:b):'No other qualifying records';
  right.closest('button').disabled=!b;
}

const dialog=$('dialog');
function openDialog(heading,body){
  $('heading').textContent=heading;
  $('content').innerHTML=body;$('content').scrollTop=0;
  if(!dialog.open)dialog.showModal();
}
function searchBox(hint){
  return '<input type="search" id="query" placeholder="'+esc(hint)+'" aria-label="'+esc(hint)+'" autocomplete="off">';
}
function searchList(hint){return searchBox(hint)+'<div class="scroll" id="choices"></div>';}
function choose(){
  const selected=opts.require.slice(),ids=meta.labels.map((_,i)=>i).sort((a,b)=>meta.labels[a].localeCompare(meta.labels[b]));
  openDialog('Choose minerals',
    '<p>Choose up to '+opts.k+' for group A. One record must list them together. Leave a slot open to discover common partners. Group B is found independently.</p>'+
    '<div id="chosen" class="row"></div>'+searchList('Find a mineral across '+ids.length+' layers')+
    '<p>Counts show eligible records before choosing minerals. To include the widest set, choose All records and enable broad and element labels.</p>'+
    '<div class="row spread"><button id="clear">Clear selection</button><button id="apply" class="primary">Apply filters</button></div>');
  function draw(){
    const q=$('query').value.toLowerCase().trim();
    $('chosen').innerHTML=selected.map(id=>'<button class="choice" data-id="'+id+'">'+esc(meta.labels[id])+' ×</button>').join('');
    $('choices').innerHTML=ids.filter(i=>meta.labels[i].toLowerCase().includes(q)).map(id=>{
      const on=selected.includes(id);
      return '<button class="opt" data-id="'+id+'" aria-pressed="'+on+'" '+(!on&&(selected.length===opts.k||!layerCounts[id])?'disabled':'')+'>'+
        esc(meta.labels[id])+'<span class="last">'+fmt(layerCounts[id])+'</span></button>';
    }).join('')||'<p class="no-data">No matching mineral name.</p>';
  }
  function toggle(e){
    const el=e.target.closest('[data-id]');if(!el||el.disabled)return;
    const id=+el.dataset.id,i=selected.indexOf(id);
    if(i>=0)selected.splice(i,1);else if(selected.length<opts.k)selected.push(id);
    draw();
  }
  $('query').oninput=draw;$('choices').onclick=toggle;$('chosen').onclick=toggle;
  $('clear').onclick=()=>{selected.length=0;$('query').value='';draw();};
  $('apply').onclick=()=>{opts.require=selected;dialog.close();run();};
  draw();$('query').focus();
}
function roleNote(q){
  if(!q)return '';
  const details=q.hits.map(v=>esc(v.code+' · row '+v.row+' · '+v.term)).join('<br>');
  return '<p id="roleCheck"><b>MRDS · other_matl</b> · '+q.opposed+' exclusive positions list the opposite mineral in this additional field. Counting these as shared leaves '+q.a+' A only, '+q.b+' B only and '+q.both+' shared.'+
    (q.fails?' This fails the support or overlap test.':' This checks support only.')+
    ' The map keeps the original roles. Exact single-word matches only.</p>'+
    (details?'<details><summary>Check the source rows</summary><p>'+details+'</p></details>':'');
}
function historical(row){
  if(row.src!=='MRDS')return '';
  const note={'10014906':'Kearns-Keith, below the Hanauer tunnel. Boutwell records pyrite together with chalcopyrite.',
    '10101915':'Daly-Judge, 1,250-foot level west. Boutwell records pyrite within sphalerite.',
    '10073159':'Ontario, 1,500-foot level near shaft 2. Boutwell describes pyrite with quartz and sphalerite.'}[row.code];
  return (row.extra?'<p>Additional material · mrds.csv row '+row.extra[0]+' · '+esc(row.extra.slice(1).join(', '))+' (exact keys only, outside grouping)</p>':'')+
    (note?'<p>'+note+' <a href="https://pubs.usgs.gov/pp/0077/report.pdf#page=145" target="_blank" rel="noopener noreferrer">USGS PP 77, p. 107 · 315 MB ↗</a></p>':'');
}
function compare(){
  const r=current(),a=detail.totals[1],b=detail.totals[r.type==='boundary'?2:0],t=r.neighbors?'B':r.B.length?'B only':'Other';
  const more=r.B.length&&detail.totals[0],columns='distribution'+(more?' tri':'');
  const nm=r.type==='boundary'?groupB(r):'Other locations with at least '+opts.k+' listed '+plural(opts.k,'mineral');
  openDialog('Compare '+meta.labels.length+' layers',
    '<p><span class="tagA">A · '+esc(idsToName(r.A))+'</span><br><span class="tagB">'+(r.type==='boundary'?'B · ':'')+esc(nm)+'</span></p>'+
    roleNote(detail.roleCheck)+
    (r.core?'<p id="coreCheck"><b>Shared '+esc(idsToName(r.core))+'</b> · '+r.baseline+' other detailed locations list the pair. '+
      'At equal list lengths, A / B counts are '+r.depth.map(([n,x,y,ok])=>n+' minerals ('+x+' / '+y+', '+(ok?'split persists':Math.min(x,y)<opts.minimum?'too few':'split weakens')+')').join(', ')+
      '. Check both minerals in matched samples on either side. Compare oxidation, vein textures and sampling effort before inferring an event.</p>':'')+
    '<p>Select a mineral to ring its locations on the map. Results show listings on qualifying records, ranked by difference. '+(r.B.length?'Shared locations are excluded. ':'')+
      'A zero means no listing under these filters.'+(b?'':' No comparison locations qualify here.')+'</p>'+
    searchBox('Filter mineral names')+
    '<div class="'+columns+'"><span>Mineral</span><span class="tagA">A only · '+a+'</span><span class="tagB">'+t+' · '+b+'</span>'+(more?'<span>Other · '+more+'</span>':'')+'</div>'+
    '<div class="scroll" id="choices"></div>');
  const ids=meta.labels.map((_,i)=>i),delta=i=>abs(detail.left[i]/a-detail.right[i]/(b||1));
  ids.sort((x,y)=>delta(y)-delta(x)||detail.left[y]+detail.right[y]-detail.left[x]-detail.right[x]||meta.labels[x].localeCompare(meta.labels[y]));
  function bar(n,d,color){
    if(!d)return '<span class="muted">—</span>';
    const pct=100*n/d;
    return '<span>'+n+' <span class="counter">· '+(n&&pct<1?'&lt;1':round(pct))+'%</span>'+
      '<span class="bar"><i style="width:'+pct+'%;background:var(--'+color+')"></i></span></span>';
  }
  function draw(){
    const q=$('query').value.toLowerCase().trim();
    $('choices').innerHTML=ids.filter(i=>meta.labels[i].toLowerCase().includes(q)).map(i=>
      '<button class="'+columns+'" data-layer="'+i+'" aria-pressed="'+(lens===i)+'" '+(!detail.left[i]&&!detail.right[i]&&!detail.other[i]?'disabled':'')+'><span>'+esc(meta.labels[i])+'</span>'+bar(detail.left[i],a,'a')+bar(detail.right[i],b,'b')+(more?bar(detail.other[i],more,'sub'):'')+'</button>'
    ).join('')||'<p class="no-data">No matching mineral name.</p>';
    $('choices').scrollTop=0;
  }
  $('choices').onclick=e=>{
    const el=e.target.closest('[data-layer]');if(!el||el.disabled)return;
    const id=+el.dataset.layer;showLens(lens===id?null:id);dialog.close();
  };
  $('query').oninput=draw;draw();
}
let recordQuery='',recordScroll=0;
function browse(back=false){
  const sites=detail.sites.slice().sort((a,b)=>[3,0,1,2,4][a.kind]-[3,0,1,2,4][b.kind]||a.label.localeCompare(b.label));
  if(!back){recordQuery='';recordScroll=0;}
  openDialog(fmt(sites.length)+' locations in this district',
    '<p>Each row is one coordinate. Open it to check all its eligible records and see the original mineral descriptions.</p>'+searchList('Filter by name or group'));
  $('query').value=recordQuery;
  function draw(){
    recordQuery=$('query').value;
    const q=recordQuery.toLocaleLowerCase().trim();
    $('choices').innerHTML=sites.filter(p=>(p.label+' '+groupTitle(p.kind)).toLowerCase().includes(q)).map(p=>
      '<button class="opt" data-site="'+p.id+'">'+symbolHTML(p.kind)+'<span>'+esc(p.label)+'<br><small class="muted">'+groupTitle(p.kind)+'</small></span><span class="last">'+p.reports+' '+plural(p.reports,'record')+' ›</span></button>'
    ).join('')||'<p class="no-data">No matching locations.</p>';
  }
  $('query').oninput=draw;
  $('choices').onclick=e=>{const el=e.target.closest('[data-site]');if(el){recordScroll=$('choices').scrollTop;inspect(+el.dataset.site,true);}};
  draw();$('choices').scrollTop=recordScroll;
}
function inspect(id,back){
  if(working||!analysis)return;
  recordId=id;fromList=back;
  job.postMessage({type:'records',request,id,local:!isWorld});
}
function records(m){
  if(m.id!==recordId)return;
  const r=isWorld?null:current(),[x,y]=m.coords;
  const parts=m.data.map((row,i)=>{
    const url=host.url(row.siteId);
    const src=esc(meta.sourceNames[meta.sources.indexOf(row.src)]||row.src)+' · '+esc(row.code);
    const ref=/^https?:\/\//i.test(url)?'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+src+' ↗</a>':src;
    const fields=row.fields.map(f=>{
      const role=esc(f.role)+(f.warning?' · '+esc(f.warning):'');
      const tag=!f.included?'muted':r?.A.includes(f.key)?'tagA':r?.B.includes(f.key)?'tagB':'';
      return '<tr><td class="'+tag+'">'+esc(meta.labels[f.key])+(f.included?'':'<br><small>Filtered out</small>')+'</td><td>'+esc(f.term)+'</td><td>'+role+'</td></tr>';
    }).join('');
    return '<div class="record"><b>'+esc(row.title)+'</b><small>'+esc(row.country)+' · '+
      (row.mine?'Mine-linked':'Occurrence')+(row.k?' · '+groupTitle(row.k):'')+'</small>'+ref+
      historical(row)+
      (row.mine?'<button class="visit" data-visit="'+i+'">Open mine on globe ↗</button>':'')+
      '<table><thead><tr><th>Layer</th><th>Source term</th><th>Role</th></tr></thead><tbody>'+fields+'</tbody></table>'+originalFields(row)+'</div>';
  });
  openDialog('Location records',(fromList?'<button id="back" class="small plain">← Back to '+(fromList===true?'locations':'mineral evidence')+'</button>':'')+
    '<p>'+y.toFixed(5)+', '+x.toFixed(5)+' · '+m.data.length+' '+plural(m.data.length,'record')+'</p>'+parts.join('')+
    '<p>Minerals listed in a record may include gangue, alteration minerals and other associated material. The listing alone does not establish production.</p>');
  for(const button of $$('[data-visit]'))button.onclick=()=>{
    const row=m.data[+button.dataset.visit];
    dialog.close();host.mine(row.code);
  };
  if(fromList)$('back').onclick=fromList===true?()=>browse(true):fromList;
}
function method(){
  if(!meta)return;
  const sources=meta.sourceNames.map((s,i)=>'<tr><td>'+esc(s)+'</td><td>'+fmt(meta.counts[i])+'</td><td>'+fmt(meta.mineCounts[i])+'</td></tr>').join('');
  openDialog('Data & method',
    '<h3>What is being compared?</h3><p>This '+esc(meta.edition)+' edition includes '+fmt(meta.all)+' records with mineral lists at '+fmt(meta.positions)+' distinct coordinates. '+fmt(meta.mine)+' records link to the mine layer. Sites without usable mineral listings do not appear. A group requires all its minerals on the same record. A location counts once per group, even with duplicate reports.</p>'+
    '<h3>Finding candidates</h3><p>The scanner moves overlapping circles across each source separately. It tries every eligible layer in sets of one, two or three. Sets found at exactly the same locations share one representative. Only the 24 best supported sets on each side of a search enter the boundary comparison. The list shows up to 75 results of each type after removing similar matches.</p>'+
    '<h3>Boundaries</h3><p>By default two mineral groups can share at most half their minerals. The shared pair test looks for triplets with exactly two minerals in common. It checks equivalent triplets at the same positions. One mineral differs in the listing. Missing observations, host rock or unequal sampling can all produce this pattern. Compare layers repeats the spatial test by longest qualifying list length per exclusive position. A surviving split retains the same general direction within 90°. This check is exploratory and uses the same observations. In Group vs. neighbors, B includes all other locations with at least one list as long as the selected group size. The neighbors can have different mineral lists from one another. Each needs the selected minimum of separate locations after removing overlaps. At least 76% of each group must be on its own side of the midpoint between group centers. The closest pair must be within 40% of the radius. At least two points per side must have a neighbor in the other group within 55% of the radius.</p>'+
    '<p>The colored clouds use the exclusive points. A dashed line follows equal smoothed densities where at least two nearby points from each group support it. A split circle belongs to both groups. Other detailed records have open circles. Small gray dots list too few minerals for this test.</p>'+
    '<h3>Lines and bands</h3><p>A fitted axis runs along the direction of largest spread. Width is the full crosswise range. Lines are at most one eighth as wide as they are long. Bands are wider, up to one third. Long gaps break a candidate. Select a group card to highlight its locations. Its small text shows the largest difference in frequency for a mineral outside the defining sets. Compare layers lets you select a different mineral.</p>'+
    '<h3>Find alignments</h3><p>Search one mineral at a time across all sources separately, including names outside the mapped layers. The worldwide search uses its own radius and filters. The missed-results view replays five searches before applying the former reporting thresholds. Both fit positive positions without requiring a contrast. Overlapping windows, shared reports and broad labels need review.</p>'+
    '<h3>Compare radii</h3><p>Each circle keeps the district center, source, mineral sets and filters fixed. A chart counts locations in 14 strips along the original axis or across the original split. The outer strips cover less ground. Counts measure reports at distinct coordinates and are not adjusted for area. Select a strip to locate it on the map. Hatching shows where the globe distance filter cuts through the circle.</p>'+
    '<p>Wider matches first orders the current results by how many larger circles pass the geometry tests, gain at least one exclusive location per group and stay within 20° of the original direction. A line can widen to a band or a band can narrow to a line. Boundary direction runs from A to B. Circles clipped by the distance filter and splits that lose support in the additional source field check are excluded. The 20° limit is exploratory. Larger circles reuse the original records, so repeated fits are not independent evidence.</p>'+
    '<h3>Interpretation</h3><p>These are visual leads. Record density, survey boundaries, repeated reports and missing mineral lists can produce a pattern. A gap supplies no evidence of absence. Mineral roles do not prove production. District names use a nearby recorded locality. The globe may use generalized background imagery.</p>'+
    missingMethod()+
    '<h3>Globe sources</h3><table><thead><tr><th>Source</th><th>All</th><th>Mine-linked</th></tr></thead><tbody>'+sources+'</tbody></table>'+
    '<p>The globe and this analysis share the same association records. Search distance is measured from the globe center when you set a limit. The Texas shortcut uses a fixed center near the original example. Source links use the internet.</p>'+
    '<p>Source terms and use restrictions are in Guide &amp; sources on the globe.</p>');
}
function refresh(){
  const key=host.mineral(),id=meta?.keys.indexOf(key);
  if(!meta||id<0)return;
  $('selected').textContent='Use '+meta.labels[id];
  $('selected').title='Find patterns that include the globe mineral';
  $('selected').disabled=working;
  $('range').title='Globe center · '+latlon(host.center().lon,host.center().lat);
  viewer.resize();
}
function setup(){
  $('edition').textContent='Experimental · '+meta.edition+' edition';
  refresh();
  $('range').onchange=()=>{
    const range=+$('range').value;
    opts.near=range?{...host.center(),range}:null;
    run();
  };
  $('selected').onclick=()=>{
    const id=meta.keys.indexOf(host.mineral());
    if(id<0)return;
    opts.require=[id];
    isWorld=false;
    run();
  };
  $('project').onclick=()=>{
    if(!working&&detail&&!isWorld)host.project(viewer.overlay());
  };
  options($('country'),meta.countries,'Worldwide');
  options($('source'),meta.sourceNames,'All sources, separately');
  for(const btn of $$('[data-scope]'))btn.onclick=()=>{
    if(opts.scope!==btn.dataset.scope){opts.scope=btn.dataset.scope;run();}
  };
  for(const id of ['country','source','k','minimum','radius','role','against'])$(id).onchange=()=>{
    opts[id]=(id==='role'||id==='against')?$(id).value:+$(id).value;
    if(id==='against'){
      tab='boundary';
      if(opts.against==='core')opts.k=3;
    }
    if(id==='k'&&opts.require.length>opts.k){opts.require=opts.require.slice(0,opts.k);message('Selection reduced to match group size.');}
    run();
  };
  $('broad').onchange=()=>{opts.strict=!$('broad').checked;run();};
  for(const btn of $$('[data-tab]'))btn.onclick=()=>{
    if(!analysis)return;
    if(isWorld){tab=btn.dataset.tab;index=0;renderList();world();}
    else select(btn.dataset.tab,0);
  };
  $('results').onclick=e=>{
    const el=e.target.closest('[data-index]');if(!el)return;
    select(tab,+el.dataset.index);
    if(innerWidth<=900)root.querySelector('article').scrollIntoView({block:'start'});
  };
  $('groups').onclick=e=>{
    const el=e.target.closest('[data-kind]');if(!el||working)return;
    focusKind=focusKind===+el.dataset.kind?null:+el.dataset.kind;
    for(const card of $$('.group'))press(card,+card.dataset.kind===focusKind);
    viewer.highlight(focusKind);
  };
  $('local').onclick=()=>select(tab,index,true);
  setupRadii();
  $('world').onclick=world;
  $('reset').onclick=()=>{opts={...Minerals.settings};tab='boundary';isWorld=false;$('more').open=false;run();};
  $('texas').onclick=()=>{
    const country=meta.countries.indexOf('United States'),id=meta.keys.indexOf('malachite'),source=meta.sources.indexOf('MRDS');
    if(min(country,id,source)<0)return message('The Texas example is unavailable in this edition.');
    opts={...Minerals.settings,k:1,near:{lon:-100.135,lat:33.708,range:125,example:true},country,source,require:[id],radius:75};
    tab='line';isWorld=false;$('more').open=false;run();
  };
  $('lens').onclick=()=>showLens(null);
  $('save').onclick=viewer.save;
  $('missing').onclick=()=>missingList(isWorld);
  $('align').onclick=()=>alignBrowser();
  $('opStart').onclick=()=>overprint('L06');
  $('method').onclick=method;$('browse').onclick=()=>browse();$('minerals').onclick=choose;$('compare').onclick=compare;
  $('close').onclick=()=>dialog.close();
  dialog.onclick=e=>{if(e.target===dialog){
    const b=dialog.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close();
  }};
  if(landing==='Butte'||landing==='Salau'||opCases.some(c=>c.tag===landing)){
    const first=landing;landing=null;run();overprint(first);
  }else if(['alignments','missed','equal','blacksburg','unseen','smart','shortlist'].includes(landing)){
    const route=landing;landing=null;run();alignBrowser(route);
  }else if(landing&&landing!=='compare'&&!meta.originalError)caseStudies(landing);
  else run();
}
function loaded(m){
  if(['align','aligned'].includes(m.action||m.type)){finishAlignment(m);return;}
  if(m.type==='visual'||m.action==='visual'){finishVisual(m);return;}
  if(m.request!=null&&m.request!==request)return;
  if(m.type==='ready'){meta=m.meta;setup();}
  if(m.type==='survey'||m.action==='survey'){finishSurvey(m);return;}
  if(m.type==='ladder'||m.action==='ladder'){finishLadder(m);return;}
  if(m.type==='missing'||m.action==='missing'){
    analysis.missing=m;
    if(dialog.open&&$('missingPending'))missingList(true);
    return;
  }
  if(m.type==='wider'||m.action==='wider'){
    if(wider?.tab!==m.tab||m.tab!==tab)return;
    if(m.type==='error'){wider=null;message('Could not check wider matches. '+m.message);}
    else wider.matches=m.matches;
    renderList();return;
  }
  if(m.type==='error'&&m.action==='radii'){
    $('scaleContent').textContent='Could not compare radii. '+m.message;
    return;
  }
  if(m.type==='radii'&&m.index===index&&m.tab===tab&&$('scaleDialog').open)renderRadii(m);
  if(m.type==='error')failed(m.message);
  if(m.type==='analysis'){
    analysis=m;layerCounts=m.counts;
    renderList();
    if(selectCase(m.request))return;
    if(isWorld||!current())world();else select(tab,index);
  }
  if(m.type==='detail'&&m.index===index&&m.tab===tab&&!isWorld){
    district(m);finishMissingSelection();finishCase(m.request);
    if(landing==='compare'&&!meta.originalError){landing=null;visualBrowser();}
  }
  if(m.type==='records')records(m);
}
function failed(s){
  $('busy').textContent=s||'The mineral scan could not start. Close and reopen Mineral layers.';$('busy').hidden=false;
  $('summary').textContent='Scan unavailable. Check the atlas network and try again.';
  $('stage').setAttribute('aria-busy','false');
}

let disposed=false;
const earth=new Image();
earth.onload=()=>{if(!disposed)viewer.geo(earth);};
earth.src=host.earth;
$('exit').onclick=host.close;
async function start(){
  setBusy('Reading mineral layers…');
  const payload=await host.data();
  if(disposed)return;
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
  try{job=new Worker(url);}finally{URL.revokeObjectURL(url);}
  job.onmessage=e=>loaded(e.data);
  job.onerror=e=>failed(e.message);
  job.postMessage({type:'init',source:payload});
}
start().catch(e=>{if(!disposed)failed(e.message)});
return {
  refresh,resumeAlignment,
  inspect:id=>inspect(id,false),
  dispose(){
    disposed=true;
    job?.terminate();
    earth.onload=null;viewer.dispose();clearTimeout(timer);
    if($('scaleDialog').open)$('scaleDialog').close();
    if(dialog.open)dialog.close();
  }
};
