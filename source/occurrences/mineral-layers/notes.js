'use strict';
// Curated exceptions require the MRDS identifier and (for interpretations)
// the exact candidate. A flag never supplies a vote or changes the network.
const FieldNotes=(()=>{
  const citations={
    alaska:'https://pubs.usgs.gov/pp/0625d/report.pdf#page=',
    idaho:'https://pubs.usgs.gov/pp/0445/report.pdf#page=',
    sections:'https://dggs.alaska.gov/webpubs/mirl/of/text/mirl_of80_08.pdf#page=27'
  };
  const locations={
    10002950:[12,'Harris and Brown · row 31',1],
    ...Object.fromEntries(['10002938','10090705','10100941','10309037'].map(id=>
      [id,[13,'Cleary Hill · row 47, locality match',1]])),
    10002963:[10,'Whitehorse',2],10307724:[15,'Cheyenne',2],
    10002961:[11,'Excelsior / Cross vein',2],10002951:[12,'Quemboe',2]
  };
  const analogies={
    10078398:[76,'Dayrock'],10078423:[76,'Dayrock'],10078365:[76,'Black Bear'],
    10073426:[78,'Sidney'],10073435:[78,'Sidney'],10073432:[78,'Highland Surprise'],
    10073433:[78,'Douglas → Highland Surprise']
  };
  // Deliberately small register of readings of the archived comments.
  const readings={
    '10097560 Jamesonite':['Polished sections','The note names jamesonite in polished sections of the mineralization.',citations.sections],
    '10097560 Boulangerite':['Phase list','Named in a later phase list. The polished-section passage names jamesonite.'],
    '10307737 Jamesonite':['Exposure','The 1983 trench exposed a shear zone containing both minerals.'],
    '10307737 Boulangerite':['Exposure','The 1983 trench exposed a shear zone containing both minerals.'],
    '10040655 Ankerite':['Exposure','Quartz and ankerite in a footwall vein exposed at the 300 ft level.'],
    '10308009 Ankerite':['Exposure','Veins in pit bedrock. The placer concentrate could differ.'],
    '10310663 Ankerite':['Exposure','The local description places the vein in an ankerite zone at 1,600 ft. Also contains regional text.'],
    '10019052 Ankerite':['Different property','The ankerite veins are at the Atlas property near Mullan.'],
    '10094776 Ankerite':['Different property','The ankerite veins are at the Atlas property near Mullan.'],
    '10026281 Pyrrhotite':['Reported absence','The author qualifies the absence as apparent.'],
    '10068218 Pyrrhotite':['Reported absence','The note describes pentlandite without pyrrhotite.'],
    '10014386 Roscoelite':['Uncertain','Inferred from association. The specimen belongs to another mineral.'],
    '10088538 Gypsum':['Shared wording','The same late-stage description appears at Ivanhoe and Austinville East.'],
    '10067300 Gypsum':['Shared wording','The same late-stage description appears at Ivanhoe and Austinville East.']
  };
  for(const mineral of ['Jamesonite','Boulangerite']){
    readings['10002953 '+mineral]=['Uncertain','Alternative interpretations of a historical identification.'];
    readings['10309036 '+mineral]=['Uncertain','The author allows either or both minerals.'];
  }
  function create(raw,network){
    if(raw.network!==network)throw Error('The geological notes belong to another network edition.');
    const approximate=new Set(raw.approx),paper=new Set(raw.paper);
    const lines=(code,name)=>raw.hits[code]?.[name.toLowerCase()]||[];
    function attach(input){
      if(input.source!=='MRDS')return;
      for(const r of input.records){
        const code=r.code,hit=lines(code,input.mineral);
        r.coverage=raw.rows[code]??null;
        if(r.listed)r.textLinks=raw.listed?.[code]?.[input.mineral.toLowerCase()];
        r.paper=paper.has(code);
        r.notes=hit;
        if(hit.length){
          r.passages=raw.passages[code]?.[input.mineral.toLowerCase()]||[];
          const reviewed=r.passages.some(p=>p.reviewed);
          const [kind,label,url]=readings[code+' '+input.mineral]||(reviewed?
            ['Scope reviewed','See the named material and locality below.']:
            ['Unreviewed','Check the locality, material and wording before testing this mention.']);
          r.reading={kind,label,url,blocked:['Reported absence','Different property'].includes(kind)||
            (reviewed&&r.passages.every(p=>p.block))};
        }
        const loc=locations[code];
        if(loc)r.location={label:loc[1],url:citations.alaska+loc[0],level:loc[2]};
        r.approximate=approximate.has(code);
        const item=analogies[code];
        if(item&&input.mineral==='Ankerite')r.analogy={label:item[1],url:citations.idaho+item[0]};
      }
    }
    function search(input){
      if(input.source!=='MRDS')return;
      const hits=[],covered=input.records.filter(r=>raw.rows[r.code]);
      for(const r of covered){
        const found=lines(r.code,input.mineral);
        if(found.length)hits.push({code:r.code,name:r.name});
      }
      return {covered:covered.length,geology:covered.some(r=>raw.rows[r.code]&4),
        deposit:covered.some(r=>raw.rows[r.code]&6),hits};
    }
    function collect(results,stats={total:0,mrds:0,covered:0,geology:0,deposit:0,found:new Map()},preset=-1){
      for(const row of results.rows)for(const m of row.matches){
        stats.total++;
        if(!m.comments)continue;
        stats.mrds++;
        if(m.comments.covered)stats.covered++;
        if(m.comments.geology)stats.geology++;
        if(m.comments.deposit)stats.deposit++;
        for(const {code,name} of m.comments.hits){
          const key=code+'/'+m.key,mineral=results.names[-m.key-1];
          if(!stats.found.has(key)){
            const item={code,name};
            attach({source:'MRDS',mineral,records:[item]});
            stats.found.set(key,{...item,mineral,key:m.key,examples:[]});
          }
          stats.found.get(key).examples.push({i:stats.total,preset,tab:m.tab,index:m.index,place:m.place});
        }
      }
      return stats;
    }
    function survey(E,db,originals,current){
      const presets=current?[null]:searchPresets();
      let stats;
      for(const [idx,preset] of presets.entries()){
        const selection=current?.selection||E.filter(db,preset);
        const lists=current?.lists||E.scan(db,selection).lists;
        const results=originals.scan(E,selection,lists,{search});
        for(const r of results.rows)for(const m of r.matches)m.place=lists[m.tab][m.index].place;
        stats=collect({...results,names:originals.names},stats,current?-1:idx);
      }
      const rank=r=>['Polished sections','Exposure','Phase list','Uncertain','Shared wording',
        'Different property','Reported absence','Scope reviewed','Unreviewed'].indexOf(r.reading.kind);
      const rows=[...stats.found.values()].sort((a,b)=>rank(a)-rank(b)||
        a.mineral.localeCompare(b.mineral)||a.name.localeCompare(b.name));
      return {...stats,found:undefined,rows,presets};
    }
    function tracedPairs(){
      const pairs=[];
      for(const [code,entries] of Object.entries(raw.passages))for(const [name,passages] of Object.entries(entries)){
        if(passages.some(p=>p.reviewed&&p.lineage==='Traced observation'))pairs.push([code,name]);
      }
      return pairs;
    }
    return {attach,search,survey,tracedPairs};
  }
  function searchPresets(){
    return [{},{scope:'all',strict:false},{against:'neighbors',k:2,radius:35},
      {radius:5,minimum:3},{role:'ore',radius:35}];
  }
  return {create,searchPresets};
})();
if(typeof module!=='undefined')module.exports=FieldNotes;
