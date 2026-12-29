// Loaded only inside the explorer. The cross-search replay is lazy and uses
// a separate selection in the worker. No global candidate or trial is changed.
let visualIndex=null,visualBusy=false;
function finishVisual(m){
  visualBusy=false;
  if(m.type!=='error')visualIndex=m;
  if(!dialog.open||!$('visualWaiting'))return;
  if(m.type==='error')$('visualWaiting').textContent='Unable to replay the comparisons. '+m.message;
  else visualBrowser();
}
function visualReport(ref){
  return ref?'<div class="ve-report"><b>'+esc(ref.title)+'</b> '+esc(ref.note)+' '+evidenceLink(ref.url,ref.label)+'</div>':'';
}
function visualCounts(v){
  return v.total.map((n,i)=>n?v.listed[i]+'/'+n:'—').join(' vs ');
}
function visualChoice(id,value,label){
  return '<label>'+label+'<select id="'+id+'">'+Object.entries(VisualEvidence.modes).map(([key,[caption]])=>
    '<option value="'+key+'" '+(key===value?'selected':'')+'>'+caption+'</option>').join('')+'</select></label>';
}
function visualBrowser(state={}){
  const back='<div class="row spread"><button class="plain small" id="visualReturn">← Missing minerals</button><button class="small" id="visualAlign">What did we miss? ›</button></div>';
  const open=html=>{
    openDialog('Compare visual evidence','<div id="visualBrowser">'+back+html+'</div>');
    $('visualAlign').onclick=()=>alignBrowser('missed');
    $('visualReturn').onclick=()=>missingList(isWorld);
  };
  if(!visualIndex){
    open('<p role="status" id="visualWaiting">Replaying five searches and fitting candidate minerals…</p>');
    if(!visualBusy){visualBusy=true;job.postMessage({type:'visual'});}
    return;
  }
  const {rows,presets}=visualIndex,V=VisualEvidence;
  const examples=['Hendrickson','Jumper & Golden Rule Group','Kennedy Mine','Cunningham'].map((name,i)=>
    rows.find(r=>r.source==='MRDS'&&r.place===name&&r.preset===(i===2?0:1)&&
      r.mineral===(i===3?'Jamesonite':'Ankerite')&&r.tab===(i===2?'line':'band'))).filter(Boolean);
  const exampleButton=r=>'<button data-example="'+r.i+'">'+esc(districtLabel(r))+' ›</button>';
  open('<h3>Follow a working</h3><div class="ve-examples">'+examples.map(exampleButton).join('')+'</div>'+
    '<h3>Compare across five searches</h3><p>'+fmt(rows.length)+' overlapping comparisons · '+fmt(rows.filter(r=>r.geo).length)+
    ' with Geology notes. Search names identify windows. Candidate fits use both groups.</p>'+
    '<div class="ve-pair">'+visualChoice('veBefore',state.left||'filed','First view')+
    visualChoice('veAfter',state.right||'traced','Second view')+'</div>'+
    '<div class="ve-find">'+searchBox('Find a window, mineral or #ID')+
    '<select id="veFilter" aria-label="Show comparisons"><option value="changes">Changed counts or fit</option>'+
    '<option value="fit">Line or band changed</option><option value="all">All comparisons</option>'+
    '<option value="none">No Geology coverage</option></select></div>'+
    '<div class="row spread"><span id="veSummary" role="status"></span><button id="veSave" class="small">Save CSV</button></div>'+
    '<div id="veRows" class="scroll"></div><p class="source-foot">Opening a result applies its original search filters. '+
    'A missing comment cannot resolve a listing. Shared prose is a hypothetical test only.</p>');
  const list=$('veRows'),input=$('query'),filter=$('veFilter'),l=$('veBefore'),r=$('veAfter');
  input.value=state.query||'';filter.value=state.filter||'changes';
  let filtered=[],limit=60;
  const stat=v=>V.status[v.state]+' · '+visualCounts(v);
  const saved=()=>({query:input.value,left:l.value,right:r.value,filter:filter.value,top:list.scrollTop,limit});
  function show(i,example=false){
    const row=rows[i-1],view=saved(),keys=example?[...row.chosen]:[view.left,view.right];
    if(example&&row.place==='Cunningham')keys.splice(0,2,'traced','located');
    launchCase({...row,mode:'visual',settings:presets[row.preset],visual:{keys:[...keys],i},back:()=>visualBrowser(view)});
  }
  function paint(){
    list.innerHTML=filtered.slice(0,limit).map(row=>'<button class="ve-result" data-comparison="'+row.i+'"><span><b>#'+row.i+' · '+
      esc(row.place)+'</b><small>'+esc(row.mineral)+' · '+row.radius+' km · '+row.tab+(row.geo?'':' · no Geology notes')+'</small></span>'+
      '<span>'+stat(row.results[l.value])+'</span><span>'+stat(row.results[r.value])+' ›</span></button>').join('')+
      (filtered.length>limit?'<button id="veMore">Show more</button>':filtered.length?'':'<p>No results under these filters. Try All comparisons.</p>');
  }
  function draw(){
    const q=input.value.trim().toLowerCase();
    filtered=rows.filter(row=>{
      const a=row.results[l.value],b=row.results[r.value];
      const type=v=>v.span?'fit '+v.state:'none';
      const fit=type(a)!==type(b);
      const changes=fit||a.total.join()!==b.total.join()||a.listed.join()!==b.listed.join()||a.span!==b.span||a.width!==b.width;
      const match=filter.value==='all'||(filter.value==='none'?!row.geo:filter.value==='fit'?fit:changes);
      return match&&(!q||[row.place,row.mineral,row.source,'#'+row.i].some(t=>t.toLowerCase().includes(q)));
    });
    $('veSummary').textContent=fmt(filtered.length)+' of '+fmt(rows.length)+' comparisons';
    $('veSave').disabled=!filtered.length;limit=60;paint();list.scrollTop=0;
  }
  $('veSave').onclick=()=>{
    const cols=['Comparison','Preset','Window','Latitude','Longitude','Source','Candidate','Mapped type','Radius km','With Geology','Records'];
    const evidence=['View','A positive','A eligible','Other positive','Other eligible','Candidate fit','Span km','Width km'];
    exportMineralTable([[...cols,...evidence.map(s=>'First '+s),...evidence.map(s=>'Second '+s)],...filtered.map(w=>[
      w.i,w.preset+1,w.place,w.lat,w.lon,w.source,w.mineral,w.tab,w.radius,w.geo,w.count,...[l.value,r.value].flatMap(k=>{
        const v=w.results[k];return [V.modes[k][0],v.listed[0],v.total[0],v.listed[1],v.total[1],V.status[v.state],v.span,v.width];
      })])],'visual-comparisons.csv');
  };
  list.onclick=e=>{
    const btn=e.target.closest('[data-comparison]');
    if(btn)show(+btn.dataset.comparison);
    else if(e.target.id==='veMore'){const offset=list.scrollTop;limit+=100;paint();list.scrollTop=offset;}
  };
  for(const b of $$('[data-example]'))b.onclick=()=>show(+b.dataset.example,true);
  input.oninput=filter.onchange=l.onchange=r.onchange=draw;draw();
  if(state.limit>limit){limit=state.limit;paint();}
  list.scrollTop=state.top||0;
}

// Both plots use the same north-up, equal-kilometre projection. When zoomed,
// include every point that votes on either side plus explicitly omitted sites.
function plotEvidence(canvas,model,trial,frame,active,pick){
  const size=360;
  canvas.width=canvas.height=size*2;
  const ctx=canvas.getContext('2d');ctx.scale(2,2);
  const {x,y,span}=frame,k=310/span,X=u=>180+(u-x)*k,Y=v=>180-(v-y)*k;
  const xy=p=>[X(p.x),Y(p.y)];
  function line(p,q,color,width=1){
    ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke();
  }
  function dot(u,v,r,color){ctx.fillStyle=color;ctx.beginPath();ctx.arc(u,v,r,0,Math.PI*2);ctx.fill();}
  ctx.fillStyle='#0b161e';ctx.fillRect(0,0,size,size);
  const step=[.1,.2,.5,1,2,5,10,20,50,100,200,500,1000].find(t=>t>=span/6)||1000;
  for(let j=-4;j<=4;j++){
    const a=X(Math.round(x/step)*step+j*step),b=Y(Math.round(y/step)*step+j*step);
    line([a,0],[a,360],'#20333f');line([0,b],[360,b],'#20333f');
  }
  ctx.strokeStyle='#3b515c';ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(X(0),Y(0),model.o.radius*k,0,2*Math.PI);ctx.stroke();
  const dim=trial.dimensions;
  if(dim){
    const pt=(u,v=0)=>[X(dim.x+u*dim.u-v*dim.v),Y(dim.y+u*dim.v+v*dim.u)];
    if(trial.fit){
      const {lo,hi,left,right}=dim;
      ctx.fillStyle='#22706573';ctx.beginPath();ctx.moveTo(...pt(lo,left));
      for(const p of [pt(lo,right),pt(hi,right),pt(hi,left)])ctx.lineTo(...p);
      ctx.closePath();ctx.fill();line(pt(lo),pt(hi),'#4ddcc4',2);
    }else if(trial.reason==='gap'){
      ctx.setLineDash([6,5]);line(pt(trial.interval[0]),pt(trial.interval[1]),'#ff9977',2.5);ctx.setLineDash([]);
    }
  }
  const marks=[...new Set(model.rows.map(t=>t.r.id))].map(id=>{
    const [u,v]=xy(model.at.get(id));return {u,v,id,n:trial.positions.get(id)?.n??-1};
  }).sort((p,q)=>(p.n<0?5:p.n)-(q.n<0?5:q.n));
  for(const {u,v,n,id} of marks){
    if(n===0)dot(u,v,2.4,'#59717d');
    else if(n<0){
      line([u-5,v-5],[u+5,v+5],'#ff9279',2.8);line([u+5,v-5],[u-5,v+5],'#ff9279',2.8);
    }else{
      dot(u,v,6.5,'#0b161e');
      if(n===1)dot(u,v,4.8,'#edf5ff');
      else{
        ctx.save();ctx.translate(u,v);if(n===4)ctx.rotate(Math.PI/4);
        ctx.fillStyle=n===2?'#ffb468':n===3?'#92b7ff':'#64ead2';
        ctx.fillRect(-4.8,-4.8,9.6,9.6);ctx.restore();
      }
    }
  }
  const selected=marks.find(p=>p.id===active);
  if(selected){ctx.strokeStyle='#ffde76';ctx.lineWidth=2;ctx.beginPath();ctx.arc(selected.u,selected.v,10,0,Math.PI*2);ctx.stroke();}
  ctx.fillStyle='#dbe9ee';ctx.font='600 14px Segoe UI, sans-serif';ctx.fillText('N',333,20);
  line([338,26],[338,44],'#dbe9ee',1.7);line([334,32],[338,26],'#dbe9ee',1.7);line([342,32],[338,26],'#dbe9ee',1.7);
  const bar=step*k;
  line([12,346],[12+bar,346],'#dbe9ee',2);line([12,342],[12,347],'#dbe9ee',2);line([12+bar,342],[12+bar,347],'#dbe9ee',2);
  ctx.fillText(step+' km',18+bar,350);
  canvas.onclick=e=>{
    const box=canvas.getBoundingClientRect();
    const distance=p=>hypot((e.clientX-box.left)*size/box.width-p.u,(e.clientY-box.top)*size/box.height-p.v);
    const nearest=marks.sort((p,q)=>distance(p)-distance(q))[0];
    if(nearest&&distance(nearest)<16)pick(nearest.id);
  };
}

function drawComparison(a,right,trace){
  const V=VisualEvidence,model=V.prepare(a,detail.sites,opts),rows=model.rows;
  const state=a.visual??={keys:V.defaults(rows)};
  const omit=state.omit??=new Set();
  const us=a.source==='MRDS',box=$('visualCompare');
  const coverage=!us?'No comparable geological notes for '+esc(a.source)+'.':!model.geo?
    'No Geology notes in the eligible records.':model.geo+' of '+rows.length+' eligible records have Geology notes.';
  const focus=t=>t.summary?0:t.extra?1:t.exposure?2:t.note?3:t.located||t.analogy?4:t.shared?5:t.source?6:t.linked?7:t.r.listed?8:9;
  const ordered=[...rows].sort((l,r)=>focus(l)-focus(r));
  const names=['A',right],label=t=>names[t.r.side]+' · '+(t.r.name||t.r.code)+' · '+t.r.code;
  let selected=ordered.find(t=>t.r.code===state.code)||ordered[0];
  const header=state.i?'#'+state.i+' · ':'';
  const map=(id)=>'<div class="ve-panel"><div class="ve-title" id="veStatus'+id+'"></div>'+
    '<canvas id="vePlot'+id+'" role="img"></canvas><div class="ve-metrics" id="veMetrics'+id+'"></div></div>';
  const known=ordered.filter(t=>t.source),isOre=opts.role==='ore';
  const sourceRows=known.map(t=>'<article><button class="audit-text" data-point="'+esc(t.r.code)+'">'+esc(t.r.name)+' · '+esc(t.r.code)+' ›</button>'+
    visualReport(t.source)+'</article>').join('');
  box.innerHTML='<p class="ve-context">'+header+'Fit '+esc(a.mineral)+' across both groups. The original '+esc(current().type)+' stays fixed. '+coverage+
    (isOre?' This search is ore only. Prose does not establish an ore listing.':'')+'</p>'+
    '<div class="ve-pair">'+visualChoice('veLeft',state.keys[0],'First view')+visualChoice('veRight',state.keys[1],'Second view')+'</div>'+
    '<div class="ve-pair ve-maps">'+map(0)+map(1)+'</div>'+
    '<div class="ve-legend"><span>● Filed</span><span>◆ Traced</span><span>■ Exposure</span><span>■ Shared</span><span>× Omitted</span><span>· Other</span></div>'+
    '<div id="veNote" aria-live="polite"></div>'+
    '<div class="ve-tools"><button id="veExtent" class="small"></button><button class="small" id="veReset">Reset views</button>'+
    '<button class="small" id="veExport">Save comparison CSV</button></div>'+
    '<div id="veExplanation"></div>'+
    '<div id="veTable"></div><div id="veSensitivity"></div>'+
    '<label class="source-place">Inspect a position or pick a point on either map<select id="vePosition">'+
    ordered.map(t=>'<option value="'+esc(t.r.code)+'">'+esc(label(t))+'</option>').join('')+'</select></label>'+
    '<div id="veRecord"></div><div class="ve-tools"><label class="test-check"><input id="veOmit" type="checkbox"> Omit record from second view</label>'+
    '<button id="veTrace" class="audit-text">Source lineage ›</button></div><div id="veExclusions"></div>'+
    (known.length?'<details id="veSources"><summary>Read the reports · '+known.length+' linked records</summary>'+sourceRows+'</details>':'')+
    '<details><summary>Candidate fit and counting rules</summary>'+comparisonHeading(current())+
    '<p>Both plots use the same scale and orientation. Faint dots are other eligible positions. A point can represent multiple records. The fitted axis uses positive coordinates once each across both groups. A point may lie away from the axis.</p>'+
    '<p>At least '+opts.minimum+' positive positions are needed. Span must reach 45% of the radius. Width cannot exceed one eighth of span for a line or one third for a band. A gap above the smaller of 44% of span and 72% of radius fails. A dashed segment marks a rejected gap.</p>'+
    '<p>The first count is group A, the second is '+right+'. Reporting controls keep filed list identities and recheck common strata after omissions. A missing listing cannot establish absence. Interpret historical names as reported.</p></details>';
  const selectors=[$('veLeft'),$('veRight')],choice=$('vePosition');
  if(known.length){
    $('auditCSV').textContent='Read the reports ↓';
    $('auditCSV').onclick=()=>{const panel=$('veSources');panel.open=true;panel.scrollIntoView({block:'start'});};
  }
  let values,controls;
  const km=x=>x.toFixed(2)+' km';
  const visible=t=>t.source||t.shared||t.exposure||t.note||t.linked||t.summary||t.located||t.analogy;
  function save(){
    const b=current(),fields=['View','Action','Positive positions A','Eligible A','Positive '+right,'Eligible '+right,
      'Fit','Span km','Width km','Maximum gap km','Gap limit km','Split fields','Same first work'];
    const table=[['Window','Latitude','Longitude','Radius km','Mapped type','Minimum','Candidate','Source','Record','Name','Group',
      'Location key','East km','North km','Filed listing','Geology comment','Scope','Lineage','Listed mentions','Linked mentions','Review','Report',
      ...fields.map(f=>'First '+f),...fields.map(f=>'Second '+f)]];
    rows.forEach(({r,source},i)=>{
      const p=model.at.get(r.id);
      table.push([b.place,b.lat,b.lon,opts.radius,b.type,opts.minimum,a.mineral,a.source,r.code,r.name,names[r.side],
        r.id,p.x,p.y,r.listed,us?!!(r.coverage&4):'',r.passages?.map(x=>x.scope).join(' | '),r.passages?.map(x=>x.lineage).join(' | '),
        r.textLinks?.[0],r.textLinks?.[1],source?.note||r.reading?.label,source?.url||r.reading?.url,
        ...values.flatMap((v,j)=>[V.modes[state.keys[j]][0],v.actions[i],v.listed[0],v.total[0],v.listed[1],v.total[1],
          V.status[v.state],v.dimensions?.span,v.dimensions?.width,v.dimensions?.maxGap,v.dimensions?.limit,
          ...[controls[j].separate,controls[j].joint].map(s=>s?visualCounts(s):'')])]);
    });
    exportMineralTable(table,'visual-evidence-'+opts.radius+'km.csv');
  }
  function draw(){
    const focusPoints=[...new Set(rows.filter((t,i)=>t.r.listed||values.some(v=>v.actions[i]!=='Unlisted')||
      t.r.id===selected?.r.id&&state.code).map(t=>model.at.get(t.r.id)))];
    let frame={x:0,y:0,span:opts.radius*2};
    if(focusPoints.length&&!state.full){
      const xs=focusPoints.map(p=>p.x),ys=focusPoints.map(p=>p.y);
      frame={x:(min(...xs)+max(...xs))/2,y:(min(...ys)+max(...ys))/2,
        span:max(1,opts.radius*.08,max(...xs)-min(...xs),max(...ys)-min(...ys))};
    }
    $('veExtent').textContent=state.full?'Fit points':'Full circle';
    for(const [i,v] of values.entries()){
      const c=$('vePlot'+i);
      plotEvidence(c,model,v,frame,state.code?selected?.r.id:null,id=>choose(ordered.find(t=>t.r.id===id)));
      c.setAttribute('aria-label',V.modes[state.keys[i]][0]+' · '+v.n+' positive positions · '+V.status[v.state]+' · '+visualCounts(v));
    }
  }
  function inspectRecord(){
    if(!selected)return;
    const t=selected,r=t.r;
    choice.value=r.code;
    const idx=rows.indexOf(t);
    $('veOmit').checked=omit.has(r.code);
    const note=t.note||t.exposure?r.reading.label:t.shared?'Shared text alone cannot confirm a local observation.':'';
    const reuse=t.linked?'Every indexed Geology mention repeats elsewhere. The origin of the listing is unresolved.':'';
    $('veRecord').innerHTML='<strong>'+esc(values[0].actions[idx])+' → '+esc(values[1].actions[idx])+'</strong>'+
      (t.source?visualReport(t.source):note?'<p>'+esc(note)+(r.reading?.url?' '+evidenceLink(r.reading.url,'Report'):'')+'</p>':'')+
      (t.analogy?'<p>Compared with '+esc(r.analogy.label)+' · '+evidenceLink(r.analogy.url,'Table 23')+'</p>':'')+
      (t.located?'<p>Questioned position. '+(r.location?evidenceLink(r.location.url,r.location.label):'Another record shares this position.')+'</p>':'')+
      (r.textLinks?'<p>'+r.textLinks[1]+' of '+r.textLinks[0]+' Geology mentions share a sentence or comment with another record. '+reuse+'</p>':'')+
      (t.shared||t.exposure||t.note?passageDetails(r,a.mineral):'');
  }
  function choose(t){
    selected=t;state.code=t.r.code;inspectRecord();draw();
  }
  function stability(v,i){
    if(!v.fit)return '';
    const trials=V.omissions(Minerals,v,opts);
    const lost=trials.filter(t=>!['line','band'].includes(t.state));
    const moves=trials.filter(t=>['line','band'].includes(t.state)&&t.state!==v.state);
    const list=[...lost,...moves].map(({id,state})=>{
      const t=ordered.find(t=>t.r.id===id);
      return '<button class="audit-text" data-point="'+esc(t.r.code)+'">'+esc(t.r.name||t.r.code)+' → '+V.status[state]+' ›</button>';
    });
    return '<div class="ve-one"><b>'+(i?'Second':'First')+'</b> · '+(v.n-lost.length)+' of '+v.n+
      ' single-position omissions retain a fit.'+list.join('')+'</div>';
  }
  function update(){
    state.keys=selectors.map(x=>x.value);
    values=state.keys.map((key,i)=>V.evaluate(Minerals,model,key,i?omit:null));
    controls=values.map(v=>V.controls(EvidenceLadder,a,v));
    const changed=[];
    for(const [i,v] of values.entries()){
      const d=v.dimensions;
      $('veStatus'+i).innerHTML='<b>'+V.status[v.state]+'</b><span>'+v.n+' '+plural(v.n,'point')+'</span>';
      $('veMetrics'+i).textContent=v.reason==='few'?'Minimum '+opts.minimum+' points':v.reason==='gap'?
        km(d.maxGap)+' gap · limit '+km(d.limit):v.reason==='wide'?km(d.width)+' wide · limit '+km(d.span/3):
        v.reason==='short'?km(d.span)+' span · minimum '+km(.45*opts.radius):km(d.span)+' × '+km(d.width);
    }
    const [left,second]=values;
    rows.forEach((t,i)=>{if(left.actions[i]!==second.actions[i])changed.push(t);});
    const badges=changed.slice(0,12).map(t=>'<button class="audit-text" data-point="'+esc(t.r.code)+'">'+esc(t.r.name||t.r.code)+' ›</button>').join('');
    const summary=changed.length?changed.length+' changed '+plural(changed.length,'record'):'No record changes';
    const none=!rows.some(visible)?' No applicable review flags for this mineral.':'';
    $('veNote').innerHTML='<b>'+summary+'</b>'+none+badges+(changed.length>12?' +'+(changed.length-12)+' more':'');
    $('veExplanation').innerHTML=state.keys.map((k,i)=>'<p><b>'+(i?'Second':'First')+'</b> · '+V.modes[k][1]+'</p>').join('');
    const row=(label,items)=>'<tr><th scope="row">'+label+'</th>'+items.map(s=>'<td>'+s+'</td>').join('')+'</tr>';
    $('veTable').innerHTML='<table><thead><tr><th>A vs '+right+'</th><th>First</th><th>Second</th></tr></thead><tbody>'+
      row('Positions',values.map(visualCounts))+row('Gap',values.map(v=>gapLabel(v.gap)))+
      (us?['separate','joint'].map((k,i)=>row(i?'Same first work':'Split fields',controls.map(w=>
        w[k]?.gap!=null?visualCounts(w[k]):'Not assessable'))).join(''):'')+'</tbody></table>'+
      (values.some(v=>min(...v.total)<opts.minimum)?'<p class="template-note">At least one group falls below the search minimum. Read the counts descriptively.</p>':
        values.some(v=>v.gap===0)?'<p class="template-note">Equal shares would drop that comparison from the original shortlist, even if the points still form a line or band.</p>':'');
    $('veSensitivity').innerHTML=values.some(v=>v.fit)?'<details id="veOne"><summary>Omit one position at a time</summary>'+
      '<p>Test the shapes with all records at one position removed. Changes below link to a record at that position. A shared description can survive every single omission.</p>'+
      '<div id="veOneResults"></div></details>':'';
    if($('veOne'))$('veOne').ontoggle=e=>{
      if(e.target.open&&e.target.isConnected)$('veOneResults').innerHTML=values.map(stability).join('');
    };
    $('veExclusions').innerHTML=omit.size?'<button class="audit-text" id="veClear">Restore '+omit.size+' manually omitted '+plural(omit.size,'record')+'</button>':'';
    if($('veClear'))$('veClear').onclick=()=>{omit.clear();update();};
    inspectRecord();draw();
  }
  for(const selector of selectors)selector.onchange=update;
  choice.onchange=()=>choose(ordered.find(t=>t.r.code===choice.value));
  $('veOmit').onchange=e=>{if(e.target.checked)omit.add(selected.r.code);else omit.delete(selected.r.code);update();};
  $('veTrace').onclick=()=>trace(selected.r.code);
  $('veReset').onclick=()=>{delete a.visual;drawComparison(a,right,trace);};
  $('veExtent').onclick=()=>{state.full=!state.full;draw();};
  $('veExport').onclick=save;
  box.onclick=e=>{
    const button=e.target.closest('[data-point]');
    if(button){choose(ordered.find(t=>t.r.code===button.dataset.point));$('vePosition').scrollIntoView({block:'nearest'});}
  };
  update();
}
