// Render all small tabs and the first page of each large register and verify links within the Lavra register.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const lavraData=JSON.parse(fs.readFileSync('../../Vugg-Lavra.json'))
const els={},$=k=>els[k]??={},esc=x=>String(x).replaceAll('<','&lt;')
const link=(url,l)=>'<a href="'+url+'">'+l+'</a>'
const show=vm.runInNewContext(fs.readFileSync('lavra.js','utf8')+';lavraView',{lavraData,$,esc,link})
const seen=new Set(),links=new Set()
const opts={repo:'Vugg-',go(k,l){links.add(k);return link('#'+k,l)},pick(i,l,list,v){
 const element=$(i)
 element.items=list.map(a=>a[0]);element.selectedIndex=element.items.indexOf(v)
 assert.ok(element.selectedIndex>=0);element.value=v
 return ''}}
const counts={"windows":54,"field":6,"pairs":566,"events":10,"inclusions":97,"models":7,"titles":80,"groups":80,"juruti":4}
for(const [tab,n]of Object.entries(counts)){
 show(tab,opts)
 const el=$('lvPick')
 assert.equal(new Set(el.items).size,n,tab)
 seen.add('lavra/'+tab)
 for(const [i,key]of el.items.entries()){
  el.selectedIndex=i;el.value=key;el.onchange()
  const html=$('lvRead').innerHTML
  assert.ok(!/undefined|NaN/.test(html),tab+' '+key)
  for(const [,color]of html.matchAll(/(?:stroke|fill)="(#[^"]+)"/g))assert.match(color,/^#[0-9a-f]{6}$/i)
  if(html.includes('<svg'))assert.ok(html.includes('#ffc57e'))
  assert.ok(html.includes('#registers/lavra/'+tab+'/'+key+'"'),tab+' '+key)
  seen.add('lavra/'+tab+'/'+key)
 }
}
for(const k of links)if(k.startsWith('lavra/')&&!/^lavra\/(titles|groups)\//.test(k))assert.ok(seen.has(k),k)

function rows(k){
 const [keys,values]=lavraData[k]
 return values.map(r=>Object.fromEntries(keys.map((k,j)=>[k,r[j]])))
}

const pairs=rows('pairs'),areas=rows('windows'),six=rows('field')
for(const w of areas){
 const a=pairs.filter(t=>t.area===w.key)
 assert.equal(a.length,+w.pairs)
 for(const k of ['within','matched','balance','joint','distinct']){
  const matches=a.filter(t=>+t[k])
  assert.equal(matches.length,+w[k+'_n'])
  assert.equal(matches.filter(t=>t.report==='contrast').length,+w[k+'_change'])
 }
}
const split=p=>p.report==='contrast'
const names=s=>s?s.split(' | ').length:0
for(const p of pairs){
 assert.equal(names(p.shared),+p.overlap)
 const parent=s=>s.slice(s.indexOf(',')+1)
 const joint=parent(p.left)===parent(p.right)&&p.left_only===p.right_only&&names(p.a)===names(p.b)
 assert.equal(+p.joint,+joint)
 assert.equal(+p.distinct,Number(joint&&+p.overlap>=3&&+p.metres>0))
}
assert.deepEqual(pairs.filter(p=>+p.matched&&split(p)).map(p=>p.key),six.map(t=>t.key))
assert.equal(pairs.filter(p=>+p.joint&&split(p)).length,3)
assert.deepEqual(pairs.filter(p=>+p.distinct).map(p=>p.key),['L04-100633-100638'])
const num=x=>Number(x.replace(',','.')),delta=[]
const fluids=rows('inclusions')
for(const r of fluids.filter(t=>t.wt_NaCl_eq)){
 const x=-num(r.Tfg_C),y=num(r.TfClat_C)
 const s=y?15.52022-1.02342*y-.05286*y*y:1.78*x-.0442*x*x+.000557*x*x*x
 assert.ok(Math.abs(s-Number(r.recalculated))<.000000051)
 if(Math.abs(num(r.wt_NaCl_eq)-s)>.00005)delta.push(r.key)
}
assert.deepEqual(delta,['IF-67','IF-70'])
for(const t of rows('models')){
 const hits=fluids.filter(r=>r.TfClat_C&&num(r.TfClat_C)===num(t.cl)&&num(r.ThCO2_C)===num(t.th_co2)&&num(r.wt_NaCl_eq).toFixed(2)===num(t.salt).toFixed(2))
 assert.equal(t.candidates,hits.map(r=>r.key).join('|'))
}
const ids=new Map(rows('titles').map(t=>[t.key,t])),fees=rows('receipts')
const mapped=new Set([...ids.values()].filter(t=>!t.hold).map(t=>t.key))
assert.equal(mapped.size,41779)
for(const t of fees)assert.ok(mapped.has(t.key)&&t.first<=t.last)
assert.equal(new Set(fees.map(t=>t.key)).size,21155)
const linksByFile=new Set(rows('links').filter(t=>t.decision==='Group file').map(t=>t.group))
assert.equal(linksByFile.size,461)
for(const k of links){
 if(k.startsWith('lavra/titles/'))assert.ok(ids.has(k.split('/').at(-1)))
 if(k.startsWith('map/'))assert.ok(mapped.has(k.slice(4)))
 if(k.startsWith('lavra/groups/'))assert.ok(linksByFile.has(k.split('/').at(-1).slice(1).replace('-','.').replace('-','/')))
}
for(const t of rows('grouped'))assert.ok(linksByFile.has(t.group))
const h=rows('shapes').map(t=>+t.geodesic)
assert.ok(Math.abs(h[0]+h[1]+h[2]-h[3]-h[4])<.001)
const history=rows('juruti')
for(const [process,sum,end] of [['808954/1975',276],['850010/1991',99],['850011/1991',181],['950734/2009',135,true]]){
 const t=history.filter(r=>r.process===process)
 assert.equal(t.reduce((n,v)=>n+ +v.rows,0),sum)
 assert.equal(t.map(v=>v.period).sort().at(end?0:-1),end?'2021-11':'2021-10')
}
show('titles/ANB-002125-1935',opts)
assert.ok($('lvRead').innerHTML.includes('Off globe'))
assert.ok(!$('lvRead').innerHTML.includes('map/ANB-'))
console.log('Lavra lists, archive links, title holds, jurisdictions, group dates, equations and models passed.')

const guide=fs.readFileSync('../../Vugg-Lavra.md','utf8')
const joint=pairs.filter(p=>p.joint==='1')
assert.equal(new Set(pairs.map(p=>p.area)).size,37)
assert.equal(new Set(joint.map(p=>p.area)).size,14)
assert.equal(new Set(joint.map(p=>p.key.split('-').slice(1).sort().join('-'))).size,68)
assert.equal(joint.filter(p=>Number(p.metres)===0).length,41)
const supplementary=pairs.filter(p=>split(p)&&p.balance==='1'&&p.matched==='0')
assert.equal(supplementary.length,3)
for(const p of supplementary)assert.ok(guide.includes('#registers/lavra/pairs/'+p.key+')'))
assert.equal((guide.match(/`[a-f0-9]{64}`/g)||[]).length,5)
