// Geographic extent and documentary history are independent attributes.
// A record can contain several different claims about the same mineral.
const passageColumns=['Geology headings','Geographic scope','Places or materials described','Documentary lineage','Related MRDS records'];
function passageValues(r){
  const items=r.passages||[];
  const all=field=>[...new Set(items.map(field))].join(' | ');
  return [all(p=>p.heading||'No heading'),all(p=>p.scope),all(p=>p.subject),all(p=>p.lineage),
    [...new Set(items.flatMap(p=>p.related.map(x=>x[1])))].join(' | ')];
}
const recordURL=code=>'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id='+encodeURIComponent(code);
function passageQuote(text,mineral){
  const start=text.toLowerCase().indexOf(mineral.toLowerCase());
  if(start<0)return esc(text);
  const end=start+mineral.length;
  return esc(text.slice(0,start))+'<mark>'+esc(text.slice(start,end))+'</mark>'+esc(text.slice(end));
}
function passageBody(p,mineral){
  const refs=p.sources.map(([name,url])=>evidenceLink(url,name)).join(' ');
  const related=p.related.length?'<details class="passage-peers"><summary>Related passages · '+p.related.length+'</summary>'+
    '<p>Includes records that already list the mineral. A text match establishes shared wording. Field independence remains open.</p>'+
    p.related.map(([why,code,name,line,heading,quote])=>'<div class="passage-peer">'+
      evidenceLink(recordURL(code),(name||'MRDS')+' · '+code)+
      '<small>'+esc(why)+' · '+esc(heading||'No heading')+' · Geology '+esc(line)+'</small>'+
      '<p>'+passageQuote(quote,mineral)+'</p></div>').join('')+'</details>':'';
  return '<section class="passage-item"><small>Heading · '+esc(p.heading||'None before this mention')+
    ' · Geology '+esc(p.line)+' · mention '+p.occurrence+'</small>'+
    '<blockquote>'+passageQuote(p.excerpt,mineral)+'</blockquote>'+
    '<div class="passage-facts"><div><small>Geographic scope</small><b>'+esc(p.scope)+'</b>'+
    '<div>'+esc(p.subject)+'</div><p>'+esc(p.reason)+'</p></div>'+
    '<div><small>Documentary lineage</small><b>'+esc(p.lineage)+'</b><p>'+esc(p.evidence)+'</p>'+
    (refs?'<div class="passage-links">'+refs+'</div>':'')+'</div></div>'+related+'</section>';
}
function passageDetails(r,mineral,inBrowser=false,items=r.passages){
  const labels=field=>[...new Set(items.map(p=>p[field]))].join(' / ');
  const lead=inBrowser?mineral+' · '+(r.name||r.code):'Geographic scope & lineage';
  // Prefer the local or sampled-material account for reading. Preserve the
  // original source line and occurrence number even when reordering.
  const sorted=[...items].sort((a,b)=>Number(a.scope==='Region')-Number(b.scope==='Region'));
  return '<details class="passage-card"><summary><span><b>'+esc(lead)+'</b>'+
    '<span class="passage-subject">Subject · '+esc([...new Set(sorted.map(p=>p.subject))].join(' · '))+'</span>'+
    '<span class="passage-kinds">'+esc(labels('scope'))+' · '+esc(labels('lineage'))+'</span></span></summary>'+
    '<div class="passage-inside">'+evidenceLink(recordURL(r.code),'MRDS '+r.code+' · '+(r.name||r.code))+
    (r.notes.some(([k,,,other])=>k==='Geology'&&other)?'<p>Also listed in Other material.</p>':'')+
    sorted.map(p=>passageBody(p,mineral)).join('')+'</div></details>';
}
function savePassages(rows){
  const table=[['Mineral','MRDS record','Record name','MRDS link','Geology line','Mention on line','Original heading',
    'Geographic scope','Described place or material','Basis for scope','Documentary lineage','Basis for lineage',
    'Reviewed in context','Excerpt','Sources','Related record and line','Related record links','Comparison IDs']];
  for(const {r,items} of rows)for(const p of items){
    table.push([r.mineral,r.code,r.name,recordURL(r.code),p.line,p.occurrence,p.heading||'None before mention',
      p.scope,p.subject,p.reason,p.lineage,p.evidence,p.reviewed,p.excerpt,
      p.sources.map(([name,url])=>name+' '+url).join(' | '),
      p.related.map(([kind,id,name,line])=>kind+' · '+id+' '+name+' · Geology '+line).join(' | '),
      p.related.map(x=>recordURL(x[1])).join(' | '),r.examples.map(e=>e.i).join(' | ')]);
  }
  exportMineralTable(table,'mineral-geology-passages.csv');
}
function passageBrowser(data,all,back){
  const picker=(id,title,items)=>'<label>'+title+'<select id="'+id+'"><option value="">All</option>'+
    items.map(item=>'<option>'+esc(item)+'</option>').join('')+'</select></label>';
  openDialog('Geographic scope & lineage','<div id="passageBrowser"><div class="audit-nav">'+
    '<button id="passageBack" class="audit-text">← Geological notes</button><button class="small" id="savePassages">Save passages CSV</button></div>'+
    '<p>'+fmt(data.geology)+' of '+fmt(data.total)+' comparisons have Geology text. '+fmt(data.total-data.mrds)+
    ' outside MRDS and '+fmt(data.mrds-data.geology)+' MRDS comparisons without Geology text remain unexamined.</p>'+
    '<div class="passage-filters">'+picker('geoHeading','Source heading',['No heading','Local Geology','Regional Geology'])+
    picker('geoScope','Geographic scope',['Specimen / working','Mine','District','Region','Unresolved'])+
    picker('geoLineage','Documentary lineage',['Traced observation','Shared or inherited description','Unresolved'])+'</div>'+
    searchBox('Find a record, mineral or described place')+
    '<p id="passageCounts" aria-live="polite"></p><div class="scroll" id="passageRows"></div>'+
    '<details class="passage-help"><summary>How to read the passages</summary>'+
    '<p>Each row groups a record and mineral. Filters must match the same mention. Several mentions in one account can share a single observation.</p>'+
    '<p>Headings give the editorial location. Scope is a reading of the surrounding text, including other mines and comparisons. No heading means no recognized local or regional heading precedes the passage.</p>'+
    '<p>Traced means a checked report describes the observation. Shared means repeated text or an identified documentary relationship. Neither establishes how many observations were independent. Unresolved includes unreviewed text. All map listings stay unchanged.</p></details></div>');
  $('passageBack').onclick=()=>surveyView(all,back);
  const input=$('query'),heading=$('geoHeading'),scope=$('geoScope'),lineage=$('geoLineage');
  input.value=back.query;
  let rows;
  function draw(){
    const q=input.value.toLowerCase().trim();
    rows=[];
    for(const r of data.rows){
      const items=r.passages.filter(p=>{
        const h=p.heading?p.heading.toLowerCase():'no heading';
        return (!heading.value||h.startsWith(heading.value.toLowerCase()))&&(!scope.value||p.scope===scope.value)&&
          (!lineage.value||p.lineage===lineage.value)&&(!q||[r.mineral,r.code,r.name,p.subject,p.reason,p.evidence,p.excerpt]
            .some(v=>v?.toLowerCase().includes(q)));
      });
      if(items.length)rows.push({r,items});
    }
    const size=new Set(rows.map(x=>x.r.code)).size;
    const count=rows.reduce((n,row)=>n+row.items.length,0);
    $('passageCounts').textContent=rows.length+' record–mineral '+plural(rows.length,'pair')+' · '+size+' '+plural(size,'record')+
      ' · '+count+' '+plural(count,'mention');
    $('savePassages').disabled=!count;
    const list=$('passageRows');
    list.innerHTML=rows.map(({r,items})=>passageDetails(r,r.mineral,true,items)).join('')||
      '<p>No matching Geology passages. Missing text cannot settle mineral occurrence.</p>';
    list.scrollTop=0;
    if(rows.length===1)list.querySelector('details').open=true;
  }
  input.oninput=heading.onchange=scope.onchange=lineage.onchange=draw;
  $('savePassages').onclick=()=>savePassages(rows);
  draw();
}
