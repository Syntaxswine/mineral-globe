// Original-list candidates use a separate namespace. Never offer them as
// atlas filters, or change the memberships that created the selected pattern.
function mineralName(key){return key<0?meta.missingNames[-key-1]:meta.labels[key];}
function lensLabel(key){return mineralName(key)+(key<0?' · source only':'');}
function missingMethod(){
  return '<h3>Missing minerals</h3><p>Search geological notes checks exact candidate names in coordinate-matched USGS MRDS comments. The five-search survey covers the default view, all records with broad names, two-mineral neighbors at 35 km, three-location minimum at 5 km and ore at 35 km. Overlapping comparisons share records. The survey checks only names already proposed by the original-list scan. An excerpt can refer to a different deposit, host or uncertain identification.</p>'+
    '<p>The original-list check covers USGS MRDS ore and gangue, MED leaf locality lists, VMS column 41, both USGS copper mineral lists, Tasmanian gangue and Victorian associated minerals. It matches individual terms to the archived MED mineral table, excluding bare elements and known layer names and aliases. Unrecognised names and records outside the association network are not counted. The additional MRDS material field is shown for reference only.</p>'+
    '<p>Each position counts once, using only the individual records that qualify it for that group. Shared locations and incomplete lists do not vote. For lines and bands the comparison is with other eligible locations in the same circle and source. Differences are absolute percentage point gaps. All results requires the selected minimum on each side and at least two locations on the higher side. Each name shows its largest gap first. Results overlap, so their counts are never summed. A zero means no qualifying listing. Source practices can create a split.</p>';
}
function originalFields(row){
  const data=row.original;
  if(!data?.terms.length)return '';
  return '<div class="original-fields"><b>Names outside the atlas</b>'+
    (data.row?' · source row '+fmt(data.row):'')+data.terms.map(t=>
      '<div'+(t.key===lens?' class="gold"':'')+'>'+esc(t.text)+' · '+esc(t.field)+
      (t.eligible?'':t.field==='Other material'?' · context only':' · filtered out')+'</div>').join('')+'</div>';
}
function sourcePlace(m){
  const b=analysis.lists[m.tab][m.index];
  return districtLabel(b)+' · '+meta.sources[b.s]+' · '+({boundary:'Split',band:'Band',line:'Line'})[m.tab];
}
function sourceCount(n,total,side){
  if(!total)return '<span class="muted">—</span>';
  const pct=100*n/total;
  return '<span><b>'+fmt(n)+'</b> / '+fmt(total)+'<span class="bar"><i style="background:var(--'+side+');width:'+pct+'%"></i></span></span>';
}
function comparisonHeading(b){
  return '<div class="missing-groups"><div class="tagA">A · '+esc(idsToName(b.A))+'</div>'+
    '<div class="tagB">'+(b.type==='boundary'?'B · '+esc(groupB(b)):'Other eligible locations')+'</div></div>';
}
// Retain individual comparisons for review, including the selected filters.
// The CSV deliberately has no grand total across overlapping circles.
function saveMissing(rows){
  const table=[['Mineral','Source','Fields','Pattern','Near','Center latitude','Center longitude','Radius km',
    'Group A','Group B or other','A listed','A checked','B or other listed','B or other checked',
    'A minus B percentage points','Listing records','Distinct source lists','Most frequent list count',
    'Scope','Roles','Strict names','Country filter','Minimum','Distance filter km','Filter latitude','Filter longitude']];
  for(const bucket of rows)for(const row of bucket.matches||[bucket]){
    const b=row.tab?analysis.lists[row.tab][row.index]:current(),totals=row.checked||detail.missing.checked;
    table.push([mineralName(row.key),meta.sources[b.s],row.roles.join(' / '),b.type,b.place,b.lat,b.lon,opts.radius,
      idsToName(b.A),b.type==='boundary'?groupB(b):'Other eligible locations',row.n[0],totals[0],row.n[1],totals[1],
      row.gap===null?'':Number((row.gap*100).toFixed(3)),row.records,row.unique,row.repeat,opts.scope,opts.role,opts.strict,
      meta.countries[opts.country]||'',opts.minimum,opts.near?.range,opts.near?.lat,opts.near?.lon]);
  }
  exportMineralTable(table,'missing-minerals-'+opts.radius+'km.csv');
}
function exportMineralTable(table,filename){
  const cell=v=>{
    let s=String(v??'');
    if(typeof v==='string'&&/^\s*[=+@-]/.test(s))s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  };
  const url=URL.createObjectURL(new Blob(['\ufeff',table.map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download=filename;
  link.click();setTimeout(()=>URL.revokeObjectURL(url),3000);
}
function missingList(all,query='',top=0){
  if(!analysis)return;
  const b=current(),district=detail?.missing;
  const nav='<div class="seg source-tabs"><button id="localMissing" aria-pressed="'+!all+'" '+
    (isWorld||!b?'disabled':'')+'>This district</button><button id="allMissing" aria-pressed="'+all+'">All results</button></div>';
  const open=html=>{
    openDialog('Missing minerals',nav+(meta.originalError?'':'<div class="notes-entry"><button id="findNotes">Search geological notes ›</button>'+
      '<button id="openCases" class="audit-text">Case studies ›</button></div>'+
      '<button id="visualBrowse" class="visual-entry">Compare visual evidence <span>Lines and bands ›</span></button>'+
      '<button id="missingAlign" class="visual-entry">Find alignments <span>Without a contrast ›</span></button>')+html);
    if($('missingAlign'))$('missingAlign').onclick=()=>alignBrowser('missed');
    if($('visualBrowse'))$('visualBrowse').onclick=()=>visualBrowser();
    if($('findNotes'))$('findNotes').onclick=()=>surveyView(true);
    if($('openCases'))$('openCases').onclick=caseStudies;
    $('localMissing').onclick=()=>missingList(false);
    $('allMissing').onclick=()=>missingList(true);
  };
  if(meta.originalError)return open('<p>Original mineral lists could not load. '+esc(meta.originalError)+'</p>');
  if(all&&!analysis.missing){
    open('<p id="missingPending" role="status">Checking original lists across boundaries, lines and bands…</p>');
    job.postMessage({type:'missing',request});return;
  }
  const group=all?analysis.missing:district;
  if(!group)return open('<p>Original mineral lists are unavailable for '+esc(meta.sources[b.s])+'. Try All results for other sources.</p>');
  if(group.type==='error')return open('<p>Scan unavailable. '+esc(group.message)+'</p>');
  const info=all?'<p><b>'+fmt(group.rows.length)+' candidate '+plural(group.rows.length,'mineral')+'</b> · '+group.eligible+' of '+group.total+' results had at least '+opts.minimum+
    ' checked locations per side. Each name shows its strongest contrast. Select it to inspect the matching districts.</p>':
    '<div class="row spread"><h3>'+esc(districtLabel(b))+'</h3><span class="muted">'+esc(meta.sources[b.s])+' · '+opts.radius+' km</span></div>'+
    comparisonHeading(b)+'<p>Checked '+group.checked.map((n,i)=>fmt(n)+' of '+fmt(group.total[i])).join(' and ')+
    ' locations.'+(!group.checked[1]?' No comparison locations to estimate a difference.':'')+' Select a name for the original records and map.</p>';
  const note=all?'Only contrasts with two or more locations on the higher side are shown. Overlapping results are counted separately.':
    'Counts use qualifying source records at distinct locations. A zero means no listing under these filters.';
  open(info+'<div class="source-search">'+searchBox('Filter missing minerals')+
    '<button id="saveMissing" title="Export all matching comparisons as CSV">Save CSV</button></div>'+
    '<div class="miss-columns miss-head"><span>Source name</span><span class="tagA">A</span><span class="tagB">'+
    (all?'B / Other':b.type==='boundary'?'B':'Other')+'</span><span>Gap</span></div>'+
    '<div class="scroll" id="unmappedList"></div><p class="source-foot">'+note+' Gap is in percentage points. See Data &amp; method for coverage.</p>');
  const input=$('query'),list=$('unmappedList');
  let filtered=[];
  $('saveMissing').onclick=()=>saveMissing(filtered);
  function draw(){
    const q=input.value.trim().toLowerCase();
    filtered=group.rows.filter(row=>mineralName(row.key).toLowerCase().includes(q));
    $('saveMissing').disabled=!filtered.length;
    list.innerHTML=filtered.map(row=>{
      const {key,n,gap}=row,totals=all?row.checked:group.checked;
      const caption=all?sourcePlace(row)+(row.matches.length>1?' · +'+(row.matches.length-1)+' more':''):row.roles.join(' · ');
      const pct=gap===null?'—':abs(gap)>0&&abs(gap)<.005?'&lt;1':round(abs(gap)*100);
      return '<button class="miss-columns missing-row" data-missing="'+key+'" aria-pressed="'+(lens===key&&!all)+'"><span><strong>'+
        esc(mineralName(key))+'</strong><small>'+esc(caption)+'</small>'+
        (row.unique===1&&row.records>1?'<small class="template-note">One repeated list</small>':'')+'</span>'+
        sourceCount(n[0],totals[0],'a')+sourceCount(n[1],totals[1],'b')+'<span>'+pct+' ›</span></button>';
    }).join('')||'<p class="no-data">'+(q?'No matching name.':all?'No supported contrasts in this shortlist. Try another radius or source.':'No additional mineral names matched the reference table in these records.')+'</p>';
    list.scrollTop=0;
  }
  input.value=query;input.oninput=draw;draw();list.scrollTop=top;
  list.onclick=e=>{
    const button=e.target.closest('[data-missing]');if(!button)return;
    const key=+button.dataset.missing;
    const matches=all?group.rows.find(row=>row.key===key).matches:null;
    pickEvidence({key,matches,query:input.value,top:list.scrollTop},0);
  };
}
function pickEvidence(state,i){
  const target=state.matches?.[i];
  if(target&&(isWorld||target.tab!==tab||target.index!==index)){
    openDialog('Missing minerals','<p id="loadingEvidence" role="status">Checking '+esc(sourcePlace(target))+'…</p>');
    $('loadingEvidence').onready=()=>showEvidence(state,i);
    select(target.tab,target.index,true);
  }else showEvidence(state,i);
}
function finishMissingSelection(){
  if(dialog.open)$('loadingEvidence')?.onready?.();
}

function showEvidence(state,i,scroll=0){
  const {key,matches}=state,b=current(),name=mineralName(key),group=detail.missing;
  const row=group.rows.find(r=>r.key===key),[a,d]=group.checked;
  const right=b.type==='boundary'?'B':'Other',both=a&&d;
  const count=(label,n,total)=>label+' · '+(total?fmt(n)+' of '+fmt(total)+' ('+round(n/total*100)+'%)':'No comparison');
  const title=esc(districtLabel(b))+' · '+esc(meta.sources[b.s]);
  const places=matches?.length>1?'<label class="source-place">Matching results<select id="sourcePlace">'+
    matches.map((m,j)=>'<option value="'+j+'" '+(j===i?'selected':'')+'>'+esc(sourcePlace(m))+' · '+m.n[0]+'/'+m.checked[0]+' vs '+m.n[1]+'/'+m.checked[1]+'</option>').join('')+'</select></label>':
    '<h3>'+title+'</h3>';
  const tagged=new Set(row.hits.map(h=>h.id));
  const details=row.hits.slice().sort((x,y)=>x.kind-y.kind||x.name.localeCompare(y.name));
  const repeat=row.repeat>1?(row.unique===1?
    'All '+row.records+' listing records repeat the same source list.':
    row.records+' listing records contain '+row.unique+' distinct lists. The most common appears '+row.repeat+' times.'):'';
  const clipped=opts.near&&hypot(...Minerals.projector(b.lon,b.lat)(opts.near.lon,opts.near.lat))+opts.radius>opts.near.range+1e-8;
  openDialog(name+' · source only',
    '<button id="backMissing" class="small plain">← Missing minerals</button>'+places+
    '<div class="source-preview"><canvas id="sourceMap" role="img" aria-label="Gold rings show '+tagged.size+' locations listing '+esc(name)+'"></canvas>'+
    '<div>'+comparisonHeading(b)+
    '<div class="source-votes"><b class="tagA">'+count('A',row.n[0],a)+'</b>'+sourceCount(row.n[0],a,'a')+
    '<b class="tagB">'+count(right,row.n[1],d)+'</b>'+sourceCount(row.n[1],d,'b')+'</div>'+
    '<p>'+(both?Number((100*abs(row.gap)).toFixed(1))+' percentage point gap':'No two-sided comparison')+' · '+esc(row.roles.join(' / '))+'</p>'+
    '<button id="mapMissing" class="primary">Show '+fmt(tagged.size)+' '+plural(tagged.size,'location')+' on map</button></div></div>'+
    '<button id="visualOpen" class="visual-entry">Compare visual evidence <span>Two maps ›</span></button>'+
    '<div class="audit-actions"><button id="openLadder">Evidence ladder <span>›</span></button>'+
    '<button id="openLineage">Source lineage <span>›</span></button></div>'+
    '<div class="audit-actions"><button id="openStability">Spatial stability</button><button id="openDependence">Dependence</button>'+
    '<button id="openNarrative">Geological notes</button></div>'+
    (repeat?'<p class="source-foot template-note">'+esc(repeat)+' Repeated lists can reflect reporting practices.</p>':'')+
    '<p class="source-foot">Gold rings mark source listings. A zero means no qualifying report.'+
      (clipped?' Hatching marks the distance limit.':'')+' These records alone cannot establish a geological cause.</p>'+
    '<h3>Original records · '+new Set(details.map(h=>h.code)).size+'</h3>'+
    '<div class="scroll" id="sourceHits">'+details.map(h=>
      '<button class="opt" data-original="'+h.id+'">'+symbolHTML(h.kind)+'<span>'+esc(h.name||h.code)+
      '<small>'+esc(h.text)+' · '+esc(h.field)+' · '+esc(meta.sources[b.s])+' '+esc(h.code)+
      (h.row?' · row '+fmt(h.row):'')+'</small></span><span class="last">›</span></button>').join('')+'</div>');
  $('backMissing').onclick=()=>missingList(!!matches,state.query,state.top);
  if($('sourcePlace'))$('sourcePlace').onchange=e=>pickEvidence(state,+e.target.value);
  const sites=detail.sites.map(p=>({...p,tagged:tagged.has(p.id)})).sort((x,y)=>+x.tagged-+y.tagged);
  paintRadius($('sourceMap'),{sites,radius:opts.radius,fit:b,clipped},360);
  $('mapMissing').onclick=()=>{showLens(key);dialog.close();};
  const hits=$('sourceHits');hits.scrollTop=scroll;
  function review(lineage){
    const top=hits.scrollTop,offset=$('content').scrollTop;
    openLadder(key,lineage,()=>{
      showEvidence(state,i,top);$('content').scrollTop=offset;
      $(lineage==='visual'?'visualOpen':lineage?'openLineage':'openLadder').focus({preventScroll:true});
    });
  }
  $('openLadder').onclick=()=>review(false);
  $('visualOpen').onclick=()=>review('visual');
  $('openLineage').onclick=()=>review(true);
  $('openStability').onclick=()=>review('stability');
  $('openDependence').onclick=()=>review('dependence');
  $('openNarrative').onclick=()=>review('notes');
  hits.onclick=e=>{
    const hit=e.target.closest('[data-original]');if(!hit)return;
    const top=hits.scrollTop;
    inspect(+hit.dataset.original,()=>showEvidence(state,i,top));
  };
}
