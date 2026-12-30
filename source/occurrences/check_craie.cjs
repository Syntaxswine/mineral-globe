// Render each detail with a minimal selector fixture. public-check.cjs tests browser navigation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const craieData=JSON.parse(fs.readFileSync('../../Vugg-Craie.json'))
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
 for(const [key] of list)reachable.add('craie/'+tab+'/'+key)
 $(i).selectedIndex=list.findIndex(t=>t[0]===v);$(i).value=v;assert.ok($(i).selectedIndex>=0)
 return ''}}
const show=vm.runInNewContext(fs.readFileSync('craie.js','utf8')+';craieView',{craieData,$,esc,link})
let total=0,tab
const column=(name,field)=>craieData[name][1].map(a=>a[craieData[name][0].indexOf(field)])
const all={sands:column('sands','station'),lists:column('lists','med'),cases:column('cases','candidate'),galleries:column('angles','id'),inside:column('inside','site'),borders:column('borders','site'),departments:column('departments','dep')}
for(const k of ['growth','fluids','contrasts','assays','isotopes','field'])all[k]=column(k,'id')
for(tab of Object.keys(all)){
 reachable.add('craie/'+tab)
 const keys=all[tab]
 assert.equal(keys.length,new Set(keys).size)
 let i=0
 for(const id of keys){
  show(tab+'/'+id,opts)
  assert.equal($('crPick').value,id)
  const txt=$('crRead').innerHTML
  assert.ok(!/undefined|NaN|Infinity|null/.test(txt),tab+'/'+id+' '+txt.match(/.{0,30}(undefined|NaN|Infinity|null).{0,45}/)?.[0])
  for(const [,url] of txt.matchAll(/href="([^"]+)"/g)){
   if(url.startsWith('#craie/'))buttons.add(url.slice(1))
   if(url.startsWith('#registers/craie/'))assert.equal(url,'#registers/craie/'+tab+'/'+id)
   if(url.startsWith('Vugg-'))assert.ok(fs.existsSync('../../'+url),url)
  }
  total++;i++
 }
 console.log(tab,i)
}
assert.equal(total,531)
for(const target of buttons)assert.ok(reachable.has(target),target)
console.log('checked',total,'records with',buttons.size,'unique record links')
