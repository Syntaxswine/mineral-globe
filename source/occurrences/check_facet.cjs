// Render every route and verify links within the Facet register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const facetData=JSON.parse(fs.readFileSync('../../Vugg-Facet.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('facet.js','utf8')+';facetView',{facetData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"windows":54,"records":9,"sequence":8,"fluids":10,"ranges":14,"growth":10,"sites":947,"korea":5147,"malta":86}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('fcPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('facet/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('fcRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  assert.ok(html.includes('#registers/facet/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('facet/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('facet/'))assert.ok(seen.has(k),k)
function rows(k){
 const [fields,values]=facetData[k]
 return values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))
}
const count=(k,f)=>rows(k).filter(f).length
assert.equal(count('sites',r=>r.hold),41)
for(const t of rows('permits'))assert.ok(links.has('lode/sites/'+t.authority))
for(const r of rows('sites'))assert.equal(links.has('map/'+r.key),!!r.site)
assert.equal(count('windows',r=>r.terms==='5'),11)
assert.equal(count('windows',r=>r.terms==='5'&&r.critical),5)
assert.equal(count('removals',r=>r.lost),5)
assert.equal(count('positions',r=>r.oid),13)
assert.equal(count('korea',r=>r.same),54)
assert.equal(count('malta',r=>r.test==='candidate'),54)
for(const t of rows('ranges')){
 const v=s=>s.replaceAll('−','-').split(/ to |–/).map(Number)
 const l=Math.max(...[t.one,t.two].map(s=>Math.min(...v(s))))
 const h=Math.min(...[t.one,t.two].map(s=>Math.max(...v(s))))
 assert.equal(t.overlap,h>l?'overlap':l===h?'touch':'separate')
 if(h>=l)assert.deepEqual([+t.lo,+t.hi],[l,h])
}
for(const [route,expected] of [['windows/L16',/depends on pooling/],['windows/L52',/Beryl \| Zircon/],['records/49342',/468.4 m/],['sequence/Kni3',/Small grains older/],['sites/MCN-8',/Amherst Quarry/],['sites/MCN-202',/mirrored degrees/],['sites/MCN-206',/reversed/],['korea/KR-46',/row 47/],['malta/SM32',/Isqof/],['ranges/Q2-Q3-salt',/Touch at 15/],['ranges/S-SK-salt',/7.3 to 9.6/]]){
 show(route,opts)
 assert.match($('fcRead').innerHTML,expected)
}
console.log('Facet ·',seen.size,'routes ·',links.size,'references')
