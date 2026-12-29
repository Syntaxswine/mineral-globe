'use strict';
// Each comparison uses one mineral and the original eligible record set.
// A report can supply a candidate at an existing position, never a new site.
const VisualEvidence=(()=>{
  const nome='https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page=';
  const knopf='https://pubs.usgs.gov/pp/0157/report.pdf#page=';
  const bureau='https://digital.library.unt.edu/ark:/67531/metadc38783/m2/1/high_res_d/metadc38783.pdf#page=';
  // Specific to MRDS ankerite, keyed by record rather than a place label.
  // 'working' is an additional citable observation outside the MRDS notes.
  const reports={
    10001977:['Lilly prospect','The Nome file lists ankerite as gangue. Its trench account describes a separate vein zone south of the older pits. The listing alone cannot assign ankerite to a particular trench.',
      'NM189 · p. 448',nome+'448'],
    10001998:['Prospect','Cathcart describes the Hendrickson adit, mineralized limestone, pyrite and arsenopyrite. The passage does not identify ankerite. The prospect names the search area.',
      'Cathcart (1922) · p. 238','https://pubs.usgs.gov/bul/0722f/report.pdf#page=76'],
    10308009:['Pit bedrock','The Nome file describes veins in schist beneath the placer. It mentions mining in 1995–98 but lists a 1942 report as its primary reference. The source of the pit observation is unresolved. The mapped location is approximate to about 1,000 ft.',
      'NM286 · pp. 672–673',nome+'672'],
    10307979:['Alpha Ridge','Ankerite is listed as gangue. The trench description locates quartz and enriched rocks, leaving the precise source of the ankerite listing open.',
      'NM171 · pp. 409–410',nome+'409'],
    10307989:['Twin Mountain','The authors describe ankerite among the early minerals at this prospect. The account also describes multiple deposits exposed by trenching.',
      'NM186 · p. 442',nome+'442'],
    10308939:['Boulder Creek','The authors describe ankeritic marble in rubble above the prospect. Its original position in bedrock is unclear.',
      'NM165 · pp. 394–395',nome+'395'],
    10308952:['Rock Creek lode','The lode entry describes local development of ankerite among the alteration features. The nearby placer entries are separate.',
      'NM207 · p. 488',nome+'488'],
    10308962:['District summary','NM250 summarizes multiple quadrangles. The map point represents the district. Test the fit without treating it as one working.',
      'NM250 · p. 590',nome+'590','summary'],
    10077901:['Mine group','The survey describes three veins striking about N 16° W. It places ankerite in altered schist and describes later gold-bearing seams. One group description does not locate every vein.',
      'Bureau of Mines 424 · pp. 41–42',bureau+'57'],
    10040655:['Footwall vein','Knopf identifies quartz and ankerite at the 300 ft level in a vein 12 ft into the footwall of the Norwegian vein.',
      'Knopf (1929) · p. 77',knopf+'95'],
    10077899:['Great App vein','The report identifies quartz and ankerite in the Great App vein. The filed list has quartz and dolomite. Test ankerite at the group coordinate without renaming dolomite or moving the point.',
      'Bureau of Mines 424 · pp. 36–37',bureau+'53','working'],
    10034614:['Rawhide tunnel and drilling','The survey describes a crosscut through ankerite-mariposite and eight drill holes through that material. The filed gangue list says dolomite and quartz. Test one historical report at this mine, regardless of the number of holes.',
      'Julihn and Horton (1940) · pp. 26–27',bureau+'40','working'],
    10072448:['Overlapping property','The Jamestown record also names Dutch App, Jumper and Harvard. Harvard has its own published carbonate description. Omitting Jamestown tests dependence on this coordinate, without deciding which workings it represents.',
      'Harvard · Bureau of Mines 424, p. 34',bureau+'48','summary'],
    10077877:['Mine sample','Knopf gives a chemical analysis of material reported as ankerite at Eagle Shawmut. The account uses historical carbonate terminology. This test retains the reported name.',
      'Knopf (1929) · p. 36',knopf+'50'],
    10310611:['West vein','The mine report describes ankerite and serpentine behind the West vein ore. Two Eagle-Shawmut records are about 85 m apart. Try omitting either to check the effect of overlapping reports.',
      'Bureau of Mines 424 · pp. 45–46',bureau+'64']
  };
  function report(a,r){
    if(a.source!=='MRDS'||a.mineral!=='Ankerite'||!Object.hasOwn(reports,r.code))return;
    const [title,note,label,url,kind]=reports[r.code];
    return {title,note,label,url,kind};
  }
  const modes={
    filed:['Filed lists','Original eligible positions. Only structured listings count.'],
    archived:['Traced notes','Add reviewed working observations traced from the indexed Geology notes.'],
    traced:['Traced workings','Include traced notes and additional working-specific reports. Exclude shared prose.'],
    local:['Reported exposures','Traced workings plus specific trench, level and pit descriptions whose original observation remains unresolved.'],
    scope:['Summaries out','Reported exposures with the reviewed Nome district and overlapping Jamestown property records set aside where present.'],
    located:['Uncertain sites out','Traced workings without positions flagged in the Alaska location review, including co-located records.'],
    linked:['Shared listings out','Traced workings with listings withheld if every indexed Geology mention repeats elsewhere. Reuse alone cannot establish how a list was compiled.'],
    analogy:['Idaho analogies out','Traced workings without the reviewed Table 23 property analogies.'],
    shared:['Count shared prose','Stress test only. Add eligible shared descriptions to the traced notes as if local. These are not verified occurrences.']
  };
  const status={few:'Too few points',short:'Too short',wide:'Too wide',gap:'Gap too large',line:'Line',band:'Band'};
  const reused=p=>p.lineage==='Shared or inherited description';
  function prepare(a,sites,o){
    const at=sites instanceof Map?sites:new Map(sites.map(p=>[p.id,p]));
    const questioned=new Set(a.records.filter(r=>r.location?.level===1).map(r=>r.id));
    const rows=a.records.map(r=>{
      const source=report(a,r),links=r.textLinks;
      const ps=(r.passages||[]).filter(p=>p.reviewed&&!p.block);
      const working=ps.filter(p=>p.scope==='Specimen / working'&&!reused(p));
      // Prose does not specify an ore-field role, including for reported veins.
      const eligible=o.role!=='ore'&&!r.listed&&!r.reading?.blocked;
      const note=eligible&&working.some(p=>p.lineage==='Traced observation');
      const extra=eligible&&source?.kind==='working';
      const exposure=eligible&&working.length>0&&r.reading?.kind==='Exposure';
      const shared=eligible&&ps.some(reused);
      const linked=!!(r.listed&&links?.[0]&&links[0]===links[1]);
      const summary=source?.kind==='summary',located=questioned.has(r.id),analogy=!!r.analogy;
      return {r,source,note,extra,exposure,shared,linked,summary,located,analogy};
    });
    const geo=rows.filter(t=>t.r.coverage&4).length;
    return {a,at,rows,o,geo};
  }
  function decision(t,key,omit){
    const r=t.r;
    if(omit?.has(r.code))return 'Manual exclusion';
    if(key==='located'&&t.located)return 'Questioned position';
    if(key==='scope'&&t.summary)return 'Summary withheld';
    if(key==='linked'&&t.linked)return 'Listing withheld';
    if(key==='analogy'&&t.analogy)return 'Analogy withheld';
    if(r.listed)return 'Listed';
    if(key==='filed')return 'Unlisted';
    if(t.note||t.extra&&!['shared','archived'].includes(key))return 'Traced';
    if(t.exposure&&(key==='local'||key==='scope'))return 'Exposure';
    if(key==='shared'&&t.shared)return 'Shared prose';
    return 'Unlisted';
  }
  const rank=['Unlisted','Listed','Shared prose','Exposure','Traced'];
  function evaluate(E,model,key,omit){
    const {rows,at,o}=model,positions=new Map(),total=[0,0],listed=[0,0],actions=[];
    for(const t of rows){
      const {r}=t,how=decision(t,key,omit),n=rank.indexOf(how);
      actions.push(how);
      if(n<0)continue;
      const p=positions.get(r.id);
      if(!p||n>p.n)positions.set(r.id,{n,how,side:r.side,point:at.get(r.id)});
    }
    const points=[];
    for(const {n,point,side} of positions.values()){
      total[side]++;
      if(n){listed[side]++;points.push(point);}
    }
    points.sort((a,b)=>a.id-b.id);
    const trial={positions,actions,total,listed,n:points.length,measure:true,
      gap:total.every(Boolean)?100*(listed[0]/total[0]-listed[1]/total[1]):null};
    if(points.length<o.minimum)trial.reason='few';
    else trial.fit=E.trend(points,o.radius,trial);
    trial.state=trial.fit?.type||trial.reason;
    return trial;
  }
  // Omit whole coordinates one at a time. This is a geometric diagnostic,
  // independent of the per-record checkboxes and list-matching controls.
  function omissions(E,trial,o){
    if(!trial.fit)return [];
    const pts=[...trial.positions.values()].filter(p=>p.n).map(p=>p.point).sort((a,b)=>a.id-b.id);
    return pts.map(p=>{
      if(pts.length<=o.minimum)return {id:p.id,state:'few'};
      const report={},fit=E.trend(pts.filter(q=>q!==p),o.radius,report);
      return {id:p.id,state:fit?.type||report.reason};
    });
  }
  function controls(L,a,v){
    // Keep the filed list families and stratum lengths, rematch after omissions.
    const kept=a.records.filter((r,i)=>rank.includes(v.actions[i]));
    const add=new Set(a.records.filter((r,i)=>rank.indexOf(v.actions[i])>1).map(r=>r.code));
    const after=L.recount(a,kept);
    function stage(name,match){
      if(!after[name])return null;
      const total=after[name].total;
      const listed=total.map((_,i)=>new Set(after.records.filter(r=>r.side===i&&r[match]&&
        (r.listed||add.has(r.code))).map(r=>r.family)).size);
      return {total,listed,gap:total.every(Boolean)?100*(listed[0]/total[0]-listed[1]/total[1]):null};
    }
    return {separate:stage('separate','strictMatch'),joint:stage('joint','jointMatch')};
  }
  function defaults(rows){
    if(rows.some(t=>t.summary))return [rows.some(t=>t.exposure)?'local':'traced','scope'];
    if(rows.some(t=>t.note||t.extra))return ['filed','traced'];
    if(rows.some(t=>t.exposure))return ['filed','local'];
    if(rows.some(t=>t.shared))return ['shared','traced'];
    for(const k of ['located','analogy','linked'])if(rows.some(t=>t[k]))return ['filed',k];
    return ['filed','traced'];
  }
  function survey(E,db,src,notes,presets){
    const rows=[];
    for(const [preset,settings] of presets.entries()){
      const selection=E.filter(db,settings),o=selection.o,lists=E.scan(db,selection).lists;
      const districts=new Map();
      for(const group of src.scan(E,selection,lists).rows)for(const m of group.matches){
        const b=lists[m.tab][m.index];
        if(!districts.has(b))districts.set(b,E.districtPoints(db,selection,b,o.radius));
        const points=districts.get(b),a=src.audit(points,b,o,group.key);
        notes.attach(a);
        const model=prepare(a,points,o),results={};
        for(const key of Object.keys(modes)){
          const v=evaluate(E,model,key);
          results[key]={state:v.state,total:v.total,listed:v.listed,span:v.fit?.span,width:v.fit?.width};
        }
        rows.push({i:rows.length+1,preset,tab:m.tab,index:m.index,key:group.key,place:b.place,
          source:a.source,mineral:a.mineral,geo:model.geo,count:a.records.length,results,
          chosen:defaults(model.rows),radius:o.radius,lat:b.lat,lon:b.lon});
      }
    }
    return {presets,rows};
  }
  function reviewedPairs(){
    return Object.entries(reports).filter(([,v])=>v[4]).map(([code])=>[code,'ankerite']);
  }
  return {modes,status,report,reviewedPairs,prepare,evaluate,omissions,controls,defaults,survey};
})();
if(typeof module!=='undefined')module.exports=VisualEvidence;
