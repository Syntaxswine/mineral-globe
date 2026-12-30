// Render each detail with a minimal selector fixture. public-check.cjs tests browser navigation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const reefmapData=JSON.parse(fs.readFileSync('../../Vugg-ReefMap.json'))
const pool={},$=k=>pool[k]??={}
const esc=x=>String(x)
const link=(url,label)=>'<a href="'+url+'">'+label+'</a>'
const buttons=new Set(),reachable=new Set()
const opts={repo:'Vugg-',go(k,l){return link('#'+k,l)},pick(i,l,list,v){
 for(const [key] of list)reachable.add('reefmap/'+tab+'/'+key)
 $(i).selectedIndex=list.findIndex(t=>t[0]===v);$(i).value=v;assert.ok($(i).selectedIndex>=0)
 return ''}}
const show=vm.runInNewContext(fs.readFileSync('wit.js','utf8')+';reefmapView',{reefmapData,$,esc,link})
let total=0,tab
const all={areas:['areas','key'],reserves:['reserves','ResourceID'],facilities:['facilities','entry'],parcels:['portions','code'],trails:['growth','id'],laser:['inclusions','id'],check:['inclusions','id'],means:['compare','k'],contrast:['sensitivity','field'],archive:['archive','id']}
for(tab of Object.keys(all)){
 const [arr,k]=all[tab], [head,rs]=reefmapData[arr]
 const keys=new Set(rs.map((r,i)=>k==='k'?String(i+1):r[head.indexOf(k)]))
 let i=0
 for(const id of keys){
  show(tab+'/'+id,opts)
  assert.equal($('rmPick').value,id)
  const txt=$('rmRead').innerHTML
  assert.ok(!/undefined|NaN|Infinity|null/.test(txt),tab+'/'+id+' '+txt.match(/.{0,30}(undefined|NaN|Infinity|null).{0,45}/)?.[0])
  for(const [,url] of txt.matchAll(/href="([^"]+)"/g)){
   if(url.startsWith('#reefmap/'))buttons.add(url.slice(1))
   if(url.startsWith('#registers/reefmap/'))assert.equal(url,'#registers/reefmap/'+tab+'/'+id)
   if(url.startsWith('Vugg-'))assert.ok(fs.existsSync('../../'+url),url)
  }
  total++;i++
 }
 console.log(tab,i)
}
assert.equal(total,1567)
for(const target of buttons)assert.ok(reachable.has(target),target)
console.log('checked',total,'records with',buttons.size,'unique record links')
