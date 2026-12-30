// Render each detail with a minimal selector fixture. public-check.cjs tests browser navigation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const agderData=JSON.parse(fs.readFileSync('../../Vugg-Agder.json'))
const pool={},$=k=>pool[k]??={}
const esc=x=>String(x)
const link=(url,label)=>'<a href="'+url+'">'+label+'</a>'
const buttons=new Set(),reachable=new Set()
const opCases=JSON.parse(fs.readFileSync('mineral-layers/screen.json'))
const opEvidence=JSON.parse(fs.readFileSync('mineral-layers/fieldnotes.json'))
const src=fs.readFileSync('mineral-layers/globe.js','utf8')
const caseEvidence=vm.runInNewContext(src.slice(src.indexOf('function caseEvidence('),src.indexOf('return {draw,pick,'))+';caseEvidence',{opCases,opEvidence})
for(const [key,n]of Object.entries({original:7,strict:34,similar:118})){
 assert.equal(opCases.reduce((sum,t)=>sum+caseEvidence(t.tag)[key],0),n)
}
const opts={caseEvidence,repo:'Vugg-',go(k,l){return link('#'+k,l)},pick(i,l,list,v){
 if(i==='agPick')for(const [key] of list)reachable.add('agder/'+tab+'/'+key)
 $(i).selectedIndex=list.findIndex(t=>t[0]===v);$(i).value=v;assert.ok($(i).selectedIndex>=0)
 return ''}}
const show=vm.runInNewContext(fs.readFileSync('agder.js','utf8')+';agderView',{agderData,$,esc,link})
let total=0,tab
const column=(name,field)=>agderData[name][1].map(a=>a[agderData[name][0].indexOf(field)])
const keys={"plans":"item","fit":"test","strips":"site","growth":"id","bars":"id","series":"sample","cases":"candidate","pairs":"row","north":"polar","records":"site"}
const all=Object.fromEntries(Object.entries(keys).map(([k,v])=>[k,Array.from(new Set(column(k==='plans'?'points':k,v)))]))
all.strips=all.strips.filter(v=>column('strips','site').some((s,i)=>s===v&&+column('strips','pct')[i]>0))
all.fit=all.fit.map(k=>k.replaceAll(' ','-').replace('–','-'))
for(const [k,n]of Object.entries({"plans":10,"fit":5,"strips":3,"growth":16,"bars":48,"series":7,"cases":54,"pairs":159,"north":27,"records":1079}))assert.equal(all[k].length,n,k)
const overprint=fs.readFileSync('mineral-layers/overprint.js','utf8')
assert.ok(overprint.includes('#registers/agder/plans/226649-1'))
for(const [j,tag]of column('cases','candidate').entries()){
 const c=caseEvidence(tag)
 assert.equal(Number(column('cases','positions')[j]),Number(c.total),tag)
 const names=column('pairs','candidate'), kinds=column('pairs','trial')
 for(const [k,v] of [['original',c.original],['exact',c.strict],['relaxed',c.similar]]){
  assert.equal(names.filter((name,i)=>name===tag&&kinds[i]===k).length,v,tag+' '+k)
 }
}
for(tab of Object.keys(all)){
 reachable.add('agder/'+tab)
 const keys=all[tab]
 assert.equal(keys.length,new Set(keys).size)
 let i=0
 for(const id of keys){
  show(tab+'/'+id,opts)
  assert.equal($('agPick').value,id)
  const txt=$('agRead').innerHTML
  assert.ok(!/undefined|NaN|Infinity|null/.test(txt),tab+'/'+id+' '+txt.match(/.{0,30}(undefined|NaN|Infinity|null).{0,45}/)?.[0])
  for(const [,url] of txt.matchAll(/href="([^"]+)"/g)){
   if(url.startsWith('#agder/'))buttons.add(url.slice(1))
   if(url.startsWith('#registers/agder/'))assert.equal(url,'#registers/agder/'+tab+'/'+id)
   if(url.startsWith('Vugg-'))assert.ok(fs.existsSync('../../'+url),url)
  }
  total++;i++
 }
 console.log(tab,i)
}
assert.equal(total,1408)
for(const target of buttons)assert.ok(reachable.has(target),target)
console.log('checked',total,'records with',buttons.size,'unique record links')
