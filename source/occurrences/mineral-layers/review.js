// Tests share one reversible scenario per comparison. The other three tabs
// and the parent map always describe the original records.
function coverageLabel(n){
  return n==null?'No linked notes index':n===0?'No comment':
    [n&4?'Geology':'',n&2?'Deposit':'',n&1?'Other fields':''].filter(Boolean).join(' / ');
}
function repeatSummary(groups,n){
  const number=type=>new Set(groups.filter(g=>g.type===type).flatMap(g=>[...g.codes].map(code=>code+'|'+(g.mineral||'')))).size;
  return groups.length?'<p class="repeat-summary">'+number('phrase')+' of '+n+' pairs share nine words around the mineral. '+
    number('line')+' share an entire comment with another record. Counts overlap.</p>':'';
}
function showTest(a,mode,right,selected,trace){
  const state=a.scenario??=Sensitivity.fresh(),choices=Sensitivity.dependencies(a);
  const b=current(),us=a.source==='MRDS',panel=$('testPanel');
  const names=['A',right],label=r=>esc(names[r.side]+' · '+(r.name||r.code)+' · '+r.code);
  const chain=r=>'<button class="audit-text" data-source="'+esc(r.code)+'">'+label(r)+' ›</button>';
  const flagged=a.records.filter(r=>r.location||r.approximate);
  const records=[...a.records].sort((r,s)=>Number(flagged.includes(s))-Number(flagged.includes(r)));
  const notes=a.records.filter(r=>r.notes?.length).sort((r,s)=>Number(s.code===selected)-Number(r.code===selected));
  const groups=Sensitivity.repeats(notes);
  const option=(id,name,chosen)=>'<option value="'+esc(id)+'" '+(chosen?'selected':'')+'>'+esc(name)+'</option>';
  const check=(id,label,value)=>'<label class="test-check"><input type="checkbox" id="'+id+'" '+(value?'checked':'')+'>'+label+'</label>';
  function stats(after,trial,applied){
    const measure=(v,i)=>v.total[i]?v.listed[i]+' / '+v.total[i]:'—';
    const row=(label,v,cls='')=>'<div class="test-stat '+cls+'"><span>'+label+'</span><b class="tagA">'+
      measure(v,0)+'</b><b class="tagB">'+measure(v,1)+'</b><span>'+gapLabel(v.gap)+'</span></div>';
    const panels=us?[['positions','Locations'],['separate','Ore and gangue'],['joint','Also same first work']]:
      [['positions','Locations'],['matched','Comparable lists']];
    return '<div class="test-summary" aria-live="polite"><div class="test-stat test-label"><span>Listings / eligible</span>'+
      '<span>A</span><span>'+right+'</span><span>Gap</span></div>'+panels.map(([k,title])=>
        row(title,a[k],'test-original')+row('After exclusions',after[k])+
        (applied.size&&trial[k]?row('With notes',trial[k],'test-hyp'):'')).join('')+'</div>'+
      '<p>Each matching step counts distinct lists per side. Same first work also requires a shared first citation within the same grade and separate field lengths. A dash means no eligible denominator.</p>';
  }
  function spatial(){
    const positions=new Map();
    for(const r of records){
      if(!positions.has(r.id))positions.set(r.id,[]);
      positions.get(r.id).push(r);
    }
    return '<div class="test-tools">'+
      (flagged.some(r=>r.location?.level===1)?'<button id="dropQuestion">Omit questioned localities</button>':'')+
      (flagged.some(r=>r.location?.level===2)?'<button id="dropAliases">Omit localities and aliases</button>':'')+
      (flagged.some(r=>r.approximate)?'<button id="dropApprox">Omit approximate positions</button>':'')+
      '<button id="keepAll">Restore locations</button></div>'+
      '<p>'+(flagged.length?new Set(flagged.map(r=>r.id)).size+' positions flagged. ':'No indexed flags here. Unmarked locations can still be uncertain. ')+
      (flagged.some(r=>r.location)?evidenceLink('https://pubs.usgs.gov/pp/0625d/report.pdf#page=10','Table key')+
      ' · Question marks qualify a reported location. Locality matches may span several records. ':'')+
      'Omit a whole position to test the fit. The search center, radius and groups stay fixed.</p>'+
      '<div class="audit-maps"><div><b>Original · omissions ringed</b><canvas id="fitBefore" role="img"></canvas><span id="fitLabel"></span></div>'+
      '<div><b>Retained locations</b><canvas id="fitAfter" role="img"></canvas><span id="fitResult"></span></div></div>'+
      '<details '+(flagged.length?'open':'')+'><summary>Choose positions to omit · '+positions.size+'</summary><div class="test-scroll">'+
      [...positions].map(([id,rs])=>'<div class="test-location">'+check('omit'+id,rs.map(label).join('<br>'),state.omit.has(id))+
        rs.map(r=>(r.location?evidenceLink(r.location.url,r.location.label+(r.location.level===2?' · possible alias':' · location questioned')):'')+
        (r.approximate?' MRDS · approximate':'')).join(' ')+'</div>').join('')+'</div></details>';
  }
  function dependence(){
    const links=a.records.filter(r=>r.analogy);
    return '<p>Test a shared report, reporter or repeated list. Each choice rebuilds the comparison from retained records. The original spatial fit is unchanged by a documentation filter.</p>'+
      (choices.length?'<label class="source-place">Documentary group<select id="workFilter">'+option('','All records',!state.dependency)+
        choices.map(d=>option(d.id,d.count+' · '+d.label,d.id===state.dependency)).join('')+'</select></label>'+
        '<div class="seg"><button id="dropWork" aria-pressed="'+!state.only+'">Exclude group</button>'+
        '<button id="onlyWork" aria-pressed="'+state.only+'">Only this group</button></div>':'<p>No shared groups indexed here.</p>')+
      (Sensitivity.canMerge(a)?check('mergeWork','Treat the two spellings of Boric, Díaz & Maksaev (1984) as one first citation',state.merge):'')+
      '<div id="testMembers"></div>'+
      (links.length?'<h3>Descriptions by comparison</h3><p>Fryklund’s Table 23 compares these descriptions to other deposits. '+
        'That affects attribution. Further evidence may exist. '+evidenceLink('https://pubs.usgs.gov/pp/0445/report.pdf#page=28','Carbonate naming')+'</p>'+
        links.map(r=>'<div class="test-location">'+chain(r)+evidenceLink(r.analogy.url,'Compared to '+r.analogy.label)+
        (r.strictMatch?' · original split-field match':'')+'</div>').join(''):'')+
      '<p>Shared text or citations indicate possible dependence. Neither establishes that field observations were duplicated.</p>';
  }
  function narrative(){
    if(!us)return '<p>No linked geological comments for '+esc(a.source)+'. This comparison cannot be assessed from the MRDS notes.</p>';
    const count=f=>a.records.filter(f).length;
    return '<p>Of '+a.records.length+' records, '+count(r=>r.coverage!=null)+' align with the detailed archive, '+
      count(r=>r.coverage)+' have comments and '+count(r=>r.coverage&4)+' have a Geology entry. '+
      'Unlisted mentions of '+esc(a.mineral)+' occur in '+notes.length+' '+plural(notes.length,'record')+'.</p>'+
      '<p>Test a hypothetical listing with the same lists and matching groups. Counting regional or shared text at every site can inflate apparent support. Trials never change the atlas or ladder.</p>'+
      repeatSummary(groups,notes.length)+
      groups.map((g,i)=>'<div class="repeat-group"><b>'+g.codes.size+' records</b> · '+esc(g.kind)+' · '+
        (g.type==='line'?'identical '+fmt(g.length)+'-character comment':'shared words “'+esc(g.phrase)+'”')+
        '<button class="small" id="testGroup'+i+'">Test these mentions</button></div>').join('')+
      (notes.map(r=>'<article class="test-note">'+chain(r)+'<b>'+esc(r.reading.kind)+'</b> · '+esc(r.reading.label)+
        (r.reading.url?' '+evidenceLink(r.reading.url,'Report'):'')+
        (r.passages.length?passageDetails(r,a.mineral):'')+
        r.notes.filter(([kind])=>kind!=='Geology'||!r.passages.length).map(([kind,line,excerpt,other,phrase,exact])=>'<p><strong>'+esc(kind)+' · '+esc(line)+(other?' · also in Other material':'')+
          (groups.some(g=>g.kind===kind&&g.exact===exact&&g.type==='line')?' · repeated comment':
            groups.some(g=>g.kind===kind&&g.phrase===phrase&&g.type==='phrase')?' · shared wording':'')+
          '</strong> '+esc(excerpt)+'</p>').join('')+
        (r.reading.blocked?'<p>Excluded from the positive test for this record.</p>':check('note'+r.code,'Test as a hypothetical listing',state.add.has(r.code)))+
        '<small id="status'+r.code+'"></small></article>').join('')||'<h3>No matching unlisted mention</h3><p>Unreported minerals and alternate names remain unresolved.</p>');
  }
  panel.innerHTML='<div class="test-tools"><strong id="testCount"></strong><button class="plain small" id="resetTest">Reset tests</button></div>'+
    '<div id="testNow" aria-live="polite"></div>'+
    (mode==='stability'?spatial():mode==='dependence'?dependence():narrative())+
    '<div id="testNumbers"></div><p>Tests carry between these three views for this mineral. The ladder, lineage and original map retain the filed records.</p>';
  for(const el of panel.querySelectorAll('[data-source]'))el.onclick=()=>trace(el.dataset.source);
  function update(){
    const {after,reason,trial,applied,work}=Sensitivity.calculate(EvidenceLadder,a,state,choices);
    $('testCount').textContent=state.omit.size+' locations omitted · '+after.records.length+' / '+a.records.length+' records retained · '+applied.size+' notes tested';
    const pair=v=>v.total.map((n,i)=>n?v.listed[i]+'/'+n:'—').join(' vs ');
    const show=(name,v)=>'<span>'+name+'</span><b>'+pair(v)+'</b><span>'+gapLabel(v.gap)+'</span>';
    $('testNow').innerHTML=show(applied.size?'Trial locations':'Locations',trial.positions)+
      (us?show('Same first work',trial.joint):show('Comparable lists',after.matched))+
      '<button id="seeCounts" class="audit-text">Compare with original ↓</button>';
    $('seeCounts').onclick=()=>$('testNumbers').scrollIntoView({block:'nearest'});
    $('testNumbers').innerHTML=(work?'<p>'+(state.only?'Only ':'Excluding ')+esc(work.label)+'</p>':'')+stats(after,trial,applied);
    if(mode==='stability'){
      const original=Sensitivity.refit(Minerals,detail.sites,b,opts,new Set());
      for(const p of original.sites)p.tagged=state.omit.has(p.id);
      original.sites.sort((a,b)=>+a.tagged-+b.tagged);
      const revised=Sensitivity.refit(Minerals,detail.sites,b,opts,state.omit);
      const clipped=opts.near&&hypot(...Minerals.projector(b.lon,b.lat)(opts.near.lon,opts.near.lat))+opts.radius>opts.near.range+1e-8;
      for(const [data,id,caption] of [[original,'fitBefore','fitLabel'],[revised,'fitAfter','fitResult']]){
        paintRadius($(id),{...data,clipped},360);
        const [title,note]=scaleStatus(data,b.type==='boundary');
        const value=title+' · '+(data.fit?.span?data.fit.span.toFixed(2)+' × '+data.fit.width.toFixed(2)+' km':note)+
          (data===revised&&data.fit?' · '+data.angle.toFixed(2)+'° shift':'');
        $(caption).textContent=value;$(id).setAttribute('aria-label',value);
      }
    }else if(mode==='dependence'){
      if($('dropWork')){
        $('dropWork').disabled=$('onlyWork').disabled=!work;
        press($('dropWork'),!state.only);press($('onlyWork'),state.only);
      }
      $('testMembers').innerHTML=work?'<details><summary>'+work.count+' group records before location exclusions</summary>'+
        '<div class="test-scroll">'+a.records.filter(work.test).map(r=>'<div>'+chain(r)+' · '+(reason(r)||'Retained')+'</div>').join('')+'</div></details>':'';
      for(const el of $('testMembers').querySelectorAll('[data-source]'))el.onclick=()=>trace(el.dataset.source);
    }else for(const r of notes){
      const el=$('note'+r.code);
      if(el)el.disabled=!!reason(r);
      $('status'+r.code).textContent=reason(r)||(after.records.find(x=>x.code===r.code)?.jointMatch?'In same-first-work comparison':'Outside same-first-work comparison');
    }
    if(mode==='notes')groups.forEach((g,i)=>{
      const eligible=notes.filter(r=>g.codes.has(r.code)&&!r.reading.blocked&&!reason(r));
      const active=eligible.length&&eligible.every(r=>state.add.has(r.code));
      const btn=$('testGroup'+i);
      btn.disabled=!eligible.length;
      btn.textContent=(active?'Undo trial for ':'Test ')+eligible.length+' eligible mentions';
      btn.onclick=()=>{
        for(const r of eligible){
          set(state.add,r.code,!active);$('note'+r.code).checked=!active;
        }
        update();
      };
    });
  }
  const set=(set,key,value)=>value?set.add(key):set.delete(key);
  function omitIf(test){
    for(const r of flagged)if(test(r))state.omit.add(r.id);
    for(const r of records)$('omit'+r.id).checked=state.omit.has(r.id);
    update();
  }
  if(mode==='stability'){
    for(const r of records)$('omit'+r.id).onchange=e=>{set(state.omit,r.id,e.target.checked);update();};
    if($('dropQuestion'))$('dropQuestion').onclick=()=>omitIf(r=>r.location?.level===1);
    if($('dropAliases'))$('dropAliases').onclick=()=>omitIf(r=>r.location);
    if($('dropApprox'))$('dropApprox').onclick=()=>omitIf(r=>r.approximate);
    $('keepAll').onclick=()=>{state.omit.clear();omitIf(()=>false);};
  }
  if($('workFilter')){
    $('workFilter').onchange=e=>{state.dependency=e.target.value;update();};
    $('dropWork').onclick=()=>{state.only=false;update();};
    $('onlyWork').onclick=()=>{state.only=true;update();};
  }
  if($('mergeWork'))$('mergeWork').onchange=e=>{state.merge=e.target.checked;update();};
  for(const r of notes)if($('note'+r.code))$('note'+r.code).onchange=e=>{set(state.add,r.code,e.target.checked);update();};
  $('resetTest').onclick=()=>{a.scenario=Sensitivity.fresh();showTest(a,mode,right,selected,trace);};
  update();
}

// Survey results point back to an exact search and pattern. Opening a case
// runs that search in the main explorer, without changing the atlas catalogue.
let pendingCase=null,fullSurvey=null;
function caseStudies(landing){
  const examples=[
    ['Cunningham · Alaska','Jamesonite','Omit questioned locations, then test the Wackwitz section description.',
      ['arsenopyrite','native_gold','stibnite'],{scope:'all',strict:false},'stability','10097560'],
    ['Constitution Mine · Idaho','Ankerite','Trace descriptions that compare one mine to another in Table 23.',
      ['siderite','sphalerite'],{against:'neighbors',k:2,radius:35},'dependence','10078398'],
    ['Esperanza · Chile','Gypsum','Combine two spellings of the same regional compilation and compare the lists.',
      ['calcite','malachite'],{against:'neighbors',k:2,radius:35},'dependence'],
    ['Nicolasa · Chile','Gypsum','Review a small comparison dominated by a regional compilation.',
      ['hematite','chrysocolla'],{against:'neighbors',k:2,radius:35},'dependence'],
    ['Kennedy Mine · California','Ankerite','Test the effect of counting a repeated 3,816-character comment.',
      ['quartz','pyrite','arsenopyrite'],{},'notes','10310634','line'],
    ['Hendrickson · Alaska','Ankerite','Check the pit bedrock and test the gap without the Nome district summary.',
      ['pyrite','arsenopyrite','native_gold'],{scope:'all',strict:false},'visual','10308009'],
    ['Jumper & Golden Rule Group · California','Ankerite','Compare the Great App and Norwegian veins with the overlapping Jamestown record.',
      ['quartz','pyrite','native_gold'],{scope:'all',strict:false},'visual','10077899']
  ];
  openDialog('Case studies','<button id="caseBack" class="audit-text">← Missing minerals</button>'+
    '<p>Opening a study sets the search filters and selects its band or line. Test changes stay local to the review.</p>'+
    examples.map(([title,mineral,description],i)=>'<button class="case-row" data-case="'+i+'"><strong>'+esc(title)+
      ' · '+mineral+'</strong><small>'+description+'</small></button>').join(''));
  $('caseBack').onclick=()=>missingList(isWorld);
  for(const button of $$('[data-case]'))button.onclick=()=>{
    const [title,mineral,,keys,settings,mode,code,tab='band']=examples[+button.dataset.case];
    launchCase({tab,place:title.split(' · ')[0],keys,key:-1-meta.missingNames.indexOf(mineral),settings,mode,code,back:caseStudies});
  };
  if(typeof landing==='string'){
    const i=examples.findIndex(example=>example[6]===landing);
    if(i>=0)root.querySelector('[data-case="'+i+'"]').click();
    else run();
  }
}
function launchCase(example){
  openDialog('Evidence review','<p id="casePending" role="status">Opening '+esc(example.place)+'…</p>');
  tab=example.tab;isWorld=false;
  if(example.settings){
    opts={...Minerals.settings,...example.settings};run();
    pendingCase={...example,request};
  }else{
    pendingCase={...example,request};selectCase(request);
  }
}
function caseUnavailable(){
  const back=pendingCase.back;pendingCase=null;
  openDialog('Evidence review','<p>This comparison is unavailable in the current edition.</p><button id="caseBack">Back</button>');
  $('caseBack').onclick=back;
}
function selectCase(id){
  if(pendingCase?.request!==id||!$('casePending')||!dialog.open)return false;
  const c=pendingCase,list=analysis.lists[c.tab];
  const i=c.index??list.findIndex(b=>b.place===c.place&&meta.sources[b.s]==='MRDS'&&
    b.A.length===c.keys.length&&b.A.every(k=>c.keys.includes(meta.keys[k])));
  if(!list[i]||list[i].place!==c.place){caseUnavailable();return false;}
  renderList();select(c.tab,i,true);return true;
}
function finishCase(id){
  if(pendingCase?.request!==id||!$('casePending')||!dialog.open)return;
  const c=pendingCase;
  if(!detail.missing?.rows.some(r=>r.key===c.key)){caseUnavailable();return;}
  pendingCase=null;
  openLadder(c.key,c.mode,c.back,c.code,c.visual);
}

function surveyView(all,view={}){
  const data=all?fullSurvey:analysis.survey;
  if(!data){
    openDialog('Geological notes','<p id="surveyPending" role="status">Checking original comments across '+
      (all?'five searches':'these results')+'…</p>');
    job.postMessage({type:'survey',all,request});return;
  }
  openDialog('Geological notes','<div class="audit-nav"><button id="surveyBack" class="audit-text">← Missing minerals</button>'+
    '<button id="studyLink" class="small">Case studies</button></div>'+
    '<div class="seg"><button id="surveyFull" aria-pressed="'+all+'">Five searches</button>'+
    '<button id="surveyCurrent" aria-pressed="'+!all+'">Current filters</button></div>'+
    '<p id="surveyCoverage"></p><button id="openPassages">Geographic scope &amp; lineage ›</button>'+
    '<div class="source-search"><select id="surveyField" aria-label="Comment fields"><option value="geo">Geology</option>'+
    '<option value="both">Geology + Deposit</option><option value="all">All comments</option></select>'+
    '<button id="saveSurvey">Save CSV</button></div>'+searchBox('Find a mine, mineral, MRDS ID or reading')+
    '<p id="surveyCount" aria-live="polite"></p><div id="surveyRepeats"></div><div class="scroll" id="surveyRows"></div>'+
    '<p class="source-foot">Exact names missing from both ore and gangue. A mention can refer to another locality or to absence. '+
    (all?'Opening a result sets that search’s filters.':'')+'</p>');
  $('surveyBack').onclick=()=>missingList(isWorld);
  $('studyLink').onclick=caseStudies;
  $('surveyFull').onclick=()=>surveyView(true);
  $('surveyCurrent').onclick=()=>surveyView(false);
  const field=$('surveyField'),query=$('query'),list=$('surveyRows');
  field.value=view.field||'geo';query.value=view.query||'';
  $('openPassages').onclick=()=>passageBrowser(data,all,{query:query.value,field:field.value,top:list.scrollTop});
  let rows;
  const keep=([k])=>field.value==='all'||k==='Geology'||field.value==='both'&&k==='Deposit';
  function draw(){
    const q=query.value.toLowerCase().trim();
    const coverage=field.value==='all'?data.covered:field.value==='both'?data.deposit:data.geology;
    $('surveyCoverage').innerHTML='<b>'+fmt(data.total)+' comparisons</b> · '+fmt(coverage)+' with comments in these fields. '+
      fmt(data.total-data.mrds)+' outside MRDS and '+fmt(data.mrds-coverage)+' MRDS comparisons without these notes remain unexamined.';
    rows=data.rows.filter(r=>r.notes.some(keep)&&[r.name,r.code,r.mineral,r.reading.kind].some(s=>s.toLowerCase().includes(q)));
    $('surveyRepeats').innerHTML=repeatSummary(Sensitivity.repeats(rows,keep),rows.length);
    const count=f=>new Set(rows.flatMap(f)).size;
    $('surveyCount').textContent=fmt(rows.length)+' record–mineral pairs · '+count(r=>r.code)+' records · '+
      count(r=>r.mineral)+' minerals · '+count(r=>r.examples.map(e=>e.i))+' comparisons';
    $('saveSurvey').disabled=!rows.length;
    list.innerHTML=rows.map((r,i)=>'<div class="survey-row"><button data-survey="'+i+'"><strong>'+esc(r.mineral)+
      ' · '+esc(r.name||r.code)+'</strong><small>'+esc(r.reading.kind)+' · '+r.code+' · '+r.examples.length+' '+
      plural(r.examples.length,'comparison')+' ›</small></button>'+
      (r.examples.length>1?'<select aria-label="Open comparison for '+esc(r.name)+'">'+r.examples.map((e,j)=>
        '<option value="'+j+'">#'+e.i+' · '+esc(e.place)+' · '+e.tab+'</option>').join('')+'</select>':'')+'</div>').join('')||
      '<p>No matching mentions in this selection.</p>';
    list.scrollTop=0;
  }
  query.oninput=field.onchange=draw;draw();list.scrollTop=view.top||0;
  list.onclick=e=>{
    const btn=e.target.closest('[data-survey]');if(!btn)return;
    const r=rows[+btn.dataset.survey],ex=r.examples[btn.nextElementSibling?.selectedIndex||0];
    const saved={query:query.value,field:field.value,top:list.scrollTop};
    launchCase({...ex,key:r.key,code:r.code,mode:'notes',settings:data.presets[ex.preset],back:()=>surveyView(all,saved)});
  };
  $('saveSurvey').onclick=()=>{
    const groups=Sensitivity.repeats(rows,keep);
    const members=(r,type)=>[...new Set(groups.filter(g=>g.mineral===r.mineral&&g.codes.has(r.code)&&g.type===type)
      .flatMap(g=>[...g.codes]).filter(id=>id!==r.code))].join(' | ');
    exportMineralTable([['MRDS','Locality','Mineral','Reading','Interpretation','Reference','Other material','Note excerpts',
      'Same nine words in selection','Identical comment in selection','Comparisons','Search settings',...passageColumns],
      ...rows.map(r=>[r.code,r.name,r.mineral,r.reading.kind,r.reading.label,r.reading.url,!!r.notes[0][3],
        r.notes.filter(keep).map(([k,n,t])=>k+' '+n+' · '+t).join(' | '),members(r,'phrase'),members(r,'line'),
        r.examples.map(e=>'#'+e.i+' '+e.place+' '+e.tab).join(' | '),
        r.examples.map(e=>JSON.stringify(all?{...Minerals.settings,...data.presets[e.preset]}:opts)).join(' | '),...passageValues(r)])],
      'mineral-notes-'+field.value+'.csv');
  };
}
function finishSurvey(m){
  if(m.type==='error'){
    if(dialog.open&&$('surveyPending'))$('surveyPending').textContent='Notes unavailable. '+m.message;
    return;
  }
  if(m.all)fullSurvey=m;else analysis.survey=m;
  if(dialog.open&&$('surveyPending'))surveyView(m.all);
}
