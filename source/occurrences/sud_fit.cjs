'use strict'
// Fixed-window sensitivity only. Never replace a source location or merge mine IDs.
const E=require('./mineral-layers/engine.js'),A=require('./mineral-layers/alignments.js')
const fs=require('node:fs'),assert=require('node:assert/strict')
const {cases,lists,labels,symbols,screen,survey}=JSON.parse(fs.readFileSync(0,'utf8'))
const ref=Object.fromEntries(labels.map(t=>[t.code,t]))
const round=v=>+v.toFixed(3)
const rows=[],path=[]
for(const r of cases){
 const project=E.projector(+r.lon,+r.lat),{radius,minimum}=A.defaults
 const records=lists.filter(t=>t.candidate===r.tag)
 assert.equal(records.length,21)
 const base=Object.fromEntries(labels.map(t=>[t.key,t]))
 function fit(key,label,replace={},skip=[]){
  const run=r.tag+'-'+key,unique=new Map(),inside=new Set(),outside=[]
  for(const t of records){
   if(t.evidence!=='listed'||skip.includes(t.code))continue
   const target=replace[ref[t.code]?.key]
   const lon=+(target?.lon??t.longitude),lat=+(target?.lat??t.latitude)
   const [x,y]=project(lon,lat)
   const d=Math.hypot(x,y),inbox=d<=radius+1e-8
   const id=target?2000000+Number(t.code):+t.position
   if(inbox){
    inside.add(t.code)
    unique.set(id,{id,x,y})
   }else outside.push(t.code)
   path.push({key:run+'-'+t.code,run,code:t.code,location:target?.key||'MED',x:round(x),y:round(y),km:round(d),inside:inbox?'yes':'no'})
  }
  const q=A.fit(E,[...unique.values()],{minimum,radius})
  const {span,width,u,v}=q.dimensions
  const bearing=(Math.atan2(u,v)*180/Math.PI+180)%180
  if(key==='base'){
   assert.equal(q.state,r.type)
   assert.equal(unique.size,+r.n)
   for(const [k,x]of Object.entries({span,width,bearing}))assert.equal(round(x),+r[k],k)
  }
  rows.push({key:run,area:r.tag,focus:r.mineral,label,positive:inside.size,n:unique.size,span:round(span),width:round(width),ratio:round(width/span),bearing:round(bearing),result:q.state,outside:outside.join('|'),skip:skip.join('|')})
 }
 const shared=labels.map(t=>t.code)
 fit('base','Catalogue as mapped')
 fit('omit','Withhold shared point',{},shared)
 fit('cards','Ontario location references',base)
 fit('parent','Keep the combined Frood–Stobie reference alone',base,['11253','23492'])
 fit('branch','Keep Frood and Stobie, omit combined record',base,['8182'])
 fit('neither','Withhold all three Frood / Stobie labels',base,['8182','11253','23492'])
 for(const b of [base.b,...symbols.filter(t=>t.mine==='b')])
  for(const c of [base.c,...symbols.filter(t=>t.mine==='c')])
   for(const f of [base.f,...symbols.filter(t=>t.mine==='f')]){
    if(b===base.b&&c===base.c&&f===base.f)continue
    const k=[b.key,c.key,f.key].join('-')
    fit(k,'Blezard '+b.key+' · Creighton '+c.key+' · Frood '+f.key,{b,c,f})
   }
}
function sharedPointTests(cases,lists,original){
 const stress=[]
 for(const t of cases){
  const list=lists.filter(r=>r.candidate===t.tag)
  const positive=list.filter(r=>r.evidence==='listed')
  const edges=original.filter(r=>r.candidate===t.tag)
  const loc=Object.fromEntries(list.map(r=>[r.code,r.position]))
  assert.equal(Object.keys(loc).length,list.length)
  const project=E.projector(+t.lon,+t.lat)
  const seen=new Map()
  for(const r of positive){
   const [x,y]=project(+r.longitude,+r.latitude)
   seen.set(r.position,{id:+r.position,x,y})
  }
  assert.equal(seen.size,+t.n,t.tag)
  function check(mode,exclude){
   const kept=[...seen].filter(([id])=>!exclude.has(id)).map(e=>e[1])
   const dropped=/^(one|control|omit|joint)-/.test(mode)?mode.split('-')[1]:''
   const pin=dropped?positive.find(r=>r.position===dropped):null
   const remaining=edges.filter(e=>{
    assert.ok(loc[e.listed_code]&&loc[e.unlisted_code])
    return !exclude.has(loc[e.listed_code])&&!exclude.has(loc[e.unlisted_code])
   })
   const test=A.fit(E,kept,A.defaults)
   const q=test.dimensions
   if(mode==='asMapped'){
    assert.equal(test.state,t.type,t.tag)
    for(const k of ['span','width'])assert.equal(round(q[k]),+t[k],t.tag)
   }
   const stations=kept.map(p=>({id:p.id,km:(p.x-q.x)*q.u+(p.y-q.y)*q.v-q.lo}))
    .sort((a,b)=>a.km-b.km)
   const intervals=stations.slice(1).map((p,i)=>p.km-stations[i].km)
   const ix=intervals.indexOf(Math.max(...intervals))
   assert.ok(Math.abs(intervals[ix]-q.maxGap)<1e-8)
   const flank=p=>positive.filter(r=>+r.position===p.id).map(r=>r.code).join('|')
   stress.push({key:t.tag+'-'+mode,area:t.tag,focus:t.mineral,region:t.region,mode,
    drop:dropped,code:pin?positive.filter(r=>r.position===dropped).map(r=>r.code).join('|'):'',name:pin?positive.filter(r=>r.position===dropped).map(r=>r.name.split(',')[0]).join(' / '):'',rows:list.length,excluded_n:exclude.size,excluded:[...exclude].join('|'),
    lost:[...exclude].filter(id=>seen.has(id)).join('|'),retained:kept.length,
    result:test.state,span:q?round(q.span):'',width:q?round(q.width):'',
    ratio:q?round(q.width/q.span):'',gap:q?round(q.maxGap):'',limit:q?round(q.limit):'',
    bearing:q?round((Math.atan2(q.u,q.v)*180/Math.PI+180)%180):'',
    stations:stations.map(v=>v.id+'@'+round(v.km)).join('|'),gap_index:ix,from:flank(stations[ix]),to:flank(stations[ix+1]),
    raw_edges:remaining.length,removed_edges:edges.length-remaining.length})
  }
  check('asMapped',new Set())
  for(const mode of ['eligible','all']){
   const occurrences=new Map()
   for(const r of list){
    if(mode==='eligible'&&r.evidence==='held')continue
    occurrences.set(r.position,(occurrences.get(r.position)||0)+1)
   }
   const exclude=new Set([...occurrences].filter(([,n])=>n>1).map(([id])=>id))
   check(mode,exclude)
   if(mode==='all'){
    for(const id of seen.keys()){
     check('control-'+id,new Set([id]))
     if(t.tag==='L45'&&id==='62861'){
      // Resolve which shared group matters for the joint exclusion.
      for(const j of exclude)if(seen.has(j))check('joint-'+id+'-'+j,new Set([j,id]))
     }
     if(!exclude.has(id))check('one-'+id,new Set([...exclude,id]))
    }
   }
   if(mode==='eligible'){
    for(const id of exclude)if(seen.has(id))check('omit-'+id,new Set([id]))
   }
  }
 }
 return stress
}
function binghi({cases,lists},survey){
 const t=cases.find(r=>r.tag==='L45'),project=E.projector(+t.lon,+t.lat)
 const q=lists.filter(r=>r.candidate==='L45'&&r.evidence==='listed')
 const replacements={'242947':survey.empress,'242920':survey.burtons,'18813':survey.pine}
 const results=[]
 for(const drop of [[],['242947'],['242920'],['18813'],['242947','242920'],['242947','18813'],['242947','242920','18813']]){
  const pts=[]
  for(const p of q){
   if(drop.includes(p.code))continue
   const a=replacements[p.code]
   const [x,y]=project(+(a?.lon??p.longitude),+(a?.lat??p.latitude))
   assert.ok(Math.hypot(x,y)<A.defaults.radius)
   pts.push({id:+p.code,x,y})
  }
  const f=A.fit(E,pts,A.defaults),d=f.dimensions
  results.push([drop.join('|'),pts.length,f.state,...[d.span,d.width,d.maxGap,d.limit].map(round)])
 }
 return results
}
const moves=binghi(screen,survey)
const stress=sharedPointTests(screen.cases,screen.lists,screen.edges)
process.stdout.write(JSON.stringify({rows,path,stress,moves}))
