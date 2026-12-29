'use strict';
// Called by notes.test.cjs on the pinned public edition with its existing
// catalogue and the unmodified five-search visual replay.
const assert=require('node:assert/strict');
const A=require('./alignments.js'),E=require('./engine.js'),V=require('./comparison.js'),F=require('./notes.js');
module.exports=function check(db,src,notes,archive,replay){
  const find=A.create(E,V,F,db,src,notes);
  const grid=find.grid();
  // Spatial discovery finishes before we read the old shortlist.
  assert.ok(grid.rows.every(r=>!('overlap' in r)));
  assert.deepEqual(grid.stats,{windows:88197,tested:72256,records:167585,terms:4744,extra:4560});
  const past=find.audit(),{rows,stats}=past;
  assert.deepEqual(stats,{windows:892,covered:892,eligible:737,contributed:540,old:2189,tested:1039,terms:7326});
  const uid=r=>[r.preset,r.tab,r.index,r.key].join('/');
  const prior=new Map(replay.rows.map(r=>[uid(r),r.results.traced]));
  assert.equal(prior.size,2189);
  for(const r of rows){
    const before=prior.get(uid(r));
    assert.equal(!!before,r.gate==='prior');
    if(before){
      assert.deepEqual([before.state,before.total,before.listed,before.span,before.width],[r.type,r.total,r.listed,r.span,r.width]);
    }
    const d=find.detail(r,null,archive);
    const all=A.fit(E,d.sites.filter(p=>p.b>0),r);
    assert.deepEqual([all.state,all.n],[r.broader,r.full]);
    assert.equal(A.fit(E,d.sites.filter(p=>p.a>=0),r).state,r.background);
    assert.equal(d.sites.filter(p=>p.a>=0).length,r.total[0]+r.total[1]);
  }
  const spatial=r=>['line','band'].includes(r.state);
  assert.equal([...prior.values()].filter(spatial).length,193);
  const split=rs=>[rs.length,rs.filter(r=>r.type==='line').length,rs.filter(r=>r.type==='band').length];
  assert.deepEqual(split(rows),[281,97,184]);
  const missed=rows.filter(r=>r.gate!=='prior');
  assert.deepEqual(split(missed),[88,45,43]);
  assert.deepEqual(['few','equal','single'].map(k=>missed.filter(r=>r.gate===k).length),[82,5,1]);
  assert.equal(new Set(missed.map(r=>r.s+'/'+r.key+'/'+r.ids)).size,75);
  assert.equal(missed.filter(r=>r.sameFit).length,6);
  assert.equal(missed.filter(r=>!r.overlap).length,33);
  assert.equal(missed.filter(r=>['band','line'].includes(r.broader)).length,84);
  assert.equal(missed.filter(r=>r.retain===r.n).length,22);
  const special=r=>r.overlap===0&&r.retain===r.n&&!['line','band'].includes(r.background);
  const [smart]=missed.filter(special);
  assert.equal(missed.filter(special).length,1);
  assert.ok(smart.place.startsWith('Smart Mine'));
  assert.deepEqual([smart.mineral,smart.listed,smart.total,smart.unique,smart.full,smart.background],
    ['Muscovite',[4,7],[8,14],10,11,'wide']);
  assert.equal(rows.filter(r=>r.now==='equal').length,6);
  const equal=missed.filter(r=>r.gate==='equal');
  assert.equal(new Set(equal.map(r=>r.box)).size,4);
  assert.equal(equal.filter(r=>r.full===r.n&&r.background==='wide').length,2);
  const ca=rows.find(r=>r.place==='Jumper & Golden Rule Group'&&r.now==='equal');
  const {records,sites}=find.detail(ca);
  assert.deepEqual([ca.n,ca.full,ca.traces.length],[8,10,3]);
  assert.deepEqual(records.filter(r=>r.first<=0&&r.second>0).map(r=>r.name).sort(),['Alameda','Vulture']);
  const omit=(field,...codes)=>{
    const ids=new Set(records.filter(t=>codes.includes(t.code)).map(t=>t.id));
    return A.fit(E,sites.filter(p=>p[field]>0&&!ids.has(p.id)),ca);
  };
  const original=omit('a','10072448','10034614'),expanded=omit('b','10072448','10034614');
  assert.equal(original.state,'gap');assert.equal(expanded.state,'line');
  assert.equal(expanded.n,8);assert.equal(expanded.fit.width.toFixed(2),'0.86');
  assert.equal(omit('b','10072448').fit.width.toFixed(2),'0.82');

  find.coverage(grid);
  const kept=grid.rows.filter(r=>r.parent===null);
  assert.deepEqual(split(grid.rows),[6526,818,5708]);
  assert.deepEqual(split(kept),[4746,500,4246]);
  assert.equal(kept.filter(r=>r.key<0).length,688);
  const unseen=kept.filter(r=>r.overlap===0);
  assert.deepEqual(split(unseen),[520,77,443]);
  assert.equal(new Set(unseen.map(r=>r.key)).size,149);
  assert.equal(unseen.filter(r=>r.n===r.retain).length,68);
  assert.deepEqual(split(kept.filter(special)),[54,4,50]);
  for(const r of grid.rows){
    const d=find.detail(r,grid.settings,archive);
    assert.equal(new Set(r.ids).size,r.n);
    assert.equal(d.sites.length,r.available);
    assert.equal(A.fit(E,d.sites.filter(p=>p.a>0),r).state,r.type);
    assert.equal(A.fit(E,d.sites,r).state,r.background);
    if(r.key>=0)assert.equal(r.overlap,undefined);
    assert.ok(d.records.every(t=>t.fields.length||t.first===4||t.second===4));
    if(r.parent!==null){
      const other=grid.rows[r.parent];
      assert.equal(other.parent,null);
      assert.deepEqual([r.s,r.key],[other.s,other.key]);
      assert.ok(r.ids.filter(id=>other.ids.includes(id)).length>=.55*Math.min(r.n,other.n));
    }
  }
  const black=unseen.filter(r=>r.mineral==='Phlogopite'&&r.place.startsWith('Blacksburg Quarry')&&r.n===13);
  assert.equal(black.length,2);
  const [med,us]=['MED','MRDS'].map(s=>black.find(r=>db.sources[r.s]===s));
  const km=med.ids.map(id=>Math.min(...us.ids.map(other=>Math.hypot(...E.projector(...db.coords[id])(...db.coords[other])))));
  assert.equal(km.filter(v=>v<.025).length,12);
  const register=find.detail(us,grid.settings,archive);
  assert.equal(register.records.filter(t=>t.workId===391).length,12);
  assert.ok(register.records.every(t=>t.depth===1));
  const findCA=result=>result.rows.find(r=>r.box===ca.box&&r.key===ca.key);
  assert.equal(findCA(grid).n,10);
  assert.equal(findCA(find.grid({view:'filed'})).n,7);
  const hold=findCA(find.grid({view:'hold',k:3}));
  assert.deepEqual([hold.n,hold.type,hold.width.toFixed(2)],[7,'line','0.80']);
  console.log('Verified all worldwide fits, source overlap, 88 skipped fits, equal rates, short records and working omissions.');
};
