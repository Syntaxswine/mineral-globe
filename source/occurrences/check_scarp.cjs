// Render every route and verify links within the marine register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const scarpData=JSON.parse(fs.readFileSync('../../Vugg-Scarp.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('scarp.js','utf8')+';scarpView',{scarpData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"sites":469,"areas":1369,"quarters":80,"decrees":255,"facilities":8,"decisions":4,"zones":9,"crystals":14,"wells":6,"growth":12,"archive":2,"bands":54,"stability":159}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('scPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('scarp/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('scRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/scarp/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('scarp/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('scarp/'))assert.ok(seen.has(k),k)
console.log(seen.size,'routes and',links.size,'targets checked')

// Recalculate the displacement bounds independently from the two distances
// in every previous fit. Use a tolerance for the millimetre-rounded columns.
const previous=JSON.parse(fs.readFileSync('../../Vugg-Emirates.json'))
function records([cols,values]){
 return values.map(v=>Object.fromEntries(v.map((x,i)=>[cols[i],x])))
}
const trials=records(previous.trials),pairs=records(scarpData.stability)
assert.equal(trials.length,3779)
assert.equal(pairs.filter(r=>r.residual_m!=='').length,6)
for(const r of pairs){
 const a=trials.filter(t=>t.row===r.row).map(t=>t.no_distance-t.yes_distance)
 assert.equal(a.length,+r.trials)
 const lo=Math.min(...a),hi=Math.max(...a),radius=Math.max(lo,-hi,0)/2
 assert.ok(Math.abs(radius-r.equal_radius_m)<.001,r.row)
 for(const n of [25,100,250,500,1000]){
  const direction=a.every(m=>m>2*n)?1:a.every(m=>m< -2*n)?-1:0
  assert.equal(+r['at_'+n],direction,r.row)
 }
 if(r.residual_m!=='')assert.ok(Math.abs(2*radius-r.listed_offset-r.unlisted_offset-r.residual_m)<.002)
}
const measurements=records(scarpData.measurements)
const q=records(scarpData.quarters)
const b=records(scarpData.bands)
assert.equal(b.filter(r=>+r.pairs).length,23)
assert.equal(q.filter(t=>t.verdict==='Equal volume').length,326)
assert.equal(q.filter(t=>t.verdict==='Volume differs').length,32)
for(const r of q){
 const total=[1,2,3,4].reduce((s,i)=>s+Number(r['q'+i]),0)
 assert.equal(total,Number(r.removed_m3))
 if(!r.ids)continue
 const a=r.ids.split('|').map(k=>measurements.find(x=>x.id===k))
 assert.ok(a.every(x=>x.year===r.year))
 assert.equal(a.reduce((s,t)=>s+Number(t.extracted_m3),0)-total,Number(r.difference))
}
assert.equal(measurements.filter(t=>t.original!==t.ref).reduce((s,t)=>s+Number(t.extracted_m3),0),29717)
assert.equal(records(scarpData.inclusions).length,28)
console.log('All 3,779 fits and 800 area-years checked')
