'use strict';
const Minerals = (() => {
  const {sin,cos,sqrt,abs,hypot,min,max,atan2,asin,round,floor,ceil,PI} = Math;
  const rad=PI/180, earth=6371.0088, degree=rad*earth;
  const wrap=x=>((x+540)%360)-180;
  function projector(lon,lat) {
    const phi=lat*rad,s=sin(phi),c=cos(phi);
    return (x,y)=>{
      const d=wrap(x-lon)*rad,f=y*rad,k=cos(f),z=sin(f),a=k*sin(d),b=c*z-s*k*cos(d);
      const n=hypot(a,b),scale=n?earth*atan2(n,s*z+c*k*cos(d))/n:earth;
      return [a*scale,b*scale];
    };
  }
  function inverse(lon,lat,x,y){
    const rho=hypot(x,y),d=rho/earth,f=lat*rad;
    if(!rho)return [lon,lat];
    return [wrap(lon+atan2(x*sin(d),rho*cos(f)*cos(d)-y*sin(f)*sin(d))/rad),
      asin(max(-1,min(1,cos(d)*sin(f)+y*sin(d)*cos(f)/rho)))/rad];
  }
  const matches=(ids,keys)=>keys.every(i=>ids.includes(i));
  const shared=(a,b)=>a.reduce((n,i)=>n+ +b.includes(i),0);
  const settings={scope:'mine',strict:true,k:3,minimum:5,radius:15,source:-1,country:-1,near:null,require:[],role:'all',against:'group'};
  function filter(db,opts){
    const o={...settings,...opts},keys=new Uint32Array(db.keys.length),filtered=[],perLoc=new Set();
    const centered=o.near?projector(o.near.lon,o.near.lat):null;
    for(let i=0;i<db.rows.length;i++){
      const r=db.rows[i];
      if(o.scope==='mine'&&!r[5] || o.source>=0&&r[3]!==o.source || o.country>=0&&r[2]!==o.country) continue;
      if(centered&&hypot(...centered(...db.coords[r[0]]))>o.near.range)continue;
      const ids=[];
      for(const j of r[6]){
        const t=db.terms[j];
        if(o.strict&&t[2]) continue;
        if(o.role==='ore'&&!/^(Ore|Significant)( |$)|\/ (Ore|Significant)( |$)/.test(t[1]))continue;
        ids.push(t[0]);keys[t[0]]++;
      }
      if(!ids.length)continue;
      ids.sort((a,b)=>a-b);
      const [lon,lat]=db.coords[r[0]];
      filtered.push({i,l:r[0],s:r[3],lon,lat,ids,match:matches(ids,o.require)});
      perLoc.add(r[0]);
    }
    return {o,filtered,keys:Array.from(keys),sites:perLoc.size};
  }

  // Overlapping search circles. Use equal north-south steps and adjust longitude
  // spacing by latitude. Exact radial membership is checked in the local projection.
  function windows(filtered,o) {
    const byKey=new Map(),R=o.radius,dy=R/degree;
    const ny=ceil(180/dy),step=180/ny;
    for (const r of filtered){
      if(r.ids.length<o.k) continue;
      const y0=floor((r.lat+90)/step);
      for(let y=max(0,y0-1);y<=min(ny-1,y0+1);y++){
        const lat=(y+.5)*step-90,cy=cos(lat*rad);
        const nx=max(1,round(360*cy/dy)),sx=360/nx;
        const center=floor((r.lon+180)/sx);
        const reach=min(ceil(nx/2),abs(lat)>89?3:1);
        for(let j=center-reach;j<=center+reach && j<center-reach+nx;j++){
          const x=(j+nx)%nx,lon=(x+.5)*sx-180;
          const delta=wrap(r.lon-lon)*rad;
          const hav=sin((r.lat-lat)*rad/2)**2+cy*cos(r.lat*rad)*sin(delta/2)**2;
          if(hav>sin(R/earth/2)**2)continue;
          const key=r.s+':'+y+':'+x;
          let box=byKey.get(key);
          if(!box){box={key,lon,lat,s:r.s,rows:[],seed:0};byKey.set(key,box);}
          box.rows.push(r);
          if(r.match)box.seed++;
        }
      }
    }
    return byKey;
  }
  function locate(rows,box) {
    const project=projector(box.lon,box.lat);
    const points=new Map();
    for(const r of rows){
      let p=points.get(r.l);
      if(!p){
        const [x,y]=project(r.lon,r.lat);
        p={l:r.l,x,y,records:[]};points.set(r.l,p);
      }
      p.records.push(r);
    }
    return points;
  }
  // Intersect memberships on the same source record. Collapse exact positions only
  // after each record has independently supplied the complete set.
  function groups(box,o) {
    const unique=new Map();
    const visit=(subset,after,chosen)=>{
      const byId=new Map();
      for(const r of subset) for(const key of r.ids){
        if(key<=after)continue;
        const rows=byId.get(key);
        if(rows)rows.push(r);else byId.set(key,[r]);
      }
      for(const [id,rows] of byId){
        if(rows.length<o.minimum)continue;
        const ids=chosen.concat(id);
        if(ids.length<o.k){visit(rows,id,ids);continue;}
        const locs=[...new Set(rows.map(r=>r.l))].sort((a,b)=>a-b);
        if(locs.length<o.minimum) continue;
        const seed=matches(ids,o.require),sig=locs.join(',');
        const old=unique.get(sig);
        if(o.against==='core'){
          if(!old)unique.set(sig,{ids,locs,seed,alternatives:[ids]});
          else {
            old.alternatives.push(ids);
            if(seed&&!old.seed){old.ids=ids;old.seed=true;}
          }
        }else if(!old || seed&&!old.seed)unique.set(sig,{ids,locs,seed});
      }
    };
    visit(box.rows,-1,[]);
    return [...unique.values()].sort((a,b)=>b.locs.length-a.locs.length);
  }
  function center(points){
    let x=0,y=0;
    for(const p of points){x+=p.x;y+=p.y;}
    return [x/points.length,y/points.length];
  }
  // A fixed-radius review needs to distinguish too little evidence from a
  // failed geometry test. The ranking pass does not allocate these reports.
  function reject(report,reason){
    if(report)report.reason=reason;
    return null;
  }
  function trend(pts,R,report) {
    const [x,y]=center(pts);
    let xx=0,xy=0,yy=0;
    for(const p of pts){xx+=(p.x-x)**2;xy+=(p.x-x)*(p.y-y);yy+=(p.y-y)**2;}
    const a=.5*atan2(2*xy,xx-yy),u=cos(a),v=sin(a);
    let left=Infinity,right=-Infinity,sq=0;
    const along=[];
    for(const p of pts){
      along.push((p.x-x)*u+(p.y-y)*v);
      const cross=(p.y-y)*u-(p.x-x)*v;
      left=min(left,cross);right=max(right,cross);sq+=cross*cross;
    }
    along.sort((a,b)=>a-b);
    const lo=along[0],hi=along[along.length-1],span=hi-lo,width=right-left,rms=sqrt(sq/pts.length);
    if(report?.measure)report.dimensions={x,y,u,v,span,width,lo,hi,left,right};
    if(span<.45*R)return reject(report,'short');
    if(width>span/3)return reject(report,'wide');
    let maxGap=0,steps=0;
    for(let i=1;i<along.length;i++){
      const delta=along[i]-along[i-1];
      if(report?.measure&&delta>maxGap)report.interval=[along[i-1],along[i]];
      maxGap=max(maxGap,delta);steps+=delta*delta;
    }
    if(report?.measure)Object.assign(report.dimensions,{maxGap,limit:min(.44*span,.72*R)});
    if(maxGap>min(.44*span,.72*R))return reject(report,'gap');
    const type=width<=span/8?'line':'band';
    const balance=span/sqrt(steps*(pts.length-1));
    const score=sqrt(pts.length)*(span/R)*balance/(1+4*rms/span);
    return {type,x,y,u,v,lo,hi,left,right,span,width,rms,maxGap,score};
  }
  // This is a contrast in records, not a geological contact. Shared positions
  // are displayed separately and never credited to either exclusive population.
  function contrast(A,B,R,minimum,available,report){
    const a=A.points.filter(p=>!B.has.has(p.l)),b=B.points.filter(p=>!A.has.has(p.l));
    const n=a.length,m=b.length,both=A.points.length-n;
    if(min(n,m)<minimum)return reject(report,'few');
    if(both>.4*min(n,m))return reject(report,'overlap');
    const [ax,ay]=center(a),[bx,by]=center(b);
    const dist=hypot(bx-ax,by-ay);
    if(dist<.15*R)return reject(report,'close');
    const u=(bx-ax)/dist,v=(by-ay)/dist,x=(bx+ax)/2,y=(by+ay)/2;
    const side=p=>(p.x-x)*u+(p.y-y)*v;
    const na=a.filter(p=>side(p)<0).length,nb=b.filter(p=>side(p)>0).length;
    if(min(na/n,nb/m)<.76)return reject(report,'mixed');
    let nearest=Infinity,touchA=0;
    const touchB=new Set();
    for(const p of a){
      let contact=false;
      for(const q of b){
        const d2=(p.x-q.x)**2+(p.y-q.y)**2;
        if(d2<nearest)nearest=d2;
        if(d2<(.55*R)**2){contact=true;touchB.add(q.l);}
      }
      if(contact)touchA++;
    }
    nearest=sqrt(nearest);
    if(nearest>.4*R || min(touchA,touchB.size)<2)return reject(report,'apart');
    const clean=(na/n+nb/m)/2;
    const coverage=(n+m)/available;
    const local=min(touchA/n,touchB.size/m);
    const score=sqrt(2*n*m/(n+m))*clean**3 *(.45+.55*sqrt(coverage))*(.65+.35*sqrt(local))/(1+2*both/(n+m)+nearest/R);
    return {type:'boundary',a:n,b:m,both,x,y,u,v,na,nb,nearest,score};
  }
  // Name a district for a nearby report, without inferring an administrative
  // boundary from the location. Prefer the most represented country.
  function districtName(db,box,locs){
    const seen=new Set(),counts=new Map(),names=[];
    const project=projector(box.lon,box.lat);
    for(const row of box.rows){
      if(seen.has(row.l)||!locs.has(row.l))continue;
      seen.add(row.l);
      const [,name,country]=db.rows[row.i];
      counts.set(country,(counts.get(country)||0)+1);
      if(name&&!/^(?:unknown|unnamed|unidentified)\b/i.test(name))names.push({country,name,d:hypot(...project(row.lon,row.lat))});
    }
    const country=[...counts].sort((a,b)=>b[1]-a[1])[0][0];
    const place=names.filter(n=>n.country===country).sort((a,b)=>a.d-b.d)[0]?.name||'';
    return {place,country};
  }
  // The usual representative may hide a common pair, e.g. when four
  // minerals always travel together. Retain alternate names only for this
  // mode. Keep the same support shortlist and one result per geometry.
  function sharedCore(a,b,o){
    if(o.k!==3)return;
    const pairIndex=g=>{
      if(g.pairs)return g.pairs;
      const pairs=new Map();
      for(const ids of g.alternatives){
        for(const key of ids){
          const pair=ids.filter(i=>i!==key).join(',');
          if(!pairs.has(pair))pairs.set(pair,ids);
        }
      }
      return g.pairs=pairs;
    };
    const pairs=pairIndex(b);
    for(const A of a.alternatives){
      if(!matches(A,o.require))continue;
      for(const key of A){
        const core=A.filter(i=>i!==key),B=pairs.get(core.join(','));
        if(B&&!B.includes(key))return {A,B,core};
      }
    }
  }
  // At each exclusive position use the longest qualifying record for
  // that side. Re-run the spatial test within each exact list length.
  // Alternative lists never create extra votes at a position.
  function depthCheck(box,o,a,b,core,map){
    const strata=new Map();
    let baseline=0;
    for(const [id,p] of map){
      const inA=a.has.has(id),inB=b.has.has(id);
      if(!inA&&!inB&&p.records.some(r=>matches(r.ids,core)))baseline++;
      if(inA===inB)continue;
      const ids=inA?a.ids:b.ids;
      const n=max(...p.records.filter(r=>matches(r.ids,ids)).map(r=>r.ids.length));
      if(!strata.has(n))strata.set(n,[[],[]]);
      strata.get(n)[inA?0:1].push(p);
    }
    const group=points=>({points,has:new Set(points.map(p=>p.l))});
    const depth=[...strata].sort(([i],[j])=>i-j).map(([n,[left,right]])=>{
      const test=contrast(group(left),group(right),o.radius,o.minimum,map.size);
      return [n,left.length,right.length,!!test&&test.u*box.u+test.v*box.v>0];
    });
    return {baseline,depth};
  }
  // Stress only the current exclusive positions. Never construct a new
  // assemblage by merging separate rows or reclassify the additional term.
  function auditRole(db,rows,candidate,o,archive){
    if(!candidate.core||db.sources[candidate.s]!=='MRDS'||o.role!=='all')return null;
    const {A,B}=candidate;
    const one=A.find(k=>!B.includes(k)),two=B.find(k=>!A.includes(k));
    if(![one,two].every(k=>archive.keys.includes(db.keys[k])))return null;
    const loc=new Map();
    for(const r of rows){
      const kind=+matches(r.ids,A)+2*+matches(r.ids,B);
      if(!kind)continue;
      if(!loc.has(r.l))loc.set(r.l,{kind:0,hits:[]});
      const item=loc.get(r.l);
      item.kind|=kind;
      const [,name,,,code]=db.rows[r.i];
      const extra=archive.rows[code],term=db.keys[kind===1?two:one];
      if(kind!==3&&extra?.includes(term))item.hits.push({code,name,row:extra[0],term});
    }
    const hits=[],a=[],b=[];
    for(const [id,p]of loc){
      if(p.kind===3)continue;
      if(p.hits.length)hits.push(...p.hits);
      else (p.kind===1?a:b).push(id);
    }
    const opposed=candidate.a+candidate.b-a.length-b.length;
    const both=candidate.both+opposed;
    const fails=Math.min(a.length,b.length)<o.minimum||both>.4*Math.min(a.length,b.length);
    return {hits,opposed,a:a.length,b:b.length,both,fails};
  }
  function scan(db,selection){
    const {filtered,o}=selection;
    const search=windows(filtered,o),pools={boundary:[],line:[],band:[]};
    let tested=0,active=0,compared=0;
    for(const box of search.values()){
      if(box.seed<o.minimum)continue;
      const set=groups(box,o);
      if(!set.some(g=>g.seed)) continue;
      const map=locate(box.rows,box);
      active++;
      for(const g of set){
        g.points=g.locs.map(l=>map.get(l));g.has=new Set(g.locs);
      }
      const push=(geometry,a,b)=>{
        const locs=b?new Set(a.locs.concat(b.locs)):a.has;
        const {place,country}=districtName(db,box,locs);
        const thumb=[];
        const sample=Array.from(locs);
        for(let i=0;i<sample.length;i+=max(1,ceil(sample.length/160))){
          const l=sample[i],p=map.get(l);
          thumb.push(round(50*p.x/o.radius),round(50*p.y/o.radius),+a.has.has(l)+(b&&b.has.has(l)?2:0));
        }
        pools[geometry.type].push({key:box.key,lon:box.lon,lat:box.lat,s:box.s,place,country,thumb,
          A:a.ids,B:b?.ids||[],n:a.locs.length,m:b?.locs.length||0,available:map.size,
          ...geometry,locs:Array.from(locs)});
      };
      const best={line:[],band:[]};
      for(const g of set)if(g.seed){
        tested++;
        const fit=trend(g.points,o.radius);
        if(fit)best[fit.type].push([fit,g]);
      }
      for(const list of Object.values(best))for(const [fit,g] of list.sort((a,b)=>b[0].score-a[0].score).slice(0,3))push(fit,g);
      if(map.size<2*o.minimum)continue;
      // Shortlist by distinct positions. A user constraint is applied to the
      // first group only, leaving every other mineral eligible on the other side.
      const keep=[];
      const choices=set.slice(0,24),seeds=set.filter(g=>g.seed).slice(0,24);
      for(const a of seeds){
        if(o.against==='neighbors'){
          // A local change can be important even without one uniform replacement
          // suite. Only use sites with a list at least as detailed as the seed.
          const pts=Array.from(map.values()).filter(p=>!a.has.has(p.l));
          if(pts.length<o.minimum)continue;
          const locs=pts.map(p=>p.l);
          const b={ids:[],points:pts,has:new Set(locs),locs};
          compared++;
          const p=contrast(a,b,o.radius,o.minimum,map.size);
          if(p)keep.push([{...p,neighbors:true},a,b]);
          continue;
        }
        for(const b of choices){
          if(a===b || (!o.require.length && set.indexOf(a)>set.indexOf(b)))continue;
          if(o.against==='core'){
            const match=sharedCore(a,b,o);
            if(!match)continue;
            compared++;
            const p=contrast(a,b,o.radius,o.minimum,map.size);
            if(p)keep.push([{...p,core:match.core},{...a,ids:match.A},{...b,ids:match.B}]);
            continue;
          }
          if(shared(a.ids,b.ids)>floor(o.k/2))continue;
          compared++;
          const p=contrast(a,b,o.radius,o.minimum,map.size);
          if(p)keep.push([p,a,b]);
        }
      }
      for(const [p,a,b] of keep.sort((a,b)=>b[0].score-a[0].score).slice(0,3)){
        if(p.core)Object.assign(p,depthCheck(p,o,a,b,p.core,map));
        push(p,a,b);
      }
    }
    const lists={};
    for(const type in pools){
      const keep=[],origins=new Set(),voted=new Map();
      for(const item of pools[type].sort((a,b)=>b.score-a.score)){
        if(origins.has(item.key))continue;
        const counts=new Map();
        for(const id of item.locs)for(const index of voted.get(id)||[])counts.set(index,(counts.get(index)||0)+1);
        if([...counts].some(([i,n])=>n>=.55*min(item.locs.length,keep[i].locs.length)))continue;
        for(const id of item.locs){
          if(!voted.has(id))voted.set(id,[]);
          voted.get(id).push(keep.length);
        }
        origins.add(item.key);keep.push(item);
        if(keep.length>=75)break;
      }
      lists[type]=keep.map(({locs,...r})=>r);
    }
    return {lists,tested,active,compared};
  }
  // A position votes only once. Classify records individually before folding
  // coincident positions, just as in the original district search.
  function districtPoints(db,selection,b,R){
    const o=selection.o;
    const titleOf=raw=>raw[1] && raw[1].toLowerCase()!=='unknown'?raw[1]:db.sources[raw[3]]+' '+raw[4];
    const project=projector(b.lon,b.lat),points=new Map();
    for(const r of selection.filtered){
      if(r.s!==b.s || Math.abs(r.lat-b.lat)>R/degree+.0001)continue;
      const [x,y]=project(r.lon,r.lat);
      const d=hypot(x,y);
      if(d>R+1e-8)continue;
      let p=points.get(r.l);
      if(!p){
        p={x,y,d,l:r.l,id:r.l,kind:4,label:titleOf(db.rows[r.i]),entries:[],keys:new Set(),qa:new Set(),qb:new Set()};
        points.set(r.l,p);
      }
      const k=+matches(r.ids,b.A)+2*+(!!b.B.length&&matches(r.ids,b.B));
      if(r.ids.length>=o.k && p.kind===4)p.kind=0;
      if(k){p.kind|=k;p.label=titleOf(db.rows[r.i]);}
      p.entries.push({...r,k});
      if(r.ids.length>=o.k)for(const id of r.ids){
        p.keys.add(id);
        if(k&1)p.qa.add(id);
        if(k&2)p.qb.add(id);
      }
    }
    if(b.neighbors)for(const p of points.values()){
      if(p.kind===0){
        p.kind=2;p.qb=p.keys;
        for(const r of p.entries)if(r.ids.length>=o.k)r.k=2;
      }
    }
    return points;
  }
  function siteKeys(p){
    return p.kind===1?p.qa:p.kind===2?p.qb:p.kind===0?p.keys:new Set();
  }
  // Keep the selected center and exact mineral sets. A new global search at
  // another radius would change the grid, the shortlist and the winning sets.
  function compareRadii(db,selection,b,radii,archive,lens=null,originals=null){
    const {o}=selection,boundary=b.type==='boundary';
    const positions=[...districtPoints(db,selection,b,max(...radii)).values()];
    const offset=o.near?hypot(...projector(b.lon,b.lat)(o.near.lon,o.near.lat)):0;
    const sites=positions.map(p=>({x:p.x,y:p.y,d:p.d,kind:p.kind,id:p.id,
      tagged:lens!==null&&(lens<0?!!originals?.tagged(p,b,o,lens):siteKeys(p).has(lens))}));
    const series=radii.map(radius=>{
      const points=positions.filter(p=>p.d<=radius+1e-8),counts=[0,0,0,0,0];
      for(const p of points)counts[p.kind]++;
      const group=(ids,bit)=>{
        const members=points.filter(p=>p.kind&bit).sort((a,b)=>a.l-b.l);
        return {ids,points:members,has:new Set(members.map(p=>p.l))};
      };
      const a=group(b.A,1),other=boundary?group(b.B,2):null;
      const result={radius,counts,clipped:!!o.near&&offset+radius>o.near.range+1e-8};
      const fit=boundary?contrast(a,other,radius,o.minimum,points.length-counts[4],result):
        counts[1]<o.minimum?reject(result,'few'):trend(a.points,radius,result);
      if(!fit)return result;
      result.fit=fit;
      const dot=fit.u*b.u+fit.v*b.v;
      result.angle=Math.acos(min(1,max(-1,boundary?dot:abs(dot))))/rad;
      if(b.core){
        const map=new Map();
        for(const p of points)if(p.kind!==4)map.set(p.l,{...p,records:p.entries.filter(r=>r.ids.length>=o.k)});
        result.depth=depthCheck(fit,{...o,radius},a,other,b.core,map).depth;
        result.audit=auditRole(db,points.flatMap(p=>p.entries),{...b,...fit},o,archive);
      }
      return result;
    });
    // A repeated fit with identical observations is not an extension. Require
    // added exclusive positions in every group, and keep direction meaningful.
    const original=series.find(r=>r.radius===o.radius);
    for(const r of series)r.wider=!!(original?.fit&&!original.audit?.fails&&
      r.radius>o.radius&&r.fit&&!r.clipped&&!r.audit?.fails&&r.angle<=20&&
      r.counts[1]>original.counts[1]&&(!boundary||r.counts[2]>original.counts[2]));
    return {sites,series};
  }
  function widerMatches(db,selection,candidates,radii,archive){
    const larger=radii.filter(r=>r>=selection.o.radius);
    return candidates.map(b=>compareRadii(db,selection,b,larger,archive).series.filter(r=>r.wider).map(r=>r.radius));
  }
  return {settings,filter,scan,districtPoints,siteKeys,compareRadii,widerMatches,auditRole,projector,inverse,trend,contrast,groups,windows,locate,matches,degree,wrap};
})();
if(typeof module!=='undefined')module.exports=Minerals;
