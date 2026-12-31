// Render every route and verify links within the Grove register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const groveData=JSON.parse(fs.readFileSync('../../Vugg-Grove.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('grove.js','utf8')+';groveView',{groveData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"groups":19,"analyses":61,"cells":732,"growth":10,"areas":54,"hits":68,"localities":101,"neighbours":124,"grids":24,"quarries":1885,"sites":6,"permits":7}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('gvPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('grove/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('gvRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/grove/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('grove/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('grove/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=groveData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length

const mapped=['quarries','sites'].flatMap(rows).filter(r=>r.site)
assert.equal(mapped.length,1158)
for(const r of mapped)assert.ok(links.has('map/'+r.site)&&!r.hold)
assert.equal(exact('areas',r=>r.med==='0'),5)
assert.equal(new Set(rows('hits').filter(r=>r.quartet==='1').map(t=>t.family)).size,4)
assert.equal(exact('localities',r=>+r.n>1),21)
assert.equal(exact('cells',r=>r.value),624)
assert.equal(exact('quarries',r=>r.shared),179)
const med=(t,k)=>{
 const q=rows('cells').filter(r=>r.analyte===k&&t.ids.split('|').includes(r.analysis)&&r.value).map(r=>Number(r.value)).sort((a,b)=>a-b)
 assert.equal(+t[k+'_n'],q.length)
 if(q.length)assert.equal(+t[k],(q[Math.floor(q.length/2)]+q[Math.ceil(q.length/2)-1])/2)
}
for(const t of rows('groups'))for(const k of ['Cu','Sn','Pb'])med(t,k)
assert.deepEqual(rows('groups').filter(r=>r.trail==='trail 26').map(r=>+r.Cu),[2005,450.5])
assert.deepEqual(rows('groups').flatMap(t=>t.ids.split('|')).sort(),rows('analyses').map(t=>t.key).sort())
console.log('Grove ·',seen.size,'views,',links.size,'targets')
