// Render every route and verify links within the Tarn register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const tarnData=JSON.parse(fs.readFileSync('../../Vugg-Tarn.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('tarn.js','utf8')+';tarnView',{tarnData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"windows":54,"aligned":52,"pairs":566,"evidence":13,"gas":46,"isotopes":7,"thermal":115,"trace":84,"rwanda":235,"burundi":133}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('tnPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('tarn/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('tnRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)
  if(html.includes('<svg'))assert.ok(html.includes('#ffc57e'))
  assert.ok(html.includes('#registers/tarn/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('tarn/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('tarn/'))assert.ok(seen.has(k),k)

function rows(k){
 const [keys,values]=tarnData[k]
 return values.map(r=>Object.fromEntries(keys.map((k,j)=>[k,r[j]])))
}

const pairs=rows('pairs'),aligned=rows('aligned'),windows=rows('windows'),trio=['Microcline','Muscovite','Quartz']
for(const t of windows){
 const set=pairs.filter(r=>r.area===t.key)
 const contrast=set.filter(r=>r.report==='contrast')
 assert.equal(set.length,+t.pairs)
 assert.equal(contrast.length,+t.contrasts)
 assert.equal(contrast.filter(r=>r.within==='1'&&r.extra==='0').length,+t.exact)
}
for(const t of aligned){
 const marks=['zircon','monazite','spessartine'].map(k=>t[k])
 const states=marks.filter(s=>s==='A'||s==='B')
 assert.equal(t.mode,['No contrast','Single',new Set(states).size===1?'Together':'Split'][states.length])
 for(const [j,k]of ['L01','L06','L34'].entries()){
  const r=pairs.find(r=>r.key===t[k])
  assert.ok(trio.every(m=>r.shared.split(' | ').includes(m)))
  assert.equal(r.left_parent,r.right_parent)
  assert.deepEqual([r.left,r.right].sort(),[t.A,t.B].sort())
  assert.equal(marks[j],r.report==='contrast'?(r.left===t.A?'A':'B'):r.report==='both listed'?'Both':'Neither')
  assert.equal(+r.extra+Number(r.report==='contrast'),+t.other_A + +t.other_B + states.length)
 }
}
assert.equal(new Set(aligned.flatMap(t=>[t.first,t.second])).size,64)
assert.equal(aligned.filter(t=>t.mode==='Split').length,3)
assert.equal(aligned.filter(t=>t.mode==='Together').length,7)
assert.equal(aligned.filter(t=>t.mode!=='No contrast'&&t.other_A+t.other_B==='00').length,3)
const gas=rows('gas'),traces=rows('trace'),thermal=rows('thermal')
const dec=s=>Number(s.replace(',','.'))
for(const t of gas){
 assert.equal((dec(t.gas_CO2)+dec(t.gas_N2)).toFixed(1),dec(t.gas_sum).toFixed(1))
 assert.equal(t.kind==='1',t.total_NaCl==='⁎')
 assert.equal([t.total_H2O,t.total_CO2,t.total_N2,t.total_NaCl].filter(s=>s!=='⁎').reduce((a,s)=>a+dec(s),0).toFixed(1),t.shown_sum)
}
assert.equal(gas.filter(t=>t.kind==='1').length,19)
assert.equal(traces.flatMap(t=>Object.values(t)).filter(v=>v.startsWith('<')).length,110)
for(const [k,n,min,max]of [['4',52,11.8,14.4],['5',63,3.3,5.9]]){
 const vals=thermal.filter(t=>t.table===k).map(t=>+t.NaCl_mass_pct)
 assert.deepEqual([vals.length,Math.min(...vals),Math.max(...vals)],[n,min,max])
}
for(const [k,n]of [['burundi',41],['rwanda',221]]){
 assert.equal(rows(k).filter(r=>r.site).length,n)
 for(const t of rows(k)){
  assert.equal(t.site,t.hold?'':t.key)
  if(t.hold)assert.ok(!links.has('map/'+t.key))
  else assert.ok(links.has('map/'+t.key))
 }
}
console.log('Checked',seen.size-Object.keys(counts).length,'routes, marker direction, chemistry and survey holds.')

const equal=pairs.filter(r=>r.within==='1'&&+r.gap===0)
assert.equal(equal.length,118)
assert.equal(equal.filter(t=>t.report==='contrast').length,6)
show('aligned/D144232-189638',opts)
for(const [limit,n,t,s]of [[0,12,0,0],[1,19,0,0],[2,26,0,1],[4,36,1,2],[13,52,7,3]]){
 $('tnGap').oninput({target:{value:String(limit)}})
 assert.ok($('tnResult').innerHTML.includes(n+' of 52 pairs'))
 assert.ok($('tnResult').innerHTML.includes(t+' together · '+s+' split'))
}
for(const r of aligned.filter(r=>r.mode==='Together')){
 const markers=[r.zircon,r.monazite,r.spessartine]
 const sign=markers.includes('A')?1:-1
 assert.ok(sign*(r.other_A-r.other_B)>=4)
}
