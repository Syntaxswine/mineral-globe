// Render each cross-link and exercise every town. Browser navigation lives in public-check.cjs.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const suomiData=JSON.parse(fs.readFileSync('../../Vugg-Suomi.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('suomi.js','utf8')+';suomiView',{suomiData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"cases":54,"contrast":9,"fluids":40,"populations":5,"ratios":3,"cores":16,"growth":9,"road":4,"facilities":26,"near":211,"holds":179,"records":73}
function check(tab,k){
 const html=$('suRead').innerHTML
 assert.ok(!/undefined|NaN|null/.test(html),tab+' '+k)
 assert.ok(html.includes('#registers/suomi/'+tab+'/'+k+'"'),tab+' '+k)
 seen.add('suomi/'+tab+'/'+k)
}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('suPick')
 assert.equal(el.items.length,n,tab)
 seen.add('suomi/'+tab)
 if(tab==='records')continue
 for(const key of el.items){
  show(tab+'/'+key,opts)
  check(tab,key)
 }
}
assert.equal($('suTown').items.length,285)
for(const town of $('suTown').items){
 $('suTown').value=town
 $('suTown').onchange()
 const el=$('suPick')
 for(const [i,key] of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange();check('records',key)
 }
}
assert.equal([...seen].filter(k=>k.startsWith('suomi/records/')).length,15708)
for(const k of links){
 if(k.startsWith('agder/'))assert.match(k,/^agder\/pairs\/(?:[1-9]|[1-9][0-9]|1[0-5][0-9])$/)
 else if(k.startsWith('emirates/'))assert.equal(k,'emirates/facilities/FAC_FIN0003_01')
 else if(!k.startsWith('map/'))assert.ok(seen.has(k),k)
}
show('cases/L01',opts)
assert.match($('suRead').innerHTML,/See opposite target/)
assert.match($('suRead').innerHTML,/299592 \/ 299334/)
show('contrast/38',opts)
assert.match($('suRead').innerHTML,/710 \(AV38\) versus &lt;12 \(AV37\)/)
show('cores/33602',opts)
assert.match($('suRead').innerHTML,/539861 \/ 6759903/)
show('records/SYK-7488',opts)
assert.match($('suRead').innerHTML,/3003/)
console.log('Checked links and all Finnish views',seen.size,links.size)
