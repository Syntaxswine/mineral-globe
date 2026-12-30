'use strict';
// Exercise the same worker search as the public and offline interfaces.
const fs=require('node:fs'),z=require('node:zlib'),crypto=require('node:crypto');
const path=require('node:path'),assert=require('node:assert/strict');
const E=require('./engine.js'),adapt=require('./adapt.js'),Ori=require('./originals.js');
const L=require('./ladder.js'),F=require('./notes.js'),S=require('./sensitivity.js');
const V=require('./comparison.js');
const root=path.resolve(__dirname,'../../..');
const m=JSON.parse(fs.readFileSync(path.join(root,'provenance.json')));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
function unpack(label,marker){
  const data=Buffer.from(html.split(marker)[1].split('"')[0],'base64');
  assert.equal(crypto.createHash('sha256').update(data).digest('hex'),m.payload_sha256[label+'.gz']);
  return JSON.parse(z.gunzipSync(data));
}
const {sites,items}=unpack('catalog','const bytes=Uint8Array.from(atob("');
const {records,terms,extra}=unpack('network','const networkPayload=()=>"');
const keys=Object.keys(items);
const db=adapt({records,terms,extra,sites,keys,labels:keys,names:{},edition:'Public'});
const index=file=>JSON.parse(z.gunzipSync(fs.readFileSync(path.join(__dirname,file+'.json.gz'))));
const src=Ori.create(db,index('missing')),arc=index('lineage'),raw=index('notes');
assert.throws(()=>F.create(raw,'invalid'),/another network/);
const notes=F.create(raw,src.network);
const A=require('./alignments.js');
const search=A.create(E,V,F,db,src,notes);
const grid=search.coverage(search.grid());
const selected=grid.rows.filter(r=>r.parent===null&&r.overlap===0&&r.retain===r.n&&!['line','band'].includes(r.background));
assert.equal(selected.length,54);
// Match distinct positions, never pooled lists. Prefer short edges and prove
// maximum cardinality by augmenting paths. This is not a minimum-cost match.
function match(edges){
  const adj=new Map(),right=new Map();
  for(const e of edges.slice().sort((a,b)=>a.km-b.km||a.p.site-b.p.site||a.q.site-b.q.site)){
    if(!adj.has(e.p.id))adj.set(e.p.id,[]);
    adj.get(e.p.id).push(e);
  }
  function add(i,seen){
    for(const e of adj.get(i)){
      const j=e.q.id;
      if(seen.has(j))continue;
      seen.add(j);
      if(!right.has(j)||add(right.get(j).p.id,seen)){right.set(j,e);return true;}
    }
    return false;
  }
  for(const i of adj.keys())add(i,new Set());
  return [...right.values()].sort((a,b)=>a.km-b.km);
}

const places=new Map(),all=E.filter(db,{scope:'all',strict:false,k:1});
for(const row of all.filtered){
  if(!places.has(row.l))places.set(row.l,[]);
  places.get(row.l).push(row);
}
const selections=[]
const results=[],audit=[],edgesOut=[],rawEdges=[],amendments=[];
// Each trial changes a single record in an already selected window. Never
// feed it to the ranking or silently alter a catalogue or a mineral ID.
const tests={
  L01:['49632',true,'Skripeland 1 · entry 39 names zircon'],
  L02:['201233',false,'MH150 · withhold tentative pentlandite'],
  L06:['189636',false,'Ertveit 4 · withhold untyped monazite for species sensitivity'],
  L34:['189452',true,'Landås 1 · test historical spessartite as modern spessartine']
};
// Columns through GEM feature number are scalar values. The final source
// name can contain punctuation and is left in the downloadable register.
const context=new Map();
if(!process.argv.includes('--records')){
  for(const line of fs.readFileSync(path.join(root,'Vugg-Overprint-context.csv'),'utf8').trim().split(/\r?\n/).slice(1)){
    const [tag,s,code,row,size,hash,y,x,rock,km,gem]=line.split(',');
    const key=[tag,s,code,row].join('/');
    assert(!context.has(key)&&/^[a-f0-9]{64}$/.test(hash));
    context.set(key,{size:+size,hash,rock:+rock,km:km===''?null:+km,gem});
  }
}
const pack=(v)=>[v.code,v.row,v.site,v.family,v.xy,v.core,v.name];
const round=x=>Number(x.toFixed(3));
for(const [i,r] of selected.entries()){
  const d=search.detail(r,grid.settings,arc);
  const tag='L'+String(i+1).padStart(2,'0'),source=db.sources[r.s];
  const pos=d.sites.filter(p=>p.a>0),control=d.sites.filter(p=>!p.a);
  const byId=new Map(),hits=[],other=[];
  for(const p of d.sites){
    const members=places.get(p.id).filter(q=>q.s===r.s);
    const rows=members.map(q=>{
      const f=src.record(q,all.o);
      const [,name,,,code,,idx,site]=db.rows[q.i];
      const core=idx.filter(j=>!db.terms[j][2]).map(j=>keys[db.terms[j][0]]).sort();
      const terms=f?.terms.filter(t=>t.key===r.key)||[];
      const ref=source==='MRDS'?arc.rows[code]?.[1]:null;
      return {id:p.id,code,site,name,core,xy:db.coords[p.id],mapped:q.ids.length,ref,
        p,row:f?.row,family:f?.family,listed:terms.some(t=>t.eligible),roles:terms.map(t=>t.field)};
    });
    // Do not use a solitary other-material mention, or an unindexed list, as a control.
    const safe=rows.every(t=>t.row&&!t.roles.length);
    byId.set(p.id,rows);
    assert.equal(rows.some(t=>t.listed),p.a>0);
    for(const t of rows){
      t.raw=context.get([tag,source,t.code,t.row].join('/'));
      if(!process.argv.includes('--records'))assert(t.raw);
      if(t.listed)hits.push(t);else if(safe)other.push(t);
      audit.push([tag,r.box,r.mineral,source,t.code,t.row,t.site,p.id,t.name,...t.xy,
        t.listed?'listed':safe?'unlisted':'held',t.roles.join('|'),t.mapped,t.core.join('|'),t.family,t.ref||'']);
    }
  }
  const candidates=[];
  for(const p of hits)for(const q of other){
    const km=Math.hypot(p.p.x-q.p.x,p.p.y-q.p.y);
    if(km>5||p.core.length<2||q.core.length<2)continue;
    const shared=p.core.filter(k=>q.core.includes(k));
    if(shared.length<2)continue;
    const exact=shared.length===p.core.length&&shared.length===q.core.length;
    if(!exact&&shared.length/(p.core.length+q.core.length-shared.length)<2/3)continue;
    candidates.push({p,q,km,shared,exact});
  }
  if(process.argv.includes('--records'))continue;
  const filed=candidates.filter(e=>e.exact&&e.p.raw.hash===e.q.raw.hash);
  const pairs=match(candidates.filter(e=>e.exact)),loose=match(candidates),full=match(filed);
  for(const {p,q,km} of filed)rawEdges.push([tag,source,p.code,q.code,round(km),p.raw.size,p.raw.hash]);
  for(const [method,list] of [['exact',pairs],['relaxed',loose],['original',full]]){
    selections.push({tag,source,method,list,edges:method==='original'?filed:method==='exact'?candidates.filter(e=>e.exact):candidates})
    assert.equal(new Set(list.map(e=>e.p.id)).size,list.length);
    assert.equal(new Set(list.map(e=>e.q.id)).size,list.length);
    for(const {p,q,km,shared} of list)edgesOut.push([tag,method,source,p.code,p.row,q.code,q.row,
      round(km),shared.join('|'),p.core.join('|'),q.core.join('|'),p.ref&&p.ref===q.ref?'shared first citation':'']);
  }
  const fit=a=>A.fit(E,a,r).state;
  const richer=d.sites.filter(p=>p.b>0);
  const family=new Map();
  for(const t of hits)family.set(t.family,(family.get(t.family)||0)+1);
  const repeated=Math.max(...family.values());
  const removals=[...family.keys()].filter(k=>family.get(k)>1);
  const lost=removals.filter(k=>!['line','band'].includes(fit(pos.filter(p=>byId.get(p.id).some(t=>t.listed&&t.family!==k)))));
  const fixed=pos.filter(p=>byId.get(p.id).some(t=>t.listed&&t.core.length>=2));
  const pool=pos.concat(control),atSize=pool.map(p=>Math.max(...byId.get(p.id).map(t=>t.mapped)));
  const strata=new Map();
  for(const [j,p]of pool.entries()){
    const k=atSize[j];
    if(!strata.has(k))strata.set(k,{n:0,points:[]});
    const s=strata.get(k);s.points.push(p);if(p.a>0)s.n++;
  }
  const movable=[...strata.values()].filter(s=>s.points.length>s.n&&s.n>0).reduce((n,s)=>n+s.n,0);
  // Fixed circle, labels shuffled within maximum mapped list length. A
  // descriptive sensitivity check on selected shapes, not a discovery p-value.
  let seed=203704+i,narrow=0;
  function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;}
  for(let run=0;run<999;run++){
    const pts=[];
    for(const {n,points} of strata.values()){
      const a=points.slice();
      for(let k=0;k<n;k++){
        const j=k+Math.floor(rand()*(a.length-k));
        [a[k],a[j]]=[a[j],a[k]];pts.push(a[k]);
      }
    }
    const f=A.fit(E,pts,r).fit;
    if(f&&f.width/f.span<=r.width/r.span+1e-10)narrow++;
  }
  const link=e=>[pack(e.p),pack(e.q),round(e.km)],paired=pairs.map(link);
  let trial=null;
  if(tests[tag]){
    const [code,add,reason]=tests[tag];
    const t=byCode(code);
    function byCode(key){
      const found=[...hits,...other].filter(v=>String(v.code)===key);
      assert.equal(found.length,1);return found[0];
    }
    assert.equal(t.listed,!add);
    const sample=add?[...pos,t.p]:pos.filter(p=>p.id!==t.id||hits.some(v=>v.id===p.id&&v!==t));
    const adjusted=A.fit(E,sample,r);
    trial={code,add,reason,n:sample.length,state:adjusted.state,
      span:round(adjusted.dimensions.span),width:round(adjusted.dimensions.width)};
    amendments.push([tag,r.mineral,code,add?'add':'withhold',reason,r.n,r.type,round(r.span),round(r.width),
      trial.n,trial.state,trial.span,trial.width]);
  }
  const trials={};
  for(const distance of [1,2,5]){
    trials[distance]=[filed,candidates.filter(e=>e.exact),candidates].map(group=>
      match(group.filter(e=>e.km<=distance)).map(link));
  }
  const close=hits.filter(t=>t.raw.km!==null).sort((a,b)=>a.raw.km-b.raw.km);
  const faultN=new Set(close.map(t=>t.id)).size;
  const nearest=faultN?[close[0].raw.km,close[0].raw.gem,close[0].code]:null;
  const rocks=[...new Set(hits.map(t=>t.raw.rock))].sort((a,b)=>a-b);
  const sharedSource=full.filter(e=>e.p.ref&&e.p.ref===e.q.ref).length;
  results.push({tag,source,box:r.box,mineral:r.mineral,name:r.place,lon:r.lon,lat:r.lat,n:r.n,total:pool.length,
    type:r.type,span:round(r.span),width:round(r.width),bearing:round(r.bearing),richer:richer.length,refit:fit(richer),
    cores:fixed.length,families:family.size,repeat:repeated,tested:removals.length,lost,references:new Set(hits.map(t=>t.ref).filter(Boolean)).size,
    movable,narrow,matched:pairs.length,relaxed:loose.length,paired,other:loose.filter(e=>!e.exact).map(e=>[pack(e.p),pack(e.q),round(e.km)]),
    raw:full.map(link),rawEdges:filed.length,sharedSource,faultN,nearest,rocks,trials,
    trial,positions:pos.map(p=>db.coords[p.id]),ids:r.ids});
}
function csv(columns,rows){
  const quote=x=>'"'+String(x??'').replaceAll('"','""')+'"';
  return [columns,...rows].map(r=>r.map(quote).join(',')+'\n').join('');
}
function emit(name,body){
  const f=path.join(root,name);
  if(process.argv.includes('--write'))fs.writeFileSync(f,body);
  else assert.equal(fs.readFileSync(f,'utf8')===body,true,'Review changed '+name);
}
emit('Vugg-Overprint-records.csv',csv(('candidate window mineral source code original_row atlas_id position name longitude latitude evidence fields mapped_count strict_mapped_list list_family reference_id').split(' '),audit));
if(process.argv.includes('--records'))process.exit(0);
assert.equal(audit.length,context.size);
assert.equal(amendments.length,4);
emit('Vugg-Overprint-trials.csv',csv(('candidate mineral med_code action reason positions original span_km width_km trial_positions trial trial_span_km trial_width_km').split(' '),amendments));
emit('Vugg-Overprint-original.csv',csv(('candidate source listed_code unlisted_code km remaining_terms remaining_sha256').split(' '),rawEdges));
emit('Vugg-Overprint-pairs.csv',csv(('candidate match source listed_code listed_row unlisted_code unlisted_row km shared listed_core unlisted_core warning').split(' '),edgesOut));
emit('source/occurrences/mineral-layers/screen.json',JSON.stringify(results)+'\n');
// Recheck the fixed 5 km selections and then allow alternative matches.
// Positions are global catalogue IDs. The same two places can swap roles across targets.
function rerun(){
 const rows=[]
 for(const method of ['original','exact','relaxed']){
  const lists=selections.filter(r=>r.method===method)
  assert.equal(lists.length,54)
  function users(key){
   const by=new Map()
   for(const t of lists)for(const {p,q} of t[key])for(const id of [p.id,q.id]){
    if(!by.has(id))by.set(id,new Set())
    by.get(id).add(t.tag)
   }
   return by
  }
  const chosen=users('list'),possible=users('edges')
  const pair=e=>e.p.code+'/'+e.q.code
  const shared=by=>({p,q})=>by.get(p.id).size===1&&by.get(q.id).size===1
  for(const t of lists){
   const other=e=>[e.p.id,e.q.id].every(i=>!chosen.has(i)||[...chosen.get(i)].every(k=>k===t.tag))
   const fixed=t.list.filter(shared(chosen))
   const rematch=match(t.edges.filter(other))
   const unique=match(t.edges.filter(shared(possible)))
   assert.ok(unique.length<=rematch.length&&rematch.length>=fixed.length&&rematch.length<=t.list.length)
   rows.push([t.tag,method,t.source,t.edges.length,t.list.length,fixed.length,rematch.length,unique.length,
    ...[t.list,fixed,rematch,unique].map(v=>v.map(pair).join('|'))])
  }
  const group=rows.filter(r=>r[1]===method)
  console.log(method,'cases/pairs · selected, retained, rematched, exclusive',...[4,5,6,7].map(i=>group.filter(r=>r[i]).length+'/'+group.reduce((s,r)=>s+r[i],0)))
 }
 const name='Vugg-Overprint-rematch.csv'
 const body=csv('candidate rule source eligible_edges selected retained rematched exclusive selected_ids retained_ids rematched_ids exclusive_ids'.split(' '),rows)
 if(process.argv.includes('--write-rematch'))fs.writeFileSync(path.join(root,name),body)
 else emit(name,body)
}
rerun()
console.log('Replayed',results.length,'fits,',audit.length,'record checks,',edgesOut.length,'matched rows across three trials');
