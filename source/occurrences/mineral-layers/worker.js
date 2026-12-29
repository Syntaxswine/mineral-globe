let aligner,alignmentGrid,alignmentAudit;
let db,selection,analysis,byPosition,district,originals,lineage,notes;
function readNotes(){
  return notes??=OriginalLists.decode(notesPayload).then(raw=>FieldNotes.create(raw,originals.network));
}
const E=Minerals;
const titleOf=raw=>raw[1] && raw[1].toLowerCase()!=='unknown'?raw[1]:db.sources[raw[3]]+' '+raw[4];
async function init(data){
  db=data;
  let originalError='';
  try{originals=OriginalLists.create(db,await OriginalLists.decode(missingPayload));}
  catch(e){originalError=e.message;}
  const counts=db.sources.map(()=>0),mineCounts=counts.slice();
  for(const row of db.rows){
    counts[row[3]]++;
    if(row[5])mineCounts[row[3]]++;
  }
  const {keys,labels,countries,sourceNames,sources,edition}=db;
  postMessage({type:'ready',meta:{keys,labels,countries,sourceNames,sources,edition,
    counts,mineCounts,all:db.rows.length,positions:db.coords.length,mine:mineCounts.reduce((a,b)=>a+b,0),
    missingNames:originals?.names||[],originalError}});
}
function analyze(o,request){
  selection=E.filter(db,o);
  analysis=E.scan(db,selection);
  district=null;
  byPosition=new Map();
  const coords=[];
  let matched=0;
  for(const r of selection.filtered){
    if(!r.match)continue;
    matched++;
    if(!byPosition.has(r.l)){
      byPosition.set(r.l,[]);
      coords.push(r.lon,r.lat,r.l);
    }
    byPosition.get(r.l).push(r);
  }
  const xy=new Float64Array(coords);
  postMessage({type:'analysis',request,...analysis,xy,counts:selection.keys,matched,
    all:selection.filtered.length,positions:selection.sites},[xy.buffer]);
}
function detail(type,index,request){
  const b=analysis.lists[type][index],o=selection.o;
  const points=E.districtPoints(db,selection,b,o.radius);
  const left=db.keys.map(()=>0),right=left.slice(),other=left.slice(),totals=[0,0,0,0,0],sites=[];
  for(const p of points.values()){
    const {x,y,id,kind,label}=p;
    totals[kind]++;
    const keys=E.siteKeys(p);
    const column=kind===1?left:kind===2?right:other;
    for(const key of keys)column[key]++;
    sites.push({x,y,id,kind,label,reports:p.entries.length,layers:Array.from(keys)});
  }
  if(totals[1]+totals[3]!==b.n || totals[2]+totals[3]!==b.m || points.size-totals[4]!==b.available)
    throw Error('Location counts could not be reconciled.');
  const rows=Array.from(points.values()).flatMap(p=>p.entries);
  const roleCheck=E.auditRole(db,rows,b,o,additional);
  const missing=originals?.assess(points,b,o);
  if(missing){
    const at=new Map(sites.map(p=>[p.id,p]));
    for(const row of missing.rows){
      for(const id of new Set(row.hits.map(h=>h.id)))at.get(id).layers.push(row.key);
    }
  }
  district=points;
  postMessage({type:'detail',request,index,tab:type,roleCheck,missing,sites,totals,left,right:type==='boundary'?right:other,other});
}
function records(id,local,request){
  const entries=local?district?.get(id)?.entries:byPosition.get(id);
  if(!entries)return;
  const data=entries.map(r=>{
    const row=db.rows[r.i],src=db.sources[row[3]];
    const fields=row[6].map(j=>{
      const [key,role,warning,term,locator]=db.terms[j];
      return {key,role,warning,term,locator,included:r.ids.includes(key)};
    });
    const extra=src==='MRDS'?additional.rows[row[4]]:null;
    return {extra,original:originals?.record(r,selection.o),title:titleOf(row),country:db.countries[row[2]],src,code:row[4],mine:row[5],siteId:row[7],fields,k:r.k};
  });
  postMessage({type:'records',request,id,coords:db.coords[id],data});
}
self.onmessage=async ({data:m})=>{
  try{
    if(m.type==='init'){
      await init(adapt(m.source));
    }else if(m.type==='analyze')analyze(m.opts,m.request);
    else if(m.type==='detail')detail(m.tab,m.index,m.request);
    else if(m.type==='ladder'){
      const b=analysis.lists[m.tab][m.index];
      const input=originals.audit(district,b,selection.o,m.key);
      if(input.source==='MRDS'){
        lineage??=OriginalLists.decode(lineagePayload);
        (await readNotes()).attach(input);
      }
      const result=EvidenceLadder.build(input,await lineage);
      postMessage({type:'ladder',request:m.request,token:m.token,result});
    }else if(m.type==='align'){
      aligner??=AlignmentSearch.create(E,VisualEvidence,FieldNotes,db,originals,await readNotes());
      const {history,settings,token}=m;
      const result=history?(alignmentAudit??=aligner.audit()):
        (alignmentGrid=aligner.coverage(aligner.grid(settings)));
      // Keep support identities in the worker until a result is opened.
      const rows=result.rows.map(({ids,records,eligible,traces,...r})=>({...r,traced:traces.length}));
      postMessage({type:'align',token,history,...result,rows});
    }else if(m.type==='aligned'){
      const {history,index,token}=m;
      const result=history?alignmentAudit:alignmentGrid,r=result.rows[index];
      if(r.box!==m.box||r.key!==m.key)throw Error('This result has changed. Run the search again.');
      if(db.sources[r.s]==='MRDS')lineage??=OriginalLists.decode(lineagePayload);
      postMessage({type:'aligned',token,...aligner.detail(r,result.settings,await lineage)});
    }else if(m.type==='visual'){
      postMessage({type:'visual',...VisualEvidence.survey(E,db,originals,await readNotes(),FieldNotes.searchPresets())});
    }else if(m.type==='survey'){
      const current=m.all?null:{selection,lists:analysis.lists};
      postMessage({type:'survey',request:m.request,all:m.all,...(await readNotes()).survey(E,db,originals,current)});
    }else if(m.type==='missing'){
      postMessage({type:'missing',request:m.request,...originals.scan(E,selection,analysis.lists)});
    }
    else if(m.type==='wider'){
      postMessage({type:'wider',request:m.request,tab:m.tab,
        matches:E.widerMatches(db,selection,analysis.lists[m.tab],m.radii,additional)});
    }
    else if(m.type==='radii'){
      const b=analysis.lists[m.tab][m.index];
      postMessage({type:'radii',request:m.request,tab:m.tab,index:m.index,
        ...E.compareRadii(db,selection,b,m.radii,additional,m.lens,originals)});
    }
    else if(m.type==='records')records(m.id,m.local,m.request);
  }catch(e){postMessage({type:'error',action:m.type,tab:m.tab,token:m.token,message:e.message,request:m.request});}
};
