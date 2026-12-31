// Render every route and verify links within the Pine register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const pineData=JSON.parse(fs.readFileSync('../../Vugg-Pine.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('pine.js','utf8')+';pineView',{pineData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"areas":54,"pools":66,"hits":32,"labels":10,"growth":19,"groups":19,"quartz":36,"datolite":4,"water":10,"helium":11,"carrara":3,"tuscany":1040,"sheets":70}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('pnPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('pine/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('pnRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/pine/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('pine/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('pine/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=pineData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length

const mapped=rows('tuscany').filter(r=>r.site)
assert.equal(mapped.length,916)
for(const r of mapped)assert.ok(links.has('map/'+r.site)&&!r.hold)

assert.ok(links.has('map/BPL-1'))
show('areas/L45',opts)
assert.match($('pnRead').innerHTML,/<a href="#mineral-layers\/overprint\/L45">/)
assert.equal(rows('pools').find(r=>r.key==='L45-63090').extra,'8')
assert.deepEqual(rows('groups').filter(r=>r.rim).map(r=>r.mean-r.rim_mean),[52,49,16,27,84])
assert.equal(exact('tuscany',r=>r.hold),124)
assert.equal(exact('salt',r=>+r.staged===+r.printed),21)
assert.equal(exact('groups',r=>r.repeat),13)
assert.equal(exact('areas',r=>+r.affected>0),5)
for(const t of rows('pools')){
 const member=rows('members').filter(r=>r.pool===t.key).map(r=>new Set(r.names.split('|').filter(Boolean)))
 const union=[...new Set(member.flatMap(s=>[...s]))].sort()
 const extra=union.flatMap((v,i)=>union.slice(i+1).filter(w=>member.every(s=>!s.has(v)||!s.has(w))).map(w=>v+' + '+w))
 assert.equal(extra.join('|'),t.pairs)
}
console.log('Pine ·',seen.size,'views and',links.size,'targets')
