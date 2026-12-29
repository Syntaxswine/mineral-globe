'use strict';
// Exercise the same worker search as the public and offline interfaces.
const fs=require('node:fs'),z=require('node:zlib'),crypto=require('node:crypto');
const path=require('node:path'),assert=require('node:assert/strict');
const E=require('./engine.js'),adapt=require('./adapt.js'),Ori=require('./originals.js');
const L=require('./ladder.js'),F=require('./notes.js'),S=require('./sensitivity.js');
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
const survey=notes.survey(E,db,src);
const {total,mrds,covered,rows}=survey;
console.log('Survey',total,'MRDS',mrds,'with comments',covered);
const selected=categories=>rows.filter(r=>r.notes.some(([k])=>!categories||categories.includes(k)));
for(const fields of [['Geology'],['Geology','Deposit'],null]){
  const subset=selected(fields);
  const count=f=>new Set(subset.flatMap(f)).size;
  console.log(fields,subset.length,count(r=>r.code),count(r=>r.mineral),count(r=>r.examples.map(e=>e.i)));
}
const baseline=src.network==='39c6d88ba6fa856bc14112267292638eba2f4384bb1fc505f109eb8d593ce804';
if(baseline){
  assert.deepEqual([total,mrds,rows.length,selected(['Geology']).length,selected(['Geology','Deposit']).length],
    [2189,983,161,71,145]);
  assert.equal(rows.reduce((n,r)=>n+r.examples.length,0),372);
  assert.equal(new Set(rows.map(r=>r.code+'/'+r.mineral)).size,161);
  assert.equal(rows.filter(r=>r.reading.kind==='Exposure').length,5);
  assert.equal(rows.filter(r=>r.reading.kind==='Polished sections').length,1);
  assert.equal(survey.geology,955);
  const repeated=S.repeats(rows,([kind])=>kind==='Geology');
  const pairs=type=>new Set(repeated.filter(g=>g.type===type).flatMap(g=>[...g.codes].map(code=>g.mineral+code)));
  console.log('Repeated phrases and identical Geology comments',pairs('phrase').size,pairs('line').size);
  assert.equal(pairs('phrase').size,40);
  assert.equal(pairs('line').size,14);
}
for(const r of rows)assert.ok(!r.reading.blocked||['Reported absence','Different property'].includes(r.reading.kind));
function study(i,place,name,minerals,tab='band'){
  const selection=E.filter(db,survey.presets[i]),o=selection.o;
  const list=E.scan(db,selection).lists[tab];
  const b=list.find(b=>b.place===place&&b.A.length===minerals.length&&b.A.every(k=>minerals.includes(keys[k])));
  assert.ok(b,place);
  const points=E.districtPoints(db,selection,b,o.radius);
  const input=src.audit(points,b,o,-1-src.names.indexOf(name));
  notes.attach(input);
  const a=L.build(input,arc),state=S.fresh(),run=()=>S.calculate(L,a,state);
  const p=[...points.values()].map(({x,y,kind,id})=>({x,y,kind,id}));
  const fit=()=>S.refit(E,p,b,o,state.omit);
  assert.ok(fit().angle<.001);
  const original=run();
  for(const key of ['positions','separate','joint'])assert.deepEqual(original.after[key],a[key]);
  return {a,state,run,fit};
}
const values=s=>[...s.listed,...s.total];
if(baseline){
  const ak=study(1,'Cunningham','Jamesonite',['arsenopyrite','native_gold','stibnite']);
  assert.deepEqual(values(ak.a.joint),[1,0,6,6]);
  for(const r of ak.a.records)if(r.location?.level===1)ak.state.omit.add(r.id);
  assert.equal(ak.state.omit.size,4);
  const fit=ak.fit();
  console.log('Refit',fit.fit.type,fit.fit.span,fit.fit.width,fit.angle);
  assert.equal(fit.fit.type,'band');
  assert.ok(Math.abs(fit.angle-.29)<.01);
  assert.deepEqual(values(ak.run().after.positions),[3,2,24,53]);
  assert.deepEqual(values(ak.run().after.joint),[0,0,5,6]);
  ak.state.add.add('10097560');
  const trial=ak.run();
  assert.deepEqual(values(trial.trial.joint),[0,1,5,6]);
  assert.deepEqual(values(trial.after.joint),[0,0,5,6]);
  assert.deepEqual(values(ak.a.joint),[1,0,6,6]);
  for(const r of ak.a.records)ak.state.omit.add(r.id);
  assert.equal(ak.fit().reason,'few');
  assert.equal(ak.run().after.joint.gap,null);
  assert.equal(ak.run().applied.size,0);
  const id=study(2,'Constitution Mine','Ankerite',['siderite','sphalerite']);
  assert.deepEqual(values(id.a.separate),[8,2,17,16]);
  id.state.dependency='strictAnalogy';
  assert.equal(id.run().work.count,6);
  assert.deepEqual(values(id.run().after.separate),[2,1,11,15]);
  assert.equal(id.run().after.joint.gap,null);
  id.state.dependency='445';
  assert.equal(id.run().work.count,74);
  assert.deepEqual(values(id.run().after.separate),[1,0,3,5]);
  id.state.only=true;
  assert.deepEqual(values(id.run().after.separate),[2,2,5,5]);
  const chile=study(2,'Esperanza','Gypsum',['calcite','malachite']);
  chile.state.merge=true;
  console.log('Esperanza',values(chile.run().after.joint));
  assert.ok(S.canMerge(chile.a));
  assert.deepEqual(values(chile.run().after.joint),[12,8,17,12]);
  const second=study(2,'Nicolasa','Gypsum',['hematite','chrysocolla']);
  assert.equal(S.canMerge(second.a),false);
  assert.deepEqual(values(second.run().after.joint),[3,4,10,8]);
  const k=study(0,'Kennedy Mine','Ankerite',['quartz','pyrite','arsenopyrite'],'line');
  const lines=S.repeats(k.a.records).filter(g=>g.type==='line');
  assert.equal(lines.length,1);
  assert.equal(lines[0].length,3816);
  assert.equal(lines[0].codes.size,9);
  k.state.add=lines[0].codes;
  assert.deepEqual(values(k.run().after.positions),[2,1,12,23]);
  assert.deepEqual(values(k.run().trial.positions),[11,1,12,23]);
}
console.log('Verified candidate mentions, location exclusions, work and list controls, fixed-list trials.');
