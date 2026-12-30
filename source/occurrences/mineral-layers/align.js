// Single-mineral searches are lazy and never replace the main map selection.
let alignToken=0,alignReply=null,alignResume=null;
const alignCache=[null,null];
const alignGates={prior:'On the shortlist',equal:'Equal shares',few:'Small comparison group',single:'One on higher side'};
const alignViews={traced:'Lists + traced workings',filed:'Filed lists only',hold:'Traced, omit two summaries'};
const alignKm=x=>x.toFixed(2)+' km';
const alignFit=r=>VisualEvidence.status[r.type]+' · '+r.span.toFixed(2)+' × '+alignKm(r.width);
const alignName=r=>districtLabel(r)||r.place;
const alignShare=(r,field='listed')=>r.total.map((n,i)=>n?r[field][i]+'/'+n:'—').join(' vs ');
function resumeAlignment(id){
  if(!alignResume)return false;
  const reopen=alignResume;alignResume=null;reopen(id);return true;
}
function finishAlignment(m){
  if(m.token!==alignToken)return;
  if(m.type==='align')alignCache[+m.history]=m;
  if(!dialog.open||!$('alignWaiting'))return;
  if(m.type==='error'){
    $('alignWaiting').textContent='Could not complete the search. '+m.message;
    return;
  }
  alignReply(m);
}
function alignRequest(params,caption,reply){
  openDialog('Find alignments','<p id="alignWaiting" role="status">'+caption+'</p>');
  alignReply=reply;
  job.postMessage({...params,token:++alignToken});
}
function alignBrowser(route='alignments',saved){
  const history=['missed','equal','smart'].includes(route),data=alignCache[+history];
  const strict=route==='shortlist'||route==='smart';
  const settings=saved?.settings||(route==='shortlist'?null:data?.settings)||{...AlignmentSearch.defaults};
  if(!data||(!history&&Object.keys(settings).some(k=>settings[k]!==data.settings[k]))){
    if(!history)alignCache[0]=null;
    return alignRequest({type:'align',history,settings},history?'Checking every original-list term in the five searches…':
      'Fitting each mineral worldwide, then checking the previous comparisons…',()=>alignBrowser(route,saved));
  }
  const {rows,stats}=data;
  const nav='<div class="seg al-tabs"><button id="alGlobal" aria-pressed="'+!history+'">Worldwide</button>'+
    '<button id="alReplay" aria-pressed="'+history+'">What was missed?</button></div>';
  const select=(id,label,values,chosen)=>'<label>'+label+'<select id="'+id+'">'+Object.entries(values).map(([k,v])=>
    '<option value="'+esc(k)+'"'+(String(chosen)===k?' selected':'')+'>'+esc(v)+'</option>').join('')+'</select></label>';
  const numbers=(ns,unit='')=>Object.fromEntries(ns.map(n=>[n,n+unit]));
  const kind=history?{miss:'Outside shortlist',unseen:'No earlier points',equal:'Equal shares now',few:'Small group',single:'One on higher side',prior:'On shortlist',all:'All fits'}:
    {all:'All mineral names',extra:'Outside atlas',unseen:'No earlier points',mapped:'Mapped layers'};
  const display=history?'<p>Fit each additional mineral in '+fmt(stats.covered)+' ranked windows from five searches. Compare with the '+fmt(stats.old)+' original comparisons. Overlapping windows can reuse records.</p>':
    '<p>One mineral per fit across '+fmt(stats.records)+' records. Includes broad labels and '+fmt(stats.extra)+' names outside the atlas. Sources stay separate.</p>';
  const setup=history?'':'<details id="alOptions"><summary>'+settings.radius+' km radius · '+settings.minimum+'+ positions · '+(settings.k===1?'all list lengths':settings.k+'+ mapped layers')+' · '+alignViews[settings.view]+'</summary>'+
    '<div class="al-pair">'+select('alRadius','Radius',numbers([2,5,15,35,75,150],' km'),settings.radius)+
    select('alMin','Minimum positions',numbers([3,4,5,8,12,20]),settings.minimum)+
    select('alDepth','Mapped layers per record',{1:'All list lengths',2:'At least two',3:'At least three'},settings.k)+
    select('alView','Evidence',alignViews,settings.view)+'</div><p>Traced adds reviewed working observations. The last option also withholds the Nome and Jamestown ankerite summaries. Unresolved exposures and shared prose add no votes.</p>'+
    '<button class="primary" id="alRun">Run worldwide search</button></details>';
  const how=history?
    'Of '+stats.covered+' results, '+stats.eligible+' had two eligible groups and '+stats.contributed+' contributed a candidate. “No earlier points” excludes fits sharing any supporting position with earlier comparisons of this mineral and source. The earlier search required a minimum on both sides, different reporting rates and at least two positions on the higher side. “Outside shortlist” uses the original filed counts. “Equal shares now” uses both eligible denominators and includes traced workings. A dash means no denominator. The maps compare the original eligible positions with all list lengths at the same center.':
    'Every occupied search circle is eligible. We test all positive coordinates for each mineral in that source, even without a second group. “No earlier points” selects names outside the atlas whose support shares no position with the same mineral and source in the '+fmt(data.old)+' previous comparisons, including traced additions. Mapped minerals were outside that earlier candidate search.';
  openDialog('Find alignments','<div id="alBrowser">'+nav+display+setup+
    '<div class="al-examples"><button id="alChecks">Stricter checks</button><button id="alOver">Overprint study</button><button id="alEquals">Equal shares</button><button id="alJumper">Jumper</button><button id="alBlack">Blacksburg</button></div>'+
    '<div class="al-filters">'+searchBox('Mineral, place, country or source')+
    select('alWhich','Results',kind,saved?.kind||(route==='equal'?'equal':route==='unseen'||strict?'unseen':history?'miss':'all'))+
    select('alType','Shape',{all:'Both',line:'Lines',band:'Bands'},saved?.type||'all')+'</div>'+
    '<div class="al-checks"><label><input type="checkbox" id="alRobust"> Survives every omission</label>'+
    '<label><input type="checkbox" id="alGroup"> Group overlaps</label><label><input type="checkbox" id="alContext"> No fit across all sites</label></div>'+
    '<div class="row spread"><strong id="alResult" role="status"></strong><button id="alExport" class="small">Save CSV</button></div>'+
    '<div class="scroll" id="alRows"></div>'+
    '<details><summary>How to read these results</summary><p>'+how+'</p>'+
    '<p>Grouping keeps the higher-ranked fit if at least 55% of the smaller support set is shared with a retained fit for this mineral and source. Grouping happens before display filters. Clear the checkbox to see all windows. Omission tests remove one entire coordinate at a time. Either a line or a band counts as surviving.</p>'+
    '<p>“No fit across all sites” keeps mineral shapes where fitting every eligible position from the first map fails. Stricter checks also require no earlier points and a fit after every single omission. These visual checks do not establish independence.</p>'+
    '<p>One vote per coordinate. A line is at most one eighth as wide as its span, a band at most one third. Minimum span is 45% of radius. Gaps cannot exceed 44% of span or 72% of radius. Search names are nearby records. A fit can reflect reporting patterns, repetitions or chance. It does not establish a continuous vein.</p></details></div>');
  const q=$('query'),type=$('alType'),which=$('alWhich'),robust=$('alRobust'),group=$('alGroup'),list=$('alRows');
  q.value=saved?.q||(route==='blacksburg'?'Blacksburg Phlogopite':'');
  const context=$('alContext');context.checked=saved?.context??strict;
  robust.checked=saved?.robust??strict;group.checked=saved?.group??!history;
  $('alGlobal').onclick=()=>alignBrowser();$('alReplay').onclick=()=>alignBrowser('missed');
  $('alChecks').onclick=()=>alignBrowser(history?'missed':'alignments',{settings,kind:'unseen',robust:true,context:true,group:!history});
  $('alOver').onclick=()=>overprint('L06');
  $('alEquals').onclick=()=>alignBrowser('equal');
  $('alJumper').onclick=()=>alignBrowser('missed',{kind:'all',q:'Jumper Ankerite',group:false});
  $('alBlack').onclick=()=>alignBrowser('blacksburg',{settings:{...AlignmentSearch.defaults}});
  if(!history)$('alRun').onclick=()=>alignBrowser('alignments',{settings:{radius:+$('alRadius').value,minimum:+$('alMin').value,
    k:+$('alDepth').value,view:$('alView').value},q:q.value,kind:which.value,type:type.value,robust:robust.checked,group:group.checked,context:context.checked});
  let filtered=[],limit=60;
  const save=()=>({q:q.value,kind:which.value,type:type.value,group:group.checked,robust:robust.checked,context:context.checked,
    settings,top:list.scrollTop,limit,scroll:$('content').scrollTop});
  function matches(r){
    switch(which.value){
      case 'miss':return r.gate!=='prior';
      case 'equal':return r.now==='equal';
      case 'extra':return r.key<0;
      case 'unseen':return r.key<0&&r.overlap===0;
      case 'mapped':return r.key>=0;
      case 'all':return true;
      default:return r.gate===which.value;
    }
  }
  function render(){
    list.innerHTML=filtered.slice(0,limit).map(r=>{
      const ctx=history?alignShare(r)+' · '+alignGates[r.gate]:
        r.key>=0?'Mapped layer':r.overlap?r.overlap+' earlier '+plural(r.overlap,'point'):'No earlier points';
      return '<button class="al-row" data-al="'+r.i+'">'+thumb(r)+'<span><b>'+esc(r.mineral)+'</b><span>'+esc(alignName(r))+' · '+esc(meta.sources[r.s])+'</span><small>'+ctx+'</small></span>'+
        '<span><strong>'+alignFit(r)+'</strong><small>'+r.n+' points · '+r.retain+'/'+r.n+' omissions</small></span></button>';
    }).join('')+(filtered.length>limit?'<button id="alMore">Show more</button>':filtered.length?'':'<p>No fits match these filters. Try all mineral names or clear the search.</p>');
  }
  function update(){
    const words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    filtered=rows.filter(r=>{
      if(context.checked&&['band','line'].includes(r.background))return false;
      if(group.checked&&r.parent!==null||robust.checked&&r.n!==r.retain||type.value!=='all'&&type.value!==r.type||!matches(r))return false;
      if(!words.length)return true;
      const text=[r.place,r.mineral,meta.countries[r.country],meta.sources[r.s],r.box].join(' ').toLowerCase();
      return words.every(w=>text.includes(w));
    });
    const lines=filtered.filter(r=>r.type==='line').length;
    $('alResult').textContent=fmt(filtered.length)+(group.checked?' grouped':' '+plural(filtered.length,'fit'))+' · '+fmt(lines)+' '+plural(lines,'line')+' · '+fmt(filtered.length-lines)+' '+plural(filtered.length-lines,'band');
    $('alExport').disabled=!filtered.length;limit=60;render();list.scrollTop=0;
  }
  $('alExport').onclick=()=>exportMineralTable([['Window','Source','Mineral','Atlas layer','Nearest name','Country','Longitude','Latitude','Radius km',
    'Minimum','List depth','Evidence','Shape','Positions','Span km','Width km','Max gap km','Axis degrees from north','Retained omissions',
    'Earlier supporting points','Original selection','Original shape','A filed','Other filed','A now','Other now','A eligible','Other eligible',
    'All lists shape','All lists points','Preset','Original district type','Overlaps higher rank','Traced additions','All eligible positions fit','Window contributed before','Exact support in prior fits'],...filtered.map(r=>[
      r.box,meta.sources[r.s],r.mineral,r.key>=0,r.place,meta.countries[r.country],r.lon,r.lat,r.radius,r.minimum,
      history?(data.presets[r.preset].k||3):settings.k,history?'Lists + traced workings':alignViews[settings.view],
      r.type,r.n,r.span,r.width,r.maxGap,r.bearing,r.retain,r.overlap,alignGates[r.gate],r.base,...(r.filed||['','']),...(r.listed||['','']),
      ...(r.total||['','']),r.broader,r.full,history?r.preset+1:'',r.tab,r.parent!==null,r.traced,r.background,r.contributed,r.sameFit])],history?'alignment-replay.csv':'worldwide-alignments.csv');
  list.onclick=e=>{
    const b=e.target.closest('[data-al]');
    if(b){
      const r=rows[+b.dataset.al],view=save();
      alignRequest({type:'aligned',index:r.i,box:r.box,key:r.key,history},'Reading supporting positions…',
        result=>alignmentDetail(r,result,data,()=>alignBrowser(route,view)));
    }else if(e.target.id==='alMore'){const top=list.scrollTop;limit+=100;render();list.scrollTop=top;}
  };
  q.oninput=which.onchange=type.onchange=group.onchange=robust.onchange=context.onchange=update;
  update();
  if(saved?.limit>limit){limit=saved.limit;render();}
  list.scrollTop=saved?.top||0;$('content').scrollTop=saved?.scroll||0;
  if(route==='smart'&&!saved&&filtered.length===1&&filtered[0].place.startsWith('Smart Mine'))list.querySelector('.al-row')?.click();
}
function alignmentDetail(r,d,data,back,state={}){
  const history=r.preset!=null,at=new Map(d.sites.map(p=>[p.id,p]));
  const label=depth=>depth===1?'All list lengths':depth+'+ mapped layers';
  const headings=[history?'Original groups':label(data.settings.k),label(d.depth)];
  const omitted=state.omitted??=new Set(),name=p=>p.name||p.code;
  const rows=d.records.slice().sort((a,b)=>Number(b.first===4)-Number(a.first===4)||name(a).localeCompare(name(b)));
  let record=rows.find(p=>p.id===state.id)||rows[0];
  const siteLabel=p=>name(p)+' · '+p.code;
  const panel=i=>'<div class="ve-panel"><div class="ve-title"><b>'+headings[i]+'</b><span id="alTitle'+i+'"></span></div>'+
    '<canvas id="alMap'+i+'" role="img"></canvas><div class="ve-metrics" id="alDim'+i+'"></div></div>';
  const notes=history?'<p><b>'+esc(alignGates[r.gate])+'</b> · Filed '+alignShare(r,'filed')+' · With traced workings '+alignShare(r)+'. '+
      (r.now==='equal'?'Both groups report the same share. ':'')+
      (r.total[0]+r.total[1]===r.n?'Every eligible position reports this mineral. Its shape follows the full set of eligible positions. ':'')+
      'The second map opens the same circle to all records and roles from this source.</p>':
    '<p>'+alignViews[data.settings.view]+' · '+(r.key>=0?'Mapped layer, including any broad labels.':
      r.overlap+' of '+r.n+' supporting positions appeared for this mineral and source in the earlier comparisons.')+
      ' Each map uses its own minimum list length. A short list can change the shape.</p>';
  const reused=history&&r.gate!=='prior'?(r.sameFit?'The identical supporting set made a different earlier comparison. ':
    r.overlap+' of '+r.n+' positions supported this mineral elsewhere in the earlier comparisons. '):'';
  const currentRows=rows.filter(t=>t.first>0);
  function frequency(field){
    const counts=new Map();
    for(const t of currentRows)if(t[field])counts.set(t[field],(counts.get(t[field])||0)+1);
    return [counts.size,Math.max(0,...counts.values())];
  }
  const [lists,repeated]=frequency('family'),[works,shared]=frequency('workId');
  const dependence=(lists?lists+' distinct filed lists among '+currentRows.length+' supporting records. '+(repeated>1?'The largest repeat has '+repeated+' records. ':''):'')+
    (works?works+' indexed first '+plural(works,'citation')+'. '+(shared>1?shared+' records share one. ':''):'No indexed first citations here. ')+
    'List and citation counts describe the first map before omissions. They cannot establish independent observations.';
  openDialog(r.mineral+' · '+alignName(r),'<div id="alDetail"><div class="row spread"><button id="alBack" class="plain small">← Results</button>'+
    '<span>'+esc(meta.sources[r.s])+' · '+latlon(r.lon,r.lat)+' · '+r.radius+' km</span></div>'+notes+
    '<div class="ve-pair ve-maps">'+panel(0)+panel(1)+'</div>'+
    '<div class="al-key"><span>● Listed</span><span>◆ Traced</span><span>× Omitted</span><span>· Other position</span></div>'+
    '<div class="row spread"><div class="seg"><button id="alLeft">First</button><button id="alRight">Second</button></div>'+
    '<button class="primary" id="alProject">Show on globe</button><button id="alZoom" class="small"></button></div>'+
    '<div id="alSurvival" aria-live="polite"></div><div id="alLoss"></div><p id="alBackground"></p>'+
    '<label>Choose a supporting record or pick a bright map point<select id="alRecord">'+rows.map((t,i)=>
      '<option value="'+i+'">'+esc(siteLabel(t))+'</option>').join('')+'</select></label>'+
    '<div id="alSource"></div><div class="al-checks"><label><input type="checkbox" id="alOmit"> Omit position from both maps</label>'+
    '<button class="small" id="alRestore">Restore all</button></div>'+
    '<p id="alDepend">'+esc(reused+dependence)+'</p><div class="row"><button id="alSave" class="small">Save evidence CSV</button>'+
    (history&&r.filed.some(Boolean)?'<button class="small" id="alCompare">Compare evidence ›</button>':'')+'</div>'+
    '<p class="source-foot">The selected map controls the globe and omission test. Original counts above stay fixed. Each test drops the entire coordinate. The line or band can change class. Gray points are context. Missing listings do not establish absence.</p></div>');
  const study=!history&&Object.entries(AlignmentSearch.defaults).every(([k,v])=>v===data.settings[k])&&opCases.find(c=>c.box===r.box&&c.mineral===r.mineral);
  if(study){
    const b=document.createElement('button');b.className='small';b.id='alStudy';
    b.textContent='Overprint study · '+study.tag;b.onclick=()=>overprint(study.tag);
    $('alSave').parentElement.append(b);
  }
  const choice=$('alRecord'),trials=[];
  state.side??=0;
  function render(){
    const points=d.sites.filter(p=>p.a>0||p.b>0),xs=points.map(p=>p.x),ys=points.map(p=>p.y);
    const frame=state.full?{x:0,y:0,span:r.radius*2}:{x:(min(...xs)+max(...xs))/2,y:(min(...ys)+max(...ys))/2,
      span:max(1,r.radius*.08,max(...xs)-min(...xs),max(...ys)-min(...ys))};
    $('alZoom').textContent=state.full?'Fit points':'Full circle';
    for(const [i,k] of ['a','b'].entries()){
      const canvas=$('alMap'+i),sites=d.sites.filter(p=>p[k]>=0);
      const kept=sites.filter(p=>p[k]>0&&!omitted.has(p.id)),trial=AlignmentSearch.fit(Minerals,kept,r);
      trials[i]=trial;
      trial.positions=new Map(sites.filter(p=>!omitted.has(p.id)).map(p=>[p.id,{n:p[k],point:p}]));
      const model={at,o:r,rows:sites.map(p=>({r:p}))};
      plotEvidence(canvas,model,trial,frame,state.id,id=>pick(id));
      const text=trial.fit?alignFit(trial.fit):VisualEvidence.status[trial.state]+(trial.state==='few'?' · need '+r.minimum:
        trial.state==='gap'?' · '+alignKm(trial.dimensions.maxGap):trial.state==='wide'?' · '+alignKm(trial.dimensions.width):'');
      $('alTitle'+i).textContent=kept.length+' / '+fmt(trial.positions.size);
      $('alDim'+i).textContent=text;
      canvas.setAttribute('aria-label',headings[i]+', '+kept.length+' positive positions, '+text);
      canvas.parentElement.classList.toggle('al-active',state.side===i);
    }
    const trial=trials[state.side],test=VisualEvidence.omissions(Minerals,trial,r);
    const lost=test.filter(p=>!['line','band'].includes(p.state));
    const names=lost.filter(p=>p.state!=='few').map(p=>{
      const item=rows.find(t=>t.id===p.id);
      return '<button class="audit-text" data-al-loss="'+p.id+'">'+esc(name(item))+' · '+VisualEvidence.status[p.state]+' ›</button>';
    });
    press($('alLeft'),!state.side);press($('alRight'),state.side);
    $('alProject').disabled=!trial.fit;
    $('alSurvival').textContent=trial.fit?(test.length-lost.length)+' of '+test.length+' omissions keep a fit · largest gap '+alignKm(trial.fit.maxGap)+
      (trial.n===r.minimum?' · already at minimum':''):'Omission test unavailable without a fit.';
    $('alLoss').innerHTML=names.join('');
    const full=AlignmentSearch.fit(Minerals,[...trial.positions.values()].map(t=>t.point),r);
    $('alBackground').textContent=full.n&&full.n===trial.n?'Every eligible position reports this mineral. The fit follows the entire set of sites.':
      'All '+fmt(full.n)+' eligible positions together · '+(full.fit?alignFit(full.fit):VisualEvidence.status[full.state])+'.';
    $('alRestore').disabled=!omitted.size;
    $('alRestore').textContent=omitted.size?'Restore '+omitted.size+' omitted':'Restore all';
    $('alOmit').checked=omitted.has(record.id);
    choice.value=String(rows.indexOf(record));
    const url=host.url(record.siteId);
    const source=/^https?:\/\//i.test(url)?evidenceLink(url,meta.sources[r.s]+' '+record.code):esc(meta.sources[r.s]+' '+record.code);
    const votes=['first','second'].map((field,i)=>headings[i]+' · '+(record[field]===4?'Traced':record[field]>0?'Listed':'Excluded'));
    $('alSource').innerHTML='<b>'+esc(votes.join(' / '))+'</b><br>'+source+' · '+record.depth+' mapped '+plural(record.depth,'layer')+
      (record.fields.length?' · '+esc(record.fields.join(' / ')):'')+(record.family?' · List '+record.family:'')+
      (record.work?'<br>First citation · '+esc(record.work):'')+
      (record.source?visualReport(record.source):record.note?'<p>'+esc(record.note)+(record.url?' '+evidenceLink(record.url,'Report'):'')+'</p>':'');
  }
  function pick(id,t=rows.find(x=>x.id===id)){
    if(!t)return;
    state.id=id;record=t;render();
  }
  $('alRecord').onchange=()=>{const t=rows[+choice.value];pick(t.id,t);};
  $('alOmit').onchange=()=>{if(omitted.has(record.id))omitted.delete(record.id);else omitted.add(record.id);state.id=record.id;render();};
  $('alRestore').onclick=()=>{omitted.clear();render();};
  $('alLoss').onclick=e=>{const b=e.target.closest('[data-al-loss]');if(b)pick(+b.dataset.alLoss);};
  $('alLeft').onclick=()=>{state.side=0;render();};
  $('alRight').onclick=()=>{state.side=1;render();};
  $('alZoom').onclick=()=>{state.full=!state.full;render();};
  $('alBack').onclick=back;
  if($('alCompare'))$('alCompare').onclick=()=>launchCase({...r,mode:'visual',settings:data.presets[r.preset],
    visual:{keys:['filed','traced']},back:()=>alignmentDetail(r,d,data,back,state)});
  $('alProject').onclick=()=>{
    const t=trials[state.side],g=t.fit;
    if(!g)return;
    const ll=(x,y)=>Minerals.inverse(r.lon,r.lat,x,y);
    const end=(a,b)=>ll(g.x+g.u*a-g.v*b,g.y+g.v*a+g.u*b);
    const points=[...t.positions.values()].map(({point:p,n})=>({id:p.id,coords:ll(p.x,p.y),kind:n?1:4,
      label:n?shortName(rows.find(q=>q.id===p.id)?.name||''):'',tagged:n===4})).sort((a,b)=>b.kind-a.kind);
    alignResume=id=>{if(id!=null&&rows.some(t=>t.id===id))state.id=id;alignmentDetail(r,d,data,back,state);};
    dialog.close();
    const xs=points.filter(p=>p.kind===1).map(p=>at.get(p.id).x),ys=points.filter(p=>p.kind===1).map(p=>at.get(p.id).y);
    host.project({points,paths:[[end(g.lo,0),end(g.hi,0)]],polygon:[end(g.lo,g.left),end(g.hi,g.left),end(g.hi,g.right),end(g.lo,g.right)],
      levels:[],center:ll((min(...xs)+max(...xs))/2,(min(...ys)+max(...ys))/2),
      extent:max(.43*r.radius,(max(...xs)-min(...xs))/2,(max(...ys)-min(...ys))/2),radius:r.radius,
      title:locationName(r),a:r.mineral,na:t.n,b:'',caption:alignFit(g)+' · '+headings[state.side]+(omitted.size?' · manual omissions':''),
      line:true,names:true,tag:points.some(p=>p.tagged)?'Traced':''});
  };
  $('alSave').onclick=()=>{
    const cols=['Status','Fit','Positive positions','Eligible positions','Span km','Width km','Maximum gap km'];
    const table=[['Window','Latitude','Longitude','Radius km','Minimum','Source','Mineral','Record','Name','Latitude of position','Longitude of position',
      'Location key','Mapped layers','Field','Original row','List','First citation','Record link','Report','Omitted',
      ...headings.flatMap(h=>cols.map(c=>h+' '+c))]];
    for(const row of rows){
      const p=at.get(row.id),[lon,lat]=Minerals.inverse(r.lon,r.lat,p.x,p.y);
      table.push([r.box,r.lat,r.lon,r.radius,r.minimum,meta.sources[r.s],r.mineral,row.code,row.name,lat,lon,row.id,row.depth,row.fields.join(' / '),
        row.row,row.family,row.work,host.url(row.siteId),row.source?.url||row.url,omitted.has(row.id),...trials.flatMap((t,i)=>{
          const n=i?row.second:row.first;
          return [n===4?'Traced':n>0?'Listed':'Excluded',t.state,t.n,t.positions.size,t.dimensions?.span,t.dimensions?.width,t.dimensions?.maxGap];
        })]);
    }
    exportMineralTable(table,'alignment-evidence.csv');
  };
  render();
}
