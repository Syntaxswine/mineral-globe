// Render every route and verify links within the Lode register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const lodeData=JSON.parse(fs.readFileSync('../../Vugg-Lode.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('lode.js','utf8')+';lodeView',{lodeData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"areas":54,"members":104,"quarries":2,"survey":8,"growth":12,"groups":5,"analyses":49,"sites":8679,"common":108,"partial":69}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('llPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('lode/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('llRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/lode/'+tab+'/'+key+'"'),tab+' '+key)
  if(tab==='areas')assert.ok(html.includes('<a href="#mineral-layers/overprint/'+key+'">'),key+' needs a same-tab return')
  seen.add('lode/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('lode/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=lodeData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length

const mapped=rows('sites').filter(r=>r.site)
assert.equal(mapped.length,8575)
assert.equal(new Set(mapped.map(t=>t.lon+' '+t.lat)).size,8566)
for(const r of mapped)assert.ok(!r.hold&&links.has('map/'+r.site))
for(const t of rows('sites').filter(t=>t.hold))assert.ok(!links.has('map/'+t.key))
assert.equal(exact('sites',r=>r.hold==='Application only'),103)
assert.equal(exact('partial',r=>r.parent==='0'),3)
assert.equal(exact('sites',r=>r.site&&r.screen!=='Canada'),3)
assert.equal(exact('roads',r=>r.inside==='1'),680)
assert.equal(exact('roads',r=>r.same_kind==='0'),3)
assert.equal(exact('common',r=>r.in_oag===r.in_mto&&r.in_mto==='1'),20)
for(const r of rows('common'))assert.ok(+r.m2>0&&+r.mto_pct<=100&&+r.oag_pct<=100)
for(const r of rows('plans')){
 assert.ok(r.shape||r.other)
 assert.ok(!r.dot||r.dot.split(',').every(v=>+v>=0&&+v<=340))
}
assert.equal(exact('areas',r=>r.union.split('|').length===5),11)
assert.equal(exact('areas',r=>+r.five),4)
assert.equal(exact('members',r=>r.full==='1'),9)
for(const w of rows('areas')){
 const m=rows('covers').filter(r=>r.area===w.key)
 if(m.length){
  assert.equal(new Set(m.flatMap(r=>r.terms.split('|'))).size,5)
  assert.equal(+m[0].minimum,m.length)
 }
 if(w.key==='L45')assert.ok(m.length===3&&+w.pair===0)
}
const all=rows('cells')
assert.equal(all.length,1445)
assert.equal(all.filter(r=>r.ppm!=='').length,807)
for(const r of all){
 if(r.ppm==='')assert.ok(['-','28?'].includes(r.source))
 else assert.ok(Math.abs(+r.ppm-Number(r.source)*(r.unit==='wt%'?10000:1))<1e-6)
}
const mean=k=>rows('means').find(t=>t.key===k)
assert.equal(mean('B-vapour-Cu65').mean,'4616.0')
assert.equal(mean('B-vapour-Cu65').printed,'4104')
assert.equal(mean('C-brine-As75').mean,'221.0')
for(const letter of ['A','B'])for(const field of ['mean','printed']){
 for(const ch of ['Cu65','Pb208']){
  const ratio=+mean(letter+'-vapour-'+ch)[field]/+mean(letter+'-brine-'+ch)[field]
  assert.ok(ch==='Cu65'?ratio>1:ratio<1)
 }
}
const grid=rows('grid')
for(const code of ['20256','20356','28356']){
 const at=k=>+grid.find(t=>t.key===k+'-'+code+'-160581').metres
 assert.ok(at('Wolf')<300&&at('Wolf12')>8800)
}
console.log('Lode ·',seen.size,'views and',links.size,'targets')
