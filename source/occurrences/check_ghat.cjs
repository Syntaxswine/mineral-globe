// Render every route and verify links within the India register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const ghatData=JSON.parse(fs.readFileSync('../../Vugg-Ghat.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('ghat.js','utf8')+';ghatView',{ghatData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"traverse":6,"windows":54,"contrasts":178,"marks":5,"stops":18,"field":813,"links":1435,"lists":5873,"map":4769,"waters":2602,"leases":5,"growth":11,"fluids":19,"profiles":16,"oxygen":36}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('ghPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('ghat/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('ghRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/ghat/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('ghat/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('ghat/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=ghatData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const exact=(k,f)=>rows(k).filter(f).length
const mapped=[...rows('map'),...rows('leases'),...rows('field')].filter(t=>t.site)
assert.equal(new Set(mapped.map(t=>t.site)).size,4497)
for(const site of mapped)assert.ok(links.has('map/'+site.site)&&!site.hold&&site.world==='IN',site.site)
for(const r of rows('leases')){
 const d=s=>s.split(' ').reduce((v,c,i)=>v+Number(c)/60**i,0)
 for(const xy of ['lon','lat'])assert.ok(Math.abs((d(r[xy+'1'])+d(r[xy+'2']))/2-r[xy])<1e-7)
}
const marks=rows('marks'),survey=rows('field')
assert.equal(marks.filter(t=>t.red==='2').length,4)
assert.equal(new Set(marks.map(t=>t.near)).size,3)
assert.equal(survey.find(t=>!t.site).longitude,'176.7572222')
assert.equal(exact('waters',t=>t.water==='yes'&&t.source==='field'),449)
assert.equal(exact('waters',t=>t.water==='yes'&&t.source==='lists'),239)
const indices=new Map(rows('lists').map(t=>[t.key,t]))
const resolved=rows('links').filter(t=>t.listed)
assert.equal(resolved.length,1036)
assert.equal(new Set(resolved.map(t=>t.listed)).size,1018)
for(const t of resolved){
 const s=indices.get(t.listed)
 assert.ok(s.district===t.district&&s.code===t.code&&s.rock===t.rock&&s.material===t.material)
 assert.ok(t.cell.split(',').map(x=>x.trim()).includes(t.code))
}
assert.equal(exact('contrasts',t=>t.different>1),37)
assert.equal(exact('contrasts',t=>t.single_village&&t.pair),27)
const [m1,m2,m3,m4]=rows('traverse')
assert.equal(Number((m2.Biotite-m4.Biotite).toFixed(1)),6.5)
assert.equal(m1.carbon_ppm,'')
assert.equal(m4.Orthopyroxene,'4.6')
const w=rows('windows')
assert.equal(w.reduce((s,t)=>s+Number(t.exact),0),331)
assert.equal(w.filter(t=>+t.yes&&+t.no).length,36)
for(const q of rows('fluids').filter(t=>t.ice_min_C)){
 const f=x=>(-x*(1.78+.0442*x+.000557*x*x)).toFixed(2)
 assert.equal(f(+q.ice_min_C),Number(q.trial_high).toFixed(2))
 assert.equal(f(+q.ice_max_C),Number(q.trial_low).toFixed(2))
}
assert.equal(exact('oxygen',t=>t.bulk),2)
assert.deepEqual(rows('oxygen').filter(t=>t.subtotal).map(t=>t.difference),['2','-2','0','0','2'])
console.log(seen.size,'routes and',links.size,'targets checked, including',mapped.length,'mapped records')

show('traverse/M4',opts)
for(const [k,value] of Object.entries({'Orthopyroxene':'4.6','K-feldspar':'34.7',Quartz:'32.3',Plagioclase:'30.5',Garnet:'12.3',Biotite:'9.5',Graphite:'1.7',Ilmenite:'0.4'})){
 $('ghMode').onchange({target:{value:k}})
 assert.ok($('ghSection').innerHTML.includes('Max '+value+'%'),k)
 assert.ok(!$('ghSection').innerHTML.includes('NaN'))
}
console.log('Checked all eight selectable minerals across the six stations')
