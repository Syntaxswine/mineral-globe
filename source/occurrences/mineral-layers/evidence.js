// The selected result remains unchanged while testing different counting units.
let ladderToken=0;
function openLadder(key,mode,back,selected,visual){
  const token=++ladderToken;
  openDialog('Evidence ladder','<p id="ladderPending" role="status">Checking primary lists and source links…</p>');
  const pending=$('ladderPending');
  pending.token=token;
  pending.finish=m=>{
    if(m.type==='error'){
      openDialog('Evidence ladder','<button id="auditBack">← Back</button><p>'+esc(m.message)+'</p>');
      $('auditBack').onclick=back;return;
    }
    const a=m.result;
    if(visual)a.visual=visual;
    a.records.sort((r,s)=>r.side-s.side||r.name.localeCompare(s.name)||r.code.localeCompare(s.code));
    const start=a.records.find(r=>r.code===selected)||a.records.find(r=>r.mirror)||a.records.find(r=>r.listed)||a.records[0];
    evidenceView(a,back,mode,start?.code);
  };
  job.postMessage({type:'ladder',request,tab,index,key,token});
}
function finishLadder(m){
  const pending=$('ladderPending');
  if(dialog.open&&pending?.token===m.token)pending.finish(m);
}
function evidenceLink(url,label){
  return /^https?:\/\//i.test(url)?'<a target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(label)+' ↗</a>':esc(label);
}
function gapLabel(gap){
  if(gap===null)return 'Not assessable';
  const n=Number(abs(gap).toFixed(1));
  return (gap>0?'+':gap<0?'−':'')+(n===0&&gap!==0?'&lt;0.1':n)+' pp';
}
function ladderStage(number,title,stats,reason,detailHTML='',id=''){
  const local=number===5;
  const cell=i=>{
    const count=stats.total[i],hit=stats.listed?.[i];
    if(local)return '<strong>'+fmt(count)+'</strong> linked';
    if(!count)return '<strong>0</strong> eligible';
    return '<strong>'+fmt(hit)+'</strong> / '+fmt(count)+
      '<span class="bar"><i style="background:currentColor;width:'+(100*hit/count)+'%"></i></span>';
  };
  return '<section class="audit-step" id="stage'+id+'"><div class="audit-grid">'+
    '<div class="audit-label">'+(number?'<span>'+number+'</span>':'')+title+'</div>'+
    '<span class="tagA">'+cell(0)+'</span><span class="tagB">'+cell(1)+'</span>'+
    '<span class="audit-gap'+(stats.gap===null?' na':'')+'">'+gapLabel(stats.gap)+'</span></div>'+
    '<p>'+reason+'</p>'+detailHTML+'</section>';
}
function observationCard(r,inChain=false){
  const o=r.observation;
  return '<div class="observation"><b class="tag'+(r.side?'B':'A')+'">'+esc(r.name)+'</b> · '+esc(o.kind)+
    '<p>'+esc(o.note)+'</p>'+evidenceLink(o.url,o.label)+(inChain?'':' · '+
    '<button class="audit-text" data-chain="'+esc(r.code)+'">Source lineage ›</button>')+'</div>';
}
function auditSummary(a,right){
  const {records,raw,lists,sources,matched,separate,local,skipped}=a;
  const pair=ns=>'A '+fmt(ns[0])+' · '+right+' '+fmt(ns[1]);
  const covered=raw.total.map((n,i)=>n-lists.total[i]-lists.unknown[i]);
  const omitted=[[skipped.shared,'at shared positions'],[skipped.outside,'outside the comparison groups'],
    [skipped.partial,'with incomplete coverage'],[skipped.extra,'that do not qualify on their own']]
    .filter(([n])=>n).map(([n,reason])=>fmt(n)+' '+reason);
  const repeated=records.filter(r=>r.repeats>1);
  const listGroups=new Map();
  for(const r of repeated){
    const key=r.side+'-'+r.family;
    if(!listGroups.has(key))listGroups.set(key,[]);
    listGroups.get(key).push(r);
  }
  const trace=r=>'<button class="audit-text" data-chain="'+esc(r.code)+'">'+esc(r.name||r.code)+'</button>';
  const label=(i,s)=>'<b class="'+(i?'tagB':'tagA')+'">'+(i?right:'A')+'</b> '+s;
  const byCode=new Map(records.map(r=>[r.code,r]));
  function matches(s){
    if(!s.strata.length)return '';
    return '<details><summary>Inspect '+s.strata.length+' shared '+plural(s.strata.length,'combination')+'</summary>'+
      s.strata.map(g=>'<div class="pair-set"><b>'+esc(g.key)+'</b><div>'+
        g.sides.map((side,i)=>'<div>'+label(i,side.map(ids=>ids.map(id=>trace(byCode.get(id))).join(' / ')+
          (byCode.get(ids[0]).listed?' (listed)':' (unlisted)')).join(', '))+'</div>').join('')+'</div></div>').join('')+'</details>';
  }
  function matchingNote(s,strict){
    const control=strict?'grade and separate ore and gangue lengths':separate?'grade and total list length':'total list length only';
    return 'Same '+control+', excluding '+esc(a.mineral)+' from the lengths. '+
      'Lists left out ('+pair(s.excluded)+') lacked a counterpart'+(s.unknown.some(Boolean)?
        ' or usable metadata ('+pair(s.unknown)+')':'')+'. '+
      (!s.strata.length?'No shared combination. This test has no verdict.':
      'Counts include all distinct lists in shared combinations. A retained gap can rest on very few lists.');
  }
  const title=a.isSarah?'<div class="audit-finding"><b>Promising regional mineral contrast</b>'+
    '<span>Observation independence unresolved. Sarah Ellen-specific confirmation still missing.</span></div>':'';
  const repeatedHTML=listGroups.size?'<details><summary>Inspect repeated lists</summary>'+
    [...listGroups.values()].sort((x,y)=>y.length-x.length).map(g=>'<div class="repeat-set">'+
      label(g[0].side,' · '+g.length+' records · '+(g[0].listed?'listed':'unlisted'))+'<br>'+
      g.map(trace).join(' · ')+'</div>').join('')+'</details>':'';
  return title+'<p class="audit-intro">Each step recounts the same eligible records. Fractions show listings. The gap is A minus '+
    right+' in percentage points. Unlisted minerals may still occur.</p>'+
    '<div class="audit-grid audit-head"><span>Counting unit</span><span class="tagA">A</span><span class="tagB">'+right+'</span><span>Gap</span></div>'+
    ladderStage(1,'All records',raw,'Checked positions ('+pair(a.positions.total)+'). '+
      (omitted.length?'Excluded '+omitted.join(', ')+'.':'Every record in the filtered circle qualifies.'),'','Records')+
    ladderStage(2,'Distinct lists',lists,'Equal primary fields counted once per side. Repeat entries grouped ('+pair(covered)+'). '+
      (lists.unknown.some(Boolean)?'Unknown lists left out ('+pair(lists.unknown)+'). ':'')+
      'Identical lists can be genuine. Different lists can share a survey.',repeatedHTML,'Lists')+
    ladderStage(3,'Source-lineage groups',sources,a.source!=='MRDS'?
      'This source has no report index. All records left out ('+pair(raw.total)+').':
      'One group per first reference on each side. Any listing counts. '+
      (sources.mixed.some(Boolean)?'Groups with both listed and unlisted records ('+pair(sources.mixed)+'). ':'')+
      (sources.unknown.some(Boolean)?'Missing first reference left out ('+pair(sources.unknown)+'). ':'')+
      (a.shared.length?'Shared work ('+pair(a.shared[0].count)+') · '+esc(a.shared[0].label)+'. ':'')+
      'Shared sources flag possible dependence.',
      '<button id="lineageStep" class="audit-text">Trace sources and shared reports ›</button>','Sources')+
    ladderStage(4,'Comparable reporting',matched,matchingNote(matched,false),matches(matched),'Matches')+
    (separate?ladderStage(0,'Ore and gangue separately',separate,matchingNote(separate,true),matches(separate),'Strict'):'')+
    ladderStage(5,'Locality-specific observations',local,'Only reviewed records linked to this mineral and locality count. '+
      'Unresolved ('+pair(local.unknown)+'). No comparable tests for absence. A zero here means no linked observation.',
      records.filter(r=>r.observation).map(r=>observationCard(r)).join(''),'Local');
}
function sourceTrail(a,selected,right){
  const r=a.records.find(x=>x.code===selected);
  const options=a.records.map(item=>'<option value="'+esc(item.code)+'" '+(r===item?'selected':'')+'>'+
    (item.side?right:'A')+' · '+esc(item.name||item.code)+' · '+esc(item.code)+(item.listed?' · listed':' · unlisted')+'</option>').join('');
  const node=(label,body,extra='')=>'<div class="chain-node"><small>'+label+'</small><div>'+body+'</div>'+extra+'</div>';
  const work=id=>{
    const name=a.works[id]||'';
    const url=name.startsWith('Wright & Raman (1948)')?'https://pubs.usgs.gov/of/1948/0003/report.pdf':
      name.startsWith('Weed (1911) · Appalachian')?'https://pubs.usgs.gov/bul/0455/report.pdf':
      name.startsWith('Ross (1935) · Ducktown')?'https://pubs.usgs.gov/pp/0179/report.pdf':'';
    return evidenceLink(url,name);
  };
  const refs=[...r.refs].sort((x,y)=>Number(y===r.first)-Number(x===r.first));
  const chain=(r.mirror?node('Catalogue citing MRDS',evidenceLink(r.mirror,'Mindat · Sarah Ellen'),
    '<p>The '+esc(a.mineral)+' entry cites MRDS. This is one documentary chain.</p>'):'')+
    node('Original record',evidenceLink(host.url(r.siteId),a.source+' '+r.code)+' · '+esc(r.name),
      '<p>'+esc(a.mineral)+(r.listed?' listed in '+esc(r.fields.join(' and ')):' unlisted under these filters')+
      '. '+(r.author?'Reporter '+esc(r.author)+(r.month?' · '+esc(r.month):'')+'. ':'')+
      (r.grade?'MRDS grade '+esc(r.grade)+'. ':'')+
      (r.sizes?(a.source==='MRDS'?r.sizes[0]+' ore and '+r.sizes[1]+' gangue names':r.sizes[0]+' names')+'. ':'')+
      (r.repeats>1?'This list occurs '+r.repeats+' times on this side.':'')+'</p>'+
      '<button class="audit-text" id="inspectChain">Inspect location records ›</button>')+
    node('Indexed references',refs.length?refs.map(id=>'<div class="source-work">'+
      work(id)+(id===r.first?' · first reference':'')+(a.works[id].startsWith('Wright & Raman (1948)')&&r.mention===1?' · history mention only':'')+'</div>').join(''):
      'No indexed report links for this record.',
      (refs.length?'<p>These works are linked to the record. The source leaves the attribution of individual minerals unresolved.</p>':'')+
      (r.segment?'<p>'+evidenceLink(r.segment,'Sarah Ellen segment · p. 13')+
        ' describes workings and weathered rock. This passage leaves the '+esc(a.mineral)+' identification unresolved.</p>':''));
  const repeated=a.shared.map(item=>'<div class="shared-work"><div>'+work(item.id)+
    (item.history?'<p>'+item.history+' history mentions included.</p>':'')+'</div><span class="tagA">'+item.count[0]+
    '</span><span class="tagB">'+item.count[1]+'</span></div>').join('');
  const reporters=a.reporters.filter(x=>x.count[0]+x.count[1]>1).map(x=>'<div class="shared-work"><span>'+esc(x.label)+
    '</span><span class="tagA">'+x.count[0]+'</span><span class="tagB">'+x.count[1]+'</span></div>').join('');
  const titles=s=>'<div class="shared-work audit-head"><b>'+s+'</b><span class="tagA">A</span><span class="tagB">'+right+'</span></div>';
  const groups=a.sources.groups.flatMap((side,i)=>side.map(x=>'<div class="first-work">'+
    '<span class="'+(i?'tagB':'tagA')+'">'+(i?right:'A')+' · '+x.n+' / '+x.count+
    (x.mixed?' · mixed':'')+'</span><div>'+work(x.first)+'</div></div>')).join('');
  return '<label class="source-place">Trace a record<select id="chainSite">'+options+'</select></label>'+
    '<div id="workChain">'+chain+'</div>'+
    visualReport(VisualEvidence.report(a,r))+
    (r.observation?observationCard(r,true):'<p>No observation in the original-list register for '+esc(a.mineral)+' here.</p>')+
    (r.passages?.length?passageDetails(r,a.mineral):'')+
    '<h3>Across both groups</h3><p>Shared sources flag dependence. Several sites can have separate observations in one report. Counts overlap.</p>'+
    (repeated?titles('Shared works · record counts')+'<div class="chain-scroll">'+repeated+'</div>':
      '<p>No repeated work identified in the available references.</p>')+
    (groups?'<details><summary>First references · listed / checked</summary>'+groups+
      '<p>Counting each first reference and list combination gives '+a.sources.joint[0]+' groups in A and '+
      a.sources.joint[1]+' in '+right+'.</p></details>':'')+
    (reporters?'<details><summary>Shared original reporters</summary>'+titles('Reporter')+reporters+'</details>':'')+
    '<p class="trail-foot">The reference index covers public MRDS records with matching IDs and positions. It uses dated first entries and repeated citations. Short labels can hide differences. Check the original records.</p>';
}
function saveLadder(a,right){
  const b=current();
  const table=[['Mineral','Source','Pattern','Near','Radius km','Longitude','Latitude','Group','Location','Record ID',
    'Site longitude','Site latitude','Listed','Eligible fields','Distinct list ID','Same list on side','Original reporter',
    'Reporter month','First reference','Other indexed works','Catalogue citing this record','Grade','Other names',
    'Comparable list','Other ore','Other gangue','Separate counts comparable','Locality evidence','Reference link',
    'Group A','Comparison group','Scope','Roles','Strict names','Match including first work','Location flag',
    'Location reference','Approximate coordinate flag','PP 445','Analogous to','Comparison source','Note coverage',
    'Reading','Interpretation','Note source','Note excerpts','Trial exclusion','Trial dependency','Consolidate Boric',
    'Trial split match','Trial first work match','Test mention as positive',...passageColumns]];
  const scenario=a.scenario||Sensitivity.fresh(),test=Sensitivity.calculate(EvidenceLadder,a,scenario);
  const trial=new Map(test.after.records.map(r=>[r.code,r]));
  const sites=new Map(detail.sites.map(p=>[p.id,p]));
  for(const r of a.records){
    const site=sites.get(r.id);
    const [lon,lat]=Minerals.inverse(b.lon,b.lat,site.x,site.y);
    table.push([a.mineral,a.source,b.type,b.place,opts.radius,b.lon,b.lat,r.side?right:'A',r.name,r.code,lon,lat,
      r.listed?'Listed':'Unlisted',r.fields.join(' / '),r.family,r.repeats,r.author,r.month,a.works[r.first],
      r.refs.filter(id=>id!==r.first).map(id=>a.works[id]).join(' | '),r.mirror,r.grade,
      r.other?r.other[0]+r.other[1]:'',r.key?r.keyMatch:'Unknown',...(a.separate?
        [r.other?.[0],r.other?.[1],r.strict?r.strictMatch:'Unknown']:['','','']),
      r.observation?.kind||'Unresolved',r.observation?.url,idsToName(b.A),b.type==='boundary'?groupB(b):'Other eligible locations',
      opts.scope,opts.role,opts.strict,r.jointMatch,r.location?.label,r.location?.url,r.approximate,r.paper,
      r.analogy?.label,r.analogy?.url,coverageLabel(r.coverage),r.reading?.kind,r.reading?.label,r.reading?.url,
      r.notes?.map(([kind,line,excerpt])=>kind+' '+line+' · '+excerpt).join(' | '),test.reason(r),
      test.work?(scenario.only?'Only ':'Omit ')+test.work.label:'',scenario.merge,
      trial.get(r.code)?.strictMatch,trial.get(r.code)?.jointMatch,test.applied.has(r.code),...passageValues(r)]);
  }
  exportMineralTable(table,'evidence-'+a.mineral.replace(/[^\p{L}\p{N}]+/gu,'-')+'-'+opts.radius+'km.csv');
}
function evidenceMaps(a,trace){
  const b=current(),clipped=opts.near&&hypot(...Minerals.projector(b.lon,b.lat)(opts.near.lon,opts.near.lat))+opts.radius>opts.near.range+1e-8;
  const most=a.records.reduce((n,r)=>max(n,r.repeats||0),0);
  const works=a.shared[0];
  const choices=[
    ['local','Locality-specific observations',r=>r.observation,'Only observations tied to this locality, mineral and source field. Unmarked locations are unresolved.'],
    ['matched','Comparable lists',r=>r.keyMatch,'All locations behind matched lists, including unlisted records. One list can cover several positions.'],
    ...(a.separate?[['strict','Ore and gangue separately',r=>r.strictMatch,'Sites with matching grade and separate field lengths. No shared lengths means this test is not assessable.']]:[]),
    ...(most>1?[['repeat','Most repeated list',r=>r.repeats===most,'All positions in the most frequent list on a side, including ties ('+most+' entries each). Equal lists do not prove copying.']]:[]),
    ...(works?[['shared','Most shared work',r=>r.refs.includes(works.id),'Records referring to '+works.label+'. A shared source flags possible dependence.']]:[])
  ];
  const choice=$('auditHighlight');
  choice.innerHTML=choices.map(([id,label])=>'<option value="'+id+'">'+label+'</option>').join('');
  const locations=new Map(a.records.map(r=>[r.id,r.side]));
  function paint(canvas,rs,caption,label){
    const ids=new Set(rs.map(r=>r.id));
    const sites=detail.sites.filter(s=>locations.has(s.id)).map(s=>({...s,kind:locations.get(s.id)+1,
      tagged:ids.has(s.id)})).sort((x,y)=>+x.tagged-+y.tagged);
    paintRadius(canvas,{sites,radius:opts.radius,fit:null,clipped},360);
    caption.textContent=label+' · '+fmt(ids.size)+' '+plural(ids.size,'location');
    canvas.setAttribute('aria-label',caption.textContent+' marked with gold rings');
  }
  paint($('allSitesMap'),a.records.filter(r=>r.listed),$('allSitesCount'),'All listings');
  function draw(){
    const [,label,filter,description]=choices[choice.selectedIndex];
    const rs=a.records.filter(filter);
    paint($('reviewMap'),rs,$('reviewCount'),label);
    $('reviewNote').textContent=description+(clipped?' Hatching marks the area outside the distance filter.':'');
    $('mapChain').innerHTML=rs.map(r=>'<button class="audit-text" data-ref="'+esc(r.code)+'">'+
      esc(r.name||r.code)+' · '+(r.listed?'listed':'unlisted')+' ›</button>').join('')||
      '<p>No linked positions under this check. Mineral presence remains unresolved.</p>';
  }
  choice.onchange=draw;
  $('mapChain').onclick=e=>{const el=e.target.closest('[data-ref]');if(el)trace(el.dataset.ref);};
  draw();
}
function evidenceMapPanel(right){
  return '<label class="source-place">Compare the listings with<select id="auditHighlight"></select></label>'+
    '<div class="audit-maps"><div><b id="allSitesCount"></b><canvas id="allSitesMap" role="img"></canvas></div>'+
    '<div><b id="reviewCount"></b><canvas id="reviewMap" role="img"></canvas></div></div>'+
    '<div class="row"><b class="tagA">A</b><b class="tagB">'+right+'</b><span class="template-note">Gold rings mark selected locations</span></div>'+
    '<p id="reviewNote" aria-live="polite"></p><div id="mapChain"></div>';
}
function evidenceView(a,back,mode,selected,top=0){
  const visual=mode==='visual';
  const map=mode==='map',lineage=mode===true;
  const scenario=['stability','dependence','notes'].includes(mode);
  const b=current(),right=b.type==='boundary'?'B':'Other';
  const controls='<div class="audit-nav"><button id="auditBack" class="plain small">← Back</button>'+
    '<button id="auditCSV" class="small">Save records CSV</button></div>';
  const choices=detail.missing.rows.map(r=>'<option value="'+r.key+'" '+
    (a.mineral===mineralName(r.key)?'selected':'')+'>'+esc(mineralName(r.key))+'</option>').join('');
  const render=(chain,code,scroll)=>evidenceView(a,back,chain,code,scroll);
  openDialog(visual?'Compare visual evidence':'Evidence review','<div id="auditView">'+controls+
    '<div class="audit-local"><select aria-label="Candidate mineral" id="auditMineral">'+choices+'</select>'+
    '<span>'+esc(districtLabel(b))+' · '+esc(a.source)+' · '+opts.radius+' km</span></div>'+
    (visual?'<div id="visualCompare"></div>':'<button id="visualTab" class="visual-entry">Compare visual evidence <span>Two maps ›</span></button>')+
    '<div class="seg"><button id="auditSteps" aria-pressed="'+!mode+'">Evidence ladder</button>'+
    '<button id="auditTrail" aria-pressed="'+lineage+'">Source lineage</button>'+
    '<button id="auditMapTab" aria-pressed="'+map+'">Map</button></div>'+
    '<div class="seg audit-tests">'+[['stability','Spatial stability'],['dependence','Dependence'],['notes','Geological notes']].map(
      ([id,label])=>'<button data-test="'+id+'" aria-pressed="'+(mode===id)+'">'+label+'</button>').join('')+'</div>'+
    (visual?'':scenario?'<div id="testPanel"></div>':map?evidenceMapPanel(right):lineage?sourceTrail(a,selected,right):auditSummary(a,right))+
    '<details><summary>Comparison groups and method</summary>'+comparisonHeading(b)+
    '<p>The location map counts each position once. This review starts with its qualifying source records, including co-located entries. '+
    'The list check uses complete original fields in order. First references use the first bibliographic entry as filed, including reviewed spelling variants. '+
    'A group counts if at least one member lists the mineral. Comparable reporting returns to distinct lists. A list with conflicting grades is left out. '+
    'The final step checks a small, manually reviewed set of named records. No rung estimates confidence or geological absence.</p></details></div>');
  $('auditBack').onclick=back;
  $('auditCSV').onclick=()=>saveLadder(a,right);
  if(visual)drawComparison(a,right,code=>render(true,code));
  else $('visualTab').onclick=()=>render('visual',selected);
  $('auditMineral').onchange=e=>openLadder(+e.target.value,mode,back,selected);
  $('auditSteps').onclick=()=>render(false,selected);
  $('auditTrail').onclick=()=>render(true,selected);
  $('auditMapTab').onclick=()=>render('map',selected);
  for(const el of $$('[data-test]'))el.onclick=()=>render(el.dataset.test,selected);
  if(scenario)showTest(a,mode,right,selected,code=>render(true,code));
  if(map)evidenceMaps(a,code=>render(true,code));
  if($('lineageStep'))$('lineageStep').onclick=()=>render(true,selected);
  if($('chainSite'))$('chainSite').onchange=e=>render(true,e.target.value);
  if($('inspectChain'))$('inspectChain').onclick=()=>{
    const offset=$('content').scrollTop;
    inspect(a.records.find(r=>r.code===selected).id,()=>render(true,selected,offset));
  };
  for(const el of $$('[data-chain]'))el.onclick=()=>render(true,el.dataset.chain);
  $('content').scrollTop=top;
}
