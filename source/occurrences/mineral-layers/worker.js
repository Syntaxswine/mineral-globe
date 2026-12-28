let db,selection,analysis,byPosition,district;
const E=Minerals;
const titleOf=raw=>raw[1] && raw[1].toLowerCase()!=='unknown'?raw[1]:db.sources[raw[3]]+' '+raw[4];
function init(data){
  db=data;
  const counts=db.sources.map(()=>0),mineCounts=counts.slice();
  for(const row of db.rows){
    counts[row[3]]++;
    if(row[5])mineCounts[row[3]]++;
  }
  const {keys,labels,countries,sourceNames,sources,edition}=db;
  postMessage({type:'ready',meta:{keys,labels,countries,sourceNames,sources,edition,
    counts,mineCounts,all:db.rows.length,positions:db.coords.length,mine:mineCounts.reduce((a,b)=>a+b,0)}});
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
  const project=E.projector(b.lon,b.lat),points=new Map();
  for(const r of selection.filtered){
    if(r.s!==b.s || Math.abs(r.lat-b.lat)>o.radius/E.degree+.0001)continue;
    const [x,y]=project(r.lon,r.lat);
    if(Math.hypot(x,y)>o.radius+1e-8)continue;
    let p=points.get(r.l);
    if(!p){
      p={x,y,id:r.l,kind:4,label:titleOf(db.rows[r.i]),entries:[],keys:new Set(),qa:new Set(),qb:new Set()};
      points.set(r.l,p);
    }
    const k=+E.matches(r.ids,b.A)+2*+(!!b.B.length&&E.matches(r.ids,b.B));
    if(r.ids.length>=o.k && p.kind===4)p.kind=0;
    if(k){p.kind|=k;p.label=titleOf(db.rows[r.i]);}
    p.entries.push({...r,k});
    if(r.ids.length>=o.k)for(const id of r.ids){
      p.keys.add(id);
      if(k&1)p.qa.add(id);
      if(k&2)p.qb.add(id);
    }
  }
  const left=db.keys.map(()=>0),right=left.slice(),other=left.slice(),totals=[0,0,0,0,0],sites=[];
  for(const p of points.values()){
    if(b.neighbors&&p.kind===0){
      p.kind=2;p.qb=p.keys;
      for(const r of p.entries)if(r.ids.length>=o.k)r.k=2;
    }
    const {x,y,id,kind,label}=p;
    totals[kind]++;
    const keys=kind===1?p.qa:kind===2?p.qb:kind===0?p.keys:[];
    const column=kind===1?left:kind===2?right:other;
    for(const key of keys)column[key]++;
    sites.push({x,y,id,kind,label,reports:p.entries.length,layers:Array.from(keys)});
  }
  if(totals[1]+totals[3]!==b.n || totals[2]+totals[3]!==b.m || points.size-totals[4]!==b.available)
    throw Error('Location counts could not be reconciled.');
  const rows=Array.from(points.values()).flatMap(p=>p.entries);
  const roleCheck=E.auditRole(db,rows,b,o,additional);
  district=points;
  postMessage({type:'detail',request,index,tab:type,roleCheck,sites,totals,left,right:type==='boundary'?right:other,other});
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
    return {extra,title:titleOf(row),country:db.countries[row[2]],src,code:row[4],mine:row[5],siteId:row[7],fields,k:r.k};
  });
  postMessage({type:'records',request,id,coords:db.coords[id],data});
}
self.onmessage=async ({data:m})=>{
  try{
    if(m.type==='init'){
      init(adapt(m.source));
    }else if(m.type==='analyze')analyze(m.opts,m.request);
    else if(m.type==='detail')detail(m.tab,m.index,m.request);
    else if(m.type==='records')records(m.id,m.local,m.request);
  }catch(e){postMessage({type:'error',message:e.message,request:m.request});}
};
