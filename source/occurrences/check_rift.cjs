// Render every route and verify links within the Rift register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const riftData=JSON.parse(fs.readFileSync('../../Vugg-Rift.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('rift.js','utf8')+';riftView',{riftData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"section":2,"windows":54,"hits":121,"pairs":127,"growth":15,"thermal":15,"endpoints":24,"extracts":5,"cells":50,"isotopes":5,"sulphur":13,"leads":28,"labels":146,"kannur":685,"harbour":35,"belt":8,"salt":2,"vertices":56,"links":10}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('rfPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('rift/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('rfRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/rift/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('rift/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('rift/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=riftData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length
const mapped=['harbour','salt','belt'].flatMap(rows).filter(r=>r.site)
assert.equal(mapped.length,30)
for(const r of mapped)assert.ok(links.has('map/'+r.site)&&!r.hold)
assert.equal(rows('windows').filter(r=>+r.core).length,27)
assert.equal(new Set(rows('hits').map(r=>r.source+r.code)).size,91)
assert.equal(new Set(rows('hits').filter(r=>r.marker==='both').map(r=>r.source+r.code)).size,8)
assert.equal(exact('pairs',r=>r.difference==='0'),1)
assert.equal(exact('endpoints',r=>r.narrow_gap>0),3)
assert.equal(exact('endpoints',r=>r.wide_gap>0),0)
assert.equal(rows('thermal').reduce((s,r)=>s+Number(r.n),0),135)
for(const r of rows('endpoints')){
 const x=Math.abs(+r.input_C),s=r.kind==='I'?1.78*x-.0442*x*x+.000557*x*x*x:15.52022-1.02342*x-.05286*x*x
 assert.ok(Math.abs(s-r.calculated)<.000051)
}
assert.equal(exact('cells',r=>r.unit==='mol%'),20)
for(const q of rows('extracts')){
 assert.equal((+q.water+Number(q.co2)).toFixed(3),'1.000')
 assert.equal((+q.Na/Number(q.K.replace('<',''))).toFixed(2),q.Na_K_mass.replace('>',''))
 assert.equal((+q.Cl/Number(q.SO4)).toFixed(2),q.Cl_SO4_mass)
}
assert.equal(rows('section')[0].shared,rows('section')[1].shared)
assert.equal(exact('leads',r=>r.verdict==='Separate positions'),3)
assert.equal(exact('leads',r=>r.verdict==='One printed position'),2)
assert.equal(exact('kannur',r=>r.matches==='1'),646)
console.log(seen.size,'register routes · 30 locations · 54 windows · 24 salinity endpoints')
