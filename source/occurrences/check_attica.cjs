// Render each detail with a minimal selector fixture. public-check.cjs tests browser navigation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const atticaData=JSON.parse(fs.readFileSync('../../Vugg-Attica.json'))
const pool={},$=k=>pool[k]??={}
const esc=x=>String(x)
const link=(url,label)=>'<a href="'+url+'">'+label+'</a>'
const buttons=new Set(),reachable=new Set()
const opts={repo:'Vugg-',go(k,l){return link('#'+k,l)},pick(i,l,list,v){
 for(const [key] of list)reachable.add('attica/'+tab+'/'+key)
 $(i).selectedIndex=list.findIndex(t=>t[0]===v);$(i).value=v;assert.ok($(i).selectedIndex>=0)
 return ''}}
const show=vm.runInNewContext(fs.readFileSync('attica.js','utf8')+';atticaView',{atticaData,$,esc,link})
let total=0,tab
const column=(name,field)=>atticaData[name][1].map(a=>a[atticaData[name][0].indexOf(field)])
const all={vein:column('samples','sample'),spots:column('epma','line').map(l=>'E'+l).concat(column('laser','cell').map((_,i)=>'L'+(i+1))),growth:column('growth','id'),lists:column('lists','med'),geode:['salt','heat'],fluids:column('populations','id'),isotopes:column('isotopes','id'),leach:column('leach','line'),grid:column('plan','id'),places:column('places','id').concat(column('valley','id')),oxford:[...new Set(column('addresses','key'))]}
for(tab of Object.keys(all)){
 reachable.add('attica/'+tab)
 const keys=all[tab]
 assert.equal(keys.length,new Set(keys).size)
 let i=0
 for(const id of keys){
  show(tab+'/'+id,opts)
  assert.equal($('atPick').value,id)
  const txt=$('atRead').innerHTML
  assert.ok(!/undefined|NaN|Infinity|null/.test(txt),tab+'/'+id+' '+txt.match(/.{0,30}(undefined|NaN|Infinity|null).{0,45}/)?.[0])
  for(const [,url] of txt.matchAll(/href="([^"]+)"/g)){
   if(url.startsWith('#attica/'))buttons.add(url.slice(1))
   if(url.startsWith('#registers/attica/'))assert.equal(url,'#registers/attica/'+tab+'/'+id)
   if(url.startsWith('Vugg-'))assert.ok(fs.existsSync('../../'+url),url)
  }
  total++;i++
 }
 console.log(tab,i)
}
assert.equal(total,1242)
for(const target of buttons)assert.ok(reachable.has(target),target)
console.log('checked',total,'records with',buttons.size,'unique record links')
