// Render all Gulf and overprint entries. Browser navigation lives in public-check.cjs.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const emiratesData=JSON.parse(fs.readFileSync('../../Vugg-Emirates.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('emirates.js','utf8')+';emiratesView',{emiratesData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"transects":54,"pairs":159,"scenarios":4,"rain":4,"growth":15,"hosts":4,"pore":6,"records":131,"plants":24,"facilities":57}
function check(tab,k){
 const html=$(tab==='pairs'?'emFit':'emRead').innerHTML
 assert.ok(!/undefined|NaN|null/.test(html),tab+' '+k)
 assert.ok(html.includes('#registers/emirates/'+tab+'/'+k+'"'),tab+' '+k)
 seen.add('emirates/'+tab+'/'+k)
}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('emPick')
 assert.equal(el.items.length,n,tab)
 seen.add('emirates/'+tab)

 for(const key of el.items){
  show(tab+'/'+key,opts)
  check(tab,key)
  if(tab==='pairs'){
   const v=$('emOmit')
   for(let i=1;i<v.items.length;i++){
    v.selectedIndex=i
    v.onchange()
    check(tab,key+'_'+v.items[i])
   }
  }
 }
}

assert.equal([...seen].filter(t=>t.startsWith('emirates/pairs/')).length,3779)
show('pairs/137_63123',opts)
assert.match($('emFit').innerHTML,/Silver Lode[\s\S]*-689.873/)
for(const k of links)if(k.startsWith('emirates/'))assert.ok(seen.has(k),k)
assert.ok(links.has('map/AEQ-96')&&links.has('suomi/cases/L45'))
console.log('Verified '+seen.size+' panel routes and '+links.size+' links')

// Cross-check the Python SVD using the angle of the second moments.
// The bundled coordinates are already rounded to millimetres.
function rows(key){
 const [fields,values]=emiratesData[key]
 return values.map(v=>Object.fromEntries(fields.map((name,i)=>[name,v[i]])))
}
const positions=new Map(),groups=new Map(),pairIndex=new Map()
for(const p of rows('points')){
 positions.set(p.tag+'/'+p.position,p)
 if(p.role!=='listed')continue
 if(!groups.has(p.tag))groups.set(p.tag,[])
 groups.get(p.tag).push(p)
}
for(const r of rows('pairs'))pairIndex.set(r.row,{...r,results:[]})
let error=0
for(const t of rows('trials')){
 const r=pairIndex.get(t.row)
 const v=groups.get(r.tag).filter(p=>![r.yes,r.no,t.omitted].includes(p.position))
 assert.equal(v.length,+t.n)
 const x=v.reduce((a,p)=>a+Number(p.east),0)/v.length
 const y=v.reduce((a,p)=>a+Number(p.north),0)/v.length
 let a=0,b=0
 for(const p of v){
  const dx=p.east-x,dy=p.north-y
  a+=dx*dx-dy*dy
  b+=2*dx*dy
 }
 const theta=Math.atan2(b,a)/2,c=Math.cos(theta),s=Math.sin(theta)
 const parallel=p=>(p.east-x)*c+(p.north-y)*s
 const along=v.map(parallel),start=Math.min(...along),end=Math.max(...along)
 const distance=id=>{
  const p=positions.get(r.tag+'/'+id),z=Math.min(end,Math.max(start,parallel(p)))
  return Math.hypot(p.east-(x+z*c),p.north-(y+z*s))
 }
 const margin=distance(r.no)-distance(r.yes)
 error=Math.max(error,Math.abs(+t.margin-margin))
 r.results.push(margin)
}
assert.ok(error<.01,'Bundle disagrees by '+error+' m')
for(const r of pairIndex.values()){
 assert.equal(r.results.length,+r.trials)
 assert.equal(r.stable,Math.min(...r.results)>0?'listed closer':Math.max(...r.results)<0?'unlisted closer':'unstable')
}
console.log('Independent segment check on rounded map coordinates. Maximum margin difference in metres',error)
