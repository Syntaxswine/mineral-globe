// Render every route and verify links within the Sud register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const sudData=JSON.parse(fs.readFileSync('../../Vugg-Sud.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('sud.js','utf8')+';sudView',{sudData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"fits":58,"stress":1598,"names":4,"symbols":7,"register":6,"pairs":27,"growth":14,"groups":5,"quarries":4043,"overlaps":92,"contacts":425,"tuscany":514,"themes":48,"lakes":22}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('sdPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('sud/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('sdRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/sud/'+tab+'/'+key+'"'),tab+' '+key)
  if(tab==='stress'&&key==='L45-joint-62861-63090')for(const s of ['242920','18813','242947'])assert.ok(html.includes(s))
  if(tab==='fits'){
   const poly=html.match(/<polygon points="([^"]+)"/)[1].split(' ').map(v=>v.split(',').map(Number))
   const length=(a,b)=>Math.hypot(poly[a][0]-poly[b][0],poly[a][1]-poly[b][1])/6
   const t=rows('fits')[i]
   assert.ok(Math.abs(length(0,1)-t.span)<.002&&Math.abs(length(1,2)-t.width)<.002,t.key)
  }
  seen.add('sud/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('sud/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=sudData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length

const mapped=rows('quarries')
for(const r of mapped)assert.ok(!r.hold&&links.has('map/'+r.site))
assert.equal(new Set(mapped.map(r=>r.lon+' '+r.lat)).size,4041)
assert.equal(exact('quarries',r=>r.region!==r.istat_region),10)
assert.equal(exact('quarries',r=>r.screen!=='Italy'),11)
assert.equal(exact('water',r=>r.water_m==='0-8'&&r.distance_m==='<50'),556)
assert.equal(exact('overlaps',r=>r.shared==='1'),2)
assert.equal(exact('overlaps',r=>+r.iou>=.95),5)
assert.equal(exact('tuscany',r=>!r.site),37)
assert.equal(exact('contacts',r=>+r.iou>=.5),204)
for(const r of [...rows('contacts'),...rows('overlaps'),...rows('lakes')]){
 assert.ok(+r.area_m2>0&&+r.national_pct>=0&&+r.national_pct<=100&&+r.other_pct>=0&&+r.other_pct<=100,r.key)
 assert.ok(Math.abs(1/(100/r.national_pct+100/r.other_pct-1)-r.iou)<.00001,r.key)
}
assert.equal(exact('themes',r=>+r.n&&r.topic==='FAL'),16)
assert.equal(exact('themes',r=>+r.n&&r.topic==='LAG'),6)
assert.equal(exact('cells',r=>!r.n),15)
assert.deepEqual(rows('cells').filter(r=>r.n&&(+r.mean<+r.low||+r.mean>+r.high)).map(t=>t.key),['QB-6','QB-7','Q2-6','Q2-7'])
assert.deepEqual(rows('cells').filter(r=>r.field==='Salinity'&&r.n).map(t=>[t.mean,t.unit,t.n]),[['39','wt% NaCl eq','22'],['38','wt% NaCl eq','46'],['21','wt% CaCl₂ eq','9']])
assert.equal(new Set(rows('pairs').map(r=>r.creighton+' '+r.frood)).size,27)
assert.equal(exact('paths',r=>r.code==='11353'),0)
for(const a of rows('fits').filter(t=>t.area==='L14')){
 const b=rows('fits').find(t=>t.key===a.key.replace('L14','L15'))
 assert.equal(a.result,'band')
 for(const k of ['positive','n','span','width','bearing','result','outside','skip'])assert.equal(a[k],b[k])
 const points=k=>rows('paths').filter(t=>t.run===k).map(({code,location,x,y,inside})=>[code,location,x,y,inside])
 assert.deepEqual(points(a.key),points(b.key))
}
console.log('Sudbury ·',seen.size,'views and',links.size,'targets')
