'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const E=require('./engine.js'),adapt=require('./adapt.js');
const root=path.resolve(__dirname,'../../..');
const o={...E.settings,minimum:4};
function points(pts){return pts.map(([x,y],l)=>({x,y,l}));}
function group(pts){return {points:pts,has:new Set(pts.map(p=>p.l))};}
const straight=points([[-6,0],[-3,0],[0,0],[3,0],[6,0]]);
const band=points([[-6,1.6],[-3,-1.6],[0,0],[3,-1.6],[6,1.6]]);
assert.equal(E.trend(straight,15).type,'line');
assert.equal(E.trend(band,15).type,'band');
assert.equal(E.trend(points([[-7,0],[-6,0],[5,0],[7,0]]),15),null);
assert.equal(E.trend(points([[-6,6],[6,6],[6,-6],[-6,-6]]),15),null);
const A=straight.map(p=>({...p,y:-1.5})),B=straight.map(p=>({...p,y:1.5,l:p.l+10}));
assert.equal(E.contrast(group(A),group(B),15,5,10).nearest,3);
assert.ok(!E.contrast(group(A),group(B.map(p=>({...p,y:10}))),15,4,10),'Empty gap');
assert.ok(!E.contrast(group(A),group(B.map(p=>({...p,y:-1.5}))),15,4,10),'Superposed groups');
assert.ok(!E.contrast(group(A),group(B.map(p=>({...p,y:.5}))),15,4,10),'Too close for the search radius');
assert.ok(!E.contrast(group(A),group(A),15,4,10),'Shared coordinates');
const shared={l:25,x:5,y:1};
const mixed=E.contrast(group(A.concat(shared)),group(B.concat(shared)),15,4,11);
assert.deepEqual([mixed.a,mixed.b,mixed.both],[5,5,1]);
const first=[0,1,2],other=[3,4,5],arr=Array.from({length:5},(_,l)=>({l,ids:first}));
const partial=arr.flatMap(p=>[{...p,ids:[0,1]},{...p,ids:[2]}]);
assert.deepEqual(E.groups({rows:partial},o),[],'Never assemble a triple across reports');
assert.deepEqual(E.groups({rows:arr.map(p=>({...p,l:0}))},o),[],'Duplicates');
assert.equal(E.groups({rows:arr.concat(arr)},o)[0].locs.length,5);
assert.equal(E.groups({rows:arr.concat(arr)}, {...o,require:[4]})[0].seed,false);
const tied=arr.map(p=>({...p,ids:[0,1,2,3]}));
assert.deepEqual(E.groups({rows:tied},{...o,require:[1,2,3]})[0].ids,[1,2,3]);
const record=(i,ids,s=0)=>[i,'site '+i,0,s,i,1,ids,'',0];
const db={keys:[0,1,2,3,4,5],terms:Array.from({length:6},(_,i)=>[i,'Ore','']),rows:[],coords:[]};
for(const [i,p] of [...A,...B].entries()){
  db.coords.push(E.inverse(179.999,60,p.x,p.y));
  db.rows.push(record(i,i<5?first:other));
  const [x,y]=E.projector(179.999,60)(...db.coords[i]);
  assert.ok(Math.hypot(p.x-x,p.y-y)<1e-7);
}
const result=opts=>E.scan(db,E.filter(db,{...o,...opts})).lists;
assert.ok(result({}).boundary.length>0,'The window crosses the antimeridian');
assert.equal(result({require:[4]}).boundary[0].A[1],4);
assert.equal(result({require:[1,4]}).boundary.length,0);
db.rows.slice(5).forEach(r=>r[3]=1);
assert.equal(result({}).boundary.length,0,'No cross-survey comparisons');
db.terms[2][2]='broad label';db.terms[3][1]='Gangue';
assert.equal(E.filter(db,{role:'ore'}).keys[3],0);
assert.equal(E.filter(db,{}).keys[2],0);
assert.equal(E.filter(db,{strict:false}).keys[2],5);

const nearby=E.filter(db,{...o,strict:false,near:{lon:-180,lat:60,range:4}});
assert.equal(nearby.filtered.length,6,'Globe center distance includes both sides of the date line');
const mock={records:[[0,1,[0,1,2]],[1,0,[1,2]]],terms:['a','b','c'].map(k=>[k,k,'Ore','']),
  sites:[[0,1,'A','UK','X','1']],extra:[[0,1,'B','UK','Y','2']],names:{X:'Test',Y:'Sample'},
  keys:['a','b','c'],labels:['A','B','C'],edition:'test'};
const adapted=adapt(mock);
assert.equal(adapted.rows.length,2);
assert.equal(adapted.coords.length,1);
assert.deepEqual(adapted.sourceNames,['Test','Sample']);
assert.deepEqual(E.filter(adapted,{}).keys,[1,1,1]);
assert.deepEqual(E.filter(adapted,{scope:'all'}).keys,[1,2,2]);
assert.throws(()=>adapt({...mock,records:[[0,0,[0,0]]]}),/Invalid mineral list/);
assert.throws(()=>adapt({...mock,keys:['a','b']}),/Unknown mineral key/);

// Validate against the network shipped by this checkout. No additional data files.
const read=file=>fs.readFileSync(path.join(root,file));
const manifest=JSON.parse(read('provenance.json'));
const html=read('index.html').toString('utf8');
const sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
assert.equal(sha(html),manifest.archive_sha256);
const parts={
  'catalog.gz':'const bytes=Uint8Array.from(atob("',
  'network.gz':'const networkPayload=()=>"'
};
function decode(id){
  const bytes=Buffer.from(html.split(parts[id])[1].split('"')[0],'base64');
  assert.equal(sha(bytes),manifest.payload_sha256[id]);
  return JSON.parse(z.gunzipSync(bytes));
}
const {sites,items}=decode('catalog.gz'),{records,terms,extra}=decode('network.gz');
const keys=Object.keys(items);
const real=adapt({records,terms,extra,sites,keys,labels:keys,names:{},edition:'Public'});
assert.equal(real.rows.length,manifest.network.records);
assert.equal(real.keys.length,manifest.network.minerals);
assert.equal(real.rows.reduce((n,r)=>n+r[6].length,0),manifest.network.members);
const counts={};
for(const row of real.rows){
  const src=real.sources[row[3]];
  counts[src]=(counts[src]||0)+1;
  if(row[5])assert.ok(!manifest.excluded_inventories.includes(src),'Local-only mine inventory in public data');
}
assert.deepEqual(counts,manifest.network.membership_records);
const full=E.filter(real,{scope:'all',strict:false});
assert.equal(full.filtered.length,real.rows.length);
assert.equal(full.sites,real.coords.length);
assert.equal(full.keys.filter(Boolean).length,real.keys.length);
const mine=E.filter(real,{}),scan=E.scan(real,mine),wins=E.windows(mine.filtered,mine.o);
for(const [type,results] of Object.entries(scan.lists)){
  assert.ok(results.length>0&&results.length<=75);
  for(const b of results){
    assert.equal(b.type,type);
    const box=wins.get(b.key);
    const project=E.projector(b.lon,b.lat);
    const expected=mine.filtered.filter(r=>r.s===b.s&&Math.abs(r.lat-b.lat)<mine.o.radius/E.degree+1e-7&&r.ids.length>=mine.o.k&&Math.hypot(...project(r.lon,r.lat))<=mine.o.radius+1e-8);
    assert.equal(box.rows.length,expected.length,'Window membership');
    const sites=ids=>new Set(expected.filter(r=>E.matches(r.ids,ids)).map(r=>r.l));
    const a=sites(b.A),c=b.B.length?sites(b.B):new Set();
    assert.equal(sites([]).size,b.available);
    assert.equal(a.size,b.n);assert.equal(c.size,b.m);
    assert.equal([...a].filter(i=>c.has(i)).length,b.both||0);
    if(type==='boundary')assert.ok(b.na/b.a>=.76&&b.nb/b.b>=.76);
    else assert.ok(b.width<=b.span/3 && (type==='line')===(b.width<=b.span/8));
  }
}
const vs=E.scan(real,E.filter(real,{against:'neighbors'})).lists.boundary;
assert.ok(vs.length);
for(const r of vs){
  const all=wins.get(r.key).rows;
  const a=new Set(all.filter(p=>E.matches(p.ids,r.A)).map(p=>p.l));
  const b=new Set(all.filter(p=>!a.has(p.l)).map(p=>p.l));
  assert.ok(r.neighbors);
  assert.equal(a.size,r.n);assert.equal(b.size,r.m);assert.equal(a.size+b.size,r.available);
}
console.log('Verified grouping, density gaps, geometry, sources, longitude wrap and all default results.');
console.log(real.rows.length+' records across '+real.keys.length+' layers. '+Object.entries(scan.lists).map(([type,l])=>l.length+' '+type).join(', ')+'.');

// The standard search deliberately rejects triplets with a shared pair.
// Place two parallel rows either side of the date line on one source.
const fixture=(blue,red)=>({...db,terms:db.keys.map(i=>[i,'Ore','']),
  rows:db.coords.map((p,i)=>record(i,i<5?blue:red))});
function splits(db,opts={}){return E.scan(db,E.filter(db,{...o,against:'core',...opts})).lists.boundary;}
const same=fixture([0,1,2],[0,1,3]);
assert.equal(splits(same,{against:'group'}).length,0);
const hit=splits(same)[0];
assert.deepEqual(hit.core,[0,1]);
assert.ok(hit.depth[0][3]);
assert.ok(!splits(fixture([0,1,2],[0,1,2])).length);
assert.ok(!splits(fixture([0,1,2],[0,1,2,3])).length,'Nested listings alone cannot establish a split');
assert.ok(!splits(fixture([0,1,2],[0,3,4])).length);
const thin=splits(fixture([0,1,2],[0,1,3,4]))[0];
assert.ok(thin&&!thin.depth.some(d=>d[3]),'No balanced class when all lengths differ');
const alias=splits(fixture([0,1,4,5],[2,3,4,5]),{require:[1,4,5]})[0];
assert.deepEqual(alias.core,[4,5]);
assert.ok(alias.A.includes(1));
const replicate={...same,rows:[...same.rows,...same.rows]};
assert.deepEqual(splits(replicate),splits(same));
same.rows.slice(5).forEach(r=>r[3]=1);
assert.equal(splits(same).length,0);
const candidates=splits(real,{minimum:5});
assert.ok(candidates.length);
for(const q of candidates){
  assert.deepEqual(q.core,q.A.filter(k=>q.B.includes(k)));
  assert.equal(q.core.length,2);
  const box=wins.get(q.key);
  const expected=ids=>new Set(box.rows.filter(r=>E.matches(r.ids,ids)).map(r=>r.l));
  const [u,v]=[expected(q.A),expected(q.B)];
  assert.equal(q.baseline,[...expected(q.core)].filter(k=>!u.has(k)&&!v.has(k)).length);
  for(const [k,n] of [[1,q.a],[2,q.b]])assert.equal(q.depth.reduce((s,d)=>s+d[k],0),n);
}
console.log('Shared pair',candidates.length,'equal length',candidates.filter(q=>q.depth.some(d=>d[3])).length);
console.log('First',JSON.stringify(candidates.slice(0,4).map(q=>[q.key,q.place,q.A.map(k=>keys[k]),q.B.map(k=>keys[k]),q.depth])));
const local=E.filter(real,{against:'core',radius:5});
const utah=E.scan(real,local).lists.boundary.find(r=>r.key==='0:2905:1156');
const cluster=E.windows(local.filtered,local.o).get(utah.key);
const check=E.auditRole(real,cluster.rows,utah,local.o,require('./other.json'));
assert.deepEqual([check.opposed,check.a,check.b,check.both,check.fails],[11,2,12,14,true]);
assert.equal(check.hits.find(h=>h.code==='10014906').row,14700);
assert.equal(E.auditRole(real,cluster.rows,utah,{role:'ore'},require('./other.json')),null);
const malachite=keys.indexOf('malachite');
const tx=E.filter(real,{near:{lon:-100.135,lat:33.708,range:125},source:real.sources.indexOf('MRDS'),
  country:real.countries.indexOf('United States'),k:1,radius:75,require:[malachite]});
const line=E.scan(real,tx).lists.line[0];
assert.ok(line&&line.A[0]===malachite&&line.span>80,'Texas example');

// The same centers, sources and mineral sets should reproduce the district at
// the starting radius without reranking it or changing the parent's filters.
const radii=[2,5,15,35,75,150],archive=require('./other.json');
function compareAt(selection,candidate){
  const {series,sites}=E.compareRadii(real,selection,candidate,radii,archive,candidate.A[0]);
  const ref=series.find(d=>d.radius===selection.o.radius);
  assert.equal(ref.fit.type,candidate.type);
  assert.ok(ref.angle<.001);
  assert.equal(ref.counts[1]+ref.counts[3],candidate.n);
  assert.equal(ref.counts[2]+ref.counts[3],candidate.m);
  assert.equal(ref.counts.slice(0,4).reduce((a,b)=>a+b,0),candidate.available);
  assert.deepEqual(ref.depth,candidate.depth);
  assert.equal(new Set(sites.map(p=>p.id)).size,sites.length);
  assert.ok(sites.every(p=>p.kind!==1||p.tagged));
  for(const [i,row] of series.entries()){
    assert.ok(!!row.fit!==!!row.reason);
    assert.deepEqual(row.counts,row.counts.map((_,k)=>sites.filter(p=>p.d<=row.radius+1e-8&&p.kind===k).length));
    if(i)assert.ok(row.counts.every((n,k)=>n>=series[i-1].counts[k]));
  }
  return series;
}
for(const list of Object.values(scan.lists))for(const r of list.slice(0,3))compareAt(mine,r);
const firstBoundary=scan.lists.boundary[0],summary=series=>series.map(r=>r.radius+' km '+(r.fit?.type||r.reason)+' ('+r.counts.join('/')+')').join(' · ');
console.log(firstBoundary.place,summary(compareAt(mine,firstBoundary)));
assert.deepEqual(compareAt(local,utah)[1].audit,check);
compareAt(E.filter(real,{against:'neighbors'}),vs[0]);
const texas=compareAt(tx,line);
assert.equal(texas[5].clipped,true);
assert.equal(texas[0].reason,'few');
console.log('Texas',summary(texas));
const repeated=fixture(first,other);
repeated.rows.push(record(2,first),record(2,other),record(0,other,1));
repeated.coords.push(E.inverse(179.999,60,0,0));
repeated.rows.push(record(10,[0,1]),record(10,[2]));
const fixed={type:'boundary',lon:179.999,lat:60,A:first,B:other,s:0,u:0,v:1};
const testSeries=E.compareRadii(repeated,E.filter(repeated,o),fixed,[2,15,35]).series;
assert.deepEqual(testSeries[1].counts,[0,4,5,1,1],'Coincident reports, mixed sources and short lists');
assert.equal(testSeries[1].fit.type,'boundary');
assert.equal(testSeries[2].reason,'close');

// A larger passing circle must add exclusive evidence on each side, stay
// aligned and remain within the search area before it affects list ordering.
const expansion=fixture(first,other);
expansion.coords=expansion.coords.map((_,i)=>E.inverse(fixed.lon,fixed.lat,i%5*3-6,i<5?-2.8:2.8));
const additionalPoint=(x,y,ids)=>{
  expansion.rows.push(record(expansion.coords.length,ids));
  expansion.coords.push(E.inverse(fixed.lon,fixed.lat,x,y));
};
const wide=(opts={},candidate=fixed)=>E.widerMatches(expansion,E.filter(expansion,{...o,...opts}),[candidate],[15,35],archive)[0];
assert.deepEqual(wide(),[],'The same points alone cannot earn a wider match');
additionalPoint(17,-2.8,first);
assert.deepEqual(wide(),[],'One-sided growth');
additionalPoint(17,2.8,other);
assert.deepEqual(wide(),[35]);
assert.deepEqual(wide({near:{lon:fixed.lon,lat:fixed.lat,range:25}}),[],'Clipped survey');
const turned=E.compareRadii(expansion,E.filter(expansion,o),{...fixed,u:1,v:0},[15,35],archive).series[1];
assert.ok(turned.fit&&turned.angle>89&&!turned.wider);
const extensions=E.widerMatches(real,mine,scan.lists.boundary,radii,archive);
assert.ok(extensions.some(list=>list.length>=2));
console.log('Wider matches',extensions.filter(list=>list.length).length,'of',extensions.length,'boundaries');

// The compressed index is limited to exact IDs in public source inventories.
const Originals=require('./originals.js'),packedOriginals=fs.readFileSync(path.join(__dirname,'missing.json.gz'));
const rawLists=JSON.parse(z.gunzipSync(packedOriginals));
assert.ok(html.includes(packedOriginals.toString('base64')),'Page embeds the checked source lists');
assert.match(rawLists.network,/^[a-f0-9]{64}$/);
const allowed=['MRDS','MED','VMS','pCu','sedCu','TAS','VIC'];
assert.deepEqual(Object.keys(rawLists.rows).sort(),allowed.slice().sort());
for(const src of allowed){
  const codes=real.rows.filter(r=>real.sources[r[3]]===src).map(r=>r[4]);
  assert.deepEqual(Object.keys(rawLists.rows[src]).sort(),codes.sort(),src+' coverage and boundary');
}
const original=Originals.create(real,rawLists);
const review=(b,sel=mine)=>original.assess(E.districtPoints(real,sel,b,sel.o.radius),b,sel.o);
const sourceName=r=>original.names[-r.key-1];
const virginia=scan.lists.boundary.find(r=>r.place==='Sarah Ellen Mine');
const report=review(virginia);
assert.deepEqual(report.checked,[24,8]);
const mineral=(r,k)=>r.rows.find(a=>sourceName(a)===k);
const pyrrhotite=mineral(report,'Pyrrhotite');
assert.deepEqual(pyrrhotite.n,[24,0]);
assert.equal(pyrrhotite.unique,14);
assert.equal(pyrrhotite.repeat,9);
assert.deepEqual(pyrrhotite.roles,['Ore']);
assert.deepEqual(mineral(report,'Muscovite').roles,['Gangue']);
assert.deepEqual(mineral(report,'Cubanite').n,[19,0]);
assert.ok(pyrrhotite.hits.some(h=>h.code==='10079992'&&h.row>0));
assert.ok(!report.rows.some(r=>keys.includes(sourceName(r).toLowerCase())));
const marked=E.compareRadii(real,mine,virginia,radii,archive,pyrrhotite.key,original);
assert.equal(marked.sites.filter(s=>s.d<=15&&s.tagged).length,24);
const allMissing=original.scan(E,mine,scan.lists);
const matches=mineral(allMissing,'Pyrrhotite').matches;
assert.equal(scan.lists[matches[0].tab][matches[0].index].key,virginia.key);
assert.ok(matches.length>1);
assert.ok(allMissing.rows.every(r=>r.matches.every(x=>Math.min(...x.checked)>=mine.o.minimum&&x.gap&&x.n[x.gap>0?0:1]>=2)));
assert.deepEqual(review(line,tx).rows,[]);
console.log('Missing minerals',allMissing.rows.length,'across',allMissing.eligible,'comparable results');

// Deliberately place unrelated, partial and repeated records on one coordinate.
// A site can only inherit from a complete row on its own side.
const dbase={keys:['pyrite'],labels:['Pyrite'],terms:[],sources:['MRDS','Case'],
  rows:['aa','bb','cc','dd','ee'].map(code=>[0,code,0,0,code])};
const rawTest={names:['Pyrrhotite','Muscovite','Pyrite'],fields:['Ore','Gangue','Other material'],
  terms:[[0,0,'Pyrrhotite'],[1,1,'Muscovite'],[0,2,'Pyrrhotite'],[2,0,'Pyrite'],[0,1,'Pyrrhotite']],
  rows:{MRDS:{aa:[2,1,0,4],bb:[3,2,1],cc:[4,3,2,3],dd:[5]}}};
const demo=Originals.create(dbase,rawTest),draft={s:0,type:'boundary'};
const rowAt=(i,k)=>({i,k,s:0,ids:[1,2,3]});
const position=(l,kind,...entries)=>({l,kind,entries});
const sample=new Map([
  [0,position(0,1,rowAt(0,1),rowAt(1,0))],
  [1,position(1,2,rowAt(2,2))],
  [2,position(2,3,rowAt(0,1),rowAt(1,2))],
  [3,position(3,4,rowAt(0,0))],
  [4,position(4,2,rowAt(4,2))],
  [5,position(5,0,rowAt(1,0))],
]);
const testCounts=demo.assess(sample,draft,o);
assert.deepEqual(testCounts.total,[1,2]);assert.deepEqual(testCounts.checked,[1,1]);
assert.equal(testCounts.rows.length,1);assert.deepEqual(testCounts.rows[0].n,[1,0]);
assert.equal(testCounts.rows[0].records,1);
assert.deepEqual(demo.assess(sample,draft,{...o,role:'ore'}).rows[0].roles,['Ore']);
assert.equal(demo.record(rowAt(2,2),o).terms[0].eligible,false);
assert.equal(demo.assess(sample,{s:1,type:'line'},o),null);
assert.equal(demo.tagged(sample.get(0),draft,o,-2),false);
const onLine=demo.assess(sample,{s:0,type:'line'},o);
assert.deepEqual(onLine.rows.find(r=>r.key===-2).n,[0,1]);
assert.equal(demo.assess(new Map([[0,sample.get(0)]]),draft,o).rows[0].gap,null);

// Stress the same source records under different counting units.
const ladder=require('./ladder.js'),packedLineage=fs.readFileSync(path.join(__dirname,'lineage.json.gz'));
const lineage=JSON.parse(z.gunzipSync(packedLineage));
assert.equal(lineage.network,rawLists.network);
assert.deepEqual(Object.keys(lineage.rows),Object.keys(rawLists.rows.MRDS));
assert.ok(html.includes(packedLineage.toString('base64')));
for(const src of allowed)for(const [,family] of Object.values(rawLists.rows[src])){
  assert.ok(rawLists.depths[family]?.every(n=>Number.isInteger(n)&&n>=0),src+' list size');
}
const vp=E.districtPoints(real,mine,virginia,15);
for(const [name,yes,n,local] of [['Pyrrhotite',14,3,3],['Muscovite',14,3,1],['Cubanite',9,2,0]]){
  const input=original.audit(vp,virginia,mine.o,mineral(report,name).key);
  const result=ladder.build(input,lineage);
  assert.ok(result.isSarah);
  assert.deepEqual(result.raw.total,[24,8]);
  assert.deepEqual(result.lists.total,[14,7]);
  assert.deepEqual(result.lists.listed,[yes,0]);
  assert.deepEqual(result.sources.total,[3,4]);
  assert.deepEqual(result.sources.joint,[15,7]);
  assert.deepEqual(result.sources.mixed,[name==='Cubanite'?2:0,0]);
  assert.deepEqual(result.reporters[0].count,[22,2]);
  assert.match(result.shared[0].label,/Wright & Raman/);
  assert.deepEqual(result.shared[0].count,[24,0]);
  assert.equal(result.shared[0].history,4);
  assert.deepEqual(result.matched.total,[3,3]);
  assert.deepEqual(result.matched.listed,[n,0]);
  assert.deepEqual(result.matched.excluded,[11,4]);
  assert.equal(result.matched.strata.length,3);
  assert.deepEqual(result.separate.total,[0,0]);
  assert.equal(result.separate.gap,null);
  assert.equal(result.local.gap,null);
  assert.deepEqual(result.local.total,[local,0]);
  assert.deepEqual(result.local.unknown,[24-local,8]);
  const at=code=>result.records.find(r=>r.code===code);
  const sarah=at('10079992');
  assert.match(sarah.mirror,/mindat.org/);
  assert.equal(sarah.observation,null);
  assert.equal(sarah.repeats,9);
  assert.equal(at('10080124').observation?.kind==='Microprobe analysis',name==='Pyrrhotite');
  assert.ok(result.records.every(r=>!r.observation||!r.side&&r.listed&&!r.mirror));
  assert.throws(()=>ladder.build(input,{network:'unknown'}),/another edition/);
  assert.ok(!ladder.build({...input,records:input.records.slice(1)},lineage).isSarah);
}
// Match the position counts to every member of the original default scan,
// including lines and bands. Their comparison side uses kind 0.
let checkedLadders=0;
const perPattern=new Map();
for(const bucket of allMissing.rows)for(const row of bucket.matches){
  const b=scan.lists[row.tab][row.index];
  if(!perPattern.has(b))perPattern.set(b,E.districtPoints(real,mine,b,mine.o.radius));
  const a=ladder.build(original.audit(perPattern.get(b),b,mine.o,row.key),lineage);
  assert.deepEqual(a.positions.total,row.checked);
  assert.deepEqual(a.positions.listed,row.n);
  for(const stage of [a.raw,a.lists,a.sources,a.matched,a.separate].filter(Boolean)){
    assert.equal(stage.gap===null,!stage.total.every(Boolean));
    assert.ok(stage.listed.every((value,i)=>value<=stage.total[i]));
  }
  checkedLadders++;
}
console.log('Verified evidence ladders for',checkedLadders,'comparisons');
rawTest.depths=[null,[3,2],[1,1],[2,1]];
const input=demo.audit(sample,draft,o,-1);
assert.deepEqual(input.skipped,{outside:2,shared:2,partial:1,extra:1});
assert.deepEqual(input.records.map(r=>r.other),[[2,1],[2,1]],'Both primary roles, never other material');
const fake={rows:{aa:['A',0],cc:['A',0]},works:[],reporters:[]};
const clean=ladder.build(input,fake);
assert.deepEqual(clean.separate.total,[1,1]);
assert.equal(clean.separate.gap,100);
assert.equal(clean.sources.gap,null);
assert.deepEqual(clean.sources.unknown,[1,1]);
const conflict=ladder.build({...input,records:input.records.concat({...input.records[0],code:'dd'})},
  {...fake,rows:{...fake.rows,dd:['B',0]}});
assert.deepEqual(conflict.raw.total,[2,1]);
assert.deepEqual(conflict.positions.total,[1,1]);
assert.deepEqual(conflict.lists.total,[1,1]);
assert.equal(conflict.matched.gap,null);
const cross=ladder.build({...input,source:'VMS',records:input.records.map((r,i)=>({...r,code:i?'10079992':'10080124'}))},lineage);
assert.ok(cross.records.every(r=>!r.mirror&&!r.observation));
assert.equal(cross.separate,null);
assert.equal(cross.sources.gap,null);
assert.equal(cross.matched.gap,100);
assert.equal(ladder.build({...input,records:[input.records[0]]},fake).raw.gap,null);

const bundle=require('./bundle.cjs');
assert.throws(()=>bundle(''),/atlas hook/);
assert.throws(()=>bundle(html+html),/atlas hook/);
assert.equal(html.split('const mineralLayers=(()=>{').length,2,'Public page must install Mineral Layers exactly once');
assert.ok(html.includes("launch.id='mineralLayersOpen'"),'Missing Mineral Layers control');
assert.throws(()=>bundle(html),/already installed/);
if(process.argv.includes('--compare-preview')){
  assert.equal(sha(read('Mineral-Layers-preview.html')),sha(html),'Preview differs from the normal page');
}
console.log('Verified clean build, public edition, template checks, and Texas shortcut.');
