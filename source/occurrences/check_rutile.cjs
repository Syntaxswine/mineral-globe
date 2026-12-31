// Render every route and verify links within the Rutile register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const rutileData=JSON.parse(fs.readFileSync('../../Vugg-Rutile.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('rutile.js','utf8')+';rutileView',{rutileData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"windows":54,"pairs":89,"hill":4,"history":7,"inclusions":87,"growth":13,"sites":67,"links":11,"uganda":233}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('ruPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('rutile/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('ruRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)
  if(html.includes('<svg'))assert.ok(html.includes('#ffc57e'))
  assert.ok(html.includes('#registers/rutile/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('rutile/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('rutile/'))assert.ok(seen.has(k),k)

function rows(k){
 const [keys,values]=rutileData[k]
 return values.map(r=>Object.fromEntries(keys.map((k,j)=>[k,r[j]])))
}
const fluids=rows('inclusions')
const measured=t=>['th','ice','halite','melt','hom','cla'].some(k=>t[k]!=='')
assert.deepEqual(fluids.filter(t=>!measured(t)).map(t=>t.key),['OTC239a-11'])
for(const [s,n]of [['OTC',66],['OTU',20]])assert.equal(fluids.filter(r=>r.key.startsWith(s)&&measured(r)).length,n)
assert.equal(fluids.filter(t=>t.clipped).length,16)
assert.equal(rows('links').filter(t=>t.site).length,6)
for(const t of rows('windows')){
 const all=rows('pairs').filter(r=>r.area===t.key)
 assert.equal(all.length,+t.contrasts)
 const selected=all.filter(r=>t.proof.split('|').includes(r.key))
 const cover=new Set(t.cover.split('|').filter(Boolean))
 assert.equal(new Set(selected.flatMap(r=>[r.first,r.second])).size,2*cover.size)
 assert.equal(selected.length,+t.positions)
 assert.ok(all.every(r=>cover.has(r.first)||cover.has(r.second)))
}
console.log('Checked',seen.size,'routes, all coordinate covers and 86 rows with phase transitions')
