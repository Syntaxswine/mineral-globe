// Render every route and verify links within the Karoo register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const karooData=JSON.parse(fs.readFileSync('../../Vugg-Karoo.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('karoo.js','utf8')+';karooView',{karooData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"field":4,"windows":54,"pairs":566,"assays":15,"growth":6,"sites":8168,"leads":841,"sheba":8,"resources":1}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('koPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('karoo/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('koRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)
  if(html.includes('<svg'))assert.ok(html.includes('#ffc57e'))
  assert.ok(html.includes('#registers/karoo/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('karoo/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('karoo/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=karooData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const sites=new Map(rows('sites').map(t=>[t.key,t])),source=rows('rows')
assert.equal(sites.size,8168)
assert.equal(source.length,8176)
assert.equal(new Set(source.map(t=>t.oid)).size,8176)
for(const r of source)assert.ok(sites.get(r.ref).oids.split(' ').includes(r.oid))
const hold=[...sites.values()].filter(t=>t.hold)
assert.equal(hold.length,99)
for(const t of hold)assert.ok(!links.has('map/'+t.key))
assert.equal([...links].filter(k=>k.startsWith('map/ZBG-')).length,8069)
const refs=rows('compare')
assert.equal(refs.filter(t=>+t.cape_m>1000).length,42)
assert.equal(refs.filter(r=>r.nearer==='Raw').length,1694)
assert.deepEqual(refs.filter(t=>!t.cape_m).map(t=>t.oid),['4835'])
for(const t of rows('leads')){
 assert.ok(sites.has(t.ref))
 if(t.basis.includes('near'))assert.ok(t.metres && +t.metres<=1000)
}
const pairs=rows('pairs')
for(const w of rows('windows')){
 const group=pairs.filter(t=>t.area===w.key)
 for(const [field,d] of Object.entries({zero:0,new:30,pit:100,pins:174.5})){
  const near=group.filter(t=>+t.metres<=d)
  const mixed=near.filter(t=>t.report==='contrast')
  assert.equal(near.length,+w[field])
  assert.equal(mixed.length,+w[field+'_diff'])
  assert.equal(new Set(mixed.flatMap(t=>[t.first,t.second])).size,+w[field+'_ids'])
 }
}
const exact=pairs.filter(t=>t.report==='contrast' && t.a_only==='0' && t.b_only==='0')
assert.equal(exact.length,3)
for(const t of exact)assert.ok(seen.has('karoo/field/'+t.key))
assert.deepEqual(karooData.buk.map(t=>[t.phase,t.wt_pct_NaCl_eq,t.pressure_bar_estimate]),[['VL','9,2–10,5','н.о.'],['VLC','н.о.','1500–1700'],['VL','5–6,5','н.о.']])
for(const [route,expected] of [['windows/L06',/Ertveit/],['field/L06-32604-189643',/monazite at both/],['sites/ZBG-1136672',/6511/],['sites/ZBG-1768972',/Missing geometry/],['sites/ZBG-1805971',/Over 1 km/],['sites/ZBG-1136689',/Off map/],['assays/K2',/98.85/],['sheba/Gold',/particles/],['resources/Bukuka',/Pit 18 remains unlinked/]]){
 show(route,opts)
 assert.match($('koRead').innerHTML,expected)
}
console.log('Karoo ·',seen.size,'routes ·',links.size,'references')
