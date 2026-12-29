'use strict';
// The extra evidence is separate from the association network. Negative IDs
// identify temporary highlights and can never enter the atlas mineral picker.
const OriginalLists=(()=>{
  async function decode(base64){
    const bytes=Uint8Array.from(atob(base64),s=>s.charCodeAt(0));
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).json();
  }
  const norm=s=>s.normalize('NFKD').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
  function create(db,raw){
    const known=new Set([...db.keys.map(k=>k.replace(/^native_/,'')),...db.labels,
      ...db.terms.flatMap(t=>t[3].split(' / '))].map(norm));
    const terms=raw.terms.map(([i,f,text])=>known.has(norm(raw.names[i]))?null:
      {key:-1-i,field:raw.fields[f],text});
    const lookup=db.sources.map(src=>raw.rows[src]);
    function list(r){
      const row=db.rows[r.i];
      return lookup[r.s]?.[row[4]];
    }
    // other_matl can include unclassified material. It stays inspectable but
    // never supplies a vote. Honour the same field filter as the network.
    function allowed(term,o){
      return term.field!=='Other material'&&(o.role!=='ore'||term.field==='Ore');
    }
    function record(r,o){
      const entry=list(r);
      if(!entry)return null;
      return {row:entry[0],family:entry[1],terms:entry.slice(2).map(j=>terms[j]).filter(Boolean)
        .map(t=>({...t,eligible:allowed(t,o)}))};
    }
    function keysFor(r,o){
      const v=list(r);
      if(!v)return null;
      const ids=[];
      for(let i=2;i<v.length;i++){
        const t=terms[v[i]];
        if(t&&allowed(t,o)&&!ids.includes(t.key))ids.push(t.key);
      }
      return ids;
    }
    function qualifying(p,b,o){
      if(p.kind!==1&&p.kind!==(b.type==='boundary'?2:0))return [];
      return p.entries.filter(r=>r.k===p.kind&&r.ids.length>=o.k);
    }
    function tagged(p,b,o,key){
      const records=qualifying(p,b,o).map(list);
      return records.every(Boolean)&&records.some(entry=>entry.some((j,i)=>
        i>=2&&terms[j]?.key===key&&allowed(terms[j],o)));
    }
    // Keep negative rows and source roles, even though the normal candidate
    // dialog only requests positive hits. Never join across colocated rows.
    function audit(points,b,o,key){
      const source=db.sources[b.s],records=[];
      const skipped={shared:0,outside:0,partial:0,extra:0};
      if(!lookup[b.s]||!raw.names[-key-1])throw Error('Unknown source or candidate.');
      for(const p of points.values()){
        const members=qualifying(p,b,o);
        if(!members.length){skipped[p.kind===3?'shared':'outside']+=p.entries.length;continue;}
        skipped.extra+=p.entries.length-members.length;
        if(!members.every(list)){skipped.partial+=members.length;continue;}
        for(const r of members){
          const [row,family,...idx]=list(r);
          const [id,name,,,code,,,siteId]=db.rows[r.i];
          const fields=idx.map(j=>terms[j]).filter(t=>t?.key===key&&t.field!=='Other material');
          const counted=fields.filter(t=>allowed(t,o)).map(t=>t.field);
          // Remove the tested term only once from each original field, even
          // when it appears with multiple spellings. Keep full list identity.
          const sizes=raw.depths?.[family];
          const other=sizes?.map((n,j)=>n-Number(fields.some(t=>
            Number(source==='MRDS'&&t.field==='Gangue')===j)));
          records.push({id,siteId,code,name,row,family,side:p.kind===1?0:1,
            listed:!!counted.length,fields:counted,sizes,other});
        }
      }
      return {source,mineral:raw.names[-key-1],records,skipped,network:raw.network};
    }
    function assess(points,b,o,evidence=true){
      if(!lookup[b.s])return null;
      const byKey=new Map(),checked=[0,0],total=[0,0];
      for(const p of points.values()){
        const members=qualifying(p,b,o);
        if(!members.length)continue;
        const side=p.kind===1?0:1;
        total[side]++;
        // Unknown coverage must not turn into an observed zero.
        if(!members.every(list))continue;
        checked[side]++;
        const seen=new Set();
        for(const r of members){
          const entry=list(r);
          const listed=new Set();
          for(let i=2;i<entry.length;i++){
            const t=terms[entry[i]];
            if(!t||!allowed(t,o))continue;
            const {key,field,text}=t;
            let a=byKey.get(key);
            if(!a){
              a={key,n:[0,0],roles:new Set(),ore:new Set(),hits:[],templates:new Map(),records:0};
              byKey.set(key,a);
            }
            if(!seen.has(key)){a.n[side]++;seen.add(key);}
            if(!listed.has(key)){
              a.records++;listed.add(key);
              a.templates.set(entry[1],(a.templates.get(entry[1])||0)+1);
            }
            a.roles.add(field);
            if(field==='Ore')a.ore.add(p.l);
            if(evidence){
              const [,name,,,code,,,siteId]=db.rows[r.i];
              a.hits.push({id:p.l,kind:p.kind,code,siteId,name,field,text,row:entry[0]});
            }
          }
        }
      }
      const rows=[];
      for(const a of byKey.values()){
        const gap=checked.every(Boolean)?a.n[0]/checked[0]-a.n[1]/checked[1]:null;
        const {templates,...stats}=a;
        rows.push({...stats,roles:[...a.roles],ore:a.ore.size,gap,
          unique:templates.size,repeat:Math.max(...templates.values())});
      }
      rows.sort(rank);
      return {rows,checked,total};
    }
    function rank(a,b){
      return Math.abs(b.gap)-Math.abs(a.gap)||b.n[0]+b.n[1]-a.n[0]-a.n[1]||
        b.ore-a.ore||raw.names[-a.key-1].localeCompare(raw.names[-b.key-1]);
    }
    // Explain the existing shortlist without changing which candidates enter it.
    function gate(checked,n,minimum){
      if(Math.min(...checked)<minimum)return 'few';
      const diff=n[0]*checked[1]-n[1]*checked[0];
      if(!diff)return 'equal';
      return n[diff>0?0:1]<2?'single':'prior';
    }
    // Each result is a separate comparison. Overlapping windows are not
    // pooled, and repeat appearances never increase a contrast score.
    function scan(engine,selection,lists,notes){
      const best=new Map();
      const o=selection.o;
      let eligible=0,total=0;
      for(const [tab,results] of Object.entries(lists))for(const [index,b] of results.entries()){
        total++;
        if(!lookup[b.s])continue;
        const points=engine.districtPoints(db,selection,b,o.radius);
        const score=assess(points,b,o,false);
        if(Math.min(...score.checked)<o.minimum)continue;
        eligible++;
        for(const r of score.rows){
          if(gate(score.checked,r.n,o.minimum)!=='prior')continue;
          if(!best.has(r.key))best.set(r.key,[]);
          const comments=notes&&db.sources[b.s]==='MRDS'?notes.search(audit(points,b,o,r.key)):undefined;
          best.get(r.key).push({...r,checked:score.checked,tab,index,comments});
        }
      }
      const rows=Array.from(best.values(),matches=>{
        matches.sort(rank);
        return {...matches[0],matches};
      }).sort(rank);
      return {total,eligible,rows};
    }
    return {names:raw.names,network:raw.network,assess,record,scan,tagged,audit,keysFor,gate};
  }
  return {create,decode};
})();
if(typeof module!=='undefined')module.exports=OriginalLists;
