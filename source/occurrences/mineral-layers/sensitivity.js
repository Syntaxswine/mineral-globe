'use strict';
const Sensitivity=(()=>{
  function fresh(){
    return {omit:new Set(),add:new Set(),dependency:'',only:false,merge:false};
  }
  // Group only the same mineral in the same kind of comment. A passage
  // appearing twice within one record cannot create a dependency group.
  function repeats(rows,keep=()=>true){
    const groups=new Map();
    for(const r of rows)for(const line of r.notes||[]){
      if(!keep(line))continue;
      const [kind,,,,phrase,exact,length]=line;
      for(const [type,key] of [['line',exact],['phrase',phrase]]){
        if(!key)continue;
        const id=[type,r.mineral,kind,key].join('|');
        if(!groups.has(id))groups.set(id,{type,kind,length,phrase,exact,mineral:r.mineral,codes:new Set()});
        groups.get(id).codes.add(r.code);
      }
    }
    return [...groups.values()].filter(g=>g.codes.size>1).sort((a,b)=>b.codes.size-a.codes.size);
  }
  function dependencies(a){
    const choices=[];
    const add=(id,label,test)=>{
      const matches=a.records.filter(test);
      if(matches.length)choices.push({id,label,count:matches.length,test});
    };
    if(a.source==='MRDS'){
      for(const [i,group] of repeats(a.records).entries()){
        const label=group.kind+' · '+(group.type==='line'?'identical comment ('+group.length+' characters)':
          'shared wording · '+group.phrase);
        add('text'+i,label,r=>group.codes.has(r.code));
      }
      add('strictAnalogy','Table 23 comparisons in the original split-field match',r=>r.analogy&&r.strictMatch);
      add('analogy','All reviewed Table 23 comparisons',r=>r.analogy);
      add('445','Idaho · citations of Professional Paper 445',r=>r.paper);
      for(const w of a.shared)add('work'+w.id,w.label,r=>r.refs.includes(w.id));
      for(const [id,author] of new Map(a.records.filter(r=>r.reporter).map(r=>[r.reporter,r.author]))){
        if(a.records.filter(r=>r.reporter===id).length>1)add('author'+id,'Reporter · '+author,r=>r.reporter===id);
      }
    }
    const lists=new Map();
    for(const r of a.records)if(r.family)lists.set(r.family,(lists.get(r.family)||0)+1);
    for(const [id,n] of lists)if(n>1)add('list'+id,'Repeated list '+id,r=>r.family===id);
    return choices;
  }
  function canMerge(a){
    return a.source==='MRDS'&&[235,9474].every(id=>
      /^BORIC, R\., DIAZ, F\., (AND )?MAKSAEV, V\., 1984, COMPLEMENTO MAPA METALOGENICO, II REGION/.test(a.works[id]));
  }
  function calculate(L,a,state,choices=dependencies(a)){
    const work=choices.find(d=>d.id===state.dependency);
    const reason=r=>state.omit.has(r.id)?'Location excluded':
      work&&!!work.test(r)!==state.only?(state.only?'Outside group':'Group excluded'):'';
    const kept=a.records.filter(r=>!reason(r));
    const after=L.recount(a,kept,state.merge&&canMerge(a));
    // A hypothetical mention never redefines a list, grade or comparison group.
    const applied=new Set(kept.filter(r=>state.add.has(r.code)&&r.reading&&!r.reading.blocked).map(r=>r.code));
    const rows=after.records.map(r=>({...r,listed:r.listed||applied.has(r.code)}));
    function trial(stage,key,match){
      const stats=after[stage];
      if(!stats)return null;
      const total=stats.total;
      const listed=total.map((_,i)=>new Set(rows.filter(r=>r.side===i&&r.listed&&(!match||r[match])).map(r=>r[key])).size);
      return {total,listed,gap:total.every(Boolean)?100*(listed[0]/total[0]-listed[1]/total[1]):null};
    }
    return {work,reason,after,applied,trial:{positions:trial('positions','id'),
      separate:trial('separate','family','strictMatch'),joint:trial('joint','family','jointMatch')}};
  }
  // Keep the original search center, radius and mineral definitions fixed.
  // Spatial exclusions remove entire positions including any co-located rows.
  function refit(E,sites,b,o,omit){
    const points=sites.filter(p=>!omit.has(p.id)).map(p=>({...p,l:p.id})).sort((p,q)=>p.id-q.id);
    const group=bit=>{
      const members=points.filter(p=>p.kind&bit);
      return {points:members,has:new Set(members.map(p=>p.id))};
    };
    const a=group(1),counts=[0,0,0,0,0];
    for(const p of points)counts[p.kind]++;
    const row={radius:o.radius,sites:points,counts};
    const boundary=b.type==='boundary';
    if(boundary)row.fit=E.contrast(a,group(2),o.radius,o.minimum,points.length-counts[4],row);
    else if(counts[1]<o.minimum)row.reason='few';
    else row.fit=E.trend(a.points,o.radius,row);
    if(row.fit){
      const dot=b.u*row.fit.u+b.v*row.fit.v;
      row.angle=Math.acos(Math.max(-1,Math.min(1,boundary?dot:Math.abs(dot))))*180/Math.PI;
    }
    return row;
  }
  return {fresh,repeats,dependencies,canMerge,calculate,refit};
})();
if(typeof module!=='undefined')module.exports=Sensitivity;
