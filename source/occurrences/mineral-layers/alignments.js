'use strict';
// A mineral enters the spatial test on its own. Group contrasts are used
// only to reconstruct the old shortlist and explain omissions afterwards.
const AlignmentSearch=(()=>{
  const defaults={radius:15,minimum:5,k:1,view:'traced'};
  function fit(E,points,o){
    const v={measure:true,n:points.length};
    if(points.length<o.minimum)v.reason='few';
    else v.fit=E.trend(points.slice().sort((a,b)=>a.id-b.id),o.radius,v);
    v.state=v.fit?.type||v.reason;
    return v;
  }
  function stability(E,pts,o){
    if(pts.length<=o.minimum)return 0;
    return pts.reduce((n,p)=>n+Number(!!E.trend(pts.filter(q=>q!==p),o.radius)),0);
  }
  // Greedy representatives use the existing 55% overlap rule within one
  // mineral and one source. Keep every suppressed window available for review.
  function rank(rows){
    rows.sort((a,b)=>b.score-a.score||b.n-a.n||a.key-b.key||a.box.localeCompare(b.box));
    const bins=new Map();
    for(const [i,r] of rows.entries()){
      r.i=i;
      const label=r.s+'/'+r.key,seen=new Map();
      if(!bins.has(label))bins.set(label,new Map());
      const bin=bins.get(label);
      r.parent=null;
      for(const id of r.ids)for(const index of bin.get(id)||[]){
        const n=(seen.get(index)||0)+1;
        seen.set(index,n);
        if(n>=.55*Math.min(r.n,rows[index].n)&&(r.parent===null||index<r.parent))r.parent=index;
      }
      if(r.parent!==null)continue;
      for(const id of r.ids){
        if(!bin.has(id))bin.set(id,[]);
        bin.get(id).push(i);
      }
    }
    return rows;
  }
  function create(E,V,F,db,src,notes){
    const name=key=>key<0?src.names[-key-1]:db.labels[key];
    const mrds=db.sources.indexOf('MRDS'),review=new Map(),seen=new Map();
    const all=E.filter(db,{scope:'all',strict:false,k:1});
    const bySource=db.sources.map(()=>[]);
    // Resolve only the reviewed MRDS record + mineral combinations through
    // the visual evidence rules. No free-text match on its own can add a point.
    for(const [code,term] of [...notes.tracedPairs(),...V.reviewedPairs()]){
      const key=-1-src.names.findIndex(n=>n.toLowerCase()===term);
      if(key>=0)continue;
      const a={source:'MRDS',mineral:name(key),records:[{code}]};
      notes.attach(a);
      const t=V.prepare(a,[],all.o).rows[0];
      if(!t.note&&!t.extra&&!t.summary)continue;
      if(!review.has(code))review.set(code,new Map());
      review.get(code).set(key,t);
    }
    for(const r of all.filtered){
      const code=db.rows[r.i][4];
      r.review=r.s===mrds?review.get(code):null;
      r.extra=src.keysFor(r,all.o);
      bySource[r.s].push(r);
    }
    for(const list of bySource)list.sort((a,b)=>a.lat-b.lat);
    function local(b){
      const list=bySource[b.s],points=new Map(),project=E.projector(b.lon,b.lat);
      const delta=b.radius/E.degree+.00001;
      let low=0,hi=list.length;
      while(low<hi){
        const mid=(low+hi)>>1;
        if(list[mid].lat<b.lat-delta)low=mid+1;else hi=mid;
      }
      for(let i=low;i<list.length&&list[i].lat<=b.lat+delta;i++){
        const r=list[i],[x,y]=project(r.lon,r.lat);
        if(Math.hypot(x,y)>b.radius+1e-8)continue;
        if(!points.has(r.l))points.set(r.l,{id:r.l,x,y,records:[]});
        points.get(r.l).records.push(r);
      }
      return points;
    }
    function positive(r,key,view){
      if(key>=0)return r.ids.includes(key)?1:0;
      if(!r.extra)return 0;
      const t=r.review?.get(key);
      if(view==='hold'&&t?.summary)return 0;
      if(r.extra.includes(key))return 1;
      return view!=='filed'&&(t?.extra||t?.note)?4:0;
    }
    function localTest(points,key,o){
      const kept=[];
      for(const p of points.values()){
        if(p.records.some(r=>r.ids.length>=o.k&&positive(r,key,o.view)))kept.push(p);
      }
      return fit(E,kept,o);
    }
    function shape(pts,geo,b,key,o){
      const ordered=pts.slice().sort((a,b)=>a.id-b.id);
      const {type,span,width,maxGap,score,u,v}=geo;
      return {key,mineral:name(key),s:b.s,box:b.key,lat:b.lat,lon:b.lon,radius:o.radius,minimum:o.minimum,
        ids:ordered.map(p=>p.id),n:pts.length,type,span,width,maxGap,score,
        bearing:(Math.atan2(u,v)*180/Math.PI+180)%180,
        thumb:ordered.flatMap(p=>[Math.round(50*p.x/o.radius),Math.round(50*p.y/o.radius),1]),
        retain:stability(E,ordered,o)};
    }
    let replay;
    function audit(){
      if(replay)return replay;
      const rows=[],presets=F.searchPresets();
      const stats={windows:0,covered:0,eligible:0,contributed:0,old:0,tested:0,terms:0};
      for(const [preset,settings] of presets.entries()){
        const sel=E.filter(db,settings),o=sel.o,lists=E.scan(db,sel).lists;
        for(const [tab,list] of Object.entries(lists))for(const [index,b] of list.entries()){
          stats.windows++;
          const points=E.districtPoints(db,sel,b,o.radius);
          const scores=src.assess(points,b,o);
          if(!scores)continue;
          stats.covered++;
          if(Math.min(...scores.checked)>=o.minimum)stats.eligible++;
          const potential=new Set();
          if(o.role!=='ore'&&b.s===mrds)for(const p of points.values())for(const r of p.entries){
            for(const key of review.get(db.rows[r.i][4])?.keys()||[])potential.add(key);
          }
          const terms=new Map(scores.rows.map(r=>[r.key,r]));
          for(const key of potential)if(!terms.has(key))terms.set(key,{key,n:[0,0],hits:[]});
          let allHere,background,contributed=false;
          const start=rows.length;
          for(const {key,n,hits} of terms.values()){
            stats.terms++;
            const gate=src.gate(scores.checked,n,o.minimum);
            const bin=b.s+'/'+key;
            if(gate==='prior'){
              stats.old++;
              if(!contributed){stats.contributed++;contributed=true;}
              if(!seen.has(bin))seen.set(bin,new Set());
              for(const hit of hits)seen.get(bin).add(hit.id);
            }
            if(n[0]+n[1]<o.minimum&&!potential.has(key))continue;
            const a=src.audit(points,b,o,key);
            notes.attach(a);
            const model=V.prepare(a,points,o),v=V.evaluate(E,model,'traced');
            const pts=[...v.positions.values()].filter(t=>t.n).map(t=>t.point);
            if(gate==='prior')for(const p of pts)seen.get(bin).add(p.id);
            if(v.n>=o.minimum)stats.tested++;
            if(!v.fit)continue;
            const broad=localTest(allHere??=local({...b,radius:o.radius}),key,{...o,k:1,view:'traced'});
            const names=new Set(a.records.filter(r=>r.listed).map(r=>r.family));
            const result=shape(pts,v.fit,b,key,o);
            background??=fit(E,[...v.positions.values()].map(q=>q.point),o).state;
            rows.push({...result,preset,index,tab,place:b.place,country:b.country,gate,background,
              now:src.gate(v.total,v.listed,o.minimum),listed:v.listed,total:v.total,filed:n,
              base:V.evaluate(E,model,'filed').state,broader:broad.state,full:broad.n,unique:names.size,
              a:b.A,b:b.B,eligible:[...v.positions.keys()],traces:[...v.positions].filter(([,p])=>p.n===4).map(([id])=>id),
              records:a.records.filter((r,i)=>['Listed','Traced'].includes(v.actions[i])).map(r=>r.code)});
          }
          for(let i=start;i<rows.length;i++)rows[i].contributed=contributed;
        }
      }
      const signature=r=>r.s+'/'+r.key+'/'+r.ids.join(',');
      const previous=new Set(rows.filter(r=>r.gate==='prior').map(signature));
      for(const r of rows){
        const old=seen.get(r.s+'/'+r.key);
        r.overlap=r.ids.filter(id=>old?.has(id)).length;
        r.sameFit=previous.has(signature(r));
      }
      replay={stats,rows:rank(rows),presets};
      return replay;
    }
    // This pass does not consult a district, a candidate shortlist, a group
    // label, or a rate difference. Every eligible mineral gets its own fit.
    function grid(settings={}){
      const o={...defaults,...settings};
      const boxes=E.windows(all.filtered,o),rows=[];
      const stats={windows:boxes.size,tested:0,records:0,terms:0,extra:0};
      const terms=new Set();
      for(const r of all.filtered)if(r.ids.length>=o.k){
        stats.records++;
        for(const k of r.ids)terms.add(k);
        for(const k of r.extra||[])if(positive(r,k,o.view))terms.add(k);
        for(const k of r.review?.keys()||[])if(positive(r,k,o.view))terms.add(k);
      }
      stats.terms=terms.size;stats.extra=[...terms].filter(k=>k<0).length;
      for(const box of boxes.values()){
        if(box.rows.length<o.minimum)continue;
        const locs=E.locate(box.rows,box);
        if(locs.size<o.minimum)continue;
        const bin=new Map();
        for(const p of locs.values()){
          p.id=p.l;
          const keys=new Set();
          for(const r of p.records){
            for(const key of r.ids)keys.add(key);
            for(const key of r.extra||[])if(positive(r,key,o.view))keys.add(key);
            for(const key of r.review?.keys()||[])if(positive(r,key,o.view))keys.add(key);
          }
          for(const key of keys){
            if(!bin.has(key))bin.set(key,[]);
            bin.get(key).push(p);
          }
        }
        let background;
        for(const [key,pts] of bin){
          if(pts.length<o.minimum)continue;
          stats.tested++;
          const geo=fit(E,pts,o).fit;
          if(!geo)continue;
          const nearest=pts.slice().sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y));
          const records=nearest.flatMap(p=>p.records.filter(r=>positive(r,key,o.view)).map(r=>db.rows[r.i]));
          const [,place,country]=records.find(r=>r[1]&&!/^(unknown|unnamed|unidentified)\b/i.test(r[1]))||records[0];
          background??=fit(E,[...locs.values()],o).state;
          rows.push({...shape(pts,geo,box,key,o),place,country,available:locs.size,background,
            traces:pts.filter(p=>p.records.some(r=>positive(r,key,o.view)===4)&&
              !p.records.some(r=>positive(r,key,o.view)===1)).map(p=>p.id)});
        }
      }
      return {rows:rank(rows),stats,settings:o};
    }
    function coverage(result){
      const {stats}=audit();
      for(const r of result.rows){
        if(r.key>=0)continue;
        const old=seen.get(r.s+'/'+r.key);
        r.overlap=r.ids.filter(id=>old?.has(id)).length;
      }
      result.old=stats.old;
      return result;
    }
    function detail(r,settings,archive){
      const historical=r.preset!=null,depth=historical?1:settings.k===1?3:1;
      const view=historical?'traced':settings.view;
      const points=local(r),sites=[],records=[];
      for(const p of points.values()){
        const {id,x,y}=p;
        let a=-1,b=-1;
        for(const row of p.records){
          const [,name,,,code,,idx,siteId]=db.rows[row.i];
          const n=positive(row,r.key,view);
          const first=historical?(r.eligible.includes(id)?(r.records.includes(code)?n:0):-1):
            row.ids.length>=settings.k?n:-1;
          const second=row.ids.length>=depth?n:-1;
          a=Math.max(a,first);b=Math.max(b,second);
          if(first<=0&&second<=0)continue;
          const ref=src.record(row,all.o),t=row.review?.get(r.key);
          const fields=r.key<0?ref?.terms.filter(t=>t.key===r.key&&t.eligible).map(t=>t.field):
            idx.map(j=>db.terms[j]).filter(t=>t[0]===r.key).map(t=>t[1]);
          const source=V.report({source:db.sources[r.s],mineral:r.mineral},{code});
          const work=r.s===mrds?archive?.rows[code]?.[1]:null;
          records.push({id,code,name,siteId,first,second,fields,row:ref?.row,work:work?archive.works[work]:null,workId:work,
            family:ref?.family,source,note:t?.r.reading?.label,url:t?.r.reading?.url,depth:row.ids.length});
        }
        if(a>=0||b>=0)sites.push({id,x,y,a,b});
      }
      const left=sites.filter(p=>p.a>0);
      if(left.length!==r.n||!left.every(p=>r.ids.includes(p.id)))throw Error('The supporting positions have changed. Run the search again.');
      return {sites,records,depth};
    }
    return {grid,audit,coverage,detail};
  }
  return {defaults,create,fit,stability,rank};
})();
if(typeof module!=='undefined')module.exports=AlignmentSearch;
