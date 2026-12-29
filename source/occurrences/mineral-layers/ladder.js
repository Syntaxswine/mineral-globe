'use strict';
// Each view re-counts the same eligible records. A work, list, or reporter
// describes a dependency, never the number of independent observations.
const EvidenceLadder=(()=>{
  const gossan='https://pubs.usgs.gov/of/1978/1068/report.pdf#page=';
  const survey='https://pubs.usgs.gov/of/1948/0003/report.pdf#page=';
  const weed='https://pubs.usgs.gov/bul/0455/report.pdf#page=';
  // Page checks require the precise source, record ID, term and field. No
  // geographic inheritance, alias lookup, or credit for a second catalogue.
  const observations=[
    ['MRDS','10080124','Pyrrhotite','Ore','Microprobe analysis',
      'Two analyses of Gossan Howard pyrrhotite. The specimen count is unresolved.','Table 4 · p. 68',gossan+'71'],
    ['MRDS','10079974','Pyrrhotite','Ore','Exposed ore',
      'The field guide describes a lens of massive pyrrhotite in the Betty Baker pit.','Stop 16 · p. 98',gossan+'101'],
    ['MRDS','10106169','Pyrrhotite','Ore','Dump samples',
      'Weed identified pyrrhotite in material on the Cranberry dumps. The underground level is unknown.','Weed · p. 123',weed+'128'],
    ['MRDS','10106170','Muscovite','Gangue','Published sample attribution',
      'The guide cites earlier dating of ore-zone muscovite from Iron Ridge. This is a secondary account of a named sample.','Guidebook · p. 65',gossan+'68']
  ];
  const caseIDs=[
    '10076212 10079971 10079973 10079974 10079975 10079976 10079977 10079979 10079981 10079982 10079985 10079986 10079988 10079989 10079990 10079992 10079995 10079996 10079997 10080124 10106168 10106169 10106170 10106171',
    '10067278 10067300 10080246 10080250 10080260 10088538 10100238 10106180'
  ];
  const reviewed=['Pyrrhotite','Muscovite','Cubanite'];
  function group(rows,key){
    const result=new Map();
    for(const r of rows){
      const id=key(r);
      if(!id)continue;
      if(!result.has(id))result.set(id,[]);
      result.get(id).push(r);
    }
    return [...result.values()];
  }
  const some=members=>members.some(r=>r.listed);
  const mixed=members=>some(members)&&members.some(r=>!r.listed);
  function tally(sides){
    const total=sides.map(side=>side.length);
    const listed=sides.map(side=>side.filter(r=>r.listed).length);
    const gap=total.every(Boolean)?100*(listed[0]/total[0]-listed[1]/total[1]):null;
    return {total,listed,gap};
  }
  // Require a counterpart in the same grade, field lengths AND first work.
  // One eligible list still counts once per side, even with several links.
  function joint(records){
    const key=r=>r.strictMatch&&r.first?r.strict+'|'+r.first:'';
    const sides=[0,1].map(i=>records.filter(r=>r.side===i));
    const keys=sides.map(rows=>new Set(rows.map(key).filter(Boolean)));
    for(const r of records)r.jointMatch=keys[1-r.side].has(key(r));
    return tally(sides.map(rows=>group(rows.filter(r=>r.jointMatch),r=>r.family).map(g=>({listed:some(g)}))));
  }
  function build(input,archive){
    const {source,mineral,skipped}=input,us=source==='MRDS';
    if(us&&archive?.network!==input.network)throw Error('The reference index belongs to another edition.');
    const records=input.records.map(row=>{
      const [grade,first,reporter,month,mention,...refs]=us?archive?.rows[row.code]||[]:[];
      const obs=observations.find(([src,code,name,field])=>source===src&&row.code===code&&
        mineral===name&&row.listed&&row.fields.includes(field));
      const observation=obs?{kind:obs[4],note:obs[5],label:obs[6],url:obs[7]}:null;
      const sarah=us&&row.code==='10079992'&&row.listed&&reviewed.includes(mineral);
      return {...row,grade,first,reporter,month,mention,refs,observation,
        author:reporter?archive.reporters[reporter]:'',
        mirror:sarah?'https://www.mindat.org/loc-103420.html':'',segment:sarah?survey+'16':''};
    });
    const sides=[0,1].map(i=>records.filter(r=>r.side===i));
    const raw=tally(sides),positions=tally(sides.map(s=>group(s,r=>r.id+1).map(g=>({listed:some(g)}))));
    const families=sides.map(s=>group(s,r=>r.family).map(g=>{
      const grades=new Set(g.map(r=>r.grade)),r=g[0];
      const gradeOK=!us||(grades.size===1&&!!r.grade);
      const sized=!!r.other&&r.other.every(x=>x>=0)&&!mixed(g);
      const size=sized?r.other[0]+r.other[1]:null;
      const key=gradeOK&&sized?(us?r.grade+' · ':'')+size:'';
      const strict=us&&key?r.grade+' · '+r.other.join(' / '):'';
      for(const item of g)Object.assign(item,{repeats:g.length,key,strict});
      return {listed:some(g),key,strict,rows:g};
    }));
    // Membership is by common strata. Never pair arbitrary members of an
    // uneven stratum, or use an unknown grade as a matching grade.
    function match(field){
      const keys=families.map(side=>new Set(side.map(r=>r[field]).filter(Boolean)));
      const common=[...keys[0]].filter(k=>keys[1].has(k)).sort();
      const allowed=new Set(common);
      const kept=families.map(s=>s.filter(f=>allowed.has(f[field])));
      const excluded=families.map((side,j)=>side.length-kept[j].length);
      const unknown=families.map(s=>s.filter(f=>!f[field]).length);
      for(const r of records)r[field+'Match']=allowed.has(r[field]);
      const strata=common.map(key=>({key,sides:kept.map(s=>s.filter(f=>f[field]===key)
        .map(f=>f.rows.map(r=>r.code)))}));
      return {...tally(kept),excluded,unknown,strata};
    }
    const lists={...tally(families),unknown:sides.map(s=>s.filter(r=>!r.family).length),
      repeated:families.map(side=>side.filter(g=>g.rows.length>1).length)};
    const first=sides.map(s=>group(s,r=>r.first).map(g=>({listed:some(g),mixed:mixed(g),first:g[0].first,
      count:g.length,n:g.filter(r=>r.listed).length})));
    const sources={...tally(first),groups:first,mixed:first.map(s=>s.filter(r=>r.mixed).length),
      unknown:sides.map(s=>s.filter(r=>!r.first).length),
      joint:sides.map(s=>group(s,r=>r.first&&r.family&&r.first+'-'+r.family).length)};
    const links=new Map(),works={};
    for(const r of records)for(const id of r.refs){
      const label=archive.works[id];
      works[id]=label;
      if(!links.has(id))links.set(id,{id,label,count:[0,0],history:0});
      const link=links.get(id);
      link.count[r.side]++;
      if(r.mention===1&&label.startsWith('Wright & Raman (1948)'))link.history++;
    }
    const frequency=(a,b)=>b.count[0]+b.count[1]-a.count[0]-a.count[1]||a.label.localeCompare(b.label);
    const shared=[...links.values()].filter(v=>v.count[0]+v.count[1]>1).sort(frequency);
    const reporters=group(records,r=>r.reporter).map(g=>({label:g[0].author,
      count:[0,1].map(i=>g.filter(r=>r.side===i).length)})).sort(frequency);
    const observed=sides.map(s=>s.filter(r=>r.observation));
    // Only positive, reviewed records are in the register. It cannot supply
    // a prevalence denominator, an observation of absence or a contrast.
    const local={total:observed.map(s=>s.length),unknown:sides.map((s,i)=>s.length-observed[i].length),gap:null};
    const isSarah=us&&reviewed.includes(mineral)&&sides.every((s,i)=>s.map(r=>r.code).sort().join(' ')===caseIDs[i]);
    const matched=match('key'),separate=us?match('strict'):null;
    return {source,mineral,network:input.network,records,skipped,positions,raw,lists,sources,works,shared,reporters,
      matched,separate,joint:us?joint(records):null,local,isSarah};
  }
  // The worker has already resolved references. Reuse its small, district-only
  // subset and recompute families and common strata after every exclusion.
  function recount(a,records,merge=false){
    const archive={network:a.network,rows:{},reporters:{},works:{...a.works}};
    const fold=id=>merge&&id===9474?235:id;
    for(const r of records){
      archive.rows[r.code]=[r.grade,fold(r.first),r.reporter,r.month,r.mention,...new Set(r.refs.map(fold))];
      archive.reporters[r.reporter]=r.author;
    }
    return build({...a,records},archive);
  }
  return {build,recount};
})();
if(typeof module!=='undefined')module.exports=EvidenceLadder;
